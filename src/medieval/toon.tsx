import React, { useMemo } from "react";
import * as THREE from "three";

// Volumetric cartoon characters (reference style): big round head with a painted face,
// egg-shaped body with clothing texture, thick dark limbs with joints, black outline shells.

type V3 = [number, number, number];
export const INK = "#1b1820";

export type Brow = "calm" | "up" | "angry" | "sad";
export type EyeT = "open" | "big" | "happy" | "closed" | "squint" | "wide" | "sly";
export type MouthT = "smile" | "grin" | "laugh" | "open" | "o" | "flat" | "frown" | "teeth";
export type Face = { eyes?: EyeT; brows?: Brow; mouth?: MouthT; look?: [number, number]; blush?: boolean; sweat?: boolean; talk?: number; tears?: boolean };

export type Look = {
  skin?: string;
  hair?: string;
  hairStyle?: "cap" | "messy" | "bald" | "long";
  shirt: string;
  shirt2?: string; // belt / trim
  pants?: string;
  hat?: "none" | "hood" | "straw" | "coif" | "cap" | "felt";
  hatColor?: string;
  hatBand?: string;
  beard?: string;
  mustache?: string;
  apron?: string;
  vest?: string; // open jerkin over the shirt
  lace?: boolean; // V-neck with lacing
  patch?: string; // patch colour
  buttons?: boolean;
  rope?: boolean; // rope belt instead of leather
  collar?: string; // 3D collar ring colour
  stripes?: string;
  hem?: string; // trim at the bottom
};

// joint angles in degrees. arms: [forward swing, sideways raise, elbow bend]; legs: [forward swing, knee bend]
export type Rig = {
  armL?: [number, number, number];
  armR?: [number, number, number];
  legL?: [number, number];
  legR?: [number, number];
  lean?: number; // body pitch forward (deg)
  twist?: number; // body yaw (deg)
  headTilt?: number; // roll (deg)
  headNod?: number; // pitch (deg), negative = look up
  headTurn?: number; // yaw (deg)
  bob?: number; // vertical offset (m)
  squash?: number;
};

// ---------- shared materials ----------
const matCache = new Map<string, THREE.Material>();
// cel-shading ramp (cartoon look like the references: flat colour + soft shadow band)
const RAMP = (() => {
  const d = new Uint8Array([150, 150, 150, 255, 205, 205, 205, 255, 245, 245, 245, 255, 255, 255, 255, 255]);
  const t = new THREE.DataTexture(d, 4, 1, THREE.RGBAFormat);
  t.minFilter = t.magFilter = THREE.LinearFilter;
  t.needsUpdate = true;
  return t;
})();
export const toonMat = (o: { color?: string; map?: THREE.Texture }) => new THREE.MeshToonMaterial({ ...o, gradientMap: RAMP });
export const std = (color: string, _rough = 0.75) => {
  const k = `t${color}`;
  if (!matCache.has(k)) matCache.set(k, toonMat({ color }));
  return matCache.get(k)!;
};
export const OUTLINE = new THREE.MeshBasicMaterial({ color: INK, side: THREE.BackSide });

const canvasTex = (w: number, h: number, draw: (c: CanvasRenderingContext2D) => void) => {
  const cv = document.createElement("canvas");
  cv.width = w;
  cv.height = h;
  draw(cv.getContext("2d")!);
  const t = new THREE.CanvasTexture(cv);
  t.colorSpace = THREE.SRGBColorSpace;
  t.anisotropy = 8;
  return t;
};

