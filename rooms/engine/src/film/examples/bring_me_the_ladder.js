// THE FILM. This is the only file you rewrite for a new video. Times inside a shot are local seconds.
import {FACE as F, POSE as P, act, join, kf, ramp, blink, talk, ease} from '../../engine/anim.js'; import {ITEM} from '../../engine/items.js'; import * as K from '../../engine/props.js';
const tea = (y, x, o = {}) => ({x, y, shape: 'fist', rot: -.25, bend: 1, item: ITEM.mug(), ...o});
const face = (f, t, seed, m = 0) => ({...f, eyes: (f.eyes ?? .45) * (f.happy ? 1 : blink(t, seed)), mouthOpen: m || f.mouthOpen || 0});
const home = s => { s.shed.visible = true; s.shed.position.set(5.4, 0, -1.1); s.shed.rotation.set(0, -.38, 0); s.shed.scale.setScalar(1); s.mug.visible = false; };
const SEAT = [-3.35, 0, 1.3], sit = P.sit('baba', {seat: .44, yaw: .5});
const baba = (t, f, hand, o = {}) => ({who: 'baba', pos: SEAT, ground: 0, ...sit, hands: [sit.hands[0], hand], ...f, ...o});
const carry = (s, x, z, t, yaw = .15) => { s.shed.visible = true; s.shed.position.set(x, 1.6 + .012 * Math.sin(t * 17), z); s.shed.rotation.set(0, yaw, .02 * Math.sin(t * 6)); };

