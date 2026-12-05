import React, { useMemo } from "react";
import * as THREE from "three";

// Flat 2D characters drawn on a canvas and placed in the 3D world as alpha-tested planes.
// They receive scene light (standard material) and cast shadows (custom depth/distance materials).

const INK = "#1d1a24";

export type Hat = "none" | "pith" | "nonla" | "cap" | "bun" | "kepi" | "helmet" | "beret" | "fieldcap" | "headcloth" | "nemes" | "wig" | "capotain" | "captain" | "furhood" | "souwester" | "dixie" | "fedora" | "aviator" | "bowler";
export type Eyes = "dot" | "shock" | "happy" | "squint" | "angry" | "side" | "big" | "worried" | "sly" | "fierce";
export type Mouth = "smile" | "open" | "flat" | "grin" | "frown" | "o" | "teeth" | "smirk";
export type Prop = "none" | "tail" | "scissors" | "net" | "rat" | "lantern" | "stamp" | "tailNoRat" | "clipboard" | "binoculars" | "handset" | "brush" | "patch" | "papyrus" | "bread" | "jar" | "chisel" | "torch" | "spyglass" | "map" | "spoon" | "gavel" | "paper" | "cup";

export type CharSpec = {
  skin?: string;
  outfit: string;
  outfit2?: string; // trousers
  hat?: Hat;
  hatColor?: string;
  hair?: string;
  mustache?: boolean;
  tie?: boolean;
  buttons?: boolean;
  apron?: string;
  headphones?: boolean;
  scarf?: string;
  kilt?: string; // Egyptian linen skirt over the lower body
  collar?: string; // broad beaded collar
  beard?: string; // full beard colour
  goggles?: boolean; // flying goggles pushed up on the forehead
  braid?: boolean; // gold braid on a peaked cap
  headScale?: number; // >1 = bigger cartoon head (new style)
  patch?: string; // inmate number on the chest
  stripes?: string; // horizontal stripes over the outfit
};

export type Pose = {
  eyes?: Eyes;
  mouth?: Mouth;
  // shoulder / elbow angles in degrees, 0 = arm hanging down, positive = forward/up (towards screen right for R)
  armL?: [number, number];
  armR?: [number, number];
  legSwing?: number; // -1..1 walk phase amplitude
  propR?: Prop;
  propL?: Prop;
  lookX?: number; // pupils offset -1..1
  blink?: boolean;
  sweat?: boolean;
  headTilt?: number;
  squash?: number; // 1 = normal, <1 squash for bounce
};

const W = 512, H = 1024; // canvas size; plane is 1 x 2 units

function drawLimb(c: CanvasRenderingContext2D, x: number, y: number, a1: number, a2: number, l1: number, l2: number, side: number) {
  const r1 = ((a1 * side) * Math.PI) / 180;
  const ex = x + Math.sin(r1) * l1, ey = y + Math.cos(r1) * l1;
  const r2 = r1 + ((a2 * side) * Math.PI) / 180;
  const hx = ex + Math.sin(r2) * l2, hy = ey + Math.cos(r2) * l2;
  c.beginPath();
  c.moveTo(x, y);
  c.quadraticCurveTo(ex, ey, hx, hy);
  c.stroke();
  return [hx, hy, r2] as const;
}