// ---------- face painted on an equirectangular head texture (front of the sphere is u = 0.25) ----------
const FW = 1024, FH = 512;
function drawFace(c: CanvasRenderingContext2D, skin: string, f: Face, t: number) {
  c.fillStyle = skin;
  c.fillRect(0, 0, FW, FH);
  // soft cheek warmth
  const cx = FW * 0.25, cy = FH * 0.56;
  c.lineCap = "round";
  c.lineJoin = "round";
  const ex = 64, ey = cy - 14;
  const [lx, ly] = f.look ?? [0, 0];
  if (f.blush === true) {
    c.fillStyle = "rgba(240,110,120,0.30)";
    for (const s of [-1, 1]) {
      c.beginPath();
      c.ellipse(cx + s * 92, cy + 36, 30, 15, 0, 0, Math.PI * 2);
      c.fill();
    }
  }
  c.strokeStyle = INK;
  c.fillStyle = INK;
  const eyes = f.eyes ?? "open";
  for (const s of [-1, 1]) {
    const x = cx + s * ex;
    if (eyes === "happy") {
      c.lineWidth = 10;
      c.beginPath();
      c.arc(x, ey + 10, 21, Math.PI * 1.1, Math.PI * 1.9);
      c.stroke();
    } else if (eyes === "closed") {
      c.lineWidth = 8;
      c.beginPath();
      c.arc(x, ey - 6, 20, Math.PI * 0.15, Math.PI * 0.85);
      c.stroke();
    } else if (eyes === "squint") {
      c.lineWidth = 9;
      c.beginPath();
      c.moveTo(x - 22, ey + 4 * s);
      c.lineTo(x + 22, ey - 4 * s);
      c.stroke();
    } else {
      // reference style: solid black oval dots, no whites
      const rx = eyes === "wide" ? 25 : eyes === "big" ? 22 : 18.5;
      const ry = rx * (eyes === "sly" ? 0.55 : 1.18);
      // black oval under an upper-lid line (like the references)
      const exx = x + lx * 8, eyy = ey + ly * 6 + (eyes === "sly" ? 4 : 0);
      const noLid = eyes === "wide" || eyes === "big";
      const lidY = noLid ? eyy - ry * 1.2 : eyy - ry * 0.45;
      c.fillStyle = INK;
      c.save();
      c.beginPath();
      c.rect(exx - rx * 2, lidY, rx * 4, ry * 3);
      c.clip();
      c.beginPath();
      c.ellipse(exx, eyy, rx, ry, 0, 0, Math.PI * 2);
      c.fill();
      c.restore();
      c.lineWidth = 8;
      c.strokeStyle = INK;
      if (!noLid) c.beginPath();
      if (noLid) {
        // bright highlight in wide-open eyes
        c.fillStyle = "#ffffff";
        c.beginPath();
        c.arc(exx - rx * 0.3, eyy - ry * 0.35, rx * 0.28, 0, Math.PI * 2);
        c.fill();
        c.beginPath();
      }
      if (!noLid) c.moveTo(exx - rx * 1.35, lidY + 3);
      if (!noLid) {
        c.quadraticCurveTo(exx, lidY - 4, exx + rx * 1.35, lidY + 3);
        c.stroke();
      }
    }
  }
  // brows
  const brows = f.brows ?? "calm";
  c.lineWidth = 16;
  for (const s of [-1, 1]) {
    const x = cx + s * ex;
    c.beginPath();
    if (brows === "angry") {
      c.moveTo(x + s * 26, ey - 48);
      c.lineTo(x - s * 22, ey - 30);
    } else if (brows === "sad" || brows === "up") {
      const lift = brows === "up" ? -14 : 0;
      c.moveTo(x + s * 26, ey - 38 + lift);
      c.lineTo(x - s * 20, ey - 50 + lift);
    } else {
      c.moveTo(x - 26, ey - 36);
      c.quadraticCurveTo(x, ey - 44, x + 26, ey - 38);
    }
    c.stroke();
  }
  // mouth
  const m = f.mouth ?? "smile";
  const my = cy + 56;
  const talk = f.talk ?? 0;
  c.lineWidth = 8;
  c.strokeStyle = INK;
  if (m === "smile") {
    c.beginPath();
    c.arc(cx, my - 20, 24, Math.PI * 0.25, Math.PI * 0.75);
    c.stroke();
  } else if (m === "frown") {
    c.beginPath();
    c.arc(cx, my + 24, 28, Math.PI * 1.2, Math.PI * 1.8);
    c.stroke();
  } else if (m === "flat") {
    c.beginPath();
    c.moveTo(cx - 22, my);
    c.lineTo(cx + 22, my);
    c.stroke();
  } else if (m === "o") {
    c.fillStyle = "#5a1d24";
    c.beginPath();
    c.ellipse(cx, my, 15, 20, 0, 0, Math.PI * 2);
    c.fill();
    c.stroke();
  } else if (m === "teeth") {
    c.fillStyle = "#fff";
    c.beginPath();
    c.roundRect(cx - 48, my - 16, 96, 36, 14);
    c.fill();
    c.stroke();
    c.lineWidth = 3.5;
    c.beginPath();
    c.moveTo(cx - 46, my + 2);
    c.lineTo(cx + 46, my + 2);
    for (let x = -24; x <= 24; x += 16) {
      c.moveTo(cx + x, my - 15);
      c.lineTo(cx + x, my + 19);
    }
    c.stroke();
  } else {
    // grin / laugh / open: big D-shaped mouth with teeth and tongue
    const h = m === "grin" ? 26 : m === "laugh" ? 36 + Math.abs(Math.sin(t * 18)) * 10 : 22 + talk * 18;
    const w = m === "open" ? 30 : 42;
    c.fillStyle = "#6b1f28";
    c.beginPath();
    c.moveTo(cx - w, my - 14);
    c.quadraticCurveTo(cx, my - 22, cx + w, my - 14);
    c.quadraticCurveTo(cx + w * 0.9, my - 14 + h, cx, my - 14 + h);
    c.quadraticCurveTo(cx - w * 0.9, my - 14 + h, cx - w, my - 14);
    c.closePath();
    c.fill();
    c.save();
    c.clip();
    c.fillStyle = "#ffffff";
    c.fillRect(cx - w, my - 22, w * 2, 16);
    c.fillStyle = "#e0606c";
    c.beginPath();
    c.ellipse(cx, my - 14 + h, w * 0.55, h * 0.35, 0, 0, Math.PI * 2);
    c.fill();
    c.restore();
    c.beginPath();
    c.moveTo(cx - w, my - 14);
    c.quadraticCurveTo(cx, my - 22, cx + w, my - 14);
    c.quadraticCurveTo(cx + w * 0.9, my - 14 + h, cx, my - 14 + h);
    c.quadraticCurveTo(cx - w * 0.9, my - 14 + h, cx - w, my - 14);
    c.closePath();
    c.lineWidth = 8;
    c.stroke();
  }
  if (f.tears) {
    c.fillStyle = "rgba(120,200,255,0.9)";
    for (const sd of [-1, 1]) {
      const x = cx + sd * 64;
      c.beginPath();
      c.moveTo(x - 7, ey + 18);
      c.quadraticCurveTo(x - 10, ey + 80, x, ey + 110);
      c.quadraticCurveTo(x + 10, ey + 80, x + 7, ey + 18);
      c.fill();
    }
  }
  if (f.sweat) {
    c.fillStyle = "#8fd0ff";
    c.strokeStyle = INK;
    c.lineWidth = 5;
    const x = cx + 120, y = ey - 40;
    c.beginPath();
    c.moveTo(x, y - 34);
    c.quadraticCurveTo(x + 20, y, x, y + 10);
    c.quadraticCurveTo(x - 20, y, x, y - 34);
    c.fill();
    c.stroke();
  }
}

