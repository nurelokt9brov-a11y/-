// Ep12 «He Filled His Castle Walls With Honey» — game-look 3D world (skill shorts-game-look):
// stone castle on a green plateau, moat + drawbridge, village with beehives, a long valley with a 300-knight army (instanced 3D),
// procedural sky with clouds and a moving sun, honey that grows into the wall cracks, drips and shines, bees swarm (instanced).
import React, { useMemo } from "react";
import * as THREE from "three";
import { Tex, pbr, rnd } from "../ep9/Sets9";
import { Sprites, cardGeo, cardMat, meadowTex, dirtTex as dirtTex2, edgeAlpha, bladeTex, leafTex } from "./Sprites12";

export const WALL_H = 6, HALF = 12, WT = 1.6;            // curtain wall: square ±12, 6 m high, 1.6 m thick
export const OUT_N = -HALF - WT / 2;                     // north wall outer face z (toward the valley)
export const MOAT = [-14.2, -17.0] as const;             // moat band in front of the north wall (z range)
export const LADDER_X = [-9.0, -6.0, -3.6, 4.2, 7.2];
export const HIVE_X = [-9, -6, -3, 3, 6, 9];
export const HIVE_Z = -17.9;

const cvs = (w: number, h: number, draw: (x: CanvasRenderingContext2D) => void, rx = 1, ry = 1) => { const c = document.createElement("canvas"); c.width = w; c.height = h; draw(c.getContext("2d")!); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(rx, ry); t.anisotropy = 8; return t; };
const std = (o: THREE.MeshStandardMaterialParameters) => new THREE.MeshStandardMaterial({ roughness: 0.8, ...o });
const grassTex = (rx: number, ry: number) => cvs(512, 512, (x) => { const r = rnd(11); x.fillStyle = "#5f9a3a"; x.fillRect(0, 0, 512, 512);
  for (let i = 0; i < 9000; i++) { const c = new THREE.Color().setHSL(0.24 + (r() - 0.5) * 0.05, 0.5 + r() * 0.2, 0.3 + r() * 0.18); x.fillStyle = `#${c.getHexString()}`; x.fillRect(r() * 512, r() * 512, 2 + r() * 3, 3 + r() * 6); } }, rx, ry);
const dirtTex = (rx: number, ry: number) => cvs(256, 256, (x) => { const r = rnd(5); x.fillStyle = "#9a7a52"; x.fillRect(0, 0, 256, 256); for (let i = 0; i < 3000; i++) { x.fillStyle = r() > 0.5 ? "#86683f" : "#b0916a"; x.fillRect(r() * 256, r() * 256, 2, 2); } }, rx, ry);

// honey look: glossy amber, glows a little more when the sun melts it
export const useHoney = (melt: number) => useMemo(() => new THREE.MeshPhysicalMaterial({ color: "#ffb52e", roughness: 0.08, clearcoat: 1, clearcoatRoughness: 0.03, metalness: 0.1, emissive: new THREE.Color("#d88a10"), emissiveIntensity: 0.35 + 0.7 * melt, sheen: 0.5, sheenColor: new THREE.Color("#fff0b0") }), [melt > 0.5]);

