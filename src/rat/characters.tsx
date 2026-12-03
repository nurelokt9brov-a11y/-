import React, { useMemo } from "react";
import * as THREE from "three";

// Flat 2D characters drawn on a canvas and placed in the 3D world as alpha-tested planes.
// They receive scene light (standard material) and cast shadows (custom depth/distance materials).

const INK = "#1d1a24";

export type Hat = "none" | "pith" | "nonla" | "cap" | "bun" | "kepi" | "helmet" | "beret" | "fieldcap";
export type Eyes = "dot" | "shock" | "happy" | "squint" | "angry" | "side";
export type Mouth = "smile" | "open" | "flat" | "grin" | "frown" | "o";
export type Prop = "none" | "tail" | "scissors" | "net" | "rat" | "lantern" | "stamp" | "tailNoRat" | "clipboard" | "binoculars" | "handset" | "brush" | "patch";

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

export function drawChar(c: CanvasRenderingContext2D, spec: CharSpec, pose: Pose, t: number) {
  c.clearRect(0, 0, W, H);
  c.lineCap = "round";
  c.lineJoin = "round";
  const cx = W / 2;
  const skin = spec.skin ?? "#f8f1e4";
  const sq = pose.squash ?? 1;
  const headR = 120;
  const headY = 300 + (1 - sq) * 60;
  const bodyTop = headY + headR - 20, bodyBot = 760;
  const sw = pose.legSwing ?? 0;

  // legs
  c.strokeStyle = INK;
  c.lineWidth = 20;
  const legL = 230;
  for (const [side, ph] of [[-1, 1], [1, -1]] as const) {
    const a = sw * 28 * ph;
    const x0 = cx + side * 34, y0 = bodyBot - 20;
    const r = (a * Math.PI) / 180;
    c.beginPath();
    c.moveTo(x0, y0);
    c.lineTo(x0 + Math.sin(r) * legL, y0 + Math.cos(r) * legL);
    c.stroke();
    // shoe
    c.fillStyle = INK;
    c.beginPath();
    c.ellipse(x0 + Math.sin(r) * legL + side * 14, y0 + Math.cos(r) * legL, 26, 13, 0, 0, Math.PI * 2);
    c.fill();
  }

  // back arm (left)
  const armL = pose.armL ?? [12, 10];
  const armR = pose.armR ?? [12, 10];
  c.strokeStyle = INK;
  c.lineWidth = 18;
  const shY = bodyTop + 60;
  const [lhx, lhy, lr] = drawLimb(c, cx - 70, shY, armL[0], armL[1], 120, 110, -1);

  // body (rounded capsule)
  c.fillStyle = spec.outfit;
  c.strokeStyle = INK;
  c.lineWidth = 12;
  const bw = 170;
  c.beginPath();
  c.moveTo(cx - bw / 2 + 30, bodyTop);
  c.quadraticCurveTo(cx - bw / 2 - 10, bodyTop + 10, cx - bw / 2, bodyTop + 80);
  c.lineTo(cx - bw / 2 + 5, bodyBot - 30);
  c.quadraticCurveTo(cx - bw / 2 + 8, bodyBot, cx - bw / 2 + 40, bodyBot);
  c.lineTo(cx + bw / 2 - 40, bodyBot);
  c.quadraticCurveTo(cx + bw / 2 - 8, bodyBot, cx + bw / 2 - 5, bodyBot - 30);
  c.lineTo(cx + bw / 2, bodyTop + 80);
  c.quadraticCurveTo(cx + bw / 2 + 10, bodyTop + 10, cx + bw / 2 - 30, bodyTop);
  c.closePath();
  c.fill();
  // trousers band
  if (spec.outfit2) {
    c.save();
    c.clip();
    c.fillStyle = spec.outfit2;
    c.fillRect(cx - bw, bodyBot - 110, bw * 2, 120);
    c.restore();
  }
  if (spec.apron) {
    c.fillStyle = spec.apron;
    c.fillRect(cx - 55, bodyTop + 90, 110, bodyBot - bodyTop - 100);
  }
  c.stroke();
  // shading on the body: soft darker right side for volume
  c.save();
  c.clip();
  const g = c.createLinearGradient(cx - bw / 2, 0, cx + bw / 2, 0);
  g.addColorStop(0, "rgba(255,255,255,0.10)");
  g.addColorStop(0.6, "rgba(0,0,0,0)");
  g.addColorStop(1, "rgba(0,0,0,0.22)");
  c.fillStyle = g;
  c.fillRect(cx - bw, bodyTop - 10, bw * 2, bodyBot - bodyTop + 20);
  c.restore();
  if (spec.buttons) {
    c.fillStyle = INK;
    for (let i = 0; i < 4; i++) {
      c.beginPath();
      c.arc(cx, bodyTop + 70 + i * 70, 7, 0, Math.PI * 2);
      c.fill();
    }
  }
  if (spec.tie) {
    c.fillStyle = "#7a1d25";
    c.beginPath();
    c.moveTo(cx - 14, bodyTop + 8);
    c.lineTo(cx + 14, bodyTop + 8);
    c.lineTo(cx + 18, bodyTop + 150);
    c.lineTo(cx, bodyTop + 175);
    c.lineTo(cx - 18, bodyTop + 150);
    c.closePath();
    c.fill();
    c.strokeStyle = INK;
    c.lineWidth = 5;
    c.stroke();
  }

  if (spec.scarf) {
    c.fillStyle = spec.scarf;
    c.strokeStyle = INK;
    c.lineWidth = 7;
    c.beginPath();
    c.ellipse(cx, bodyTop + 14, 78, 26, 0, 0, Math.PI * 2);
    c.fill();
    c.stroke();
    c.beginPath();
    c.roundRect(cx + 20, bodyTop + 20, 34, 120, 8);
    c.fill();
    c.stroke();
  }
  // head
  c.save();
  c.translate(cx, headY);
  c.rotate(((pose.headTilt ?? 0) * Math.PI) / 180);
  c.scale(1 / Math.sqrt(sq), sq);
  // hair behind
  if (spec.hair && spec.hat !== "pith" && spec.hat !== "nonla" && spec.hat !== "helmet") {
    c.fillStyle = spec.hair;
    c.beginPath();
    c.arc(0, -10, headR + 8, Math.PI * 1.05, Math.PI * 1.95);
    c.fill();
  }
  c.fillStyle = skin;
  c.strokeStyle = INK;
  c.lineWidth = 13;
  c.beginPath();
  c.arc(0, 0, headR, 0, Math.PI * 2);
  c.fill();
  // face shading
  const hg = c.createRadialGradient(-40, -50, 20, 0, 0, headR);
  hg.addColorStop(0, "rgba(255,255,255,0.18)");
  hg.addColorStop(1, "rgba(80,40,20,0.16)");
  c.fillStyle = hg;
  c.fill();
  c.stroke();

  // eyes
  const eyes = pose.eyes ?? "dot";
  const lx = (pose.lookX ?? 0) * 8;
  c.fillStyle = INK;
  c.strokeStyle = INK;
  if (pose.blink) {
    c.lineWidth = 7;
    for (const ex of [-38, 38]) {
      c.beginPath();
      c.moveTo(ex - 16, 0);
      c.lineTo(ex + 16, 0);
      c.stroke();
    }
  } else if (eyes === "shock") {
    for (const ex of [-40, 40]) {
      c.fillStyle = "#fff";
      c.lineWidth = 7;
      c.beginPath();
      c.arc(ex, -5, 28, 0, Math.PI * 2);
      c.fill();
      c.stroke();
      c.fillStyle = INK;
      c.beginPath();
      c.arc(ex + lx, -5, 9, 0, Math.PI * 2);
      c.fill();
    }
  } else if (eyes === "happy") {
    c.lineWidth = 8;
    for (const ex of [-38, 38]) {
      c.beginPath();
      c.arc(ex, 4, 16, Math.PI * 1.1, Math.PI * 1.9);
      c.stroke();
    }
  } else if (eyes === "squint") {
    c.lineWidth = 8;
    for (const ex of [-38, 38]) {
      c.beginPath();
      c.moveTo(ex - 18, -2);
      c.lineTo(ex + 18, -2);
      c.stroke();
    }
    c.lineWidth = 7;
    c.beginPath();
    c.moveTo(-58, -30);
    c.lineTo(-20, -24);
    c.moveTo(58, -30);
    c.lineTo(20, -24);
    c.stroke();
  } else {
    for (const ex of [-36, 36]) {
      c.beginPath();
      c.ellipse(ex + lx, -4, 10, 13, 0, 0, Math.PI * 2);
      c.fill();
    }
    if (eyes === "angry") {
      c.lineWidth = 9;
      c.beginPath();
      c.moveTo(-60, -40);
      c.lineTo(-18, -24);
      c.moveTo(60, -40);
      c.lineTo(18, -24);
      c.stroke();
    } else if (eyes === "side") {
      c.lineWidth = 7;
      c.beginPath();
      c.moveTo(-56, -30);
      c.lineTo(-20, -34);
      c.moveTo(56, -36);
      c.lineTo(20, -30);
      c.stroke();
    }
  }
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
  // mouth
  const mouth = pose.mouth ?? "smile";
  c.strokeStyle = INK;
  c.lineWidth = 8;
  const my = spec.mustache ? 66 : 50;
  c.beginPath();
  if (mouth === "smile") c.arc(0, my - 22, 28, Math.PI * 0.2, Math.PI * 0.8);
  else if (mouth === "frown") c.arc(0, my + 18, 24, Math.PI * 1.2, Math.PI * 1.8);
  else if (mouth === "flat") {
    c.moveTo(-20, my);
    c.lineTo(20, my);
  } else if (mouth === "grin") {
    c.fillStyle = "#fff";
    c.moveTo(-36, my - 6);
    c.quadraticCurveTo(0, my + 40, 36, my - 6);
    c.closePath();
    c.fill();
  } else if (mouth === "open" || mouth === "o") {
    c.fillStyle = "#5a1d24";
    if (mouth === "o") c.ellipse(0, my + 4, 14, 18, 0, 0, Math.PI * 2);
    else c.ellipse(0, my + 4, 26, 20 + Math.abs(Math.sin(t * 9)) * 6, 0, 0, Math.PI * 2);
    c.fill();
  }
  c.stroke();
  if (pose.sweat) {
    c.fillStyle = "#9fd3ff";
    c.strokeStyle = INK;
    c.lineWidth = 4;
    c.beginPath();
    c.moveTo(95, -60);
    c.quadraticCurveTo(110, -30, 95, -20);
    c.quadraticCurveTo(80, -30, 95, -60);
    c.fill();
    c.stroke();
  }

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
    c.arc(0, -10, headR + 22, Math.PI * 1.05, Math.PI * 1.95);
    c.stroke();
    c.fillStyle = "#3a3a3a";
    c.lineWidth = 7;
    for (const s of [-1, 1]) {
      c.beginPath();
      c.roundRect(s * (headR + 4) - 22, -40, 44, 74, 16);
      c.fill();
      c.stroke();
    }
  }
  c.restore();

  // front arm (right)
  c.strokeStyle = INK;
  c.lineWidth = 18;
  const [rhx, rhy, rr] = drawLimb(c, cx + 70, shY, armR[0], armR[1], 120, 110, 1);
  // hands
  c.fillStyle = skin;
  c.lineWidth = 7;
  for (const [hx, hy] of [[lhx, lhy], [rhx, rhy]] as const) {
    c.beginPath();
    c.arc(hx, hy, 17, 0, Math.PI * 2);
    c.fill();
    c.stroke();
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
}> = ({ spec, pose, t, p, height = 1.9, face = 0, flip, light }) => {
  const m = useCanvasMats(W, H);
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
      castShadow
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