const useFace = (skin: string, face: Face, t: number) => {
  const tex = useMemo(() => canvasTex(FW, FH, () => {}), []);
  const animated = face.mouth === "laugh" || (face.talk ?? 0) > 0;
  const key = JSON.stringify(face) + (animated ? Math.round(t * 60) : "");
  useMemo(() => {
    const c = (tex.image as HTMLCanvasElement).getContext("2d")!;
    drawFace(c, skin, face, t);
    tex.needsUpdate = true;
  }, [key, skin]);
  return tex;
};

// cloth: canvas wrapped around the body lathe. x=128 is the front centre, x=384 the back, y=0 the neck, y=512 the hem.
const clothCache = new Map<string, THREE.Texture>();
let seedN = 1;
const rnd = () => {
  seedN = (seedN * 16807) % 2147483647;
  return seedN / 2147483647;
};
const cloth = (L: Look) => {
  const k = JSON.stringify(L);
  if (!clothCache.has(k)) {
    seedN = 7;
    clothCache.set(
      k,
      canvasTex(1024, 1024, (c) => {
        const S = 2; // drawn at 512 units, scaled
        c.scale(S, S);
        c.fillStyle = L.shirt;
        c.fillRect(0, 0, 512, 512);
        if (L.stripes) {
          c.fillStyle = L.stripes;
          for (let y = 30; y < 512; y += 44) c.fillRect(0, y, 512, 20);
        }
        // weave
        for (let i = 0; i < 9000; i++) {
          c.fillStyle = rnd() > 0.5 ? "rgba(255,255,255,0.05)" : "rgba(0,0,0,0.06)";
          c.fillRect(rnd() * 512, rnd() * 512, 2 + rnd() * 3, 1);
        }
        // folds: soft dark creases fanning towards the hem, front and back
        for (const cx0 of [128, 384]) {
          for (let i = -3; i <= 3; i++) {
            const g = c.createLinearGradient(cx0 + i * 26 - 8, 0, cx0 + i * 26 + 8, 0);
            g.addColorStop(0, "rgba(0,0,0,0)");
            g.addColorStop(0.5, "rgba(0,0,0,0.13)");
            g.addColorStop(1, "rgba(0,0,0,0)");
            c.fillStyle = g;
            c.beginPath();
            c.moveTo(cx0 + i * 14, 200);
            c.lineTo(cx0 + i * 30 - 6, 512);
            c.lineTo(cx0 + i * 30 + 10, 512);
            c.closePath();
            c.fill();
          }
        }
        // vest / jerkin: covers the sides and back, open at the front
        if (L.vest) {
          c.fillStyle = L.vest;
          c.fillRect(128 + 40, 0, 512 - 80, 470);
          c.fillRect(0, 0, 128 - 40, 470);
          for (let i = 0; i < 4000; i++) {
            const x = rnd() * 512, y = rnd() * 470;
            if (x > 88 && x < 168) continue;
            c.fillStyle = rnd() > 0.5 ? "rgba(255,255,255,0.05)" : "rgba(0,0,0,0.08)";
            c.fillRect(x, y, 2, 2);
          }
          c.strokeStyle = "rgba(20,12,6,0.85)";
          c.lineWidth = 4;
          for (const x of [88, 168]) {
            c.beginPath();
            c.moveTo(x, 0);
            c.lineTo(x, 470);
            c.stroke();
          }
          c.setLineDash([6, 5]);
          c.lineWidth = 2;
          c.strokeStyle = "rgba(240,220,180,0.55)";
          for (const x of [82, 174]) {
            c.beginPath();
            c.moveTo(x, 4);
            c.lineTo(x, 466);
            c.stroke();
          }
          c.beginPath();
          c.moveTo(0, 464);
          c.lineTo(80, 464);
          c.moveTo(176, 464);
          c.lineTo(512, 464);
          c.stroke();
          c.setLineDash([]);
        }
        if (L.apron) {
          c.fillStyle = L.apron;
          c.fillRect(70, 180, 116, 332);
          c.strokeStyle = "rgba(0,0,0,0.25)";
          c.lineWidth = 3;
          c.strokeRect(70, 180, 116, 332);
        }
        // V-neck with lacing
        if (L.lace) {
          c.fillStyle = "rgba(60,30,20,0.55)";
          c.beginPath();
          c.moveTo(108, 0);
          c.lineTo(128, 96);
          c.lineTo(148, 0);
          c.closePath();
          c.fill();
          c.strokeStyle = "#3a2414";
          c.lineWidth = 3;
          for (let y = 14; y < 90; y += 18) {
            const w = 20 - y * 0.2;
            c.beginPath();
            c.moveTo(128 - w - 4, y);
            c.lineTo(128 + w + 4, y + 14);
            c.moveTo(128 + w + 4, y);
            c.lineTo(128 - w - 4, y + 14);
            c.stroke();
          }
        } else {
          c.fillStyle = "rgba(0,0,0,0.3)";
          c.beginPath();
          c.ellipse(128, 0, 44, 30, 0, 0, Math.PI);
          c.fill();
        }
        if (L.buttons) {
          for (let i = 0; i < 4; i++) {
            const y = 80 + i * 70;
            c.fillStyle = "#d9c9a0";
            c.strokeStyle = "rgba(0,0,0,0.6)";
            c.lineWidth = 2;
            c.beginPath();
            c.arc(128, y, 8, 0, Math.PI * 2);
            c.fill();
            c.stroke();
          }
          c.strokeStyle = "rgba(0,0,0,0.35)";
          c.lineWidth = 3;
          c.strokeRect(150, 70, 56, 46);
          c.strokeRect(50, 70, 56, 46);
        }
        if (L.patch) {
          c.save();
          c.translate(70, 300);
          c.rotate(-0.12);
          c.fillStyle = L.patch;
          c.fillRect(0, 0, 54, 46);
          c.setLineDash([5, 4]);
          c.strokeStyle = "#efe3c4";
          c.lineWidth = 2.5;
          c.strokeRect(4, 4, 46, 38);
          c.setLineDash([]);
          c.restore();
        }
        // hem band with stitches
        c.fillStyle = L.hem ?? "rgba(0,0,0,0.22)";
        c.fillRect(0, 478, 512, 34);
        c.setLineDash([7, 5]);
        c.strokeStyle = "rgba(255,240,210,0.45)";
        c.lineWidth = 2;
        c.beginPath();
        c.moveTo(0, 484);
        c.lineTo(512, 484);
        c.stroke();
        c.setLineDash([]);
        // side seams
        c.strokeStyle = "rgba(0,0,0,0.2)";
        c.lineWidth = 2;
        for (const x of [0, 256]) {
          c.beginPath();
          c.moveTo(x + 1, 0);
          c.lineTo(x + 1, 512);
          c.stroke();
        }
      }),
    );
  }
  return clothCache.get(k)!;
};

