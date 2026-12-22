const $=i=>document.getElementById(i),KEY='stormisle1',PI=Math.PI,R=Math.random;
let S={lang:'en',snd:true,mus:true,sens:5,xp:0,skin:0};
try{Object.assign(S,JSON.parse(localStorage.getItem(KEY))||{})}catch(e){}if(!WORDS[S.lang])S.lang='en';
/* The picture is always 16:9. A phone held upright gets it turned by 90 degrees. */
let VW=1,VH=1,rot=false;
function fit(){const w=innerWidth,h=innerHeight;rot=h>w&&matchMedia('(pointer:coarse)').matches;const a=rot?h:w,b=rot?w:h;VW=Math.round(Math.min(a,b*16/9));VH=Math.round(VW*9/16);const s=$('stage').style;s.width=VW+'px';s.height=VH+'px';s.transform='translate(-50%,-50%)'+(rot?' rotate(90deg)':'')}
function at(e){const r=$('stage').getBoundingClientRect();return rot?[e.clientY-r.top,r.right-e.clientX]:[e.clientX-r.left,e.clientY-r.top]}
fit();
const save=()=>{try{localStorage.setItem(KEY,JSON.stringify(S))}catch(e){}};
const T=(k,a)=>WORDS[S.lang][2][k].replace('{}',a);
const level=()=>1+Math.floor(Math.sqrt(S.xp/60)),xpAt=l=>60*(l-1)*(l-1);
/* ---------- weapons ---------- */
const W={pistol:{d:19,r:.27,m:12,rg:75,s:.018,re:1.2,c:0xc9d2d8,l:.35},smg:{d:13,r:.085,m:32,rg:65,s:.036,re:1.6,c:0x5ad17a,l:.6},shotgun:{d:11,r:.85,m:6,rg:30,s:.075,n:8,re:2.1,c:0x4aa8ff,l:.85},rifle:{d:22,r:.12,m:30,rg:140,s:.016,re:1.9,c:0xb06bff,l:.95},sniper:{d:88,r:1.35,m:5,rg:320,s:.0015,re:2.4,z:3.6,c:0xffb52e,l:1.25}};
const RANK=['pistol','smg','shotgun','rifle','sniper'];
/* ---------- scene ---------- */
const scene=new THREE.Scene(),SKY=0x8fd6f2;scene.background=new THREE.Color(SKY);scene.fog=new THREE.Fog(SKY,70,270);
let gl;try{gl=new THREE.WebGLRenderer({canvas:$('gl'),antialias:true,powerPreference:'high-performance'})}catch(e){$('lv').textContent='WebGL?'}
const cam=new THREE.PerspectiveCamera(70,1,.1,700);
scene.add(new THREE.HemisphereLight(0xe8f6ff,0xa89a7c,.82));const sun=new THREE.DirectionalLight(0xffe6b8,.62);sun.position.set(60,90,-40);scene.add(sun);
const M=(c,o)=>new THREE.MeshLambertMaterial({color:c,flatShading:true,...o}),mc={},mat=c=>mc[c]||(mc[c]=M(c));
const O=new THREE.Object3D(),C=new THREE.Color();
function inst(geo,m,list,f){const q=new THREE.InstancedMesh(geo,m,list.length);list.forEach((e,i)=>{O.rotation.set(0,0,0);O.scale.set(1,1,1);const c=f(e,O);O.updateMatrix();q.setMatrixAt(i,O.matrix);if(c!==undefined)q.setColorAt(i,C.set(c))});q.frustumCulled=false;scene.add(q);return q}
const grain=(()=>{const c=document.createElement('canvas');c.width=c.height=128;const x=c.getContext('2d');x.fillStyle='#eee';x.fillRect(0,0,128,128);for(let i=0;i<1500;i++){x.fillStyle=R()<.5?'#d3d3cb':'#fff';x.fillRect(R()*128,R()*128,1+R()*2,2+R()*4)}const t=new THREE.CanvasTexture(c);t.wrapS=t.wrapT=THREE.RepeatWrapping;t.repeat.set(75,75);t.anisotropy=4;return t})();
{const n=110,g=new THREE.PlaneGeometry(SIZE,SIZE,n,n);g.rotateX(-PI/2);const p=g.attributes.position,cs=[];for(let i=0;i<p.count;i++){const x=p.getX(i),z=p.getZ(i),h=height(x,z);p.setY(i,h);const v=Math.sin(x*.21)*Math.cos(z*.17)*.05+(R()-.5)*.05;C.set(h<1.5?0xf3dd9a:h<2.2?0xc6cf74:h>9.5?0xa3a06a:0x86ad55);cs.push(C.r+v,C.g+v,C.b+v)}
 g.setAttribute('color',new THREE.Float32BufferAttribute(cs,3));g.computeVertexNormals();scene.add(new THREE.Mesh(g,new THREE.MeshLambertMaterial({vertexColors:true,map:grain})));
 const w=new THREE.Mesh(new THREE.CircleGeometry(620,40),new THREE.MeshLambertMaterial({color:0x2aa5c9,transparent:true,opacity:.86}));w.rotation.x=-PI/2;w.position.y=.35;scene.add(w);
 const bg=new THREE.BoxGeometry(1,1,1);inst(bg,M(0xffffff),boxes,([x,y,z,w,h,d,c],o)=>{o.position.set(x,y,z);o.scale.set(w,h,d);return c});
 const rg=new THREE.ConeGeometry(.72,1,4);rg.rotateY(PI/4);inst(rg,M(0xffffff),roofs,([x,y,z,w,d,c],o)=>{o.position.set(x,y,z);o.scale.set(w+1.4,2.3,d+1.4);return c});
 inst(new THREE.CylinderGeometry(.2,.32,1,6),M(0x83553a),trees,([x,y,z,s,k],o)=>{o.position.set(x,y+(k===2?2.4:1.2)*s,z);o.scale.set(s,(k===2?5.2:2.6)*s,s)});
 const con=trees.filter(t=>t[4]===0),rou=trees.filter(t=>t[4]===1),pal=trees.filter(t=>t[4]===2);
 for(const[y,r,h]of[[2.6,1.7,2.4],[4,1.25,2.2],[5.2,.8,1.8]])inst(new THREE.ConeGeometry(r,h,7),M(0x2f7d4b),con,([x,ty,z,s],o)=>{o.position.set(x,ty+y*s,z);o.scale.setScalar(s)});
 for(const[dx,y,r]of[[0,3.7,1.8],[.9,3,1.2],[-.9,3.2,1.25]])inst(new THREE.IcosahedronGeometry(r,1),M(0x5d9e35),rou,([x,ty,z,s],o)=>{o.position.set(x+dx*s,ty+y*s,z);o.scale.setScalar(s)});
 for(let k=0;k<5;k++)inst(new THREE.BoxGeometry(.5,.1,2.6),M(0x57a83c),pal,([x,ty,z,s],o)=>{const a=k*1.257;o.position.set(x+Math.sin(a)*1.2*s,ty+4.75*s,z+Math.cos(a)*1.2*s);o.rotation.set(.4,a,0,'YXZ');o.scale.setScalar(s)});
 inst(new THREE.DodecahedronGeometry(1,0),M(0x98a0a3),rocks,([x,y,z,s,a],o)=>{o.position.set(x,y+s*.2,z);o.rotation.set(a,a*2,0);o.scale.set(s,s*.85,s)});
 inst(new THREE.ConeGeometry(.22,.8,3),M(0x9acb4c),tufts,([x,y,z,s],o)=>{o.position.set(x,y+.25,z);o.scale.setScalar(s)})}