// ---------------- sky: gradient + fbm clouds + sun; k = sunrise amount, hot = noon heat ----------------
export const Sky: React.FC<{ k: number; hot: number; sun: THREE.Vector3 }> = ({ k, hot, sun }) => {
  const mat = useMemo(() => new THREE.ShaderMaterial({ side: THREE.BackSide, depthWrite: false, fog: false, uniforms: { k: { value: 0 }, hot: { value: 0 }, sun: { value: new THREE.Vector3() } },
    vertexShader: "varying vec3 vP; void main(){ vP = normalize(position); gl_Position = projectionMatrix*modelViewMatrix*vec4(position,1.0); }",
    fragmentShader: `uniform float k; uniform float hot; uniform vec3 sun; varying vec3 vP;
      float h(vec2 p){ return fract(sin(dot(p, vec2(127.1,311.7)))*43758.5453); }
      float n(vec2 p){ vec2 i=floor(p), f=fract(p); f=f*f*(3.0-2.0*f); return mix(mix(h(i),h(i+vec2(1,0)),f.x), mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x), f.y); }
      float fbm(vec2 p){ float s=0.0, a=0.5; for(int i=0;i<5;i++){ s+=a*n(p); p*=2.03; a*=0.5; } return s; }
      void main(){ float y = vP.y; vec3 dayTop = vec3(0.24,0.5,0.92), dayLow = vec3(0.72,0.86,1.0);
        vec3 riseTop = vec3(0.32,0.36,0.7), riseLow = vec3(1.0,0.62,0.38);
        vec3 top = mix(dayTop, riseTop, k), low = mix(dayLow, riseLow, k);
        vec3 c = mix(low, top, smoothstep(-0.02, 0.55, y)); c = mix(c, vec3(0.62,0.82,1.0), hot*0.25*(1.0-smoothstep(0.0,0.6,y)));
        float sd = max(0.0, dot(vP, normalize(sun)));
        c += mix(vec3(1.0,0.92,0.7), vec3(1.0,0.55,0.25), k) * (pow(sd, 900.0)*4.0 + pow(sd, 12.0)*(0.35+0.4*hot+0.3*k));
        if (y > 0.0) { vec2 uv = vP.xz/(y+0.12)*1.6; float cl = smoothstep(0.52, 0.78, fbm(uv + vec2(3.0, 1.0)));
          vec3 cc = mix(vec3(1.0), vec3(1.0,0.72,0.55), k) * (0.86 + 0.14*fbm(uv*2.0)); c = mix(c, cc, cl*0.9*smoothstep(0.0,0.12,y)); }
        gl_FragColor = vec4(c, 1.0); }` }), []);
  mat.uniforms.k.value = k; mat.uniforms.hot.value = hot; mat.uniforms.sun.value.copy(sun);
  return <mesh material={mat} scale={600} renderOrder={-1}><sphereGeometry args={[1, 48, 24]} /></mesh>;
};

// ---------------- ladder ----------------
const Ladder: React.FC<{ len: number; mat: THREE.Material; gold?: THREE.Material; g?: number }> = ({ len, mat, gold, g = 0 }) => <group>
  {[-0.28, 0.28].map((x) => <mesh key={x} material={g > 0.5 && gold ? gold : mat} position={[x, len / 2, 0]} castShadow><boxGeometry args={[0.09, len, 0.09]} /></mesh>)}
  {Array.from({ length: Math.floor(len / 0.4) }, (_, i) => <mesh key={i} material={mat} position={[0, 0.3 + i * 0.4, 0]} castShadow><boxGeometry args={[0.56, 0.06, 0.07]} /></mesh>)}
</group>;
// ladder transform: lying on the ground (raise=0) → leaning on the north wall (raise=1)
export const ladderLen = 7.6;
export const ladderPose = (x: number, raise: number) => { const baseZ = MOAT[1] - 0.4; const lean = Math.atan2(OUT_N - baseZ, WALL_H + 0.6); const ang = -(1 - raise) * (Math.PI / 2 - 0.06) + raise * lean;
  return { pos: new THREE.Vector3(x, 0.05, baseZ), rotX: ang }; };
// point on a raised ladder at height fraction u (0 = ground, 1 = top), world coords
export const onLadder = (x: number, u: number) => { const p = ladderPose(x, 1); const L = ladderLen * u; return new THREE.Vector3(x, p.pos.y + Math.cos(p.rotX) * L, p.pos.z + Math.sin(p.rotX) * L); };

