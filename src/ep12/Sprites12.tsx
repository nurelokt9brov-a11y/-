// Ep12 remark 75: the army are OUR drawn people (not 3D mannequins) — every knight is the same drawn Char as the heroes,
// rendered once to textures (walk cycle + panic cycle) and shown as camera-facing cards in the 3D world (so walls hide them,
// fog and depth of field work). Bees are drawn too. Grass tufts / natural ground textures live here as well.
import React from "react";
// @ts-ignore no types bundled
import { renderToStaticMarkup } from "react-dom/server";
import { delayRender, continueRender } from "remotion";
import * as THREE from "three";
import { Char, Look, Emo, Arms, INK } from "../ep7/Draw2D";
import { rnd } from "../ep9/Sets9";

export const KNIGHT_A: Look = { coat: "#9aa2ac", shade: "#7e868f", deco: "tie", tie: "#c8323c", hat: "helmet", hatCol: "#c4cad2" };
export const KNIGHT_B: Look = { coat: "#8e8678", shade: "#766e62", deco: "tie", tie: "#c8323c", hat: "helmet", hatCol: "#b8bec6" };
export const KNIGHT_C: Look = { coat: "#a4aab2", shade: "#868c94", deco: "btns", trim: "#c8323c", hat: "plume", hatCol: "#c4cad2" };
const Spear: React.FC = () => <g><path d="M0 40 L0 -330" stroke="#7a5236" strokeWidth={11} /><path d="M-14 -320 L0 -372 L14 -320 Z" fill="#d8dde2" stroke={INK} strokeWidth={5} /></g>;
const Shield: React.FC = () => <g><path d="M-58 -70 L58 -70 L52 20 C40 70 0 92 0 92 C0 92 -40 70 -52 20 Z" fill="#c8323c" stroke={INK} strokeWidth={8} /><path d="M0 -60 L0 80 M-48 -10 L48 -10" stroke="#f2c230" strokeWidth={12} /></g>;

export const CW = 256, CH = 512;             // card texture size; drawing units: 2 per px, feet at drawing (211,866) → px (128, 490)
export const FRAMES = 8;                      // 0..3 march cycle, 4..7 panic run cycle
const frameSvg = (lk: Look, i: number) => { const run = i >= 4; const ph = ((i % 4) / 4) * Math.PI * 2;
  const emo: Emo = run ? (["shock", "sad", "shock", "nervous"] as Emo[])[i % 4] : (["angry", "smug", "angry", "angry"] as Emo[])[i % 4];
  const arms: Arms = run ? "up" : "hold";
  const el = <svg xmlns="http://www.w3.org/2000/svg" width={CW} height={CH} viewBox={`0 0 ${CW} ${CH}`}>
    <Char lk={lk} vol emo={emo} arms={arms} armsB={run ? "face" : undefined} am={run ? 0.35 + 0.3 * Math.sin(ph) : 0} x={128} y={490} s={0.5} walk={ph} lean={run ? Math.sin(ph) * 8 : 2} tilt={run ? Math.sin(ph * 2) * 6 : 0}
      prop={run ? undefined : <Spear />} propL={run ? undefined : <Shield />} />
  </svg>;
  return renderToStaticMarkup(el); };
const beeSvg = () => renderToStaticMarkup(<svg xmlns="http://www.w3.org/2000/svg" width={64} height={64} viewBox="-40 -40 80 80">
  <ellipse cx={-6} cy={-20} rx={18} ry={11} fill="#ffffff" opacity={0.8} stroke={INK} strokeWidth={3} transform="rotate(-30 -6 -10)" />
  <ellipse cx={8} cy={-20} rx={18} ry={11} fill="#ffffff" opacity={0.8} stroke={INK} strokeWidth={3} transform="rotate(30 8 -10)" />
  <ellipse cx={0} cy={2} rx={28} ry={19} fill="#ffc21a" stroke={INK} strokeWidth={5} /><path d="M-8 -15 L-8 19 M8 -15 L8 19" stroke={INK} strokeWidth={7} /><circle cx={22} cy={-2} r={4} fill={INK} /></svg>);
