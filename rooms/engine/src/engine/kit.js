// Directing kit: everything film.js needs. t = seconds inside the shot, T = seconds in the voice-over.
import {FACE, POSE, act, kf, ramp, blink, talk, ease, go, life, hands, beat, clamp, lerp} from './anim.js'; import {ITEM, bigHand, rain, snowfall} from './items.js'; import * as K from './props.js'; import * as J from './sets_jobs.js'; import * as H from './sets_house.js'; import * as I from './interior.js'; import * as RM from './sets_rooms.js'; import {CAST, HATS, aged} from './cast.js';
export {RM, FACE as F, POSE as P, act, kf, ramp, blink, talk, ease, go, life, hands as HD, beat, clamp, lerp, ITEM, bigHand, rain, snowfall, K, J, H, I, CAST, HATS, aged};
export const {sin, cos, abs, PI} = Math;
let VW = 0; // heading of the current camera. Set by makeFilm before every shot.
const nrm = a => Math.atan2(sin(a), cos(a));
// world heading -> yaw as this camera sees it. 0 = toward +z, PI = toward -z, PI/2 = toward +x. Exact side views are turned a little to camera so the face shows.
export const Y = h => { const n = nrm(h - VW), q = abs(n), s = Math.sign(n) || 1; return q > 1.18 && q < 1.95 ? s * 1.18 : n; };
export const TOCAM = () => VW; // heading that looks straight into the camera
// face with blinking and an open mouth:  fc(F.deadpan, t, seed, say(T, [start, end]))
export const fc = (f, t, seed = 0, mouth = 0, o = {}) => ({...f, eyes: (f.eyes ?? .42) * (f.happy ? 1 : blink(t, seed)), mouthOpen: mouth || f.mouthOpen || 0, t, ...o});
export const say = (T, ...windows) => talk(T, windows);
export const fist = (x, y, item, o = {}) => ({x, y, shape: 'fist', item, ...o}), open = (x, y, o = {}) => ({x, y, shape: 'open', ...o}), point = (x, y, o = {}) => ({x, y, shape: 'point', ...o});
export const who = (w, pos, heading, face, o = {}) => ({who: w, pos, yaw: Y(heading), ...face, ...o});
export const me = (pos, heading, face, o = {}) => who('tilo', pos, heading, face, o); // the hero
// really walks: walk('mina', T, [[t0, [x, y, z]], [t1, [x, y, z]]], {end: heading after stopping, start, run, back, carry: 1 = I pose the hands}, face, extra)
export const walk = (w, T, path, o = {}, face = FACE.deadpan, x = {}) => { const e = {...o, view: VW}; if (o.end !== undefined) e.end = Y(o.end); if (o.start !== undefined) e.start = Y(o.start); const g = go(w, T, path, e); return {...g, ...face, ...x, headRoll: g.headRoll + (x.headRoll || 0), lean: g.lean + (x.lean || 0)}; };
// sits: seat = seat height in metres. Put pos just in front of the seat.
export const sits = (w, pos, heading, face, {seat = .45, ...o} = {}) => ({...who(w, pos, heading, face), ...POSE.sit(w, {yaw: Y(heading), seat}), ...o});
// a hand that talks along with the mouth value m
export const gab = (h, T, m, seed = 0) => { if (!m || h.x === undefined) return h; const b = beat(T, seed); return {...h, x: h.x + b.dx, y: h.y + b.dy, rot: (h.rot || 0) + b.dr}; };
// cam(from, look, fov, to, look2, fov2). With only three values it is a slow push-in.
export const cam = (p, t, fov = 36, p2, t2, f2) => ({from: {p, t, fov}, to: {p: p2 || p.map((v, i) => v + (t[i] - v) * .14), t: t2 || t, fov: f2 || fov}});
// 0..1 hit envelope around given moments: knocks, slams, landings, nods
export const bang = (T, ...ts) => { let k = 0; for (const a of ts) k = Math.max(k, T < a ? ramp(T, a - .1, a, ease.in) : 1 - ramp(T, a + .05, a + .26)); return k; };
export const day = text => ({text, at: .15, until: 2.4});
export const TINT = {night: '#f3f4fd', dusk: '#f6eefa', indoorNight: '#fcf6f8', dark: '#d0d6f4', memory: '#fff8f0'};
const BALL = K.S0(), DMs = {}, DM = (c, o) => { const k = c + Math.round(o * 8); return DMs[k] || (DMs[k] = K.M(c, {transparent: true, opacity: Math.round(o * 8) / 8 * .85, depthWrite: false})); };
// ring of dust when something heavy lands at T0
export const dust = (add, T, T0, {x = 0, z = 0, col = '#e6d0ba', n = 22, r = .6} = {}) => { const u = (T - T0) / .8; if (u < 0 || u > 1) return; for (let i = 0; i < n; i++) { const a = i / n * 6.283, w = .5 + (i * 37 % 10) / 14, b = add(K.mesh(BALL, DM(col, 1 - u), x + sin(a) * (r + u * 1.3 * w), .1 + u * .6 * w, z + cos(a) * (r + u * 1.3 * w))); b.scale.setScalar((.1 + .3 * u) * w); b.castShadow = false; } };
/* The film. Collect shots with S(startTimeInVoiceOver, 'the line being spoken', {set, setOpts, cam, label, dof, tint, shake, open, C, U}).
   C(t, T) -> list of people and {insert}.  U({s, add}, T) -> move handles of the set, add props.  open(t, T) -> 0..1 how far the front door is open. */
