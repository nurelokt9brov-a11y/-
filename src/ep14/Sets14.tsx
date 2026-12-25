// Ep14 «He Sold His Village's Only Bridge… On Purpose» — game-look 3D river valley (skill shorts-game-look, remarks 45/75/76/77):
// terrain heightfield with a wild river (flow shader: foam streaks, wakes behind the bridge piles), wooden bridge that is taken apart
// plank by plank, village of plastered houses on the north bank, enemy camp with tents and fires on the south bank, log pile,
// 300 log rafts floating downriver to a new green valley. People/goats are our drawn characters (cards in wide shots, SVG close).
import React, { useMemo } from "react";
import * as THREE from "three";
// @ts-ignore no types bundled
import { renderToStaticMarkup } from "react-dom/server";
import { delayRender, continueRender } from "remotion";
import { Tex, pbr, rnd, V } from "../ep9/Sets9";
import { Char, Look, Emo, Arms, INK } from "../ep7/Draw2D";
import { meadowTex, leafTex, bladeTex } from "../ep12/Sprites12";
import { ROCK_GEOS } from "../ep13/Sets13";

// ---------------- layout ----------------
export const RIVER_HW = 11;                                     // half width of the water
export const BANK_Y = 1.2;                                      // top of the banks
export const BR = { z0: -16.5, z1: 16.5, y: 1.35, w: 3.0 };      // bridge deck along z at x = 0
export const PILES_Z = [-9, -4.5, 0, 4.5, 9];
export const PLANK_N = 110;
export const YARD = V(-14, BANK_Y, -24);                        // hero's yard (log pile, night workshop)
export const PILE_P = V(-17.5, BANK_Y, -27);                     // the log pile
export const SQUARE = V(4, BANK_Y, -36);                         // village square with the well
export const PEN = V(15, BANK_Y, -25);                           // goat pen
export const CAMP = V(0, BANK_Y, 52);                            // enemy camp centre (south bank)
export const LAUNCH_X = 30;                                      // rafts were launched here (downstream of the village)
const sm = (a: number, b: number, x: number) => { const t = Math.min(1, Math.max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t); };
export const riverZ = (x: number) => x < 40 ? 0 : 14 * (1 - Math.cos((x - 40) / 60));
const h2 = (x: number, y: number) => { const v = Math.sin(x * 127.1 + y * 311.7) * 43758.5453; return v - Math.floor(v); };
const vn2 = (x: number, y: number) => { const ix = Math.floor(x), iy = Math.floor(y), fx = x - ix, fy = y - iy; const u = fx * fx * (3 - 2 * fx), v = fy * fy * (3 - 2 * fy);
  return (h2(ix, iy) * (1 - u) + h2(ix + 1, iy) * u) * (1 - v) + (h2(ix, iy + 1) * (1 - u) + h2(ix + 1, iy + 1) * u) * v; };
const fbm2 = (x: number, y: number) => vn2(x, y) * 0.55 + vn2(x * 2.1, y * 2.1) * 0.28 + vn2(x * 4.4, y * 4.4) * 0.17;
const flatMask = (x: number, z: number) => Math.max(
  sm(8, 0, Math.max(-48 - x, x - 45, 0)) * sm(8, 0, Math.max(-66 - z, z + 14, 0)),     // village (north)
  sm(8, 0, Math.max(-45 - x, x - 45, 0)) * sm(8, 0, Math.max(14 - z, z - 150, 0)));     // camp + road (south)
export const groundH = (x: number, z: number) => { const d = Math.abs(z - riverZ(x)); const bank = sm(RIVER_HW - 1.8, RIVER_HW + 4.0, d);
  let h = -2.6 + (BANK_Y + 2.6) * bank + (vn2(x * 0.35, z * 0.35) - 0.5) * 0.25 * bank;
  const hill = (fbm2(x * 0.011 + 3, z * 0.011) - 0.38) * 26 * sm(26, 95, d) * (x > 260 ? 0.55 : 1);
  return h + Math.max(-1, hill) * (1 - flatMask(x, z)); };
export const gp = (x: number, z: number, dy = 0) => V(x, groundH(x, z) + dy, z);

// ---------------- canvas textures ----------------
const cvs = (w: number, h: number, draw: (x: CanvasRenderingContext2D) => void) => { const c = document.createElement("canvas"); c.width = w; c.height = h; draw(c.getContext("2d")!); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; t.wrapS = t.wrapT = THREE.RepeatWrapping; return t; };
const MEMO = new Map<string, THREE.Texture>();
const once = (k: string, f: () => THREE.Texture) => { if (!MEMO.has(k)) MEMO.set(k, f()); return MEMO.get(k)!; };
const canvasTex = (seed: number, base: string) => once("canvas" + seed, () => cvs(256, 256, (x) => { const r = rnd(seed); x.fillStyle = base; x.fillRect(0, 0, 256, 256);
  for (let i = 0; i < 1400; i++) { x.fillStyle = `rgba(${r() > 0.5 ? "255,250,235" : "60,50,40"},${r() * 0.08})`; x.fillRect(r() * 256, r() * 256, 1 + r() * 30, 1 + r() * 2); }
  x.strokeStyle = "rgba(60,45,30,0.35)"; x.lineWidth = 3; for (let i = 1; i < 4; i++) { x.beginPath(); x.moveTo(i * 64, 0); x.lineTo(i * 64, 256); x.stroke(); }
  x.fillStyle = "rgba(90,70,50,0.25)"; x.fillRect(150, 90, 40, 36); }));
const winTex = () => once("win14", () => cvs(64, 64, (x) => { x.fillStyle = "#ffcf6a"; x.fillRect(0, 0, 64, 64); x.fillStyle = "#3a2a1c"; x.fillRect(29, 0, 6, 64); x.fillRect(0, 29, 64, 6); x.strokeStyle = "#3a2a1c"; x.lineWidth = 8; x.strokeRect(0, 0, 64, 64); }));
const glowTex = () => once("glow14", () => cvs(64, 64, (x) => { const g = x.createRadialGradient(32, 32, 0, 32, 32, 31); g.addColorStop(0, "rgba(255,240,200,1)"); g.addColorStop(0.25, "rgba(255,180,80,0.8)"); g.addColorStop(1, "rgba(255,120,30,0)"); x.fillStyle = g; x.fillRect(0, 0, 64, 64); }));
const std = (o: THREE.MeshStandardMaterialParameters) => new THREE.MeshStandardMaterial({ roughness: 0.85, ...o });

