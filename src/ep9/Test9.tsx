// Ep9 test (5 s, no voice): rainy night street, 1925. One continuous camera move, no cuts (remark 50).
// Real CC0 textures (Poly Haven) + HDRI night light (remarks 51, 53). Tommy is drawn (2D) but stands INSIDE the 3D street:
// his feet, size and hands are projected from the 3D camera every frame, so the camera flies around him (remark 52).
import React, { useEffect, useMemo, useState } from "react";
import { AbsoluteFill, useCurrentFrame, staticFile, delayRender, continueRender, interpolate, Easing } from "remotion";
import { ThreeCanvas } from "@remotion/three";
import { useThree } from "@react-three/fiber";
import * as THREE from "three";
import { RGBELoader } from "three/examples/jsm/loaders/RGBELoader.js";
import { EffectComposer, N8AO, Bloom, DepthOfField, Vignette, Noise, BrightnessContrast, HueSaturation } from "@react-three/postprocessing";
import { Cam } from "../ep3/three/Scene2";
import { Char, Look, Emo } from "../ep7/Draw2D";

export const FPS9 = 60;
export const EP9_TEST_FRAMES = 300;
const V = (x: number, y: number, z: number) => new THREE.Vector3(x, y, z);
const cl = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
const io = Easing.inOut(Easing.sin), eo = Easing.out(Easing.cubic);
const ip = (t: number, a: number[], b: number[], e = io) => interpolate(t, a, b, { ...cl, easing: e });
const rnd = (s: number) => { let a = s; return () => { a = (a * 16807) % 2147483647; return a / 2147483647; }; };

const TOMMY: Look = { coat: "#6b5a46", shade: "#5a4a38", deco: "btns", trim: "#c9b48a", hat: "cap", hatCol: "#4a4640", w: 1.0 };

// ---------- textures ----------
type Tex = Record<string, THREE.Texture>;
const TEX_FILES = ["cobblestone_floor_04_diff", "cobblestone_floor_04_nor_gl", "cobblestone_floor_04_rough", "red_brick_03_diff", "red_brick_03_nor_gl", "red_brick_03_rough", "rough_wood_diff", "rough_wood_nor_gl", "leather_diff", "leather_nor_gl"];
const useTextures = () => {
  const [tex, setTex] = useState<Tex | null>(null);
  const [h] = useState(() => delayRender("textures"));
  useEffect(() => {
    const L = new THREE.TextureLoader(); const out: Tex = {};
    Promise.all([
      ...TEX_FILES.map((n) => L.loadAsync(staticFile(`ep9/tex/${n}.jpg`)).then((t) => { t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = 8; if (n.endsWith("diff")) t.colorSpace = THREE.SRGBColorSpace; out[n] = t; })),
      new RGBELoader().loadAsync(staticFile("ep9/tex/night.hdr")).then((t) => { t.mapping = THREE.EquirectangularReflectionMapping; out.hdr = t; }),
    ]).then(() => { setTex(out); continueRender(h); }).catch((e) => { console.error(e); continueRender(h); });
  }, [h]);
  return tex;
};
const rep = (t: THREE.Texture, x: number, y: number) => { const c = t.clone(); c.repeat.set(x, y); c.needsUpdate = true; return c; };

const EnvSet: React.FC<{ hdr: THREE.Texture }> = ({ hdr }) => { const { scene } = useThree(); useEffect(() => { scene.environment = hdr; (scene as any).environmentIntensity = 0.55; }, [hdr, scene]); return null; };

