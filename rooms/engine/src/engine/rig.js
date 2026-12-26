// 2D character rig drawn on canvas. One rig, any view angle (yaw), any character (see cast.js).
// Units: feet at (0,0), y goes up as negative numbers. A default kid is about 1000 units tall.
export const INK = '#35131f';
const {sin, cos, PI, max, min, abs, hypot, atan2, sqrt} = Math;
export const clamp = (v, a = 0, b = 1) => max(a, min(b, v));
export const lerp = (a, b, k) => a + (b - a) * k;
const wrap = a => { while (a > PI) a -= 2 * PI; while (a < -PI) a += 2 * PI; return a; };
const D = PI / 180;

export function shade(hex, k) { // k<0 darker, k>0 lighter
  const n = parseInt(hex.slice(1), 16), c = [n >> 16, (n >> 8) & 255, n & 255];
  const t = k < 0 ? [c[0] * .55 + 10, c[1] * .36 + 4, c[2] * .4 + 14] : [255, 255, 255], a = min(1, abs(k) * (k < 0 ? 1.25 : 1));
  return '#' + c.map((v, i) => Math.round(clamp(lerp(v, t[i], a), 0, 255)).toString(16).padStart(2, '0')).join('');
}
const mix = (a, b, k) => { const f = h => { const n = parseInt(h.slice(1), 16); return [n >> 16, (n >> 8) & 255, n & 255]; }, A = f(a), B = f(b); return '#' + A.map((v, i) => Math.round(lerp(v, B[i], k)).toString(16).padStart(2, '0')).join(''); };
const alpha = (hex, a) => hex + Math.round(clamp(a) * 255).toString(16).padStart(2, '0');

function outline(c, w) { c.lineWidth = w; c.strokeStyle = c._ink || INK; c.lineJoin = c.lineCap = 'round'; c.stroke(); }
function ik(ax, ay, bx, by, l1, l2, dir) {
  let dx = bx - ax, dy = by - ay, d = hypot(dx, dy) || 1e-3;
  const m = (l1 + l2) * 0.998;
  if (d > m) { bx = ax + dx / d * m; by = ay + dy / d * m; d = m; dx = bx - ax; dy = by - ay; }
  const a = clamp((l1 * l1 + d * d - l2 * l2) / (2 * l1 * d), -1, 1), h = l1 * sqrt(1 - a * a) * dir;
  return {ex: ax + dx / d * l1 * a - dy / d * h, ey: ay + dy / d * l1 * a + dx / d * h, bx, by};
}
// soft tube: ink, flat colour, soft shadow on the far side, one crisp light streak, one broad dark streak that stop short of the ends
function along(pts, a, b, off) { // sub-path between fractions a..b, shifted sideways
  const P = []; if (pts.length === 3) { const [A, B, C] = pts; for (let i = 0; i <= 28; i++) { const t = i / 28, u = 1 - t; const q = t < .36 ? [lerp(A[0], B[0], t / .5), lerp(A[1], B[1], t / .5)] : t > .64 ? [lerp(B[0], C[0], (t - .5) / .5), lerp(B[1], C[1], (t - .5) / .5)] : (() => { const k = (t - .36) / .28, p = [lerp(A[0], B[0], .72), lerp(A[1], B[1], .72)], n = [lerp(B[0], C[0], .28), lerp(B[1], C[1], .28)]; return [(1 - k) ** 2 * p[0] + 2 * k * (1 - k) * B[0] + k * k * n[0], (1 - k) ** 2 * p[1] + 2 * k * (1 - k) * B[1] + k * k * n[1]]; })(); P.push(q); } } else for (let i = 0; i <= 10; i++) P.push([lerp(pts[0][0], pts[1][0], i / 10), lerp(pts[0][1], pts[1][1], i / 10)]);
  const n = P.length - 1, O = []; for (let i = Math.round(a * n); i <= Math.round(b * n); i++) { const p = P[max(0, i - 1)], q = P[min(n, i + 1)], l = hypot(q[0] - p[0], q[1] - p[1]) || 1; O.push([P[i][0] - (q[1] - p[1]) / l * off, P[i][1] + (q[0] - p[0]) / l * off]); } return O; }
const poly = (c, P) => { c.beginPath(); P.forEach((p, i) => i ? c.lineTo(...p) : c.moveTo(...p)); };
export function soft(c, px) { const m = c.getTransform(), k = hypot(m.a, m.b) * px; c.filter = k > .4 ? `blur(${k.toFixed(2)}px)` : 'none'; }
function tube(c, pts, w, col, lw, cap = 'round', streak = 1, side = 1) {
  const path = () => poly(c, along(pts, 0, 1, 0)); c.lineJoin = 'round'; c.lineCap = cap;
  path(); c.lineWidth = w + lw * 2; c.strokeStyle = c._ink || INK; c.stroke();
  path(); c.lineWidth = w; c.strokeStyle = col; c.stroke(); if (!streak) return;
  c.lineCap = 'butt';
  for (const [off, wd, k, a] of [[.44, .12, -.6, .22], [.4, .2, -.6, .16], [.36, .28, -.6, .12], [.31, .38, -.6, .09], [.25, .5, -.6, .07], [-.43, .14, .4, .14], [-.38, .24, .4, .1]]) { poly(c, along(pts, .03, .97, w * off * side)); c.lineWidth = w * wd; const z = pts[pts.length - 1], G = c.createLinearGradient(pts[0][0], pts[0][1], z[0] + .01, z[1]), h = shade(col, k); G.addColorStop(0, alpha(h, 0)); G.addColorStop(.3, alpha(h, a * streak)); G.addColorStop(1, alpha(h, a * streak)); c.strokeStyle = G; c.stroke(); }
  c.lineCap = 'round'; poly(c, along(pts, .1, .9, w * .1 * side)); c.lineWidth = w * .27; c.strokeStyle = alpha(shade(col, -.5), .5 * streak); c.stroke();
  poly(c, along(pts, .13, .8, -w * .2 * side)); c.lineWidth = w * .13; c.strokeStyle = alpha(shade(col, .5), .5 * streak); c.stroke();
}

/* ---------------- HANDS: chunky, 3 fingers + thumb. Local space: wrist at 0,0, fingers go to +x ---------------- */
const HAND = { // fingers: [baseX, baseY, angleDeg, length], t = thumb. Drawn fingers -> palm ball -> thumb
  relax: {f: [[26, -17, 10, 40], [32, 2, 3, 46], [27, 20, -5, 38]], t: [2, -29, -2, 36]},
  open: {f: [[24, -22, -26, 50], [34, 0, -2, 58], [26, 21, 20, 50]], t: [2, -27, -80, 38]},
  spread: {f: [[22, -24, -40, 50], [35, -2, -4, 58], [26, 20, 28, 50]], t: [2, 28, 82, 38]},
  fist: {f: [[46, -23, 176, 32], [50, 0, 180, 34], [45, 22, 184, 30]], t: [10, -27, 40, 34], fist: true},
  point: {f: [[38, -18, -2, 62], [48, 6, 180, 28], [42, 26, 180, 24]], t: [8, -22, 34, 32], fist: true},
  up: {f: [[26, -21, -8, 44], [33, 0, 0, 48], [26, 20, 8, 44]], t: [0, -29, -46, 34]},
  thumb: {f: [[44, -15, 178, 28], [48, 7, 180, 30], [42, 27, 182, 26]], t: [10, -25, -86, 44], fist: true},
};
export function drawHand(c, shape, skin, lw, {flip = 1, item = null, dark = null, rot = 0} = {}) {
  const h = HAND[shape] || HAND.relax, sh = dark || '#ddd0ee', L = max(lw * .8, 3.6);
  c.save(); c.scale(1, flip);
  const finger = ([x, y, a, l], w) => { const ex = x + cos(a * D) * l, ey = y + sin(a * D) * l, p = () => { c.beginPath(); c.moveTo(x, y); c.lineTo(ex, ey); }; c.lineCap = 'round';
    p(); c.lineWidth = w + L * 2; c.strokeStyle = INK; c.stroke(); const g = c.createLinearGradient(x, y, ex + .01, ey); g.addColorStop(0, sh); g.addColorStop(.5, skin); g.addColorStop(1, skin); p(); c.lineWidth = w; c.strokeStyle = g; c.stroke();
    const n = [-sin(a * D) * w * .22, cos(a * D) * w * .22]; c.beginPath(); c.moveTo(x + (ex - x) * .15 + n[0], y + (ey - y) * .15 + n[1]); c.lineTo(x + (ex - x) * .9 + n[0], y + (ey - y) * .9 + n[1]); c.lineWidth = w * .3; c.strokeStyle = alpha(sh, .55); c.stroke(); };
  const palm = (r = 29) => { c.beginPath(); c.arc(13, 0, r, 0, 7); outline(c, L * 2); const g = c.createRadialGradient(20, -9, 3, 13, 0, r * 1.1); g.addColorStop(0, skin); g.addColorStop(.55, skin); g.addColorStop(1, sh); c.fillStyle = g; c.fill(); };
  if (h.fist) { palm(31); if (item) item(c, {rot, flip}); [2, 1, 0].forEach(i => finger(h.f[i], 23)); finger(h.t, 23); }
  else { if (item) item(c, {rot, flip}); h.f.forEach(f => finger(f, 24)); palm(); finger(h.t, 23); }
  c.restore();
}

