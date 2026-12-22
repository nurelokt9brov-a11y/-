/* The island: terrain, towns, trees, and collision. Same map every match. */
const SIZE=560,SEA=0;
let seed=11;const rnd=()=>{seed=(seed*16807)%2147483647;return seed/2147483647};
const clamp=(v,a,b)=>v<a?a:v>b?b:v,smooth=(a,b,v)=>{v=clamp((v-a)/(b-a),0,1);return v*v*(3-2*v)};
const TOWNS=[[0,0,32],[-105,-72,27],[112,-88,28],[-128,62,25],[92,84,30],[6,-168,24],[-22,150,26],[186,6,24],[-196,-14,22],[158,142,20]];
const PEAKS=[[52,-42,24,30],[-62,64,20,27],[-60,-150,15,26]];
const raw=(x,z)=>{const n=Math.sin(x*.031)*Math.cos(z*.027)*3+Math.sin(x*.012+1)*Math.sin(z*.014+2)*6+6,e=smooth(262,212,Math.hypot(x,z)+Math.sin(Math.atan2(z,x)*5)*13);let p=0;for(const[a,b,h,q]of PEAKS){const d=Math.hypot(x-a,z-b)/q;p+=h*Math.exp(-d*d*2.2)}return(Math.max(n,1.6)+p)*e-3.2*(1-e)};
const LV=TOWNS.map(([x,z])=>Math.max(2.4,raw(x,z)));
function height(x,z){let h=raw(x,z);TOWNS.forEach(([tx,tz,r],i)=>{const t=smooth(r+20,r,Math.hypot(x-tx,z-tz));h+=(LV[i]-h)*t});return h}
const solids=[],cells=new Map(),CS=10,key=(i,j)=>i*1000+j;
function solid(x,y,z,w,h,d){const s={x0:x-w/2,x1:x+w/2,y0:y,y1:y+h,z0:z-d/2,z1:z+d/2};solids.push(s);for(let i=Math.floor(s.x0/CS);i<=Math.floor(s.x1/CS);i++)for(let j=Math.floor(s.z0/CS);j<=Math.floor(s.z1/CS);j++){const k=key(i,j);cells.has(k)||cells.set(k,[]);cells.get(k).push(s)}}
const near=(x,z)=>cells.get(key(Math.floor(x/CS),Math.floor(z/CS)))||[];
const boxes=[],spots=[],outs=[];
const box=(x,y,z,w,h,d,c,s=true)=>{boxes.push([x,y+h/2,z,w,h,d,c]);if(s)solid(x,y,z,w,h,d)};
const roofs=[],trees=[],rocks=[],tufts=[];
function house(x,z,y,w,d,c,rc,tall){const H=3.2,t=.3,floors=tall?2:1;
 box(x,y-1.2,z,w+.6,1.28,d+.6,0x9a8f85,false);
 for(let f=0;f<floors;f++){const b=y+f*H;for(const s of[-1,1]){const zz=z+s*(d/2);
  if(f===0){const g=2.2,q=(w-g)/2;box(x-(g+q)/2,b,zz,q,H,t,c);box(x+(g+q)/2,b,zz,q,H,t,c);box(x,b+2.5,zz,g,H-2.5,t,c);box(x-(g+q)/2,b+1.1,zz+s*.17,1.5,1.1,.06,0x7fd0e8,false);box(x+(g+q)/2,b+1.1,zz+s*.17,1.5,1.1,.06,0x7fd0e8,false)}
  else{box(x,b,zz,w,H,t,c);for(const o of[-.28,.28])box(x+o*w,b+1,zz+s*.17,1.5,1.2,.06,0x7fd0e8,false)}
  box(x+s*w/2,b,z,t,H,d,c);box(x+s*(w/2+.17),b+1.1,z,.06,1.1,1.8,0x7fd0e8,false)}
  box(x,b+H-.1,z,w+.2,.25,d+.2,0xe8ddcb)}
 roofs.push([x,y+floors*H+1.15,z,w,d,rc]);
 box(x-w*.3,y,z,1.6,.8,.9,0xa8703c);spots.push([x+w*.25,y,z-d*.2],[x-w*.1,y,z+d*.22],[x+w*.25,y,z+d*.25])}
const WALL=[0xf2dfc0,0xe9a46c,0x9fd0c4,0xe77f67,0xf6cf6a,0xc9d3e6],ROOF=[0xb5432f,0x37617e,0x7d4a34,0x2f7a6b];
TOWNS.forEach(([tx,tz,r],i)=>{const n=i?5:6,y=LV[i];for(let k=0;k<n;k++){const a=k/n*6.283+i,q=r*.68;house(Math.round(tx+Math.cos(a)*q),Math.round(tz+Math.sin(a)*q),y,8+rnd()*3,8+rnd()*2,WALL[(k+i)%6],ROOF[(k*2+i)%4],k%3===1)}
 for(let k=0;k<7;k++){const a=rnd()*6.283,q=rnd()*r*.32,x=tx+Math.cos(a)*q,z=tz+Math.sin(a)*q,s=1.1+rnd()*.5;box(x,y,z,s,s,s,k%2?0xb07b3e:0x4e7f5a);if(k%3===0)box(x+.1,y+s,z,s*.7,s*.7,s*.7,0xc9924e)}
 box(tx+r*.95,y,tz,2.6,2.6,6.4,[0xd8543a,0x2f7fb0,0xe2a52e][i%3]);spots.push([tx,y,tz+3])});