// ---------------- sky: night / dawn / day / dusk ----------------
const skyVS = `varying vec3 vD; void main(){ vD=normalize(position); gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.0); }`;
const skyFS = `uniform float uDay; uniform float uWarm; uniform vec3 uSun; uniform vec3 uMoon; uniform float uT; varying vec3 vD;
float hash(vec3 p){ return fract(sin(dot(p,vec3(127.1,311.7,74.7)))*43758.5453); }
float noise(vec3 p){ vec3 i=floor(p), f=fract(p); f=f*f*(3.0-2.0*f); return mix(mix(mix(hash(i),hash(i+vec3(1,0,0)),f.x),mix(hash(i+vec3(0,1,0)),hash(i+vec3(1,1,0)),f.x),f.y),mix(mix(hash(i+vec3(0,0,1)),hash(i+vec3(1,0,1)),f.x),mix(hash(i+vec3(0,1,1)),hash(i+vec3(1,1,1)),f.x),f.y),f.z); }
void main(){ vec3 d=normalize(vD); float h=max(d.y,0.0);
  vec3 nz=vec3(0.04,0.07,0.17), nh=vec3(0.2,0.27,0.45);
  vec3 dz=mix(vec3(0.2,0.45,0.88),vec3(0.36,0.42,0.72),uWarm), dh=mix(vec3(0.72,0.84,0.97),vec3(1.0,0.64,0.4),uWarm);
  vec3 zen=mix(nz,dz,uDay), hor=mix(nh,dh,uDay);
  float sunSide=pow(max(dot(normalize(vec3(d.x,0.0,d.z)),normalize(vec3(uSun.x,0.0,uSun.z))),0.0),2.0);
  hor=mix(hor, vec3(1.0,0.5,0.28), uDay*uWarm*sunSide*0.6);
  vec3 col=mix(hor,zen,pow(h,0.5));
  vec3 sp=d*260.0; float s=step(0.9975,hash(floor(sp))); col+=vec3(0.9,0.95,1.0)*s*(1.0-uDay)*smoothstep(0.02,0.25,h)*(0.6+0.4*sin(uT*3.0+hash(floor(sp))*20.0));
  float c=noise(d*vec3(2.6,7.0,2.6)+vec3(uT*0.015,0.0,0.0))*0.6+noise(d*vec3(6.0,14.0,6.0)+vec3(0.0,0.0,uT*0.02))*0.4;
  float cm=smoothstep(0.52,0.78,c)*smoothstep(0.02,0.16,h)*(1.0-smoothstep(0.55,0.95,h));
  float slit=pow(max(dot(d,normalize(uSun)),0.0),4.0);
  vec3 cday=mix(vec3(1.0,1.0,1.0),vec3(1.0,0.74,0.6),uWarm)*(0.85+0.25*slit)-vec3(0.12,0.1,0.06)*smoothstep(0.65,0.9,c);
  vec3 cnight=vec3(0.24,0.29,0.42);
  col=mix(col, mix(cnight,cday,uDay), cm*0.85);
  float m=dot(d,normalize(uMoon)); float disc=smoothstep(0.9982,0.9986,m); float crat=0.85+0.15*noise(d*900.0); col=mix(col,vec3(0.96,0.97,0.92)*crat,disc*(1.0-uDay)); col+=vec3(0.45,0.55,0.8)*(pow(max(m,0.0),120.0)*0.5+pow(max(m,0.0),12.0)*0.12)*(1.0-uDay);
  float sn=dot(d,normalize(uSun)); col+=mix(vec3(1.0,0.95,0.85),vec3(1.0,0.7,0.4),uWarm)*(smoothstep(0.9986,0.9992,sn)*2.5+pow(max(sn,0.0),80.0)*0.5)*uDay;
  gl_FragColor=vec4(col,1.0);
  #include <colorspace_fragment>
}`;
export const Sky14: React.FC<{ day: number; warm: number; sun: THREE.Vector3; moon: THREE.Vector3; t: number; cam: THREE.Vector3 }> = ({ day, warm, sun, moon, t, cam }) => {
  const mat = useMemo(() => new THREE.ShaderMaterial({ vertexShader: skyVS, fragmentShader: skyFS, side: THREE.BackSide, depthWrite: false, fog: false, uniforms: { uDay: { value: 0 }, uWarm: { value: 0 }, uSun: { value: V(1, 0, 0) }, uMoon: { value: V(0, 1, 0) }, uT: { value: 0 } } }), []);
  const u = mat.uniforms; u.uDay.value = day; u.uWarm.value = warm; u.uSun.value.copy(sun); u.uMoon.value.copy(moon); u.uT.value = t;
  return <mesh material={mat} renderOrder={-10} frustumCulled={false} position={cam}><sphereGeometry args={[1500, 48, 24]} /></mesh>;
};

// ---------------- the river (flow shader) ----------------
const riverGLSL = `float riverZ(float x){ return x<40.0 ? 0.0 : 14.0*(1.0-cos((x-40.0)/60.0)); }`;
const waterVS = `${riverGLSL}
uniform float uT; varying vec3 vW;
#include <fog_pars_vertex>
void main(){ vec4 wp=modelMatrix*vec4(position,1.0);
  wp.y += 0.06*sin(wp.x*0.7-uT*3.0+wp.z*0.3)+0.04*sin(wp.x*1.3-uT*4.2-wp.z*0.8);
  vW=wp.xyz; vec4 mvPosition=viewMatrix*wp; gl_Position=projectionMatrix*mvPosition;
  #include <fog_vertex>
}`;
const waterFS = `${riverGLSL}
uniform float uT; uniform vec3 uDeep; uniform vec3 uShallow; uniform vec3 uHor; uniform vec3 uZen; uniform vec3 uLDir; uniform vec3 uLCol; uniform float uFoamL;
uniform vec2 uPiles[10]; uniform vec4 uRafts[24];
varying vec3 vW;
#include <fog_pars_fragment>
float hash(vec2 p){ return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453); }
float noise(vec2 p){ vec2 i=floor(p), f=fract(p); f=f*f*(3.0-2.0*f); return mix(mix(hash(i),hash(i+vec2(1,0)),f.x),mix(hash(i+vec2(0,1)),hash(i+vec2(1,1)),f.x),f.y); }
float fbm(vec2 p){ return noise(p)*0.55+noise(p*2.03+7.1)*0.28+noise(p*4.1+3.3)*0.17; }
void main(){
  vec2 p=vW.xz; float rz=riverZ(p.x); float d=abs(p.y-rz);
  float spd=2.6*(1.0-0.55*smoothstep(4.0,11.0,d));                       // faster in the middle
  vec2 fl=vec2(uT*spd,0.0);
  float dist=length(cameraPosition-vW); float df=exp(-dist/60.0);
  float e=0.15; vec2 s=vec2(0.35,0.9);
  float h0=fbm(p*s-fl*s.x), hx=fbm((p+vec2(e,0.0))*s-fl*s.x), hz=fbm((p+vec2(0.0,e))*s-fl*s.x);
  float k0=noise(p*vec2(1.2,2.6)-fl*1.4), kx=noise((p+vec2(e,0.0))*vec2(1.2,2.6)-fl*1.4), kz=noise((p+vec2(0.0,e))*vec2(1.2,2.6)-fl*1.4);
  vec3 N=normalize(vec3(-(hx-h0)/e*0.5-(kx-k0)/e*0.18*df, 1.0, -(hz-h0)/e*0.5-(kz-k0)/e*0.18*df));
  vec3 Vv=normalize(cameraPosition-vW);
  float fres=0.03+0.97*pow(1.0-max(dot(N,Vv),0.0),5.0);
  vec3 R=reflect(-Vv,N); vec3 sky=mix(uHor,uZen,clamp(R.y*1.5,0.0,1.0));
  vec3 base=mix(uShallow,uDeep,smoothstep(2.0,9.0,RIVER_HW_-d));
  vec3 col=mix(base*(0.85+0.3*h0), sky, fres*0.8);
  col += uLCol*(pow(max(dot(R,uLDir),0.0),80.0)*0.5+pow(max(dot(R,uLDir),0.0),600.0)*1.5);
  // white water: streaks stretched along the flow, stronger in the middle current and at the banks
  float st=fbm(vec2((p.x-uT*spd*1.1)*0.25,p.y*1.6));
  float foam=smoothstep(0.62,0.82,st)*(0.35+0.4*smoothstep(6.0,0.0,d));
  foam+=smoothstep(RIVER_HW_-2.2,RIVER_HW_-0.2,d)*smoothstep(0.35,0.7,noise(p*vec2(0.8,2.0)-fl*0.8))*0.9;
  for(int i=0;i<10;i++){ vec2 q=p-uPiles[i]; if(q.x>-0.6){ float w=exp(-q.y*q.y*3.0/(1.0+max(q.x,0.0)*0.35))*exp(-max(q.x,0.0)/7.0); foam+=w*smoothstep(0.3,0.7,noise(vec2(q.x*1.5-uT*4.0,q.y*3.0)))*1.2+exp(-dot(q,q)*6.0)*0.8; } }
  for(int i=0;i<24;i++){ vec4 r=uRafts[i]; if(r.w<=0.0) continue; vec2 q=(p-r.xy); float bow=exp(-pow(max(abs(q.y)-1.6,0.0),2.0)*3.0)*smoothstep(-2.6,-1.6,q.x)*smoothstep(4.0,1.6,q.x)*smoothstep(0.3,0.0,abs(abs(q.y)-1.7)-0.2); float wake=exp(-q.y*q.y*0.4)*smoothstep(1.6,-1.6,q.x)*exp(min(q.x,0.0)/9.0)*step(q.x,0.0);
    foam+=(bow*0.8+wake*smoothstep(0.45,0.75,noise(vec2(q.x*0.8-uT*2.0,q.y*2.0)))*0.6)*r.w; }
  col=mix(col, vec3(0.93,0.96,0.97)*uFoamL, clamp(foam,0.0,0.9));
  gl_FragColor=vec4(col,1.0);
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
  #include <fog_fragment>
}`.replace(/RIVER_HW_/g, RIVER_HW.toFixed(1));
export type RiverP = { t: number; cam: THREE.Vector3; deep: string; shallow: string; hor: string; zen: string; lDir: THREE.Vector3; lCol: string; foamL: number; rafts?: THREE.Vector4[] };
export const River: React.FC<RiverP> = (p) => {
  const mat = useMemo(() => new THREE.ShaderMaterial({ vertexShader: waterVS, fragmentShader: waterFS, fog: true,
    uniforms: THREE.UniformsUtils.merge([THREE.UniformsLib.fog, { uT: { value: 0 }, uDeep: { value: new THREE.Color() }, uShallow: { value: new THREE.Color() }, uHor: { value: new THREE.Color() }, uZen: { value: new THREE.Color() },
      uLDir: { value: V(0, 1, 0) }, uLCol: { value: new THREE.Color() }, uFoamL: { value: 1 },
      uPiles: { value: PILES_Z.flatMap((z) => [new THREE.Vector2(-1.3, z), new THREE.Vector2(1.3, z)]) }, uRafts: { value: Array.from({ length: 24 }, () => new THREE.Vector4(0, 0, 0, 0)) } }]) }), []);
  const u = mat.uniforms; u.uT.value = p.t; u.uDeep.value.set(p.deep); u.uShallow.value.set(p.shallow); u.uHor.value.set(p.hor); u.uZen.value.set(p.zen); u.uLDir.value.copy(p.lDir).normalize(); u.uLCol.value.set(p.lCol); u.uFoamL.value = p.foamL;
  const R = u.uRafts.value as THREE.Vector4[]; for (let i = 0; i < 24; i++) R[i].copy(p.rafts?.[i] ?? new THREE.Vector4(0, 0, 0, 0));
  const geo = useMemo(() => { const g = new THREE.PlaneGeometry(260, 140, 260, 70); g.rotateX(-Math.PI / 2); return g; }, []);
  const cx = Math.round(p.cam.x / 4) * 4, cz = Math.round(p.cam.z / 4) * 4;
  return <mesh geometry={geo} material={mat} position={[cx, 0, cz]} frustumCulled={false} />;
};