/* ---------------- HEAD ---------------- */
let ARCH = 0; // set per character in drawHead
const hf = (x, y) => { if (!ARCH || y <= 0) return 1; const l = hypot(x, y) || 1, n = 2 + ARCH; return 1 / (abs(x / l) ** n + abs(y / l) ** n) ** (1 / n); };
const skull = (c, R) => { c.beginPath(); for (let i = 0; i <= 120; i++) { const a = i / 120 * 2 * PI, f = hf(cos(a), sin(a)) * R; c.lineTo(cos(a) * f, sin(a) * f); } c.closePath(); };
function onHead(R, az, lat, pitch) { const q = onHead0(R, az, lat, pitch), k = 1 + (hf(q.x, q.y) - 1) * min(1, (hypot(q.x, q.y) / R) ** 2); q.x *= k; q.y *= k; return q; }
function onHead0(R, az, lat, pitch) { // sphere point -> screen
  const x = sin(az) * cos(lat), y0 = sin(lat), z0 = cos(az) * cos(lat);
  return {x: R * x, y: -R * (y0 * cos(pitch) + z0 * sin(pitch)), z: z0 * cos(pitch) - y0 * sin(pitch)};
}
const keyed = (tbl, a) => { a = abs(a) / D; for (let i = 1; i < tbl.length; i++) if (a <= tbl[i][0]) { const [x0, y0] = tbl[i - 1], [x1, y1] = tbl[i], k = (a - x0) / (x1 - x0); return lerp(y0, y1, k * k * (3 - 2 * k)); } return tbl[tbl.length - 1][1]; };
const LINES = { // hairline latitude (radians) by angle from the face
  tousled: a => keyed([[0, .76], [48, .66], [72, .18], [88, -.12], [104, .02], [135, -.42], [180, -.5]], a) + (abs(a) < 62 * D ? .15 * (((a / D + 400) % 27) / 27 - .5) : .07 * (((a / D + 400) % 24) / 24 - .5)),
  crop: a => keyed([[0, .72], [55, .62], [78, .2], [92, .1], [135, -.22], [180, -.3]], a),
  swoop: a => keyed([[0, .62], [50, .55], [70, .12], [90, -.1], [135, -.42], [180, -.5]], a) + (abs(a) < 55 * D ? -.16 * sin(a * 1.6) : 0),
  topknot: a => keyed([[0, .78], [30, .62], [62, .3], [84, -.05], [140, -.4], [180, -.48]], a),
  bald: a => keyed([[0, 1.5], [62, 1.35], [84, .28], [98, -.06], [140, -.3], [180, -.36]], a),
  bob: a => keyed([[0, .56], [38, .5], [58, .12], [72, -.42], [100, -.62], [180, -.7]], a) + (a > 0 ? .07 : -.04) * (abs(a) < 45 * D),
  curls: a => keyed([[0, .56], [46, .5], [66, .12], [84, -.3], [180, -.5]], a) + .07 * abs(sin(a * 7)),
  pigtails: a => keyed([[0, .62], [40, .56], [64, .2], [88, -.02], [140, -.3], [180, -.36]], a),
  buns: a => keyed([[0, .5], [46, .46], [70, .1], [90, -.02], [140, -.28], [180, -.32]], a) + (abs(a) < 50 * D ? .05 * sin(a * 9) : 0),
  cap: a => keyed([[0, .78], [60, .66], [100, .3], [180, .08]], a),
};
function capShape(c, R, yaw, pitch, line, puff, bumps, lw, col, strands) {
  const pts = []; for (let i = 0; i <= 90; i++) { const l = -PI / 2 + PI * i / 90, a = wrap(l - yaw); pts.push(onHead(R, l, line(a), pitch)); }
  const s = pts[0], e = pts[90], a0 = atan2(e.y, e.x); let a1 = atan2(s.y, s.x); while (a1 > a0) a1 -= 2 * PI;
  const path = () => { c.beginPath(); c.moveTo(s.x, s.y); for (const p of pts) c.lineTo(p.x, p.y);
    const N = 100; for (let i = 0; i <= N; i++) { const k = i / N, an = lerp(a0, a1, k), rise = min(1, min(k, 1 - k) * 9); const r = hf(cos(an), sin(an)) * R * (1 + rise * (puff + bumps * abs(sin(an * 4 + yaw * 2)))); c.lineTo(cos(an) * r, sin(an) * r); } c.closePath(); };
  path(); outline(c, lw * 2); const g = c.createLinearGradient(-R, -R, R * .7, R * .5); g.addColorStop(0, shade(col, -.24)); g.addColorStop(.45, col); g.addColorStop(1, shade(col, .1)); c.fillStyle = g; c.fill();
  if (strands) { c.save(); path(); c.clip(); for (let i = -7; i < 8; i++) { const a = i * 24 * D + yaw, p = onHead(R * 1.03, a, .35, pitch), q = onHead(R * 1.05, a, 1.15, pitch); if (cos(a) < .12) continue;
    c.beginPath(); c.moveTo(q.x, q.y); c.quadraticCurveTo((p.x + q.x) / 2 + (p.x) * .12, (p.y + q.y) / 2, p.x, p.y); c.lineWidth = lw * (i % 2 ? .55 : .9); c.strokeStyle = i % 2 ? alpha(shade(col, .45), .55) : alpha(shade(col, -.5), .5); c.stroke(); } c.restore(); }
}
function lock(c, R, p, ang, len, w, col, lw) { // one tapering hair lock
  c.save(); c.translate(p.x, p.y); c.rotate(ang); c.beginPath(); c.moveTo(-w, 6); c.quadraticCurveTo(-w * .7, -len * .6, w * .7, -len); c.quadraticCurveTo(w * .75, -len * .4, w, 6); c.quadraticCurveTo(0, w * .9, -w, 6); outline(c, lw * 2); c.fillStyle = col; c.fill(); c.restore();
}
function drawHead(c, ch, p) { ARCH = ch.arch || 0; c.save(); c.scale(ch.headW || 1, ch.headHt || 1); drawHead1(c, ch, p); c.restore(); }
function drawHead1(c, ch, p) {
  const R = ch.headR, lw = ch.lw, skin = ch.skin, yaw = wrap(p.yaw + (p.headYaw || 0)), pit = p.headPitch || 0, at = (az, lat, k = 1) => onHead(R * k, az + yaw, lat, pit);
  const hairCol = ch.hairCol, back = (az) => cos(az + yaw) < 0;
  // things behind the head
  const bun = (az, lat, r) => { const q = at(az, lat, 1.12); c.beginPath(); c.arc(q.x, q.y, R * r, 0, 7); outline(c, lw * 2); c.fillStyle = hairCol; c.fill();
    c.beginPath(); for (let i = 0; i < 26; i++) { const a = i * .42, rr = R * r * (1 - i / 28) * .82; c.lineTo(q.x + cos(a) * rr, q.y + sin(a) * rr); } c.lineWidth = lw * .7; c.strokeStyle = alpha(shade(hairCol, -.5), .6); c.stroke(); };
  if (ch.hair === 'buns') for (const s of [-1, 1]) if (at(s * 62 * D, .75).z < .25) bun(s * 62 * D, .75, .33);
  const ear = s => { const q = at(s * 92 * D, -.06, 1.0); if (q.z < -.75) return; const x = q.x * 1.03, near = q.z > .12, w = R * (near ? .13 + .03 * q.z : .15);
    c.beginPath(); c.ellipse(x, q.y + R * .02, w, R * .19, 0, 0, 7); outline(c, lw * 2); c.fillStyle = mix(skin, ch.skinShade, .55); c.fill();
    c.beginPath(); c.arc(x + (near ? 0 : Math.sign(x) * w * .1), q.y + R * .02, w * .5, -2, 1.6); c.lineWidth = lw * .7; c.strokeStyle = alpha(INK, .6); c.stroke(); };
  const earList = [-1, 1]; if (ch.ears !== false) earList.forEach(s => { if (at(s * 92 * D, 0).z <= .12) ear(s); });
  if (ch.hair === 'pigtails') for (const s of [-1, 1]) { const q = at(s * 84 * D, .1, 1.05); if (q.z > .3) continue; c.save(); c.translate(q.x, q.y); c.scale(Math.sign(q.x || s), 1); c.beginPath(); c.moveTo(0, -R * .1); c.bezierCurveTo(R * .6, -R * .3, R * .62, R * .5, R * .2, R * .72); c.bezierCurveTo(R * .24, R * .4, R * .02, R * .3, 0, R * .1); c.closePath(); outline(c, lw * 2); c.fillStyle = hairCol; c.fill(); c.beginPath(); c.arc(R * .04, 0, R * .1, 0, 7); outline(c, lw * 2); c.fillStyle = ch.bow || '#ffce3a'; c.fill(); c.restore(); }
  // skull
  skull(c, R); outline(c, lw * 2); c.fillStyle = skin; c.fill();
  c.save(); skull(c, R); c.clip();
  c.beginPath(); c.rect(-R * 1.2, -R * 1.2, R * 2.4, R * 2.4); c.moveTo(R * 1.2, R * .05); c.arc(R * .19, R * .05, R * 1.01, 0, PI * 2, true); c.closePath(); c.fillStyle = alpha(ch.skinShade, .85); c.fill('evenodd');
  let g = c.createRadialGradient(R * .16, -R * .3, R * .62, R * .02, -R * .06, R * 1.12); g.addColorStop(0, alpha(ch.skinShade, 0)); g.addColorStop(.55, alpha(ch.skinShade, .16)); g.addColorStop(1, alpha(shade(ch.skinShade, -.16), .8)); c.fillStyle = g; c.fillRect(-R, -R, 2 * R, 2 * R);
  if (p.red) { g = c.createLinearGradient(0, -R, 0, R); g.addColorStop(0, alpha('#ff5a3c', .75 * p.red)); g.addColorStop(1, alpha('#ff8a6a', .35 * p.red)); c.fillStyle = g; c.fillRect(-R, -R, 2 * R, 2 * R); }
  for (const s of [-1, 1]) { const q = at(s * 33 * D, -.27); if (q.z > .1) { g = c.createRadialGradient(q.x, q.y, 1, q.x, q.y, R * .22); g.addColorStop(0, alpha(ch.blush, (ch.blushA ?? .1) + .5 * (p.blush || 0))); g.addColorStop(1, alpha(ch.blush, 0)); c.fillStyle = g; c.fillRect(-R, -R, 2 * R, 2 * R); } }
  if (ch.freckles) for (const s of [-1, 1]) for (const [a, b] of [[27, -.2], [34, -.28], [41, -.2]]) { const q = at(s * a * D, b); if (q.z > .15) { c.beginPath(); c.ellipse(q.x, q.y, R * .022 * q.z, R * .022, 0, 0, 7); c.fillStyle = alpha('#b5603a', .75); c.fill(); } }
  c.restore();
  // beard
  if (ch.beard) { const lo = -1.12, top = a => keyed([[0, -.42], [20, -.37], [50, -.44], [80, .0], [96, .12]], a), a = [], b = [], ext = ch.beard === 'long' ? 1.24 : 1.05;
    for (let i = -96; i <= 96; i += 4) { const z = cos(i * D + yaw); if (z < 0) continue; a.push(at(i * D, top(i * D))); const q = at(i * D, lo * (1 - .5 * (abs(i) / 96) ** 3)); const k = hypot(q.x, q.y); b.push({x: q.x, y: q.y * (R * ext / max(k, R * .72)) + (i % 8 ? R * .035 : 0)}); }
    if (a.length > 3) { c.beginPath(); a.forEach((q, i) => i ? c.lineTo(q.x, q.y) : c.moveTo(q.x, q.y)); b.reverse().forEach(q => c.lineTo(q.x, q.y)); c.closePath(); outline(c, lw * 2); g = c.createLinearGradient(-R, 0, R, R); g.addColorStop(0, shade(ch.beardCol, -.16)); g.addColorStop(.6, ch.beardCol); c.fillStyle = g; c.fill(); } }
  // bald heads cheat the profile like the genre does: the face stays readable instead of sliding onto the rim
  const ay = abs(yaw), fy = Math.sign(yaw || 1) * (ay <= PI / 2 ? .98 * sin(ay) : .98 + (ay - PI / 2) * (PI - .98) / (PI / 2)); if (ch.hair) drawFace(c, ch, p, at, R, lw); else { c.save(); c.beginPath(); c.arc(0, 0, R - lw * .4, 0, 7); c.clip(); drawFace(c, ch, p, (az, lat, k = 1) => onHead(R * k, az + fy, lat, pit), R, lw); c.restore(); }
  // hair / hat
  if (LINES[ch.hair]) capShape(c, R, yaw, pit, LINES[ch.hair], ch.hair === 'bald' ? .02 : ch.hair === 'tousled' ? .07 : .045, ch.hair === 'tousled' ? .035 : ch.hair === 'curls' ? .11 : 0, lw, hairCol, !['crop', 'curls'].includes(ch.hair));
  if (ch.hair === 'tousled') { [[-24, 1.28, -.75, .44], [22, 1.3, .1, .56], [70, 1.2, .8, .38]].forEach(([az, la, an, l]) => { const q = at(az * D, la, 1.0); lock(c, R, {x: q.x, y: q.y + R * .02}, an * cos(yaw) + .12, R * l, R * .13, shade(hairCol, .06), lw); }); 
    const q0 = at(0, 1.35, .97); c.beginPath(); c.ellipse(q0.x, q0.y + R * .07, R * .34, R * .11, 0, 0, 7); c.fillStyle = hairCol; c.fill(); }
  const worm = (P, w0, w1, col) => { const N = 60, pt = t => { const u = t * (P.length - 1), i = min(P.length - 2, u | 0), f = u - i, a = P[max(0, i - 1)], b = P[i], d = P[i + 1], e = P[min(P.length - 1, i + 2)]; return [0, 1].map(k => .5 * (2 * b[k] + (d[k] - a[k]) * f + (2 * a[k] - 5 * b[k] + 4 * d[k] - e[k]) * f * f + (3 * b[k] - a[k] - 3 * d[k] + e[k]) * f ** 3)); };
    const dots = (g, cl, o = 0) => { c.fillStyle = cl; for (let i = 0; i <= N * 3; i++) { const t = i / N / 3, [x, y] = pt(t); c.beginPath(); c.arc(x + o, y, max(1, lerp(w0, w1, t) * g[0] + g[1]), 0, 7); c.fill(); } }; dots([1, lw], INK); dots([1, 0], shade(col, -.2)); dots([.72, 0], col, R * .02); return dots; };
  if (ch.hair === 'swoop') { const q = at(0, 1.25, .92), d = .75 * cos(yaw) + .6 * sin(yaw), P = [[0, .1], [-.16, -.28], [.02, -.62], [.4, -.72], [.62, -.48], [.5, -.26], [.32, -.36]].map(([x, y]) => [q.x + x * R * (abs(d) < .3 ? .3 * (d < 0 ? -1 : 1) : d) * 1.25, q.y + y * R]); worm(P, R * .3, R * .09, hairCol)([.24, 0], ch.streak || '#fff3dc', -R * .03); }
  if (ch.hair === 'topknot') { const q = at(0, 1.45, 1.0); const key = () => { c.save(); c.translate(q.x, q.y - R * .3); c.rotate(-.5); c.beginPath(); c.moveTo(-R * .72, 0); c.lineTo(R * .62, 0); c.lineCap = 'round'; c.lineWidth = R * .1 + lw * 2; c.strokeStyle = INK; c.stroke(); c.beginPath(); c.arc(R * .78, 0, R * .17, 0, 7); c.stroke(); c.beginPath(); c.moveTo(-R * .66, 0); c.lineTo(-R * .66, R * .2); c.moveTo(-R * .46, 0); c.lineTo(-R * .46, R * .16); c.stroke(); c.lineWidth = R * .1; c.strokeStyle = '#f0b53a'; c.beginPath(); c.moveTo(-R * .72, 0); c.lineTo(R * .62, 0); c.moveTo(-R * .66, 0); c.lineTo(-R * .66, R * .2); c.moveTo(-R * .46, 0); c.lineTo(-R * .46, R * .16); c.stroke(); c.beginPath(); c.arc(R * .78, 0, R * .17, 0, 7); c.stroke(); c.restore(); };
    if (!ch.noKey) key(); c.beginPath(); c.ellipse(q.x, q.y - R * .28, R * .4, R * .36, 0, 0, 7); outline(c, lw * 2); c.fillStyle = hairCol; c.fill(); for (const [o, cl, w] of [[-.16, ch.streak || '#fff3dc', .1], [.06, shade(hairCol, .3), .035], [.2, shade(hairCol, -.4), .035]]) { c.beginPath(); c.moveTo(q.x + o * R * 1.2, q.y + R * .02); c.quadraticCurveTo(q.x + o * R * 2, q.y - R * .3, q.x + o * R * .7, q.y - R * .58); c.lineCap = 'round'; c.lineWidth = R * w; c.strokeStyle = cl; c.stroke(); } }
  if (ch.hair === 'mohawk') { const o = [...Array(8)].map((_, i) => .7 + i * .29).map((la, i) => ({q: at(0, la, .97), i})).sort((a, b) => a.q.z - b.q.z); for (const {q, i} of o) lock(c, R, q, atan2(q.x, -q.y - R * .25) , R * (.4 + .16 * sin(i * .45)), R * .2, shade(hairCol, i % 2 ? -.12 : .04), lw); }
  if (ch.hair === 'buns') for (const s of [-1, 1]) if (at(s * 62 * D, .75).z >= .25) bun(s * 62 * D, .75, .33);
  if (ch.ears !== false) earList.forEach(s => { if (at(s * 92 * D, 0).z > .12) ear(s); });
  if (ch.hat) drawHat(c, ch, at, R, lw, yaw, pit);
}
function drawHat(c, ch, at, R, lw, yaw, pit) {
  const col = ch.hatCol, T = ch.hat, fill = cl => { outline(c, lw * 2); c.fillStyle = cl; c.fill(); };
  const curl = (x, y, r, cl = '#8f86a8') => { c.beginPath(); for (let i = 0; i < 16; i++) { const a = i * .5, q = r * (1 - i / 18); c.lineTo(x + cos(a) * q, y + sin(a) * q); } c.lineWidth = lw * .6; c.strokeStyle = cl; c.stroke(); };
  if (T === 'chef') { const y = -R * .98, w = R * .66; for (const [x, yy, r] of [[-.52, -1.62, .36], [.52, -1.62, .36], [-.2, -1.86, .42], [.26, -1.84, .4], [0, -1.5, .46]]) { c.beginPath(); c.arc(x * R, yy * R, r * R, 0, 7); outline(c, lw * 2); } for (const [x, yy, r] of [[-.52, -1.62, .36], [.52, -1.62, .36], [-.2, -1.86, .42], [.26, -1.84, .4], [0, -1.5, .46]]) { c.beginPath(); c.arc(x * R, yy * R, r * R, 0, 7); const g = c.createRadialGradient(x * R + r * R * .2, yy * R - r * R * .3, 2, x * R, yy * R, r * R * 1.1); g.addColorStop(0, '#fff'); g.addColorStop(.6, '#fffaf2'); g.addColorStop(1, '#e6d9ee'); c.fillStyle = g; c.fill(); } c.beginPath(); c.moveTo(-w, y - R * .42); c.lineTo(-w * 1.02, y + R * .22); c.quadraticCurveTo(0, y + R * .42, w * 1.02, y + R * .22); c.lineTo(w, y - R * .42); c.quadraticCurveTo(0, y - R * .3, -w, y - R * .42); c.closePath(); fill('#fff6ea'); for (const k of [-.55, -.18, .2, .56]) { c.beginPath(); c.moveTo(k * w, y - R * .3); c.lineTo(k * w, y + R * .18); c.lineWidth = lw * .5; c.strokeStyle = '#c9b9da'; c.stroke(); } return; }
  if (T === 'roof') { capShape(c, R, yaw, pit, a => keyed([[0, .5], [48, .42], [66, -.2], [84, -.8], [180, -.95]], a), .1, 0, lw, ch.hoodCol, false);
    const e = .5 + .5 * abs(cos(yaw)), W = R * lerp(1.12, 1.3, e), y0 = -R * .52, y1 = -R * 1.72, tp = R * lerp(.62, .1, abs(cos(yaw)) ** 2); const ch0 = R * .5 * cos(yaw) - R * .1 * sin(yaw);
    c.beginPath(); c.rect(ch0 - R * .13, -R * 1.85, R * .26, R * .6); fill('#f3dfc0'); c.beginPath(); c.roundRect(ch0 - R * .18, -R * 1.92, R * .36, R * .13, 5); fill(shade(col, -.25));
    const path = () => { c.beginPath(); c.moveTo(-W, y0); c.lineTo(-tp, y1); c.lineTo(tp, y1); c.lineTo(W, y0); c.quadraticCurveTo(0, y0 - R * .12, -W, y0); c.closePath(); }; path(); fill(col); c.save(); path(); c.clip();
    for (let r2 = 0; r2 < 5; r2++) for (let i = -6; i < 7; i++) { const x = (i + (r2 % 2) / 2) * R * .27, y = y1 + r2 * R * .24; c.beginPath(); c.arc(x, y, R * .135, 0, PI); c.lineWidth = lw * .8; c.strokeStyle = alpha(shade(col, -.7), .75); c.stroke(); } c.restore(); path(); outline(c, lw); return; }
  if (T === 'nightcap') { capShape(c, R, yaw, pit, LINES.cap, .06, 0, lw, col, false); const d = cos(yaw) >= 0 ? 1 : -1, q = at(0, 1.3, .8); const P = [[-.86, .02], [-.5, -.75], [.1, -1.0], [.75, -.72], [1.12, -.05], [1.2, .3], [.98, .12], [.62, -.18], [.86, .06]].slice(0, 6); c.beginPath(); c.moveTo(q.x - d * R * .8, q.y + R * .36); c.bezierCurveTo(q.x - d * R * .5, q.y - R * .75, q.x + d * R * .7, q.y - R * .8, q.x + d * R * 1.32, q.y + R * .5); c.bezierCurveTo(q.x + d * R * 1.0, q.y + R * .05, q.x + d * R * .85, q.y + R * .1, q.x + d * R * .82, q.y + R * .4); c.closePath(); fill(col); c.save(); c.clip(); for (let i = -3; i < 5; i++) { c.beginPath(); c.moveTo(q.x + d * i * R * .38, q.y - R); c.lineTo(q.x + d * (i * .38 + .25) * R, q.y + R); c.lineWidth = R * .11; c.strokeStyle = ch.hatTrim; c.stroke(); } c.restore();
    c.beginPath(); for (let i = -90; i <= 90; i += 6) { const u = onHead(R * 1.04, i * D, .66, pit); c.lineTo(u.x, u.y); } c.lineCap = 'butt'; c.lineWidth = R * .2 + lw * 2; c.strokeStyle = INK; c.stroke(); c.lineWidth = R * .2; c.strokeStyle = ch.hatTrim; c.stroke(); c.beginPath(); c.arc(q.x + d * R * 1.32, q.y + R * .56, R * .17, 0, 7); fill(ch.hatTrim); return; }
  if (T === 'captain') { capShape(c, R, yaw, pit, a => .7, .16, 0, lw, '#ffffff', false); c.beginPath(); for (let i = -90; i <= 90; i += 6) { const q = onHead(R * 1.04, i * D, .72, pit); c.lineTo(q.x, q.y); } c.lineCap = 'butt'; c.lineWidth = R * .22 + lw * 2; c.strokeStyle = INK; c.stroke(); c.lineWidth = R * .22; c.strokeStyle = '#26356e'; c.stroke(); c.beginPath(); let n = 0; for (let i = -56; i <= 56; i += 4) { const q = onHead(R * 1.05, i * D + yaw, .62, pit); if (q.z < 0) continue; n++ ? c.lineTo(q.x, q.y) : c.moveTo(q.x, q.y); } for (let i = 56; i >= -56; i -= 4) { const q = onHead(R * (1.05 + .3 * cos(i / 56 * PI / 2)), i * D + yaw, .5, pit); if (onHead(R, i * D + yaw, .62, pit).z < 0) continue; c.lineTo(q.x, q.y); } if (n > 2) { c.closePath(); fill('#1a2350'); } const q = at(0, .84, 1.1); if (q.z > .1) { c.beginPath(); c.arc(q.x, q.y, R * .13, 0, 7); fill('#ffc94a'); c.beginPath(); c.moveTo(q.x, q.y - R * .07); c.lineTo(q.x, q.y + R * .06); c.moveTo(q.x - R * .06, q.y + R * .01); c.quadraticCurveTo(q.x, q.y + R * .1, q.x + R * .06, q.y + R * .01); c.lineWidth = lw * .7; c.strokeStyle = INK; c.stroke(); } return; }
  if (T === 'astro') { const r = R * 1.34; c.beginPath(); c.arc(0, -R * .04, r, 0, 7); c.lineWidth = R * .13 + lw * 2; c.strokeStyle = INK; c.stroke(); c.lineWidth = R * .13; c.strokeStyle = '#f3f0fa'; c.stroke(); const g = c.createLinearGradient(-r, -r, r, r); g.addColorStop(0, 'rgba(200,235,255,.5)'); g.addColorStop(.45, 'rgba(170,215,255,.12)'); g.addColorStop(1, 'rgba(120,150,230,.3)'); c.beginPath(); c.arc(0, -R * .04, r - R * .06, 0, 7); c.fillStyle = g; c.fill(); c.beginPath(); c.arc(0, -R * .04, r * .8, -2.7, -1.9); c.lineWidth = R * .1; c.lineCap = 'round'; c.strokeStyle = 'rgba(255,255,255,.85)'; c.stroke(); return; }
  if (T === 'goat') { for (const s of [-1, 1]) { const e = at(s * 88 * D, .18, 1.0); if (e.z > -.6) { c.save(); c.translate(e.x, e.y); c.rotate(s * (cos(yaw) < 0 ? -1 : 1) * .35); c.beginPath(); c.ellipse(Math.sign(e.x || s) * R * .26, R * .06, R * .36, R * .15, 0, 0, 7); fill('#e9dcd0'); c.beginPath(); c.ellipse(Math.sign(e.x || s) * R * .27, R * .07, R * .2, R * .07, 0, 0, 7); c.fillStyle = '#f7a9b2'; c.fill(); c.restore(); } } for (const s of [-1, 1]) { const q = at(s * 30 * D, 1.02, .98), k = ch.horn || .5; c.save(); c.translate(q.x, q.y); c.rotate(sin(yaw) * -.35 + s * .18 * cos(yaw)); c.beginPath(); c.moveTo(-R * .12, R * .06); c.quadraticCurveTo(-R * .16, -R * k, -sin(yaw) * R * .3 * k - R * .02, -R * k * 1.45); c.quadraticCurveTo(R * .14, -R * k * .7, R * .12, R * .06); c.closePath(); fill('#c79a63'); c.lineWidth = lw * .6; c.strokeStyle = '#8a5f34'; for (const u of [.3, .6, .9]) { c.beginPath(); c.moveTo(-R * .1, -R * k * u); c.lineTo(R * .1, -R * k * u - R * .03); c.stroke(); } c.restore(); } const t = at(0, 1.2, 1.02); c.beginPath(); for (const [x, y, r] of [[-.16, 0, .14], [.14, .02, .14], [0, -.09, .16]]) { c.moveTo(t.x + x * R + r * R, t.y + y * R); c.arc(t.x + x * R, t.y + y * R, r * R, 0, 7); } outline(c, lw * 2); c.fillStyle = ch.wool || '#fff8ee'; c.fill(); return; }
  if (T === 'wig') { const L = a => keyed([[0, .72], [50, .6], [66, .1], [84, -.62], [180, -.7]], a); capShape(c, R, yaw, pit, L, .13, .05, lw, '#efe9f6', false); for (let la = 1.25; la > -.7; la -= .36) for (let az = -180; az < 180; az += 26) { const q = at(az * D, la, 1.06); if (q.z > .18 && la > L(az * D) + .12) curl(q.x, q.y, R * .1); } for (const s of [-1, 1]) for (const la of [-.02, -.36, -.7]) { const q = at(s * 80 * D, la, 1.12); if (q.z < -.1) continue; c.beginPath(); c.ellipse(q.x, q.y, R * .2, R * .15, 0, 0, 7); fill('#f7f3fb'); curl(q.x, q.y, R * .1); } return; }
  if (T === 'phones') { c.beginPath(); for (let i = 0; i <= 40; i++) { const q = at(90 * D, i / 40 * PI, 1.09); c.lineTo(q.x || 0, q.y); } c.lineCap = 'round'; c.lineWidth = R * .13 + lw * 2; c.strokeStyle = INK; c.stroke(); c.lineWidth = R * .13; c.strokeStyle = col || '#2f3f8f'; c.stroke(); for (const s of [-1, 1]) { const q = at(s * 90 * D, -.03, 1.04); if (q.z < -.5) continue; const w = lerp(R * .13, R * .27, max(0, q.z)); c.beginPath(); c.ellipse(q.x, q.y, w, R * .29, 0, 0, 7); fill('#2f3f8f'); c.beginPath(); c.ellipse(q.x + (q.z > .3 ? 0 : Math.sign(q.x) * w * .3), q.y, w * .55, R * .17, 0, 0, 7); c.fillStyle = '#ffc531'; c.fill(); } return; }
  if (T === 'mirror') { c.beginPath(); let on = 0; for (let i = -90; i <= 90; i += 5) { const l = i * D, q = onHead(R * 1.01, l, .72, pit); on++ ? c.lineTo(q.x, q.y) : c.moveTo(q.x, q.y); } c.lineWidth = R * .13 + lw * 2; c.lineCap = 'butt'; c.strokeStyle = INK; c.stroke(); c.lineWidth = R * .13; c.strokeStyle = '#4fb6c9'; c.stroke(); const q = at(0, .82, 1.08); if (q.z > 0) { c.beginPath(); c.ellipse(q.x, q.y, R * .27 * clamp(q.z * 1.5, .3, 1), R * .27, 0, 0, 7); const g = c.createLinearGradient(q.x - R * .2, q.y - R * .2, q.x + R * .2, q.y + R * .2); g.addColorStop(0, '#fff'); g.addColorStop(.5, '#bcd3e6'); g.addColorStop(1, '#f4fbff'); outline(c, lw * 2); c.fillStyle = g; c.fill(); c.beginPath(); c.arc(q.x, q.y, R * .06, 0, 7); c.fillStyle = INK; c.fill(); } return; }
  if (T === 'horns') { for (const s of [-1, 1]) { const q = at(s * 74 * D, .72, 1.0); c.save(); c.translate(q.x, q.y); c.scale(Math.sign(q.x || s), 1); c.beginPath(); c.moveTo(-R * .12, R * .12); c.quadraticCurveTo(R * .5, R * .05, R * .46, -R * .75); c.quadraticCurveTo(R * .2, -R * .3, -R * .16, -R * .2); c.closePath(); fill('#fff3d6'); c.restore(); } capShape(c, R, yaw, pit, a => .62 + .04 * cos(a * 2), .09, 0, lw, '#f3b62f', false); const q = at(0, 1.0, 1.1); if (q.z > .05) { c.beginPath(); c.arc(q.x, q.y, R * .13, 0, 7); fill('#e8412c'); } return; }
  if (T === 'scarf') { capShape(c, R, yaw, pit, a => keyed([[0, .66], [55, .5], [82, -.35], [180, -.62]], a), .07, 0, lw, col, false); for (let la = 1.2; la > -.5; la -= .42) for (let az = -170; az < 190; az += 34) { const a = (az + la * 40) * D, q = at(a, la, 1.05); if (q.z > .2 && la > keyed([[0, .66], [55, .5], [82, -.35], [180, -.62]], a) + .16) { c.beginPath(); c.arc(q.x, q.y, R * .055, 0, 7); c.fillStyle = '#fff3d6'; c.fill(); } } return; }
  if (T === 'beanie') { capShape(c, R, yaw, pit, LINES.cap, .1, 0, lw, col, false); c.beginPath(); for (let i = -90; i <= 90; i += 6) { const q = onHead(R * 1.05, i * D, .64, pit); c.lineTo(q.x, q.y); } c.lineCap = 'butt'; c.lineWidth = R * .24 + lw * 2; c.strokeStyle = INK; c.stroke(); c.lineWidth = R * .24; c.strokeStyle = shade(col, .22); c.stroke(); return; }
  const brim = (a0, a1, r1, lat, back) => { const o = [], n = []; for (let i = 0; i <= 40; i++) { const a = lerp(a0, a1, i / 40), z = cos(a + yaw); if (back ? z > .02 : z < -.02) continue; const e = sin(PI * i / 40) ** .8; o.push(at(a, lat, 1.0)); const q = at(a, lat, 1 + (r1 - 1) * (a1 - a0 > 6 ? 1 : e)); { const o0 = o[o.length - 1]; n.push({x: q.x, y: lerp(o0.y, q.y + R * .43 * max(z, 0), e)}); } }
    if (o.length < 3) return; c.beginPath(); o.forEach((q, i) => i ? c.lineTo(q.x, q.y) : c.moveTo(q.x, q.y)); n.reverse().forEach(q => c.lineTo(q.x, q.y)); c.closePath(); outline(c, lw * 2); c.fillStyle = shade(col, back ? -.3 : -.1); c.fill(); };
  capShape(c, R, yaw, pit, LINES.cap, ch.hat === 'flat' ? .12 : .08, 0, lw, col, false);
  if (ch.hat === 'flat' || ch.hat === 'cap') brim(-60 * D, 60 * D, 1.34, .76);
  if (ch.hat === 'straw') { c.save(); const q = at(0, .3); c.beginPath(); c.ellipse(0, at(0, .3).y * .5 - R * .26, R * 1.55, R * .3, 0, 0, 7); outline(c, lw * 2); c.fillStyle = col; c.fill(); c.restore(); capShape(c, R, yaw, pit, a => .52, .1, 0, lw, col, false); }
}
function drawFace(c, ch, p, at, R, lw) {
  const ink = INK, open = clamp(p.eyes ?? .45, 0, 1), lx = p.lookX || 0, ly = p.lookY || 0, brow = p.brow || [0, 0, 0, 0]; // [leftRaise,rightRaise,leftAngle,rightAngle]
  const sc = z => clamp(.25 + z * .8, .25, 1);
  for (const s of [-1, 1]) {
    const q = at(s * 22.5 * D, -.03); if (q.z < .16) continue; const k = clamp(q.z / .92, .34, 1), i = s < 0 ? 0 : 1, T = R * .092;
    c.save(); c.translate(q.x, q.y); c.scale(k, 1); c.rotate(.035 * s);
    const ew = R * .178 * (ch.eyeW || 1), full = open > .84, lid = R * (.015 - .2 * open), bot = R * (.055 + .22 * open);
    if (ch.keyEye && open >= .07 && !p.happy) { const o = clamp(.42 + open * .62, .3, 1), rx = R * .148, ry = R * .235, cy = R * .03, px = lx * R * .04, py = ly * R * .03, top = cy - ry + 2 * ry * (1 - o);
      c.beginPath(); c.save(); c.rect(-R, top, 2 * R, 2 * R); c.clip(); c.beginPath(); c.ellipse(0, cy, rx, ry, 0, 0, 7); c.fillStyle = ink; c.fill();
      const gg = c.createLinearGradient(0, cy - ry * .4, 0, cy + ry * .7); gg.addColorStop(0, '#fff0b0'); gg.addColorStop(1, ch.keyCol || '#ffb020'); c.fillStyle = gg; const ky = cy + py + ry * .06; c.beginPath(); c.arc(px, ky, rx * .46, 0, 7); c.fill(); c.beginPath(); c.moveTo(px - rx * .2, ky); c.lineTo(px + rx * .2, ky); c.lineTo(px + rx * .44, ky + ry * .64); c.lineTo(px - rx * .44, ky + ry * .64); c.closePath(); c.fill(); c.restore();
      if (o < .97) { const lw2 = rx * sqrt(max(0, 1 - ((top - cy) / ry) ** 2)); c.beginPath(); c.moveTo(-lw2 - R * .035, top + R * .01); c.quadraticCurveTo(0, top - R * .035, lw2 + R * .035, top + R * .01); outline(c, R * .06); }
      if (ch.lash) for (const v of [0, 1]) { c.beginPath(); c.moveTo(s * rx * .95, top + R * (.04 + v * .07)); c.lineTo(s * rx * 1.55, top + R * (-.03 + v * .08)); outline(c, R * .04); } }
    else if (open < .07 || p.happy) { c.beginPath(); if (p.happy) { c.moveTo(-ew * 1.2, R * .07); c.quadraticCurveTo(0, -R * .2, ew * 1.2, R * .07); } else { c.moveTo(-ew * 1.35, R * .02); c.quadraticCurveTo(0, R * .12, ew * 1.35, R * .02); } outline(c, T * .9); }
    else {
      const px = lx * R * .055, py = ly * R * .03, cy = full ? R * .045 : lid, ry = full ? R * .285 : bot - lid, rx = full ? ew * .98 : ew * lerp(1.02, .94, open);
      c.save(); c.beginPath(); c.rect(-R, full ? -R : lid - 1, 2 * R, 2 * R); c.clip(); c.beginPath(); c.ellipse(px, cy + py, rx, ry, 0, 0, 7);
      const g = c.createLinearGradient(0, cy, 0, cy + ry); g.addColorStop(0, ink); g.addColorStop(.45, ink); g.addColorStop(1, open > .5 || ch.eyeGlow ? mix(ink, ch.eyeCol || '#6b3fc4', .62) : ink); c.fillStyle = g; c.fill();
      if (open > .3 || ch.eyeGlow) { c.fillStyle = '#fff'; const big = full ? .078 : .05, gl = (x, y, r2, a) => { c.globalAlpha = a; c.beginPath(); c.arc(px + x, cy + py + y, R * r2, 0, 7); c.fill(); c.globalAlpha = 1; }; if (full) { gl(-rx * .3, -ry * .36, big, 1); gl(rx * .34, ry * .36, .042, .95); } else if (open > .5) { gl(-rx * .3, ry * .38, big, .9); gl(rx * .4, ry * .55, .03, .7); } else if (ch.eyeGlow) gl(rx * .28, ry * .5, .042, .95); }
      if (ch.eyeGlow && !full) { c.lineCap = 'round'; c.lineWidth = R * .02; c.strokeStyle = '#ff8f9ecc'; for (let z = 0; z < 3; z++) { c.beginPath(); c.moveTo(px - rx * .55 + z * R * .045, cy + ry * .22); c.lineTo(px - rx * .5 + z * R * .045, cy + ry * .55); c.stroke(); } }
      c.restore();
      if (!full) { c.beginPath(); c.moveTo(-ew * 1.44, lid + R * .012); c.lineTo(ew * 1.44, lid - R * .004); outline(c, T); }
      if (ch.lash) { const y = full ? -R * .13 : lid; c.beginPath(); c.moveTo(s * ew * (full ? .85 : 1.35), y); c.quadraticCurveTo(s * ew * 1.7, y - R * .02, s * ew * 1.8, y - R * .1); outline(c, R * .05); }
    }
    c.restore();
    const b = at(s * 22.5 * D, .335 + .1 * brow[i] + .09 * (open - .42)); c.save(); c.translate(b.x, b.y); c.scale(clamp(b.z / .9, .34, 1), 1); c.rotate(-brow[2 + i] * s);
    const bw = R * .25, up = R * (.035 + .11 * max(0, brow[i])); c.beginPath(); c.moveTo(-bw, R * .02); if (brow[i] > .75 && brow[1 - i] < .5) { c.lineTo(-bw * .22, -up * .55); c.quadraticCurveTo(0, -up * .88, bw * .24, -up * .5); c.lineTo(bw, R * .02); } else c.quadraticCurveTo(0, -up, bw, R * .02); c.lineWidth = R * (ch.browW || .1); c.strokeStyle = ch.browCol || ink; c.lineCap = c.lineJoin = 'round'; c.stroke(); c.restore();
  }
  // tiny nose (ours; keeps the cast distinct)
  if (ch.nose) { const n = at(0, -.17, 1.03); if (n.z > .05) { c.beginPath(); const side = sin(p.yaw + (p.headYaw || 0)); c.arc(n.x, n.y, R * .06, side >= 0 ? -1.1 : 1.6, side >= 0 ? 1.6 : 4.2); outline(c, R * .032); } }
  if (p.flour) for (const [a, l, r] of [[2, -.2, .13], [12, -.14, .07], [-10, -.28, .06], [26, -.34, .05]]) { const q = at(a * D, l); if (q.z > .1) { c.globalAlpha = p.flour; c.beginPath(); c.ellipse(q.x, q.y, R * r, R * r * .75, .3, 0, 7); c.lineWidth = lw * .5; c.strokeStyle = '#c9a96a'; c.stroke(); c.fillStyle = '#f7e6bd'; c.fill(); c.globalAlpha = 1; } }
  if (ch.wrinkles) for (const sd of [-1, 1]) for (const [a, l, a2, l2] of [[47, .06, 56, .14], [48, -.02, 58, .0], [14, -.2, 17, -.3]]) { const q = at(sd * a * D, l), w2 = at(sd * a2 * D, l2); if (q.z > .2 && w2.z > .1) { c.beginPath(); c.moveTo(q.x, q.y); c.lineTo(w2.x, w2.y); c.lineWidth = R * .02; c.lineCap = 'round'; c.strokeStyle = '#b9a0cf'; c.stroke(); } }
  // bandage
  if (ch.bandage) { const n = at(45 * D, -.3); if (n.z > .15) { c.save(); c.translate(n.x, n.y); c.scale(clamp(n.z * 1.2, .3, 1), 1); c.rotate(-.5); c.beginPath(); c.roundRect(-R * .15, -R * .055, R * .3, R * .11, R * .05); outline(c, lw * 1.3); c.fillStyle = '#f3b56b'; c.fill(); c.fillStyle = '#ffe2b5'; c.fillRect(-R * .055, -R * .055, R * .11, R * .11); c.restore(); } }
  // mouth
  const m = at(0, -.4); if (m.z > .12) {
    const k = clamp(m.z / .85, .35, 1), o = p.mouthOpen || 0, sm = p.smile || 0, w = R * (.1 + .06 * abs(sm) + .06 * o * max(0, sm)) * (p.mouthW || 1); c.save(); c.translate(m.x, m.y); c.scale(k, 1);
    if (p.teeth) { c.beginPath(); c.roundRect(-w * 1.5, -R * .07, w * 3, R * .15, R * .06); outline(c, lw * 2); c.fillStyle = '#fff'; c.fill(); c.beginPath(); c.moveTo(-w * 1.5, 0); c.lineTo(w * 1.5, 0); for (let i = -2; i < 3; i++) { c.moveTo(i * w * .5, -R * .07); c.lineTo(i * w * .5, R * .08); } outline(c, lw * .6); }
    else if (o > .08) { c.beginPath(); c.moveTo(-w, -sm * R * .02); c.quadraticCurveTo(0, -R * .05 * (1 - sm), w, -sm * R * .02); c.bezierCurveTo(w * 1.05, R * .24 * o, -w * 1.05, R * .24 * o, -w, -sm * R * .02); c.closePath(); outline(c, R * .05); c.fillStyle = INK; c.fill(); c.save(); c.clip(); c.beginPath(); c.ellipse(0, R * .2 * o, w * .74, R * .085 * o + 1, 0, 0, 7); c.fillStyle = '#d8344a'; c.fill(); c.restore(); }
    else { c.beginPath(); c.moveTo(-w, -sm * R * .055); c.quadraticCurveTo(w * .12, sm * R * .15 + R * .004, w, -sm * R * (.055 + .07 * (p.smirk || 0))); outline(c, R * .078); }
    c.restore(); }
  if (ch.tooth && m.z > .2 && (p.mouthOpen || 0) < .1) { c.beginPath(); c.roundRect(m.x + R * .0, m.y + R * .0, R * .085, R * .1, 5); outline(c, lw * 1.1); c.fillStyle = '#fffaf0'; c.fill(); }
  if (ch.moustache && m.z > .05) { const n = at(0, -.31); c.save(); c.translate(n.x, n.y); c.scale(clamp(n.z / .85, .4, 1), 1); c.beginPath(); c.moveTo(0, -R * .05); c.bezierCurveTo(R * .16, -R * .12, R * .3, R * .02, R * .36, R * .1); c.bezierCurveTo(R * .2, R * .12, R * .08, R * .08, 0, R * .035); c.bezierCurveTo(-R * .08, R * .08, -R * .2, R * .12, -R * .36, R * .1); c.bezierCurveTo(-R * .3, R * .02, -R * .16, -R * .12, 0, -R * .05); outline(c, lw * 1.6); c.fillStyle = ch.beardCol; c.fill(); c.restore(); }
  if (ch.glasses) { const col = ch.glassCol || '#6b3c1a', r = R * .27, q = [-1, 1].map(s => at(s * 23.5 * D, 0, 1.03)); q.forEach((e, i) => { if (e.z < .15) return; c.save(); c.translate(e.x, e.y + R * .03); c.scale(clamp(e.z / .9, .3, 1), 1); c.beginPath(); ch.glasses === 'square' ? c.roundRect(-r, -r * .72, 2 * r, r * 1.44, r * .3) : c.arc(0, 0, r, 0, 7); c.lineWidth = R * .035; c.strokeStyle = col; c.stroke(); c.restore();
      const t = at((i ? 1 : -1) * 88 * D, .08); if (t.z > -.1) { c.beginPath(); c.moveTo(e.x + (i ? 1 : -1) * r * .95 * clamp(e.z, .3, 1), e.y); c.lineTo(t.x, t.y); c.lineWidth = R * .028; c.strokeStyle = col; c.stroke(); } });
    if (q[0].z > .15 && q[1].z > .15) { c.beginPath(); c.moveTo(q[0].x + r * .9 * q[0].z, q[0].y); c.quadraticCurveTo((q[0].x + q[1].x) / 2, q[0].y - R * .06, q[1].x - r * .9 * q[1].z, q[1].y); c.lineWidth = R * .035; c.strokeStyle = col; c.stroke(); } }
  if (p.tears) for (const s of [-1, 1]) { const q = at(s * 23 * D, -.12); if (q.z < .15) continue; const w = R * .055, L = R * .62; c.save(); c.translate(q.x, q.y); c.globalAlpha = p.tears; c.beginPath(); c.moveTo(-w, 0); c.quadraticCurveTo(-w * 1.5, L * .6, -w * 1.7, L); c.lineTo(w * 1.7, L); c.quadraticCurveTo(w * 1.5, L * .6, w, 0); c.closePath(); outline(c, lw * .9); c.fillStyle = '#a9dcff'; c.fill(); c.strokeStyle = '#fff'; c.lineWidth = lw * .6; for (let i = 0; i < 3; i++) { const u = ((p.t || 0) * 1.8 + i / 3) % 1; c.beginPath(); c.moveTo(0, L * u); c.lineTo(0, L * Math.min(1, u + .16)); c.stroke(); } c.restore(); }
  if (p.sweat) for (const [a, l, s] of [[-38, .6, 1], [-12, .72, .8], [30, .62, 1.1], [47, .25, .9], [-48, .1, .8]]) { const q = at(a * D, l + .05 * sin((p.t || 0) * 5 + a)); if (q.z < .1) continue; c.beginPath(); c.moveTo(q.x, q.y - R * .09 * s); c.bezierCurveTo(q.x + R * .07 * s, q.y + R * .02, q.x + R * .05 * s, q.y + R * .08 * s, q.x, q.y + R * .08 * s); c.bezierCurveTo(q.x - R * .05 * s, q.y + R * .08 * s, q.x - R * .07 * s, q.y + R * .02, q.x, q.y - R * .09 * s); c.globalAlpha = p.sweat; outline(c, lw); c.fillStyle = '#a9dcff'; c.fill(); c.globalAlpha = 1; }
}