function drawProp(c: CanvasRenderingContext2D, prop: Prop, x: number, y: number, ang: number, t: number) {
  c.save();
  c.translate(x, y);
  c.lineCap = "round";
  if (prop === "tail" || prop === "tailNoRat") {
    c.strokeStyle = "#e7a3a6";
    c.lineWidth = 9;
    c.beginPath();
    c.moveTo(0, 0);
    c.bezierCurveTo(10, 40 + Math.sin(t) * 8, -25, 70, 5, 110 + Math.sin(t * 1.3) * 6);
    c.stroke();
    c.strokeStyle = INK;
    c.lineWidth = 3;
    c.stroke();
  } else if (prop === "scissors") {
    c.rotate(-0.6 + Math.sin(t * 3) * 0.25);
    c.fillStyle = "#c9ced6";
    c.strokeStyle = INK;
    c.lineWidth = 6;
    for (const s of [-1, 1]) {
      c.beginPath();
      c.moveTo(0, 0);
      c.lineTo(s * 12, -70);
      c.lineTo(s * 2, -70);
      c.closePath();
      c.fill();
      c.stroke();
      c.beginPath();
      c.arc(s * 14, 18, 13, 0, Math.PI * 2);
      c.stroke();
    }
  } else if (prop === "net") {
    c.strokeStyle = "#7a5230";
    c.lineWidth = 10;
    c.beginPath();
    c.moveTo(0, 0);
    c.lineTo(0, -160);
    c.stroke();
    c.strokeStyle = INK;
    c.lineWidth = 5;
    c.beginPath();
    c.ellipse(0, -200, 45, 40, 0, 0, Math.PI * 2);
    c.stroke();
    c.lineWidth = 2;
    for (let i = -40; i <= 40; i += 14) {
      c.beginPath();
      c.moveTo(i, -235);
      c.lineTo(i * 0.6, -165);
      c.stroke();
    }
  } else if (prop === "rat") {
    drawRat(c, -40, 0, 0.6, true, t, false);
  } else if (prop === "lantern") {
    c.strokeStyle = INK;
    c.lineWidth = 5;
    c.beginPath();
    c.moveTo(0, 0);
    c.lineTo(0, 25);
    c.stroke();
    c.fillStyle = "#ffd27a";
    c.fillRect(-18, 25, 36, 44);
    c.strokeRect(-18, 25, 36, 44);
    c.fillStyle = "#3b2a1c";
    c.fillRect(-22, 20, 44, 8);
    c.fillRect(-22, 66, 44, 8);
  } else if (prop === "stamp") {
    c.fillStyle = "#6b3b1f";
    c.strokeStyle = INK;
    c.lineWidth = 5;
    c.fillRect(-10, -45, 20, 40);
    c.strokeRect(-10, -45, 20, 40);
    c.fillStyle = "#b3262e";
    c.fillRect(-24, -8, 48, 16);
    c.strokeRect(-24, -8, 48, 16);
  } else if (prop === "clipboard") {
    c.rotate(0.15);
    c.fillStyle = "#a0703f";
    c.strokeStyle = INK;
    c.lineWidth = 5;
    c.fillRect(-35, -50, 70, 95);
    c.strokeRect(-35, -50, 70, 95);
    c.fillStyle = "#f4efe2";
    c.fillRect(-27, -40, 54, 78);
    c.fillStyle = "#555";
    for (let i = 0; i < 5; i++) c.fillRect(-20, -30 + i * 14, 40 - (i % 2) * 12, 3);
  } else if (prop === "binoculars") {
    c.fillStyle = "#2b2b2b";
    c.strokeStyle = INK;
    c.lineWidth = 6;
    for (const s of [-1, 1]) {
      c.beginPath();
      c.roundRect(s * 26 - 20, -60, 40, 62, 10);
      c.fill();
      c.stroke();
      c.fillStyle = "#8fb3d9";
      c.beginPath();
      c.arc(s * 26, -60, 14, 0, Math.PI * 2);
      c.fill();
      c.stroke();
      c.fillStyle = "#2b2b2b";
    }
  } else if (prop === "handset") {
    c.rotate(-0.5);
    c.fillStyle = "#2f3324";
    c.strokeStyle = INK;
    c.lineWidth = 6;
    c.beginPath();
    c.roundRect(-12, -70, 24, 100, 8);
    c.fill();
    c.stroke();
    c.beginPath();
    c.ellipse(0, -72, 20, 14, 0, 0, Math.PI * 2);
    c.ellipse(0, 32, 20, 14, 0, 0, Math.PI * 2);
    c.fill();
    c.stroke();
    c.lineWidth = 3;
    c.beginPath();
    for (let i = 0; i < 6; i++) c.arc(4, 50 + i * 12, 6, 0, Math.PI * 2);
    c.stroke();
  } else if (prop === "brush") {
    c.rotate(-0.9 + Math.sin(t * 4) * 0.3);
    c.strokeStyle = "#a0703f";
    c.lineWidth = 10;
    c.beginPath();
    c.moveTo(0, 20);
    c.lineTo(0, -80);
    c.stroke();
    c.fillStyle = "#4f6b2e";
    c.strokeStyle = INK;
    c.lineWidth = 5;
    c.beginPath();
    c.moveTo(-10, -78);
    c.quadraticCurveTo(0, -120, 10, -78);
    c.closePath();
    c.fill();
    c.stroke();
  } else if (prop === "papyrus") {
    c.rotate(-0.2);
    c.fillStyle = "#e8d6a4";
    c.strokeStyle = INK;
    c.lineWidth = 5;
    c.fillRect(-46, -70, 92, 64);
    c.strokeRect(-46, -70, 92, 64);
    for (const s of [-1, 1]) {
      c.beginPath();
      c.ellipse(s * 50, -38, 10, 36, 0, 0, Math.PI * 2);
      c.fillStyle = "#d6bf85";
      c.fill();
      c.stroke();
    }
    c.strokeStyle = "rgba(40,30,20,0.7)";
    c.lineWidth = 3;
    for (let i = 0; i < 4; i++) {
      c.beginPath();
      c.moveTo(-34, -58 + i * 13);
      c.lineTo(28 - (i % 2) * 14, -58 + i * 13);
      c.stroke();
    }
  } else if (prop === "bread") {
    c.fillStyle = "#c98a4a";
    c.strokeStyle = INK;
    c.lineWidth = 5;
    c.beginPath();
    c.moveTo(-26, -6);
    c.lineTo(0, -70);
    c.lineTo(26, -6);
    c.closePath();
    c.fill();
    c.stroke();
  } else if (prop === "jar") {
    c.fillStyle = "#b5653a";
    c.strokeStyle = INK;
    c.lineWidth = 5;
    c.beginPath();
    c.moveTo(-12, -86);
    c.lineTo(12, -86);
    c.quadraticCurveTo(40, -50, 24, 0);
    c.lineTo(-24, 0);
    c.quadraticCurveTo(-40, -50, -12, -86);
    c.closePath();
    c.fill();
    c.stroke();
  } else if (prop === "spoon") {
    c.rotate(-0.4);
    c.strokeStyle = "#cfd5dc";
    c.lineWidth = 9;
    c.beginPath();
    c.moveTo(0, 18);
    c.lineTo(0, -48);
    c.stroke();
    c.fillStyle = "#dfe5ec";
    c.strokeStyle = INK;
    c.lineWidth = 5;
    c.beginPath();
    c.ellipse(0, -66, 15, 22, 0, 0, Math.PI * 2);
    c.fill();
    c.stroke();
  } else if (prop === "gavel") {
    c.rotate(-0.9);
    c.strokeStyle = "#6b3f1f";
    c.lineWidth = 12;
    c.beginPath();
    c.moveTo(0, 20);
    c.lineTo(0, -70);
    c.stroke();
    c.fillStyle = "#7a4622";
    c.strokeStyle = INK;
    c.lineWidth = 6;
    c.beginPath();
    c.roundRect(-46, -104, 92, 40, 10);
    c.fill();
    c.stroke();
  } else if (prop === "paper") {
    c.fillStyle = "#efe9dc";
    c.strokeStyle = INK;
    c.lineWidth = 5;
    c.beginPath();
    c.rect(-70, -120, 140, 170);
    c.fill();
    c.stroke();
    c.fillStyle = "#2a2a2a";
    c.fillRect(-56, -108, 112, 14);
    c.fillStyle = "rgba(40,40,40,0.5)";
    for (let i = 0; i < 7; i++) c.fillRect(-56, -82 + i * 16, i % 3 === 2 ? 70 : 112, 6);
  } else if (prop === "cup") {
    c.fillStyle = "#f4f2ec";
    c.strokeStyle = INK;
    c.lineWidth = 5;
    c.beginPath();
    c.roundRect(-20, -40, 40, 40, 6);
    c.fill();
    c.stroke();
    c.beginPath();
    c.ellipse(-50, -2, 46, 8, 0, 0, Math.PI * 2);
    c.fill();
    c.stroke();
  } else if (prop === "chisel") {
    c.rotate(-0.5 + Math.sin(t * 6) * 0.2);
    c.strokeStyle = "#a0703f";
    c.lineWidth = 14;
    c.beginPath();
    c.moveTo(0, 20);
    c.lineTo(0, -60);
    c.stroke();
    c.strokeStyle = "#b87333";
    c.lineWidth = 9;
    c.beginPath();
    c.moveTo(0, -60);
    c.lineTo(0, -100);
    c.stroke();
  } else if (prop === "torch") {
    c.strokeStyle = "#7a5230";
    c.lineWidth = 10;
    c.beginPath();
    c.moveTo(0, 20);
    c.lineTo(0, -70);
    c.stroke();
    const fl = Math.sin(t * 17) * 4;
    c.fillStyle = "#ffb347";
    c.beginPath();
    c.moveTo(-16, -70);
    c.quadraticCurveTo(-14 + fl, -120, 0, -135 + fl);
    c.quadraticCurveTo(14 + fl, -120, 16, -70);
    c.closePath();
    c.fill();
    c.fillStyle = "#fff2b0";
    c.beginPath();
    c.ellipse(0, -88, 7, 14, 0, 0, Math.PI * 2);
    c.fill();
  } else if (prop === "spyglass") {
    c.rotate(-0.9);
    c.strokeStyle = INK;
    c.lineWidth = 6;
    const segs: [number, number, string][] = [[-30, 26, "#b8862e"], [-2, 22, "#d9a948"], [24, 18, "#b8862e"], [46, 15, "#e3bb5c"]];
    for (const [x, r, col] of segs) {
      c.fillStyle = col;
      c.beginPath();
      c.roundRect(x - 12, -r, 34, r * 2, 5);
      c.fill();
      c.stroke();
    }
    c.fillStyle = "#3b3226";
    c.beginPath();
    c.roundRect(-44, -26, 16, 52, 4);
    c.fill();
    c.stroke();
  } else if (prop === "map") {
    c.rotate(-0.15);
    c.fillStyle = "#e8d6a6";
    c.strokeStyle = INK;
    c.lineWidth = 6;
    c.beginPath();
    c.moveTo(-10, -70);
    c.lineTo(110, -78);
    c.lineTo(116, 36);
    c.lineTo(-4, 44);
    c.closePath();
    c.fill();
    c.stroke();
    c.strokeStyle = "#8a5a2a";
    c.lineWidth = 4;
    c.setLineDash([8, 7]);
    c.beginPath();
    c.moveTo(8, 26);
    c.bezierCurveTo(40, -10, 60, 20, 90, -44);
    c.stroke();
    c.setLineDash([]);
    c.strokeStyle = "#b3262c";
    c.lineWidth = 6;
    c.beginPath();
    c.moveTo(82, -54);
    c.lineTo(98, -36);
    c.moveTo(98, -54);
    c.lineTo(82, -36);
    c.stroke();
  } else if (prop === "patch") {
    c.fillStyle = "#c9a227";
    c.strokeStyle = INK;
    c.lineWidth = 6;
    c.beginPath();
    c.moveTo(-30, -60);
    c.lineTo(30, -60);
    c.lineTo(30, -10);
    c.quadraticCurveTo(0, 15, -30, -10);
    c.closePath();
    c.fill();
    c.stroke();
    c.fillStyle = "#2a4d8f";
    c.beginPath();
    c.arc(0, -32, 14, 0, Math.PI * 2);
    c.fill();
  }
  c.restore();
}