const clouds=[...Array(16)].map((_,i)=>{const g=new THREE.Group();for(let k=0;k<4;k++){const m=new THREE.Mesh(new THREE.IcosahedronGeometry(7+k%3*3,1),new THREE.MeshLambertMaterial({color:0xffffff,fog:false}));m.position.set(k*10-15,k%2*3,k%3*3);m.scale.y=.45;g.add(m)}const a=i/16*2*PI;g.position.set(Math.cos(a)*(230+i%3*60),85+i%4*14,Math.sin(a)*(230+i%3*60));scene.add(g);return g});
const wall=new THREE.Mesh(new THREE.CylinderGeometry(1,1,140,48,1,true),new THREE.MeshBasicMaterial({color:0x3f7bff,transparent:true,opacity:.17,side:THREE.DoubleSide,depthWrite:false,fog:false}));wall.position.y=50;scene.add(wall);
/* ---------- people ---------- */
const SK=[[0xe2542f,0x2c3a47,0x3a2320,1],[0x2f8fd0,0x26303c,0xe0b04a,2],[0x3f9a55,0x4a4030,0x1f1a1a,4],[0xf2c12e,0x33404f,0x7a3b1e,6],[0x8a4fc4,0x1f2430,0xf0f0f0,9],[0x1d232b,0x14181d,0xff5a36,13]],SKIN=[0xf0c39c,0xd79a6b,0x9a6240,0x6d432c];
const G={b:new THREE.BoxGeometry(1,1,1),h:new THREE.IcosahedronGeometry(.2,2),s:new THREE.CircleGeometry(.5,14)};G.s.rotateX(-PI/2);
const part=(p,c,x,y,z,w,h,d,g)=>{const m=new THREE.Mesh(g||G.b,mat(c));m.position.set(x,y,z);m.scale.set(w,h,d);p.add(m);return m};
const pivot=(p,x,y,z)=>{const g=new THREE.Group();g.position.set(x,y,z);p.add(g);return g};
const shadowM=new THREE.MeshBasicMaterial({color:0x1b2a18,transparent:true,opacity:.35,depthWrite:false});
function man([a,b,hair],sk){const g=new THREE.Group(),u=pivot(g,0,0,0),q={g,u};
 for(const s of[-1,1]){const l=pivot(u,s*.13,.86,0);part(l,b,0,-.22,0,.2,.46,.22);const k=pivot(l,0,-.43,0);part(k,b,0,-.18,0,.17,.4,.19);part(k,0x241d1b,0,-.38,.05,.19,.13,.32);q[s<0?'l0':'l1']=l;q[s<0?'k0':'k1']=k}
 const t=q.t=pivot(u,0,.86,0);part(t,a,0,.3,0,.48,.56,.27);part(t,b,0,.03,0,.44,.1,.28);q.vest=part(t,0x3b4a3a,0,.33,.02,.52,.4,.33);part(t,hair===0xff5a36?0xff5a36:0x6b5a3c,0,.34,-.23,.36,.44,.18);part(t,sk,0,.62,0,.13,.12,.13);
 const h=q.h=pivot(t,0,.8,0);part(h,sk,0,.02,0,1,1.14,1,G.h);part(h,hair,0,.12,-.035,1.09,.86,1.06,G.h);part(h,sk,0,-.01,.045,.88,.86,.9,G.h);for(const s of[-1,1]){part(h,0xffffff,s*.075,.03,.2,.07,.05,.03);part(h,0x1a1512,s*.075,.028,.215,.035,.045,.02);part(h,hair,s*.075,.075,.205,.085,.02,.03)}part(h,sk,0,-.02,.225,.04,.06,.05);part(h,0x8c3a30,0,-.095,.195,.085,.022,.03);
 for(const s of[-1,1]){const m=pivot(t,s*.3,.5,0);part(m,a,0,-.13,0,.15,.32,.17);const e=pivot(m,0,-.28,0);part(e,sk,0,-.12,0,.12,.28,.13);q[s<0?'a0':'a1']=m;q[s<0?'e0':'e1']=e}
 q.gun=pivot(t,-.14,.42,.42);q.fl=new THREE.Mesh(new THREE.IcosahedronGeometry(.13,0),new THREE.MeshBasicMaterial({color:0xfff0a0}));q.gun.add(q.fl);q.fl.visible=false;
 const c=q.can=pivot(g,0,4.3,0),d=new THREE.Mesh(new THREE.SphereGeometry(2.3,10,5,0,2*PI,0,PI/2.3),M(a,{side:THREE.DoubleSide}));d.scale.y=.75;c.add(d);for(const s of[-1,1])for(const e of[-1,1]){const r=part(c,0xffffff,s*.95,-1.35,e*.8,.025,3.4,.025);r.rotation.set(e*.5,0,-s*.55)}c.visible=false;
 q.sh=new THREE.Mesh(G.s,shadowM);g.add(q.sh);scene.add(g);return q}
function gunMesh(p,w){for(const c of[...p.children])if(c.userData.g)p.remove(c);const k=W[w],add=(...a)=>{const m=part(p,...a);m.userData.g=1;return m};add(0x2a3036,0,0,k.l/2-.1,.055,.09,k.l);add(0x15181b,0,-.12,.02,.05,.17,.08);if(w!=='pistol'){add(k.c,0,.0,.16,.07,.1,.28);add(0x15181b,0,-.13,.22,.05,.18,.08);add(0x4c3a2a,0,-.03,-.25,.05,.13,.26)}if(w==='sniper'||w==='rifle')add(0x15181b,0,.1,.12,.05,.06,.26)}
/* ---------- match state ---------- */
const NAMES='Falcon Nox Raven Tiger Echo Blaze Viper Luna Ghost Rocky Storm Pixel Shadow Bolt Kira Dune Frost Hawk Jade Rex Orion Zed Milo Cobra Ivy Ash Titan Wolf Sky'.split(' ');
let me,men=[],items=[],mode='lobby',paused=false,time=0,kills=0,alive=30,shake=0,yaw=0,pitch=-.1,zoom=false,fx=[],zone,msgT=0,takeIt=null,aliveT=0;
const PH=[[45,28,112,1],[32,24,64,2.5],[24,20,32,5],[18,16,13,8],[14,14,.5,13]];
function newMan(skin,bot,name){const q=man(skin,SKIN[Math.floor(R()*4)]);return{...q,x:0,y:0,z:0,vy:0,yaw:0,sp:0,hp:100,ar:0,guns:['pistol',null],cur:0,mag:[12,0],res:[60,0],cool:0,rel:0,med:bot?1:1,heal:0,air:true,ph:R()*6,bot,name,dead:0,think:R(),goal:null,foe:null,side:0,see:0,k:0,up:20+R()*50}}
const wp=a=>a.guns[a.cur];
function clear(){for(const a of men)scene.remove(a.g);for(const i of items)scene.remove(i.g);men=[];items=[];for(const f of fx)scene.remove(f.m);fx=[]}
function drop(type,x,y,z,am){const g=new THREE.Group(),w=W[type];if(w){gunMesh(g,type);g.children.forEach(c=>c.position.z-=.2);g.scale.setScalar(1.15)}else if(type==='med'){part(g,0xffffff,0,0,0,.42,.3,.24);part(g,0xe03a2a,0,0,.13,.24,.08,.02);part(g,0xe03a2a,0,0,.13,.08,.24,.02)}else if(type==='armor'){part(g,0x3f78c9,0,0,0,.42,.46,.2);part(g,0x2a5290,0,.02,.1,.26,.26,.06)}else{part(g,0x6b7a35,0,0,0,.42,.22,.26);part(g,0xffd02e,0,.12,0,.3,.05,.16)}
 const d=new THREE.Mesh(G.s,new THREE.MeshBasicMaterial({color:w?w.c:type==='med'?0xff6a5a:type==='armor'?0x5ab4ff:0xffd02e,transparent:true,opacity:.55,depthWrite:false}));d.position.y=-.42;d.scale.setScalar(1.5);g.add(d);g.position.set(x,y+.5,z);scene.add(g);items.push({type,x,y,z,g,am})}