// ---------- street ----------
const Street: React.FC<{ T: Tex; t: number }> = ({ T, t }) => {
  const M = useMemo(() => ({
    cobble: new THREE.MeshStandardMaterial({ map: rep(T.cobblestone_floor_04_diff, 5, 30), normalMap: rep(T.cobblestone_floor_04_nor_gl, 5, 30), roughnessMap: rep(T.cobblestone_floor_04_rough, 5, 30), roughness: 0.45, metalness: 0.15, color: "#8a8a90", normalScale: new THREE.Vector2(1.2, 1.2) }),
    walk: new THREE.MeshStandardMaterial({ map: rep(T.cobblestone_floor_04_diff, 2, 30), normalMap: rep(T.cobblestone_floor_04_nor_gl, 2, 30), roughness: 0.6, color: "#6a6670" }),
    brick: new THREE.MeshStandardMaterial({ map: rep(T.red_brick_03_diff, 3, 4), normalMap: rep(T.red_brick_03_nor_gl, 3, 4), roughnessMap: rep(T.red_brick_03_rough, 3, 4), roughness: 0.9, color: "#b09088" }),
    brick2: new THREE.MeshStandardMaterial({ map: rep(T.red_brick_03_diff, 3, 4), normalMap: rep(T.red_brick_03_nor_gl, 3, 4), roughness: 0.9, color: "#8a7a86" }),
    wood: new THREE.MeshStandardMaterial({ map: rep(T.rough_wood_diff, 1, 2), normalMap: rep(T.rough_wood_nor_gl, 1, 2), roughness: 0.8, color: "#6a4a34" }),
    lit: new THREE.MeshStandardMaterial({ color: "#ffcf8a", emissive: new THREE.Color("#ffb860"), emissiveIntensity: 1.6, roughness: 0.4 }),
    dark: new THREE.MeshStandardMaterial({ color: "#10141c", roughness: 0.08, metalness: 0.7 }),
    iron: new THREE.MeshStandardMaterial({ color: "#1c1e22", roughness: 0.4, metalness: 0.8 }),
    lamp: new THREE.MeshStandardMaterial({ color: "#fff0c8", emissive: new THREE.Color("#ffc870"), emissiveIntensity: 3 }),
    cone: new THREE.MeshBasicMaterial({ color: "#ffcf80", transparent: true, opacity: 0.07, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide }),
    puddle: new THREE.MeshStandardMaterial({ color: "#4a5262", roughness: 0.06, metalness: 0.35, transparent: true, opacity: 0.55 }),
    ripple: new THREE.MeshBasicMaterial({ color: "#c8d8f0", transparent: true, opacity: 0.4, depthWrite: false }),
    awning: new THREE.MeshStandardMaterial({ color: "#3a5a44", roughness: 0.7, side: THREE.DoubleSide }),
  }), [T]);
  const blds = useMemo(() => { const r = rnd(5); const o: { x: number; z: number; w: number; h: number; side: number; alt: boolean; lit: boolean[] }[] = [];
    for (const side of [-1, 1]) for (let z = 8; z > -70; z -= 9) o.push({ x: side * 7.5, z, w: 8.6, h: 9 + r() * 6, side, alt: r() > 0.5, lit: Array.from({ length: 12 }, () => r() > 0.55) });
    return o; }, []);
  const ripples = useMemo(() => { const r = rnd(9); return Array.from({ length: 70 }, () => ({ x: -4 + r() * 8, z: -10 + r() * 16, ph: r(), sp: 1.4 + r() })); }, []);
  return <group>
    <mesh material={M.cobble} rotation={[-Math.PI / 2, 0, 0]} receiveShadow><planeGeometry args={[10, 160]} /></mesh>
    {[-1, 1].map((s) => <mesh key={s} material={M.walk} position={[s * 4.6, 0.12, -40]} receiveShadow><boxGeometry args={[1.6, 0.24, 160]} /></mesh>)}
    {/* puddles */}
    {[[0.7, 2.0, 1.4, 0.9], [-1.4, -1.5, 2.2, 1.1], [1.6, -6, 1.6, 1.0], [-0.6, -12, 2.4, 1.2], [2.2, 4.5, 1.2, 0.7]].map(([x, z, a, b], i) => <mesh key={i} material={M.puddle} rotation={[-Math.PI / 2, 0, 0]} position={[x, 0.004, z]} scale={[a, b, 1]}><circleGeometry args={[1, 40]} /></mesh>)}
    {ripples.map((r, i) => { const k = ((t * r.sp + r.ph) % 1); return <mesh key={i} rotation={[-Math.PI / 2, 0, 0]} position={[r.x, 0.01, r.z]} scale={0.02 + k * 0.22}><ringGeometry args={[0.8, 1, 24]} /><meshBasicMaterial color="#c8d8f0" transparent opacity={0.45 * (1 - k)} depthWrite={false} /></mesh>; })}
    {/* buildings with windows, doors, awnings */}
    {blds.map((b, i) => <group key={i} position={[b.x + b.side * b.w * 0.0, 0, b.z]} rotation={[0, -b.side * Math.PI / 2, 0]}>
      <mesh material={b.alt ? M.brick2 : M.brick} position={[0, b.h / 2, -0.01]} castShadow receiveShadow><boxGeometry args={[b.w, b.h, 0.5]} /></mesh>
      {[0, 1, 2].map((fl) => [-2.6, 0, 2.6].map((wx, k) => { const lit = b.lit[fl * 3 + k]; return <group key={`${fl}${k}`} position={[wx, 3.6 + fl * 2.8, 0.26]}><mesh material={M.wood}><boxGeometry args={[1.3, 1.8, 0.08]} /></mesh><mesh material={lit ? M.lit : M.dark} position={[0, 0, 0.05]}><boxGeometry args={[1.1, 1.6, 0.02]} /></mesh><mesh material={M.wood} position={[0, 0, 0.07]}><boxGeometry args={[0.06, 1.6, 0.03]} /></mesh><mesh material={M.wood} position={[0, 0.1, 0.07]}><boxGeometry args={[1.1, 0.06, 0.03]} /></mesh></group>; }))}
      <mesh material={M.wood} position={[1.2, 1.25, 0.28]}><boxGeometry args={[1.3, 2.5, 0.1]} /></mesh>
      <mesh material={b.lit[11] ? M.lit : M.dark} position={[-1.6, 1.4, 0.27]}><boxGeometry args={[2.4, 1.6, 0.04]} /></mesh>
      {b.alt && <mesh material={M.awning} position={[-1.6, 2.5, 0.8]} rotation={[0.45, 0, 0]}><planeGeometry args={[2.8, 1.2]} /></mesh>}
    </group>)}
    {/* gas lamps with light cones */}
    {[[-3.7, 1], [3.7, -5], [-3.7, -13], [3.7, -22]].map(([x, z], i) => <group key={i} position={[x, 0, z]}>
      <mesh material={M.iron} position={[0, 2.1, 0]} castShadow><cylinderGeometry args={[0.05, 0.09, 4.2, 10]} /></mesh>
      <mesh material={M.iron} position={[0, 0.2, 0]}><cylinderGeometry args={[0.16, 0.2, 0.4, 10]} /></mesh>
      <mesh material={M.lamp} position={[0, 4.35, 0]}><cylinderGeometry args={[0.18, 0.12, 0.4, 6]} /></mesh>
      <mesh material={M.iron} position={[0, 4.62, 0]}><coneGeometry args={[0.26, 0.22, 6]} /></mesh>
      <pointLight position={[0, 4.2, 0]} intensity={i < 2 ? 22 : 14} distance={14} decay={1.6} color="#ffbe6a" castShadow={i === 0} shadow-mapSize={[1024, 1024]} />
    </group>)}
  </group>;
};