// a capsule between two points
const Bone: React.FC<{ a: THREE.Vector3; b: THREE.Vector3; r: number; mat: THREE.Material; outline?: boolean }> = ({ a, b, r, mat, outline = true }) => {
  const d = b.clone().sub(a);
  const L = d.length();
  const mid = a.clone().add(b).multiplyScalar(0.5);
  const q = new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 1, 0), d.clone().normalize());
  return (
    <group position={mid} quaternion={q}>
      <mesh material={mat} castShadow>
        <capsuleGeometry args={[r, L, 4, 12]} />
      </mesh>
      {outline && (
        <mesh material={OUTLINE}>
          <capsuleGeometry args={[r + 0.012, L, 4, 12]} />
        </mesh>
      )}
    </group>
  );
};

const rad = (d: number) => (d * Math.PI) / 180;
// limb direction: hanging down, swung forward around x, raised sideways around z
const limbDir = (swing: number, raise: number, side: number) => new THREE.Vector3(0, -1, 0).applyEuler(new THREE.Euler(rad(-swing), 0, rad(raise) * side, "ZXY"));

const bodyGeo = (() => {
  let g: THREE.LatheGeometry | null = null;
  return () => {
    if (!g) {
      const pts = [
        [0.0, 0.0],
        [0.13, 0.0],
        [0.175, 0.03],
        [0.19, 0.09],
        [0.19, 0.25],
        [0.184, 0.4],
        [0.168, 0.47],
        [0.12, 0.51],
        [0.04, 0.525],
        [0.0, 0.527],
      ].map(([r, y]) => new THREE.Vector2(r, y));
      g = new THREE.LatheGeometry(pts, 32);
    }
    return g;
  };
})();