function start(){clear();const a=R()*2*PI;me=newMan(SK[S.skin],false,'');me.x=Math.cos(a)*120;me.z=Math.sin(a)*120;me.y=95;yaw=Math.atan2(-me.x,-me.z);pitch=-.45;me.yaw=yaw;men=[me];
 NAMES.forEach((n,i)=>{const b=newMan([[0xc96a3a,0x3f7f8c,0x8a8f45,0xa44f6a,0x55677c,0xd0a13c][i%6],[0x39424c,0x4c3f33,0x2f3a2c][i%3],[0x2a1c16,0x6b4020,0xd8b060,0x111111][i%4]],true,n),t=TOWNS[i%7],q=8+R()*42,c=R()*2*PI;b.x=t[0]+Math.cos(c)*q;b.z=t[1]+Math.sin(c)*q;b.y=55+R()*75;b.can.visible=true;men.push(b)});
 me.can.visible=true;men.forEach(m=>gunMesh(m.gun,'pistol'));
 for(const[x,y,z]of spots){const r=R();drop(r<.2?'smg':r<.34?'shotgun':r<.5?'rifle':r<.57?'sniper':r<.73?'med':r<.87?'armor':'ammo',x,y,z)}
 for(const[x,z]of outs)drop(R()<.4?'ammo':R()<.5?'med':'smg',x,height(x,z),z);
 zone={x:0,z:0,r:205,i:0,t:PH[0][0],shr:false,nx:0,nz:0,nr:PH[0][2],sx:0,sz:0,sr:205};pick();
 time=kills=0;alive=30;zoom=false;mode='play';paused=false;aliveT=0;$('feed').innerHTML='';for(const i of['lobby','end'])$(i).hidden=true;$('hud').hidden=false;$('gear').hidden=false;say(T('drop'),4);hud();song()}
function pick(){const p=PH[zone.i],a=R()*2*PI,d=Math.max(0,zone.r-p[2])*R()*.6;zone.nx=zone.x+Math.cos(a)*d;zone.nz=zone.z+Math.sin(a)*d;const q=Math.hypot(zone.nx,zone.nz);if(q>95){zone.nx*=95/q;zone.nz*=95/q}zone.nr=p[2]}
const say=(t,s=2)=>{$('msg').textContent=t;msgT=s};
/* ---------- shooting ---------- */
const V=new THREE.Vector3();
function hitMan(o,d,max,self){let best=null,bt=max,head=false;for(const m of men){if(m===self||m.dead)continue;const ex=m.x-o.x,ez=m.z-o.z,t=ex*d.x+ez*d.z,l2=d.x*d.x+d.z*d.z;if(l2<1e-6)continue;const u=t/l2;if(u<0||u>bt)continue;const px=o.x+d.x*u-m.x,pz=o.z+d.z*u-m.z,py=o.y+d.y*u-m.y;if(px*px+pz*pz<.17&&py>0&&py<1.88){bt=u;best=m;head=py>1.48}}return{m:best,t:bt,head}}
function line(a,b,c){const m=new THREE.Mesh(G.b,new THREE.MeshBasicMaterial({color:c,transparent:true,opacity:.85}));m.position.copy(a).lerp(b,.5);m.scale.set(.03,.03,a.distanceTo(b));m.lookAt(b);scene.add(m);fx.push({m,t:.07,l:.07})}
function puff(p,c,n){for(let i=0;i<n;i++){const m=new THREE.Mesh(G.b,mat(c));m.position.copy(p);m.scale.setScalar(.06+R()*.08);scene.add(m);fx.push({m,t:.45,l:.45,v:[(R()-.5)*5,R()*4,(R()-.5)*5]})}}
function shoot(a,dir,from){const w=wp(a),k=W[w];if(a.cool>0||a.rel>0||a.heal>0||a.air)return false;if(a.mag[a.cur]<=0){reload(a);return false}
 a.cool=k.r;a.mag[a.cur]--;a.kick=1;a.fl.visible=true;a.fl.position.set(0,.02,k.l);a.flT=.05;gunSound(w,Math.hypot(a.x-me.x,a.z-me.z));
 const s=k.s*(a.bot?2.2:zoom?.35:1)*(a.sp>1?1.4:1),muz=new THREE.Vector3(a.x+Math.sin(a.yaw)*.8,a.y+1.3,a.z+Math.cos(a.yaw)*.8);
 for(let i=0;i<(k.n||1);i++){const d=V.copy(dir).clone();d.x+=(R()-.5)*2*s;d.y+=(R()-.5)*2*s;d.z+=(R()-.5)*2*s;d.normalize();const o=from.clone();const wl=cast(o.x,o.y,o.z,d.x,d.y,d.z,k.rg),h=hitMan(o,d,wl,a),e=o.addScaledVector(d,h.t);if(i<4)line(muz,e,a===me?0xfff3b0:0xffd9a0);
  if(h.m)hurt(h.m,k.d*(h.head?1.8:1)*(a.bot?(h.m===me?.42:a.k>2?.22:.3):1)*(k.n?1-h.t/k.rg*.5:1),a,e,h.head);else if(wl<k.rg)puff(e,0xd8c8a8,k.n?1:3)}
 if(a===me){shake=Math.min(.5,shake+(w==='sniper'||w==='shotgun'?.35:.1));pitch+=w==='sniper'?.03:.006;for(const b of men)if(b.bot&&!b.dead&&!b.foe&&Math.hypot(b.x-me.x,b.z-me.z)<45&&R()<.25)b.foe=me}
 if(a.mag[a.cur]<=0)reload(a);return true}