// ---------------- terrain ----------------
const TX0 = -260, TX1 = 480, TZ0 = -150, TZ1 = 150;
const terrainGeo = (() => { const W = TX1 - TX0, D = TZ1 - TZ0; const g = new THREE.PlaneGeometry(W, D, 370, 200); g.rotateX(-Math.PI / 2); g.translate((TX0 + TX1) / 2, 0, (TZ0 + TZ1) / 2);
  const p = g.attributes.position as THREE.BufferAttribute; const col: number[] = []; const c = new THREE.Color();
  for (let i = 0; i < p.count; i++) { const x = p.getX(i), z = p.getZ(i); const y = groundH(x, z); p.setY(i, y); const d = Math.abs(z - riverZ(x));
    const mud = 1 - sm(RIVER_HW + 0.5, RIVER_HW + 4.5, d); const path = (Math.abs(x - 0) < 1.8 && z < -16 && z > -38) ? 1 : (z > 16 && z < 150 && Math.abs(x) < 12) ? sm(12, 9, Math.abs(x)) * 0.7 : 0;
    const lush = sm(240, 330, x); const n = vn2(x * 0.08, z * 0.08);
    c.set("#ffffff").lerp(new THREE.Color("#d8c8a0"), 0.25 * n);
    c.lerp(new THREE.Color("#e0c9a0"), mud * 0.85); c.lerp(new THREE.Color("#c8a47a"), path * 0.9);
    if (y < -0.2) c.lerp(new THREE.Color("#8a7a62"), 0.9);
    c.lerp(new THREE.Color("#d8ffb0"), lush * 0.5 * (1 - mud)); col.push(c.r, c.g, c.b); }
  g.setAttribute("color", new THREE.Float32BufferAttribute(col, 3)); g.computeVertexNormals(); return g; })();
const TUFTS = (() => { const g = rnd(41); const o: [number, number, number, number, number][] = []; while (o.length < 14000) { const x = -90 + g() * 200, z = (g() - 0.5) * 200; const d = Math.abs(z - riverZ(x)); if (d < RIVER_HW + 3.5) continue;
  if (Math.abs(x) < 2.4 && Math.abs(z) < 75) continue; if (Math.abs(x) < 13 && z > 15 && z < 150 && g() < 0.8) continue; o.push([x, groundH(x, z), z, 0.5 + g() * 0.7, g() * 3]); } return o; })();
const tuftGeo = (() => { const a = new THREE.PlaneGeometry(0.7, 0.45); a.translate(0, 0.2, 0); const b = a.clone(); b.rotateY(Math.PI / 2); const c = a.clone(); c.rotateY(Math.PI / 4);
  const pos: number[] = [], uv: number[] = [], idx: number[] = []; let base = 0; for (const gg of [a, b, c]) { pos.push(...(gg.attributes.position.array as any)); uv.push(...(gg.attributes.uv.array as any)); idx.push(...Array.from(gg.index!.array).map((v) => v + base)); base += gg.attributes.position.count; }
  const G = new THREE.BufferGeometry(); G.setAttribute("position", new THREE.Float32BufferAttribute(pos, 3)); G.setAttribute("uv", new THREE.Float32BufferAttribute(uv, 2)); G.setIndex(idx); G.computeVertexNormals();
  const n = G.attributes.normal as THREE.BufferAttribute; for (let i = 0; i < n.count; i++) n.setXYZ(i, 0, 1, 0); return G; })();
const Tufts: React.FC = () => { const mat = useMemo(() => new THREE.MeshStandardMaterial({ map: bladeTex(), alphaTest: 0.5, side: THREE.DoubleSide, roughness: 0.95 }), []);
  const ref = React.useRef<THREE.InstancedMesh>(null);
  React.useLayoutEffect(() => { const o = new THREE.Object3D(); const c = new THREE.Color(); TUFTS.forEach(([x, y, z, s, ry], i) => { o.position.set(x, y - 0.03, z); o.rotation.set(0, ry, 0); o.scale.set(s, s * (0.8 + (ry % 1) * 0.6), s); o.updateMatrix(); ref.current?.setMatrixAt(i, o.matrix);
    c.setHSL(0.24 + ((ry * 7) % 1 - 0.5) * 0.06, 0.25, 0.75 + ((ry * 13) % 1) * 0.35); ref.current?.setColorAt(i, c); });
    if (ref.current) { ref.current.instanceMatrix.needsUpdate = true; if (ref.current.instanceColor) ref.current.instanceColor.needsUpdate = true; } }, []);
  return <instancedMesh ref={ref} args={[tuftGeo, mat, TUFTS.length]} receiveShadow />; };