export function drawRat(
  c: CanvasRenderingContext2D,
  x: number,
  y: number,
  s: number,
  tail: boolean,
  t: number,
  running: boolean,
) {
  c.save();
  c.translate(x, y);
  c.scale(s, s);
  c.lineCap = "round";
  c.lineJoin = "round";
  // tail
  if (tail) {
    c.strokeStyle = INK;
    c.lineWidth = 12;
    c.beginPath();
    c.moveTo(-70, 10);
    c.bezierCurveTo(-120, 0 + Math.sin(t * 2) * 15, -150, 50, -190, 20 + Math.sin(t * 2 + 1) * 18);
    c.stroke();
    c.strokeStyle = "#e7a3a6";
    c.lineWidth = 6;
    c.stroke();
  } else {
    // stump
    c.fillStyle = "#e7a3a6";
    c.strokeStyle = INK;
    c.lineWidth = 5;
    c.beginPath();
    c.ellipse(-80, 12, 10, 8, 0, 0, Math.PI * 2);
    c.fill();
    c.stroke();
  }
  // legs
  const ph = running ? t * 2.2 : 0;
  c.strokeStyle = INK;
  c.lineWidth = 9;
  for (const [lx, o] of [[-40, 0], [-20, Math.PI], [35, Math.PI * 0.5], [55, Math.PI * 1.5]] as const) {
    c.beginPath();
    c.moveTo(lx, 30);
    c.lineTo(lx + Math.sin(ph + o) * 14, 62);
    c.stroke();
  }
  // body
  c.fillStyle = "#8d8a93";
  c.strokeStyle = INK;
  c.lineWidth = 8;
  c.beginPath();
  c.ellipse(-5, 12, 80, 45, 0, 0, Math.PI * 2);
  c.fill();
  c.stroke();
  // belly light
  c.fillStyle = "#b6b2bb";
  c.beginPath();
  c.ellipse(5, 32, 50, 16, 0, 0, Math.PI * 2);
  c.fill();
  // head
  c.fillStyle = "#8d8a93";
  c.beginPath();
  c.moveTo(50, -18);
  c.quadraticCurveTo(120, -10, 128, 18);
  c.quadraticCurveTo(110, 40, 55, 40);
  c.closePath();
  c.fill();
  c.stroke();
  // ear
  c.fillStyle = "#e7a3a6";
  c.beginPath();
  c.ellipse(58, -22, 20, 24, -0.3, 0, Math.PI * 2);
  c.fill();
  c.stroke();
  // eye + nose
  c.fillStyle = INK;
  c.beginPath();
  c.arc(92, 4, 7, 0, Math.PI * 2);
  c.fill();
  c.fillStyle = "#e7778a";
  c.beginPath();
  c.arc(128, 17, 9, 0, Math.PI * 2);
  c.fill();
  c.restore();
}

// Proportions follow the reference shorts: big round white head with a thin hand-drawn outline,
// small egg-shaped body with clothing details, thin black stick limbs with dot hands, long legs.
const LIMB = 11;

function wobblyCircle(c: CanvasRenderingContext2D, r: number, seed: number) {
  c.beginPath();
  const n = 48;
  for (let i = 0; i <= n; i++) {
    const a = (i / n) * Math.PI * 2;
    const rr = r * (1 + 0.012 * Math.sin(a * 3 + seed) + 0.008 * Math.sin(a * 7 + seed * 2));
    const x = Math.cos(a) * rr, y = Math.sin(a) * rr;
    if (i === 0) c.moveTo(x, y);
    else c.lineTo(x, y);
  }
  c.closePath();
}

