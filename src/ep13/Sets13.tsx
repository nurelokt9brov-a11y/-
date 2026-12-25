// Ep13 «He Built a Lighthouse That Pulls Ships IN» — game-look 3D sea world (skill shorts-game-look, remarks 45/75):
// animated ocean shader (waves + whirlpool + lighthouse beam on the water + underwater view), night/dawn sky with stars and moon,
// rocky island with a red-white lighthouse, fake reef rocks that float on a giant net, 12 pirate ships with black sails,
// harbor town on the mainland, other coast lighthouses. People are our drawn characters (cards on decks, SVG in close shots).
import React, { useMemo } from "react";
import * as THREE from "three";
// @ts-ignore no types bundled
import { renderToStaticMarkup } from "react-dom/server";
import { delayRender, continueRender } from "remotion";
import { Tex, pbr, rnd, V } from "../ep9/Sets9";
import { Char, Look, Emo, Arms, INK } from "../ep7/Draw2D";
import { meadowTex } from "../ep12/Sprites12";

// ---------------- layout ----------------
export const LAMP = V(0, 17.3, 0);                 // lantern centre (tower on the island at the origin)
export const GALLERY_Y = 16.0;                     // gallery floor around the lantern
export const NET_C = V(0, 0, -27);                 // centre of the fake reef / net, north of the island
export const LH_A = V(-95, 0, -70), LH_B = V(78, 5, -110);  // other coast lighthouses
export const PIER = { x0: 52, x1: 72, z: 34, y: 1.5 };      // harbor pier (runs west from the town)
export const STAIR_O = V(0, 300, 0);               // interior set (spiral stairs) — far above the sea, closed walls
export const STAIR_R = 1.9, STAIR_RISE = 0.2, STAIR_STEP = 0.26; // keeper walks at radius 1.9, step angle (rad)

// ---------------- waves (same formula in JS and GLSL) ----------------
const WV = [[0.8, 0.6, 22, 0.34, 0.9], [-0.5, 0.86, 13, 0.2, 1.3], [0.95, -0.3, 7.5, 0.1, 1.9], [-0.2, -0.98, 3.8, 0.05, 2.7]];
export const waveH = (x: number, z: number, t: number, whirl = 0) => { let h = 0; for (const [dx, dz, L, A, w] of WV) h += A * Math.sin(((dx * x + dz * z) * 2 * Math.PI) / L + t * w);
  const r2 = (x - NET_C.x) ** 2 + (z - NET_C.z) ** 2; return h - whirl * 2.2 * Math.exp(-r2 / 260); };
const wavesGLSL = `
uniform float uT; uniform float uWhirl; uniform vec3 uNetC;
float waveH(vec2 p){ float h=0.0;
  ${WV.map(([dx, dz, L, A, w]) => `h += ${A.toFixed(3)}*sin(dot(vec2(${dx.toFixed(3)},${dz.toFixed(3)}),p)*${((2 * Math.PI) / L).toFixed(5)} + uT*${w.toFixed(3)});`).join("\n  ")}
  vec2 q=p-uNetC.xz; h -= uWhirl*2.2*exp(-dot(q,q)/260.0); return h; }`;

const waterVS = `${wavesGLSL}
varying vec3 vW; varying vec3 vN;
#include <fog_pars_vertex>
void main(){ vec4 wp = modelMatrix*vec4(position,1.0); float e=0.35;
  float h=waveH(wp.xz); float hx=waveH(wp.xz+vec2(e,0.0)); float hz=waveH(wp.xz+vec2(0.0,e));
  wp.y += h; vW = wp.xyz; vN = normalize(vec3(-(hx-h)/e, 1.0, -(hz-h)/e));
  vec4 mvPosition = viewMatrix*wp; gl_Position = projectionMatrix*mvPosition;
  #include <fog_vertex>
}`;
const waterFS = `
uniform float uT; uniform float uWhirl; uniform vec3 uNetC;
uniform vec3 uDeep; uniform vec3 uShallow; uniform vec3 uHor; uniform vec3 uZen; uniform vec3 uLDir; uniform vec3 uLCol;
uniform vec3 uLamp; uniform vec3 uBeamDir; uniform vec3 uBeamCol; uniform float uBeamK; uniform float uGlow; uniform float uReef;
varying vec3 vW; varying vec3 vN;
#include <fog_pars_fragment>
float hash(vec2 p){ return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453); }
float noise(vec2 p){ vec2 i=floor(p), f=fract(p); f=f*f*(3.0-2.0*f); return mix(mix(hash(i),hash(i+vec2(1,0)),f.x),mix(hash(i+vec2(0,1)),hash(i+vec2(1,1)),f.x),f.y); }
void main(){
  vec2 p=vW.xz; vec3 N=vN;
  // soft ripples, fading with distance (no grain)
  float dist=length(cameraPosition-vW); float df=exp(-dist/45.0);
  float n1=noise(p*0.55+vec2(uT*0.35,uT*0.22)), n2=noise(p*0.9-vec2(uT*0.3,uT*0.15)), n3=noise(p*2.2+vec2(uT*0.5,-uT*0.4));
  N=normalize(N+vec3((n1-0.5)*0.18+(n3-0.5)*0.08*df,0.0,(n2-0.5)*0.18+(n3-0.5)*0.08*df));
  vec3 V=normalize(cameraPosition-vW);
  if(!gl_FrontFacing){ // seen from below: teal wavy surface with soft caustics
    float c=noise(p*0.6+uT*0.25)*noise(p*1.1-uT*0.2);
    vec3 col=mix(vec3(0.04,0.3,0.36), vec3(0.42,0.78,0.82), 0.25+0.9*c);
    gl_FragColor=vec4(col,1.0);
    #include <tonemapping_fragment>
    #include <colorspace_fragment>
    return; }
  float fres=0.02+0.98*pow(1.0-max(dot(N,V),0.0),5.0);
  vec3 R=reflect(-V,N);
  vec3 sky=mix(uHor,uZen,clamp(R.y*1.6,0.0,1.0));
  float sss=pow(max(dot(V,-uLDir),0.0),3.0)*0.2;
  vec3 col=mix(uDeep+uShallow*(0.3+0.25*n1)+uShallow*sss, sky, fres*0.85);
  col += uLCol*(pow(max(dot(R,uLDir),0.0),60.0)*0.35+pow(max(dot(R,uLDir),0.0),400.0)*1.2);
  // lighthouse beam on the water + glow around the island
  vec3 d=vW-uLamp; float dl=length(d); vec3 dn=d/dl;
  float cone=smoothstep(0.93,0.995,dot(dn,uBeamDir));
  col += uBeamCol*uBeamK*cone*(0.15+0.6*fres)*exp(-dl/90.0)*0.8;
  col += uBeamCol*uGlow*0.12/(1.0+dl*dl*0.01);
  col += uBeamCol*uBeamK*cone*pow(max(dot(R,-dn),0.0),60.0)*1.0;
  // whirlpool foam spiral
  vec2 q=p-uNetC.xz; float r=length(q); float a=atan(q.y,q.x);
  float sp=sin(a*4.0+log(r+1.0)*9.0-uT*5.0);
  float foam=uWhirl*smoothstep(0.6,1.0,sp)*exp(-r/22.0)*smoothstep(2.0,6.0,r)*(0.6+0.4*n2)*0.7;
  foam += smoothstep(0.7,0.95,noise(p*0.3+uT*0.1))*smoothstep(0.32,0.5,vW.y)*0.12;
  float ri=length(p); foam += smoothstep(15.0,11.0,ri)*smoothstep(0.42,0.8,noise(p*0.7+vec2(uT*0.5,-uT*0.3)))*0.7;
  vec2 rq=(p-uNetC.xz-vec2(0.0,4.0))/vec2(1.5,0.9); float rr=length(rq); foam += step(rq.y,0.4)*smoothstep(2.2,0.0,abs(rr-8.7))*smoothstep(0.45,0.85,noise(p*0.9-uT*0.35))*0.5*uReef;
  col=mix(col,vec3(0.85,0.92,0.95)*(0.35+0.65*length(uLCol)/1.7),clamp(foam,0.0,0.85));
  gl_FragColor=vec4(col,1.0);
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
  #include <fog_fragment>
}`;
export type SeaP = { t: number; whirl: number; cam: THREE.Vector3; deep: string; shallow: string; hor: string; zen: string; lDir: THREE.Vector3; lCol: string; beamDir: THREE.Vector3; beamCol: string; beamK: number; glow: number };
export const Sea: React.FC<SeaP> = (p) => {
  const mat = useMemo(() => new THREE.ShaderMaterial({ vertexShader: waterVS, fragmentShader: waterFS, fog: true, side: THREE.DoubleSide,
    uniforms: THREE.UniformsUtils.merge([THREE.UniformsLib.fog, { uT: { value: 0 }, uWhirl: { value: 0 }, uNetC: { value: NET_C.clone() }, uDeep: { value: new THREE.Color() }, uShallow: { value: new THREE.Color() }, uHor: { value: new THREE.Color() }, uZen: { value: new THREE.Color() },
      uLDir: { value: V(0, 1, 0) }, uLCol: { value: new THREE.Color() }, uLamp: { value: LAMP.clone() }, uBeamDir: { value: V(1, 0, 0) }, uBeamCol: { value: new THREE.Color() }, uBeamK: { value: 0 }, uGlow: { value: 0 }, uReef: { value: 1 } }]) }), []);
  const u = mat.uniforms; u.uT.value = p.t; u.uWhirl.value = p.whirl; u.uDeep.value.set(p.deep); u.uShallow.value.set(p.shallow); u.uHor.value.set(p.hor); u.uZen.value.set(p.zen);
  u.uLDir.value.copy(p.lDir).normalize(); u.uLCol.value.set(p.lCol); u.uBeamDir.value.copy(p.beamDir).normalize(); u.uBeamCol.value.set(p.beamCol); u.uBeamK.value = p.beamK; u.uGlow.value = p.glow;
  const near = useMemo(() => { const g = new THREE.PlaneGeometry(260, 260, 420, 420); g.rotateX(-Math.PI / 2); return g; }, []);
  const far = useMemo(() => { const s = new THREE.Shape(); s.moveTo(-1800, -1800); s.lineTo(1800, -1800); s.lineTo(1800, 1800); s.lineTo(-1800, 1800); const h = new THREE.Path(); h.moveTo(-128, -128); h.lineTo(-128, 128); h.lineTo(128, 128); h.lineTo(128, -128); s.holes.push(h);
    const g = new THREE.ShapeGeometry(s); g.rotateX(-Math.PI / 2); return g; }, []);
  const cx = Math.round(p.cam.x / 2) * 2, cz = Math.round(p.cam.z / 2) * 2;
  return <group><mesh geometry={near} material={mat} position={[cx, 0, cz]} frustumCulled={false} /><mesh geometry={far} material={mat} position={[cx, -0.02, cz]} frustumCulled={false} /></group>;
};

