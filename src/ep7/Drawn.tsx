// Posable character in the approved drawn style (art/ep5/servant.svg → Servant3D): squircle white head with
// drawn face texture, bean torso, thin dark line limbs, thick ink outline. Same proportions as the approved servant.
import React from "react";
import * as THREE from "three";

const S = 1.75 / (866 - 92);
const X = (x: number) => (x - 211) * S;
const Y = (y: number) => (870 - y) * S;
export const INK = "#1b1726";
const OUT = 10 * S;

const ramp = (() => { const t = new THREE.DataTexture(new Uint8Array([205, 255]), 2, 1, THREE.RedFormat); t.minFilter = t.magFilter = THREE.NearestFilter; t.needsUpdate = true; return t; })();
export const toon = (c: string, lift = 0.35) => { const col = new THREE.Color(c); return new THREE.MeshToonMaterial({ color: col, gradientMap: ramp, emissive: col.clone().multiplyScalar(lift) }); };
export const hull = (w: number, pull = 0) => { const m = new THREE.MeshBasicMaterial({ color: INK, side: THREE.BackSide }); m.onBeforeCompile = (sh) => { sh.vertexShader = sh.vertexShader.replace("#include <begin_vertex>", `vec3 transformed = position + normal * ${w.toFixed(5)};`); if (pull > 0) sh.vertexShader = sh.vertexShader.replace("#include <project_vertex>", `vec4 mvPosition = modelViewMatrix * vec4(transformed, 1.0); mvPosition.xyz += normalize(-mvPosition.xyz) * ${pull.toFixed(3)}; gl_Position = projectionMatrix * mvPosition;`); }; m.customProgramCacheKey = () => "dh" + w + "_" + pull; return m; };
export const HULL = hull(OUT), HULL_HEAD = hull(OUT, 0.14), HULL_THIN = hull(2 * S);
export const INK_M = new THREE.MeshBasicMaterial({ color: INK });

const PROF: [number, number][] = [[0, 276], [52, 277], [76, 283], [85, 300], [87, 330], [88, 400], [89, 470], [84, 510], [70, 536], [45, 548], [0, 551]];
const DEPTH = 0.72;
const R = (y: number) => { for (let i = 1; i < PROF.length; i++) { const [r0, y0] = PROF[i - 1], [r1, y1] = PROF[i]; if (y <= y1) return r0 + (r1 - r0) * ((y - y0) / (y1 - y0)); } return 0; };
const zT = (x: number, y: number) => DEPTH * Math.sqrt(Math.max(0, R(y) ** 2 - (x - 211) ** 2)) * S + 0.0035;
const HC = { x: 211, y: 191, rx: 123, ry: 99, rz: 96 };
const HZ = 0.06;
const squircle = (g: THREE.SphereGeometry, n = 2.6) => { const p = g.attributes.position; for (let i = 0; i < p.count; i++) { const x = p.getX(i), y = p.getY(i), z = p.getZ(i); const k = Math.pow(Math.pow(Math.abs(x), n) + Math.pow(Math.abs(y), n), 1 / n); const r = Math.hypot(x, y); const f = r > 1e-6 && k > 1e-6 ? r / k : 1; p.setXYZ(i, x * f, y * f, z); } g.computeVertexNormals(); return g; };