function reload(a){const k=W[wp(a)];if(a.rel>0||a.mag[a.cur]>=k.m)return;if(!a.bot&&a.res[a.cur]<=0){if(a.guns[1-a.cur]&&a.mag[1-a.cur]>0)swap(1-a.cur);return}a.rel=k.re;if(a===me)noise(.05,.3,2500)}
function hurt(m,d,by,at,head){if(m.dead)return;if(m.ar>0){const s=Math.min(m.ar,d*.5);m.ar-=s;d-=s}m.hp-=d;m.hitT=.12;if(at)puff(at,0xffe08a,5);
 if(m.bot&&by&&!by.dead&&(!m.foe||R()<.5)){m.foe=by;m.see=.35}
 if(by===me){pop3(at||new THREE.Vector3(m.x,m.y+1.8,m.z),Math.round(d)+(head?'!':''));$('x').className='hit';clearTimeout(hurt.t);hurt.t=setTimeout(()=>$('x').className='',120);tone(head?1500:1050,.06,.25,'square')}
 if(m===me){$('hurt').style.opacity=1;setTimeout(()=>$('hurt').style.opacity=0,120);if(by){shake=Math.min(.6,shake+.15);tone(160,.14,.4,'sawtooth',70)}me.heal=0}
 if(m.hp<=0)die(m,by)}
function pop3(p,t){const q=p.clone().project(cam);if(q.z>1)return;const e=document.createElement('div');e.className='pop t';e.textContent=t;e.style.left=(q.x+1)/2*VW+R()*20+'px';e.style.top=(1-q.y)/2*VH-20+'px';$('stage').append(e);setTimeout(()=>e.remove(),700)}
function die(m,by){m.dead=.001;m.hp=0;alive--;m.can.visible=false;const n=a=>a===me?T('you'):a?a.name:'⚡';const e=document.createElement('div');if(m===me||by===me)e.className='me';e.textContent=n(by)+' › '+n(m);$('feed').append(e);while($('feed').children.length>4)$('feed').firstChild.remove();setTimeout(()=>e.remove(),5000);
 if(by){by.k++;by.hp=Math.min(100,by.hp+(by.bot?25:0))}if(by===me){kills++;[660,880,1320].forEach((f,i)=>tone(f,.12,.3,'square',0,i*.07))}
 if(m!==me){const w=wp(m);if(w!=='pistol')drop(w,m.x,m.y,m.z);drop(R()<.5?'ammo':R()<.6?'med':'armor',m.x+1,m.y,m.z+.6)}
 if(m===me)setTimeout(()=>finish(alive+1),1500);else if(alive===1&&!me.dead)setTimeout(()=>finish(1),1300);hud()}
function finish(p){if(mode!=='play')return;mode='end';held.clear();const l=level(),g=kills*15+Math.round((30-p)*3)+(p===1?100:0);S.xp+=g;save();$('hud').hidden=true;$('end').hidden=false;if(document.exitPointerLock)document.exitPointerLock();
 $('eT').textContent=p===1?T('win'):T('place',p);$('eP').textContent=T('kills')+': '+kills+' · +'+g+' XP'+(level()>l?' · '+T('level',level()):'');(p===1?[523,659,784,1047,1319]:[392,330,262]).forEach((f,i)=>tone(f,.4,.35,'square',0,i*.13));song()}
/* ---------- movement and minds ---------- */
function walk(a,mx,mz,sp,dt){a.sp=Math.hypot(mx,mz)*sp;if(a.air){a.y-=(a.y-height(a.x,a.z)>6?a===me?11:9:6)*dt;a.x+=mx*13*dt;a.z+=mz*13*dt;push(a,.4);const g=ground(a.x,a.z,a.y+1.2);if(a.y<=g){a.y=g;a.air=false;a.can.visible=false;if(a===me){say('',0);shake=.3;noise(.18,.6,300)}}return}
 const wet=a.y<.1?.55:1;a.x+=mx*sp*wet*dt;a.z+=mz*sp*wet*dt;const q=Math.hypot(a.x,a.z);if(q>186){a.x*=186/q;a.z*=186/q}push(a,.4);a.vy-=20*dt;a.y+=a.vy*dt;const g=Math.max(-.7,ground(a.x,a.z,a.y-Math.min(0,a.vy*dt)));if(a.y<=g||(a.vy<=0&&a.y-g<.35)){a.y=g;a.vy=0;a.gr=true}else a.gr=false}
const sees=(a,b)=>{const dx=b.x-a.x,dy=b.y-a.y,dz=b.z-a.z,d=Math.hypot(dx,dy,dz)||1;return cast(a.x,a.y+1.5,a.z,dx/d,dy/d,dz/d,d)>d-.6};
function brain(b,dt){b.think-=dt;if(b.think<=0){b.think=.3+R()*.25;
  if(time>b.up&&b.up){b.up=0;const w=RANK[1+Math.floor(R()*4)];b.guns=[w,null];b.mag=[W[w].m,0];gunMesh(b.gun,w);if(R()<.5)b.ar=50}
  if(b.foe&&(b.foe.dead||Math.hypot(b.foe.x-b.x,b.foe.z-b.z)>95||!sees(b,b.foe))){b.see=0;if(R()<.45)b.foe=null}
  if(!b.foe&&time>12){let bd=Math.min(62,W[wp(b)].rg);for(const m of men){if(m===b||m.dead||m.air)continue;const d=Math.hypot(m.x-b.x,m.z-b.z);if(d<bd*(m===me?1:.75)&&(d<11||Math.cos(Math.atan2(m.x-b.x,m.z-b.z)-b.yaw)>.3)&&R()<(m===me?.5:.3)&&sees(b,m)){bd=d;b.foe=m;b.see=0}}}
  b.vis=b.foe&&sees(b,b.foe);
  const zd=Math.hypot(b.x-zone.nx,b.z-zone.nz);if(!b.goal||Math.hypot(b.goal[0]-b.x,b.goal[1]-b.z)<3||(zd>zone.nr*.9&&Math.hypot(b.goal[0]-zone.nx,b.goal[1]-zone.nz)>zone.nr*.85)){const a=R()*6.3,r=R()*zone.nr*.8;b.goal=[zone.nx+Math.cos(a)*r,zone.nz+Math.sin(a)*r]}
  const mv=Math.hypot(b.x-(b.lx||0),b.z-(b.lz||0));b.stuck=b.sp>1&&mv<.35?(b.stuck||0)+1:0;if(b.stuck>1){b.side=R()<.5?1.7:-1.7;b.sT=.9;b.stuck=0;if(b.gr)b.vy=7.5}b.lx=b.x;b.lz=b.z;b.st=R()<.5?1:-1;if(b.hp<45&&!b.foe&&b.med){b.med=0;b.heal=2.5}}
 let mx=0,mz=0,sp=4.6;const f=b.foe,out=Math.hypot(b.x-zone.x,b.z-zone.z)>zone.r-2;
 if(b.air){const t=TOWNS[men.indexOf(b)%7];b.yaw=Math.atan2(t[0]-b.x,t[1]-b.z);walk(b,Math.sin(b.yaw)*.12,Math.cos(b.yaw)*.12,1,dt);return}
 if(f&&b.vis&&!out){const d=Math.hypot(f.x-b.x,f.z-b.z),a=Math.atan2(f.x-b.x,f.z-b.z);turn(b,a,9*dt);b.see+=dt;const want=wp(b)==='shotgun'?9:wp(b)==='sniper'?45:22,fw=d>want+5?1:d<want-9?-.7:0;mx=Math.sin(a)*fw+Math.cos(a)*b.st*.7;mz=Math.cos(a)*fw-Math.sin(a)*b.st*.7;sp=3.1;
  if(b.see>(f===me?.75:.45)&&b.cool<=0){const e=(f===me?.035+d*.0007+(me.sp>4?.025:0):.03)*(R()+R()-1),o=new THREE.Vector3(b.x,b.y+1.5,b.z),dy=(f.y+1.15-o.y)/d;shoot(b,new THREE.Vector3(Math.sin(a+e),dy+(R()-.5)*.03,Math.cos(a+e)).normalize(),o);if(W[wp(b)].r<.3)b.cool+=R()<.18?.7:.07}}
 else if(b.goal){let a=Math.atan2(b.goal[0]-b.x,b.goal[1]-b.z);if(b.sT>0){b.sT-=dt;a+=b.side}turn(b,a,6*dt);mx=Math.sin(b.yaw);mz=Math.cos(b.yaw);sp=out?5.6:4.6}
 if(b.heal>0){b.heal-=dt;mx=mz=0;if(b.heal<=0)b.hp=Math.min(100,b.hp+55)}
 walk(b,mx,mz,sp,dt)}