// ---------------- sky: night (stars, moon) → dawn ----------------
const skyVS = `varying vec3 vD; void main(){ vD=normalize(position); gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.0); }`;
const skyFS = `uniform float uDawn; uniform vec3 uSun; uniform vec3 uMoon; uniform float uT; varying vec3 vD;
float hash(vec3 p){ return fract(sin(dot(p,vec3(127.1,311.7,74.7)))*43758.5453); }
float noise(vec3 p){ vec3 i=floor(p), f=fract(p); f=f*f*(3.0-2.0*f); return mix(mix(mix(hash(i),hash(i+vec3(1,0,0)),f.x),mix(hash(i+vec3(0,1,0)),hash(i+vec3(1,1,0)),f.x),f.y),mix(mix(hash(i+vec3(0,0,1)),hash(i+vec3(1,0,1)),f.x),mix(hash(i+vec3(0,1,1)),hash(i+vec3(1,1,1)),f.x),f.y),f.z); }
void main(){ vec3 d=normalize(vD); float h=max(d.y,0.0);
  vec3 nz=vec3(0.03,0.05,0.13), nh=vec3(0.16,0.22,0.36);
  vec3 dz=vec3(0.28,0.45,0.75), dh=vec3(1.0,0.62,0.36);
  vec3 zen=mix(nz,dz,uDawn), hor=mix(nh,dh,uDawn);
  float sunSide=pow(max(dot(normalize(vec3(d.x,0.0,d.z)),normalize(vec3(uSun.x,0.0,uSun.z))),0.0),2.0);
  hor=mix(hor, mix(hor,vec3(1.0,0.45,0.25),0.6), uDawn*sunSide);
  vec3 col=mix(hor,zen,pow(h,0.55));
  // stars
  vec3 sp=d*260.0; float s=step(0.9975,hash(floor(sp))); col+=vec3(0.9,0.95,1.0)*s*(1.0-uDawn)*smoothstep(0.02,0.25,h)*(0.6+0.4*sin(uT*3.0+hash(floor(sp))*20.0));
  // clouds
  float c=noise(d*vec3(3.0,8.0,3.0)+vec3(uT*0.02,0.0,0.0))*0.6+noise(d*vec3(7.0,16.0,7.0))*0.4;
  float cm=smoothstep(0.55,0.8,c)*smoothstep(0.0,0.15,h)*(1.0-smoothstep(0.5,0.9,h));
  float mlit=pow(max(dot(d,normalize(uMoon)),0.0),6.0);
  col=mix(col, mix(vec3(0.2,0.25,0.38)+vec3(0.35,0.38,0.45)*mlit,vec3(1.0,0.72,0.6),uDawn), cm*0.7);
  // moon
  float m=dot(d,normalize(uMoon)); float disc=smoothstep(0.9982,0.9986,m); float crat=0.85+0.15*noise(d*900.0); col=mix(col,vec3(0.96,0.97,0.92)*crat,disc*(1.0-uDawn*0.7)); col+=vec3(0.45,0.55,0.8)*(pow(max(m,0.0),120.0)*0.5+pow(max(m,0.0),12.0)*0.12)*(1.0-uDawn);
  // sun
  float sn=dot(d,normalize(uSun)); col+=vec3(1.0,0.75,0.45)*(smoothstep(0.9985,0.9992,sn)*3.0+pow(max(sn,0.0),60.0)*0.6)*uDawn;
  gl_FragColor=vec4(col,1.0);
  #include <colorspace_fragment>
}`;
export const Sky13: React.FC<{ dawn: number; sun: THREE.Vector3; moon: THREE.Vector3; t: number }> = ({ dawn, sun, moon, t }) => {
  const mat = useMemo(() => new THREE.ShaderMaterial({ vertexShader: skyVS, fragmentShader: skyFS, side: THREE.BackSide, depthWrite: false, fog: false, uniforms: { uDawn: { value: 0 }, uSun: { value: V(1, 0, 0) }, uMoon: { value: V(0, 1, 0) }, uT: { value: 0 } } }), []);
  mat.uniforms.uDawn.value = dawn; mat.uniforms.uSun.value.copy(sun); mat.uniforms.uMoon.value.copy(moon); mat.uniforms.uT.value = t;
  return <mesh material={mat} renderOrder={-10} frustumCulled={false}><sphereGeometry args={[1100, 48, 24]} /></mesh>;
};

// ---------------- canvas textures ----------------
const cvs = (w: number, h: number, draw: (x: CanvasRenderingContext2D) => void) => { const c = document.createElement("canvas"); c.width = w; c.height = h; draw(c.getContext("2d")!); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t; };
const MEMO = new Map<string, THREE.Texture>();
const once = (k: string, f: () => THREE.Texture) => { if (!MEMO.has(k)) MEMO.set(k, f()); return MEMO.get(k)!; };
const stripeTex = () => once("stripes", () => cvs(64, 512, (x) => { x.fillStyle = "#f2efe8"; x.fillRect(0, 0, 64, 512); x.fillStyle = "#c8323c"; for (let i = 0; i < 4; i++) x.fillRect(0, 40 + i * 128, 64, 64);
  const r = rnd(3); for (let i = 0; i < 500; i++) { x.fillStyle = `rgba(80,60,50,${r() * 0.08})`; x.fillRect(r() * 64, r() * 512, 2 + r() * 6, 1 + r() * 3); } }));