const UP = 130 * S, LO = 130 * S, TH = 172 * S, SH = 172 * S, LIMB_R = 5 * S, LEG_R = 5.5 * S;
let G: any = null;
const geo = () => (G ??= (() => {
  const head = squircle(new THREE.SphereGeometry(1, 64, 48)); head.scale(HC.rx * S, HC.ry * S, HC.rz * S);
  const face = squircle(new THREE.SphereGeometry(1, 64, 48));
  { const p = face.attributes.position, uv = face.attributes.uv; for (let i = 0; i < p.count; i++) { const x = p.getX(i), y = p.getY(i), z = p.getZ(i); if (z > 0.05) uv.setXY(i, (x + 1) / 2, (y + 1) / 2); else uv.setXY(i, 0.001, 0.001); } uv.needsUpdate = true; }
  face.scale(HC.rx * S + 0.0015, HC.ry * S + 0.0015, HC.rz * S + 0.0015);
  const torso = new THREE.LatheGeometry([...PROF].reverse().map(([r, y]) => new THREE.Vector2(r * S, Y(y))), 64); torso.scale(1, 1, DEPTH);
  { const p = torso.attributes.position; const yTop = Y(276), yMid = Y(345); for (let i = 0; i < p.count; i++) { const y = p.getY(i); const k = Math.min(1, Math.max(0, (y - yMid) / (yTop - yMid))); p.setZ(i, p.getZ(i) * (1 - 0.6 * k * k)); } }
  torso.computeVertexNormals();
  const seg = (len: number, r: number) => { const g = new THREE.CylinderGeometry(r, r, len, 10); g.translate(0, -len / 2, 0); return g; };
  return {
    head, face, torso, upper: seg(UP, LIMB_R), lower: seg(LO, LIMB_R), thigh: seg(TH, LEG_R), shin: seg(SH, LEG_R),
    joint: new THREE.SphereGeometry(LIMB_R, 10, 8), jointL: new THREE.SphereGeometry(LEG_R, 10, 8),
    hand: new THREE.SphereGeometry(13 * S, 16, 12), foot: (() => { const g = new THREE.CapsuleGeometry(LEG_R, 22 * S, 4, 8); g.rotateX(Math.PI / 2); g.translate(0, 0, 12 * S); return g; })(),
    button: (() => { const g = new THREE.SphereGeometry(8 * S, 14, 10); g.scale(1, 1, 0.55); return g; })(),
    stripe: (() => { const pts = [] as THREE.Vector3[]; for (let y = 292; y <= 548; y += 8) pts.push(new THREE.Vector3(X(208 - (y - 290) * 0.008), Y(y), zT(208, y))); return new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), 40, 3.5 * S, 8, false); })(),
    // hats
    topHat: (() => { const g = new THREE.CylinderGeometry(0.15, 0.15, 0.26, 32); g.translate(0, 0.13, 0); return g; })(),
    brim: new THREE.CylinderGeometry(0.24, 0.24, 0.022, 36),
    bowler: (() => { const g = new THREE.SphereGeometry(0.17, 32, 16, 0, Math.PI * 2, 0, Math.PI / 2); g.scale(1, 0.85, 0.95); return g; })(),
    band: new THREE.CylinderGeometry(0.152, 0.152, 0.04, 32, 1, true),
    stache: (() => { const g = new THREE.CapsuleGeometry(0.017, 0.06, 4, 8); g.rotateZ(Math.PI / 2); return g; })(),
    tie: (() => { const s = new THREE.Shape(); s.moveTo(-0.025, 0); s.lineTo(0.025, 0); s.lineTo(0.035, -0.11); s.lineTo(0, -0.14); s.lineTo(-0.035, -0.11); s.closePath(); return new THREE.ShapeGeometry(s); })(),
  };
})());

