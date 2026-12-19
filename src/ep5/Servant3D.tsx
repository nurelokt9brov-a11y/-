// 3D build of the approved 2D drawing art/ep5/servant.svg — every shape uses the drawing's own coordinates
// (1 svg unit = S metres, x centred on 211, y flipped, feet at y≈866). Nothing redesigned.
import React from "react";
import * as THREE from "three";

const S = 1.75 / (866 - 92);
const X = (x: number) => (x - 211) * S;
const Y = (y: number) => (870 - y) * S;
const INK = "#1b1726", LEGC = "#2c2a48", BLUE = "#2f56c4", GOLD = "#f2b630";
const OUT = 10 * S; // half of the drawing's 11-unit outline

// soft 2-step shade like the drawing (light side + one shade band)
const ramp = (() => { const t = new THREE.DataTexture(new Uint8Array([205, 255]), 2, 1, THREE.RedFormat); t.minFilter = t.magFilter = THREE.NearestFilter; t.needsUpdate = true; return t; })();
const toon = (c: string, e = "#000000") => new THREE.MeshToonMaterial({ color: c, gradientMap: ramp, emissive: new THREE.Color(e) });
const hullFront = (w: number, pull: number) => { const m = new THREE.MeshBasicMaterial({ color: INK, side: THREE.BackSide }); m.onBeforeCompile = (sh) => { sh.vertexShader = sh.vertexShader.replace("#include <begin_vertex>", `vec3 transformed = position + normal * ${w.toFixed(5)};`).replace("#include <project_vertex>", `vec4 mvPosition = modelViewMatrix * vec4(transformed, 1.0); mvPosition.xyz += normalize(-mvPosition.xyz) * ${pull.toFixed(3)}; gl_Position = projectionMatrix * mvPosition;`); }; m.customProgramCacheKey = () => "hullf" + w + pull; return m; };
const hull = (w: number) => { const m = new THREE.MeshBasicMaterial({ color: INK, side: THREE.BackSide }); m.onBeforeCompile = (sh) => { sh.vertexShader = sh.vertexShader.replace("#include <begin_vertex>", `vec3 transformed = position + normal * ${w.toFixed(5)};`); }; m.customProgramCacheKey = () => "hullw" + w; return m; };

// cubic-bezier / line path (drawing commands) -> 3D points
type Seg = ["C", number, number, number, number, number, number] | ["L", number, number];
const pathPts = (x0: number, y0: number, segs: Seg[], z: (x: number, y: number) => number = () => 0) => {
  const pts: THREE.Vector3[] = []; let cx = x0, cy = y0; pts.push(new THREE.Vector3(X(cx), Y(cy), z(cx, cy)));
  for (const s of segs) {
    if (s[0] === "C") { const [, x1, y1, x2, y2, x3, y3] = s; for (let i = 1; i <= 16; i++) { const t = i / 16, u = 1 - t; const x = u * u * u * cx + 3 * u * u * t * x1 + 3 * u * t * t * x2 + t * t * t * x3, y = u * u * u * cy + 3 * u * u * t * y1 + 3 * u * t * t * y2 + t * t * t * y3; pts.push(new THREE.Vector3(X(x), Y(y), z(x, y))); } cx = x3; cy = y3; }
    else { const [, x1, y1] = s; for (let i = 1; i <= 4; i++) { const t = i / 4; const x = cx + (x1 - cx) * t, y = cy + (y1 - cy) * t; pts.push(new THREE.Vector3(X(x), Y(y), z(x, y))); } cx = x1; cy = y1; }
  }
  return pts;
};
const tube = (pts: THREE.Vector3[], r: number) => new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), pts.length * 3, r, 10, false);
const cap = (p: THREE.Vector3, r: number) => { const g = new THREE.SphereGeometry(r, 10, 8); g.translate(p.x, p.y, p.z); return g; };