const sailTex = (seed: number) => once("sail" + seed, () => cvs(512, 512, (x) => { const r = rnd(seed + 7); x.fillStyle = "#57534e"; x.fillRect(0, 0, 512, 512);
  for (let i = 0; i < 900; i++) { const c = 40 + r() * 30; x.fillStyle = `rgba(${c},${c},${c + 6},0.25)`; x.fillRect(r() * 512, r() * 512, 2 + r() * 60, 1 + r() * 2); }
  x.strokeStyle = "rgba(20,20,24,0.7)"; x.lineWidth = 4; for (let i = 1; i < 6; i++) { x.beginPath(); x.moveTo(i * 85, 0); x.lineTo(i * 85 + 6, 512); x.stroke(); }
  for (let i = 0; i < 3; i++) { x.fillStyle = "rgba(90,84,80,0.45)"; const px = r() * 420, py = r() * 420; x.fillRect(px, py, 40 + r() * 40, 30 + r() * 40); x.strokeStyle = "rgba(200,190,170,0.35)"; x.setLineDash([6, 6]); x.strokeRect(px, py, 50, 40); x.setLineDash([]); }
  const g = x.createLinearGradient(0, 0, 0, 512); g.addColorStop(0, "rgba(0,0,0,0.25)"); g.addColorStop(0.5, "rgba(0,0,0,0)"); g.addColorStop(1, "rgba(0,0,0,0.35)"); x.fillStyle = g; x.fillRect(0, 0, 512, 512);
  if (seed % 2 === 0) { x.save(); x.translate(256, 240); x.fillStyle = "#e6e0d2"; x.beginPath(); x.ellipse(0, -20, 64, 58, 0, 0, 7); x.fill(); x.fillRect(-38, 20, 76, 40); x.fillStyle = "#57534e"; x.beginPath(); x.ellipse(-24, -22, 17, 19, 0, 0, 7); x.ellipse(24, -22, 17, 19, 0, 0, 7); x.fill();
    x.fillRect(-4, 4, 8, 14); x.strokeStyle = "#e6e0d2"; x.lineWidth = 24; x.lineCap = "round"; x.beginPath(); x.moveTo(-96, 90); x.lineTo(96, 170); x.moveTo(96, 90); x.lineTo(-96, 170); x.stroke(); x.restore(); } }));
const winTex = () => once("win", () => cvs(64, 64, (x) => { x.fillStyle = "#ffcf6a"; x.fillRect(0, 0, 64, 64); x.fillStyle = "#3a2a1c"; x.fillRect(29, 0, 6, 64); x.fillRect(0, 29, 64, 6); }));

// ---------------- rocks ----------------
// natural rock: fbm-displaced sphere, layered (stratified) faces, flat underside
const h3 = (x: number, y: number, z: number) => { const v = Math.sin(x * 127.1 + y * 311.7 + z * 74.7) * 43758.5453; return v - Math.floor(v); };
const vn = (x: number, y: number, z: number) => { const ix = Math.floor(x), iy = Math.floor(y), iz = Math.floor(z); const fx = x - ix, fy = y - iy, fz = z - iz; const u = (t: number) => t * t * (3 - 2 * t); const a = u(fx), b = u(fy), c = u(fz);
  const L = (p: number, q: number, k: number) => p + (q - p) * k; const g = (i: number, j: number, k: number) => h3(ix + i, iy + j, iz + k);
  return L(L(L(g(0, 0, 0), g(1, 0, 0), a), L(g(0, 1, 0), g(1, 1, 0), a), b), L(L(g(0, 0, 1), g(1, 0, 1), a), L(g(0, 1, 1), g(1, 1, 1), a), b), c); };
const fbm = (x: number, y: number, z: number) => vn(x, y, z) * 0.5 + vn(x * 2.1, y * 2.1, z * 2.1) * 0.25 + vn(x * 4.3, y * 4.3, z * 4.3) * 0.15 + vn(x * 9, y * 9, z * 9) * 0.1;
const rockGeo = (seed: number) => { const g = new THREE.IcosahedronGeometry(1, 3); const p = g.attributes.position as THREE.BufferAttribute; const o = seed * 13.7;
  for (let i = 0; i < p.count; i++) { const v = V(p.getX(i), p.getY(i), p.getZ(i)); const n = 0.7 + 0.6 * fbm(v.x * 1.2 + o, v.y * 1.2, v.z * 1.2 - o); v.multiplyScalar(n);
    const layer = Math.round(v.y * 3) / 3; v.y = v.y * 0.8 + layer * 0.2;                   // soft ledges
    if (v.y > 0.55) v.y = 0.55 + (v.y - 0.55) * 0.35;                                         // flattened top
    if (v.y < -0.15) v.y = -0.15 + (v.y + 0.15) * 0.3; p.setXYZ(i, v.x, v.y, v.z); }
  g.computeVertexNormals(); return g; };
export const ROCK_GEOS = [1, 2, 3, 4, 5].map(rockGeo);
type RockDef = [number, number, number, number, number, number, number]; // x,y,z, sx,sy,sz, ry
const islandRocks: RockDef[] = (() => { const r = rnd(77); const o: RockDef[] = [[0, 0.2, 0, 8.5, 3.4, 7.8, 0], [4.8, 0, 3.2, 5.5, 2.6, 4.5, 1], [-5.2, 0, 2.4, 5.5, 2.8, 5, 2], [1.8, 0, -5.4, 6, 2.6, 4.2, 0.5], [-3.4, 0, -4.6, 4.6, 2.4, 4.2, 2.4]];
  for (let i = 0; i < 34; i++) { const a = r() * Math.PI * 2, d = 6.5 + r() * 6.5; const sc = 0.6 + r() * 1.8; o.push([Math.cos(a) * d, -0.2 + r() * 0.3, Math.sin(a) * d, sc * (1 + r() * 0.6), sc * (0.4 + r() * 0.5), sc * (1 + r() * 0.6), r() * 6]); } return o; })();
// the "reef": fake hollow rocks floating on the net, in an arc north of the island
export const REEF: RockDef[] = (() => { const r = rnd(91); const o: RockDef[] = []; for (let i = 0; i < 17; i++) { const a = -Math.PI + (i / 16) * Math.PI + (r() - 0.5) * 0.1, d = 7 + r() * 3.5;
  o.push([NET_C.x + Math.cos(a) * d * 1.5, 0, NET_C.z + Math.sin(a) * d * 0.9 + 4, 0.8 + r() * 0.8, 0.6 + r() * 0.6, 0.8 + r() * 0.7, r() * 6]); } return o; })();