export function drawChar(c: CanvasRenderingContext2D, spec: CharSpec, pose: Pose, t: number) {
  c.clearRect(0, 0, W, H);
  c.lineCap = "round";
  c.lineJoin = "round";
  const cx = W / 2;
  const skin = spec.skin ?? "#fbf8f2";
  const sq = pose.squash ?? 1;
  const ground = 1004;
  const hipY = 650 + (1 - sq) * 40;
  const bodyTop = 405 + (1 - sq) * 70;
  const headR = 138;
  const hs = spec.headScale ?? 1;
  const headY = bodyTop - (headR - 30) * hs;
  const sw = pose.legSwing ?? 0;

  // legs: thin sticks with a soft knee, tiny feet
  c.strokeStyle = INK;
  c.lineWidth = LIMB;
  for (const [side, ph] of [[-1, 1], [1, -1]] as const) {
    const a = (sw * 24 * ph * Math.PI) / 180;
    const x0 = cx + side * 30, y0 = hipY - 12;
    const L = ground - y0;
    const fx = x0 + Math.sin(a) * L + side * 6, fy = y0 + Math.cos(a) * L;
    const kx = (x0 + fx) / 2 + side * 10 + Math.abs(sw) * 14 * ph, ky = (y0 + fy) / 2;
    c.beginPath();
    c.moveTo(x0, y0);
    c.quadraticCurveTo(kx, ky, fx, fy);
    c.stroke();
    c.fillStyle = INK;
    c.beginPath();
    c.ellipse(fx + side * 12, fy - 4, 20, 8, 0, 0, Math.PI * 2);
    c.fill();
  }

  const armL = pose.armL ?? [12, 10];
  const armR = pose.armR ?? [12, 10];
  const shY = bodyTop + 55;
  // back arm
  c.strokeStyle = INK;
  c.lineWidth = LIMB;
  const [lhx, lhy, lr] = drawLimb(c, cx - 62, shY, armL[0], armL[1], 105, 100, -1);

  // body: egg shape, narrow shoulders, wider hips
  const bwTop = 126, bwBot = 176;
  const bodyPath = () => {
    c.beginPath();
    c.moveTo(cx - bwTop / 2, bodyTop + 10);
    c.bezierCurveTo(cx - bwTop / 2 - 10, bodyTop + 120, cx - bwBot / 2 - 8, hipY - 80, cx - bwBot / 2 + 6, hipY - 18);
    c.quadraticCurveTo(cx - bwBot / 2 + 16, hipY + 4, cx - 30, hipY + 4);
    c.lineTo(cx + 30, hipY + 4);
    c.quadraticCurveTo(cx + bwBot / 2 - 16, hipY + 4, cx + bwBot / 2 - 6, hipY - 18);
    c.bezierCurveTo(cx + bwBot / 2 + 8, hipY - 80, cx + bwTop / 2 + 10, bodyTop + 120, cx + bwTop / 2, bodyTop + 10);
    c.quadraticCurveTo(cx, bodyTop - 14, cx - bwTop / 2, bodyTop + 10);
    c.closePath();
  };
  bodyPath();
  c.fillStyle = spec.outfit;
  c.fill();
  c.save();
  c.clip();
  if (spec.outfit2) {
    // belt / sash band
    c.fillStyle = spec.outfit2;
    c.fillRect(cx - 120, hipY - 78, 240, 30);
    c.fillStyle = "#c9a85a";
    c.fillRect(cx - 14, hipY - 76, 28, 26);
  }
  if (spec.apron) {
    c.fillStyle = spec.apron;
    c.beginPath();
    c.roundRect(cx - 52, bodyTop + 70, 104, hipY - bodyTop - 66, 14);
    c.fill();
  }
  if (spec.kilt) {
    c.fillStyle = spec.kilt;
    c.fillRect(cx - 120, hipY - 92, 240, 120);
    c.strokeStyle = "rgba(60,50,30,0.35)";
    c.lineWidth = 3;
    for (let i = -4; i <= 4; i++) {
      c.beginPath();
      c.moveTo(cx + i * 18, hipY - 88);
      c.lineTo(cx + i * 22, hipY + 4);
      c.stroke();
    }
    c.fillStyle = "#c9a85a";
    c.fillRect(cx - 120, hipY - 96, 240, 12);
  }
  if (spec.collar) {
    for (let k = 0; k < 3; k++) {
      c.fillStyle = k % 2 ? "#d4af37" : spec.collar;
      c.beginPath();
      c.ellipse(cx, bodyTop + 4, 76 - k * 0, 58 - k * 15, 0, 0, Math.PI);
      c.fill();
    }
  }
  // collar V + pockets read as uniform detail
  c.strokeStyle = "rgba(20,18,26,0.55)";
  c.lineWidth = 4;
  c.beginPath();
  c.moveTo(cx - 34, bodyTop + 2);
  c.lineTo(cx, bodyTop + 46);
  c.lineTo(cx + 34, bodyTop + 2);
  c.stroke();
  if (spec.buttons) {
    for (const s of [-1, 1]) {
      c.strokeRect(cx + s * 36 - 20, bodyTop + 70, 40, 30);
    }
    c.fillStyle = "rgba(20,18,26,0.7)";
    for (let i = 0; i < 4; i++) {
      c.beginPath();
      c.arc(cx, bodyTop + 66 + i * 42, 5, 0, Math.PI * 2);
      c.fill();
    }
  }
  if (spec.stripes) {
    c.fillStyle = spec.stripes;
    for (let y = bodyTop + 30; y < hipY; y += 52) c.fillRect(cx - 150, y, 300, 24);
  }
  if (spec.patch) {
    c.fillStyle = "#f4f1e8";
    c.strokeStyle = INK;
    c.lineWidth = 4;
    c.beginPath();
    c.roundRect(cx + 4, bodyTop + 62, 50, 30, 4);
    c.fill();
    c.stroke();
    c.fillStyle = INK;
    c.font = "bold 18px sans-serif";
    c.textAlign = "center";
    c.fillText(spec.patch, cx + 29, bodyTop + 84);
  }
  // soft volume: light from upper left, darker right edge and bottom
  const g = c.createLinearGradient(cx - bwBot / 2, 0, cx + bwBot / 2, 0);
  g.addColorStop(0, "rgba(255,255,255,0.14)");
  g.addColorStop(0.55, "rgba(0,0,0,0)");
  g.addColorStop(1, "rgba(0,0,0,0.26)");
  c.fillStyle = g;
  c.fillRect(cx - 150, bodyTop - 20, 300, hipY - bodyTop + 40);
  const g2 = c.createLinearGradient(0, hipY - 60, 0, hipY + 4);
  g2.addColorStop(0, "rgba(0,0,0,0)");
  g2.addColorStop(1, "rgba(0,0,0,0.18)");
  c.fillStyle = g2;
  c.fillRect(cx - 150, hipY - 60, 300, 70);
  c.restore();
  bodyPath();
  c.strokeStyle = INK;
  c.lineWidth = 9;
  c.stroke();
  if (spec.tie) {
    c.fillStyle = "#7a1d25";
    c.beginPath();
    c.moveTo(cx - 9, bodyTop + 10);
    c.lineTo(cx + 9, bodyTop + 10);
    c.lineTo(cx + 12, bodyTop + 110);
    c.lineTo(cx, bodyTop + 126);
    c.lineTo(cx - 12, bodyTop + 110);
    c.closePath();
    c.fill();
    c.strokeStyle = INK;
    c.lineWidth = 4;
    c.stroke();
  }
  if (spec.scarf) {
    c.fillStyle = spec.scarf;
    c.strokeStyle = INK;
    c.lineWidth = 6;
    c.beginPath();
    c.ellipse(cx, bodyTop + 8, 62, 20, 0, 0, Math.PI * 2);
    c.fill();
    c.stroke();
    c.beginPath();
    c.roundRect(cx + 16, bodyTop + 14, 26, 90, 8);
    c.fill();
    c.stroke();
  }

  // head
  c.save();
  c.translate(cx, headY);
  c.rotate(((pose.headTilt ?? 0) * Math.PI) / 180);
  c.scale(hs / Math.sqrt(sq), hs * sq);
  const seed = (spec.outfit.charCodeAt(1) + spec.outfit.charCodeAt(3)) % 7;
  wobblyCircle(c, headR, seed);
  c.fillStyle = skin;
  c.fill();
  c.save();
  c.clip();
  const hg = c.createRadialGradient(-50, -60, 30, 0, 0, headR * 1.05);
  hg.addColorStop(0, "rgba(255,255,255,0.10)");
  hg.addColorStop(0.75, "rgba(0,0,0,0)");
  hg.addColorStop(1, "rgba(60,40,30,0.16)");
  c.fillStyle = hg;
  c.fillRect(-headR, -headR, headR * 2, headR * 2);
  // hair: dark cap over the top of the head with a few strands
  if (spec.hair && spec.hat !== "helmet" && spec.hat !== "pith" && spec.hat !== "nonla" && spec.hat !== "nemes" && spec.hat !== "headcloth" && spec.hat !== "wig" && spec.hat !== "aviator" && spec.hat !== "furhood") {
    c.fillStyle = spec.hair;
    c.beginPath();
    c.moveTo(-headR - 4, -10);
    c.bezierCurveTo(-headR + 6, -headR - 30, headR - 6, -headR - 30, headR + 4, -6);
    c.bezierCurveTo(headR * 0.6, -62, headR * 0.1, -86, -headR * 0.15, -58);
    c.bezierCurveTo(-headR * 0.45, -80, -headR * 0.8, -50, -headR - 4, -10);
    c.fill();
    c.strokeStyle = "rgba(255,255,255,0.18)";
    c.lineWidth = 3;
    for (let i = -3; i <= 3; i++) {
      c.beginPath();
      c.moveTo(i * 26, -headR + 12);
      c.quadraticCurveTo(i * 30 + 8, -headR + 40, i * 34, -82 - Math.abs(i) * 4);
      c.stroke();
    }
  }
  c.restore();
  wobblyCircle(c, headR, seed);
  c.strokeStyle = INK;
  c.lineWidth = 9;
  c.stroke();

  // face sits a little below the centre of the head
  const fy = 22;
  const eyes = pose.eyes ?? "dot";
  const lx = (pose.lookX ?? 0) * 9;
  // blush
  c.fillStyle = "rgba(240,120,130,0.28)";
  for (const ex of [-62, 62]) {
    c.beginPath();
    c.ellipse(ex, fy + 42, 20, 11, 0, 0, Math.PI * 2);
    c.fill();
  }
  c.fillStyle = INK;
  c.strokeStyle = INK;
  if (pose.blink) {
    c.lineWidth = 6;
    for (const ex of [-36, 36]) {
      c.beginPath();
      c.moveTo(ex - 13, fy);
      c.lineTo(ex + 13, fy);
      c.stroke();
    }
  } else if (eyes === "shock") {
    for (const ex of [-38, 38]) {
      c.fillStyle = "#fff";
      c.lineWidth = 6;
      c.beginPath();
      c.arc(ex, fy - 4, 22, 0, Math.PI * 2);
      c.fill();
      c.stroke();
      c.fillStyle = INK;
      c.beginPath();
      c.arc(ex + lx, fy - 4, 7, 0, Math.PI * 2);
      c.fill();
    }
  } else if (eyes === "happy") {
    c.lineWidth = 6;
    for (const ex of [-36, 36]) {
      c.beginPath();
      c.arc(ex, fy + 6, 13, Math.PI * 1.15, Math.PI * 1.85);
      c.stroke();
    }
  } else if (eyes === "big" || eyes === "worried" || eyes === "sly" || eyes === "fierce") {
    // large round eyes with white, thick rim and a big pupil (reference style)
    const r = eyes === "big" ? 27 : 24;
    for (const ex of [-40, 40]) {
      c.fillStyle = "#fff";
      c.lineWidth = 7;
      c.beginPath();
      c.arc(ex, fy - 6, r, 0, Math.PI * 2);
      c.fill();
      c.stroke();
      c.fillStyle = INK;
      c.beginPath();
      c.arc(ex + lx * 1.4, fy - 4, eyes === "big" ? 10 : 12, 0, Math.PI * 2);
      c.fill();
      if (eyes === "sly" || eyes === "fierce") {
        // heavy upper lid
        c.fillStyle = spec.skin ?? "#fbf8f2";
        c.beginPath();
        c.moveTo(ex - r - 4, fy - 6 - r - 4);
        c.lineTo(ex + r + 4, fy - 6 - r - 4);
        c.lineTo(ex + r + 4, fy - 8 + (eyes === "fierce" ? (ex < 0 ? -2 : -2) : 0));
        c.lineTo(ex - r - 4, fy - 8);
        c.closePath();
        c.fill();
        c.lineWidth = 7;
        c.beginPath();
        c.moveTo(ex - r + 1, fy - 8);
        c.lineTo(ex + r - 1, fy - 8);
        c.stroke();
      }
    }
    c.lineWidth = 9;
    c.beginPath();
    if (eyes === "worried") {
      c.moveTo(-68, fy - 34);
      c.lineTo(-22, fy - 50);
      c.moveTo(68, fy - 34);
      c.lineTo(22, fy - 50);
    } else if (eyes === "fierce") {
      c.moveTo(-70, fy - 50);
      c.lineTo(-18, fy - 30);
      c.moveTo(70, fy - 50);
      c.lineTo(18, fy - 30);
    } else if (eyes === "sly") {
      c.moveTo(-66, fy - 40);
      c.quadraticCurveTo(-40, fy - 50, -16, fy - 40);
      c.moveTo(66, fy - 52);
      c.quadraticCurveTo(40, fy - 58, 16, fy - 44);
    } else {
      c.moveTo(-64, fy - 52);
      c.quadraticCurveTo(-40, fy - 66, -16, fy - 54);
      c.moveTo(64, fy - 52);
      c.quadraticCurveTo(40, fy - 66, 16, fy - 54);
    }
    c.stroke();
  } else if (eyes === "squint") {
    c.lineWidth = 6;
    for (const ex of [-36, 36]) {
      c.beginPath();
      c.moveTo(ex - 15, fy);
      c.lineTo(ex + 15, fy);
      c.stroke();
    }
    c.beginPath();
    c.moveTo(-52, fy - 24);
    c.lineTo(-22, fy - 20);
    c.moveTo(52, fy - 24);
    c.lineTo(22, fy - 20);
    c.stroke();
  } else {
    for (const ex of [-34, 34]) {
      c.beginPath();
      c.ellipse(ex + lx, fy, 9, 12, 0, 0, Math.PI * 2);
      c.fill();
    }
    c.lineWidth = 6;
    c.beginPath();
    if (eyes === "angry") {
      c.moveTo(-54, fy - 34);
      c.lineTo(-18, fy - 20);
      c.moveTo(54, fy - 34);
      c.lineTo(18, fy - 20);
    } else if (eyes === "side") {
      c.moveTo(-50, fy - 24);
      c.lineTo(-20, fy - 28);
      c.moveTo(50, fy - 30);
      c.lineTo(20, fy - 24);
    } else {
      c.moveTo(-46, fy - 28);
      c.quadraticCurveTo(-34, fy - 34, -22, fy - 28);
      c.moveTo(46, fy - 28);
      c.quadraticCurveTo(34, fy - 34, 22, fy - 28);
    }
    c.stroke();
  }
  if (spec.beard) {
    c.fillStyle = spec.beard;
    c.strokeStyle = INK;
    c.lineWidth = 7;
    c.beginPath();
    c.moveTo(-headR + 8, 10);
    c.bezierCurveTo(-headR + 6, 120, -60, 175, 0, 178);
    c.bezierCurveTo(60, 175, headR - 6, 120, headR - 8, 10);
    c.bezierCurveTo(headR - 30, 60, 70, 90, 30, 88);
    c.quadraticCurveTo(0, 104, -30, 88);
    c.bezierCurveTo(-70, 90, -headR + 30, 60, -headR + 8, 10);
    c.closePath();
    c.fill();
    c.stroke();
    c.strokeStyle = "rgba(255,255,255,0.18)";
    c.lineWidth = 3;
    for (let i = -3; i <= 3; i++) {
      c.beginPath();
      c.moveTo(i * 28, 104 + Math.abs(i) * -6);
      c.quadraticCurveTo(i * 30 + 6, 135, i * 24, 160 - Math.abs(i) * 8);
      c.stroke();
    }
  }
  // mustache / mouth use the older 120-radius layout, shifted down to the new face line
  c.save();
  c.translate(0, fy - 4);
  c.scale(0.8, 0.8);
  // mustache
  if (spec.mustache) {
    c.fillStyle = spec.hair ?? INK;
    c.strokeStyle = INK;
    c.lineWidth = 5;
    c.beginPath();
    c.moveTo(0, 30);
    c.bezierCurveTo(-30, 14, -70, 30, -80, 52);
    c.bezierCurveTo(-55, 44, -30, 50, 0, 44);
    c.bezierCurveTo(30, 50, 55, 44, 80, 52);
    c.bezierCurveTo(70, 30, 30, 14, 0, 30);
    c.fill();
    c.stroke();
  }
  const mouth = pose.mouth ?? "smile";
  c.strokeStyle = INK;
  c.lineWidth = 7;
  const my = spec.mustache ? 64 : 52;
  c.beginPath();
  if (mouth === "smile") c.arc(0, my - 22, 26, Math.PI * 0.2, Math.PI * 0.8);
  else if (mouth === "frown") c.arc(0, my + 16, 22, Math.PI * 1.2, Math.PI * 1.8);
  else if (mouth === "flat") {
    c.moveTo(-18, my);
    c.lineTo(18, my);
  } else if (mouth === "grin") {
    // toothy grin like the references
    c.fillStyle = "#fff";
    c.moveTo(-40, my - 8);
    c.quadraticCurveTo(0, my + 38, 40, my - 8);
    c.closePath();
    c.fill();
    c.stroke();
    c.lineWidth = 3;
    c.beginPath();
    c.moveTo(-34, my + 4);
    c.quadraticCurveTo(0, my + 12, 34, my + 4);
    for (let x = -24; x <= 24; x += 12) {
      c.moveTo(x, my - 6);
      c.lineTo(x, my + 18 - Math.abs(x) * 0.3);
    }
  } else if (mouth === "smirk") {
    c.moveTo(-26, my + 2);
    c.quadraticCurveTo(10, my + 14, 34, my - 12);
  } else if (mouth === "teeth") {
    // clenched teeth: white rounded box with a grid
    c.fillStyle = "#fff";
    c.roundRect(-42, my - 10, 84, 34, 12);
    c.fill();
    c.stroke();
    c.lineWidth = 3;
    c.beginPath();
    c.moveTo(-40, my + 7);
    c.lineTo(40, my + 7);
    for (let x = -21; x <= 21; x += 14) {
      c.moveTo(x, my - 9);
      c.lineTo(x, my + 23);
    }
  } else if (mouth === "open" || mouth === "o") {
    c.fillStyle = "#5a1d24";
    if (mouth === "o") c.ellipse(0, my + 4, 12, 16, 0, 0, Math.PI * 2);
    else c.ellipse(0, my + 4, 22, 16 + Math.abs(Math.sin(t * 9)) * 6, 0, 0, Math.PI * 2);
    c.fill();
  }
  c.stroke();
  c.restore();
  if (pose.sweat) {
    c.fillStyle = "#9fd3ff";
    c.strokeStyle = INK;
    c.lineWidth = 4;
    c.beginPath();
    c.moveTo(-92, -40);
    c.quadraticCurveTo(-74, -6, -92, 6);
    c.quadraticCurveTo(-110, -6, -92, -40);
    c.fill();
    c.stroke();
  }
  // hats were drawn for a 120 px head; scale them to the new head
  c.save();
  c.scale(headR / 120, headR / 120);
  // hats
  const hc = spec.hatColor ?? "#e9dcc0";
  c.fillStyle = hc;
  c.strokeStyle = INK;
  c.lineWidth = 11;
  if (spec.hat === "pith") {
    c.beginPath();
    c.ellipse(0, -78, 165, 34, 0, 0, Math.PI * 2);
    c.fill();
    c.stroke();
    c.beginPath();
    c.ellipse(0, -100, 118, 105, 0, Math.PI, Math.PI * 2);
    c.closePath();
    c.fill();
    c.stroke();
    c.fillStyle = "#6b5a3e";
    c.fillRect(-116, -112, 232, 18);
    c.strokeRect(-116, -112, 232, 18);
  } else if (spec.hat === "nonla") {
    c.beginPath();
    c.moveTo(-210, -60);
    c.lineTo(0, -230);
    c.lineTo(210, -60);
    c.quadraticCurveTo(0, -30, -210, -60);
    c.closePath();
    c.fill();
    c.stroke();
    c.lineWidth = 3;
    c.strokeStyle = "rgba(60,40,20,0.5)";
    for (let i = 1; i < 5; i++) {
      c.beginPath();
      c.moveTo(-210 + i * 22, -60 - i * 17);
      c.quadraticCurveTo(0, -50 - i * 30, 210 - i * 22, -60 - i * 17);
      c.stroke();
    }
  } else if (spec.hat === "cap") {
    c.beginPath();
    c.arc(0, -60, 112, Math.PI, Math.PI * 2);
    c.closePath();
    c.fill();
    c.stroke();
    c.beginPath();
    c.ellipse(70, -62, 85, 16, 0, 0, Math.PI * 2);
    c.fill();
    c.stroke();
  } else if (spec.hat === "kepi") {
    c.beginPath();
    c.moveTo(-95, -70);
    c.lineTo(-80, -170);
    c.lineTo(80, -170);
    c.lineTo(95, -70);
    c.closePath();
    c.fill();
    c.stroke();
    c.fillStyle = "#1f2a44";
    c.beginPath();
    c.ellipse(30, -66, 90, 16, 0, 0, Math.PI * 2);
    c.fill();
    c.stroke();
    c.fillStyle = "#d4b048";
    c.fillRect(-90, -100, 180, 14);
  } else if (spec.hat === "helmet") {
    // M1-style steel helmet with chinstrap
    c.beginPath();
    c.moveTo(-150, -40);
    c.quadraticCurveTo(-140, -215, 0, -215);
    c.quadraticCurveTo(140, -215, 150, -40);
    c.quadraticCurveTo(0, -62, -150, -40);
    c.closePath();
    c.fill();
    c.stroke();
    c.fillStyle = "rgba(255,255,255,0.12)";
    c.beginPath();
    c.ellipse(-50, -150, 45, 28, -0.4, 0, Math.PI * 2);
    c.fill();
    c.strokeStyle = "#3a3524";
    c.lineWidth = 7;
    c.beginPath();
    c.moveTo(-108, -45);
    c.quadraticCurveTo(-95, 80, 0, 98);
    c.quadraticCurveTo(95, 80, 108, -45);
    c.stroke();
  } else if (spec.hat === "beret") {
    c.beginPath();
    c.ellipse(-12, -98, 132, 52, -0.12, 0, Math.PI * 2);
    c.fill();
    c.stroke();
    c.beginPath();
    c.moveTo(-6, -150);
    c.lineTo(2, -172);
    c.stroke();
  } else if (spec.hat === "fieldcap") {
    c.beginPath();
    c.moveTo(-112, -55);
    c.lineTo(-100, -150);
    c.quadraticCurveTo(0, -185, 100, -150);
    c.lineTo(112, -55);
    c.closePath();
    c.fill();
    c.stroke();
    c.beginPath();
    c.moveTo(-112, -90);
    c.lineTo(112, -90);
    c.stroke();
    c.fillStyle = "#c7c7c7";
    c.beginPath();
    c.arc(0, -120, 10, 0, Math.PI * 2);
    c.fill();
  } else if (spec.hat === "headcloth") {
    // linen kerchief tied behind the head
    c.beginPath();
    c.moveTo(-128, -20);
    c.quadraticCurveTo(-128, -150, 0, -150);
    c.quadraticCurveTo(128, -150, 128, -20);
    c.quadraticCurveTo(0, -78, -128, -20);
    c.closePath();
    c.fill();
    c.stroke();
    c.beginPath();
    c.moveTo(118, -40);
    c.quadraticCurveTo(170, -20, 160, 40);
    c.lineTo(130, 20);
    c.closePath();
    c.fill();
    c.stroke();
  } else if (spec.hat === "wig") {
    c.fillStyle = "#1c1814";
    c.beginPath();
    c.moveTo(-132, 70);
    c.lineTo(-132, -40);
    c.quadraticCurveTo(-130, -150, 0, -150);
    c.quadraticCurveTo(130, -150, 132, -40);
    c.lineTo(132, 70);
    c.lineTo(100, 70);
    c.lineTo(100, -30);
    c.quadraticCurveTo(0, -70, -100, -30);
    c.lineTo(-100, 70);
    c.closePath();
    c.fill();
    c.stroke();
  } else if (spec.hat === "nemes") {
    // striped royal headcloth with lappets
    const stripes = (path: () => void) => {
      c.save();
      path();
      c.fillStyle = "#e2b93b";
      c.fill();
      c.clip();
      c.fillStyle = "#24408e";
      for (let y = -200; y < 200; y += 26) c.fillRect(-220, y, 440, 12);
      c.restore();
      path();
      c.stroke();
    };
    for (const s of [-1, 1])
      stripes(() => {
        c.beginPath();
        c.moveTo(s * 118, -30);
        c.lineTo(s * 150, 150);
        c.lineTo(s * 100, 150);
        c.lineTo(s * 96, 0);
        c.closePath();
      });
    stripes(() => {
      c.beginPath();
      c.moveTo(-135, 0);
      c.quadraticCurveTo(-140, -165, 0, -165);
      c.quadraticCurveTo(140, -165, 135, 0);
      c.quadraticCurveTo(0, -70, -135, 0);
      c.closePath();
    });
    c.fillStyle = "#d4af37";
    c.beginPath();
    c.ellipse(0, -118, 12, 22, 0, 0, Math.PI * 2);
    c.fill();
    c.stroke();
  } else if (spec.hat === "capotain") {
    // tall puritan felt hat with buckle
    c.beginPath();
    c.ellipse(0, -74, 172, 26, 0, 0, Math.PI * 2);
    c.fill();
    c.stroke();
    c.beginPath();
    c.moveTo(-96, -78);
    c.lineTo(-80, -238);
    c.quadraticCurveTo(0, -252, 80, -238);
    c.lineTo(96, -78);
    c.closePath();
    c.fill();
    c.stroke();
    c.fillStyle = "#14110f";
    c.fillRect(-92, -112, 184, 28);
    c.strokeStyle = "#d9b44a";
    c.lineWidth = 7;
    c.strokeRect(-20, -112, 40, 28);
  } else if (spec.hat === "captain") {
    // peaked officer's cap: coloured top, dark band, black visor
    c.fillStyle = "#1a2236";
    c.beginPath();
    c.roundRect(-100, -132, 200, 66, 10);
    c.fill();
    c.stroke();
    c.fillStyle = hc;
    c.beginPath();
    c.ellipse(0, -138, 142, 42, 0, 0, Math.PI * 2);
    c.fill();
    c.stroke();
    c.fillStyle = "#0e0e12";
    c.beginPath();
    c.moveTo(-96, -70);
    c.quadraticCurveTo(0, -30, 96, -70);
    c.quadraticCurveTo(0, -84, -96, -70);
    c.closePath();
    c.fill();
    c.stroke();
    c.fillStyle = "#e0b84a";
    c.lineWidth = 5;
    c.beginPath();
    c.ellipse(0, -106, 20, 15, 0, 0, Math.PI * 2);
    c.fill();
    c.stroke();
    if (spec.braid) {
      c.strokeStyle = "#e0b84a";
      c.lineWidth = 8;
      c.beginPath();
      c.moveTo(-92, -78);
      c.quadraticCurveTo(0, -92, 92, -78);
      c.stroke();
    }
  } else if (spec.hat === "furhood") {
    // parka hood with a thick fur ruff around the face
    c.beginPath();
    c.arc(0, 0, 162, 0, Math.PI * 2);
    c.ellipse(0, 22, 98, 96, 0, Math.PI * 2, 0, true);
    c.fill("evenodd");
    c.beginPath();
    c.arc(0, 0, 162, 0, Math.PI * 2);
    c.stroke();
    c.strokeStyle = "#e9e1cf";
    c.lineWidth = 30;
    c.beginPath();
    c.ellipse(0, 22, 108, 106, 0, 0, Math.PI * 2);
    c.stroke();
    c.strokeStyle = "#cfc4ab";
    c.lineWidth = 6;
    for (let i = 0; i < 36; i++) {
      const a = (i / 36) * Math.PI * 2;
      c.beginPath();
      c.moveTo(Math.cos(a) * 96, 22 + Math.sin(a) * 94);
      c.lineTo(Math.cos(a + 0.05) * 128, 22 + Math.sin(a + 0.05) * 126);
      c.stroke();
    }
  } else if (spec.hat === "souwester") {
    // oilskin rain hat with a long back brim
    c.beginPath();
    c.ellipse(0, -66, 108, 92, 0, Math.PI, Math.PI * 2);
    c.closePath();
    c.fill();
    c.stroke();
    c.beginPath();
    c.moveTo(-178, -10);
    c.quadraticCurveTo(-120, -86, 0, -84);
    c.quadraticCurveTo(120, -86, 178, -10);
    c.quadraticCurveTo(120, -50, 0, -56);
    c.quadraticCurveTo(-120, -50, -178, -10);
    c.closePath();
    c.fill();
    c.stroke();
    c.strokeStyle = "rgba(0,0,0,0.25)";
    c.lineWidth = 4;
    for (const x of [-50, 0, 50]) {
      c.beginPath();
      c.moveTo(x, -150);
      c.quadraticCurveTo(x * 1.3, -110, x * 1.4, -74);
      c.stroke();
    }
  } else if (spec.hat === "dixie") {
    // white sailor cup hat
    c.beginPath();
    c.ellipse(0, -110, 100, 62, 0, Math.PI, Math.PI * 2);
    c.closePath();
    c.fill();
    c.stroke();
    c.beginPath();
    c.ellipse(0, -96, 128, 30, 0, 0, Math.PI * 2);
    c.fill();
    c.stroke();
    c.strokeStyle = "rgba(0,0,0,0.18)";
    c.lineWidth = 4;
    c.beginPath();
    c.ellipse(0, -96, 110, 16, 0, 0, Math.PI);
    c.stroke();
  } else if (spec.hat === "fedora") {
    c.beginPath();
    c.ellipse(0, -74, 182, 30, -0.04, 0, Math.PI * 2);
    c.fill();
    c.stroke();
    c.beginPath();
    c.moveTo(-104, -80);
    c.quadraticCurveTo(-112, -170, -70, -192);
    c.quadraticCurveTo(0, -160, 70, -192);
    c.quadraticCurveTo(112, -170, 104, -80);
    c.closePath();
    c.fill();
    c.stroke();
    c.fillStyle = "#3a2a1c";
    c.fillRect(-104, -112, 208, 26);
    c.lineWidth = 6;
    c.strokeRect(-104, -112, 208, 26);
  } else if (spec.hat === "bowler") {
    c.beginPath();
    c.ellipse(0, -74, 140, 24, 0, 0, Math.PI * 2);
    c.fill();
    c.stroke();
    c.beginPath();
    c.ellipse(0, -84, 100, 104, 0, Math.PI, Math.PI * 2);
    c.closePath();
    c.fill();
    c.stroke();
    c.fillStyle = "rgba(255,255,255,0.16)";
    c.beginPath();
    c.ellipse(-40, -150, 30, 18, -0.5, 0, Math.PI * 2);
    c.fill();
  } else if (spec.hat === "aviator") {
    // leather flying helmet with ear flaps
    c.beginPath();
    c.moveTo(-132, 70);
    c.lineTo(-134, -30);
    c.quadraticCurveTo(-132, -150, 0, -150);
    c.quadraticCurveTo(132, -150, 134, -30);
    c.lineTo(132, 70);
    c.quadraticCurveTo(116, 86, 98, 70);
    c.lineTo(100, -6);
    c.quadraticCurveTo(0, -58, -100, -6);
    c.lineTo(-98, 70);
    c.quadraticCurveTo(-116, 86, -132, 70);
    c.closePath();
    c.fill();
    c.stroke();
    c.strokeStyle = "rgba(0,0,0,0.3)";
    c.lineWidth = 5;
    c.beginPath();
    c.moveTo(0, -150);
    c.quadraticCurveTo(-6, -100, 0, -44);
    c.stroke();
    if (spec.goggles) {
      c.strokeStyle = "#3a2a1c";
      c.lineWidth = 12;
      c.beginPath();
      c.moveTo(-128, -66);
      c.quadraticCurveTo(0, -100, 128, -66);
      c.stroke();
      for (const s of [-1, 1]) {
        c.fillStyle = "#8a8f96";
        c.strokeStyle = INK;
        c.lineWidth = 8;
        c.beginPath();
        c.arc(s * 46, -88, 36, 0, Math.PI * 2);
        c.fill();
        c.stroke();
        const lg = c.createLinearGradient(s * 46 - 26, -114, s * 46 + 26, -62);
        lg.addColorStop(0, "#d8f0ff");
        lg.addColorStop(1, "#5d8fb5");
        c.fillStyle = lg;
        c.beginPath();
        c.arc(s * 46, -88, 25, 0, Math.PI * 2);
        c.fill();
      }
    }
  } else if (spec.hat === "bun") {
    c.fillStyle = spec.hair ?? "#2b2018";
    c.beginPath();
    c.arc(0, -125, 50, 0, Math.PI * 2);
    c.fill();
    c.stroke();
  }
  if (spec.headphones) {
    c.strokeStyle = INK;
    c.lineWidth = 14;
    c.beginPath();
    c.arc(0, -10, 142, Math.PI * 1.05, Math.PI * 1.95);
    c.stroke();
    c.fillStyle = "#3a3a3a";
    c.lineWidth = 7;
    for (const s of [-1, 1]) {
      c.beginPath();
      c.roundRect(s * 124 - 22, -40, 44, 74, 16);
      c.fill();
      c.stroke();
    }
  }
  c.restore();
  c.restore();

  // front arm
  c.strokeStyle = INK;
  c.lineWidth = LIMB;
  const [rhx, rhy, rr] = drawLimb(c, cx + 62, shY, armR[0], armR[1], 105, 100, 1);
  // dot hands
  c.fillStyle = INK;
  for (const [hx, hy] of [[lhx, lhy], [rhx, rhy]] as const) {
    c.beginPath();
    c.arc(hx, hy, 11, 0, Math.PI * 2);
    c.fill();
  }
  if (pose.propL && pose.propL !== "none") drawProp(c, pose.propL, lhx, lhy, lr, t);
  if (pose.propR && pose.propR !== "none") drawProp(c, pose.propR, rhx, rhy, rr, t);
}