// ---------- suitcase with a hinged lid ----------
const CASE_P = V(0.55, 0, 1.9);
const Suitcase: React.FC<{ T: Tex; open: number; glow: number }> = ({ T, open, glow }) => {
  const M = useMemo(() => ({
    leather: new THREE.MeshStandardMaterial({ map: rep(T.leather_diff, 1, 1), normalMap: rep(T.leather_nor_gl, 1, 1), roughness: 0.35, color: "#a86a3a" }),
    brass: new THREE.MeshStandardMaterial({ color: "#d8a84a", roughness: 0.25, metalness: 0.9 }),
    cash: new THREE.MeshStandardMaterial({ color: "#7fc26a", emissive: new THREE.Color("#ffd060"), emissiveIntensity: 0.3, roughness: 0.6 }),
    band: new THREE.MeshStandardMaterial({ color: "#f2e6c0", roughness: 0.6 }),
  }), [T]);
  M.cash.emissiveIntensity = 0.05 + glow * 0.4;
  const W = 0.62, D = 0.42, H = 0.2;
  return <group position={CASE_P} rotation={[0, -0.35, 0]}>
    <mesh material={M.leather} position={[0, H / 2, 0]} castShadow receiveShadow><boxGeometry args={[W, H, D]} /></mesh>
    {Array.from({ length: 10 }, (_, i) => <group key={i} position={[-0.21 + (i % 5) * 0.105, H + 0.005 + Math.floor(i / 5) * 0.02, -0.08 + Math.floor(i / 5) * 0.12]}><mesh material={M.cash}><boxGeometry args={[0.1, 0.03, 0.17]} /></mesh><mesh material={M.band}><boxGeometry args={[0.102, 0.032, 0.03]} /></mesh></group>)}
    {/* lid hinged on the back edge */}
    <group position={[0, H, -D / 2]} rotation={[-open * 1.9, 0, 0]}>
      <mesh material={M.leather} position={[0, 0.05, D / 2]} castShadow><boxGeometry args={[W + 0.01, 0.1, D + 0.01]} /></mesh>
      <mesh material={M.brass} position={[0, 0.07, D + 0.01]}><boxGeometry args={[0.18, 0.03, 0.03]} /></mesh>
      <mesh material={M.brass} position={[0, 0.1, D / 2]} rotation={[0, 0, Math.PI / 2]}><torusGeometry args={[0.05, 0.012, 8, 16, Math.PI]} /></mesh>
    </group>
    {[-1, 1].map((sx) => [-1, 1].map((sz) => <mesh key={`${sx}${sz}`} material={M.brass} position={[sx * (W / 2 - 0.02), 0.03, sz * (D / 2 - 0.02)]}><boxGeometry args={[0.05, 0.06, 0.05]} /></mesh>))}
    <pointLight position={[0.8, 0.9, 1.7]} intensity={4} distance={5} decay={1.6} color="#ffc27a" />
    <pointLight position={[0, 0.45, 0.05]} intensity={glow * 6} distance={3} decay={1.6} color="#ffcf60" />
  </group>;
};

