-- World chat: run once in Supabase > SQL Editor. Safe to run again.
-- The app never writes to tables directly: every change goes through the checked functions below.
create table if not exists public.profiles(id uuid primary key references auth.users on delete cascade, name text not null, code text not null unique, avatar int not null default 0, seen timestamptz not null default now(), created timestamptz not null default now(), banned_until timestamptz, admin boolean not null default false);
create table if not exists public.friends(a uuid references public.profiles on delete cascade, b uuid references public.profiles on delete cascade, by_a boolean not null, ok boolean not null default false, created timestamptz not null default now(), primary key(a,b), check(a<b));
create table if not exists public.blocks(who uuid references public.profiles on delete cascade, whom uuid references public.profiles on delete cascade, primary key(who,whom));
create table if not exists public.rooms(id uuid primary key default gen_random_uuid(), kind text not null check(kind in('world','dm','group')), name text, dm_key text unique, owner uuid references public.profiles on delete set null, created timestamptz not null default now());
create table if not exists public.members(room uuid references public.rooms on delete cascade, who uuid references public.profiles on delete cascade, read_id bigint not null default 0, primary key(room,who));
create table if not exists public.messages(id bigint generated always as identity primary key, room uuid not null references public.rooms on delete cascade, who uuid not null references public.profiles on delete cascade, body text not null, at timestamptz not null default now(), hidden boolean not null default false);
create table if not exists public.reports(msg bigint references public.messages on delete cascade, who uuid references public.profiles on delete cascade, at timestamptz not null default now(), primary key(msg,who));
create index if not exists messages_room on public.messages(room,id desc);
create index if not exists messages_who on public.messages(who,at desc);
create index if not exists members_who on public.members(who);
create index if not exists friends_b on public.friends(b);
insert into public.rooms(id,kind,name) values('00000000-0000-0000-0000-000000000001','world','world') on conflict do nothing;

do $$ declare t text; begin foreach t in array array['profiles','friends','blocks','rooms','members','messages','reports'] loop
 execute format('alter table public.%I enable row level security',t); execute format('revoke all on public.%I from anon,authenticated',t); end loop; end $$;

create or replace function public.in_room(r uuid) returns boolean language sql stable security definer set search_path='' as $$
 select exists(select 1 from public.members where room=r and who=auth.uid()) or (r='00000000-0000-0000-0000-000000000001' and exists(select 1 from public.profiles where id=auth.uid())) $$;
create or replace function public.has_blocked(x uuid) returns boolean language sql stable security definer set search_path='' as $$ select exists(select 1 from public.blocks where who=auth.uid() and whom=x) $$;
-- Reading is only opened for live updates
grant select on public.messages,public.friends to authenticated;
drop policy if exists read_messages on public.messages;
create policy read_messages on public.messages for select to authenticated using(not hidden and public.in_room(room) and not public.has_blocked(who));
drop policy if exists read_friends on public.friends;
create policy read_friends on public.friends for select to authenticated using(auth.uid() in(a,b));

create or replace function public.clean(t text) returns text language sql immutable set search_path='' as $$
 select regexp_replace(t,'\m(\w{0,4}(хуй|хуе|хуё|хуя|пизд|бляд|ебат|ебан|ёбан|уеб|уёб|мудак|пидор|пидар|гандон)\w*|бля|сука|суки|fuck\w*|shit\w*|bitch\w*|cunt\w*|nigg\w*|faggot\w*|кот[оө]к\w*|жалап\w*)\M','***','gi') $$;
create or replace function public.good_name(n text) returns text language plpgsql immutable set search_path='' as $$
 begin n:=btrim(regexp_replace(coalesce(n,''),'\s+',' ','g')); if char_length(n) not between 2 and 20 or public.clean(n)<>n or n~'[<>@/\\]' or n~'\d{7,}' then raise exception 'bad_name'; end if; return n; end $$;
create or replace function public.self() returns public.profiles language plpgsql stable security definer set search_path='' as $$
 declare p public.profiles; begin select * into p from public.profiles where id=auth.uid(); if p.id is null then raise exception 'no_profile'; end if; return p; end $$;