export const Toon: React.FC<{ look: Look; face: Face; rig?: Rig; t: number; p: V3; rot?: number; s?: number; holdL?: React.ReactNode; holdR?: React.ReactNode; shadow?: boolean }> = ({ look, face, rig = {}, t, p, rot = 0, s = 1, holdL, holdR, shadow = true }) => {
  const skin = look.skin ?? "#fff3e0";
  const faceTex = useFace(skin, face, t);
  const headMat = useMemo(() => toonMat({ map: faceTex }), [faceTex]);
  const shirtMat = useMemo(() => toonMat({ map: cloth(look) }), [JSON.stringify(look)]);
  const limb = std(INK, 0.6);
  const hairMat = std(look.hair ?? "#5b3a22", 0.85);
  const hatMat = std(look.hatColor ?? "#8a6a3a", 0.95);
  const pants = std(look.pants ?? "#4a3c2e", 0.9);

  const sq = rig.squash ?? 1;
  const hipY = 0.86 + (rig.bob ?? 0);
  const R = 0.235; // head radius (wide, slightly squashed oval like the refs)
  const HY = 0.86;
  const bodyTop = hipY + 0.52 * sq;
  const NECK = 0.035;
  const headY = bodyTop + NECK + R * HY * 0.88;
  const lean = rad(rig.lean ?? 0);

  // legs (world-ish, in character space)
  const leg = (side: number, [sw, knee]: [number, number]) => {
    const hip = new THREE.Vector3(side * 0.07, hipY + 0.05, 0);
    const k = hip.clone().add(limbDir(sw, 3, side).multiplyScalar(0.44));
    const foot = k.clone().add(limbDir(sw - knee, 1, side).multiplyScalar(0.44));
    return { hip, k, foot };
  };
  const L = leg(-1, rig.legL ?? [0, 0]);
  const Rl = leg(1, rig.legR ?? [0, 0]);

  // arms in body space (they lean with the body)
  const arm = (side: number, [sw, raise, elbow]: [number, number, number]) => {
    const sh = new THREE.Vector3(side * 0.172, 0.42 * sq, 0);
    const e = sh.clone().add(limbDir(sw, raise, side).multiplyScalar(0.3));
    const h = e.clone().add(limbDir(sw + elbow, raise * 0.7, side).multiplyScalar(0.28));
    return { sh, e, h };
  };
  const AL = arm(-1, rig.armL ?? [0, 12, 10]);
  const AR = arm(1, rig.armR ?? [0, 12, 10]);

  return (
    <group position={p} rotation={[0, rot, 0]} scale={s}>
      {/* legs + shoes */}
      {[L, Rl].map((g, i) => (
        <React.Fragment key={i}>
          <Bone a={g.hip} b={g.k} r={0.026} mat={limb} outline={false} />
          <Bone a={g.k} b={g.foot} r={0.026} mat={limb} outline={false} />
          <mesh position={[g.foot.x, g.foot.y + 0.02, g.foot.z + 0.04]} scale={[0.055, 0.035, 0.1]} material={limb} castShadow>
            <sphereGeometry args={[1, 16, 10]} />
          </mesh>
        </React.Fragment>
      ))}
      {/* upper body pivots at the hips */}
      <group position={[0, hipY, 0]} rotation={[lean, rad(rig.twist ?? 0), 0]}>
        <group scale={[1 / Math.sqrt(sq), sq, 1 / Math.sqrt(sq)]}>
          <mesh geometry={bodyGeo()} material={shirtMat} rotation={[0, -Math.PI / 2, 0]} castShadow />
          <mesh geometry={bodyGeo()} material={OUTLINE} scale={[1.11, 1.03, 1.11]} position={[0, -0.006, 0]} />
          {look.shirt2 && (
            <group position={[0, 0.17, 0]}>
              <mesh rotation={[Math.PI / 2, 0, 0]} material={std(look.shirt2, look.rope ? 1 : 0.55)} castShadow>
                <torusGeometry args={[0.191, look.rope ? 0.014 : 0.018, 10, 48]} />
              </mesh>
              {look.rope ? (
                <>
                  <mesh position={[0.05, -0.05, 0.19]} rotation={[0, 0, 0.2]} material={std(look.shirt2, 1)}>
                    <capsuleGeometry args={[0.012, 0.1, 4, 8]} />
                  </mesh>
                  <mesh position={[0.075, -0.04, 0.185]} rotation={[0, 0, -0.3]} material={std(look.shirt2, 1)}>
                    <capsuleGeometry args={[0.012, 0.08, 4, 8]} />
                  </mesh>
                </>
              ) : (
                <mesh position={[0, 0, 0.195]} material={std("#c9a24a", 0.35)}>
                  <boxGeometry args={[0.05, 0.045, 0.015]} />
                </mesh>
              )}
            </group>
          )}
          {look.collar && (
            <mesh position={[0, 0.5, 0]} rotation={[Math.PI / 2, 0, 0]} material={std(look.collar, 0.9)} castShadow>
              <torusGeometry args={[0.09, 0.028, 10, 32]} />
            </mesh>
          )}
        </group>
        {[AL, AR].map((g, i) => (
          <React.Fragment key={i}>
            <Bone a={g.sh} b={g.e} r={0.03} mat={limb} outline={false} />
            <Bone a={g.e} b={g.h} r={0.03} mat={limb} outline={false} />
            <mesh position={g.h} material={limb} castShadow>
              <sphereGeometry args={[0.045, 16, 12]} />
            </mesh>
            {(i === 0 ? holdL : holdR) && <group position={g.h}>{i === 0 ? holdL : holdR}</group>}
          </React.Fragment>
        ))}
        {/* neck */}
        <mesh position={[0, bodyTop - hipY + NECK / 2 + 0.01, 0]} material={limb} castShadow>
          <cylinderGeometry args={[0.035, 0.04, NECK + 0.06, 12]} />
        </mesh>
        {/* head */}
        <group position={[0, headY - hipY, 0]} rotation={[rad(rig.headNod ?? 0), rad(rig.headTurn ?? 0), rad(rig.headTilt ?? 0)]} scale={[1.12, HY, 1.0]}>
          <mesh material={headMat} castShadow>
            <sphereGeometry args={[R, 48, 32]} />
          </mesh>
          <mesh material={OUTLINE}>
            <sphereGeometry args={[R + 0.02, 48, 32]} />
          </mesh>
          {look.hairStyle !== "bald" && look.hat !== "hood" && (
            <group rotation={[-0.32, 0, 0]}>
              <mesh material={hairMat} castShadow>
                <sphereGeometry args={[R * 1.045, 40, 20, 0, Math.PI * 2, 0, look.hairStyle === "long" ? 1.6 : 1.2]} />
              </mesh>
              <mesh material={OUTLINE}>
                <sphereGeometry args={[R * 1.045 + 0.018, 40, 20, 0, Math.PI * 2, 0, look.hairStyle === "long" ? 1.6 : 1.2]} />
              </mesh>
              {/* tufts */}
              {([] as number[]).map((x, i) => (
                <mesh key={i} position={[x, R * 1.0, 0.1 - Math.abs(x) * 0.3]} rotation={[0.3, 0, x * 2]} material={hairMat}>
                  <coneGeometry args={[0.06, 0.16, 8]} />
                </mesh>
              ))}
            </group>
          )}
          {look.hat === "hood" && (
            <mesh material={hatMat} rotation={[-0.25, 0, 0]} castShadow>
              <sphereGeometry args={[R * 1.08, 40, 24, Math.PI * 0.15, Math.PI * 1.7, 0, 2.2]} />
            </mesh>
          )}
          {look.hat === "straw" && (
            <group position={[0, R * 0.72, 0]} rotation={[-0.12, 0, 0]}>
              <mesh material={hatMat} castShadow>
                <cylinderGeometry args={[0.62, 0.66, 0.04, 32]} />
              </mesh>
              <mesh position={[0, 0.12, 0]} material={hatMat} castShadow>
                <cylinderGeometry args={[0.22, 0.3, 0.24, 24]} />
              </mesh>
            </group>
          )}
          {look.hat === "cap" && (
            <group rotation={[-0.05, 0, 0.05]}>
              <mesh material={hatMat} castShadow>
                <sphereGeometry args={[R * 1.08, 40, 20, 0, Math.PI * 2, 0, 1.12]} />
              </mesh>
              <mesh material={OUTLINE}>
                <sphereGeometry args={[R * 1.08 + 0.02, 40, 20, 0, Math.PI * 2, 0, 1.12]} />
              </mesh>
              <mesh position={[0, R * 0.45, 0]} rotation={[Math.PI / 2, 0, 0]} material={std(look.hatBand ?? "#3a2a1c", 0.9)} castShadow>
                <torusGeometry args={[R * 0.97, 0.028, 10, 40]} />
              </mesh>
              {/* soft floppy top */}
              <mesh position={[R * 0.25, R * 1.0, -R * 0.15]} rotation={[0, 0, -0.5]} scale={[1.3, 0.7, 1]} material={hatMat} castShadow>
                <sphereGeometry args={[R * 0.42, 20, 14]} />
              </mesh>
              <mesh position={[R * 0.25, R * 1.0, -R * 0.15]} rotation={[0, 0, -0.5]} scale={[1.3, 0.7, 1]} material={OUTLINE}>
                <sphereGeometry args={[R * 0.42 + 0.018, 20, 14]} />
              </mesh>
            </group>
          )}
          {look.hat === "felt" && (
            <group position={[0, R * 0.62, 0]} rotation={[-0.1, 0, 0.05]}>
              <mesh material={hatMat} castShadow>
                <cylinderGeometry args={[R * 1.55, R * 1.6, 0.03, 36]} />
              </mesh>
              <mesh position={[0, 0.1, 0]} material={hatMat} castShadow>
                <cylinderGeometry args={[R * 0.72, R * 0.95, 0.22, 28]} />
              </mesh>
              <mesh position={[0, 0.03, 0]} material={std(look.hatBand ?? "#3a2a1c", 0.9)}>
                <cylinderGeometry args={[R * 0.96, R * 0.97, 0.05, 28]} />
              </mesh>
            </group>
          )}
          {look.hat === "coif" && (
            <group rotation={[-0.35, 0, 0]}>
              <mesh material={hatMat} castShadow>
                <sphereGeometry args={[R * 1.05, 40, 20, 0, Math.PI * 2, 0, 1.35]} />
              </mesh>
              <mesh material={OUTLINE}>
                <sphereGeometry args={[R * 1.05 + 0.018, 40, 20, 0, Math.PI * 2, 0, 1.35]} />
              </mesh>
            </group>
          )}
          {look.beard && (
            <>
              <mesh material={std(look.beard, 0.9)} castShadow>
                <sphereGeometry args={[R * 1.03, 40, 16, 0, Math.PI, Math.PI * 0.7, Math.PI * 0.3]} />
              </mesh>
              <mesh material={OUTLINE}>
                <sphereGeometry args={[R * 1.03 + 0.016, 40, 16, 0, Math.PI, Math.PI * 0.7, Math.PI * 0.3]} />
              </mesh>
            </>
          )}
          {look.mustache && (
            <mesh position={[0, -R * 0.2, R * 0.95]} scale={[1.6, 0.45, 0.5]} material={std(look.mustache, 0.9)}>
              <sphereGeometry args={[0.07, 16, 10]} />
            </mesh>
          )}
        </group>
      </group>
      {/* contact shadow */}
      {shadow && <mesh position={[0, 0.005, 0]} rotation={[-Math.PI / 2, 0, 0]}>
        <circleGeometry args={[0.26, 24]} />
        <meshBasicMaterial color="#000" transparent opacity={0.22} depthWrite={false} />
      </mesh>}
    </group>
  );
};