// ---------- 3D wrappers ----------
const makeMats = (tex: THREE.Texture) => {
  const mat = new THREE.MeshStandardMaterial({
    map: tex,
    alphaTest: 0.5,
    side: THREE.DoubleSide,
    roughness: 1,
    metalness: 0,
    emissive: new THREE.Color("#ffffff"),
    emissiveMap: tex,
    emissiveIntensity: 0.22,
    envMapIntensity: 0.3, // HDRI sun would otherwise blow out the white heads
  });
  const depth = new THREE.MeshDepthMaterial({ depthPacking: THREE.RGBADepthPacking, map: tex, alphaTest: 0.5 });
  const dist = new THREE.MeshDistanceMaterial({ map: tex, alphaTest: 0.5 });
  return { mat, depth, dist };
};

const useCanvasMats = (w: number, h: number) =>
  useMemo(() => {
    const cv = document.createElement("canvas");
    cv.width = w;
    cv.height = h;
    const tex = new THREE.CanvasTexture(cv);
    tex.colorSpace = THREE.SRGBColorSpace;
    tex.anisotropy = 8;
    return { cv, tex, ...makeMats(tex) };
  }, [w, h]);

export const Char: React.FC<{
  spec: CharSpec;
  pose: Pose;
  t: number;
  p: [number, number, number];
  height?: number; // world height of the plane (character ~0.9 of it)
  face?: number; // y rotation (radians)
  flip?: boolean;
  light?: number; // emissive lift
  opacity?: number; // < 1 fades the character out (vanishing)
}> = ({ spec, pose, t, p, height = 1.9, face = 0, flip, light, opacity = 1 }) => {
  const m = useCanvasMats(W, H);
  const fading = opacity < 0.999;
  if (m.mat.transparent !== fading) {
    m.mat.transparent = fading;
    m.mat.alphaTest = fading ? 0.02 : 0.5;
    m.mat.depthWrite = !fading;
    m.mat.needsUpdate = true;
  }
  m.mat.opacity = opacity;
  const c = m.cv.getContext("2d")!;
  drawChar(c, spec, pose, t);
  m.tex.needsUpdate = true;
  if (light !== undefined) m.mat.emissiveIntensity = light;
  const w = height / 2;
  return (
    <mesh
      position={[p[0], p[1] + height / 2 - 0.02, p[2]]}
      rotation={[0, face, 0]}
      scale={[flip ? -1 : 1, 1, 1]}
      visible={opacity > 0.01}
      castShadow={opacity > 0.5}
      receiveShadow={false}
      material={m.mat}
      customDepthMaterial={m.depth}
      customDistanceMaterial={m.dist}
    >
      <planeGeometry args={[w, height]} />
    </mesh>
  );
};

