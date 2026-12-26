// Still pictures for the channel: t=.5 thumbnail, 1.5 banner, 2.5 avatar
import {RM, K, I, F, fc, open, who, cam, director, makeFilm} from './brandkit.js';
const {L, S} = director();
const shoe = {wear: {shoe2: '#ff7a2e'}};
const TC = cam([2.55, 1.5, 2.95], [2.55, 1.5, -2], 37); TC.to = TC.from;
S(0, 'thumb', {set: 'hall', setOpts: {time: 'day'}, dof: 0, cam: TC,
  U: ({s, add}) => { [0, 1, 2, 3, 4].forEach(i => s.show(i, [0, 0, 0, 0, .35][i])); s.leaves[1].rotation.y = -2.3;
    const d = add(RM.bigDog()); d.scale.setScalar(.56); d.position.set(1.72, .0, -2.6); d.rotation.y = .16; const u = d.userData; if (u.jaw) u.jaw.rotation.x = .4; if (u.head) u.head.rotation.set(.05, .15, .12); s.pic.visible = false; },
  C: t => [who('tilo', [3.12, 0, .9], -.1, {...F.wide, mouthOpen: .9, t: 1}, {hands: [open(-245, -800, {rot: -2.2}), open(245, -800, {rot: -.9})], ...shoe})]});
const BC = cam([0, 2.0, 20], [0, 1.72, 0], 30), IC = cam([0, 1.75, 11], [0, 1.52, 0], 24); BC.to = BC.from; IC.to = IC.from;
S(1, 'banner', {set: 'town', dof: 0, cam: BC, C: () => []});
S(2, 'avatar', {set: 'icon', dof: 0, cam: IC, C: () => []});
/* thumbnails: only the 3D back plate; the hero is drawn on top in brand_text.py */
const D1 = cam([0, 2.9, 11.5], [0, 2.95, 0], 32), D2 = cam([-.6, 2.8, 12], [-.6, 2.75, 0], 32); D1.to = D1.from; D2.to = D2.from;
S(3, 'thumbA', {set: 'thumbDog', dof: 0, cam: D1, C: () => []});
S(4, 'thumbB', {set: 'thumbDoors', dof: 0, cam: D2, C: () => []});
export const film = makeFilm(L, {end: 5, fps: 60, title: 'brand'});