export function director() { const L = []; return {L, S: (T0, line, o) => { L.push({T0, line, ...o}); }}; }
const DEF = new WeakMap();
const reset = q => { // every handle back to normal, so no frame depends on the frame before it
  if (!DEF.has(q)) { const d = []; const keep = (o, deep) => { if (!o?.isObject3D) return; d.push([o, o.position.clone(), o.rotation.clone(), o.scale.clone(), o.visible, o.intensity]); if (deep) o.children.forEach(c => keep(c)); }; for (const k of Object.keys(q)) if (!['scene', 'light', 'casters', 'dyn', 'g'].includes(k)) { const v = q[k]; if (Array.isArray(v)) v.forEach(o => keep(o)); else keep(v, k !== 'group' && k !== 'house'); } DEF.set(q, d); }
  for (const [o, p, r, s, v, i] of DEF.get(q)) { o.position.copy(p); o.rotation.copy(r); o.scale.copy(s); o.visible = v; if (i !== undefined) o.intensity = i; } if (typeof q.leaf === 'function') q.leaf(0); if (typeof q.clock === 'function') q.clock(8, 0); };
export function makeFilm(L, {format = '16:9', end, fps = 24, audio = null, sfx = null, sfxVolume = 1, title = ''}) { const tall = format === '9:16', sq = format === '1:1'; L.sort((a, b) => a.T0 - b.T0);
  return {fps, title, format, width: tall || sq ? 1080 : 1920, height: tall ? 1920 : 1080, audio, sfx, sfxVolume, shots: L.map((s, i) => { const n = L[i + 1]?.T0 ?? end, dur = Math.round(n * fps) / fps - Math.round(s.T0 * fps) / fps, f = (tall && s.camTall || s.cam).from, V0 = Math.atan2(f.p[0] - f.t[0], f.p[2] - f.t[2]);
    const o = {...s, ...(tall && s.camTall ? {cam: s.camTall, exact: true} : {}), dur, long: dur > 4.2, chars: t => { const T = t + s.T0; VW = V0; return (s.C ? s.C(t, T) : []).filter(Boolean).map((a, k) => life(a, T, k)); }, update: c => { const T = c.t + s.T0; VW = V0; reset(c.s); if (s.open && c.s.leaf) c.s.leaf(s.open(c.t, T)); s.U?.(c, T); if (s.expoF) o.expo = s.expoF(T); if (s.tintF) o.tint = s.tintF(T); }}; return o; })}; }