export const film = {fps: 24, width: 1920, height: 1080, audio: 'vo.wav', shots: [
  // 1 HOOK: the impossible thing, treated as normal
  {dur: 2.8, set: 'yard', cam: {from: {p: [-1.2, 1.55, 9.2], t: [-1, 1.75, 0], fov: 38}, to: {p: [-1, 1.5, 8.7], t: [-.8, 1.7, 0]}},
    update: ({t, s, add}) => { home(s); s.well.userData.set(.4); const tr = add(s._t || (s._t = K.tree({mode: 'green', h: 3, seed: 5}))); tr.position.set(-2.1 + t * .95, 1.42 + .02 * Math.sin(t * 17), 2.75); tr.rotation.z = .05 * Math.sin(t * 8.5); },
    chars: t => [baba(t, face(join(F.sleepy, {lookX: .6, headYaw: .3}), t, .4), tea(-640, 130)), {who: 'kobi', pos: [-2.1 + t * .95, 0, 2.6], ...join(P.walk('kobi', t, {yaw: 1.1}), {hands: P.lift('kobi', t).hands}), ...face(F.deadpan, t, .9)}]},
  // 2 the mentor knows
  {dur: 2.4, set: 'yard', dof: 24, cam: {from: {p: [-2.75, 1.15, 4.3], t: [-3.1, .98, 1.2], fov: 30}, to: {p: [-2.8, 1.15, 3.9], t: [-3.12, 1.0, 1.2]}}, update: ({s}) => home(s),
    chars: t => [baba(t, face(act(t, [[0, {...F.sleepy, lookX: 1, headYaw: .4}], [.9, {...F.suspicious, lookX: 1, headYaw: .45}], [1.6, {...F.smug, lookX: -.6, headYaw: -.5}]]), t, 1.9), act(t, [[0, tea(-590, 130)], [.35, tea(-668, 118, {over: true, bend: -1, rot: -.6})], [1.35, tea(-580, 130)]], .2))]},
  // 3 age label, ordinary chore
  {dur: 3.4, set: 'yard', label: {text: 'Age 11', at: .25, until: 2.9}, cam: {from: {p: [2.6, 1.7, 9.6], t: [.7, 1.45, 0], fov: 36}, to: {p: [1.8, 1.55, 7.6], t: [.4, 1.35, 0]}},
    update: ({t, s}) => { home(s); s.well.userData.set(.5 + t * .33, new K.Vec(-.32, 1.02, .5)); }, chars: t => [{who: 'kobi', pos: [-.5, 0, .55], ...P.pull('kobi', t), ...face(F.deadpan, t, .2)}]},
  // 4 the small favour
  {dur: 3.3, set: 'yard', dof: 18, cam: {from: {p: [-2.2, 1.4, 5.2], t: [-2.85, 1.12, 1.2], fov: 32}, to: {p: [-2.3, 1.4, 4.8], t: [-2.88, 1.14, 1.2]}}, update: ({s}) => home(s),
    chars: t => { const m = talk(t, [[.2, .62], [.95, 1.75], [1.95, 2.95]]), b = {...sit.hands[1], x: 300, y: -690, shape: 'point', rot: -.12, bend: -1}; return [baba(t, face(join(F.happy, {eyes: .5, headYaw: .45, lookX: .5, headPitch: .04 * Math.sin(t * 9) * (m ? 1 : 0)}), t, .7, m), act(t, [[0, tea(-580, 120)], [.12, {x: 250, y: -860, shape: 'open', rot: -1.3, bend: -1}], [.95, tea(-580, 120, {item: null, shape: 'open'})], [1.9, b]]))]; }},
  // 5 the walk, seen from behind
  {dur: 2.75, set: 'yard', cam: {from: {p: [2.5, 1.35, 5.2], t: [4.2, 1.15, 0], fov: 38}, to: {p: [2.9, 1.3, 4.4], t: [4.5, 1.15, 0]}}, update: ({s}) => home(s),
    chars: t => { const k = ramp(t, 0, 1.65, ease.lin), go = t < 1.65, y = 2.55, base = go ? P.walk('kobi', t, {yaw: y}) : {yaw: y}; const pull = t > 1.95 ? 7 * Math.sin(t * 34) : 0; return [{who: 'kobi', pos: [3.35 + k * 1.3, 0, 1.9 - k * 1.35], ...base, ...(go ? {} : {lean: t > 1.95 ? -.12 : 0, hands: [{}, act(t, [[0, {x: 90, y: -470, shape: 'relax'}], [1.7, {x: 150 + pull, y: -560, shape: 'fist', rot: -.2, over: true}]])]}), ...face(F.deadpan, t, 0)}]; }},
  // 6 look at the camera
  {dur: 1.45, set: 'yard', dof: 26, cam: {from: {p: [4.1, 1.22, 3.1], t: [4.68, 1.02, .5], fov: 30}, to: {p: [4.15, 1.22, 2.85], t: [4.68, 1.04, .5]}}, update: ({s}) => home(s),
    chars: t => { const y = act(t, [[0, 2.6], [.18, -.12]], .2), f = act(t, [[0, F.deadpan], [.75, F.raise], [1.12, F.smug]], .14); return [{who: 'kobi', pos: [4.68, 0, .55], yaw: y, prev: t < .4 ? {yaw: act(t - .04, [[0, 2.6], [.18, -.12]], .2)} : null, ...face(f, t, 2.2)}]; }},
  // 7 PAYOFF: he brings the shed
  {dur: 2.7, set: 'yard', shake: t => t > 1.95 ? Math.max(0, 1 - (t - 1.95) * 3) : 0, cam: {from: {p: [-3.9, .75, 6.6], t: [-1.7, 1.75, .5], fov: 42}, to: {p: [-3.8, .7, 6.2], t: [-1.65, 1.8, .5]}},
    update: ({t, s}) => { home(s); carry(s, kf(t, [[0, 2.6], [1.95, -.75]], ease.lin), 1.5, t < 1.95 ? t : 0); },
    chars: t => { const x = kf(t, [[0, 2.6], [1.95, -.75]], ease.lin), go = t < 1.95; return [baba(t, face(act(t, [[0, {...F.sleepy, headYaw: -.6}], [1.25, {...F.raise, headYaw: .5, lookX: 1}], [1.95, {...F.wide, headYaw: .7, lookX: 1, headPitch: .16, headY: -14}]]), t, .5), tea(-580, 130)), {who: 'kobi', pos: [x, 0, 1.5], ...join(go ? P.walk('kobi', t, {yaw: -1.1, speed: .95}) : {yaw: -.55}, {hands: P.lift('kobi', t, {wob: go ? 1 : 0}).hands}), ...face(F.deadpan, t, 1.2)}]; }},
  // 8 reaction
  {dur: 2.4, set: 'yard', dof: 22, tint: '#fbf5fa', cam: {from: {p: [-2.35, 1.15, 4.1], t: [-2.95, 1.05, 1.2], fov: 30}, to: {p: [-2.45, 1.15, 3.6], t: [-3.0, 1.06, 1.2]}}, update: ({s}) => { home(s); carry(s, -.75, 1.5, 0); },
    chars: t => { const m = talk(t, [[.25, 1.0], [1.45, 2.05]]); return [baba(t, face(join(act(t, [[0, F.wide], [1.15, F.worried], [1.75, F.deadpan]]), {headYaw: .5, lookX: 1, headPitch: t < 1.15 ? .14 : .02}), t, 2.6, m), act(t, [[0, tea(-580, 130)], [1.3, tea(-550, 120)]]))]; }},
  // 9 punchline
  {dur: 1.75, set: 'yard', dof: 20, tint: '#fbf5fa', cam: {from: {p: [-1.15, .78, 4.2], t: [-.75, 1.27, 1.5], fov: 33}, to: {p: [-1.12, .78, 3.95], t: [-.75, 1.28, 1.5]}}, update: ({t, s}) => { home(s); carry(s, -.75, 1.5, t); },
    chars: t => [{who: 'kobi', pos: [-.75, 0, 1.5], yaw: -.35, ...P.lift('kobi', t), ...face(act(t, [[0, F.deadpan], [1.15, F.raise]]), t, .55, talk(t, [[.2, 1.0]]))}]},
  // 10 release + last gag: the ladder slides out by itself
  {dur: 4.35, set: 'yard', cam: {from: {p: [-2.5, 1.35, 6.6], t: [-1.95, 1.5, 1], fov: 36}, to: {p: [-1.9, 1.9, 10.4], t: [-1.3, 1.7, 0]}}, shake: t => t > 2.62 ? Math.max(0, 1 - (t - 2.62) * 4) * .7 : 0,
    update: ({t, s, add}) => { home(s); carry(s, -.75, 1.5, t); const l = add(s._l || (s._l = K.ladder(1.7))); l.visible = t > 2.2; const k = ramp(t, 2.2, 2.62, ease.in), a = ramp(t, 2.62, 3.2, ease.in); l.position.set(.02, 1.65 - 1.65 * k, 2.55); l.rotation.set(0, .15, -1.52 * a); },
    chars: t => [baba(t, face(act(t, [[0, {...F.wide, headYaw: .6, lookX: 1}], [2.85, {...F.deadpan, headYaw: .6, lookX: 1, headPitch: -.1}], [3.5, {...F.sleepy, headYaw: -.2}]]), t, .8), act(t, [[0, tea(-580, 130)], [3.5, tea(-668, 118, {over: true, bend: -1, rot: -.6})]], .22)), {who: 'kobi', pos: [-.75, 0, 1.5], yaw: act(t, [[0, -.35], [2.75, .4], [3.6, -.05]]), ...P.lift('kobi', t), ...face(act(t, [[0, F.deadpan], [2.8, F.raise], [3.6, F.deadpan]]), t, 1.7)}]},
]};