create or replace function public.are_friends(x uuid,y uuid) returns boolean language sql stable security definer set search_path='' as $$ select exists(select 1 from public.friends where a=least(x,y) and b=greatest(x,y) and ok) $$;
create or replace function public.any_block(x uuid,y uuid) returns boolean language sql stable security definer set search_path='' as $$ select exists(select 1 from public.blocks where(who=x and whom=y)or(who=y and whom=x)) $$;

create or replace function public.me() returns json language sql stable security definer set search_path='' as $$
 select json_build_object('id',id,'name',name,'code',code,'avatar',avatar,'admin',admin,'banned',case when banned_until>now() then banned_until end) from public.profiles where id=auth.uid() $$;
-- The very first person to register becomes the moderator
create or replace function public.start(p_name text,p_avatar int) returns json language plpgsql security definer set search_path='' as $$
 declare c text; begin if auth.uid() is null then raise exception 'no_auth'; end if;
 if not exists(select 1 from public.profiles where id=auth.uid()) then perform pg_advisory_xact_lock(77);
  loop c:=upper(substr(translate(md5(gen_random_uuid()::text),'01','xy'),1,8)); exit when not exists(select 1 from public.profiles where code=c); end loop;
  insert into public.profiles(id,name,code,avatar,admin) values(auth.uid(),public.good_name(p_name),c,greatest(0,least(11,coalesce(p_avatar,0))),not exists(select 1 from public.profiles)); end if;
 return public.me(); end $$;
create or replace function public.set_profile(p_name text,p_avatar int) returns json language plpgsql security definer set search_path='' as $$
 begin perform public.self(); update public.profiles set name=public.good_name(p_name),avatar=greatest(0,least(11,p_avatar)) where id=auth.uid(); return public.me(); end $$;
create or replace function public.ping() returns void language sql security definer set search_path='' as $$ update public.profiles set seen=now() where id=auth.uid() $$;

create or replace function public.send(p_room uuid,p_body text) returns bigint language plpgsql security definer set search_path='' as $$
 declare p public.profiles:=public.self(); r public.rooms; o uuid; last public.messages; n bigint; w boolean; begin
 perform 1 from public.profiles where id=p.id for update;
 if p.banned_until>now() then raise exception 'banned'; end if;
 select * into r from public.rooms where id=p_room; if r.id is null or not public.in_room(p_room) then raise exception 'no_room'; end if; w:=r.kind='world';
 p_body:=btrim(regexp_replace(coalesce(p_body,''),'\n{3,}',E'\n\n','g')); if char_length(p_body) not between 1 and 500 then raise exception 'length'; end if;
 select * into last from public.messages where who=p.id order by at desc limit 1;
 if last.at>now()-(case when w then interval '3 seconds' else interval '700 milliseconds' end) or (select count(*) from public.messages where who=p.id and at>now()-interval '1 minute')>=(case when w then 12 else 40 end) then raise exception 'slow'; end if;
 if w and last.room=p_room and last.body=p_body and last.at>now()-interval '1 minute' then raise exception 'repeat'; end if;
 if r.kind='dm' then select who into o from public.members where room=p_room and who<>p.id; if o is null or not public.are_friends(p.id,o) or public.any_block(p.id,o) then raise exception 'not_friends'; end if; end if;
 if w and (p_body~*'(https?:|www\.|t\.me|wa\.me|\m[a-z0-9-]+\.(com|ru|kg|kz|net|org|me|gg|io|xyz|link|site|info|app|su)\M)' or p_body~'(\d[\s\-().]*){9,}' or p_body~'@\w{4,}') then raise exception 'link'; end if;
 insert into public.messages(room,who,body) values(p_room,p.id,public.clean(p_body)) returning id into n;
 update public.members set read_id=n where room=p_room and who=p.id; update public.profiles set seen=now() where id=p.id;
 if w and random()<.02 then delete from public.messages where room=p_room and at<now()-interval '7 days'; end if;
 return n; end $$;
create or replace function public.history(p_room uuid,p_after bigint default 0,p_before bigint default null) returns json language plpgsql stable security definer set search_path='' as $$
 begin if not public.in_room(p_room) then raise exception 'no_room'; end if;
 return(select coalesce(json_agg(x order by x.id),'[]') from(select m.id,m.who,m.body,m.at,p.name,p.avatar from public.messages m join public.profiles p on p.id=m.who where m.room=p_room and not m.hidden and m.id>p_after and(p_before is null or m.id<p_before) and not public.has_blocked(m.who) order by m.id desc limit 50)x); end $$;