const wrap=a=>Math.atan2(Math.sin(a),Math.cos(a));
const turn=(b,a,s)=>{b.yaw+=clamp(wrap(a-b.yaw),-s,s)};
function pose(a,dt){const g=a.g;g.position.set(a.x,a.y,a.z);g.rotation.y=a.yaw;const far=Math.hypot(a.x-cam.position.x,a.z-cam.position.z);g.visible=far<230;a.gun.visible=!a.air;a.vest.visible=a.ar>0;a.sh.position.y=.04+(a.air?-(a.y-height(a.x,a.z)):0);a.sh.visible=!a.dead;
 if(a.flT>0&&(a.flT-=dt)<=0)a.fl.visible=false;a.kick=Math.max(0,(a.kick||0)-dt*9);if(far>130&&!a.air)return;
 if(a.dead){a.dead+=dt;const k=Math.min(1,a.dead*2.6);a.u.rotation.x=-k*1.5;a.u.position.y=k*.16;a.a0.rotation.set(-.4,0,-k);a.a1.rotation.set(-.4,0,k);a.l0.rotation.x=-k*.5;a.fl.visible=false;if(a.dead>5&&a!==me)g.visible=false;return}
 const s=clamp(a.sp/5,0,1.3);a.ph+=dt*(4+a.sp*1.75);const c=Math.sin(a.ph);let l0=c*.85*s,l1=-c*.85*s,k0=Math.max(0,Math.cos(a.ph))*1.15*s,k1=Math.max(0,-Math.cos(a.ph))*1.15*s;
 a.u.rotation.x=a.air?.25:0;a.u.position.y=Math.abs(Math.cos(a.ph))*.06*s;a.t.rotation.set(.1*s+Math.sin(a.ph*.3)*.012-(a.hitT>0?.25:0),c*.09*s,0);if(a.hitT>0)a.hitT-=dt;
 if(a.air){l0=-.5+Math.sin(a.ph*.6)*.2;l1=.1-Math.sin(a.ph*.6)*.2;k0=k1=.7;a.a0.rotation.set(-2.8,0,.3);a.a1.rotation.set(-2.8,0,-.3);a.e0.rotation.x=a.e1.rotation.x=-.2}
 else{if(a.gr===false){l0=-.7;l1=.4;k0=1.1;k1=.6}const p=a===me?-pitch:0,r=a.rel>0?Math.sin(a.rel*9)*.35:0,q=a.kick*.12;a.gun.position.set(-.12,.42+Math.sin(a.ph*.5)*.006-(a.heal>0?.2:0),.4-q);a.gun.rotation.set(p*.8+(a.rel>0?.5:0),0,r);a.a0.rotation.set(-1.15+p*.6+q,0,.12);a.e0.rotation.x=-.5;a.a1.rotation.set(-1.2+p*.6+r,0,-.75);a.e1.rotation.x=-.35}
 a.l0.rotation.x=l0;a.l1.rotation.x=l1;a.k0.rotation.x=k0;a.k1.rotation.x=k1;a.h.rotation.x=a===me?-pitch*.4:0}
/* ---------- controls ---------- */
const held=new Set(),st={id:null,x:0,y:0,dx:0,dy:0};let look=null,firing=false,last=[0,0];
const turnBy=(dx,dy)=>{const k=.0011*S.sens*(zoom?wp(me)==='sniper'?.3:.6:1);yaw-=dx*k;pitch=clamp(pitch-dy*k,-1.2,1.1)};
$('gl').addEventListener('pointerdown',down);$('hud').addEventListener('pointerdown',e=>{if(e.target===$('hud')||e.target.id==='act')down(e)});
function down(e){if(mode!=='play'||paused)return;const[X,Y]=at(e);if(e.pointerType==='mouse'){if(document.pointerLockElement!==$('gl')){try{const p=$('gl').requestPointerLock();p&&p.catch&&p.catch(()=>{})}catch(x){}}if(e.button===2)aim();else firing=true;look={id:e.pointerId,x:X,y:Y};return}
 if(X<VW*.45&&st.id===null){st.id=e.pointerId;st.x=X;st.y=Y;st.dx=st.dy=0;const s=$('stick');s.hidden=false;s.style.left=st.x+'px';s.style.top=st.y+'px';s.firstChild.style.transform=''}else if(!look)look={id:e.pointerId,x:X,y:Y}}