// torso bean: half-width profile measured from the drawing's torso path (centre x 211)
const PROF: [number, number][] = [[0, 276], [52, 277], [76, 283], [85, 300], [87, 330], [88, 400], [89, 470], [84, 510], [70, 536], [45, 548], [0, 551]];
const DEPTH = 0.72;
const R = (y: number) => { for (let i = 1; i < PROF.length; i++) { const [r0, y0] = PROF[i - 1], [r1, y1] = PROF[i]; if (y <= y1) return r0 + (r1 - r0) * ((y - y0) / (y1 - y0)); } return 0; };
const zT = (x: number, y: number) => DEPTH * Math.sqrt(Math.max(0, R(y) ** 2 - (x - 211) ** 2)) * S + 0.0035;
// head ellipse from the drawing (x 88..334, y 92..290)
const HC = { x: 211, y: 191, rx: 123, ry: 99, rz: 96 };
const HZ = 0.06;

// the drawing's head is a rounded square, not an ellipse: push the unit sphere toward a superellipse in x/y
const squircle = (g: THREE.SphereGeometry, n = 2.6) => { const p = g.attributes.position; for (let i = 0; i < p.count; i++) { const x = p.getX(i), y = p.getY(i), z = p.getZ(i); const k = Math.pow(Math.pow(Math.abs(x), n) + Math.pow(Math.abs(y), n), 1 / n); const r = Math.hypot(x, y); const f = r > 1e-6 && k > 1e-6 ? r / k : 1; p.setXYZ(i, x * f, y * f, z); } g.computeVertexNormals(); return g; };
let GEO: any = null;
let FACE_MAT: THREE.MeshBasicMaterial | null = null;
const build = () => {
  const head = squircle(new THREE.SphereGeometry(1, 64, 48)); head.scale(HC.rx * S, HC.ry * S, HC.rz * S); head.translate(X(HC.x), Y(HC.y), HZ);
  const face = squircle(new THREE.SphereGeometry(1, 64, 48));
  { const p = face.attributes.position, uv = face.attributes.uv; for (let i = 0; i < p.count; i++) { const x = p.getX(i), y = p.getY(i), z = p.getZ(i); if (z > 0.05) uv.setXY(i, (x + 1) / 2, (y + 1) / 2); else uv.setXY(i, 0.001, 0.001); } uv.needsUpdate = true; }
  face.scale(HC.rx * S + 0.0015, HC.ry * S + 0.0015, HC.rz * S + 0.0015); face.translate(X(HC.x), Y(HC.y), HZ);
  const torso = new THREE.LatheGeometry([...PROF].reverse().map(([r, y]) => new THREE.Vector2(r * S, Y(y))), 64); torso.scale(1, 1, DEPTH);
  { // shoulders slope back under the head (so the head sits in front, as drawn)
    const p = torso.attributes.position; const yTop = Y(276), yMid = Y(345);
    for (let i = 0; i < p.count; i++) { const y = p.getY(i); const k = Math.min(1, Math.max(0, (y - yMid) / (yTop - yMid))); p.setZ(i, p.getZ(i) * (1 - 0.6 * k * k)); }
  }
  torso.translate(X(211), 0, 0); torso.computeVertexNormals();
  const legL = pathPts(182, 520, [["C", 178, 620, 186, 720, 176, 860], ["L", 150, 866]]);
  const legR = pathPts(232, 520, [["C", 240, 630, 226, 740, 236, 858], ["L", 262, 862]]);
  const armF = pathPts(128, 330, [["C", 96, 372, 92, 420, 104, 460]]);
  const armB = pathPts(300, 330, [["C", 336, 372, 340, 410, 296, 438]], () => -0.03);
  const collar = pathPts(150, 262, [["C", 180, 282, 238, 282, 270, 262]], (x, y) => zT(x, Math.max(y, 268)) + 0.004);
  const front = pathPts(208, 290, [["L", 206, 548]], zT);
  const buttons = [190, 226].flatMap((x) => [320, 370, 420].map((y) => new THREE.Vector3(X(x), Y(y), zT(x, y))));
  const crav = new THREE.Shape(); crav.moveTo(X(190), Y(272)); crav.bezierCurveTo(X(196), Y(300), X(220), Y(300), X(226), Y(272)); crav.closePath();
  const cravG = new THREE.ShapeGeometry(crav, 12); cravG.translate(0, 0, zT(208, 280) + 0.006);
  return {
    head, face, torso,
    legs: [tube(legL, 5.5 * S), tube(legR, 5.5 * S), cap(legL[0], 5.5 * S), cap(legL[legL.length - 1], 5.5 * S), cap(legR[legR.length - 1], 5.5 * S), cap(legL[17], 5.5 * S), cap(legR[17], 5.5 * S)],
    arms: [tube(armF, 5 * S), tube(armB, 5 * S), cap(armF[0], 5 * S), cap(armB[0], 5 * S)],
    handF: (() => { const g = new THREE.SphereGeometry(13 * S, 16, 12); g.translate(X(105), Y(466), 0); return g; })(),
    handB: (() => { const g = new THREE.SphereGeometry(13 * S, 16, 12); g.translate(X(292), Y(440), -0.03); return g; })(),
    collar: tube(collar, 6 * S), front: tube(front, 3.5 * S),
    buttons: buttons.map((b) => { const g = new THREE.SphereGeometry(8 * S, 14, 10); g.scale(1, 1, 0.55); g.translate(b.x, b.y, b.z); return g; }),
    cravG,
  };
};