// ---------- timeline ----------
// Tommy walks in, stops, looks down, crouches, reaches, opens the lid; the gold light hits his face.
const TOM_X = -0.45;
const tomZ = (t: number) => ip(t, [0, 2.75], [-7.5, 1.55], Easing.out(Easing.quad));
const crouchK = (t: number) => ip(t, [3.05, 3.2, 3.7], [0, -0.06, 1], io);
const lidK = (t: number) => ip(t, [3.95, 4.5], [0, 1], Easing.out(Easing.back(1.4)));
const glowK = (t: number) => ip(t, [4.0, 4.6], [0, 1], eo);
const emoT = (t: number): Emo => (t < 2.7 ? "nervous" : t < 3.15 ? "shock" : t < 3.9 ? "nervous" : t < 4.35 ? "shock" : "greedy");
// one continuous camera: suitcase in the rain → crane up and back to reveal Tommy → push in on his face
const KEYS: [number, number[], number[], number][] = [
  [0.0, [1.7, 0.55, 4.5], [0.5, 0.14, 1.9], 36],
  [1.2, [1.7, 0.75, 4.6], [0.1, 0.7, 0.2], 42],
  [2.6, [2.0, 1.35, 5.2], [-0.25, 1.05, 0.8], 44],
  [3.7, [1.6, 0.95, 4.0], [0.0, 0.62, 1.7], 40],
  [5.0, [1.3, 0.85, 3.8], [0.22, 0.55, 1.8], 40],
];
const camAt = (t: number) => {
  const ts = KEYS.map((k) => k[0]); const u = ip(t, [0, 5], [0, 1], Easing.inOut(Easing.quad));
  const posC = new THREE.CatmullRomCurve3(KEYS.map((k) => V(k[1][0], k[1][1], k[1][2])), false, "centripetal");
  const tgtC = new THREE.CatmullRomCurve3(KEYS.map((k) => V(k[2][0], k[2][1], k[2][2])), false, "centripetal");
  const fov = interpolate(t, ts, KEYS.map((k) => k[3]), { ...cl, easing: io });
  return { pos: posC.getPoint(u), tgt: tgtC.getPoint(u), fov };
};