// ---------------- lighthouse ----------------
export const Lighthouse: React.FC<{ T: Tex; col: string; on: number; scale?: number; pos?: THREE.Vector3; lever?: number; detail?: boolean }> = ({ T, col, on, scale = 1, pos = V(0, 0, 0), lever = 0, detail = true }) => {
  const M = useMemo(() => ({ tower: new THREE.MeshStandardMaterial({ map: stripeTex(), roughness: 0.75 }), dark: new THREE.MeshStandardMaterial({ color: "#4a5654", roughness: 0.45, metalness: 0.7 }), floor: pbr(T, "concrete_floor_02", 2, 2, { color: "#8a8a86", roughness: 0.8, metalness: 0.3 }), roof: new THREE.MeshStandardMaterial({ color: "#9c2630", roughness: 0.5, metalness: 0.3 }),
    glass: new THREE.MeshPhysicalMaterial({ color: "#cfe6f0", roughness: 0.02, transparent: true, opacity: 0.18, metalness: 0.2, clearcoat: 1, envMapIntensity: 2 }), rust: pbr(T, "rough_wood", 1, 1, { color: "#8a4a2a", roughness: 0.9, metalness: 0.4 }),
    wood: pbr(T, "dark_wooden_planks", 1, 1, { color: "#7a5a40" }), stone: pbr(T, "plastered_wall_04", 2, 1, { color: "#d8d0c4" }), roofT: pbr(T, "red_brick_03", 2, 2, { color: "#7a3a32" }) }), [T]);
  const lamp = useMemo(() => new THREE.MeshBasicMaterial({ color: "#ffffff", toneMapped: false }), []); lamp.color.set(col).multiplyScalar(1 + 1.5 * on);
  const tg = useMemo(() => { const pts: THREE.Vector2[] = []; for (let i = 0; i <= 20; i++) { const y = (i / 20) * 16; pts.push(new THREE.Vector2(1.75 - 0.6 * (y / 16) + 0.08 * Math.max(0, 1 - y / 1.2), y)); } return new THREE.LatheGeometry(pts, 48); }, []);
  return <group position={pos} scale={scale}>
    <mesh geometry={tg} material={M.tower} castShadow receiveShadow />
    <mesh material={M.dark} position={[0, 0.9, 1.72]}><boxGeometry args={[0.9, 1.8, 0.12]} /></mesh>
    {[4.5, 8.5, 12.5].map((y, i) => <mesh key={i} material={M.dark} position={[Math.sin(i * 2.1) * (1.6 - y * 0.035), y, Math.cos(i * 2.1) * (1.6 - y * 0.035)]} rotation={[0, i * 2.1, 0]}><boxGeometry args={[0.35, 0.6, 0.1]} /></mesh>)}
    <mesh material={M.floor} position={[0, GALLERY_Y - 0.1, 0]} receiveShadow castShadow><cylinderGeometry args={[1.9, 1.5, 0.25, 48]} /></mesh>
    <mesh material={M.dark} position={[0, GALLERY_Y + 0.95, 0]}><torusGeometry args={[1.85, 0.025, 8, 64]} /></mesh>
    {detail && <mesh material={M.dark} position={[0, GALLERY_Y + 0.5, 0]}><torusGeometry args={[1.85, 0.015, 6, 64]} /></mesh>}
    {detail && Array.from({ length: 36 }, (_, i) => { const a = (i / 36) * Math.PI * 2; return <mesh key={i} material={M.dark} position={[Math.cos(a) * 1.85, GALLERY_Y + 0.48, Math.sin(a) * 1.85]}><cylinderGeometry args={[0.014, 0.014, 0.95, 6]} /></mesh>; })}
    <mesh material={M.dark} position={[0, GALLERY_Y + 0.2, 0]}><cylinderGeometry args={[1.05, 1.05, 0.4, 24]} /></mesh>
    <mesh material={M.glass} position={[0, GALLERY_Y + 1.4, 0]}><cylinderGeometry args={[1.0, 1.0, 2.0, 24, 1, true]} /></mesh>
    {Array.from({ length: 8 }, (_, i) => { const a = (i / 8) * Math.PI * 2; return <mesh key={i} material={M.dark} position={[Math.cos(a) * 1.0, GALLERY_Y + 1.4, Math.sin(a) * 1.0]}><boxGeometry args={[0.035, 2.0, 0.035]} /></mesh>; })}
    <mesh material={lamp} position={[0, LAMP.y, 0]}><sphereGeometry args={[0.28, 24, 16]} /></mesh>
    <mesh material={M.roof} position={[0, GALLERY_Y + 2.9, 0]} castShadow><coneGeometry args={[1.35, 1.4, 24]} /></mesh>
    <mesh material={M.dark} position={[0, GALLERY_Y + 3.75, 0]}><sphereGeometry args={[0.18, 12, 8]} /></mesh>
    {detail && <group position={[1.25, GALLERY_Y, -0.75]} rotation={[0, -0.55, 0]}>
      <mesh material={M.rust} position={[0, 0.55, 0]}><boxGeometry args={[0.36, 1.1, 0.3]} /></mesh>
      <group position={[0, 1.0, 0.0]} rotation={[0, 0, 0.9 - 1.8 * lever]}><mesh material={M.rust} position={[0, 0.42, 0]}><cylinderGeometry args={[0.035, 0.035, 0.84, 8]} /></mesh>
        <mesh material={M.roof} position={[0, 0.86, 0]}><sphereGeometry args={[0.08, 10, 8]} /></mesh></group></group>}
  </group>;
};
// lever handle world position (for the drawn keeper's hand), lever = 0 up-right … 1 pulled down-left
export const leverWorld = (lever: number) => { const a = 0.9 - 1.8 * lever; const ry = -0.55; const lx = -Math.sin(a) * 0.86, ly = 1.0 + Math.cos(a) * 0.86;
  return V(1.25 + lx * Math.cos(ry), GALLERY_Y + ly, -0.75 - lx * Math.sin(ry)); };

// beam: soft additive cone from the lamp
const beamVS = `varying vec2 vUv; varying vec3 vN; varying vec3 vV; void main(){ vUv=uv; vec4 w=modelMatrix*vec4(position,1.0); vN=normalize(mat3(modelMatrix)*normal); vV=normalize(cameraPosition-w.xyz); gl_Position=projectionMatrix*viewMatrix*w; }`;
const beamFS = `uniform vec3 uCol; uniform float uK; varying vec2 vUv; varying vec3 vN; varying vec3 vV; void main(){ float along=vUv.y; float edge=pow(abs(dot(normalize(vN),normalize(vV))),1.4);
  float a=uK*pow(along,2.4)*edge*0.3; gl_FragColor=vec4(uCol*a,a); }`;
export const Beam: React.FC<{ from: THREE.Vector3; dir: THREE.Vector3; col: string; k: number; len?: number; r?: number }> = ({ from, dir, col, k, len = 150, r = 9 }) => {
  const mat = useMemo(() => new THREE.ShaderMaterial({ vertexShader: beamVS, fragmentShader: beamFS, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide, uniforms: { uCol: { value: new THREE.Color() }, uK: { value: 1 } } }), []);
  const geo = useMemo(() => { const g = new THREE.CylinderGeometry(0.35, r, len, 32, 1, true); g.translate(0, -len / 2, 0); return g; }, [len, r]);
  mat.uniforms.uCol.value.set(col); mat.uniforms.uK.value = k;
  const q = new THREE.Quaternion().setFromUnitVectors(V(0, -1, 0), dir.clone().normalize());
  return <mesh geometry={geo} material={mat} position={from} quaternion={q} frustumCulled={false} renderOrder={5} />;
};

// ---------------- pirate ship ----------------
export const SHIP_L = 16, SHIP_B = 4.8;
const halfW = (u: number) => { const bow = u > 0.62 ? Math.sqrt(Math.max(0, 1 - ((u - 0.62) / 0.38) ** 2)) : 1; const st = u < 0.1 ? 0.82 + 1.8 * u : 1; return (SHIP_B / 2) * bow * st; };
const sheer = (u: number) => 0.9 * ((u - 0.45) * 1.8) ** 2;
const hullGeo = (() => { const NU = 40, NV = 16; const pos: number[] = [], uv: number[] = [], idx: number[] = [];
  for (let i = 0; i <= NU; i++) { const u = i / NU; const z = (u - 0.5) * SHIP_L; const w = Math.max(0.02, halfW(u)); const top = 1.95 + sheer(u); const D = 2.7 - 0.6 * Math.abs(u - 0.5);
    for (let j = 0; j <= NV; j++) { const v = j / NV; const th = Math.PI * v; const x = w * Math.cos(th) * (0.82 + 0.18 * Math.sin(th)); const y = top - (top + D - 1.25) * Math.pow(Math.sin(th), 0.55); pos.push(x, y, z); uv.push(u * 4, v * 2); } }
  for (let i = 0; i < NU; i++) for (let j = 0; j < NV; j++) { const a = i * (NV + 1) + j, b = a + NV + 1; idx.push(a, b, a + 1, b, b + 1, a + 1); }
  const g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute("uv", new THREE.Float32BufferAttribute(uv, 2)); g.setIndex(idx); g.computeVertexNormals(); return g; })();