// bank rocks (half sunk at the water line) and boulders on the meadows
const BANK_ROCKS = (() => { const g = rnd(91); const o: [number, number, number, number, number, number][] = []; for (let i = 0; i < 150; i++) { const x = -120 + g() * 400; const side = g() > 0.5 ? 1 : -1; if (Math.abs(x) < 5) continue;
  const z = riverZ(x) + side * (RIVER_HW - 0.5 + g() * 2.5); const s = 0.5 + g() * 1.4; o.push([x, z, s, s * (0.5 + g() * 0.4), s * (0.7 + g() * 0.6), g() * 6]); }
  for (let i = 0; i < 5; i++) { const x = 60 + i * 37; o.push([x, riverZ(x) + (g() - 0.5) * 8, 1.2 + g(), 0.9 + g() * 0.5, 1.3 + g(), g() * 6]); }   // rocks mid-stream downriver
  return o; })();
// trees: around the village, along the banks and in the new valley
const TREES = (() => { const g = rnd(8); const o: [number, number, number, number][] = []; let n = 0;
  while (o.length < 190 && n++ < 6000) { const x = -120 + g() * 560, z = (g() - 0.5) * 260; const d = Math.abs(z - riverZ(x)); if (d < RIVER_HW + 5) continue;
    if (x > -40 && x < 42 && z < -14 && z > -62 && !(Math.abs(x) > 26 || z < -50)) continue; if (Math.abs(x) < 44 && z > 14 && z < 150) continue; if (Math.abs(x) < 4) continue;
    o.push([x, groundH(x, z), z, 0.8 + g() * 0.9]); } return o; })();
export const Terrain: React.FC<{ T: Tex }> = ({ T }) => {
  const M = useMemo(() => ({ grass: std({ map: meadowTex(92, 37), vertexColors: true, roughness: 0.95 }), rock: pbr(T, "castle_wall_slates", 1, 1, { color: "#b8b2a6", roughness: 0.92 }), rock2: pbr(T, "castle_wall_slates", 1, 1, { color: "#a09a8e", roughness: 0.95 }),
    leaf: std({ map: leafTex(), roughness: 0.9 }), leaf2: std({ map: leafTex(), color: "#c8e8a0", roughness: 0.9 }), leaf3: std({ map: leafTex(), color: "#e8f0a0", roughness: 0.9 }), trunk: pbr(T, "rough_wood", 1, 2, { color: "#7a5a40" }) }), [T]);
  return <group>
    <mesh geometry={terrainGeo} material={M.grass} receiveShadow />
    {BANK_ROCKS.map(([x, z, sx, sy, sz, ry], i) => <mesh key={i} geometry={ROCK_GEOS[i % 5]} material={i % 3 ? M.rock : M.rock2} position={[x, Math.min(0.1, groundH(x, z)) - 0.15, z]} scale={[sx, sy, sz]} rotation={[0, ry, 0]} castShadow receiveShadow />)}
    {TREES.map(([x, y, z, s], i) => <group key={i} position={[x, y - 0.1, z]} scale={s}>
      <mesh material={M.trunk} position={[0, 1.2, 0]} castShadow><cylinderGeometry args={[0.18, 0.26, 2.4, 8]} /></mesh>
      {[[0, 3.3, 0, 1.5], [0.8, 2.8, 0.3, 1.05], [-0.7, 2.9, -0.2, 1.1], [0.1, 4.2, 0.2, 1.05], [-0.2, 2.7, 0.8, 0.95]].map(([cx, cy, cz, cr], k) => <mesh key={k} material={x > 280 && k === 3 ? M.leaf3 : (i + k) % 3 ? M.leaf : M.leaf2} position={[cx, cy, cz]} scale={[cr, cr * 0.9, cr]} castShadow><icosahedronGeometry args={[1, 3]} /></mesh>)}</group>)}
    <Tufts />
  </group>;
};

// ---------------- the bridge (planks vanish one by one: k = how many are left, from the south end) ----------------
export const plankZ = (i: number) => BR.z1 - 0.15 - i * ((BR.z1 - BR.z0 - 0.3) / (PLANK_N - 1));
export const Bridge: React.FC<{ T: Tex; left: number; t: number; lift?: number }> = ({ T, left, t, lift = -1 }) => {
  const M = useMemo(() => ({ plank: pbr(T, "rough_wood", 0.6, 0.2, { color: "#b08a62", roughness: 0.85 }), pile: pbr(T, "dark_wooden_planks", 1, 2, { color: "#7a5a40", roughness: 0.9 }), beam: pbr(T, "dark_wooden_planks", 4, 0.3, { color: "#8a6a4a" }),
    rope: std({ color: "#c8a878", roughness: 1 }) }), [T]);
  const r = rnd(3); const nLeft = Math.round(left * PLANK_N); const beams = left > 0.02;
  return <group>
    {PILES_Z.map((z) => [-1.3, 1.3].map((x) => <mesh key={`${z}${x}`} material={M.pile} position={[x, -1.05, z]} rotation={[Math.sin(z * 3 + x) * 0.03, 0, Math.cos(z * 2 + x) * 0.03]} castShadow receiveShadow><cylinderGeometry args={[0.2, 0.24, 4.2, 10]} /></mesh>))}
    {PILES_Z.map((z) => <mesh key={z} material={M.beam} position={[0, BR.y - 0.25, z]} castShadow visible={beams && z < BR.z0 + left * (BR.z1 - BR.z0)}><boxGeometry args={[3.2, 0.24, 0.26]} /></mesh>)}
    {beams && [-1.2, 1.2].map((x) => <mesh key={x} material={M.beam} position={[x, BR.y - 0.12, BR.z0 + left * (BR.z1 - BR.z0) / 2]} castShadow receiveShadow scale={[1, 1, left]}><boxGeometry args={[0.22, 0.2, BR.z1 - BR.z0]} /></mesh>)}
    {Array.from({ length: PLANK_N }, (_, i) => { const j = PLANK_N - 1 - i; const z = plankZ(j); const w = r(), w2 = r(); const gone = j < PLANK_N - nLeft;
      const fly = j === PLANK_N - nLeft - 1 && lift >= 0 ? lift : -1; if (gone && fly < 0) return null;
      const y = BR.y + (fly >= 0 ? fly * 1.6 : 0), rx = fly >= 0 ? fly * 0.6 : (w - 0.5) * 0.04;
      return <mesh key={j} material={M.plank} position={[(w2 - 0.5) * 0.08, y, z + (fly >= 0 ? fly * 0.8 : 0)]} rotation={[rx, (w - 0.5) * 0.03, (w2 - 0.5) * 0.04]} castShadow receiveShadow><boxGeometry args={[BR.w * (0.94 + w * 0.08), 0.07, 0.27]} /></mesh>; })}
    {/* rope rails on short posts */}
    {beams && [-1.45, 1.45].map((x) => <group key={x}>{Array.from({ length: 12 }, (_, i) => { const z = BR.z0 + 0.3 + i * ((BR.z1 - BR.z0 - 0.6) / 11); if (z > BR.z0 + left * (BR.z1 - BR.z0) + 0.2) return null;
      return <mesh key={i} material={M.pile} position={[x, BR.y + 0.5, z]} castShadow><cylinderGeometry args={[0.05, 0.06, 1.1, 6]} /></mesh>; })}
      <mesh material={M.rope} position={[x, BR.y + 0.95 - 0.08, BR.z0 + left * (BR.z1 - BR.z0) / 2]} rotation={[Math.PI / 2, 0, 0]} scale={[1, Math.max(0.001, left), 1]}><cylinderGeometry args={[0.03, 0.03, BR.z1 - BR.z0, 5]} /></mesh></group>)}
    {/* abutments on both banks */}
    {[BR.z0 - 1.4, BR.z1 + 1.4].map((z) => <mesh key={z} material={M.pile} position={[0, BANK_Y - 0.25, z]} receiveShadow castShadow><boxGeometry args={[3.6, 0.6, 3.0]} /></mesh>)}
    {void t}
  </group>;
};