export const Rat: React.FC<{
  p: [number, number, number];
  t: number;
  tail?: boolean;
  running?: boolean;
  size?: number;
  face?: number;
  flip?: boolean;
}> = ({ p, t, tail = true, running = true, size = 0.5, face = 0, flip }) => {
  const m = useCanvasMats(256, 128);
  const c = m.cv.getContext("2d")!;
  c.clearRect(0, 0, 256, 128);
  drawRat(c, 150, 70 + (running ? -Math.abs(Math.sin(t * 2.2)) * 5 : 0), 0.62, tail, t, running);
  m.tex.needsUpdate = true;
  return (
    <mesh
      position={[p[0], p[1] + size / 4, p[2]]}
      rotation={[0, face, 0]}
      scale={[flip ? -1 : 1, 1, 1]}
      castShadow
      material={m.mat}
      customDepthMaterial={m.depth}
      customDistanceMaterial={m.dist}
    >
      <planeGeometry args={[size, size / 2]} />
    </mesh>
  );
};

// Soft round contact shadow under a flat character (references always have one)
export const ContactShadow: React.FC<{ p: [number, number, number]; r?: number; opacity?: number }> = ({ p, r = 0.35, opacity = 0.45 }) => {
  const tex = useMemo(() => {
    const cv = document.createElement("canvas");
    cv.width = cv.height = 128;
    const c = cv.getContext("2d")!;
    const g = c.createRadialGradient(64, 64, 0, 64, 64, 64);
    g.addColorStop(0, "rgba(0,0,0,1)");
    g.addColorStop(1, "rgba(0,0,0,0)");
    c.fillStyle = g;
    c.fillRect(0, 0, 128, 128);
    return new THREE.CanvasTexture(cv);
  }, []);
  return (
    <mesh position={[p[0], p[1] + 0.005, p[2]]} rotation={[-Math.PI / 2, 0, 0]}>
      <planeGeometry args={[r * 2, r * 0.9]} />
      <meshBasicMaterial map={tex} transparent opacity={opacity} depthWrite={false} />
    </mesh>
  );
};

// Many identical figures sharing one texture (drawn once): crowds of guards, inmates.
export const Crowd: React.FC<{ spec: CharSpec; pose: Pose; at: [number, number, number][]; height?: number; face?: number; light?: number }> = ({ spec, pose, at, height = 1.9, face = 0, light = 0.04 }) => {
  const mats = useMemo(() => {
    const cv = document.createElement("canvas");
    cv.width = W;
    cv.height = H;
    drawChar(cv.getContext("2d")!, spec, pose, 0.3);
    const tex = new THREE.CanvasTexture(cv);
    tex.colorSpace = THREE.SRGBColorSpace;
    tex.anisotropy = 8;
    return makeMats(tex);
  }, [spec, JSON.stringify(pose)]);
  mats.mat.emissiveIntensity = light;
  return (
    <>
      {at.map((p, i) => (
        <mesh key={i} position={[p[0], p[1] + height / 2 - 0.02, p[2]]} rotation={[0, face, 0]} castShadow material={mats.mat} customDepthMaterial={mats.depth} customDistanceMaterial={mats.dist}>
          <planeGeometry args={[height / 2, height]} />
        </mesh>
      ))}
    </>
  );
};