// ---------- motion presets ----------
export const run = (t: number, speed = 1): Rig => {
  const ph = t * Math.PI * 2 * 2.1 * speed;
  const s = Math.sin(ph);
  return {
    legL: [s * 42, Math.max(0, -Math.cos(ph)) * 70 + 10],
    legR: [-s * 42, Math.max(0, Math.cos(ph)) * 70 + 10],
    armL: [-s * 55, 14, 70],
    armR: [s * 55, 14, 70],
    lean: 12,
    bob: Math.abs(Math.cos(ph)) * 0.07,
    twist: s * 8,
    headTilt: s * 3,
  };
};

export const walk = (t: number, speed = 1): Rig => {
  const ph = t * Math.PI * 2 * 1.2 * speed;
  const s = Math.sin(ph);
  return {
    legL: [s * 24, Math.max(0, -Math.cos(ph)) * 30 + 4],
    legR: [-s * 24, Math.max(0, Math.cos(ph)) * 30 + 4],
    armL: [-s * 28, 10, 20],
    armR: [s * 28, 10, 20],
    lean: 3,
    bob: Math.abs(Math.cos(ph)) * 0.03,
    twist: s * 4,
  };
};

export const laugh = (t: number): Rig => {
  const sh = Math.sin(t * 22);
  return {
    armL: [30, 30, 100],
    armR: [30, 30, 100],
    legL: [0, 4],
    legR: [0, 4],
    lean: -8 + sh * 2,
    headNod: -14 + sh * 4,
    headTilt: sh * 3,
    bob: Math.abs(sh) * 0.02,
    squash: 1 + sh * 0.02,
  };
};