// ---------------- village (north bank) ----------------
type House = [number, number, number, number, number, number]; // x, z, ry, w, d, roof(0 straw 1 tile)
export const HOUSES: House[] = [[-14, -32, 0.15, 5, 4, 0], [-24, -21, 0.5, 4.4, 3.6, 1], [-4, -26, -0.1, 4.2, 3.4, 1], [12, -38, 0.2, 5, 4, 0], [-8, -44, -0.25, 4.6, 3.8, 1], [20, -30, -0.4, 4, 3.4, 1],
  [-30, -36, 0.3, 4.6, 3.8, 0], [-20, -50, -0.1, 4.2, 3.6, 1], [6, -52, 0.15, 5, 4, 0], [24, -46, -0.3, 4.4, 3.6, 1], [32, -24, 0.6, 4, 3.4, 0], [-36, -24, -0.3, 4.2, 3.6, 1], [-2, -60, 0, 4.4, 3.6, 0], [18, -58, 0.3, 4, 3.4, 1]];
export const Village: React.FC<{ T: Tex; night: number; empty: number; t: number; logs: number; raftWork: number }> = ({ T, night, empty, t, logs, raftWork }) => {
  const M = useMemo(() => ({
    plaster: pbr(T, "plastered_wall_04", 1, 1, { color: "#f0e4cc" }), plaster2: pbr(T, "plastered_wall_04", 1, 1, { color: "#e8d8b8" }), beam: pbr(T, "dark_wooden_planks", 0.3, 1, { color: "#6a4a30" }),
    straw: std({ color: "#d4a650", roughness: 0.97 }), strawD: std({ color: "#b48838", roughness: 0.97 }), tile: pbr(T, "red_brick_03", 2, 2, { color: "#c86a50", roughness: 0.8 }),
    door: pbr(T, "dark_wooden_planks", 1, 1, { color: "#7a5236" }), win: new THREE.MeshStandardMaterial({ map: winTex(), emissive: new THREE.Color("#ffb850"), emissiveMap: winTex(), emissiveIntensity: 0 }),
    stone: pbr(T, "castle_wall_slates", 1, 1, { color: "#b8b2a6" }), wood: pbr(T, "rough_wood", 1, 1, { color: "#9a7a58" }), log: pbr(T, "rough_wood", 1, 3, { color: "#a07850" }), cut: std({ color: "#e8c890", roughness: 0.9 }),
    hay: std({ color: "#e0b85a", roughness: 1 }), rope: std({ color: "#c8a878", roughness: 1 }), iron: std({ color: "#3a3a3e", metalness: 0.7, roughness: 0.45 }), water: std({ color: "#2a4a5a", roughness: 0.1 }),
    smoke: new THREE.MeshBasicMaterial({ color: "#d8d8d8", transparent: true, opacity: 0.25, depthWrite: false }) }), [T]);
  M.win.emissiveIntensity = night * (1 - empty) * 1.4;
  const nLogs = Math.round(logs * 21);
  const pileSlots = useMemo(() => { const o: [number, number][] = []; for (let row = 0; row < 6; row++) for (let k = 0; k < 6 - row; k++) o.push([(k - (5 - row) / 2) * 0.46, 0.22 + row * 0.38]); return o; }, []);
  return <group>
    {HOUSES.map(([x, z, ry, w, d, roof], i) => { const y = groundH(x, z); const open = empty > 0 && i % 2 === 0;
      return <group key={i} position={[x, y - 0.05, z]} rotation={[0, ry, 0]}>
        <mesh material={M.stone} position={[0, 0.25, 0]} castShadow receiveShadow><boxGeometry args={[w + 0.3, 0.5, d + 0.3]} /></mesh>
        <mesh material={i % 3 ? M.plaster : M.plaster2} position={[0, 1.75, 0]} castShadow receiveShadow><boxGeometry args={[w, 2.5, d]} /></mesh>
        {[-w / 2 + 0.05, w / 2 - 0.05].map((bx) => <mesh key={bx} material={M.beam} position={[bx, 1.75, d / 2 + 0.02]}><boxGeometry args={[0.16, 2.5, 0.06]} /></mesh>)}
        <mesh material={M.beam} position={[0, 3.0, d / 2 + 0.03]}><boxGeometry args={[w, 0.16, 0.06]} /></mesh>
        <mesh material={M.beam} position={[0, 1.75, d / 2 + 0.02]} rotation={[0, 0, 0.6]}><boxGeometry args={[0.12, 2.6, 0.05]} /></mesh>
        {/* gable roof */}
        {[-1, 1].map((s) => <mesh key={s} material={roof ? M.tile : s > 0 ? M.straw : M.strawD} position={[0, 3.0 + 0.85, s * d / 4 + s * 0.12]} rotation={[s * 0.72, 0, 0]} castShadow receiveShadow><boxGeometry args={[w + 0.6, 0.2, d * 0.72 + 0.25]} /></mesh>)}
        {[-1, 1].map((s) => <mesh key={s} material={i % 3 ? M.plaster : M.plaster2} position={[s * (w / 2 - 0.01), 3.0, 0]} rotation={[0, s * Math.PI / 2, 0]}><shapeGeometry args={[(() => { const sh = new THREE.Shape(); sh.moveTo(-d / 2, 0); sh.lineTo(d / 2, 0); sh.lineTo(0, 1.6); sh.lineTo(-d / 2, 0); return sh; })()]} /></mesh>)}
        <mesh material={M.stone} position={[w / 2 - 0.8, 4.0, -d / 4]} castShadow><boxGeometry args={[0.6, 1.6, 0.6]} /></mesh>
        {night > 0.5 && empty < 0.5 && [0, 1, 2].map((k) => { const u = ((t * 0.25 + k / 3 + i * 0.13) % 1); return <mesh key={k} material={M.smoke} position={[w / 2 - 0.8 + u * 0.8, 5.0 + u * 3, -d / 4]} scale={0.3 + u * 0.8}><sphereGeometry args={[1, 10, 8]} /></mesh>; })}
        {night <= 0.5 && empty < 0.5 && [0, 1, 2].map((k) => { const u = ((t * 0.2 + k / 3 + i * 0.13) % 1); return <mesh key={k} material={M.smoke} position={[w / 2 - 0.8 + u * 1.2, 5.0 + u * 3.5, -d / 4 + u * 0.4]} scale={0.3 + u}><sphereGeometry args={[1, 10, 8]} /></mesh>; })}
        {/* door (swings open when the village is empty) + windows with shutters */}
        <group position={[-w / 2 + 1.1, 0.5, d / 2 + 0.03]} rotation={[0, open ? -1.3 : 0, 0]}><mesh material={M.door} position={[0.45, 0.95, 0]} castShadow><boxGeometry args={[0.9, 1.9, 0.08]} /></mesh></group>
        {open && <mesh position={[-w / 2 + 1.55, 1.45, d / 2 + 0.01]}><planeGeometry args={[0.9, 1.9]} /><meshBasicMaterial color="#1a1410" /></mesh>}
        {[w / 2 - 1.2, 0.3].map((wx) => <group key={wx} position={[wx, 1.85, d / 2 + 0.03]}><mesh material={M.win}><planeGeometry args={[0.75, 0.75]} /></mesh>
          {[-1, 1].map((s) => <mesh key={s} material={M.door} position={[s * 0.58, 0, 0.02]} rotation={[0, s * (empty > 0 ? 0.3 : 0.9), 0]}><boxGeometry args={[0.4, 0.8, 0.04]} /></mesh>)}</group>)}
      </group>; })}
    {/* well in the square */}
    <group position={SQUARE.toArray()}>
      <mesh material={M.stone} position={[0, 0.45, 0]} castShadow receiveShadow><cylinderGeometry args={[1.0, 1.05, 0.9, 20, 1, true]} /></mesh>
      <mesh material={M.stone} position={[0, 0.9, 0]}><torusGeometry args={[1.0, 0.09, 8, 24]} /></mesh>
      <mesh material={M.water} position={[0, 0.5, 0]} rotation={[-Math.PI / 2, 0, 0]}><circleGeometry args={[0.95, 20]} /></mesh>
      {[-1, 1].map((s) => <mesh key={s} material={M.wood} position={[s * 0.95, 1.5, 0]} castShadow><boxGeometry args={[0.12, 1.4, 0.12]} /></mesh>)}
      <mesh material={M.wood} position={[0, 2.2, 0]} rotation={[0, 0, Math.PI / 2]}><cylinderGeometry args={[0.07, 0.07, 2.1, 8]} /></mesh>
      {[-1, 1].map((s) => <mesh key={s} material={M.straw} position={[0, 2.55, s * 0.35]} rotation={[s * 0.8, 0, 0]} castShadow><boxGeometry args={[2.4, 0.08, 0.9]} /></mesh>)}
      <mesh material={M.wood} position={[0.2, 1.4 + Math.sin(t * 2) * 0.05, 0]} castShadow><cylinderGeometry args={[0.2, 0.16, 0.3, 10]} /></mesh>
    </group>
    {/* goat pen: fence + hay + a little shed */}
    <group position={PEN.toArray()}>
      {Array.from({ length: 16 }, (_, i) => { const a = (i / 16) * Math.PI * 2; return <mesh key={i} material={M.wood} position={[Math.cos(a) * 4, 0.55, Math.sin(a) * 3]} castShadow><boxGeometry args={[0.12, 1.1, 0.12]} /></mesh>; })}
      {[0.4, 0.85].map((y) => Array.from({ length: 16 }, (_, i) => { const a = ((i + 0.5) / 16) * Math.PI * 2; const L = 1.6; return <mesh key={`${y}${i}`} material={M.wood} position={[Math.cos(a) * 3.98, y, Math.sin(a) * 2.98]} rotation={[0, -Math.atan2(Math.cos(a) * 3, -Math.sin(a) * 4) , 0]} castShadow><boxGeometry args={[L, 0.08, 0.06]} /></mesh>; }))}
      <mesh material={M.hay} position={[1.6, 0.45, -1.2]} rotation={[0, 0.4, Math.PI / 2]} castShadow><cylinderGeometry args={[0.55, 0.55, 1.1, 16]} /></mesh>
      <mesh material={M.door} position={[-2.2, 0.8, -1.6]} castShadow><boxGeometry args={[1.8, 1.6, 1.3]} /></mesh>
      <mesh material={M.straw} position={[-2.2, 1.75, -1.6]} rotation={[0.2, 0, 0]} castShadow><boxGeometry args={[2.1, 0.12, 1.7]} /></mesh>
    </group>
    {/* hero's yard: log pile (grows when the enemy pays), saw-horse, rope coils, workbench */}
    <group position={PILE_P.toArray()} rotation={[0, 0.3, 0]}>
      {pileSlots.slice(0, nLogs).map(([x, y], i) => <group key={i} position={[x, y, 0]}><mesh material={M.log} rotation={[Math.PI / 2, 0, 0]} castShadow receiveShadow><cylinderGeometry args={[0.22, 0.22, 4.2, 14]} /></mesh>
        {[-1, 1].map((s) => <mesh key={s} material={M.cut} position={[0, 0, s * 2.101]} rotation={[0, s > 0 ? 0 : Math.PI, 0]}><circleGeometry args={[0.215, 14]} /></mesh>)}</group>)}
    </group>
    <group position={YARD.toArray()}>
      <mesh material={M.wood} position={[1.8, 0.7, 1.0]} castShadow><boxGeometry args={[2.0, 0.12, 0.8]} /></mesh>
      {[[-0.8, -0.3], [0.8, -0.3], [-0.8, 0.3], [0.8, 0.3]].map(([a, b], i) => <mesh key={i} material={M.wood} position={[1.8 + a, 0.33, 1.0 + b]}><boxGeometry args={[0.08, 0.66, 0.08]} /></mesh>)}
      {[0, 1].map((k) => <mesh key={k} material={M.rope} position={[3.2, 0.12 + k * 0.12, -0.4]} rotation={[-Math.PI / 2, 0, 0]} castShadow><torusGeometry args={[0.38 - k * 0.05, 0.06, 8, 24]} /></mesh>)}
      {/* the raft he builds at night (raftWork 0..1: logs placed, then ropes) */}
      {raftWork > 0 && <group position={[0.5, 0.25, -2.2]} rotation={[0, 0.2, 0]}>
        {Array.from({ length: 7 }, (_, i) => i < raftWork * 9 && <mesh key={i} material={M.log} position={[(i - 3) * 0.44, 0, 0]} rotation={[Math.PI / 2, 0, 0]} castShadow receiveShadow><cylinderGeometry args={[0.22, 0.22, 4, 14]} /></mesh>)}
        {[-1.3, 0, 1.3].map((z, k) => raftWork > 0.75 + k * 0.08 && <mesh key={z} material={M.rope} position={[0, 0.02, z]} rotation={[0, 0, Math.PI / 2]}><cylinderGeometry args={[0.25, 0.25, 3.15, 12, 1, true]} /></mesh>)}
      </group>}
    </group>
    {/* haystacks, carts, fences around the village */}
    {[[-30, -46], [28, -36], [-12, -56], [34, -52]].map(([x, z], i) => <mesh key={i} material={M.hay} position={[x, groundH(x, z) + 0.9, z]} castShadow receiveShadow><sphereGeometry args={[1.3, 16, 12, 0, Math.PI * 2, 0, Math.PI / 1.7]} /></mesh>)}
  </group>;
};