addEventListener('pointermove',e=>{if(mode!=='play'||paused)return;if(document.pointerLockElement){turnBy(e.movementX*.6,e.movementY*.6);return}const[X,Y]=at(e);if(e.pointerId===st.id){let x=X-st.x,y=Y-st.y;const d=Math.hypot(x,y),m=Math.min(d,48);if(d){x*=m/d;y*=m/d}st.dx=x/48;st.dy=y/48;$('stick').firstChild.style.transform=`translate(${x}px,${y}px)`}else if(look&&e.pointerId===look.id){turnBy((X-look.x)*2.2,(Y-look.y)*2.2);look.x=X;look.y=Y}});
function up(e){if(e.pointerId===st.id){st.id=null;st.dx=st.dy=0;$('stick').hidden=true}if(look&&e.pointerId===look.id){look=null;firing=false}if(e.pointerType==='mouse')firing=false}
addEventListener('pointerup',up);addEventListener('pointercancel',up);addEventListener('contextmenu',e=>e.preventDefault());for(const e of['touchmove','gesturestart'])document.addEventListener(e,x=>{if(!$('set').contains(x.target))x.preventDefault()},{passive:false});
$('fire').addEventListener('pointerdown',e=>{const[x,y]=at(e);firing=true;look={id:e.pointerId,x,y}});
const jump=()=>{if(me.gr&&!me.air){me.vy=7.6;me.gr=false}},aim=()=>{zoom=!zoom;hud()};
const heal=()=>{if(me.med&&me.hp<100&&!me.heal&&!me.air){me.heal=2.4;say(T('med'),2.4)}};
function swap(i){if(!me.guns[i])return;me.cur=i;me.rel=0;me.cool=.25;zoom=false;gunMesh(me.gun,wp(me));noise(.05,.3,3000);hud()}
for(const[i,f]of[['jump',jump],['aimb',aim],['rel',()=>reload(me)],['med',heal],['g0',()=>swap(0)],['g1',()=>swap(1)],['take',()=>takeGun()]])$(i).addEventListener('pointerdown',e=>{e.stopPropagation();if(mode==='play'&&!paused&&!me.dead)f()});
addEventListener('keydown',e=>{if(mode!=='play'||paused)return;held.add(e.code);const f={Space:jump,KeyR:()=>reload(me),KeyH:heal,Digit1:()=>swap(0),Digit2:()=>swap(1),KeyE:takeGun,KeyF:takeGun}[e.code];if(f&&!me.dead&&!e.repeat){e.preventDefault();f()}});addEventListener('keyup',e=>held.delete(e.code));
addEventListener('blur',()=>{held.clear();firing=false;look=null;st.id=null;st.dx=st.dy=0;$('stick').hidden=true});
function giveGun(t,am){const i=me.guns[1]?me.cur:1;if(me.guns[1])drop(wp(me),me.x,me.y,me.z,[me.mag[i],me.res[i]]);me.guns[i]=t;me.mag[i]=am?am[0]:W[t].m;me.res[i]=am?am[1]:W[t].m*3;swap(i);tone(700,.08,.25,'square',1000)}
function takeGun(){if(!takeIt)return;const i=takeIt;remove(i);takeIt=null;giveGun(i.type,i.am)}
const remove=i=>{scene.remove(i.g);items.splice(items.indexOf(i),1)};
function loot(){takeIt=null;let bd=1.9;for(const i of[...items]){const d=Math.hypot(i.x-me.x,i.z-me.z)+Math.abs(i.y-me.y)*.6;if(d>2)continue;if(W[i.type]){if(!me.guns[1]&&!i.am){remove(i);giveGun(i.type)}else if(d<bd){bd=d;takeIt=i}continue}
  if(i.type==='med'&&me.med<5)me.med++;else if(i.type==='armor'&&me.ar<100)me.ar=100;else if(i.type==='ammo')me.guns.forEach((g,k)=>{if(g)me.res[k]+=W[g].m*2});else continue;remove(i);tone(880,.08,.25,'sine',1300);hud()}}
/* ---------- step ---------- */
function step(dt){time+=dt;const z=zone,p=PH[z.i];if(p){z.t-=dt;if(z.shr){const k=1-Math.max(0,z.t/p[1]);z.x=z.sx+(z.nx-z.sx)*k;z.z=z.sz+(z.nz-z.sz)*k;z.r=z.sr+(z.nr-z.sr)*k;if(z.t<=0){z.i++;z.shr=false;if(PH[z.i]){z.t=PH[z.i][0];pick()}}}else if(z.t<=0){z.shr=true;z.t=p[1];z.sx=z.x;z.sz=z.z;z.sr=z.r;say(T('zoneNow'),2.5);[440,330,440].forEach((f,i)=>tone(f,.25,.25,'sawtooth',0,i*.28))}}
 const dps=(PH[Math.min(z.i,4)])[3];
 for(const a of men){if(a.dead)continue;a.cool-=dt;if(a.rel>0&&(a.rel-=dt)<=0){const k=W[wp(a)],n=a.bot?k.m:Math.min(k.m-a.mag[a.cur],a.res[a.cur]);a.mag[a.cur]=a.bot?k.m:a.mag[a.cur]+n;if(!a.bot){a.res[a.cur]-=n;noise(.06,.35,1800)}}
  if(!a.air&&Math.hypot(a.x-z.x,a.z-z.z)>z.r){a.zt=(a.zt||0)+dt;if(a.zt>1){a.zt=0;const s=a.ar;a.ar=0;hurt(a,dps);a.ar=s}}
  if(a.bot&&!a.dead)brain(a,dt)}
 if(!me.dead){let x=st.dx,y=st.dy;if(held.has('KeyA')||held.has('ArrowLeft'))x-=1;if(held.has('KeyD')||held.has('ArrowRight'))x+=1;if(held.has('KeyW')||held.has('ArrowUp'))y-=1;if(held.has('KeyS')||held.has('ArrowDown'))y+=1;const l=Math.hypot(x,y);if(l>1){x/=l;y/=l}
  const s=Math.sin(yaw),c=Math.cos(yaw);if(me.heal>0){me.heal-=dt;if(me.heal<=0){me.med--;me.heal=0;me.hp=Math.min(100,me.hp+60);tone(600,.3,.25,'sine',1200)}}
  walk(me,-s*y-c*x,-c*y+s*x,me.heal>0?2:zoom||firing?3.4:5.6,dt);me.yaw=yaw;loot();
  if(!me.air&&me.gr&&me.sp>2){me.fs=(me.fs||0)+dt*me.sp;if(me.fs>2.1){me.fs=0;noise(.05,.12,500)}}
  if(firing&&!me.air){const d=cam.getWorldDirection(new THREE.Vector3());
   if(!document.pointerLockElement){let b=null,ba=.085;for(const m of men){if(m===me||m.dead)continue;const e=new THREE.Vector3(m.x,m.y+1.25,m.z).sub(cam.position),l=e.length();if(l>W[wp(me)].rg)continue;const an=e.normalize().angleTo(d);if(an<ba&&sees(me,m)){ba=an;b=e}}if(b){yaw+=wrap(Math.atan2(b.x,b.z)-yaw)*Math.min(1,dt*7);pitch+=(Math.asin(b.y)-pitch)*Math.min(1,dt*7)}}
   const back=Math.max(0,new THREE.Vector3(me.x,me.y+1.5,me.z).sub(cam.position).dot(d));shoot(me,d,cam.position.clone().addScaledVector(d,back+.3));if(W[wp(me)].r>.2&&S.semi)firing=false}}
 }
