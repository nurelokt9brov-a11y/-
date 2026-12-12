import * as THREE from "three";
const mk = (w: number, h: number, draw: (x: CanvasRenderingContext2D) => void, rep?: [number, number]) => {
  const c = document.createElement("canvas"); c.width = w; c.height = h;
  draw(c.getContext("2d")!);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8;
  if (rep) { t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(...rep); }
  return t;
};
let seed = 11; const rnd = () => (seed = (seed * 9301 + 49297) % 233280) / 233280;
export const woodFloor = () => mk(1024, 1024, (x) => {
  for (let i = 0; i < 8; i++) {
    const base = 120 + rnd() * 30;
    for (let j = 0; j < 3; j++) {
      const y0 = i * 128, x0 = j * 400 - (i % 2) * 200;
      x.fillStyle = `rgb(${base},${base * 0.68},${base * 0.45})`; x.fillRect(x0, y0, 400, 128);
      for (let k = 0; k < 18; k++) { x.strokeStyle = `rgba(60,35,20,${0.08 + rnd() * 0.1})`; x.lineWidth = 1 + rnd() * 2; x.beginPath(); const yy = y0 + rnd() * 128; x.moveTo(x0, yy); x.bezierCurveTo(x0 + 130, yy + rnd() * 10 - 5, x0 + 260, yy + rnd() * 10 - 5, x0 + 400, yy); x.stroke(); }
      x.strokeStyle = "rgba(30,15,8,0.7)"; x.lineWidth = 3; x.strokeRect(x0, y0, 400, 128);
    }
  }
}, [3, 3]);
export const wallpaper = (a: string, b: string) => mk(512, 512, (x) => {
  x.fillStyle = a; x.fillRect(0, 0, 512, 512);
  for (let i = 0; i < 8; i++) { x.fillStyle = b; x.fillRect(i * 64, 0, 22, 512); }
  for (let i = 0; i < 60; i++) { x.fillStyle = "rgba(255,255,255,0.04)"; x.beginPath(); x.arc(rnd() * 512, rnd() * 512, 2 + rnd() * 4, 0, 7); x.fill(); }
}, [6, 3]);
export const rug = () => mk(512, 512, (x) => {
  x.fillStyle = "#7d2f3a"; x.fillRect(0, 0, 512, 512);
  x.strokeStyle = "#e9c46a"; x.lineWidth = 14; x.strokeRect(30, 30, 452, 452);
  x.strokeStyle = "#2a9d8f"; x.lineWidth = 8; x.strokeRect(60, 60, 392, 392);
  x.fillStyle = "#e9c46a"; x.beginPath(); x.moveTo(256, 120); x.lineTo(390, 256); x.lineTo(256, 392); x.lineTo(122, 256); x.closePath(); x.fill();
  x.fillStyle = "#264653"; x.beginPath(); x.moveTo(256, 170); x.lineTo(340, 256); x.lineTo(256, 342); x.lineTo(172, 256); x.closePath(); x.fill();
});
export const city = () => mk(1024, 512, (x) => {
  const g = x.createLinearGradient(0, 0, 0, 512); g.addColorStop(0, "#0b1030"); g.addColorStop(1, "#3a2a6a"); x.fillStyle = g; x.fillRect(0, 0, 1024, 512);
  x.fillStyle = "#fff6d8"; x.beginPath(); x.arc(780, 110, 46, 0, 7); x.fill();
  for (let i = 0; i < 120; i++) { x.fillStyle = `rgba(255,255,255,${rnd() * 0.8})`; x.fillRect(rnd() * 1024, rnd() * 250, 2, 2); }
  for (let i = 0; i < 26; i++) {
    const w = 40 + rnd() * 70, h = 120 + rnd() * 260, x0 = i * 40 - 20;
    x.fillStyle = `rgb(${20 + rnd() * 15},${18 + rnd() * 10},${45 + rnd() * 20})`; x.fillRect(x0, 512 - h, w, h);
    for (let yy = 512 - h + 10; yy < 500; yy += 16) for (let xx = x0 + 6; xx < x0 + w - 8; xx += 12) if (rnd() > 0.55) { x.fillStyle = rnd() > 0.5 ? "#ffd27a" : "#9fd3ff"; x.fillRect(xx, yy, 6, 8); }
  }
});
export const poster = (bg: string, fg: string, kind: number) => mk(256, 360, (x) => {
  x.fillStyle = bg; x.fillRect(0, 0, 256, 360);
  x.fillStyle = fg;
  if (kind === 0) { x.beginPath(); x.arc(128, 150, 80, 0, 7); x.fill(); x.fillRect(40, 270, 176, 26); x.fillRect(70, 310, 116, 16); }
  else if (kind === 1) { x.beginPath(); x.moveTo(128, 40); x.lineTo(220, 300); x.lineTo(36, 300); x.closePath(); x.fill(); }
  else { for (let i = 0; i < 6; i++) x.fillRect(30, 40 + i * 50, 196 - i * 20, 26); }
});
export const books = () => mk(512, 128, (x) => {
  let px = 0; const cols = ["#c0392b", "#2980b9", "#27ae60", "#f39c12", "#8e44ad", "#16a085", "#d35400", "#2c3e50"];
  while (px < 512) { const w = 22 + rnd() * 26; x.fillStyle = cols[Math.floor(rnd() * cols.length)]; const h = 90 + rnd() * 38; x.fillRect(px, 128 - h, w - 3, h); x.fillStyle = "rgba(255,255,255,0.5)"; x.fillRect(px + 4, 128 - h + 12, w - 11, 5); px += w; }
});
export const gaugeFace = () => mk(512, 512, (x) => {
  const gr = x.createRadialGradient(256, 230, 40, 256, 256, 260); gr.addColorStop(0, "#fffaf0"); gr.addColorStop(1, "#e4d6b4");
  x.fillStyle = gr; x.beginPath(); x.arc(256, 256, 250, 0, 7); x.fill();
  x.strokeStyle = "#d9242c"; x.lineWidth = 30; x.beginPath(); x.arc(256, 256, 205, -Math.PI / 2 + 0.87, -Math.PI / 2 + 2.27); x.stroke();
  x.strokeStyle = "#2a2116";
  for (let i = 0; i <= 40; i++) { const a = (-130 + i * 6.5) * Math.PI / 180; const big = i % 5 === 0; x.lineWidth = big ? 8 : 4; x.beginPath(); x.moveTo(256 + 232 * Math.sin(a), 256 - 232 * Math.cos(a)); x.lineTo(256 + (big ? 188 : 208) * Math.sin(a), 256 - (big ? 188 : 208) * Math.cos(a)); x.stroke(); }
  x.fillStyle = "#2a2116"; x.font = "bold 46px sans-serif"; x.textAlign = "center";
  [0, 25, 50, 75, 100].forEach((n, i) => { const a = (-130 + i * 65) * Math.PI / 180; x.fillText(String(n), 256 + 148 * Math.sin(a), 256 - 148 * Math.cos(a) + 16); });
  x.font = "bold 70px sans-serif"; x.fillText("G", 256, 390);
});