// ---------------- enemy camp (south bank): tents, fires, banners ----------------
const TENTS: [number, number, number][] = [[-18, 44, 0], [-25, 56, 1], [18, 46, 1], [23, 58, 0], [-31, 70, 0], [31, 72, 1], [-21, 82, 1], [21, 84, 0], [-35, 48, 1], [36, 50, 0], [-28, 96, 0], [28, 98, 1]];
export const FIRES = [V(-15, BANK_Y, 52), V(15, BANK_Y, 54), V(-24, BANK_Y, 66), V(25, BANK_Y, 66), V(-16, BANK_Y, 90)];
export const Camp: React.FC<{ T: Tex; t: number; fire: number }> = ({ T, t, fire }) => {
  const M = useMemo(() => ({ c0: std({ map: canvasTex(1, "#c8b48a"), roughness: 0.95, side: THREE.DoubleSide }), c1: std({ map: canvasTex(2, "#a63a34"), roughness: 0.9, side: THREE.DoubleSide }),
    pole: pbr(T, "rough_wood", 1, 2, { color: "#7a5a40" }), log: pbr(T, "rough_wood", 1, 1, { color: "#6a4a30" }), stone: pbr(T, "castle_wall_slates", 1, 1, { color: "#9a958a" }),
    flame: new THREE.MeshBasicMaterial({ map: glowTex(), transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, toneMapped: false }), banner: std({ color: "#7a1e28", side: THREE.DoubleSide }), gold: std({ color: "#e8b830", metalness: 0.5, roughness: 0.35 }) }), [T]);
  return <group>
    {TENTS.map(([x, z, k], i) => <group key={i} position={[x, groundH(x, z), z]} rotation={[0, (i * 1.3) % 3, 0]}>
      <mesh material={k ? M.c1 : M.c0} position={[0, 1.2, 0]} castShadow receiveShadow><coneGeometry args={[2.2, 2.6, 8, 1, true]} /></mesh>
      <mesh material={M.pole} position={[0, 1.6, 0]}><cylinderGeometry args={[0.05, 0.05, 3.2, 6]} /></mesh>
      <mesh material={M.banner} position={[0.35, 3.0, 0]} rotation={[0, Math.sin(t * 3 + i) * 0.4, 0]}><planeGeometry args={[0.7, 0.4, 4, 1]} /></mesh></group>)}
    {FIRES.map((p, i) => <group key={i} position={p.toArray()}>
      {Array.from({ length: 8 }, (_, k) => <mesh key={k} material={M.stone} position={[Math.cos(k * 0.785) * 0.7, 0.12, Math.sin(k * 0.785) * 0.7]} castShadow><dodecahedronGeometry args={[0.2, 0]} /></mesh>)}
      {[0, 1.1, 2.2].map((a) => <mesh key={a} material={M.log} position={[0, 0.15, 0]} rotation={[Math.PI / 2, 0, a]}><cylinderGeometry args={[0.08, 0.08, 1.1, 8]} /></mesh>)}
      {fire > 0 && [0, 1, 2, 3].map((k) => { const u = ((t * 1.6 + k / 4 + i * 0.3) % 1); return <sprite key={k} material={M.flame} position={[Math.sin(t * 7 + k) * 0.1, 0.3 + u * 1.1, Math.cos(t * 6 + k) * 0.1]} scale={(1.3 - u * 0.8) * fire} />; })}
      {fire > 0 && <pointLight position={[0, 1.0, 0]} intensity={fire * (14 + 3 * Math.sin(t * 13 + i))} distance={14} decay={1.6} color="#ff9a40" />}
    </group>)}
    {/* the general's banner at the camp gate */}
    {[-3.5, 3.5].map((x) => <group key={x} position={[x, BANK_Y, 30]}><mesh material={M.pole} position={[0, 2.5, 0]} castShadow><cylinderGeometry args={[0.07, 0.07, 5, 8]} /></mesh>
      <mesh material={M.gold} position={[0, 5.1, 0]}><sphereGeometry args={[0.12, 10, 8]} /></mesh>
      <mesh material={M.banner} position={[0, 3.6, 0.0]} rotation={[0, Math.PI / 2 + Math.sin(t * 2 + x) * 0.15, 0]}><planeGeometry args={[1.0, 2.2, 4, 6]} /></mesh></group>)}
  </group>;
};