// ---- faces: drawn in the drawing's coordinates (bbox x 88..334, y 92..290) ----
export type Face = "smirk" | "happy" | "nervous" | "greedy" | "shock" | "sly";
const FACE_CACHE = new Map<string, THREE.MeshBasicMaterial>();
const faceMat = (f: Face, mouth: number, blink: number, look: number) => {
  const key = `${f}|${mouth.toFixed(1)}|${blink > 0.5 ? 1 : 0}|${look.toFixed(1)}`;
  let m = FACE_CACHE.get(key); if (m) return m;
  const c = document.createElement("canvas"); c.width = 984; c.height = 792; const x = c.getContext("2d")!;
  x.scale(4, 4); x.translate(-88, -92); x.strokeStyle = x.fillStyle = INK; x.lineCap = "round"; x.lineJoin = "round";
  const L = (d: string, w: number) => { x.lineWidth = w; x.stroke(new Path2D(d)); };
  const dx = look * 10;
  const eyes = (lidY: number, h: number) => { if (blink > 0.5) { L(`M${148 + dx} 196 L${178 + dx} 196`, 7); L(`M${236 + dx} 196 L${266 + dx} 196`, 7); return; }
    for (const cx of [163, 251]) { x.fill(new Path2D(`M${cx - 13 + dx} ${lidY} C${cx - 13 + dx} ${lidY + h} ${cx + 13 + dx} ${lidY + h} ${cx + 13 + dx} ${lidY} Z`)); L(`M${cx - 19 + dx} ${lidY - 1} L${cx + 19 + dx} ${lidY - 1}`, 7); } };
  const roundEyes = () => { if (blink > 0.5) { eyes(190, 24); return; } for (const cx of [163, 251]) { x.beginPath(); x.ellipse(cx + dx, 194, 12, 15, 0, 0, Math.PI * 2); x.fill(); } };
  if (f === "smirk" || f === "sly") { eyes(190, 24); L("M144 164 L182 160", 10); L(f === "sly" ? "M232 156 L270 166" : "M232 160 L270 165", 10); }
  if (f === "happy") { roundEyes(); L("M146 162 C156 154 172 154 182 160", 9); L("M232 160 C242 154 258 154 268 162", 9); }
  if (f === "nervous") { roundEyes(); L("M146 158 L182 166", 9); L("M232 166 L268 158", 9); x.fillStyle = "#7fc4ff"; x.beginPath(); x.ellipse(300, 150, 9, 14, 0, 0, Math.PI * 2); x.fill(); x.fillStyle = INK; }
  if (f === "greedy") { roundEyes(); L("M146 160 L182 156", 9); L("M232 156 L268 160", 9); }
  if (f === "shock") { for (const cx of [163, 251]) { x.beginPath(); x.ellipse(cx, 192, 14, 18, 0, 0, Math.PI * 2); x.fill(); } L("M146 150 C156 142 172 142 182 148", 9); L("M232 148 C242 142 258 142 268 150", 9); }
  // mouth
  if (mouth > 0.15) { x.beginPath(); x.ellipse(211, 244, 14 + mouth * 4, 6 + mouth * 14, 0, 0, Math.PI * 2); x.fillStyle = "#4a1a20"; x.fill(); x.lineWidth = 6; x.stroke(); x.fillStyle = INK; }
  else if (f === "happy" || f === "greedy") L("M188 236 C198 254 226 254 236 236", 6);
  else if (f === "nervous") L("M192 244 C200 238 208 248 216 242 C222 238 228 246 232 242", 5);
  else if (f === "shock") { x.beginPath(); x.ellipse(211, 246, 8, 10, 0, 0, Math.PI * 2); x.fill(); }
  else L("M196 240 C206 248 222 246 230 236", 6);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8;
  m = new THREE.MeshBasicMaterial({ map: t, transparent: true, alphaTest: 0.5, depthWrite: false }); FACE_CACHE.set(key, m); return m;
};

export type DLook = { coat: string; trim?: string; legs?: string; hat?: "top" | "bowler" | "none"; hatColor?: string; stache?: boolean; buttons?: boolean; tie?: string; height?: number; width?: number };
export type DPose = {
  y?: number; lean?: number; twist?: number; headX?: number; headY?: number; headZ?: number;
  lSh?: [number, number]; rSh?: [number, number]; lEl?: number; rEl?: number; // shoulder [forward(x), out(z)], elbow bend
  lHip?: number; rHip?: number; lKn?: number; rKn?: number;
  face?: Face; mouth?: number; blink?: number; look?: number; hatLift?: number;
};
const MATS = new WeakMap<object, any>();