/* ---------------- BODY ---------------- */
export function metrics(ch) { // key heights
  const hip = -ch.legH, sh = hip - ch.torsoH; return {hip, sh, headY: sh - ch.headR * .93 - (ch.neck || 0), top: sh - ch.headR * 1.95 - (ch.neck || 0)};
}
function drawTorso(c, ch, p, m, hx, hy, sx, sy) {
  const yaw = p.yaw, lw = ch.lw, s = abs(sin(yaw)), wT = lerp(ch.shoulderW, ch.depth * .82, s), wB = lerp(ch.hemW, ch.depth, s), col = ch.top, hem = hy + ch.hem;
  const L = (k) => [lerp(sx, hx, k)]; // spine x at k (0 shoulder,1 hem)
  const path = () => { c.beginPath(); c.moveTo(sx - wT * .72, sy - 6); c.quadraticCurveTo(sx - wT * 1.02, sy + 2, sx - wT, sy + 34); c.quadraticCurveTo(hx - wB * .96, lerp(sy, hem, .62), hx - wB, hem - 16); c.quadraticCurveTo(hx - wB * 1.02, hem - 4, hx - wB * 1.07, hem); c.quadraticCurveTo(hx, hem + 10, hx + wB * 1.07, hem); c.quadraticCurveTo(hx + wB * 1.02, hem - 4, hx + wB, hem - 16); c.quadraticCurveTo(hx + wB * .96, lerp(sy, hem, .62), sx + wT, sy + 34); c.quadraticCurveTo(sx + wT * 1.02, sy + 2, sx + wT * .72, sy - 6); c.closePath(); };
  path(); outline(c, lw * 2); c.fillStyle = col; c.fill(); c.save(); path(); c.clip();
  let g = c.createLinearGradient(hx - wB, 0, hx + wB, 0); g.addColorStop(0, alpha(shade(col, -.5), .5)); g.addColorStop(.28, alpha(shade(col, -.3), 0)); g.addColorStop(.7, alpha(shade(col, .3), .22)); g.addColorStop(1, alpha(shade(col, -.3), .3)); c.fillStyle = g; c.fillRect(-900, -1600, 1800, 1700);
  g = c.createLinearGradient(0, sy, 0, sy + 70); g.addColorStop(0, alpha(shade(col, -.75), .7)); g.addColorStop(1, alpha(shade(col, -.7), 0)); c.fillStyle = g; c.fillRect(-900, sy - 40, 1800, 120); g = c.createRadialGradient(hx + wB * .25, lerp(sy, hem, .5), 5, hx + wB * .1, lerp(sy, hem, .5), wB * 1.5); g.addColorStop(0, alpha(shade(col, .4), .34)); g.addColorStop(.6, alpha(col, 0)); g.addColorStop(1, alpha(shade(col, -.6), .34)); c.fillStyle = g; c.fillRect(-900, -1600, 1800, 1700);
  const azx = (az, k) => ({x: L(k)[0] + lerp(wT, wB, k) * sin(az + yaw), z: cos(az + yaw), y: lerp(sy, hem, k)});
  const line = (az, k0, k1, w, cl) => { const a = azx(az, k0), b = azx(az, k1); if (a.z < .03) return; c.beginPath(); c.moveTo(a.x, a.y); c.lineTo(b.x, b.y); c.lineWidth = w; c.strokeStyle = cl; c.lineCap = 'round'; c.stroke(); };
  const band = (k, h, cl) => { const y = lerp(sy, hem, k), b = 10 * cos(yaw); c.beginPath(); c.moveTo(-900, y); c.lineTo(hx - wB * 1.1, y); c.quadraticCurveTo(hx, y + b, hx + wB * 1.1, y); c.lineTo(900, y); c.lineTo(900, y + h); c.lineTo(hx + wB * 1.1, y + h); c.quadraticCurveTo(hx, y + h + b, hx - wB * 1.1, y + h); c.lineTo(-900, y + h); c.closePath(); c.fillStyle = cl; c.fill(); c.lineWidth = lw * .9; c.strokeStyle = INK; c.stroke(); };
  const pocket = (az, k, w, h) => { const a = azx(az, k); if (a.z < .15) return; c.beginPath(); c.moveTo(a.x - w * a.z, a.y); c.lineTo(a.x + w * a.z, a.y - 8 * Math.sign(az)); c.lineWidth = lw * .9; c.strokeStyle = INK; c.stroke(); if (h) { c.strokeRect(a.x - w * a.z, a.y, 2 * w * a.z, h); } };
  const T = ch.outfit, tr = ch.trim;
  if (T === 'bomber') { band(.4, 30, tr); band(.93, 44, tr); for (let i = -14; i < 15; i++) { const a = azx(i * 13 * D, .97); if (a.z > .1) { c.beginPath(); c.moveTo(a.x, a.y - 14); c.lineTo(a.x, a.y + 8); c.lineWidth = lw * .45; c.strokeStyle = alpha(INK, .5); c.stroke(); } }
    line(0, .05, .96, 11, INK); line(0, .08, .9, 4, '#ffd45e'); pocket(48 * D, .72, 26); pocket(-48 * D, .72, 26);
    const st = azx(PI, .4); if (st.z > .1) { const y = lerp(sy, hem, .47); c.save(); c.translate(st.x, y); c.scale(st.z, 1); c.beginPath(); for (let i = 0; i < 10; i++) { const r = i % 2 ? 25 : 56, a = -PI / 2 + i * PI / 5; c.lineTo(cos(a) * r, sin(a) * r); } c.closePath(); outline(c, lw * 1.8); c.fillStyle = '#ffd045'; c.fill(); c.restore(); } }
  if (T === 'stripes') for (const k of [.2, .46, .72]) band(k, 34, tr);
  if (T === 'vest') { // open vest over shirt
    const a = azx(-30 * D, .5), b = azx(30 * D, .5), z = cos(yaw); if (z > -.1) { const l = azx(-26 * D, 0), r = azx(26 * D, 0), l2 = azx(-17 * D, 1), r2 = azx(17 * D, 1); c.beginPath(); c.moveTo(l.x, l.y - 10); c.lineTo(l2.x, l2.y + 12); c.lineTo(r2.x, r2.y + 12); c.lineTo(r.x, r.y - 10); c.closePath(); if (r.x - l.x > 4) { outline(c, lw * 1.6); c.fillStyle = ch.shirt; c.fill(); for (let i = 1; i < 5; i++) { const q = azx(0, i * .2); c.beginPath(); c.arc(q.x, q.y, 4.5, 0, 7); c.fillStyle = INK; c.fill(); } } } pocket(50 * D, .62, 30, 40); pocket(-50 * D, .62, 30, 40); line(PI, .02, .95, lw * .7, alpha(INK, .5)); }
  if (T === 'tank') { for (const s2 of [-1, 1]) { line(s2 * 1, .3, .34, 1, '#0000'); } const a = azx(0, .36); if (a.z > .1) { c.beginPath(); c.moveTo(a.x, a.y - 26); c.lineTo(a.x, a.y + 34); for (const q of [-1, 1]) { c.moveTo(a.x + q * 10, a.y + 32); c.quadraticCurveTo(a.x + q * wT * .5, a.y + 46, a.x + q * wT * .72 * a.z, a.y + 18); } c.lineWidth = lw * .8; c.strokeStyle = alpha(INK, .55); c.stroke(); } band(.93, 60, tr); }
  if (T === 'overall') { for (const q of [-28, 28, 152, 208]) line(q * D, 0, .42, 26, ch.trim); const a = azx(0, .6), z = max(0, cos(yaw)); band(.72, 200, ch.trim); if (z > .1) { c.beginPath(); c.roundRect(a.x - 62 * z, lerp(sy, hem, .36), 124 * z, 130, 12); outline(c, lw * 1.6); c.fillStyle = ch.trim; c.fill(); c.beginPath(); c.roundRect(a.x - 30 * z, lerp(sy, hem, .5), 60 * z, 42, 8); outline(c, lw); for (const q of [-1, 1]) { c.beginPath(); c.arc(a.x + q * 46 * z, lerp(sy, hem, .42), 9, 0, 7); c.fillStyle = '#ffd45e'; c.fill(); outline(c, lw); } } }
  if (ch.bag) for (const s2 of [-31, 31, 149, 211]) line(s2 * D, 0, .74, 30, INK), line(s2 * D, 0, .74, 20, '#3f86e8');
  if (T === 'suit') { const a = azx(0, 0), z = cos(yaw); if (z > .05) { c.beginPath(); c.moveTo(a.x - 44 * z, sy - 10); c.lineTo(a.x + 6 * z, lerp(sy, hem, .62)); c.lineTo(a.x + 50 * z, sy - 10); c.closePath(); outline(c, lw * 1.6); c.fillStyle = ch.shirt; c.fill(); c.beginPath(); c.moveTo(a.x - 11 * z, sy + 6); c.lineTo(a.x + 13 * z, sy + 6); c.lineTo(a.x + 15 * z, lerp(sy, hem, .42)); c.lineTo(a.x + 2 * z, lerp(sy, hem, .52)); c.lineTo(a.x - 13 * z, lerp(sy, hem, .42)); c.closePath(); c.fillStyle = ch.trim; c.fill(); outline(c, lw); line(0, .62, .98, lw, INK); } else line(PI, .6, .98, lw, INK); }
  c.restore();
}
function drawCape(c, ch, p, sx, sy) {
  const yaw = p.yaw, lw = ch.lw, s = abs(sin(yaw)), w0 = lerp(ch.shoulderW * .62, ch.depth * .6, s), w1 = lerp(ch.shoulderW * 1.62, ch.depth * 1.55, s), h = ch.torsoH * (ch.capeL || .62), y0 = sy - 16, n = 7, col = ch.cape;
  const X = (az, k) => sx + (p.lean || 0) * -h * k + lerp(w0, w1, sqrt(k)) * sin(az), Yb = az => y0 + h + 12 * cos(az);
  const path = () => { c.beginPath(); c.moveTo(sx - w0, y0); c.bezierCurveTo(X(-PI / 2, .25), y0 + h * .06, X(-PI / 2, .8), y0 + h * .4, X(-PI / 2, 1), y0 + h);
    let px = X(-PI / 2, 1), py = y0 + h; for (let i = 1; i <= n; i++) { const a = -PI / 2 + PI * i / n, x = X(a, 1), y = i === n ? y0 + h : Yb(a); ch.capeEdge === 'zig' ? (c.lineTo((px + x) / 2, (py + y) / 2 + h * .17), c.lineTo(x, y)) : c.quadraticCurveTo((px + x) / 2, (py + y) / 2 + h * .24, x, y); px = x; py = y; }
    c.bezierCurveTo(X(PI / 2, .8), y0 + h * .4, X(PI / 2, .25), y0 + h * .06, sx + w0, y0); c.closePath(); };
  path(); outline(c, lw * 2); c.fillStyle = col; c.fill(); c.save(); path(); c.clip();
  c.beginPath(); for (let i = 0; i <= 20; i++) { const a = -PI / 2 + PI * i / 20; c.lineTo(X(a, 1) * 1, Yb(a) - h * .13); } c.lineWidth = h * .13; c.strokeStyle = ch.capeTrim; c.stroke();
  let g = c.createLinearGradient(sx - w1, 0, sx + w1, 0); g.addColorStop(0, alpha(shade(col, -.7), .5)); g.addColorStop(.35, alpha(col, 0)); g.addColorStop(.75, alpha(shade(col, .4), .2)); g.addColorStop(1, alpha(shade(col, -.6), .3)); c.fillStyle = g; c.fillRect(sx - 600, y0 - 40, 1200, h + 120);
  g = c.createLinearGradient(0, y0, 0, y0 + 60); g.addColorStop(0, alpha(shade(col, -.8), .6)); g.addColorStop(1, alpha(shade(col, -.8), 0)); c.fillStyle = g; c.fillRect(sx - 600, y0 - 40, 1200, 110);
  for (const a of [-60, 60, 130, 180, 230]) { const z = cos(a * D + yaw); if (z < .15) continue; c.beginPath(); c.moveTo(X(a * D + yaw, .3), y0 + h * .35); c.lineTo(X(a * D + yaw, .8), y0 + h * .78); c.lineWidth = lw * .6; c.lineCap = 'round'; c.strokeStyle = alpha(shade(col, -.8), .5); c.stroke(); }
  if (ch.patch) for (const [a, k, r, cl] of [[-42, .56, 27, ch.patch], [140, .5, 30, ch.capeTrim]]) { const z = cos(a * D + yaw); if (z < .15) continue; c.save(); c.translate(X(a * D + yaw, k), y0 + h * k); c.scale(z, 1); c.rotate(.2); c.beginPath(); c.rect(-r, -r, 2 * r, 2 * r); outline(c, lw); c.fillStyle = cl; c.fill(); c.setLineDash([9, 8]); c.strokeStyle = '#fff3dc'; c.lineWidth = lw * .5; c.strokeRect(-r + 7, -r + 7, 2 * r - 14, 2 * r - 14); c.restore(); }
  c.restore();
  const z = cos(yaw); if (z > .1) { c.save(); c.translate(X(yaw, .28), y0 + Math.max(h * .42, 74)); c.scale(z, 1); c.beginPath(); c.arc(0, 0, 31, 0, 7); outline(c, lw * 1.7); c.fillStyle = '#f0b53a'; c.fill(); c.beginPath(); c.arc(-3, -4, 22, 2.6, 4.4); c.lineWidth = 5; c.strokeStyle = '#fff0b0'; c.stroke(); c.fillStyle = INK; c.beginPath(); c.arc(0, -6, 9, 0, 7); c.fill(); c.beginPath(); c.moveTo(-4, -4); c.lineTo(4, -4); c.lineTo(9, 17); c.lineTo(-9, 17); c.fill(); c.restore(); }
}
function drawCollar(c, ch, p, sx, sy) {
  const s = abs(sin(p.yaw)), lw = ch.lw, w = lerp(ch.shoulderW * .9, ch.depth * .95, s); if (!ch.collar) return;
  c.beginPath(); c.ellipse(sx, sy + 2, w, 30, 0, 0, 7); outline(c, lw * 2); const g = c.createLinearGradient(sx - w, 0, sx + w, 0); g.addColorStop(0, shade(ch.collar, -.22)); g.addColorStop(.5, ch.collar); g.addColorStop(1, shade(ch.collar, -.06)); c.fillStyle = g; c.fill();
  if (cos(p.yaw) > .15 && ch.outfit === 'bomber') { const x = sx + w * sin(p.yaw) * .8; c.beginPath(); c.moveTo(x - 8, sy + 8); c.lineTo(x + 3, sy + 34); c.lineTo(x + 14, sy + 8); outline(c, lw * 1.1); }
}
function drawShoe(c, ch, x, y, yaw, rot, soles) {
  const s = sin(yaw), lw = ch.lw, k = ch.shoeS || 1, dir = s < 0 ? -1 : 1, a = abs(s), back = cos(yaw) < -.3;
  c.save(); c.translate(x, y); c.rotate(rot * dir); c.scale(dir * k, k); const f = lerp(38, 84, a), h = lerp(38, 34, a), b = lerp(38, 30, a);
  c.beginPath(); c.moveTo(-b, 0); c.quadraticCurveTo(-b - 5, -h * 1.3, -4, -h * 1.45); c.quadraticCurveTo(lerp(34, 40, a), -h * 1.35, f - 8, -h * .72); c.quadraticCurveTo(f + 8, -h * .4, f, 0); c.closePath(); outline(c, lw * 2); c.fillStyle = ch.shoe; c.fill();
  c.save(); c.clip(); c.fillStyle = ch.sole; c.fillRect(-90, -13, 220, 14); c.fillStyle = alpha(shade(ch.shoe, -.5), .3); c.fillRect(-90, -80, 90 - b * .3, 90); if (ch.shoeStripe) { c.fillStyle = ch.shoeStripe; c.beginPath(); c.moveTo(lerp(-20, 0, a), -h * 1.5); c.lineTo(lerp(-6, 16, a), -h * 1.5); c.lineTo(lerp(20, 40, a), -13); c.lineTo(lerp(4, 22, a), -13); c.fill(); } c.restore();
  c.beginPath(); c.moveTo(-b, -13); c.lineTo(f + 1, -13); c.lineWidth = lw * .8; c.strokeStyle = INK; c.stroke();
  c.restore();
}