// ---------- 2D overlay: rain streaks ----------
const Rain: React.FC<{ t: number }> = ({ t }) => { const r = rnd(3); const drops = Array.from({ length: 150 }, () => ({ x: r() * 1200 - 60, y0: r() * 2000, sp: 2400 + r() * 1400, l: 40 + r() * 70, a: 0.15 + r() * 0.3 }));
  return <svg width={1080} height={1920} style={{ position: "absolute" }}>{drops.map((d, i) => { const y = ((d.y0 + t * d.sp) % 2100) - 100; return <line key={i} x1={d.x} y1={y} x2={d.x - d.l * 0.18} y2={y + d.l} stroke="#d8e4f4" strokeWidth={2.2} opacity={d.a} strokeLinecap="round" />; })}</svg>; };

export const Ep9Test: React.FC = () => {
  const f = useCurrentFrame(); const t = f / FPS9;
  const T = useTextures();
  const { pos, tgt, fov } = camAt(t);
  // project Tommy into the frame with the same camera
  const cam = useMemo(() => new THREE.PerspectiveCamera(fov, 1080 / 1920, 0.05, 500), []);
  cam.fov = fov; cam.position.copy(pos); cam.up.set(0, 1, 0); cam.lookAt(tgt); cam.updateProjectionMatrix(); cam.updateMatrixWorld();
  const toScreen = (p: THREE.Vector3) => { const v = p.clone().project(cam); return [(v.x + 1) * 540, (1 - v.y) * 960] as const; };
  const zT = tomZ(t); const feet = V(TOM_X, 0, zT);
  const depth = feet.clone().applyMatrix4(cam.matrixWorldInverse).z * -1;
  const pxPerM = 960 / Math.tan((fov * Math.PI) / 360) / depth;
  const s = (1.68 * pxPerM) / 786;
  const [fx, fy] = toScreen(feet);
  const walking = t < 2.75; const ph = (zT + 7.5) * 4.4; // steps follow the distance walked
  const cr = Math.max(0, crouchK(t));
  // right-hand target: the front edge of the lid, projected → drawing coords (arms live in the crouch-shifted group)
  const lidA = lidK(t) * 1.9; const caseRot = -0.35;
  const lidLocal = V(0, 0.2 + Math.sin(lidA) * 0.42 + 0.06, -0.21 + Math.cos(lidA) * 0.42);
  const lidW = lidLocal.applyAxisAngle(V(0, 1, 0), caseRot).add(CASE_P);
  const [hx, hy] = toScreen(lidW);
  const reach = ip(t, [3.35, 3.85], [0, 1]);
  let hdx = (hx - fx) / s + 211, hdy = (hy - fy) / s + 866 - 250 * cr;
  { const sx = 292, sy = 330; const dx = hdx - sx, dy = hdy - sy, L = Math.hypot(dx, dy), mx = 360; if (L > mx) { hdx = sx + dx / L * mx; hdy = sy + dy / L * mx; } }
  const restL = [316, 608, 30]; const handL = reach > 0 ? [restL[0] + (hdx - restL[0]) * reach, restL[1] + (hdy - restL[1]) * reach, 30] : undefined;
  const handR = cr > 0.3 ? [150, 560 - 250 * cr * 0.2, -40] : undefined; // other hand braces on the knee
  const tilt = ip(t, [2.7, 3.0], [0, 9]) - ip(t, [4.3, 4.7], [0, 6]);
  const glow = glowK(t);
  const headY = fy + (290 - 866 + 250 * cr) * s; const headX = fx + (lean2x(cr) - 0) * s;
  const blink = !walking ? false : (f % 140) < 6;
  return (
    <AbsoluteFill style={{ background: "#05070c" }}>
      {T && <ThreeCanvas width={1080} height={1920} shadows gl={{ antialias: true, toneMapping: THREE.ACESFilmicToneMapping, toneMappingExposure: 1.2 }} camera={{ fov: 40, near: 0.05, far: 500 }}>
        <color attach="background" args={["#0a0f1a"]} />
        <fog attach="fog" args={["#141b2a", 6, 55]} />
        <EnvSet hdr={T.hdr} />
        <Cam pos={pos} tgt={tgt} fov={fov} />
        <hemisphereLight args={["#3a4a70", "#1a1410", 0.5]} />
        <directionalLight position={[-8, 18, -6]} intensity={0.55} color="#8aa0d8" castShadow shadow-mapSize={[2048, 2048]} shadow-camera-left={-12} shadow-camera-right={12} shadow-camera-top={12} shadow-camera-bottom={-12} />
        <Street T={T} t={t} />
        <Suitcase T={T} open={lidK(t)} glow={glow} />
        {/* soft contact shadow under the drawn Tommy */}
        <mesh rotation={[-Math.PI / 2, 0, 0]} position={[TOM_X, 0.012, zT]} scale={[0.42, 0.3, 1]}><circleGeometry args={[1, 32]} /><meshBasicMaterial color="#000" transparent opacity={0.45} depthWrite={false} /></mesh>
        <EffectComposer multisampling={4}>
          <N8AO aoRadius={0.5} intensity={1.2} distanceFalloff={0.6} />
          <Bloom intensity={0.55} luminanceThreshold={0.82} luminanceSmoothing={0.2} mipmapBlur />
          <HueSaturation saturation={-0.05} />
          <BrightnessContrast brightness={-0.02} contrast={0.1} />
          <DepthOfField target={t < 1.0 ? CASE_P : V(TOM_X, 1.0, zT)} worldFocusRange={1.6} bokehScale={4} />
          <Noise opacity={0.025} />
          <Vignette eskil={false} offset={0.22} darkness={0.55} />
        </EffectComposer>
      </ThreeCanvas>}
      {/* Tommy, lit like the night street; gold from the case on his face */}
      <svg width={1080} height={1920} viewBox="0 0 1080 1920" style={{ position: "absolute", filter: `brightness(${0.66 + glow * 0.12}) saturate(0.85) drop-shadow(0 0 ${6}px rgba(0,0,0,0.5))`, opacity: ip(t, [0, 0.4], [0.85, 1]) }}>
        <Char lk={TOMMY} vol emo={emoT(t)} arms="down" x={fx} y={fy} s={s} walk={walking ? ph : undefined} crouch={cr} lean={walking ? Math.sin(ph) * 1.5 : ip(t, [2.75, 3.6], [0, 10])} tilt={tilt} blink={blink} handL={handL} handR={handR} />
      </svg>
      <svg width={1080} height={1920} style={{ position: "absolute", mixBlendMode: "screen", pointerEvents: "none" }}>
        <defs><radialGradient id="gold"><stop offset="0" stopColor="#ffcf60" stopOpacity={0.55} /><stop offset="1" stopColor="#ffcf60" stopOpacity={0} /></radialGradient></defs>
        {glow > 0 && <ellipse cx={headX} cy={headY} rx={170 * s * 2.2} ry={150 * s * 2.2} fill="url(#gold)" opacity={glow} />}
      </svg>
      <Rain t={t} />
    </AbsoluteFill>
  );
};
const lean2x = (cr: number) => cr * 10;