/* Landmarks: lighthouse, windmills, radio mast, container yard */
const mills=[],tubes=[];
const pole=(x,y,z,r0,r1,h,c)=>{tubes.push([x,y,z,r0,r1,h,c]);solid(x,y-1,z,r1*1.7,h+1,r1*1.7)};
{const L=[-212,-60];const y=height(...L);for(let k=0;k<5;k++)pole(L[0],y+k*4,L[1],2.3-k*.3,2.6-k*.3,4,k%2?0xffffff:0xd8432e);pole(L[0],y+20,L[1],1.5,1.5,2,0xffe27a);pole(L[0],y+22,L[1],.1,1.9,1.4,0x37617e);
for(const[x,z]of[[40,128],[-70,-20],[150,-30]]){const h=height(x,z);pole(x,h,z,1.1,1.9,9,0xf2e6d0);pole(x,h+9,z,.1,1.6,1.8,0xb5432f);mills.push([x,h+8.6,z+1.6])}
const m=[52,-42],my=height(...m);for(let k=0;k<4;k++)pole(m[0],my+k*4,m[1],.5-k*.1,.6-k*.1,4,k%2?0xffffff:0xe2542f);
const b=[60,-128],by=height(...b);for(let i=0;i<9;i++){const x=b[0]+(i%3-1)*9,z=b[1]+(Math.floor(i/3)-1)*8,h=height(x,z);box(x,h-.6,z,6.4,3.2,2.6,[0xd8543a,0x2f7fb0,0xe2a52e,0x4e9a6a][i%4]);if(i%4===0)box(x,h+2.6,z,6.4,2.6,2.6,0x7a5aa8);spots.push([x,h,z+2.6])}}
const cars0=[];TOWNS.forEach(([x,z,r],i)=>{const a=i*1.3+.6;cars0.push([x+Math.cos(a)*(r+5),z+Math.sin(a)*(r+5)])});
for(let i=0;i<7000&&trees.length<520;i++){const a=rnd()*6.283,q=Math.sqrt(rnd())*240,x=Math.cos(a)*q,z=Math.sin(a)*q,h=height(x,z);if(h<1.5||h>19||TOWNS.some(([tx,tz,r])=>Math.hypot(x-tx,z-tz)<r+7))continue;
 if(rnd()<.72){const s=.9+rnd()*.7;trees.push([x,h,z,s,h<2.6?2:rnd()<.5?0:1]);solid(x,h-1,z,.7,6,.7)}else{const s=.8+rnd()*1.5;rocks.push([x,h,z,s,rnd()*6]);solid(x,h-1,z,s*1.5,1+s*.8,s*1.5)}
 if(trees.length%5===0)outs.push([x+3,z+2])}
for(let i=0;i<2000;i++){const a=rnd()*6.283,q=Math.sqrt(rnd())*235,x=Math.cos(a)*q,z=Math.sin(a)*q,h=height(x,z);if(h>1.7&&!TOWNS.some(([tx,tz,r])=>Math.hypot(x-tx,z-tz)<r))tufts.push([x,h,z,.6+rnd()*.8])}
function ground(x,z,y){let g=height(x,z);for(const s of near(x,z))if(x>s.x0-.2&&x<s.x1+.2&&z>s.z0-.2&&z<s.z1+.2&&y>=s.y1-.45&&s.y1>g)g=s.y1;return g}
function push(p,r){for(const[ox,oz]of[[0,0],[r,0],[-r,0],[0,r],[0,-r]])for(const s of near(p.x+ox,p.z+oz)){if(p.y>=s.y1-.45||p.y+1.7<=s.y0)continue;const cx=clamp(p.x,s.x0,s.x1),cz=clamp(p.z,s.z0,s.z1),dx=p.x-cx,dz=p.z-cz,d=Math.hypot(dx,dz);if(d>=r)continue;
 if(d>1e-4){p.x=cx+dx/d*r;p.z=cz+dz/d*r}else{const m=[p.x-s.x0,s.x1-p.x,p.z-s.z0,s.z1-p.z],i=m.indexOf(Math.min(...m));if(i===0)p.x=s.x0-r;if(i===1)p.x=s.x1+r;if(i===2)p.z=s.z0-r;if(i===3)p.z=s.z1+r}}}
function slab(s,ox,oy,oz,dx,dy,dz,max){let a=0,b=max;for(const[o,d,l,h]of[[ox,dx,s.x0,s.x1],[oy,dy,s.y0,s.y1],[oz,dz,s.z0,s.z1]]){if(Math.abs(d)<1e-7){if(o<l||o>h)return max;continue}let t=(l-o)/d,u=(h-o)/d;if(t>u)[t,u]=[u,t];if(t>a)a=t;if(u<b)b=u;if(a>b)return max}return a}
/* Distance to the first wall, tree, rock or hill along a ray */
function cast(ox,oy,oz,dx,dy,dz,max){let i=Math.floor(ox/CS),j=Math.floor(oz/CS);const si=dx>0?1:-1,sj=dz>0?1:-1,ti=Math.abs(CS/(dx||1e-9)),tj=Math.abs(CS/(dz||1e-9));let ni=((dx>0?i+1:i)*CS-ox)/(dx||1e-9),nj=((dz>0?j+1:j)*CS-oz)/(dz||1e-9),best=max,t=0;
 while(t<best){for(const s of cells.get(key(i,j))||[])best=Math.min(best,slab(s,ox,oy,oz,dx,dy,dz,best));if(ni<nj){t=ni;ni+=ti;i+=si}else{t=nj;nj+=tj;j+=sj}}
 for(let k=2;k<best;k+=2.5)if(oy+dy*k<height(ox+dx*k,oz+dz*k))return k;return best}