const deckGeo = (() => { const s = new THREE.Shape(); const N = 30; for (let i = 0; i <= N; i++) { const u = i / N; s[i === 0 ? "moveTo" : "lineTo"](halfW(u) * 0.95, (u - 0.5) * SHIP_L); } for (let i = N; i >= 0; i--) { const u = i / N; s.lineTo(-halfW(u) * 0.95, (u - 0.5) * SHIP_L); }
  const g = new THREE.ShapeGeometry(s); g.rotateX(Math.PI / 2); return g; })();
const sailGeo = (w: number, h: number) => { const g = new THREE.PlaneGeometry(w, h, 24, 20); const p = g.attributes.position as THREE.BufferAttribute; for (let i = 0; i < p.count; i++) { const x = p.getX(i) / w + 0.5, y = p.getY(i) / h + 0.5; p.setZ(i, 0.9 * Math.sin(Math.PI * x) * Math.sin(Math.PI * (0.15 + 0.85 * y))); } g.computeVertexNormals(); return g; };
const SAIL_BIG = sailGeo(7, 5.2), SAIL_TOP = sailGeo(5.2, 3.2);
// wavy cloth folds on sails
[SAIL_BIG, SAIL_TOP].forEach((g) => { const p = g.attributes.position as THREE.BufferAttribute; for (let i = 0; i < p.count; i++) p.setZ(i, p.getZ(i) + 0.08 * Math.sin(p.getX(i) * 3.1) + 0.05 * Math.sin(p.getY(i) * 2.3 + p.getX(i))); g.computeVertexNormals(); });
let SHIP_M: Record<string, THREE.Material> | null = null;
const shipMats = (T: Tex) => SHIP_M ??= { hull: pbr(T, "dark_wooden_planks", 3, 1, { color: "#d8a880", roughness: 0.7, side: THREE.DoubleSide, envMapIntensity: 1.5 }), deck: pbr(T, "wood_floor", 2, 6, { color: "#a08060" }), cabin: pbr(T, "rough_wood", 2, 1, { color: "#7a5a40" }),
  mast: pbr(T, "rough_wood", 1, 4, { color: "#6a4a30" }), iron: new THREE.MeshStandardMaterial({ color: "#1d1d22", metalness: 0.7, roughness: 0.4 }), gold: new THREE.MeshStandardMaterial({ color: "#d8a830", metalness: 0.8, roughness: 0.3 }),
  win: new THREE.MeshBasicMaterial({ map: winTex(), toneMapped: false, color: "#ffd890" }), lamp: new THREE.MeshBasicMaterial({ color: "#ffc860", toneMapped: false }), rope: new THREE.MeshStandardMaterial({ color: "#8a7a5a" }),
  sail0: new THREE.MeshStandardMaterial({ map: sailTex(0), side: THREE.DoubleSide, roughness: 0.9, color: "#ffffff" }), sail1: new THREE.MeshStandardMaterial({ map: sailTex(1), side: THREE.DoubleSide, roughness: 0.9, color: "#ffffff" }),
  flag: new THREE.MeshStandardMaterial({ map: sailTex(2), side: THREE.DoubleSide }), stripe: new THREE.MeshStandardMaterial({ color: "#a8892a", roughness: 0.6 }) };
export type ShipPose = { pos: THREE.Vector3; yaw: number; pitch: number; roll: number; flap: number };
export const Ship: React.FC<{ T: Tex; s: ShipPose; t: number; crew?: React.ReactNode }> = ({ T, s, t, crew }) => {
  const M = shipMats(T);
  return <group position={s.pos} rotation={[s.pitch, s.yaw, s.roll, "YXZ"]}>
    <mesh geometry={hullGeo} material={M.hull} castShadow receiveShadow />
    
    <mesh geometry={deckGeo} material={M.deck} position={[0, 1.25, 0]} receiveShadow />
    {[-1, 1].map((sd) => [-4, -1.5, 1, 3.5].map((z, i) => { const u = z / SHIP_L + 0.5; return <mesh key={`${sd}${i}`} material={M.iron} position={[sd * (halfW(u) + 0.1), 0.85, z]} rotation={[0, 0, Math.PI / 2]}><cylinderGeometry args={[0.13, 0.16, 0.7, 10]} /></mesh>; }))}
    <mesh material={M.cabin} position={[0, 2.25, -5.7]} rotation={[0, Math.PI / 4, 0]} scale={[1, 1, 0.82]} castShadow><cylinderGeometry args={[2.45, 2.7, 2.0, 4, 1]} /></mesh>
    <mesh material={M.deck} position={[0, 3.3, -5.7]} rotation={[0, Math.PI / 4, 0]} scale={[1, 1, 0.82]}><cylinderGeometry args={[2.75, 2.6, 0.14, 4, 1]} /></mesh>
    {[-1.7, -0.6, 0.6, 1.7].map((x, i) => <mesh key={i} material={M.mast} position={[x, 3.65, -4.1]}><cylinderGeometry args={[0.04, 0.04, 0.6, 6]} /></mesh>)}
    <mesh material={M.mast} position={[0, 3.95, -4.1]} rotation={[0, 0, Math.PI / 2]}><cylinderGeometry args={[0.04, 0.04, 3.6, 6]} /></mesh>
    <mesh material={M.mast} position={[0, 4.2, -7.3]}><cylinderGeometry args={[0.05, 0.05, 1.8, 6]} /></mesh>
    {[-1.3, 0, 1.3].map((x, i) => <mesh key={i} material={M.win} position={[x, 2.3, -7.42]}><planeGeometry args={[0.7, 0.6]} /></mesh>)}
    {[-1, 1].map((sd) => <mesh key={sd} material={M.win} position={[sd * 2.01, 2.3, -5.2]} rotation={[0, sd * Math.PI / 2, 0]}><planeGeometry args={[0.6, 0.55]} /></mesh>)}
    <mesh material={M.lamp} position={[0, 5.1, -7.3]}><sphereGeometry args={[0.2, 12, 10]} /></mesh>
    <mesh material={M.mast} position={[0, 2.6, SHIP_L / 2 + 1.4]} rotation={[1.2, 0, 0]}><cylinderGeometry args={[0.08, 0.14, 4.2, 8]} /></mesh>
    {[[2.6, 13.5, 1], [-1.8, 11.5, 0]].map(([z, h, big], i) => <group key={i} position={[0, 1.25, z]}>
      <mesh material={M.mast} position={[0, h / 2, 0]} castShadow><cylinderGeometry args={[0.13, 0.2, h, 10]} /></mesh>
      <mesh material={M.mast} position={[0, h * 0.42, 0]} rotation={[0, 0, Math.PI / 2]}><cylinderGeometry args={[0.07, 0.07, 7.6, 6]} /></mesh>
      <mesh material={M.mast} position={[0, h * 0.8, 0]} rotation={[0, 0, Math.PI / 2]}><cylinderGeometry args={[0.06, 0.06, 5.8, 6]} /></mesh>
      <mesh geometry={SAIL_BIG} material={big ? M.sail0 : M.sail1} position={[0, h * 0.42 - 2.65, 0.1]} rotation={[0, 0, 0]} scale={[1, 1, 1 + 0.15 * Math.sin(t * 2 + i)]} castShadow />
      <mesh geometry={SAIL_TOP} material={M.sail1} position={[0, h * 0.8 - 1.65, 0.1]} scale={[1, 1, 1 + 0.15 * Math.sin(t * 2.3 + i)]} castShadow />
      <mesh material={M.flag} position={[0.55, h + 0.35, 0]} rotation={[0, Math.sin(t * 4 + i) * 0.35 + s.flap, 0]}><planeGeometry args={[1.1, 0.7, 4, 1]} /></mesh>
      <mesh material={M.rope} position={[0, h * 0.5, SHIP_L * 0.18]} rotation={[-0.62, 0, 0]}><cylinderGeometry args={[0.02, 0.02, h * 0.95, 4]} /></mesh>
    </group>)}
    {crew}
  </group>;
};

