/* Storm Isle online. One phone (the host) moves the bots and the zone; every player moves their own hero and owns their own health.
   Players send to the host, the host sends one picture of the match to everyone. If the host leaves, the next player takes over. */
const NET=(()=>{
const URL_='https://ourutndvrayfkssknqfx.supabase.co',KEY_='sb_publishable_6UhoQ40tYfLcGB6z0RdUTQ_RXnKxe36'; /* publishable: made to be public, online.sql guards the data */
let db,uid=null,mine,party={id:null,members:[],invites:[]},pc=null,here={},finding=0,noteT,opening=null,friends=null,want=false,code='',met=[],asked=new Set(),link=(/[#&]add=([A-Za-z0-9]{8})/.exec(location.hash)||[])[1];
const note=t=>{const e=$('note');e.textContent=t;e.hidden=false;clearTimeout(noteT);noteT=setTimeout(()=>e.hidden=true,3000)};
const el=(tag,cls,text,on)=>{const e=document.createElement(tag);if(cls)e.className=cls;if(text!==undefined)e.textContent=text;if(on)e.onclick=async()=>{e.disabled=true;try{await on()}catch(x){oops(x)}e.disabled=false};return e};
const oops=e=>{console.warn('net',e&&e.message);note(T(e&&/full/.test(e.message)?'full':e&&/not_found|yourself/.test(e.message)?'noCode':'lost'))};
async function rpc(n,a){const r=await db.rpc(n,a);if(r.error)throw new Error(r.error.message);return r.data}
const lib=()=>window.supabase?Promise.resolve():new Promise((y,n)=>{const s=document.createElement('script');s.src='https://cdn.jsdelivr.net/npm/@supabase/supabase-js@2.57.4/dist/umd/supabase.min.js';s.onload=y;s.onerror=()=>n(new Error('lib'));document.head.append(s)});
const known=()=>{try{return!!localStorage.getItem('sb-ourutndvrayfkssknqfx-auth-token')||location.protocol==='file:'}catch(e){return false}};
const connect=()=>opening=opening||(async()=>{await lib();db=db||supabase.createClient(URL_,KEY_,{realtime:{params:{eventsPerSecond:20}}});const{data}=await db.auth.getSession(),s=data.session;if(!s){uid=null;return false}if(uid===s.user.id)return true;
 const me_=await rpc('me');if(!me_)return false;uid=s.user.id;code=me_.code;await db.realtime.setAuth();look();if(mine)db.removeChannel(mine);
 mine=db.channel('inv:'+uid);for(const event of['INSERT','UPDATE'])mine.on('postgres_changes',{event,schema:'public',table:'party_members',filter:'who=eq.'+uid},()=>refresh());mine.on('postgres_changes',{event:'*',schema:'public',table:'friends'},()=>pull());mine.subscribe();
 if(S.on===undefined){S.on=true;save()}await refresh();if(link){const c=link;link=null;history.replaceState(null,'',location.pathname);add({p_code:c}).catch(oops)}else await pull();return true})().finally(()=>opening=null);
const look=()=>{if(uid)rpc('set_look',{p_look:S.skin*10+S.gs}).then(()=>pc&&pc.state==='joined'&&pc.send({type:'broadcast',event:'sync',payload:{}})).catch(()=>{})};
/* ---------- friends ---------- */
let asks=0;async function pull(){friends=await rpc('my_friends').catch(()=>friends||[]);const n=friends.filter(f=>!f.ok&&!f.sent).length;$('bSquad').classList.toggle('new',n>0);if(n>asks&&mode!=='play'){note(T('wants',friends.find(f=>!f.ok&&!f.sent).name));tone(660,.2,.3,'square',990)}asks=n;if(shop.v==='squad')sheet()}
async function add(a){const x=await rpc('add_friend',a);if(a.p_id)asked.add(a.p_id);note(T(x==='sent'?'asked':'party')+' ✓');await pull()}
const inp=document.createElement('input');inp.maxLength=8;inp.autocomplete='off';inp.spellcheck=false;inp.setAttribute('autocapitalize','characters');inp.onblur=()=>setTimeout(()=>shop.v==='squad'&&sheet(),250);inp.onkeydown=e=>{if(e.key==='Enter')send()};
async function send(){const v=inp.value.trim();if(!v)return inp.focus();try{await add({p_code:v});inp.value='';inp.blur()}catch(e){oops(e)}}
async function share(){const u='https://nurelokt9brov-a11y.github.io/-/games/royale/#add='+code;try{if(navigator.share)await navigator.share({title:'Storm Isle',text:'Storm Isle · '+T('myCode')+': '+code,url:u});else{await navigator.clipboard.writeText(u);note('✓ '+code)}}catch(e){}}
/* ---------- squad of friends ---------- */
async function refresh(){if(!uid)return;try{const old=party.id;party=await rpc('my_party');if(party.id!==old){if(pc)db.removeChannel(pc);pc=null;here={};if(party.id)joinParty(party.id)}invite();pals();if(shop.v==='squad')sheet()}catch(e){console.warn(e)}}
function joinParty(id){const c=pc=db.channel('party:'+id,{config:{private:true,presence:{key:uid},broadcast:{self:false}}});
 c.on('presence',{event:'sync'},()=>{if(pc!==c)return;here=c.presenceState();pals();if(shop.v==='squad')sheet()}).on('broadcast',{event:'sync'},()=>refresh()).on('broadcast',{event:'go'},p=>{if(mode!=='play'&&p.payload&&typeof p.payload.m==='string'){if(mode==='end')lobby();join(p.payload.m)}});
 c.subscribe(s=>{if(s==='SUBSCRIBED'){c.track({at:Date.now()});c.send({type:'broadcast',event:'sync',payload:{}})}})}
const tell=()=>pc&&pc.state==='joined'?pc.send({type:'broadcast',event:'sync',payload:{}}):0;
const friendsIn=()=>party.members.filter(m=>m.ok&&m.id!==uid&&here[m.id]);
/* Friends stand next to your hero */
function pals(){if(mode!=='lobby'||!hero)return;for(const m of men.filter(m=>m.pal)){scene.remove(m.g);men.splice(men.indexOf(m),1)}
 friendsIn().slice(0,3).forEach((p,i)=>{const[s,g]=lookOf(p.look),m=newMan(SK[s],true,p.name);m.gun.userData.c=GS[g][0];Object.assign(m,{pal:true,x:hero.x+[1.15,-1.5,2.2][i],z:hero.z-[.9,1.1,2][i],air:false,yaw:[-.45,.35,-.5][i],gr:true});m.y=height(m.x,m.z);m.can.visible=false;gunMesh(m.gun,'rifle');tag(m,p.name);men.push(m)})}
function invite(){const v=party.invites[0],b=$('inv');b.hidden=!v||mode==='play'||finding>0;if(!v)return;b.firstChild.textContent=T('inv',v.name);$('iY').textContent=T('join');$('iN').textContent=T('no');
 const answer=yes=>async()=>{b.hidden=true;party.invites=[];try{await rpc('party_answer',{p_party:v.party,p_yes:yes});await refresh();if(yes&&mode==='end')lobby()}catch(e){oops(e)}};$('iY').onclick=answer(true);$('iN').onclick=answer(false);if(invite.k!==v.party&&!b.hidden)tone(660,.2,.3,'square',990);invite.k=v.party;clearTimeout(invite.t);invite.t=setTimeout(()=>b.hidden=true,110000)}
async function squad(){if(!inside){open('https://nurelokt9brov-a11y.github.io/-/games/royale/','_blank','noopener');return}try{if(!await connect()){want=false;note(T('login'));chat();return}}catch(e){return oops(e)}
 shop.v='squad';$('set').hidden=false;$('set').classList.add('half');sheet();await pull();await refresh()}
function sheet(){if(document.activeElement===inp)return;const box=$('set').firstElementChild,top=el('div','top'),x=el('button','',T('close'),()=>{$('set').hidden=true;$('set').classList.remove('half');shop.v=null});x.id='x2';top.append(el('h2','',T('party')),x);const out=[top],host=party.host===uid,all=friends||[];
 const row=(name,...b)=>{const r=el('div','pl');r.append(el('span','',name),...b.filter(Boolean));return r};
 for(const f of all)if(!f.ok&&!f.sent)out.push(row('★ '+f.name,el('button','go',T('ok'),async()=>{await rpc('accept_friend',{p_id:f.id});await pull()}),el('button','','✕',async()=>{await rpc('remove_friend',{p_id:f.id});await pull()})));
 for(const m of party.members)if(m.id!==uid)out.push(row((m.ok?(here[m.id]?'🟢 ':'⚪ '):'… ')+m.name+(m.id===party.host?' · '+T('lead'):''),host&&m.ok&&el('button','','✕',async()=>{await rpc('party_kick',{p_id:m.id});tell();await refresh()})));
 if(party.members.filter(m=>m.ok).length>1)out.push(row('',el('button','',T('leaveP'),async()=>{await rpc('party_leave');tell();await refresh()})));
 const inP=new Set(party.members.map(m=>m.id));for(const f of all)if(f.ok&&!inP.has(f.id))out.push(row((f.online?'🟢 ':'⚪ ')+f.name,el('button','go',T('invite'),async()=>{await rpc('party_invite',{p_id:f.id});note(T('sent')+': '+f.name);await refresh()})));
 if(!friends)out.push(el('p','','…'));
 const kn=new Set(all.map(f=>f.id));for(const p of met)if(!kn.has(p.id)&&!asked.has(p.id))out.push(row('★ '+p.name,el('button','',T('add'),()=>add({p_id:p.id}))));
 inp.placeholder=T('hisCode');inp.setAttribute('aria-label',T('hisCode'));const ln=el('div','pl');ln.append(inp,el('button','go',T('add'),send));out.push(ln);
 out.push(row(T('myCode')+': '+code,el('button','',T('share'),share)));for(const f of all)if(!f.ok&&f.sent)out.push(row('… '+f.name));box.replaceChildren(...out)}
/* ---------- finding people ---------- */
async function play(){if(finding)return;if(!S.on||!inside)return start();
 try{if(!await connect()){want=true;note(T('login'));chat();return}if(mode==='end')lobby();if(party.id&&party.host!==uid&&here[party.host])return note(T('waitL'));
  const id=await rpc('match_find',{p_mode:S.mode,p_with:friendsIn().map(m=>m.id)});if(pc&&pc.state==='joined')pc.send({type:'broadcast',event:'go',payload:{m:id}});join(id)}catch(e){oops(e);start()}}
async function join(id){const run=finding=Date.now();let g=null,end=0,ask=0;$('inv').hidden=true;$('set').hidden=true;$('set').classList.remove('half');shop.v=null;$('find').hidden=false;$('fT').textContent=T('find');$('fP').textContent='';$('fN').textContent='…';$('fX').textContent=T('bots');$('fX').hidden=false;
 const stop=()=>{finding=0;$('find').hidden=true};$('fX').onclick=()=>{stop();rpc('match_leave').catch(()=>{});start()};
 try{for(;;){if(finding!==run)return;const now=Date.now();if(!g||now>ask){g=await rpc('match_get',{p_id:id});if(finding!==run)return;if(!g)throw new Error('lost');end=Date.now()+g.wait*1000;ask=Date.now()+2500}
   const left=Math.max(0,Math.ceil((end-Date.now())/1000));$('fN').textContent=left;$('fP').textContent='★ '+g.players.map(p=>p.name).join(' · ');$('fX').hidden=left<3;if(end-Date.now()<=0)break;await new Promise(y=>setTimeout(y,250))}
  await new Promise(y=>setTimeout(y,300));g=await rpc('match_get',{p_id:id});if(finding!==run)return;stop();if(!g||g.players.length<2)return start();match(g)}catch(e){if(finding===run){stop();oops(e);start()}}}
/* ---------- the match ---------- */
const now=()=>performance.now()/1000,GUN=Object.keys(W),r1=v=>Math.round(v*10)/10;
function match(g){const slot={};let out=[],n=0,acc=0,t0,chD,ups={},left=false,cut=0;const L=Math.max(g.load||0,g.players.length),gap=1/clamp(70/(3*L-2),1.4,5);
 met=g.players.filter(p=>p.id!==uid);g.me=uid;g.host=false;g.ep=0;g.last=0;const heard={};
 const chan=(k,cb)=>{const c=db.channel('match:'+g.id+':'+k,{config:{private:true,broadcast:{self:false}}});if(cb)c.on('broadcast',{event:'m'},p=>{if(!left&&p.payload)try{cb(p.payload)}catch(e){console.warn(e)}});c.subscribe();return c};
 const put=(c,payload)=>c&&c.state==='joined'?(c.send({type:'broadcast',event:'m',payload}),true):false;
 const people=()=>men.filter(m=>m.real&&!m.bot&&!m.gone);
 g.nid=()=>me.i+'_'+n++;g.ev=(...a)=>{out.push([me.i,a]);if(out.length>400)out.splice(0,200)};
 const state=a=>[a.i,r1(a.x),r1(a.y),r1(a.z),Math.round(a.yaw*100)/100,r1(a.sp),(a.air?1:0)|(a.duck?2:0)|(a.dead?4:0)|(a.gr===false?8:0)|(a.bot?16:0),Math.max(0,Math.round(a.hp)),Math.round(a.ar),GUN.indexOf(wp(a)),a.car?cars.indexOf(a.car):-1];
 function take(q){const a=men[q[0]];if(!a||q.length<11||q.some(v=>!Number.isFinite(v)))return;const f=q[6];if(a===me){if(f&16&&!g.host)lost();return}if(own(a))return;if(f&16)a.bot=true;const t=now(),o=a.n,dtm=o?t-o.t:0;
  a.n={x:q[1],y:q[2],z:q[3],yaw:q[4],t,vx:o&&dtm>.05&&dtm<1.5?(q[1]-o.x)/dtm:0,vz:o&&dtm>.05&&dtm<1.5?(q[3]-o.z)/dtm:0};a.sp=q[5];a.air=!!(f&1);a.duck=!!(f&2);a.gr=!(f&8);a.hp=q[7];a.ar=q[8];a.can.visible=a.air;const w=GUN[q[9]];if(w&&w!==wp(a)){a.guns[a.cur]=w;gunMesh(a.gun,w)}a.car=cars[q[10]]||null;
  if(!(f&4)&&a.dead){a.dead=0;a.u.rotation.x=0;a.u.position.y=0;a.g.visible=true;a.x=q[1];a.y=q[2];a.z=q[3]}else if(f&4&&!a.dead){a.dead=.001;alive=men.filter(x=>!x.dead).length}}
 g.glide=(a,dt)=>{const p=a.n;if(!p||a.dead)return;const age=Math.min(now()-p.t,.5),x=p.x+p.vx*age,z=p.z+p.vz*age,k=Math.min(1,dt*9);if(Math.hypot(x-a.x,z-a.z)>14){a.x=x;a.z=z;a.y=p.y}a.x+=(x-a.x)*k;a.z+=(z-a.z)*k;a.y+=(p.y-a.y)*k;a.yaw+=wrap(p.yaw-a.yaw)*k;a.cool-=dt;
  if(a.car){const c=a.car;c.x=a.x;c.z=a.z;c.y=a.y-.32;c.yaw=a.yaw;const v=Math.hypot(p.vx,p.vz);c.v=v;place3(c);a.y=c.y+.32;for(const w of c.w)w[1].rotation.x+=v*dt/.42}};
 function act([src,e]){if(src===me.i||!Array.isArray(e))return;const[t,...v]=e,m=men[v[0]];switch(t){
  case's':{if(!m||own(m)||m.dead)return;const k=W[wp(m)];m.kick=1;m.fl.visible=true;m.fl.position.set(0,.02,k.l);m.flT=.05;gunSound(wp(m),Math.hypot(m.x-me.x,m.z-me.z));line(new THREE.Vector3(m.x+Math.sin(m.yaw)*.8,m.y+(m.duck?.85:1.3),m.z+Math.cos(m.yaw)*.8),new THREE.Vector3(+v[1],+v[2],+v[3]),0xffd9a0);if(g.host&&!m.bot)alert(m);return}
  case'h':if(m&&own(m)&&!m.air)hurt(m,clamp(+v[1]||0,0,260),men[v[2]],new THREE.Vector3(m.x,m.y+1.2,m.z),!!v[3]);return;
  case'd':if(m&&!own(m)&&!m.dead)die(m,men[v[1]]);return;
  case'i':if((W[v[1]]||['med','armor','nade','ammo'].includes(v[1]))&&items.length<700&&!items.some(i=>i.id===v[0]))drop(v[1],+v[2],+v[3],+v[4],Array.isArray(v[5])?v[5]:0,String(v[0]));return;
  case'r':{const i=items.find(i=>i.id===v[0]);if(i)remove(i,true);return}
  case'n':if(m&&!own(m)&&nades.length<30)toss(m,v.slice(1).map(Number));return;
  case'a':if(!airD)supply(+v[0],+v[1]);return;
  case'b':if(m&&m.real){m.gone=true;if(g.host)fill(m)}}}
 /* A player who left becomes a bot, so the fight goes on */
 function fill(m){if(m.bot||m===me)return;m.bot=true;m.car=null;m.up=0;m.mag=[W[wp(m)].m,0];m.guns=[wp(m),null];m.cur=0;m.goal=m.foe=null}
 function down(p){if(p.ep<g.ep||(p.ep===g.ep&&g.host&&p.h>me.i))return;if(g.host){g.host=false;for(const k in ups)db.removeChannel(ups[k]);ups={}}g.ep=p.ep;g.hostI=p.h;g.last=now();
  for(const e of p.e||[])act(e);if(left||mode!=='play')return;for(const q of p.m||[])take(q);if(left||mode!=='play')return;if(Math.abs(time-p.T)>.6)time=p.T;if(p.z){const was=zone.shr;[zone.x,zone.z,zone.r,zone.i,zone.t,zone.shr,zone.nx,zone.nz,zone.nr,zone.sx,zone.sz,zone.sr]=p.z;if(zone.shr&&!was)zoneSay()}if(p.sc)score=[+p.sc[0]||0,+p.sc[1]||0];if(p.bye){const o=men[p.h];if(o&&p.bye===1)o.gone=true;const c=people().filter(m=>m.i!==p.h);if(c[0]===me)lead(p.bye===1)}}
 function lead(gone){const o=men[g.hostI];g.host=true;g.ep++;g.hostI=me.i;const t=now();for(const p of people())heard[p.i]=t+2;for(const b of men)if(b.bot&&!b.dead){const w=wp(b);b.guns=[w,null];b.cur=0;b.mag=[W[w].m,0];if(time>25)b.up=0}if(gone&&o&&o!==me)fill(o);listen()}
 function listen(){for(const p of g.players)if(p.i!==me.i&&!men[p.i].bot&&!ups[p.i])ups[p.i]=chan(p.slot,q=>{if(!g.host||men[p.i].bot)return;heard[p.i]=now();for(const e of q.e||[])if(e[0]===p.i){out.push(e);act(e);if(left)return}if(!men[p.i].bot&&Array.isArray(q.s)&&q.s[0]===p.i)take(q.s.map((v,k)=>k===6?v&~16:v))})}
 g.begin=()=>{t0=now();g.last=t0+5;g.hostI=Math.min(...g.players.map(p=>p.i));for(const p of g.players)heard[p.i]=t0+5;chD=chan('d',p=>down(p));if(g.hostI===me.i){g.host=true;listen()}g.up=chan(g.players.find(p=>p.id===uid).slot);if(pc)pc.untrack()};
 const pack=x=>({ep:g.ep,h:me.i,T:+time.toFixed(2),m:men.map(state),z:[zone.x,zone.z,zone.r,zone.i,zone.t,zone.shr,zone.nx,zone.nz,zone.nr,zone.sx,zone.sz,zone.sr],sc:score,e:out,...x});
 g.tick=dt=>{const t=now();if(g.was&&t-g.was>1.5){g.last=t+3;for(const k in heard)heard[k]=t+3}g.was=t; /* the phone was asleep: listen first, decide later */
  acc+=dt;if(acc>=gap){acc=Math.min(acc-gap,gap);if(g.host?put(chD,pack()):put(g.up,{s:state(me),e:out}))out=[]}
  const on=chD.state==='joined';cut=on?0:cut+dt;if(cut>12){note(T('lost'));g.leave(true);return}
  if(g.host){for(const p of people())if(p!==me&&t-heard[p.i]>9){p.gone=true;fill(p)}}
  else if(on){const c=people().filter(m=>m.i!==g.hostI),k=c.indexOf(me);if(k>=0&&t-g.last>4+k*2.5)lead(true)}};
 function lost(){note(T('lost'));me.dead=me.dead||.001;endP=new Set(men.filter(x=>!x.dead).map(x=>x.team)).size;finish(Math.max(2,endP))}
 /* alone=true: the connection is gone, keep playing here with bots */
 g.leave=alone=>{if(left)return;left=true;document.removeEventListener('visibilitychange',hid);if(!alone){if(g.host)put(chD,pack({bye:1}));else{out.push([me.i,['b',me.i]]);put(g.up,{s:state(me),e:out})}}else for(const m of men)if(m.real&&m!==me)fill(m);N=null;const all=[chD,g.up,...Object.values(ups)];setTimeout(()=>all.forEach(c=>c&&db.removeChannel(c)),700);if(pc)setTimeout(()=>pc&&pc.track({at:Date.now()}),900)};
 /* A phone that is put away stops: hand the match over first */
 const hid=()=>{if(document.hidden&&g.host&&people().length>1){put(chD,pack({bye:2}));out=[];g.host=false;for(const k in ups)db.removeChannel(ups[k]);ups={};g.last=now()+3}};document.addEventListener('visibilitychange',hid);
 start(g)}
$('bSquad').onclick=squad;$('on').onclick=()=>{S.on=!S.on;save();texts();if(S.on&&inside)connect().then(ok=>{if(!ok){want=false;note(T('login'));chat()}}).catch(oops)};
texts();if(inside&&link&&!known()){note(T('login'));chat()}if(inside&&known())connect().then(()=>texts()).catch(e=>console.warn(e));
return{play,pals,look,back(){if(!inside)return;uid=uid&&known()?uid:null;connect().then(ok=>{texts();if(ok&&want){want=false;play()}}).catch(()=>{})},get uid(){return uid},get party(){return party}}})();
window.NET=NET;
