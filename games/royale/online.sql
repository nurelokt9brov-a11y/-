-- Storm Isle online: friends in one squad and real people in one match. Needs chat/setup.sql first. Safe to run again.
alter table public.profiles add column if not exists look int not null default 0;
create table if not exists public.parties(id uuid primary key default gen_random_uuid(), host uuid not null references public.profiles on delete cascade, created timestamptz not null default now());
create table if not exists public.party_members(party uuid references public.parties on delete cascade, who uuid references public.profiles on delete cascade, by_who uuid references public.profiles on delete set null, ok boolean not null default false, created timestamptz not null default now(), primary key(party,who));
create unique index if not exists party_one on public.party_members(who) where ok;
create table if not exists public.matches(id uuid primary key default gen_random_uuid(), mode text not null check(mode in('solo','squad','rush')), seed int not null default floor(random()*2000000000), starts timestamptz not null default now()+interval '15 seconds');
create table if not exists public.match_players(match uuid references public.matches on delete cascade, who uuid references public.profiles on delete cascade, slot int not null, team int not null, primary key(match,who), unique(match,slot));
create index if not exists match_players_who on public.match_players(who);
do $$ declare t text; begin foreach t in array array['parties','party_members','matches','match_players'] loop
 execute format('alter table public.%I enable row level security',t); execute format('revoke all on public.%I from anon,authenticated',t); end loop; end $$;
-- An invitation reaches the invited person live; they see only rows about themselves
grant select on public.party_members to authenticated;
drop policy if exists read_own_party on public.party_members;
create policy read_own_party on public.party_members for select to authenticated using(who=auth.uid());

create or replace function public.can_join_topic(t text) returns boolean language sql stable security definer set search_path='' as $$
 select case split_part(t,':',1) when 'party' then exists(select 1 from public.party_members where party::text=split_part(t,':',2) and who=auth.uid() and ok)
 when 'match' then exists(select 1 from public.match_players where match::text=split_part(t,':',2) and who=auth.uid()) else false end $$;
drop policy if exists storm_receive on realtime.messages;
create policy storm_receive on realtime.messages for select to authenticated using(extension in('broadcast','presence') and public.can_join_topic((select realtime.topic())));
drop policy if exists storm_send on realtime.messages;
create policy storm_send on realtime.messages for insert to authenticated with check(extension in('broadcast','presence') and public.can_join_topic((select realtime.topic())));

create or replace function public.set_look(p_look int) returns void language sql security definer set search_path='' as $$ update public.profiles set look=greatest(0,least(999,p_look)) where id=auth.uid() $$;
create or replace function public.my_party() returns json language sql stable security definer set search_path='' as $$
 select json_build_object('id',(select party from public.party_members where who=auth.uid() and ok),
 'host',(select p.host from public.parties p join public.party_members m on m.party=p.id where m.who=auth.uid() and m.ok),
 'members',(select coalesce(json_agg(json_build_object('id',f.id,'name',f.name,'avatar',f.avatar,'look',f.look,'ok',m.ok) order by m.ok desc,m.created),'[]') from public.party_members m join public.profiles f on f.id=m.who where m.party=(select party from public.party_members where who=auth.uid() and ok) and(m.ok or m.created>now()-interval '2 minutes')),
 'invites',(select coalesce(json_agg(json_build_object('party',m.party,'name',f.name) order by m.created desc),'[]') from public.party_members m join public.profiles f on f.id=m.by_who where m.who=auth.uid() and not m.ok and m.created>now()-interval '2 minutes')) $$;
create or replace function public.party_leave() returns void language plpgsql security definer set search_path='' as $$
 declare u uuid:=(public.self()).id; p uuid; n uuid; begin delete from public.party_members where who=u and ok returning party into p; if p is null then return; end if;
 select who into n from public.party_members where party=p and ok order by created limit 1; if n is null then delete from public.parties where id=p; else update public.parties set host=n where id=p and host=u; end if; end $$;
create or replace function public.party_invite(p_id uuid) returns uuid language plpgsql security definer set search_path='' as $$
 declare u uuid:=(public.self()).id; p uuid; begin if not public.are_friends(u,p_id) then raise exception 'not_friends'; end if;
 select party into p from public.party_members where who=u and ok;
 if p is null then insert into public.parties(host) values(u) returning id into p; insert into public.party_members(party,who,by_who,ok) values(p,u,u,true); end if;
 perform 1 from public.parties where id=p for update;
 if(select count(*) from public.party_members where party=p and ok)>=4 then raise exception 'party_full'; end if;
 insert into public.party_members(party,who,by_who) values(p,p_id,u) on conflict(party,who) do update set created=now(),by_who=u where not public.party_members.ok; return p; end $$;