function camera(dt){const h=me.dead?1:1.55,cp=Math.cos(pitch),sx=Math.sin(yaw)*cp,sy=Math.sin(pitch),sz=Math.cos(yaw)*cp,sc=zoom&&wp(me)==='sniper'&&!me.dead&&!me.air,back=sc?-.3:me.air?8:me.dead?5:zoom?1.9:3.5,rx=-Math.cos(yaw),rz=Math.sin(yaw),o=sc||me.air?0:.62;
 const hx=me.x,hy=me.y+h+(me.air?1:.12),hz=me.z,w=cast(hx,hy,hz,rx,0,rz,o+.25),r=Math.min(o,Math.max(0,w-.25)),ox=hx+rx*r,oz=hz+rz*r;const d=back<0?back:Math.max(.25,cast(ox,hy,oz,-sx,-sy,-sz,back+.3)-.3);
 cam.position.set(ox-sx*d,hy-sy*d,oz-sz*d);const g=height(cam.position.x,cam.position.z)+.25;if(cam.position.y<g)cam.position.y=g;shake=Math.max(0,shake-dt*1.8);cam.rotation.set(0,0,0);cam.lookAt(cam.position.x+sx,cam.position.y+sy,cam.position.z+sz);cam.rotateX((R()-.5)*shake*.03);cam.rotateY((R()-.5)*shake*.03);
 me.g.visible=!sc&&d>.7;const f=60/(sc?3.6:zoom?1.35:1);if(Math.abs(cam.fov-f)>.1){cam.fov+=(f-cam.fov)*Math.min(1,dt*14);cam.updateProjectionMatrix()}$('scope').hidden=!sc}
const fmt=s=>Math.floor(s/60)+':'+String(Math.floor(s%60)).padStart(2,'0');
function hud(){if(!me)return;$('tA').textContent=T('alive');$('tK').textContent=T('kills');$('nA').textContent=alive;$('nK').textContent=kills;for(const i of[0,1]){const b=$('g'+i),g=me.guns[i];b.hidden=!g;if(g){b.className=me.cur===i?'on':'';b.innerHTML='<b></b>';b.firstChild.textContent=me.mag[i]+' / '+me.res[i];b.append(T(g))}}
 $('med').lastElementChild.textContent=me.med;$('hp').firstChild.style.width=me.hp+'%';$('hp').className='b'+(me.hp<35?' low':'');$('ar').firstChild.style.width=me.ar+'%';$('aimb').style.background=zoom?'#ffd02ecc':'';
 const z=zone,out=Math.hypot(me.x-z.x,me.z-z.z)>z.r&&!me.air;$('storm').hidden=!out;$('info').textContent=out?T('out'):z.shr?T('zoneNow'):PH[z.i]?T('zoneIn',fmt(z.t)):'';$('take').hidden=!takeIt;if(takeIt)$('take').textContent=T('take')+': '+T(takeIt.type);$('act').hidden=me.air||!!me.dead;$('stat').hidden=me.air}
const base=document.createElement('canvas');base.width=base.height=224;{const c=base.getContext('2d'),im=c.createImageData(224,224);for(let j=0;j<224;j++)for(let i=0;i<224;i++){const h=height((i/224-.5)*SIZE,(j/224-.5)*SIZE),q=h<.35?[42,150,190]:h<1.6?[243,221,154]:[112+h*3,170,76],k=(j*224+i)*4;im.data.set([...q,255],k)}c.putImageData(im,0,0);c.fillStyle='#fff';for(const[x,,z,w,d]of roofs)c.fillRect((x-w/2)/SIZE*224+112,(z-d/2)/SIZE*224+112,w/SIZE*224,d/SIZE*224)}
function mini(){const c=$('map').getContext('2d'),k=224/SIZE,q=v=>v*k+112;c.drawImage(base,0,0);c.save();c.beginPath();c.rect(0,0,224,224);c.arc(q(zone.x),q(zone.z),Math.max(.1,zone.r*k),0,7,true);c.fillStyle='#2b5cff66';c.fill('evenodd');c.restore();c.lineWidth=3;c.strokeStyle='#fff';if(PH[zone.i]){c.beginPath();c.arc(q(zone.nx),q(zone.nz),zone.nr*k,0,7);c.stroke()}c.translate(q(me.x),q(me.z));c.rotate(PI-yaw);c.fillStyle='#ff5a36';c.beginPath();c.moveTo(0,-13);c.lineTo(9,10);c.lineTo(-9,10);c.fill();c.stroke();c.setTransform(1,0,0,1,0,0)}
/* ---------- sound, all synthesised ---------- */
let A,mg,sg,nb,nt=0,bs=0;
function wake(){try{if(!A){A=new(window.AudioContext||window.webkitAudioContext)();mg=A.createGain();sg=A.createGain();mg.connect(A.destination);sg.connect(A.destination);nb=A.createBuffer(1,A.sampleRate,A.sampleRate);const d=nb.getChannelData(0);for(let i=0;i<d.length;i++)d[i]=R()*2-1;song();setInterval(beat,70)}if(A.state!=='running'&&!document.hidden)A.resume().catch(()=>{})}catch(e){}}
for(const e of['click','touchend','keydown'])addEventListener(e,wake,true);document.addEventListener('visibilitychange',()=>{if(A)document.hidden?A.suspend():wake();if(document.hidden&&mode==='play'&&!paused)settings()});
function song(){if(!A)return;mg.gain.value=S.mus?(mode==='play'?.16:.42):0;sg.gain.value=S.snd?.7:0}
function tone(f,len,v,type='triangle',to=0,at=0,out){if(!A||A.state!=='running')return;const t=A.currentTime+.005+at,x=A.createOscillator(),g=A.createGain();x.type=type;x.frequency.setValueAtTime(f,t);if(to)x.frequency.exponentialRampToValueAtTime(to,t+len);g.gain.setValueAtTime(v,t);g.gain.exponentialRampToValueAtTime(.0008,t+len);x.connect(g).connect(out||sg);x.start(t);x.stop(t+len)}
function noise(len,v,fr,at=0,out,q=.7){if(!A||A.state!=='running')return;const t=A.currentTime+.005+at,x=A.createBufferSource(),g=A.createGain(),f=A.createBiquadFilter();x.buffer=nb;f.type='lowpass';f.frequency.setValueAtTime(fr*2,t);f.frequency.exponentialRampToValueAtTime(fr*.3,t+len);g.gain.setValueAtTime(v,t);g.gain.exponentialRampToValueAtTime(.0008,t+len);x.connect(f).connect(g).connect(out||sg);x.start(t,R()*.4);x.stop(t+len)}
function gunSound(w,d){const v=clamp(1-d/130,0,1)**2*.8;if(v<.015)return;const[l,f,b]={pistol:[.16,2600,170],smg:[.1,3000,200],rifle:[.2,2300,130],shotgun:[.42,1500,85],sniper:[.7,1800,70]}[w],k=clamp(1-d/90,.2,1);noise(l,v,f*k);tone(b*1.6,l*.7,v*.7,'triangle',40)}
function beat(){if(!S.mus||A.state!=='running')return;const d=60/124/4;if(nt<A.currentTime)nt=A.currentTime+.05;while(nt<A.currentTime+.22){const at=nt-A.currentTime,i=bs%16,b=(bs>>4)%8,n=[45,45,41,43,45,45,48,43][b],h=m=>440*2**((m-69)/12);
 if(i%8===0||i===11)tone(130,.2,.9,'sine',42,at,mg);if(i%8===4)noise(.16,.5,3000,at,mg);if(i%2===0)noise(.035,.16,7000,at,mg);if([0,3,6,8,11,14].includes(i))tone(h(n-12),.17,.45,'sawtooth',0,at,mg);
 if(b>1&&[0,3,6,10,12].includes(i))tone(h(n+[24,31,36,34,31][[0,3,6,10,12].indexOf(i)]),.24,.15,'square',0,at,mg);if(b%4===3&&i>11)noise(.07,.4,1800,at,mg);bs++;nt+=d}}