create or replace function public.mark_read(p_room uuid) returns void language sql security definer set search_path='' as $$ update public.members set read_id=coalesce((select max(id) from public.messages where room=p_room),0) where room=p_room and who=auth.uid() $$;
create or replace function public.my_rooms() returns json language sql stable security definer set search_path='' as $$
 select coalesce(json_agg(x order by x.at desc),'[]') from(select r.id,r.kind,case when r.kind='dm' then o.name else r.name end as name,o.id as other,o.avatar,o.seen>now()-interval '2 minutes' as online,l.body as last,coalesce(l.at,r.created) as at,r.owner=auth.uid() as mine,
 (select count(*) from public.messages q where q.room=r.id and q.id>m.read_id and q.who<>auth.uid() and not q.hidden) as unread,(select count(*) from public.members z where z.room=r.id) as people
 from public.members m join public.rooms r on r.id=m.room left join public.members om on r.kind='dm' and om.room=r.id and om.who<>auth.uid() left join public.profiles o on o.id=om.who
 left join lateral(select body,at from public.messages where room=r.id and not hidden order by id desc limit 1)l on true
 where m.who=auth.uid() and(r.kind='group' or(o.id is not null and not public.has_blocked(o.id))))x $$;

create or replace function public.my_friends() returns json language sql stable security definer set search_path='' as $$
 select coalesce(json_agg(x order by x.ok,x.online desc,x.name),'[]') from(select p.id,p.name,p.avatar,f.ok,(f.by_a=(f.a=auth.uid())) as sent,f.ok and p.seen>now()-interval '2 minutes' as online from public.friends f join public.profiles p on p.id=case when f.a=auth.uid() then f.b else f.a end where auth.uid() in(f.a,f.b))x $$;
create or replace function public.add_friend(p_code text default null,p_id uuid default null) returns text language plpgsql security definer set search_path='' as $$
 declare u uuid:=(public.self()).id; o uuid; f public.friends; begin
 select id into o from public.profiles where id=p_id or(p_id is null and code=upper(btrim(p_code))); if o is null then raise exception 'not_found'; end if; if o=u then raise exception 'yourself'; end if;
 if public.any_block(u,o) then raise exception 'not_found'; end if;
 select * into f from public.friends where a=least(u,o) and b=greatest(u,o);
 if f.a is not null then if f.ok or f.by_a=(f.a=u) then return case when f.ok then 'friends' else 'sent' end; end if; update public.friends set ok=true where a=f.a and b=f.b; return 'friends'; end if;
 if(select count(*) from public.friends where not ok and((a=u and by_a)or(b=u and not by_a)))>=20 then raise exception 'slow'; end if;
 insert into public.friends(a,b,by_a) values(least(u,o),greatest(u,o),u<o); return 'sent'; end $$;
create or replace function public.accept_friend(p_id uuid) returns void language sql security definer set search_path='' as $$ update public.friends set ok=true where a=least(auth.uid(),p_id) and b=greatest(auth.uid(),p_id) and by_a<>(a=auth.uid()) $$;
create or replace function public.remove_friend(p_id uuid) returns void language sql security definer set search_path='' as $$ delete from public.friends where a=least(auth.uid(),p_id) and b=greatest(auth.uid(),p_id) $$;
create or replace function public.open_dm(p_id uuid) returns uuid language plpgsql security definer set search_path='' as $$
 declare u uuid:=(public.self()).id; k text:=least(u,p_id)||':'||greatest(u,p_id); r uuid; begin if not public.are_friends(u,p_id) then raise exception 'not_friends'; end if;
 insert into public.rooms(kind,dm_key) values('dm',k) on conflict(dm_key) do nothing; select id into r from public.rooms where dm_key=k; insert into public.members(room,who) values(r,u),(r,p_id) on conflict do nothing; return r; end $$;
create or replace function public.make_group(p_name text,p_ids uuid[]) returns uuid language plpgsql security definer set search_path='' as $$
 declare u uuid:=(public.self()).id; r uuid; x uuid; begin if coalesce(cardinality(p_ids),0) not between 1 and 30 then raise exception 'length'; end if;
 if(select count(*) from public.rooms where owner=u and kind='group')>=20 then raise exception 'slow'; end if;
 insert into public.rooms(kind,name,owner) values('group',public.good_name(p_name),u) returning id into r; insert into public.members(room,who) values(r,u);
 foreach x in array p_ids loop if not public.are_friends(u,x) then raise exception 'not_friends'; end if; insert into public.members(room,who) values(r,x) on conflict do nothing; end loop; return r; end $$;
