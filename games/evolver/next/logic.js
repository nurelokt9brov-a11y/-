/* Rules only, no drawing. All balance numbers live here. */
const HS={ember:{s:[1,0,0],w:[3,1,1],cost:0},drop:{s:[0,1,2],w:[1,1,3],cost:200},moss:{s:[1,3,0],w:[1,3,1],cost:600},cloud:{s:[2,1,2],w:[2,1,2],cost:1300},sol:{s:[1,2,2],w:[1,2,2],cost:2400},snow:{s:[2,2,2],w:[1,1,1],cost:4000}};
const need=l=>6+3*l;
const worldOf=f=>Math.ceil(f/10),checkpoint=f=>f-(f-1)%5;
function mods(S){const c=r=>S.rel[r]||0,k=S.cur,p=1+.06*S.up.pow;return{str:p*(1+.12*c('r1'))*(k==='ember'?1.2:1),mag:p*(1+.12*c('r2'))*(k==='drop'?1.2:1),def:p*(1+.25*c('r3')),hp:(1+.1*c('r4'))*(k==='moss'?1.25:1),heal:.03*c('r5')+(k==='sol'?.05:0),coin:(1+.2*c('r6'))*(1+.2*S.up.luck)*(k==='snow'?1.3:1),xp:1+.15*c('r7'),crit:.1*c('r8'),en:k==='cloud'?4:2}}
const maxHp=(h,up,m)=>Math.round((70+14*up.hp+5*(h.str+h.def+h.mag))*m.hp);
const mkFoe=f=>{const big=f%10===0,boss=f%5===0,hp=Math.round((28+10*f+.11*f*f)*(big?1.7:boss?1.35:1));return{f,boss,big,hp,max:hp,atk:(6+2.6*f+.012*f*f)*(big?1.2:boss?1.1:1)}};
/* mend appears from world 3, curse from world 5 and only when magic is affordable */
function nextMove(p,r,f,en){if(p==='charge')return'blow';const w=worldOf(f);if(w>4&&en>1&&r<.13)return'curse';if(w>2&&r>.87)return'mend';r=(r-.13)/.74;return r<.48?'hit':r<.75?'charge':'guard'}
function resolve(h,foe,move,act,q,m,luck){
 let dmg=0,inc=0,heal=0,mend=0;const hits=move==='hit'||move==='blow'||move==='curse';
 if(act==='str')dmg=(9+3*h.str)*q*m.str*(move==='guard'?.3:move==='charge'?2:move==='mend'?1.5:1);
 if(act==='mag')dmg=(12+4*h.mag)*q*m.mag*(move==='guard'?1.8:move==='curse'?1.5:1);
 if(act==='def'){if(hits)dmg=(6+3*h.def)*q*m.def;else heal=(5+2*h.def)*q}
 const crit=dmg>0&&luck<m.crit;if(crit)dmg*=2;dmg=Math.round(dmg);
 if(move==='mend'&&act!=='str'&&dmg<foe.hp)mend=Math.round(foe.max*.15);
 if(hits&&dmg<foe.hp&&!(move==='curse'&&act==='mag')){inc=foe.atk*(move==='blow'?2.2:move==='curse'?1.5:1)*(20/(20+h.def));if(act==='def')inc*=(q>1?.08:q===1?.25:.5)+(move==='curse'?.4:0)}
 return{dmg,crit,mend,inc:Math.round(inc),heal:Math.round(heal)};
}
function gain(h,k,q,m){let up=false;h.x[k]+=(q>1?3:q===1?2:1)*m.xp;while(h.x[k]>=need(h[k])){h.x[k]-=need(h[k]);h[k]++;up=true}return up}
const prize=(f,m)=>Math.round((8+2*f)*(f%5===0?2.5:1)*m.coin);
/* A benched or new hero arrives with 85% of the best hero's skill total */
const total=h=>h.str+h.def+h.mag;
function catchUp(S,k){const h=S.h[k],goal=Math.floor(.85*Math.max(...Object.values(S.h).map(total))),w=HS[k].w;let i=0;while(total(h)<goal){const j=[0,0,0,1,1,1,2,2,2].filter((x,n)=>n%3<w[x])[i++%(w[0]+w[1]+w[2])];h[['str','def','mag'][j]]++}}
const fresh=k=>{const[a,b,c]=HS[k].s;return{str:a,def:b,mag:c,x:{str:0,def:0,mag:0}}};
const UP={hp:30,pow:45,acc:50,luck:40};
const price=(S,k)=>Math.round(UP[k]*Math.pow(1.32,S.up[k]));