create or replace function public.party_answer(p_party uuid,p_yes boolean) returns void language plpgsql security definer set search_path='' as $$
 declare u uuid:=(public.self()).id; begin perform 1 from public.parties where id=p_party for update;
 if not p_yes then delete from public.party_members where party=p_party and who=u and not ok; return; end if;
 if not exists(select 1 from public.party_members where party=p_party and who=u and not ok and created>now()-interval '2 minutes') then raise exception 'no_room'; end if;
 if(select count(*) from public.party_members where party=p_party and ok)>=4 then raise exception 'party_full'; end if;
 perform public.party_leave(); update public.party_members set ok=true,created=now() where party=p_party and who=u; end $$;
create or replace function public.party_kick(p_id uuid) returns void language plpgsql security definer set search_path='' as $$
 declare u uuid:=(public.self()).id; begin delete from public.party_members m using public.parties p where p.id=m.party and p.host=u and m.who=p_id and p_id<>u; end $$;

-- At most 6 real people in a match and 16 in all matches at once: the free plan carries 100 live messages a second
create or replace function public.match_find(p_mode text,p_with uuid[] default '{}') returns uuid language plpgsql security definer set search_path='' as $$
 declare u uuid:=(public.self()).id; g uuid[]; m uuid; n int; t int; x uuid; begin
 if p_mode not in('solo','squad','rush') then raise exception 'other'; end if; perform pg_advisory_xact_lock(78);
 delete from public.matches where starts<now()-interval '1 hour'; delete from public.parties where created<now()-interval '1 day';
 select array_agg(who order by who<>u,who) into g from(select u as who union select b.who from public.party_members a join public.party_members b on b.party=a.party and b.ok join public.parties p on p.id=a.party where a.who=u and a.ok and p.host=u and b.who=any(p_with))q;
 n:=cardinality(g); if n>1 and p_mode='solo' then p_mode:='squad'; end if;
 delete from public.match_players k using public.matches z where z.id=k.match and k.who=any(g);
 if(select count(*) from public.match_players k join public.matches z on z.id=k.match where z.starts>now()-interval '6 minutes')+n>16 then raise exception 'full'; end if;
 select z.id into m from public.matches z where z.mode=p_mode and z.starts>now()+interval '4 seconds' and(select count(*) from public.match_players where match=z.id)+n<=6 order by z.starts limit 1;
 if m is null then insert into public.matches(mode) values(p_mode) returning id into m; end if;
 select coalesce(max(team),-1)+1 into t from public.match_players where match=m;
 if p_mode='rush' then select case when count(*) filter(where team=0)<=count(*) filter(where team=1) then 0 else 1 end into t from public.match_players where match=m; end if;
 foreach x in array g loop insert into public.match_players(match,who,slot,team) values(m,x,(select coalesce(max(slot),-1)+1 from public.match_players where match=m),t); if p_mode='solo' then t:=t+1; end if; end loop;
 return m; end $$;
create or replace function public.match_get(p_id uuid) returns json language sql stable security definer set search_path='' as $$
 select json_build_object('id',z.id,'mode',z.mode,'seed',z.seed,'wait',extract(epoch from z.starts-now()),'load',(select count(*) from public.match_players k join public.matches y on y.id=k.match where y.starts>now()-interval '6 minutes'),
 'players',(select json_agg(json_build_object('id',f.id,'name',f.name,'look',f.look,'slot',k.slot,'team',k.team) order by k.slot) from public.match_players k join public.profiles f on f.id=k.who where k.match=z.id))
 from public.matches z where z.id=p_id and exists(select 1 from public.match_players where match=p_id and who=auth.uid()) $$;
create or replace function public.match_leave() returns void language sql security definer set search_path='' as $$ delete from public.match_players k using public.matches z where z.id=k.match and k.who=auth.uid() and z.starts>now()+interval '2 seconds' $$;
do $$ declare f record; begin
 for f in select p.oid::regprocedure s from pg_proc p where pronamespace='public'::regnamespace and proname=any(array['can_join_topic','set_look','my_party','party_leave','party_invite','party_answer','party_kick','match_find','match_get','match_leave']) loop
  execute format('revoke all on function %s from public,anon,authenticated',f.s); execute format('grant execute on function %s to authenticated',f.s); end loop;
 if not exists(select 1 from pg_publication_tables where pubname='supabase_realtime' and schemaname='public' and tablename='party_members') then alter publication supabase_realtime add table public.party_members; end if; end $$;
notify pgrst,'reload schema';