create or replace function public.leave_group(p_room uuid) returns void language plpgsql security definer set search_path='' as $$
 begin delete from public.members m using public.rooms r where r.id=m.room and r.kind='group' and m.room=p_room and m.who=auth.uid(); delete from public.rooms r where r.id=p_room and r.kind='group' and not exists(select 1 from public.members where room=p_room); end $$;

create or replace function public.block(p_id uuid,p_on boolean) returns void language plpgsql security definer set search_path='' as $$
 declare u uuid:=(public.self()).id; begin if p_id=u then return; end if; if p_on then insert into public.blocks values(u,p_id) on conflict do nothing; perform public.remove_friend(p_id); else delete from public.blocks where who=u and whom=p_id; end if; end $$;
create or replace function public.my_blocks() returns json language sql stable security definer set search_path='' as $$ select coalesce(json_agg(json_build_object('id',p.id,'name',p.name,'avatar',p.avatar) order by p.name),'[]') from public.blocks b join public.profiles p on p.id=b.whom where b.who=auth.uid() $$;
-- Three different people report a message: it disappears. Three such messages in a day: a day of silence.
create or replace function public.report(p_msg bigint) returns void language plpgsql security definer set search_path='' as $$
 declare u uuid:=(public.self()).id; m public.messages; begin select * into m from public.messages where id=p_msg; if m.id is null or m.who=u or not public.in_room(m.room) then return; end if;
 if(select count(*) from public.reports where who=u and at>now()-interval '1 day')>=20 then raise exception 'slow'; end if;
 insert into public.reports(msg,who) values(p_msg,u) on conflict do nothing;
 if not m.hidden and(select count(*) from public.reports where msg=p_msg)>=3 then update public.messages set hidden=true where id=p_msg;
  if(select count(*) from public.messages x where x.who=m.who and x.hidden and x.at>now()-interval '1 day' and(select count(*) from public.reports where msg=x.id)>=3)>=3 then update public.profiles set banned_until=greatest(coalesce(banned_until,now()),now()+interval '1 day') where id=m.who and not admin; end if; end if; end $$;
create or replace function public.delete_message(p_msg bigint) returns void language plpgsql security definer set search_path='' as $$
 declare p public.profiles:=public.self(); begin update public.messages set hidden=true where id=p_msg and(who=p.id or(p.admin and room='00000000-0000-0000-0000-000000000001')); end $$;
create or replace function public.ban(p_id uuid,p_hours int) returns void language plpgsql security definer set search_path='' as $$
 begin if not(public.self()).admin then raise exception 'no_auth'; end if; update public.profiles set banned_until=now()+make_interval(hours=>greatest(0,least(8760,p_hours))) where id=p_id and not admin;
 if p_hours>0 then update public.messages set hidden=true where who=p_id and room='00000000-0000-0000-0000-000000000001' and at>now()-interval '1 day'; end if; end $$;
create or replace function public.delete_me() returns void language sql security definer set search_path='' as $$ delete from auth.users where id=auth.uid() $$;

do $$ declare f record; begin
 for f in select p.oid::regprocedure s,p.proname n from pg_proc p where pronamespace='public'::regnamespace and proname=any(array['in_room','has_blocked','clean','good_name','self','are_friends','any_block','me','start','set_profile','ping','send','history','mark_read','my_rooms','my_friends','add_friend','accept_friend','remove_friend','open_dm','make_group','leave_group','block','my_blocks','report','delete_message','ban','delete_me']) loop
  execute format('revoke all on function %s from public,anon,authenticated',f.s);
  if f.n<>all(array['clean','good_name','self','are_friends','any_block']) then execute format('grant execute on function %s to authenticated',f.s); end if; end loop;
 for f in select unnest(array['messages','friends']) t loop if not exists(select 1 from pg_publication_tables where pubname='supabase_realtime' and schemaname='public' and tablename=f.t) then execute format('alter publication supabase_realtime add table public.%I',f.t); end if; end loop; end $$;
notify pgrst,'reload schema';