// Muscular torso skin: returns [colorMap, bumpMap]. u=0.5 is the front centre, v=0 bottom (waist), v=1 top (neck).
export const torsoMaps = (skin: string) => {
  const W = 1024, H = 512;
  const draw = (x: CanvasRenderingContext2D, bump: boolean) => {
    const line = bump ? "rgba(0,0,0,0.9)" : "rgba(120,60,40,0.55)";
    const hi = bump ? "rgba(255,255,255,0.55)" : "rgba(255,240,225,0.25)";
    x.fillStyle = bump ? "#808080" : skin; x.fillRect(0, 0, W, H);
    if (!bump) { // side shading
      const g = x.createLinearGradient(0, 0, W, 0);
      g.addColorStop(0, "rgba(90,40,30,0.35)"); g.addColorStop(0.32, "rgba(90,40,30,0)"); g.addColorStop(0.68, "rgba(90,40,30,0)"); g.addColorStop(1, "rgba(90,40,30,0.35)");
      x.fillStyle = g; x.fillRect(0, 0, W, H);
    }
    const cx = W / 2, Y = (v: number) => H * (1 - v);
    x.lineCap = "round"; x.filter = bump ? "blur(5px)" : "blur(2px)";
    // muscle highlights (soft blobs) – pecs + abs
    x.fillStyle = hi;
    [[-1], [1]].forEach(([s]) => { x.beginPath(); x.ellipse(cx + s * 62, Y(0.75), 58, 30, 0, 0, 7); x.fill(); });
    for (let r = 0; r < 3; r++) [-1, 1].forEach((s) => { x.beginPath(); x.ellipse(cx + s * 24, Y(0.54 - r * 0.12), 19, 20, 0, 0, 7); x.fill(); });
    x.strokeStyle = line; x.lineWidth = bump ? 9 : 5;
    // pec lower edges
    [-1, 1].forEach((s) => { x.beginPath(); x.moveTo(cx + s * 6, Y(0.7)); x.bezierCurveTo(cx + s * 50, Y(0.62), cx + s * 100, Y(0.64), cx + s * 125, Y(0.76)); x.stroke(); });
    // sternum + linea alba
    x.beginPath(); x.moveTo(cx, Y(0.84)); x.lineTo(cx, Y(0.18)); x.stroke();
    // ab rows
    x.lineWidth = bump ? 8 : 4;
    [0.6, 0.48, 0.36].forEach((v, i) => [-1, 1].forEach((s) => { x.beginPath(); x.moveTo(cx + s * 4, Y(v)); x.quadraticCurveTo(cx + s * 26, Y(v - 0.02), cx + s * (46 - i * 2), Y(v + 0.01)); x.stroke(); }));
    // outer ab edges + obliques (V-lines)
    [-1, 1].forEach((s) => {
      x.beginPath(); x.moveTo(cx + s * 50, Y(0.64)); x.bezierCurveTo(cx + s * 50, Y(0.45), cx + s * 46, Y(0.3), cx + s * 30, Y(0.18)); x.stroke();
      x.beginPath(); x.moveTo(cx + s * 95, Y(0.4)); x.quadraticCurveTo(cx + s * 70, Y(0.2), cx + s * 25, Y(0.03)); x.stroke();
      for (let k = 0; k < 3; k++) { x.beginPath(); x.moveTo(cx + s * (70 + k * 6), Y(0.62 - k * 0.07)); x.lineTo(cx + s * (92 + k * 6), Y(0.58 - k * 0.07)); x.stroke(); }
    });
    // navel
    x.fillStyle = line; x.beginPath(); x.ellipse(cx, Y(0.2), 5, 8, 0, 0, 7); x.fill();
    x.filter = "none";
  };
  const mkc = (bump: boolean) => { const c = document.createElement("canvas"); c.width = W; c.height = H; draw(c.getContext("2d")!, bump); return c; };
  const col = new THREE.CanvasTexture(mkc(false)); col.colorSpace = THREE.SRGBColorSpace;
  const bmp = new THREE.CanvasTexture(mkc(true));
  return [col, bmp] as const;
};