/* ---------- screens ---------- */
let hero;
function lobby(){clear();mode='lobby';zoom=false;$('hud').hidden=$('end').hidden=true;$('lobby').hidden=false;hero=newMan(SK[S.skin],false,'');let hx=78,hz=108;for(let i=0;i<200&&solids.some(q=>q.x1>hx-4&&q.x0<hx+4&&q.z1>hz-6&&q.z0<hz+7);i++){hx=60+i%20*2;hz=106+Math.floor(i/20)*2}const y=height(hx,hz);Object.assign(hero,{x:hx,y,z:hz,air:false,yaw:.35,ar:1,gr:true});gunMesh(hero.gun,'rifle');men=[hero];
 for(let i=0;i<4;i++){const b=newMan([[0xe2a52e,0x3f7f8c,0xa44f6a,0x55a05c][i],0x39424c,0x2a1c16],true,'');Object.assign(b,{x:hx+[-6,8,-15,17][i],y:y+[9,13,16,8][i],z:hz-[20,27,34,24][i],yaw:.5*i-.6});b.can.visible=true;men.push(b)}me=hero;wall.visible=false;texts();song()}
function texts(){document.documentElement.lang=S.lang;$('set').dir=S.lang==='ar'?'rtl':'ltr';const l=level();$('play').textContent=T('play');$('again').textContent=T('again');$('home').textContent=T('lobby');$('lv').textContent=T('level',l);$('lvb').firstChild.style.width=(S.xp-xpAt(l))/(xpAt(l+1)-xpAt(l))*100+'%';
 $('skins').innerHTML=SK.map((s,i)=>`<button id="s${i}" class="${i===S.skin?'on':''}${l<s[3]?' no':''}" style="background:linear-gradient(#${s[0].toString(16).padStart(6,0)} 60%,#${s[1].toString(16).padStart(6,0)} 60%)" aria-label="${T('outfit')} ${i+1}">${l<s[3]?s[3]:''}</button>`).join('');SK.forEach((s,i)=>{$('s'+i).onclick=()=>{if(level()<s[3]){$('lv').textContent=T('outfit')+': '+T('locked',s[3]);return}S.skin=i;save();lobby()}})}
function settings(){paused=true;firing=false;held.clear();if(document.exitPointerLock)document.exitPointerLock();const s=$('set');s.hidden=false;s.firstElementChild.innerHTML=`<div class="top"><h2>${T('settings')}</h2><button id="x2">${T('close')}</button></div><div class="o">${T('sens')}<span dir="ltr"><button id="sm" aria-label="-">−</button><b>${S.sens}</b><button id="sp" aria-label="+">+</button></span></div>`+['snd','mus'].map(k=>`<button class="o${S[k]?' on':''}" data-t="${k}" aria-pressed="${S[k]}">${T(k==='snd'?'sound':'music')}<small>${S[k]?'✓':'–'}</small></button>`).join('')+(mode==='play'?`<button class="o" id="quit">${T('lobby')}</button>`:'')+`<p>${T('language')}</p>`+Object.keys(WORDS).map(k=>`<button class="o${k===S.lang?' on':''}" data-l="${k}">${WORDS[k][0]}<small>${WORDS[k][1]}</small></button>`).join('');
 for(const[i,d]of[['sm',-1],['sp',1]])$(i).onclick=()=>{S.sens=clamp(S.sens+d,1,10);save();settings()};$('x2').onclick=()=>{s.hidden=true;paused=false;last=[0,0]};if($('quit'))$('quit').onclick=()=>{s.hidden=true;paused=false;lobby()}}
$('set').addEventListener('click',e=>{const t=e.target.closest('[data-t]'),l=e.target.closest('[data-l]');if(t){S[t.dataset.t]=!S[t.dataset.t];song()}else if(l){S.lang=l.dataset.l;texts();if(mode==='play')hud()}else return;save();const y=$('set').scrollTop;settings();$('set').scrollTop=y});
$('gear').onclick=settings;$('play').onclick=$('again').onclick=start;$('home').onclick=lobby;
function size(){fit();if(!gl)return;gl.setPixelRatio(Math.min(devicePixelRatio||1,Q));gl.setSize(VW,VH,false);cam.aspect=VW/VH;cam.updateProjectionMatrix()}
let Q=1.8,slow=0;addEventListener('resize',size);
function draw(dt,t){for(const c of clouds)c.position.x+=dt*.6;if(mode==='lobby'){const w=true;hero.sp=0;hero.ph+=dt;men.forEach(m=>{pose(m,dt);if(m!==hero){m.g.position.y=m.y+Math.sin(t*.7+m.x)*1.2;m.g.rotation.z=Math.sin(t+m.x)*.08}});const s=Math.sin(t*.35)*.35;cam.position.set(hero.x+(w?-1.1:.1)+s,hero.y+1.15,hero.z+(w?3.1:4.3));cam.lookAt(hero.x+(w?-.95:0),hero.y+(w?1.15:.95),hero.z);const f=w?48:52;if(cam.fov!==f){cam.fov=f;cam.updateProjectionMatrix()}}
 else{camera(dt);men.forEach(m=>{const v=m===me&&me.g.visible;pose(m,dt);if(m===me)me.g.visible=v});for(const i of items){const n=Math.hypot(i.x-me.x,i.z-me.z)<75;i.g.visible=n;if(n){i.g.rotation.y=t*1.5+i.x}}wall.visible=true;wall.position.x=zone.x;wall.position.z=zone.z;wall.scale.set(Math.max(.1,zone.r),1,Math.max(.1,zone.r))}
 for(const f of[...fx]){f.t-=dt;if(f.t<=0){scene.remove(f.m);fx.splice(fx.indexOf(f),1);continue}if(f.v){f.m.position.x+=f.v[0]*dt;f.m.position.y+=f.v[1]*dt;f.m.position.z+=f.v[2]*dt;f.v[1]-=12*dt}else f.m.material.opacity=f.t/f.l}
 gl.render(scene,cam)}
function frame(ms){requestAnimationFrame(frame);const t=ms/1000,raw=last[0]?t-last[0]:.016,dt=Math.min(.05,raw);last[0]=t;if(paused||!gl)return;
 if(raw>.034)slow++;else slow=Math.max(0,slow-.5);if(slow>50&&Q>.8){Q=Math.max(.8,Q-.35);slow=0;size()}
 if(mode==='play'){step(dt);if(msgT>0&&(msgT-=dt)<=0)$('msg').textContent='';if((last[1]+=dt)>.1){last[1]=0;hud();mini()}}draw(dt,t)}
size();lobby();requestAnimationFrame(frame);