// ---------------- island, reef, net, coast, harbor ----------------
export const Island: React.FC<{ T: Tex }> = ({ T }) => {
  const M = useMemo(() => ({ rock: pbr(T, "castle_wall_slates", 2, 2, { color: "#b4aea4", roughness: 0.95 }), rock2: pbr(T, "concrete_floor_02", 2, 2, { color: "#a8a296", roughness: 0.95 }), grass: new THREE.MeshStandardMaterial({ map: meadowTex(3, 3), roughness: 1, color: "#9ab088" }),
    wall: pbr(T, "plastered_wall_04", 2, 1, { color: "#e8e0d0" }), roof: pbr(T, "red_brick_03", 2, 2, { color: "#8a3a30" }), win: new THREE.MeshBasicMaterial({ map: winTex(), toneMapped: false, color: "#ffd890" }) }), [T]);
  return <group>
    {islandRocks.map(([x, y, z, sx, sy, sz, ry], i) => <mesh key={i} geometry={ROCK_GEOS[i % 5]} material={i % 3 ? M.rock : M.rock2} position={[x, y, z]} scale={[sx, sy, sz]} rotation={[0, ry, 0]} castShadow receiveShadow />)}
    <mesh material={M.grass} position={[0, 2.62, 0]} receiveShadow><cylinderGeometry args={[5.0, 5.6, 0.5, 48]} /></mesh>
    <group position={[3.6, 2.85, 1.8]} rotation={[0, -0.5, 0]}>
      <mesh material={M.wall} position={[0, 1.1, 0]} castShadow receiveShadow><boxGeometry args={[3.2, 2.2, 2.6]} /></mesh>
      <mesh material={M.roof} position={[0, 2.75, 0]} rotation={[0, 0, 0]} castShadow><cylinderGeometry args={[0.01, 2.1, 1.3, 4, 1]} /></mesh>
      <mesh material={M.win} position={[0.6, 1.2, 1.31]}><planeGeometry args={[0.6, 0.6]} /></mesh>
    </group>
  </group>;
};
const ropeMat = new THREE.MeshStandardMaterial({ color: "#5a4a36", roughness: 1 });
export const Reef: React.FC<{ T: Tex; t: number }> = ({ T, t }) => {
  const M = useMemo(() => ({ rock: pbr(T, "castle_wall_slates", 1, 1, { color: "#cfc8bc", roughness: 0.9 }) }), [T]);
  return <group>
    {REEF.map(([x, , z, sx, sy, sz, ry], i) => i === FLIP_I ? null : <group key={i} position={[x, waveH(x, z, t) * 0.6 + Math.sin(t * 1.3 + i) * 0.08, z]} rotation={[Math.sin(t * 1.1 + i) * 0.04, 0, Math.cos(t * 0.9 + i * 2) * 0.04]}>
      <mesh geometry={ROCK_GEOS[i % 5]} material={M.rock} position={[0, 0.1, 0]} scale={[sx, sy, sz]} rotation={[0, ry, 0]} castShadow receiveShadow />
    </group>)}
  </group>;
};
export const Coast: React.FC<{ T: Tex; dusk: number }> = ({ T, dusk }) => {
  const M = useMemo(() => ({ cliff: pbr(T, "castle_wall_slates", 30, 2, { color: "#8a8478", roughness: 1 }), grass: new THREE.MeshStandardMaterial({ map: meadowTex(60, 60), roughness: 1, color: "#8aa078" }), sand: pbr(T, "concrete_floor_02", 20, 20, { color: "#c8b08a" }),
    wall: pbr(T, "plastered_wall_04", 2, 1, { color: "#e8dcc8" }), wall2: pbr(T, "plastered_wall_04", 2, 1, { color: "#c8d8e0" }), wall3: pbr(T, "red_brick_03", 2, 1, { color: "#c09080" }), roof: pbr(T, "red_brick_03", 3, 3, { color: "#6a3028" }), roof2: pbr(T, "dark_wooden_planks", 3, 3, { color: "#4a4a58" }),
    deck: pbr(T, "wood_floor", 1, 8, { color: "#9a7a58" }), post: pbr(T, "rough_wood", 1, 2, { color: "#5a4030" }), win: new THREE.MeshBasicMaterial({ map: winTex(), toneMapped: false, color: "#ffd890" }), boat: pbr(T, "dark_wooden_planks", 1, 1, { color: "#4a6a8a" }),
    barrel: pbr(T, "rough_wood", 1, 1, { color: "#7a5432" }) }), [T]);
  M.win.color.set("#ffd890").multiplyScalar(0.5 + dusk);
  const houses = useMemo(() => { const r = rnd(13); return Array.from({ length: 16 }, (_, i) => { const z = 6 + i * 4.2 + (r() - 0.5); const x = 78 + (i % 2) * 7 + r() * 2; return { x, z, w: 3.2 + r() * 1.2, h: 3 + r() * 3, d: 3.4, m: i % 3, rm: i % 2, ry: (r() - 0.5) * 0.1 }; }); }, []);
  return <group>
    {/* mainland: cliff + grass plateau, sloping down to a sandy harbor beach */}
    <mesh material={M.cliff} position={[260, 2.5, -120]} castShadow receiveShadow><boxGeometry args={[380, 5, 200]} /></mesh>
    <mesh material={M.grass} position={[260, 5.02, -120]} rotation={[-Math.PI / 2, 0, 0]} receiveShadow><planeGeometry args={[380, 200]} /></mesh>
    <mesh material={M.sand} position={[240, 0.6, 60]} receiveShadow><boxGeometry args={[340, 1.6, 160]} /></mesh>
    <mesh material={M.grass} position={[260, 1.42, 70]} rotation={[-Math.PI / 2, 0, 0]} receiveShadow><planeGeometry args={[300, 150]} /></mesh>
    {houses.map((h, i) => <group key={i} position={[h.x, 1.4, h.z]} rotation={[0, h.ry, 0]}>
      <mesh material={[M.wall, M.wall2, M.wall3][h.m]} position={[0, h.h / 2, 0]} castShadow receiveShadow><boxGeometry args={[h.w, h.h, h.d]} /></mesh>
      <mesh material={h.rm ? M.roof : M.roof2} position={[0, h.h + 0.8, 0]} rotation={[0, Math.PI / 4, 0]} castShadow><coneGeometry args={[Math.max(h.w, h.d) * 0.78, 1.6, 4]} /></mesh>
      {[0.3, 0.6].map((y, k) => <mesh key={k} material={M.win} position={[-h.w / 2 - 0.01, h.h * y + 0.4, (k - 0.5) * 1.2]} rotation={[0, -Math.PI / 2, 0]}><planeGeometry args={[0.6, 0.7]} /></mesh>)}
    </group>)}
    {/* pier */}
    <mesh material={M.deck} position={[(PIER.x0 + PIER.x1) / 2, PIER.y - 0.1, PIER.z]} rotation={[0, Math.PI / 2, 0]} castShadow receiveShadow><boxGeometry args={[4.4, 0.2, PIER.x1 - PIER.x0]} /></mesh>
    {Array.from({ length: 9 }, (_, i) => [-2.0, 2.0].map((dz) => <mesh key={`${i}${dz}`} material={M.post} position={[PIER.x0 + 0.5 + i * 2.4, 0, PIER.z + dz]}><cylinderGeometry args={[0.14, 0.14, 3.2, 8]} /></mesh>))}
    {[[56, 37.5, 0.3], [62, 30.6, -0.2], [67, 38, 0.1]].map(([x, z, r], i) => <group key={i} position={[x, 0.15, z]} rotation={[0, r, 0]}><mesh material={M.boat} scale={[0.32, 0.38, 0.3]} geometry={hullGeo} /></group>)}
    {[[70, 33], [70.6, 33.8], [69.4, 35.1]].map(([x, z], i) => <mesh key={i} material={M.barrel} position={[x, PIER.y + 0.4, z]}><cylinderGeometry args={[0.32, 0.32, 0.8, 12]} /></mesh>)}
    {/* other lighthouses on the coast */}
    {islandRocks.slice(0, 9).map(([x, y, z, sx, sy, sz, ry], i) => <mesh key={i} geometry={ROCK_GEOS[i % 5]} material={M.cliff} position={[LH_A.x + x * 0.6, y, LH_A.z + z * 0.6]} scale={[sx * 0.6, sy * 0.6, sz * 0.6]} rotation={[0, ry, 0]} />)}
  </group>;
};