// ---------------- army (instanced) ----------------
export type ArmyState = { front: number; flee: number; atWall: number; t: number; panic?: number };
export const ARMY_N = 300;
const armySlots = (() => { const r = rnd(21); return Array.from({ length: ARMY_N }, (_, i) => { const col = i % 20, row = Math.floor(i / 20); return { x: (col - 9.5) * 1.15 + (r() - 0.5) * 0.4, dz: -row * 1.3 + (r() - 0.5) * 0.4, ph: r() * 6.28, sp: 0.8 + r() * 0.5, tab: r() > 0.5 }; }); })();
export const Army: React.FC<{ s: ArmyState; sp: Sprites; cam: THREE.Vector3 }> = ({ s, sp, cam }) => {
  const M = useMemo(() => ({ wood: std({ color: "#7a5236" }), flag: std({ color: "#c8323c", side: THREE.DoubleSide }), gold: std({ color: "#f2c230" }),
    shadow: new THREE.MeshBasicMaterial({ color: "#000", transparent: true, opacity: 0.28, depthWrite: false }) }), []);
  const mats = useMemo(() => sp.knights.map((fr) => fr.map((tx) => cardMat(tx))), [sp]);
  const refs = useMemo(() => mats.map((fr) => fr.map(() => React.createRef<THREE.InstancedMesh>())), [mats]);
  const shRef = React.useRef<THREE.InstancedMesh>(null);
  const place = (i: number) => { const a = armySlots[i]; const fl = s.flee; const run = fl > 0;
    // at the wall the formation squeezes toward the ladders; fleeing = running back down the valley, scattered
    const sq = s.atWall * (1 - fl); const x = a.x * (1 - 0.35 * sq) + (run ? Math.sin(a.ph + s.t * 3) * 1.5 * fl : 0);
    const z = s.front + a.dz * (1 - 0.3 * sq) - fl * (a.sp * 40); const step = s.t * (run ? 13 : s.atWall > 0.5 ? 2.5 : 6.5) * a.sp + a.ph; const bob = Math.abs(Math.sin(step)) * (run ? 0.1 : 0.03);
    return { x, z, bob, step, run }; };
  React.useLayoutEffect(() => { const o = new THREE.Object3D(); const hide = new THREE.Matrix4().makeScale(0, 0, 0);
    const counts = refs.map((fr) => fr.map(() => 0));
    for (let i = 0; i < ARMY_N; i++) { const p = place(i); const v = i % 3; if (Math.hypot(cam.x - p.x, cam.z - p.z) < 2.2) continue; const fr = (Math.floor(((p.step / (Math.PI * 2)) % 1 + 1) % 1 * 4) % 4) + (p.run || (s.panic ?? 0) > armySlots[i].sp - 0.75 ? 4 : 0);
      const scl = 0.92 + (armySlots[i].sp - 0.8) * 0.25;
      o.position.set(p.x, p.bob, p.z); o.rotation.set(0, Math.atan2(cam.x - p.x, cam.z - p.z), 0); o.scale.setScalar(scl); o.updateMatrix();
      const m = refs[v][fr].current; if (m) m.setMatrixAt(counts[v][fr]++, o.matrix);
      o.position.set(p.x, 0.03, p.z); o.rotation.set(-Math.PI / 2, 0, 0); o.scale.set(0.42 * scl, 0.3 * scl, 1); o.updateMatrix(); shRef.current?.setMatrixAt(i, o.matrix); }
    refs.forEach((fr, v) => fr.forEach((r, k) => { const m = r.current; if (!m) return; for (let j = counts[v][k]; j < ARMY_N; j++) m.setMatrixAt(j, hide); m.instanceMatrix.needsUpdate = true; }));
    if (shRef.current) shRef.current.instanceMatrix.needsUpdate = true; });
  const flags = [-8, -2, 4, 9].map((x, i) => { const z = s.front - 2 - i * 3 - s.flee * 38; return <group key={i} position={[x, 0, z]} rotation={[0, 0, s.flee > 0 ? 0.5 * s.flee : 0]}><mesh material={M.wood} position={[0, 2, 0]} castShadow><cylinderGeometry args={[0.04, 0.04, 4, 6]} /></mesh>
    <mesh material={M.gold} position={[0, 4.05, 0]}><sphereGeometry args={[0.08, 8, 6]} /></mesh>
    <mesh material={M.flag} position={[0.55, 3.5, 0]} rotation={[0, Math.sin(s.t * 3 + i) * 0.3, 0]}><planeGeometry args={[1.1, 0.75, 6, 2]} /></mesh></group>; });
  return <group>
    {mats.map((fr, v) => fr.map((m, k) => <instancedMesh key={`${v}-${k}`} ref={refs[v][k]} args={[cardGeo, m, ARMY_N]} frustumCulled={false} />))}
    <instancedMesh ref={shRef} args={[new THREE.CircleGeometry(1, 20), M.shadow, ARMY_N]} frustumCulled={false} />
    {flags}
  </group>;
};
// world position of army slot i (so drawn sprites can stand among the 3D knights)
export const armyPos = (s: ArmyState, i: number) => { const a = armySlots[i]; const sq = s.atWall * (1 - s.flee); return new THREE.Vector3(a.x * (1 - 0.35 * sq), 0, s.front + a.dz * (1 - 0.3 * sq) - s.flee * a.sp * 40); };