const MAT = {
  head: toon("#ffffff", "#b4b8c0"), body: toon(BLUE, "#24407e"), gold: toon(GOLD, "#3a2600"), white: toon("#ffffff", "#9a9a9a"),
  ink: new THREE.MeshBasicMaterial({ color: INK }), leg: new THREE.MeshBasicMaterial({ color: LEGC }), hull: hull(OUT), hullHead: hullFront(OUT, 0.14), hullThin: hull(1.5 * S),
};

export const Servant3D: React.FC<{ position?: [number, number, number]; rotationY?: number; scale?: number }> = ({ position, rotationY = 0, scale = 1 }) => {
  const G = (GEO ??= build());
  const faceMat = (FACE_MAT ??= (() => {
    // the drawing's own face paths (art/ep5/servant.svg), painted 1:1 into the head-front texture (bbox x 88..334, y 92..290)
    const c = document.createElement("canvas"); c.width = 984; c.height = 792; const x = c.getContext("2d")!;
    x.scale(4, 4); x.translate(-88, -92); x.strokeStyle = x.fillStyle = INK; x.lineCap = "round"; x.lineJoin = "round";
    for (const d of ["M150 190 C150 214 176 214 176 190 Z", "M238 190 C238 214 264 214 264 190 Z"]) x.fill(new Path2D(d));
    for (const [d, w] of [["M144 189 L182 189", 7], ["M232 189 L270 189", 7], ["M144 164 L182 160", 10], ["M232 160 L270 165", 10], ["M196 240 C206 248 222 246 230 236", 6]] as [string, number][]) { x.lineWidth = w; x.stroke(new Path2D(d)); }
    const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; t.wrapS = t.wrapT = THREE.ClampToEdgeWrapping;
    return new THREE.MeshBasicMaterial({ map: t, transparent: true, alphaTest: 0.5, depthWrite: false });
  })());
  return (
    <group position={position} rotation={[0, rotationY, 0]} scale={scale}>
      {G.legs.map((g: THREE.BufferGeometry, i: number) => <mesh key={`l${i}`} geometry={g} material={MAT.leg} castShadow />)}
      {G.arms.map((g: THREE.BufferGeometry, i: number) => <mesh key={`a${i}`} geometry={g} material={MAT.ink} castShadow />)}
      <mesh geometry={G.handF} material={MAT.ink} castShadow /><mesh geometry={G.handB} material={MAT.ink} castShadow />
      <mesh geometry={G.torso} material={MAT.body} castShadow receiveShadow /><mesh geometry={G.torso} material={MAT.hull} />
      <mesh geometry={G.front} material={MAT.gold} />
      {G.buttons.map((g: THREE.BufferGeometry, i: number) => <group key={`b${i}`}><mesh geometry={g} material={MAT.gold} /><mesh geometry={g} material={MAT.hullThin} /></group>)}
      <mesh geometry={G.head} material={MAT.head} castShadow receiveShadow /><mesh geometry={G.head} material={MAT.hullHead} />
      <mesh geometry={G.face} material={faceMat} />
    </group>
  );
};