/* pose = {yaw, headYaw, headPitch, headRoll, lean, hipX, hipY, hands:[L,R], feet:[L,R], face...}
   hands: {x,y,shape,rot,over,behind,bend,flip,item}  (x,y absolute in body units) ; feet: {x,y,rot} ; index 0 = character's right side = screen left in front view */
function drawGoat(c, ch, p) { const yaw = wrap(p.yaw || 0), dir = sin(yaw) < 0 ? -1 : 1, lw = ch.lw, L = ch.legH, R = ch.headR, W = ch.wool, len = R * 1.35, by = -L - R * .55 + (p.hipY || 0), ph = p.step || 0, a = p.stepA || 0; c.save(); c.scale(dir / sqrt(p.squash || 1), p.squash || 1);
  if (p.back) c.rotate(p.back);
  const leg = (x, o, far) => { const s = sin(ph + o) * L * .42 * a, up = Math.max(0, cos(ph + o)) * L * .22 * a, X = p.dangle ? x * .8 : x + s, Y = p.dangle ? by + R * .95 + 6 * sin(ph + o) : -up; tube(c, [[x, by + R * .2], [X, Y - 14]], R * .27, far ? shade(W, -.12) : W, lw, 'butt', .3); c.beginPath(); c.roundRect(X - R * .16, Y - R * .22, R * .34, R * .22, 8); outline(c, lw * 2); c.fillStyle = '#5a4152'; c.fill(); };
  leg(-len * .62, PI, 1); leg(len * .62, 0, 1);
  c.beginPath(); c.ellipse(-len * 1.05, by - R * .4 + 6 * sin((p.t || 0) * 14), R * .22, R * .14, -.7, 0, 7); outline(c, lw * 2); c.fillStyle = W; c.fill();
  const blob = [[0, 0, len, R * .66]]; for (let i = 0; i < 12; i++) { const q = i / 12 * 6.283; blob.push([cos(q) * len * .86, sin(q) * R * .54, R * .24, R * .22]); } for (const [x, y, rx, ry] of blob) { c.beginPath(); c.ellipse(x, by + y, rx, ry, 0, 0, 7); outline(c, lw * 2); } const g = c.createLinearGradient(0, by - R * .8, 0, by + R * .8); g.addColorStop(0, W); g.addColorStop(.6, W); g.addColorStop(1, shade(W, -.16)); for (const [x, y, rx, ry] of blob) { c.beginPath(); c.ellipse(x, by + y, rx, ry, 0, 0, 7); c.fillStyle = g; c.fill(); }
  for (const [x, y] of [[-.4, -.2], [.05, .12], [.35, -.28], [-.12, -.42]]) { c.beginPath(); c.arc(x * len, by + y * R, R * .1, .4, 3.4); c.lineWidth = lw * .55; c.strokeStyle = alpha(shade(W, -.4), .5); c.lineCap = 'round'; c.stroke(); }
  leg(-len * .5, 0, 0); leg(len * .5, PI, 0);
  c.save(); c.translate(len * 1.02 + (p.headX || 0) * dir, by - R * .72 + (p.headY || 0)); c.scale(dir, 1); c.rotate(p.headRoll || 0); drawHead(c, ch, {...p, yaw: dir * Math.min(abs(yaw), .85), headYaw: p.headYaw || 0}); c.restore(); c.restore(); }