const toTex = (svg: string, w: number, h: number) => new Promise<THREE.Texture>((res) => { const img = new Image(); img.onload = () => { const c = document.createElement("canvas"); c.width = w; c.height = h; c.getContext("2d")!.drawImage(img, 0, 0, w, h);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; t.generateMipmaps = true; t.minFilter = THREE.LinearMipmapLinearFilter; res(t); }; img.onerror = () => res(new THREE.Texture()); img.src = "data:image/svg+xml;charset=utf-8," + encodeURIComponent(svg); });

export type Sprites = { knights: THREE.Texture[][]; bee: THREE.Texture };
let CACHE: Promise<Sprites> | null = null;
export const useSprites = () => {
  const [sp, setSp] = React.useState<Sprites | null>(null); const [h] = React.useState(() => delayRender("sprites12"));
  React.useEffect(() => { if (!CACHE) CACHE = (async () => {
      const knights = await Promise.all([KNIGHT_A, KNIGHT_B, KNIGHT_C].map((lk) => Promise.all(Array.from({ length: FRAMES }, (_, i) => toTex(frameSvg(lk, i), CW, CH)))));
      return { knights, bee: await toTex(beeSvg(), 64, 64) }; })();
    CACHE.then((s) => { setSp(s); continueRender(h); }).catch((e) => { console.error(e); continueRender(h); }); }, [h]);
  return sp;
};

// a card: plane whose bottom edge sits at the feet; width/height in metres for a person of height KH
export const KH = 1.7;
const UNIT = KH / 786;                                   // metres per drawing unit
export const cardGeo = (() => { const w = CW * 2 * UNIT, hh = CH * 2 * UNIT; const g = new THREE.PlaneGeometry(w, hh); g.translate(0, hh / 2 - (CH - 490) * 2 * UNIT, 0); return g; })();
export const cardMat = (tex: THREE.Texture) => new THREE.MeshBasicMaterial({ map: tex, alphaTest: 0.5, transparent: false, side: THREE.DoubleSide, toneMapped: false, fog: true });

// ---------------- natural ground ----------------
const cvs = (w: number, h: number, draw: (x: CanvasRenderingContext2D) => void) => { const c = document.createElement("canvas"); c.width = w; c.height = h; draw(c.getContext("2d")!); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = 8; return t; };
// soft patches drawn with radial gradients (canvas blur filters are far too slow in headless Chrome)
const blobs = (x: CanvasRenderingContext2D, W: number, n: number, r0: number, r1: number, cols: string[], a: number, seed: number) => { const r = rnd(seed);
  for (let i = 0; i < n; i++) { const col = new THREE.Color(cols[Math.floor(r() * cols.length)]); const cx = r() * W, cy = r() * W, rr = r0 + r() * (r1 - r0);
    const rgba = (al: number) => `rgba(${Math.round(col.r * 255)},${Math.round(col.g * 255)},${Math.round(col.b * 255)},${al})`;
    for (const dx of [-W, 0, W]) for (const dy of [-W, 0, W]) { const X = cx + dx, Y = cy + dy; if (X < -rr || X > W + rr || Y < -rr || Y > W + rr) continue;
      const g = x.createRadialGradient(X, Y, 0, X, Y, rr); g.addColorStop(0, rgba(a)); g.addColorStop(1, rgba(0)); x.fillStyle = g; x.fillRect(X - rr, Y - rr, rr * 2, rr * 2); } } };