// ---------------- bees (instanced): fly from the hives (k=0) to the army (k=1) as a swarm ----------------
export const Bees: React.FC<{ t: number; k: number; out: number; from: THREE.Vector3; to: THREE.Vector3; n?: number; sp: Sprites; camQ: THREE.Quaternion }> = ({ t, k, out, from, to, n = 900, sp, camQ }) => {
  const mat = useMemo(() => new THREE.MeshBasicMaterial({ map: sp.bee, alphaTest: 0.4, side: THREE.DoubleSide, toneMapped: false }), [sp]);
  const r = useMemo(() => { const g = rnd(33); return Array.from({ length: n }, () => [g(), g(), g(), g()]); }, [n]);
  const ref = React.useRef<THREE.InstancedMesh>(null);
  React.useLayoutEffect(() => { const o = new THREE.Object3D();
    r.forEach(([a, b, c, d], i) => { const u = Math.min(1, Math.max(0, k * 1.15 - a * 0.15)); const p = from.clone().lerp(to, u); const spd = 0.6 + (1 - Math.abs(u - 0.5) * 1.2) * 2.2 + 1.5 * u;
      p.x += Math.sin(t * (3 + d * 4) + a * 30) * spd * (0.4 + b); p.y += 1.2 + Math.sin(t * (4 + c * 3) + b * 20) * spd * 0.5 + u * 0.6; p.z += Math.cos(t * (3 + a * 3) + c * 25) * spd * (0.4 + d);
      const vis = i / n < out ? 1 : 0; o.position.copy(p); o.quaternion.copy(camQ); o.rotateZ(Math.sin(t * 7 + i) * 0.4); o.scale.setScalar(vis * (0.07 + 0.03 * c)); o.updateMatrix(); ref.current?.setMatrixAt(i, o.matrix); });
    if (ref.current) ref.current.instanceMatrix.needsUpdate = true; });
  return <instancedMesh ref={ref} args={[new THREE.PlaneGeometry(1, 1), mat, n]} frustumCulled={false} />;
};

// grass tufts (crossed cards) + rocks scattered on the meadow, never inside the castle, moat or on the road
const TUFTS = (() => { const g = rnd(41); const o: [number, number, number, number][] = []; while (o.length < 9000) { const x = (g() - 0.5) * 90, z = -80 + g() * 112;
  if (Math.abs(x) < 13.2 && Math.abs(z) < 13.2) continue; if (z < -13.4 && z > -17.6 && Math.abs(x) < 16) continue; if (Math.abs(x) < 5.2 && z < -17) continue; if (x > 19 && z > -14 && z < 26 && g() < 0.6) continue;
  o.push([x, z, 0.5 + g() * 0.7, g() * 3]); } return o; })();
const tuftGeo = (() => { const a = new THREE.PlaneGeometry(0.7, 0.45); a.translate(0, 0.225, 0); const b = a.clone(); b.rotateY(Math.PI / 2); const c = a.clone(); c.rotateY(Math.PI / 4);
  const pos: number[] = [], uv: number[] = [], idx: number[] = []; let base = 0; for (const g of [a, b, c]) { pos.push(...(g.attributes.position.array as any)); uv.push(...(g.attributes.uv.array as any)); idx.push(...Array.from(g.index!.array).map((v) => v + base)); base += g.attributes.position.count; }
  const G = new THREE.BufferGeometry(); G.setAttribute("position", new THREE.Float32BufferAttribute(pos, 3)); G.setAttribute("uv", new THREE.Float32BufferAttribute(uv, 2)); G.setIndex(idx); G.computeVertexNormals();
  const n = G.attributes.normal as THREE.BufferAttribute; for (let i = 0; i < n.count; i++) n.setXYZ(i, 0, 1, 0); return G; })();
const Tufts: React.FC = () => { const mat = useMemo(() => new THREE.MeshStandardMaterial({ map: bladeTex(), alphaTest: 0.5, side: THREE.DoubleSide, roughness: 0.95 }), []);
  const ref = React.useRef<THREE.InstancedMesh>(null);
  React.useLayoutEffect(() => { const o = new THREE.Object3D(); const c = new THREE.Color(); TUFTS.forEach(([x, z, s, ry], i) => { o.position.set(x, 0, z); o.rotation.set(0, ry, 0); o.scale.set(s, s * (0.8 + (ry % 1) * 0.6), s); o.updateMatrix(); ref.current?.setMatrixAt(i, o.matrix);
    c.setHSL(0.24 + ((ry * 7) % 1 - 0.5) * 0.06, 0.25, 0.75 + ((ry * 13) % 1) * 0.35); ref.current?.setColorAt(i, c); });
    if (ref.current) { ref.current.instanceMatrix.needsUpdate = true; if (ref.current.instanceColor) ref.current.instanceColor.needsUpdate = true; } }, []);
  return <instancedMesh ref={ref} args={[tuftGeo, mat, TUFTS.length]} receiveShadow />; };