export const Drawn: React.FC<{ look: DLook; pose?: DPose; position?: [number, number, number]; rotationY?: number; scale?: number; rHand?: React.ReactNode; lHand?: React.ReactNode }> = ({ look, pose = {}, position, rotationY = 0, scale = 1, rHand, lHand }) => {
  const g = geo();
  let M = MATS.get(look); if (!M) { M = { coat: toon(look.coat), trim: toon(look.trim ?? "#f2b630"), head: toon("#e9e9e9", 0.22), legs: new THREE.MeshBasicMaterial({ color: look.legs ?? "#2c2a48" }), hat: toon(look.hatColor ?? "#1d1a24", 0.2), tie: toon(look.tie ?? "#c8323c"), stache: toon("#1d1a24", 0.1) }; MATS.set(look, M); }
  const P: Required<DPose> = { y: 0, lean: 0, twist: 0, headX: 0, headY: 0, headZ: 0, lSh: [0.15, 0.32], rSh: [0.15, -0.32], lEl: 0.25, rEl: 0.25, lHip: 0, rHip: 0, lKn: 0, rKn: 0, face: "smirk", mouth: 0, blink: 0, look: 0, hatLift: 0, ...pose } as any;
  const fm = faceMat(P.face, Math.round(P.mouth * 5) / 5, P.blink, Math.round(P.look * 5) / 5);
  const Arm = ({ sd }: { sd: 1 | -1 }) => { // sd 1 = character's right (screen left in front view, x<0)
    const sh = sd === 1 ? P.rSh : P.lSh, el = sd === 1 ? P.rEl : P.lEl, prop = sd === 1 ? rHand : lHand;
    return (
      <group position={[sd === 1 ? X(132) : X(290), Y(332), 0]} rotation={[-sh[0], 0, sh[1]]}>
        <mesh geometry={g.joint} material={INK_M} /><mesh geometry={g.upper} material={INK_M} />
        <group position={[0, -UP, 0]} rotation={[-el, 0, 0]}>
          <mesh geometry={g.joint} material={INK_M} /><mesh geometry={g.lower} material={INK_M} />
          <group position={[0, -LO - 8 * S, 0]}><mesh geometry={g.hand} material={INK_M} />{prop}</group>
        </group>
      </group>
    );
  };
  const Leg = ({ sd }: { sd: 1 | -1 }) => (
    <group position={[sd === 1 ? X(183) : X(235), Y(520), 0]} rotation={[sd === 1 ? -P.rHip : -P.lHip, 0, 0]}>
      <mesh geometry={g.jointL} material={M.legs} /><mesh geometry={g.thigh} material={M.legs} />
      <group position={[0, -TH, 0]} rotation={[sd === 1 ? P.rKn : P.lKn, 0, 0]}>
        <mesh geometry={g.jointL} material={M.legs} /><mesh geometry={g.shin} material={M.legs} />
        <mesh geometry={g.foot} material={M.legs} position={[0, -SH, 0]} rotation={[sd === 1 ? P.rHip - P.rKn : P.lHip - P.lKn, sd * 0.25, 0]} />
      </group>
    </group>
  );
  const hs = look.height ?? 1, wd = look.width ?? 1;
  return (
    <group position={position} rotation={[0, rotationY, 0]} scale={scale * hs}>
      <group position={[0, P.y, 0]}>
        <Leg sd={1} /><Leg sd={-1} />
        <group position={[0, Y(520), 0]} rotation={[P.lean, P.twist, 0]}>
          <group position={[0, -Y(520), 0]}>
            <group scale={[wd, 1, wd]}>
              <mesh geometry={g.torso} material={M.coat} castShadow /><mesh geometry={g.torso} material={HULL} />
              {look.buttons && [320, 370, 420].flatMap((yy) => [190, 226].map((xx) => <group key={`${xx}${yy}`} position={[X(xx), Y(yy), zT(xx, yy)]}><mesh geometry={g.button} material={M.trim} /><mesh geometry={g.button} material={HULL_THIN} /></group>))}
              {look.trim && !look.tie && <mesh geometry={g.stripe} material={M.trim} />}
              {look.tie && <mesh geometry={g.tie} material={M.tie} position={[X(211), Y(292), zT(211, 300) + 0.004]} />}
            </group>
            <Arm sd={1} /><Arm sd={-1} />
            <group position={[X(HC.x), Y(HC.y), HZ]} rotation={[P.headX, P.headY, P.headZ]}>
              <mesh geometry={g.head} material={M.head} castShadow /><mesh geometry={g.head} material={HULL_HEAD} />
              <mesh geometry={g.face} material={fm} />
              {look.stache && <group position={[0, -0.075, HC.rz * S * 0.97]}>{[1, -1].map((s) => <group key={s}><mesh geometry={g.stache} material={M.stache} position={[0.036 * s, 0, 0]} rotation={[0, 0, -0.25 * s]} /><mesh geometry={g.stache} material={HULL_THIN} position={[0.036 * s, 0, 0]} rotation={[0, 0, -0.25 * s]} /></group>)}</group>}
              {look.hat === "top" && <group position={[0, HC.ry * S * 0.78 + P.hatLift, -0.01]} rotation={[-0.08, 0, 0.06]}><mesh geometry={g.brim} material={M.hat} /><mesh geometry={g.brim} material={HULL_THIN} /><mesh geometry={g.topHat} material={M.hat} /><mesh geometry={g.topHat} material={HULL} /><mesh geometry={g.band} material={M.tie} position={[0, 0.03, 0]} /></group>}
              {look.hat === "bowler" && <group position={[0, HC.ry * S * 0.72 + P.hatLift, -0.01]} rotation={[-0.06, 0, -0.05]}><mesh geometry={g.brim} material={M.hat} scale={[0.85, 1, 0.85]} /><mesh geometry={g.bowler} material={M.hat} /><mesh geometry={g.bowler} material={HULL} /></group>}
            </group>
          </group>
        </group>
      </group>
    </group>
  );
};