// ---------------- spiral stairs inside the tower (separate set high above the sea) ----------------
export const Stairs: React.FC<{ T: Tex }> = ({ T }) => {
  const M = useMemo(() => ({ wall: pbr(T, "plastered_wall_04", 6, 14, { color: "#d8cfc0", side: THREE.BackSide }), step: pbr(T, "concrete_floor_02", 1, 1, { color: "#a09a90" }), col: pbr(T, "castle_wall_slates", 1, 8, { color: "#9a9488" }),
    rail: new THREE.MeshStandardMaterial({ color: "#2a2c30", metalness: 0.6, roughness: 0.4 }), lamp: new THREE.MeshBasicMaterial({ color: "#ffd080", toneMapped: false }) }), []);
  const N = 90;
  return <group position={STAIR_O}>
    <mesh material={M.wall} position={[0, 9, 0]}><cylinderGeometry args={[3.2, 3.2, 26, 40, 1, true]} /></mesh>
    <mesh material={M.col} position={[0, 9, 0]} castShadow><cylinderGeometry args={[0.45, 0.45, 26, 20]} /></mesh>
    {Array.from({ length: N }, (_, i) => { const a = i * STAIR_STEP; return <group key={i} position={[0, i * STAIR_RISE - 4, 0]} rotation={[0, -a, 0]}>
      <mesh material={M.step} position={[1.8, 0, 0]} castShadow receiveShadow><boxGeometry args={[2.8, 0.14, 0.62]} /></mesh>
      <mesh material={M.rail} position={[3.05, 0.5, 0]}><cylinderGeometry args={[0.02, 0.02, 1.0, 4]} /></mesh></group>; })}
    {Array.from({ length: 6 }, (_, i) => { const a = i * 2.2; return <group key={i}><mesh material={M.lamp} position={[Math.cos(a) * 3.05, i * 3.2 - 2, Math.sin(a) * 3.05]}><sphereGeometry args={[0.12, 10, 8]} /></mesh>
      <pointLight position={[Math.cos(a) * 2.6, i * 3.2 - 2, Math.sin(a) * 2.6]} intensity={9} distance={9} color="#ffc870" /></group>; })}
  </group>;
};
export const stairPos = (i: number) => { const a = i * STAIR_STEP; return V(STAIR_O.x + Math.cos(a) * STAIR_R, STAIR_O.y + i * STAIR_RISE - 4 + 0.07, STAIR_O.z + Math.sin(a) * STAIR_R); };

// ---------------- drawn crew cards (our characters as textures, for ships in wide shots) ----------------
const CW = 256, CH = 512;
const cardSvg = (lk: Look, emo: Emo, arms: Arms, ph: number) => renderToStaticMarkup(<svg xmlns="http://www.w3.org/2000/svg" width={CW} height={CH} viewBox={`0 0 ${CW} ${CH}`}>
  <Char lk={lk} vol emo={emo} arms={arms} x={128} y={490} s={0.5} walk={ph} lean={Math.sin(ph) * 5} /></svg>);
const toTex = (svg: string) => new Promise<THREE.Texture>((res) => { const img = new Image(); img.onload = () => { const c = document.createElement("canvas"); c.width = CW; c.height = CH; c.getContext("2d")!.drawImage(img, 0, 0);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; res(t); }; img.onerror = () => res(new THREE.Texture()); img.src = "data:image/svg+xml;charset=utf-8," + encodeURIComponent(svg); });
export const PIRATE_A: Look = { coat: "#3a3a48", shade: "#2c2c38", deco: "btns", trim: "#d8a830", hat: "bandana", hatCol: "#c8323c" };
export const PIRATE_B: Look = { coat: "#e8e1d0", shade: "#c8c0ae", deco: "tie", tie: "#2a2a34", hat: "bandana", hatCol: "#2f56c4", stache: true };
export const PIRATE_C: Look = { coat: "#6a3a28", shade: "#563020", deco: "none", hat: "bandana", hatCol: "#1d1c22" };
export type Crew = { calm: THREE.Texture[]; panic: THREE.Texture[] };
let CREW: Promise<Crew> | null = null;
export const useCrew = () => { const [c, setC] = React.useState<Crew | null>(null); const [h] = React.useState(() => delayRender("crew13"));
  React.useEffect(() => { CREW ??= (async () => ({ calm: await Promise.all([[PIRATE_A, "angry", "fists", 0], [PIRATE_B, "laugh", "point", 1], [PIRATE_C, "greedy", "hip", 2], [PIRATE_A, "smug", "up", 3]].map(([lk, e, a, p]) => toTex(cardSvg(lk as Look, e as Emo, a as Arms, p as number)))),
    panic: await Promise.all([[PIRATE_A, "shock", "up", 0], [PIRATE_B, "shock", "face", 1], [PIRATE_C, "nervous", "up", 2], [PIRATE_A, "sad", "face", 3]].map(([lk, e, a, p]) => toTex(cardSvg(lk as Look, e as Emo, a as Arms, p as number)))) }))();
    CREW.then((x) => { setC(x); continueRender(h); }).catch(() => continueRender(h)); }, [h]);
  return c; };
const cardGeo13 = (() => { const u = 1.7 / 786; const g = new THREE.PlaneGeometry(CW * 2 * u, CH * 2 * u); g.translate(0, (CH * 2 * u) / 2 - (CH - 490) * 2 * u, 0); return g; })();
const CARD_M = new Map<THREE.Texture, THREE.Material>();
const cardM = (t: THREE.Texture) => { if (!CARD_M.has(t)) CARD_M.set(t, new THREE.MeshBasicMaterial({ map: t, alphaTest: 0.5, side: THREE.DoubleSide, toneMapped: false, fog: true })); return CARD_M.get(t)!; };
// crew standing on deck (ship-local coords); faces the camera by yaw in world space
export const CrewOnDeck: React.FC<{ crew: Crew; panic: boolean; seed: number; camYawLocal: number; t: number; bri: number }> = ({ crew, panic, seed, camYawLocal, t, bri }) => {
  const r = rnd(seed + 3); const spots = [[-1.2, 2.2], [1.0, 0.4], [-0.6, -2.2], [1.3, 4.6], [0, 6.0]];
  return <group>{spots.map(([x, z], i) => { const tex = (panic ? crew.panic : crew.calm)[(seed + i) % 4]; const m = cardM(tex) as THREE.MeshBasicMaterial; m.color.setScalar(bri); const j = r();
    return <group key={i}><mesh geometry={cardGeo13} material={m} position={[x, 1.26 + (panic ? Math.abs(Math.sin(t * 9 + j * 6)) * 0.12 : 0), z]} rotation={[0, camYawLocal + (panic ? Math.sin(t * 7 + j * 5) * 0.2 : 0), 0]} scale={0.95 + j * 0.1} />
      <mesh position={[x, 1.29, z]} rotation={[-Math.PI / 2, 0, 0]} scale={[0.38, 0.26, 1]}><circleGeometry args={[1, 20]} /><meshBasicMaterial color="#000" transparent opacity={0.4} depthWrite={false} /></mesh></group>; })}</group>;
};
export { INK };

// ---------------- the giant net (rises out of the water under the captured ships) ----------------
const netTex = () => once("net", () => { const t = cvs(128, 128, (x) => { x.clearRect(0, 0, 128, 128); x.strokeStyle = "#6a5a44"; x.lineWidth = 4; x.strokeRect(0, 0, 128, 128);
  x.fillStyle = "#6a5a40"; [[0, 0], [128, 0], [0, 128], [128, 128]].forEach(([a, b]) => { x.beginPath(); x.arc(a, b, 9, 0, 7); x.fill(); }); }); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(36, 26); return t; });