// ---------------- the whole world ----------------
export type WorldP = { T: Tex; sp: Sprites; cam: THREE.Vector3; t: number; honeyCrack: number; honeyBridge: number; honeyGate: number; honeyLadder: number; melt: number; hives: number; hiveShake: number; raise: number; jars: number; emptyJars: number; army: ArmyState };
export const World: React.FC<WorldP> = (p) => {
  const { T } = p;
  const M = useMemo(() => ({
    stone: pbr(T, "castle_wall_slates", 6, 2, { roughness: 0.95, color: "#b8b2a6" }),
    stoneT: pbr(T, "castle_wall_slates", 3, 3, { roughness: 0.95, color: "#b0aa9e" }),
    stoneS: pbr(T, "castle_wall_slates", 1, 1, { roughness: 0.95, color: "#b8b2a6" }),
    cobble: pbr(T, "cobblestone_floor_04", 8, 8, { roughness: 0.9, color: "#a8a090" }),
    wood: pbr(T, "rough_wood", 1, 3, { roughness: 0.85, color: "#8a6440" }),
    planks: pbr(T, "dark_wooden_planks", 2, 2, { roughness: 0.8, color: "#8a6040" }),
    gate: pbr(T, "dark_wooden_planks", 1, 2, { roughness: 0.75, color: "#6a4630" }),
    grass: std({ map: meadowTex(40, 40), roughness: 0.95 }), grassFar: std({ map: meadowTex(6, 6), roughness: 1, color: "#c8dcb8" }),
    dirt: std({ map: dirtTex2(1, 24), alphaMap: edgeAlpha(), transparent: true, depthWrite: false, roughness: 1 }),
    roof: std({ color: "#b8463a", roughness: 0.7 }), roof2: std({ color: "#7a4a8a", roughness: 0.7 }),
    water: new THREE.MeshPhysicalMaterial({ color: "#2f6f8a", roughness: 0.05, metalness: 0.1, clearcoat: 1, transparent: true, opacity: 0.92 }),
    plaster: pbr(T, "plastered_wall_04", 1, 1, { color: "#efe2c8" }), beam: std({ color: "#5a3a22" }),
    straw: std({ color: "#d8a84a", roughness: 0.95 }), strawD: std({ color: "#b8862e" }),
    leaf: std({ map: leafTex(), roughness: 0.9 }), leaf2: std({ map: leafTex(), color: "#c8e8a0", roughness: 0.9 }), trunk: pbr(T, "rough_wood", 1, 2, { color: "#7a5a40" }), rock: pbr(T, "castle_wall_slates", 1, 1, { color: "#a8a49a" }),
    clay: std({ color: "#b8683a", roughness: 0.75 }), clayD: std({ color: "#8a4a2a" }),
    banner: std({ color: "#2f5db4", side: THREE.DoubleSide }), gold: std({ color: "#f2c230", metalness: 0.6, roughness: 0.3 }),
    iron: new THREE.MeshStandardMaterial({ color: "#2a2a2e", metalness: 0.8, roughness: 0.4 }),
  }), [T]);
  const honey = useHoney(p.melt);
  const r = rnd(4);
  const trees = useMemo(() => { const g = rnd(8); const o: [number, number, number][] = []; for (let i = 0; i < 70; i++) { const a = g() * Math.PI * 2, d = 30 + g() * 90; const x = Math.cos(a) * d, z = Math.sin(a) * d; if (Math.abs(x) < 16 && z < -18) continue; o.push([x, z, 0.8 + g() * 0.8]); } return o; }, []);
  const hills = useMemo(() => { const g = rnd(14); return Array.from({ length: 16 }, (_, i) => { const a = (i / 16) * Math.PI * 2 + g() * 0.3; const d = 170 + g() * 80; return [Math.cos(a) * d, Math.sin(a) * d, 40 + g() * 50, 10 + g() * 22] as const; }); }, []);
  // mortar lines on the outer north wall (where the honey goes) — rows of stone joints
  const cracks = useMemo(() => { const g = rnd(2); const o: { x: number; y: number; w: number; v: boolean; d: number }[] = []; for (let row = 0; row < 9; row++) { const y = 0.5 + row * 0.62; let x = -HALF + g() * 0.6; while (x < HALF) { const w = 0.9 + g() * 0.9; if (g() > 0.45) o.push({ x: x + w / 2, y, w, v: false, d: g() }); if (g() > 0.6) o.push({ x: x + w, y: y + 0.31, w: 0.62, v: true, d: g() }); x += w; } } return o; }, []);
  const drips = useMemo(() => { const g = rnd(6); return Array.from({ length: 46 }, () => ({ x: -HALF + 0.5 + g() * (2 * HALF - 1), y0: 1.2 + g() * 4.6, sp: 0.15 + g() * 0.25, ph: g(), len: 0.25 + g() * 0.6 })); }, []);
  const merlons = (len: number) => Array.from({ length: Math.floor(len / 1.4) }, (_, i) => -len / 2 + 0.7 + i * 1.4);
  const wall = (pos: [number, number, number], ry: number, len: number) => <group position={pos} rotation={[0, ry, 0]}>
    <mesh material={M.stone} position={[0, WALL_H / 2, 0]} castShadow receiveShadow><boxGeometry args={[len, WALL_H, WT]} /></mesh>
    {merlons(len).map((x) => <mesh key={x} material={M.stoneS} position={[x, WALL_H + 0.45, -WT / 2 + 0.25]} castShadow><boxGeometry args={[0.85, 0.9, 0.5]} /></mesh>)}
    <mesh material={M.cobble} position={[0, WALL_H + 0.01, 0.15]} rotation={[-Math.PI / 2, 0, 0]} receiveShadow><planeGeometry args={[len, WT - 0.3]} /></mesh>
  </group>;
  const tower = (x: number, z: number, i: number) => <group key={i} position={[x, 0, z]}>
    <mesh material={M.stoneT} position={[0, 4.6, 0]} castShadow receiveShadow><cylinderGeometry args={[2.3, 2.5, 9.2, 24]} /></mesh>
    {Array.from({ length: 10 }, (_, k) => <mesh key={k} material={M.stoneS} position={[Math.cos(k * 0.628) * 2.15, 9.6, Math.sin(k * 0.628) * 2.15]} rotation={[0, -k * 0.628, 0]} castShadow><boxGeometry args={[0.5, 0.8, 0.8]} /></mesh>)}
    <mesh material={i % 2 ? M.roof : M.roof2} position={[0, 11.6, 0]} castShadow><coneGeometry args={[2.7, 3.6, 24]} /></mesh>
    <mesh material={M.iron} position={[0, 14.0, 0]}><cylinderGeometry args={[0.03, 0.03, 1.4, 6]} /></mesh>
    <mesh material={M.banner} position={[0.45, 14.3, 0]} rotation={[0, Math.sin(p.t * 2 + i) * 0.4, 0]}><planeGeometry args={[0.9, 0.5]} /></mesh>
    {[2, 5].map((y) => <mesh key={y} material={M.iron} position={[0, y + 1.6, -2.44]}><boxGeometry args={[0.18, 0.7, 0.05]} /></mesh>)}
  </group>;
  const ladderMat = M.wood;
  return <group>
    {/* ground: plateau + valley road + far hills */}
    <mesh material={M.grass} rotation={[-Math.PI / 2, 0, 0]} receiveShadow position={[0, 0, -40]}><planeGeometry args={[320, 320]} /></mesh>
    <mesh material={M.dirt} rotation={[-Math.PI / 2, 0, 0]} receiveShadow position={[0, 0.01, -90]}><planeGeometry args={[9, 150]} /></mesh>
    <mesh material={M.cobble} rotation={[-Math.PI / 2, 0, 0]} receiveShadow position={[0, 0.015, 0]}><planeGeometry args={[2 * HALF - WT, 2 * HALF - WT]} /></mesh>
    {hills.map(([x, z, w, h], i) => <mesh key={i} material={M.grassFar} position={[x, -h * 0.35, z]} scale={[w, h, w * 0.7]}><sphereGeometry args={[1, 20, 12]} /></mesh>)}
    {/* moat + drawbridge */}
    <mesh material={M.water} rotation={[-Math.PI / 2, 0, 0]} position={[0, -0.05, (MOAT[0] + MOAT[1]) / 2]}><planeGeometry args={[2 * HALF + 8, MOAT[0] - MOAT[1]]} /></mesh>
    {[MOAT[0], MOAT[1]].map((z) => <mesh key={z} material={M.stoneS} position={[0, -0.12, z]}><boxGeometry args={[2 * HALF + 8, 0.3, 0.3]} /></mesh>)}
    <mesh material={M.planks} position={[0, 0.12, (OUT_N + MOAT[1]) / 2 - 0.3]} castShadow receiveShadow><boxGeometry args={[3.2, 0.2, MOAT[0] - MOAT[1] + 2.4]} /></mesh>
    <mesh material={honey} position={[0, 0.235, (OUT_N + MOAT[1]) / 2 - 0.3]} scale={[p.honeyBridge, 1, p.honeyBridge]}><boxGeometry args={[2.9, 0.03, MOAT[0] - MOAT[1] + 2.0]} /></mesh>
    {[-1, 1].map((s) => <mesh key={s} material={M.iron} position={[s * 1.5, 2.6, OUT_N - 0.8]} rotation={[0.55, 0, 0]}><cylinderGeometry args={[0.025, 0.025, 6, 5]} /></mesh>)}
    {/* walls (north has the gate) + towers */}
    {wall([0, 0, -HALF], 0, 2 * HALF)}{wall([0, 0, HALF], Math.PI, 2 * HALF)}{wall([-HALF, 0, 0], Math.PI / 2, 2 * HALF)}{wall([HALF, 0, 0], -Math.PI / 2, 2 * HALF)}
    {[[-HALF, -HALF], [HALF, -HALF], [-HALF, HALF], [HALF, HALF]].map(([x, z], i) => tower(x, z, i))}
    {/* gatehouse */}
    <mesh material={M.stoneT} position={[0, 4.2, -HALF]} castShadow><boxGeometry args={[5.2, 8.4, 2.6]} /></mesh>
    {merlons(5).map((x) => <mesh key={x} material={M.stoneS} position={[x, 8.85, -HALF - 1.0]} castShadow><boxGeometry args={[0.8, 0.9, 0.5]} /></mesh>)}
    <mesh material={M.gate} position={[0, 1.6, OUT_N - 0.52]} castShadow><boxGeometry args={[3.0, 3.2, 0.2]} /></mesh>
    <mesh material={honey} position={[0, 1.6 - (1 - p.honeyGate) * 1.6, OUT_N - 0.64]} scale={[1, Math.max(0.001, p.honeyGate), 1]}><boxGeometry args={[2.9, 3.1, 0.03]} /></mesh>
    {[-0.8, 0, 0.8].map((y) => <mesh key={y} material={M.iron} position={[0, 1.6 + y, OUT_N - 0.64]}><boxGeometry args={[3.05, 0.1, 0.04]} /></mesh>)}
    <mesh material={M.banner} position={[0, 6.2, OUT_N - 0.52]}><planeGeometry args={[1.6, 2.4]} /></mesh>
    <mesh material={M.gold} position={[0, 6.4, OUT_N - 0.54]}><circleGeometry args={[0.4, 5]} /></mesh>
    {/* honey in the cracks of the north outer wall (grows left→right with honeyCrack), plus drips that run down */}
    {cracks.map((c, i) => { const g = Math.min(1, Math.max(0, p.honeyCrack * 1.4 - c.d * 0.4)); if (g <= 0) return null;
      return <mesh key={i} material={honey} position={[c.x, c.y, OUT_N - 0.02]} scale={c.v ? [1, g, 1] : [g, 1, 1]}><boxGeometry args={c.v ? [0.045, 0.6, 0.04] : [c.w, 0.045, 0.04]} /></mesh>; })}
    {p.honeyCrack > 0.3 && drips.map((d, i) => { const u = ((p.t * d.sp * (1 + 2 * p.melt) + d.ph) % 1); const len = d.len * (0.4 + 0.6 * p.honeyCrack) * (1 + p.melt);
      return <group key={i} position={[d.x, d.y0 - u * 1.4 * (1 + p.melt), OUT_N - 0.05]}><mesh material={honey} position={[0, -len / 2, 0]}><boxGeometry args={[0.06, len, 0.04]} /></mesh><mesh material={honey} position={[0, -len, 0]}><sphereGeometry args={[0.055, 8, 6]} /></mesh></group>; })}
    {/* inner stairs up the north wall (from the courtyard at x≈10 up to the wall-walk at x≈3) */}
    {Array.from({ length: 12 }, (_, i) => <mesh key={i} material={M.stoneS} position={[8.3 - i * 0.5, (i + 1) * 0.25, -HALF + WT / 2 + 0.6]} castShadow receiveShadow><boxGeometry args={[0.51, (i + 1) * 0.5, 1.2]} /></mesh>)}
    {/* jars: a stack at the stairs (count shrinks with p.jars) + empty jars lying on the wall-walk at the end */}
    {Array.from({ length: 12 }, (_, i) => i < p.jars * 12 && <group key={i} position={[9.3 + (i % 4) * 0.42, 0.25 + Math.floor(i / 8) * 0.45, -HALF + 1.9 + Math.floor((i % 8) / 4) * 0.42]}>
      <mesh material={M.clay} castShadow><sphereGeometry args={[0.22, 14, 10]} /></mesh><mesh material={M.clayD} position={[0, 0.2, 0]}><cylinderGeometry args={[0.1, 0.12, 0.1, 12]} /></mesh></group>)}
    {Array.from({ length: 7 }, (_, i) => p.emptyJars > 0 && <group key={i} position={[-1.2 + i * 0.5 + r() * 0.2, WALL_H + 0.2, -HALF + 0.3 + r() * 0.4]} rotation={[Math.PI / 2 * (i % 3 ? 1 : 0), r() * 3, 0]}>
      <mesh material={M.clay} castShadow><sphereGeometry args={[0.2, 14, 10]} /></mesh><mesh material={M.clayD} position={[0, 0.18, 0]}><cylinderGeometry args={[0.09, 0.11, 0.1, 12]} /></mesh></group>)}
    {/* ladders: lying under the wall, then raised against it */}
    {LADDER_X.map((x) => { const q = ladderPose(x, p.raise); return <group key={x} position={q.pos.toArray()} rotation={[q.rotX, 0, 0]}><Ladder len={ladderLen} mat={ladderMat} gold={honey} g={p.honeyLadder} /></group>; })}
    {/* beehives (straw skeps) by the moat */}
    {HIVE_X.map((x, i) => { const k = Math.min(1, Math.max(0, p.hives * 6 - i)); if (k <= 0) return null; const sh = p.hiveShake * Math.sin(p.t * 40 + i) * 0.08;
      return <group key={x} position={[x, 0, HIVE_Z]} scale={k} rotation={[sh, 0, sh]}>
        <mesh material={M.planks} position={[0, 0.25, 0]} castShadow><boxGeometry args={[0.9, 0.5, 0.9]} /></mesh>
        {[0, 1, 2, 3].map((j) => <mesh key={j} material={j % 2 ? M.strawD : M.straw} position={[0, 0.62 + j * 0.2, 0]} castShadow><torusGeometry args={[0.36 - j * 0.07, 0.11, 8, 20]} /></mesh>)}
        <mesh material={M.straw} position={[0, 1.25, 0]}><sphereGeometry args={[0.16, 10, 8]} /></mesh>
        <mesh material={M.iron} position={[0, 0.65, 0.36]}><circleGeometry args={[0.08, 10]} /></mesh></group>; })}
    {/* village to the east: little houses with beams */}
    {[[24, 6, 0.3], [30, -2, -0.4], [27, 16, 0.8], [36, 9, 0.1], [22, -10, -0.2], [34, 22, 0.5]].map(([x, z, ry], i) => <group key={i} position={[x, 0, z]} rotation={[0, ry, 0]}>
      <mesh material={M.plaster} position={[0, 1.4, 0]} castShadow receiveShadow><boxGeometry args={[4, 2.8, 3.2]} /></mesh>
      {[-1.6, 0, 1.6].map((bx) => <mesh key={bx} material={M.beam} position={[bx, 1.4, 1.62]}><boxGeometry args={[0.16, 2.8, 0.05]} /></mesh>)}
      <mesh material={i % 2 ? M.roof : M.straw} position={[0, 3.6, 0]} rotation={[0, Math.PI / 4, 0]} scale={[1, 1, 1]} castShadow><coneGeometry args={[3.3, 1.8, 4]} /></mesh>
      <mesh material={M.gate} position={[0.8, 0.8, 1.62]}><boxGeometry args={[0.8, 1.6, 0.06]} /></mesh></group>)}
    {/* trees */}
    {trees.map(([x, z, s], i) => <group key={i} position={[x, 0, z]} scale={s}>
      <mesh material={M.trunk} position={[0, 1.2, 0]} castShadow><cylinderGeometry args={[0.18, 0.26, 2.4, 8]} /></mesh>
      {[[0, 3.3, 0, 1.5], [0.8, 2.8, 0.3, 1.05], [-0.7, 2.9, -0.2, 1.1], [0.1, 4.2, 0.2, 1.05], [-0.2, 2.7, 0.8, 0.95]].map(([cx, cy, cz, cr], k) => <mesh key={k} material={(i + k) % 3 ? M.leaf : M.leaf2} position={[cx, cy, cz]} scale={[cr, cr * 0.9, cr]} castShadow><icosahedronGeometry args={[1, 3]} /></mesh>)}</group>)}
    {useMemo(() => { const g = rnd(55); return Array.from({ length: 40 }, (_, i) => { let x = (g() - 0.5) * 80, z = -70 + g() * 95; if (Math.abs(x) < 14 && z > -18) x += 30; if (Math.abs(x) < 6 && z < -17) x += 10;
      return <mesh key={i} material={M.rock} position={[x, 0.05, z]} rotation={[g(), g() * 3, g()]} scale={[0.3 + g() * 0.6, 0.2 + g() * 0.35, 0.3 + g() * 0.5]} castShadow receiveShadow><dodecahedronGeometry args={[1, 1]} /></mesh>; }); }, [M])}
    <Tufts />
    <Army s={p.army} sp={p.sp} cam={p.cam} />
  </group>;
};