// ---------------- flames floating above (torches in the army, lanterns) ----------------
export const Flames: React.FC<{ pts: THREE.Vector3[]; t: number; k: number; size?: number }> = ({ pts, t, k, size = 0.6 }) => {
  const mat = useMemo(() => new THREE.PointsMaterial({ map: glowTex(), size, sizeAttenuation: true, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, toneMapped: false }), [size]);
  const geo = useMemo(() => new THREE.BufferGeometry(), []);
  const arr = new Float32Array(pts.length * 3); pts.forEach((p, i) => { arr[i * 3] = p.x + Math.sin(t * 9 + i) * 0.03; arr[i * 3 + 1] = p.y + Math.abs(Math.sin(t * 11 + i * 2)) * 0.05; arr[i * 3 + 2] = p.z; });
  geo.setAttribute("position", new THREE.BufferAttribute(arr, 3)); mat.opacity = k;
  if (k <= 0) return null;
  return <points geometry={geo} material={mat} frustumCulled={false} />;
};

// ---------------- drawn cards: villagers, goats ----------------
export const CW = 256, CH = 512;
const toTex = (svg: string, w = CW, h = CH) => new Promise<THREE.Texture>((res) => { const img = new Image(); img.onload = () => { const c = document.createElement("canvas"); c.width = w; c.height = h; c.getContext("2d")!.drawImage(img, 0, 0, w, h);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; res(t); }; img.onerror = () => res(new THREE.Texture()); img.src = "data:image/svg+xml;charset=utf-8," + encodeURIComponent(svg); });
const cardSvg = (lk: Look, emo: Emo, arms: Arms, ph: number) => renderToStaticMarkup(<svg xmlns="http://www.w3.org/2000/svg" width={CW} height={CH} viewBox={`0 0 ${CW} ${CH}`}>
  <Char lk={lk} vol emo={emo} arms={arms} x={128} y={490} s={0.5} walk={ph} lean={Math.sin(ph) * 5} /></svg>);
export const GoatSvg: React.FC<{ ph?: number; col?: string }> = ({ ph = 0, col = "#f4f0e6" }) => <g>
  {[[-58, 0], [-34, 1], [40, 2], [62, 3]].map(([x, k]) => <path key={k} d={`M${x} 20 L${x + Math.sin(ph + k * 1.6) * 8} 96`} stroke={INK} strokeWidth={13} strokeLinecap="round" />)}
  <ellipse cx={0} cy={0} rx={92} ry={52} fill={col} stroke={INK} strokeWidth={8} />
  <path d="M-88 -10 C-110 -20 -112 -40 -100 -46" fill="none" stroke={INK} strokeWidth={8} strokeLinecap="round" />
  <g transform="translate(84,-46)"><path d="M-10 0 C-4 -30 20 -40 40 -36 C58 -32 62 -10 54 6 C44 22 18 26 4 20 Z" fill={col} stroke={INK} strokeWidth={8} />
    <path d="M14 -34 C10 -62 26 -78 44 -80" fill="none" stroke="#a08a6a" strokeWidth={10} strokeLinecap="round" /><path d="M30 -32 C34 -56 50 -66 62 -64" fill="none" stroke="#a08a6a" strokeWidth={9} strokeLinecap="round" />
    <path d="M-2 -20 L-26 -12 L-4 -4 Z" fill={col} stroke={INK} strokeWidth={6} strokeLinejoin="round" /><circle cx={30} cy={-12} r={6} fill={INK} /><path d="M44 18 C46 34 40 44 36 48" stroke={INK} strokeWidth={6} fill="none" strokeLinecap="round" /></g></g>;
const goatSvg = (ph: number, col: string) => renderToStaticMarkup(<svg xmlns="http://www.w3.org/2000/svg" width={256} height={256} viewBox="-128 -150 256 256"><GoatSvg ph={ph} col={col} /></svg>);
export const VILL: Look[] = [
  { coat: "#4a7a5a", shade: "#3c6649", deco: "btns", trim: "#e8e1d0", hat: "cap", hatCol: "#6a4a2a" },
  { coat: "#b8703a", shade: "#9c5e30", deco: "none", hat: "hair", hatCol: "#4a3020", stache: true },
  { coat: "#c86a8a", shade: "#ac5674", deco: "btns", trim: "#fff0c8", hat: "hair", hatCol: "#7a4220" },
  { coat: "#5a6aa8", shade: "#4a588c", deco: "tie", tie: "#e8c040", hat: "bowler", hatCol: "#3a2a1c" },
  { coat: "#8a5a9a", shade: "#744a82", deco: "btns", trim: "#f2e2b0", hat: "hair", hatCol: "#c8c8c8" },
  { coat: "#d0a040", shade: "#b08830", deco: "none", hat: "cap", hatCol: "#2a4a6a" },
];
export type Cards = { angry: THREE.Texture[]; wave: THREE.Texture[]; goat: THREE.Texture[] };
let CARDS: Promise<Cards> | null = null;
export const useCards = () => { const [c, setC] = React.useState<Cards | null>(null); const [h] = React.useState(() => delayRender("cards14"));
  React.useEffect(() => { CARDS ??= (async () => ({
      angry: await Promise.all(VILL.map((lk, i) => toTex(cardSvg(lk, (["angry", "angry", "shock", "angry", "angry", "shock"] as Emo[])[i], (["fists", "point", "face", "fists", "up", "hip"] as Arms[])[i], i)))),
      wave: await Promise.all(VILL.map((lk, i) => toTex(cardSvg(lk, (["happy", "laugh", "happy", "smug", "laugh", "happy"] as Emo[])[i], (["wave", "up", "wave", "hip", "wave", "up"] as Arms[])[i], i)))),
      goat: await Promise.all([[0, "#f4f0e6"], [1.5, "#d8c8a8"], [3, "#8a7058"]].map(([p, c]) => toTex(goatSvg(p as number, c as string), 256, 256))) }))();
    CARDS.then((x) => { setC(x); continueRender(h); }).catch(() => continueRender(h)); }, [h]);
  return c; };