export const NET_SZ = [76, 52] as const, NET_Z = -47;
export const Net: React.FC<{ lift: number; t: number }> = ({ lift, t }) => {
  const mat = useMemo(() => new THREE.MeshStandardMaterial({ map: netTex(), alphaTest: 0.3, side: THREE.DoubleSide, roughness: 1, color: "#9a8a70", envMapIntensity: 0.2 }), []);
  const fl = useMemo(() => new THREE.MeshStandardMaterial({ color: "#d8782a", roughness: 0.6 }), []);
  const geo = useMemo(() => new THREE.PlaneGeometry(NET_SZ[0], NET_SZ[1], 90, 60).rotateX(-Math.PI / 2), []);
  const p = geo.attributes.position as THREE.BufferAttribute; const base = useMemo(() => Float32Array.from(p.array as Float32Array), [geo]);
  for (let i = 0; i < p.count; i++) { const x = base[i * 3], z = base[i * 3 + 2]; const e = Math.max(Math.abs(x) / (NET_SZ[0] / 2), Math.abs(z) / (NET_SZ[1] / 2));
    const y = -2.2 + lift * (1.9 + 1.6 * Math.pow(e, 5)) + 0.12 * Math.sin(x * 0.4 + t * 1.3) * Math.cos(z * 0.35 + t);
    p.setY(i, y); }
  p.needsUpdate = true; geo.computeVertexNormals();
  if (lift <= 0.01) return null;
  const rimY = -2.2 + lift * 3.5;
  return <group position={[0, 0, NET_Z]}>
    <mesh geometry={geo} material={mat} castShadow />
    {Array.from({ length: 28 }, (_, i) => { const k = i / 28; const per = 2 * (NET_SZ[0] + NET_SZ[1]); let d = k * per; let x = 0, z = 0;
      if (d < NET_SZ[0]) { x = -NET_SZ[0] / 2 + d; z = -NET_SZ[1] / 2; } else if ((d -= NET_SZ[0]) < NET_SZ[1]) { x = NET_SZ[0] / 2; z = -NET_SZ[1] / 2 + d; } else if ((d -= NET_SZ[1]) < NET_SZ[0]) { x = NET_SZ[0] / 2 - d; z = NET_SZ[1] / 2; } else { d -= NET_SZ[0]; x = -NET_SZ[0] / 2; z = NET_SZ[1] / 2 - d; }
      return <mesh key={i} material={fl} position={[x, rimY + 0.15 + 0.1 * Math.sin(t * 2 + i), z]}><sphereGeometry args={[0.45, 16, 12]} /></mesh>; })}
  </group>;
};

// ---------------- a "rock" that flips over: hollow shell with an orange float inside ----------------
const hollowGeo = (() => { const g = ROCK_GEOS[2].toNonIndexed(); const p = g.attributes.position as THREE.BufferAttribute; const keep: number[] = []; const uv = g.attributes.uv as THREE.BufferAttribute; const kuv: number[] = [];
  for (let i = 0; i < p.count; i += 3) { const cy = (p.getY(i) + p.getY(i + 1) + p.getY(i + 2)) / 3; if (cy < -0.05) continue; for (let k = 0; k < 3; k++) { keep.push(p.getX(i + k), p.getY(i + k), p.getZ(i + k)); kuv.push(uv.getX(i + k), uv.getY(i + k)); } }
  const G = new THREE.BufferGeometry(); G.setAttribute("position", new THREE.Float32BufferAttribute(keep, 3)); G.setAttribute("uv", new THREE.Float32BufferAttribute(kuv, 2)); G.computeVertexNormals(); return G; })();
export const FLIP_I = (() => { let b = 0, bd = 1e9; REEF.forEach(([x, , z], i) => { const d = (x - 4) ** 2 + (z + 23) ** 2; if (d < bd) { bd = d; b = i; } }); return b; })();
export const FlipRock: React.FC<{ T: Tex; k: number; t: number }> = ({ T, k, t }) => {
  const M = useMemo(() => ({ out: pbr(T, "castle_wall_slates", 1, 1, { color: "#cfc8bc", roughness: 0.9 }), inn: new THREE.MeshStandardMaterial({ color: "#6a5a48", roughness: 1, side: THREE.BackSide }), fl: new THREE.MeshStandardMaterial({ color: "#e07a2a", roughness: 0.55 }) }), [T]);
  const [x, , z, sx, sy, sz, ry] = REEF[FLIP_I]; const lift = Math.sin(Math.PI * Math.min(1, k)) * 1.6 + k * 1.1;
  return <group position={[x, waveH(x, z, t) * 0.6 + lift, z]} rotation={[0, ry, 0]}>
    <group rotation={[Math.PI * k * 0.92, 0, 0.1 * k]}>
      <group scale={[sx, sy, sz]}><mesh geometry={hollowGeo} material={M.out} castShadow /><mesh geometry={hollowGeo} material={M.inn} /></group>
      <mesh material={M.fl} position={[0, 0.2 * sy, 0]}><sphereGeometry args={[0.7 * Math.min(sx, sz), 24, 16]} /></mesh>
      <mesh material={ropeMat} position={[0, -0.2, 0]}><cylinderGeometry args={[0.05, 0.05, 1.2, 6]} /></mesh>
    </group>
  </group>;
};

// ---------------- 3D water spray (instead of drawn circles) ----------------
const dropTex = () => once("drop", () => { const t = cvs(64, 64, (x) => { const g = x.createRadialGradient(32, 32, 0, 32, 32, 30); g.addColorStop(0, "rgba(255,255,255,1)"); g.addColorStop(0.5, "rgba(235,245,255,0.7)"); g.addColorStop(1, "rgba(235,245,255,0)"); x.fillStyle = g; x.fillRect(0, 0, 64, 64); }); return t; });
export const Spray: React.FC<{ at: THREE.Vector3; t0: number; t: number; n?: number; size?: number }> = ({ at, t0, t, n = 900, size = 1 }) => {
  const mat = useMemo(() => new THREE.PointsMaterial({ map: dropTex(), size: 0.5, sizeAttenuation: true, transparent: true, depthWrite: false, color: "#f4faff", opacity: 0.9 }), []);
  const foam = useMemo(() => new THREE.MeshBasicMaterial({ color: "#e8f4ff", transparent: true, depthWrite: false }), []);
  const geo = useMemo(() => { const g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.Float32BufferAttribute(new Float32Array(n * 3), 3)); return g; }, [n]);
  const R = useMemo(() => { const r = rnd(Math.round(t0 * 100)); return Array.from({ length: n }, () => [r() * 6.28, r(), r(), r()]); }, [t0, n]);
  const dt = t - t0; const p = geo.attributes.position as THREE.BufferAttribute;
  R.forEach(([a, sp, h, s], i) => { const T = Math.max(0, dt - s * 0.2); const vh = (1.5 + 5 * sp) * size, vv = (3 + 9 * h * h) * size;
    let y = at.y + vv * T - 4.9 * T * T; if (y < 0) y = -50; p.setXYZ(i, at.x + Math.cos(a) * vh * T, dt > s * 0.2 ? y : -50, at.z + Math.sin(a) * vh * T); });
  p.needsUpdate = true;
  if (dt < 0 || dt > 2.6) return null;
  mat.opacity = Math.max(0, 0.95 - dt * 0.3); mat.size = 0.35 * size + dt * 0.25; foam.opacity = Math.max(0, 0.8 - dt * 0.35);
  return <group><points geometry={geo} material={mat} frustumCulled={false} renderOrder={6} />
    <mesh material={foam} position={[at.x, 0.15, at.z]} rotation={[-Math.PI / 2, 0, 0]} scale={(2 + dt * 3) * size}><ringGeometry args={[0.4, 1, 48]} /></mesh></group>;
};