export function drawCharacter(c, ch, p) { if (ch.kind === 'goat') return drawGoat(c, ch, p);
  const m = metrics(ch), yaw = p.yaw = wrap(p.yaw || 0), lw = ch.lw, cy = cos(yaw), sy_ = sin(yaw);
  c.save(); c.scale(1 / sqrt(p.squash || 1), p.squash || 1);
  const hx = p.hipX || 0, hy = m.hip + (p.hipY || 0), lean = p.lean || 0, sx = hx + sin(lean) * ch.torsoH, sy = hy - cos(lean) * ch.torsoH;
  const arm = i => { const s = i ? 1 : -1, h = p.hands?.[i] || {}, L = ch.armL, z = -s * sy_; // z>0 : nearer to viewer
    const ax = sx + s * ch.shoulderW * .86 * cy * (1), ay = sy + ch.armW * .62, depthx = s * 0;
    const rx = h.x ?? ax + s * 17 * cy + 12 * sy_, ry = h.y ?? ay + L * 1.93; const bend = h.bend ?? (abs(sy_) > .5 ? (sy_ > 0 ? 1 : -1) : -s * (cy < 0 ? -1 : 1) * -1 * (ry < ay ? -1 : 1) * -1);
    const need = hypot(rx - ax, ry - ay), LL = h.slack || need > L * 1.98 ? max(L, min(need * (h.slack || .52), L * 2.3)) : L, q = ik(ax, ay, rx, ry, LL, LL, bend); return {i, s, h, z, ax, ay, q}; };
  const drawArm = (a, handOnly) => { const {q, ax, ay, h} = a, w = ch.armW, an = atan2(q.by - q.ey, q.bx - q.ex), sl = ch.sleeve;
    if (!handOnly) {
      if (ch.build === 'strong') { for (const [x0, y0, x1, y1, r] of [[q.ex, q.ey, q.bx, q.by, .52], [ax, ay, q.ex, q.ey, .66]]) { const A = atan2(y1 - y0, x1 - x0), l = hypot(x1 - x0, y1 - y0); c.save(); c.translate((x0 + x1) / 2, (y0 + y1) / 2); c.rotate(A); c.beginPath(); c.ellipse(-l * .05, 0, l * .62, w * r, 0, 0, 7); outline(c, lw * 2); const g = c.createLinearGradient(0, -w * .6, 0, w * .6); const sd = ch.handShade || shade(sl, -.2), up2 = cos(A) * (a.s) >= 0; g.addColorStop(a.s > 0 ? 1 : 0, sd); g.addColorStop(a.s > 0 ? .5 : .5, sl); g.addColorStop(a.s > 0 ? 0 : 1, sl); c.fillStyle = g; c.fill(); c.restore(); } }
      else { const cut = ch.shortSleeve ? .5 : 0; if (cut) { tube(c, [[ax, ay], [q.ex, q.ey], [q.bx, q.by]], w * .72, ch.skin, lw); tube(c, [[ax, ay], [lerp(ax, q.ex, .78), lerp(ay, q.ey, .78)]], w, sl, lw); }
        else tube(c, [[ax, ay], [q.ex, q.ey], [q.bx, q.by]], w, sl, lw);
        // erase shoulder ink so the arm grows out of the body
        if (ch.sleeveBand) { const k = .55, x = lerp(ax, q.ex, k), y = lerp(ay, q.ey, k), A = atan2(q.ey - ay, q.ex - ax); c.save(); c.translate(x, y); c.rotate(A); c.fillStyle = ch.sleeveBand; c.fillRect(-12, -w / 2, 24, w); c.beginPath(); c.moveTo(-12, -w / 2); c.lineTo(-12, w / 2); c.moveTo(12, -w / 2); c.lineTo(12, w / 2); c.lineWidth = lw * .8; c.strokeStyle = INK; c.stroke(); c.restore(); } }
      if (ch.wrist) { c.save(); c.translate(lerp(q.ex, q.bx, .86), lerp(q.ey, q.by, .86)); c.rotate(an); c.beginPath(); c.roundRect(-13, -w * .4, 26, w * .8, 6); outline(c, lw * 1.6); c.fillStyle = ch.wrist; c.fill(); c.restore(); }
    }
    c.save(); c.translate(q.bx, q.by); c.rotate(h.rot ?? an); c.scale(ch.handS || 1, ch.handS || 1); c.translate(16, 0); drawHand(c, h.shape || 'relax', ch.glove || ch.skin, lw / (ch.handS || 1), {dark: ch.handShade || mix(ch.skin, ch.skinShade, .9), flip: h.flip ?? (a.s * (cy >= 0 ? 1 : -1)), item: h.item, rot: h.rot ?? an}); c.restore();
    if (!handOnly && ch.cuff && ch.build !== 'strong') { c.save(); c.translate(q.bx, q.by); c.rotate(an); c.beginPath(); c.roundRect(-15, -w * .56, 30, w * 1.12, 9); outline(c, lw * 2); c.fillStyle = ch.cuff; c.fill(); c.beginPath(); for (let i = -2; i < 3; i++) { c.moveTo(-9, i * w * .19); c.lineTo(9, i * w * .19); } c.lineWidth = lw * .5; c.strokeStyle = alpha(INK, .55); c.stroke(); c.restore(); }
  };
  const legs = () => { const list = [0, 1].map(i => { const s = i ? 1 : -1, f = p.feet?.[i] || {}, z = -s * sy_; return {i, s, z, f, x: f.x ?? s * ch.legGap * cy + 0, y: f.y || 0, hx: hx + s * ch.legGap * .8 * cy}; }).sort((a, b) => a.z - b.z);
    for (const l of list) { const dir = abs(sy_) > .3 ? (sy_ > 0 ? -1 : 1) : (l.s * .01 > 0 ? -1 : 1) * 1, ank = l.y - 34 * (ch.shoeS || 1), q = ik(l.hx, hy, l.x, ank, (ch.legH - 34 * (ch.shoeS || 1)) * .503, (ch.legH - 34 * (ch.shoeS || 1)) * .503, dir * (l.f.bend ?? 1)); const fy = l.f.yaw ?? (abs(sy_) < .3 ? yaw + l.s * .35 * cy : yaw);
      const sk = ch.shorts; drawShoe(c, ch.shoe2 && l.i ? {...ch, shoe: ch.shoe2} : ch, l.x, l.y, fy, l.f.rot || 0);
      if (sk) { tube(c, [[l.hx, hy], [q.ex, q.ey], [q.bx, q.by]], ch.legW * .55, ch.skin, lw, 'butt'); tube(c, [[l.hx, hy], [lerp(l.hx, q.ex, .8), lerp(hy, q.ey, .8)]], ch.legW, ch.pants, lw, 'butt'); }
      else { tube(c, [[l.hx, hy - 10], [q.ex, q.ey], [q.bx, q.by + 6]], ch.legW, ch.pants, lw, 'butt', .5); if (ch.pantStripe) for (let k = .12; k < 1; k += .17) { const u = k < .5 ? k * 2 : k * 2 - 1, A0 = k < .5 ? [l.hx, hy, q.ex, q.ey] : [q.ex, q.ey, q.bx, q.by], x = lerp(A0[0], A0[2], u), y = lerp(A0[1], A0[3], u), A = atan2(A0[3] - A0[1], A0[2] - A0[0]); c.save(); c.translate(x, y); c.rotate(A); c.fillStyle = ch.pantStripe; c.fillRect(-ch.legW * .1, -ch.legW * .5, ch.legW * .2, ch.legW); c.restore(); } const A = atan2(q.by - q.ey, q.bx - q.ex); c.save(); c.translate(q.bx, q.by + 6); c.rotate(A); c.beginPath(); c.moveTo(0, -ch.legW / 2 - lw * .5); c.lineTo(0, ch.legW / 2 + lw * .5); outline(c, lw * 1.5);
        if (ch.pantCuff) { if (ch.shoe2) c.scale(1.9, 1); c.beginPath(); c.roundRect(-20, -ch.legW * .55, 22, ch.legW * 1.1, 5); outline(c, lw * 1.6); c.fillStyle = ch.shoe2 ? (l.i ? ch.shoe2 : ch.shoe) : ch.pantCuff; c.fill(); } c.restore(); } }
    // crotch cover
    const w = lerp(ch.legGap * .8 + ch.legW * .5, ch.legW * .52, abs(sy_)); c.beginPath(); c.roundRect(hx - w, hy - 40, 2 * w, 62, 18); c.fillStyle = ch.pants; c.fill(); };
  const arms = [arm(0), arm(1)].sort((a, b) => a.z - b.z), isBack = a => a.h.over ? false : a.h.behind ?? (a.z < -.35 || (cy < -.2 && a.h.y !== undefined && abs(sy_) < .8 && !a.h.over));
  arms.filter(isBack).forEach(a => drawArm(a));
  if (p.floorSit) { drawTorso(c, ch, p, m, hx, hy, sx, sy); for (const s of [-1, 1]) { c.beginPath(); c.ellipse(hx + s * 86 * max(.4, cy), hy + ch.hem + 14, 74, 50, 0, 0, 7); outline(c, lw * 2); c.fillStyle = ch.pants; c.fill(); c.beginPath(); c.ellipse(hx + s * 98 * max(.4, cy), hy + ch.hem + 16, 36, 46, s * .15, 0, 7); outline(c, lw * 2); c.fillStyle = ch.shoe; c.fill(); c.beginPath(); c.ellipse(hx + s * 98 * max(.4, cy), hy + ch.hem + 18, 19, 27, s * .15, 0, 7); outline(c, lw); c.fillStyle = ch.sole; c.fill(); } }
  else { legs(); drawTorso(c, ch, p, m, hx, hy, sx, sy); }
  const headBack = cy < -.35; if (!headBack) drawCollar(c, ch, p, sx, sy);
  const front = arms.filter(a => !isBack(a)); front.filter(a => !a.h.over).forEach(a => drawArm(a)); if (ch.cape) { drawCape(c, ch, p, sx, sy); if (!headBack) drawCollar(c, ch, p, sx, sy); }
  c.save(); const hr = (p.headRoll || 0) + lean * .5; c.translate(sx + sin(hr) * ch.headR * .9 + sy_ * ch.headR * .1 + (p.headX || 0), sy - ch.headR * .93 - (ch.neck || 0) + (p.headY || 0)); c.rotate(hr); drawHead(c, ch, {...p, headYaw: p.headYaw}); c.restore();
  if (headBack) drawCollar(c, ch, p, sx, sy);
  front.filter(a => a.h.over).forEach(a => drawArm(a));
  c.restore();
}