const MEMO = new Map<string, THREE.Texture>();
const once = (key: string, make: () => THREE.Texture) => { if (!MEMO.has(key)) MEMO.set(key, make()); return MEMO.get(key)!; };
// meadow: soft colour patches at two scales + thin blades + a few clover/flower dots (tileable)
export const meadowTex = (rx: number, ry: number) => { const t = once("meadow", () => cvs(1024, 1024, (x) => { x.fillStyle = "#5e8f3a"; x.fillRect(0, 0, 1024, 1024);
  blobs(x, 1024, 40, 90, 220, ["#6f9e42", "#55843a", "#7aa64a", "#4f7d34", "#86a852"], 0.55, 3); blobs(x, 1024, 260, 14, 40, ["#6a9a40", "#4c7a30", "#8ab058", "#5a8a36"], 0.5, 5);
  const r = rnd(9); for (let i = 0; i < 26000; i++) { const px = r() * 1024, py = r() * 1024, l = 4 + r() * 9, a = -Math.PI / 2 + (r() - 0.5) * 0.9; const c = new THREE.Color().setHSL(0.23 + (r() - 0.5) * 0.06, 0.45 + r() * 0.25, 0.22 + r() * 0.28);
    x.strokeStyle = `#${c.getHexString()}`; x.lineWidth = 1 + r() * 1.2; x.beginPath(); x.moveTo(px, py); x.lineTo(px + Math.cos(a) * l, py + Math.sin(a) * l); x.stroke(); }
  for (let i = 0; i < 160; i++) { x.fillStyle = ["#ffffff", "#ffe060", "#f4f0ff"][i % 3]; x.beginPath(); x.arc(r() * 1024, r() * 1024, 1.6 + r() * 1.4, 0, 7); x.fill(); } })).clone(); t.repeat.set(rx, ry); t.needsUpdate = true; return t; };
export const dirtTex = (rx: number, ry: number) => { const t = once("dirt", () => cvs(512, 512, (x) => { x.fillStyle = "#94774f"; x.fillRect(0, 0, 512, 512);
  blobs(x, 512, 60, 20, 70, ["#a3865c", "#86683f", "#7c6040", "#b09068"], 0.5, 12);
  for (const cx of [150, 360]) { const g = x.createLinearGradient(cx - 18, 0, cx + 18, 0); g.addColorStop(0, "rgba(110,84,52,0)"); g.addColorStop(0.5, "rgba(110,84,52,0.55)"); g.addColorStop(1, "rgba(110,84,52,0)"); x.fillStyle = g; x.fillRect(cx - 18, 0, 36, 512); }
  const r = rnd(4); for (let i = 0; i < 380; i++) { const c = new THREE.Color().setHSL(0.08, 0.12 + r() * 0.15, 0.28 + r() * 0.2); x.fillStyle = `#${c.getHexString()}`; x.beginPath(); x.ellipse(r() * 512, r() * 512, 1.5 + r() * 4, 1.2 + r() * 3, r() * 3, 0, 7); x.fill(); } })).clone(); t.repeat.set(rx, ry); t.needsUpdate = true; return t; };
// soft edge so the road melts into the grass
export const edgeAlpha = () => once("edge", () => { const t = cvs(256, 4, (x) => { const g = x.createLinearGradient(0, 0, 256, 0); g.addColorStop(0, "#000"); g.addColorStop(0.18, "#fff"); g.addColorStop(0.82, "#fff"); g.addColorStop(1, "#000"); x.fillStyle = g; x.fillRect(0, 0, 256, 4); }); t.colorSpace = THREE.NoColorSpace; t.wrapS = THREE.ClampToEdgeWrapping; return t; });
export const bladeTex = () => once("blade", () => cvs(128, 128, (x) => { const r = rnd(17); for (let i = 0; i < 26; i++) { const bx = 10 + r() * 108, h = 50 + r() * 70, bend = (r() - 0.5) * 40; const c = new THREE.Color().setHSL(0.23 + (r() - 0.5) * 0.05, 0.5, 0.24 + r() * 0.22);
  x.fillStyle = `#${c.getHexString()}`; x.beginPath(); x.moveTo(bx - 3.5, 128); x.quadraticCurveTo(bx + bend * 0.4, 128 - h * 0.6, bx + bend, 128 - h); x.quadraticCurveTo(bx + bend * 0.4 + 2, 128 - h * 0.6, bx + 3.5, 128); x.fill(); } }));
export const leafTex = () => once("leaf", () => cvs(256, 256, (x) => { x.fillStyle = "#3f7a34"; x.fillRect(0, 0, 256, 256); blobs(x, 256, 90, 6, 18, ["#4f8f3c", "#2f6428", "#5ea446", "#386e2e"], 0.8, 21); }));