const UNIT = 1.7 / 786;
export const personGeo = (() => { const g = new THREE.PlaneGeometry(CW * 2 * UNIT, CH * 2 * UNIT); g.translate(0, (CH * 2 * UNIT) / 2 - (CH - 490) * 2 * UNIT, 0); return g; })();
export const goatGeo = (() => { const g = new THREE.PlaneGeometry(1.3, 1.3); g.translate(0, 0.65 - 0.02 - (256 - 246) / 256 * 1.3 * 0, 0); return g; })();
const CARD_M = new Map<THREE.Texture, THREE.MeshBasicMaterial>();
export const cardM = (t: THREE.Texture) => { if (!CARD_M.has(t)) CARD_M.set(t, new THREE.MeshBasicMaterial({ map: t, alphaTest: 0.5, side: THREE.DoubleSide, toneMapped: false, fog: true })); return CARD_M.get(t)!; };
const shadowM = new THREE.MeshBasicMaterial({ color: "#000", transparent: true, opacity: 0.35, depthWrite: false });
// a drawn person/goat standing at p (on the ground), turned to the camera
export const Card: React.FC<{ tex: THREE.Texture; p: THREE.Vector3; cam: THREE.Vector3; goat?: boolean; s?: number; bri?: number; hop?: number }> = ({ tex, p, cam, goat, s = 1, bri = 1, hop = 0 }) => {
  const m = cardM(tex); m.color.setScalar(bri); const yaw = Math.atan2(cam.x - p.x, cam.z - p.z);
  return <group><mesh geometry={goat ? goatGeo : personGeo} material={m} position={[p.x, p.y + hop, p.z]} rotation={[0, yaw, 0]} scale={s} />
    <mesh material={shadowM} position={[p.x, p.y + 0.03, p.z]} rotation={[-Math.PI / 2, 0, 0]} scale={goat ? [0.6 * s, 0.3 * s, 1] : [0.38 * s, 0.26 * s, 1]}><circleGeometry args={[1, 20]} /></mesh></group>;
};

// ---------------- rafts: 300 of them, 4 abreast, floating downriver ----------------
export const RAFT_N = 300;
const RAFT_R = (() => { const g = rnd(5); return Array.from({ length: RAFT_N }, (_, i) => ({ lane: (i % 4) - 1.5, row: Math.floor(i / 4), j: (g() - 0.5) * 1.2, jz: (g() - 0.5) * 1.6, ph: g() * 6.28, ry: (g() - 0.5) * 0.25, mast: g() > 0.7, goat: g() > 0.6, n: 1 + Math.floor(g() * 3), v: Math.floor(g() * 6), g2: Math.floor(g() * 3) })); })();
export const raftPose = (i: number, head: number, t: number) => { const r = RAFT_R[i]; const x = head - r.row * 5.2 + r.j; const z = riverZ(x) + r.lane * 4.6 + r.jz * 0.4;
  const dz = (riverZ(x + 1) - riverZ(x - 1)) / 2; return { x, z, y: 0.12 + Math.sin(t * 1.7 + r.ph) * 0.06, yaw: Math.atan2(dz, 1) * -1 + r.ry, roll: Math.sin(t * 1.3 + r.ph) * 0.03, pitch: Math.sin(t * 1.1 + r.ph * 2) * 0.025 }; };
export const Rafts: React.FC<{ T: Tex; head: number; t: number; cam: THREE.Vector3; cards: Cards; near?: number }> = ({ T, head, t, cam, cards, near = 26 }) => {
  const logMat = useMemo(() => pbr(T, "rough_wood", 1, 3, { color: "#a8805a", roughness: 0.85 }), [T]);
  const misc = useMemo(() => ({ pole: pbr(T, "rough_wood", 1, 2, { color: "#7a5a40" }), cloth: std({ color: "#e8dcc0", side: THREE.DoubleSide }), rope: std({ color: "#c8a878" }), box: pbr(T, "dark_wooden_planks", 1, 1, { color: "#8a6a4a" }) }), [T]);
  const logGeo = useMemo(() => new THREE.CylinderGeometry(0.22, 0.22, 4, 10).rotateX(Math.PI / 2), []);
  const ref = React.useRef<THREE.InstancedMesh>(null);
  React.useLayoutEffect(() => { const o = new THREE.Object3D(); const q = new THREE.Object3D(); let k = 0;
    for (let i = 0; i < RAFT_N; i++) { const p = raftPose(i, head, t); q.position.set(p.x, p.y, p.z); q.rotation.set(p.pitch, p.yaw + Math.PI / 2, p.roll, "YXZ"); q.updateMatrix();
      for (let l = 0; l < 7; l++) { o.position.set((l - 3) * 0.44, Math.sin(l * 2.3 + i) * 0.02, Math.cos(l * 1.7 + i) * 0.12); o.rotation.set(0, 0, 0); o.updateMatrix(); o.matrix.premultiply(q.matrix); ref.current?.setMatrixAt(k++, o.matrix); } }
    if (ref.current) ref.current.instanceMatrix.needsUpdate = true; });
  // people + goats + masts only on the rafts near the camera (cards); far rafts carry little cloth masts for the read
  const close = RAFT_R.map((_, i) => i).filter((i) => { const p = raftPose(i, head, t); return Math.hypot(p.x - cam.x, p.z - cam.z) < near * 4; });
  return <group>
    <instancedMesh ref={ref} args={[logGeo, logMat, RAFT_N * 7]} castShadow receiveShadow frustumCulled={false} />
    {close.map((i) => { const r = RAFT_R[i]; const p = raftPose(i, head, t); const d = Math.hypot(p.x - cam.x, p.z - cam.z);
      const local = (lx: number, lz: number) => { const c = Math.cos(p.yaw + Math.PI / 2), s = Math.sin(p.yaw + Math.PI / 2); return V(p.x + lx * c + lz * s, p.y + 0.22, p.z - lx * s + lz * c); };
      return <group key={i}>
        {r.mast && <group position={[p.x, p.y, p.z]} rotation={[0, p.yaw + Math.PI / 2, 0]}><mesh material={misc.pole} position={[0, 1.6, 1.2]} castShadow><cylinderGeometry args={[0.05, 0.06, 3.2, 6]} /></mesh>
          <mesh material={misc.cloth} position={[0, 2.1, 1.25]} castShadow><planeGeometry args={[1.6, 1.5, 4, 3]} /></mesh></group>}
        {d < near * 2.2 && Array.from({ length: r.n }, (_, k) => <Card key={k} tex={cards.wave[(r.v + k) % 6]} p={local(-0.9 + k * 0.9, -0.6 + (k % 2) * 0.8)} cam={cam} hop={Math.abs(Math.sin(t * 5 + k + r.ph)) * 0.08} />)}
        {d < near * 2.2 && r.goat && <Card tex={cards.goat[r.g2]} p={local(0.8, 1.1)} cam={cam} goat s={0.75} />}
        {d < near * 2.2 && !r.goat && <mesh material={misc.box} position={local(0.9, 1.2).add(V(0, 0.25, 0))} castShadow><boxGeometry args={[0.6, 0.5, 0.6]} /></mesh>}
      </group>; })}
  </group>;
};
export const raftWater = (head: number, t: number, cam: THREE.Vector3) => { const out: THREE.Vector4[] = []; const idx = RAFT_R.map((_, i) => i).map((i) => ({ i, p: raftPose(i, head, t) })).sort((a, b) => Math.hypot(a.p.x - cam.x, a.p.z - cam.z) - Math.hypot(b.p.x - cam.x, b.p.z - cam.z));
  for (const { p } of idx.slice(0, 24)) out.push(new THREE.Vector4(p.x, p.z, 0, 1)); return out; };
