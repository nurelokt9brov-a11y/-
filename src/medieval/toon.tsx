import React, { useMemo } from "react";
import * as THREE from "three";

// Volumetric cartoon characters (reference style): big round head with a painted face,
// egg-shaped body with clothing texture, thick dark limbs with joints, black outline shells.

type V3 = [number, number, number];
const INK = "#1b1820";

export type Brow = "calm" | "up" | "angry" | "sad";
export type EyeT = "open" | "big" | "happy" | "closed" | "squint" | "wide";
export type MouthT = "smile" | "grin" | "laugh" | "open" | "o" | "flat" | "frown" | "teeth";
export type Face = { eyes?: EyeT; brows?: Brow; mouth?: MouthT; look?: [number, number]; blush?: boolean; sweat?: boolean; talk?: number };

export type Look = {
  skin?: string;
  hair?: string;
  hairStyle?: "cap" | "messy" | "bald" | "long";
  shirt: string;
  shirt2?: string; // belt / trim
  pants?: string;
  hat?: "none" | "hood" | "straw" | "coif";
  hatColor?: string;
  beard?: string;
  mustache?: string;
  apron?: string;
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
const std = (color: string, rough = 0.75) => {
  const k = `s${color}${rough}`;
  if (!matCache.has(k)) matCache.set(k, new THREE.MeshStandardMaterial({ color, roughness: rough, metalness: 0 }));
  return matCache.get(k)!;
};
const OUTLINE = new THREE.MeshBasicMaterial({ color: INK, side: THREE.BackSide });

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
  const ex = 52, ey = cy - 18;
  const [lx, ly] = f.look ?? [0, 0];
  if (f.blush !== false) {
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
      c.lineWidth = 9;
      c.beginPath();
      c.arc(x, ey + 10, 20, Math.PI * 1.1, Math.PI * 1.9);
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
      const r = eyes === "wide" ? 34 : eyes === "big" ? 29 : 24;
      c.fillStyle = "#ffffff";
      c.lineWidth = 7;
      c.beginPath();
      c.ellipse(x, ey, r, r * 1.08, 0, 0, Math.PI * 2);
      c.fill();
      c.stroke();
      c.fillStyle = INK;
      const pr = eyes === "wide" ? 9 : 12;
      c.beginPath();
      c.arc(x + lx * r * 0.45, ey + ly * r * 0.4, pr, 0, Math.PI * 2);
      c.fill();
      c.fillStyle = "#ffffff";
      c.beginPath();
      c.arc(x + lx * r * 0.45 - 4, ey + ly * r * 0.4 - 5, 3.5, 0, Math.PI * 2);
      c.fill();
    }
  }
  // brows
  const brows = f.brows ?? "calm";
  c.lineWidth = 11;
  for (const s of [-1, 1]) {
    const x = cx + s * ex;
    c.beginPath();
    if (brows === "angry") {
      c.moveTo(x - s * 30 + 0, ey - 52);
      c.lineTo(x + s * -0 - s * -24, ey - 34);
    } else if (brows === "sad" || brows === "up") {
      const lift = brows === "up" ? -14 : 0;
      c.moveTo(x + s * 30, ey - 44 + lift);
      c.lineTo(x - s * 22, ey - 58 + lift);
    } else {
      c.moveTo(x - 26, ey - 48);
      c.quadraticCurveTo(x, ey - 60, x + 26, ey - 48);
    }
    c.stroke();
  }
  // mouth
  const m = f.mouth ?? "smile";
  const my = cy + 62;
  const talk = f.talk ?? 0;
  c.lineWidth = 8;
  c.strokeStyle = INK;
  if (m === "smile") {
    c.beginPath();
    c.arc(cx, my - 26, 34, Math.PI * 0.2, Math.PI * 0.8);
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
    const h = m === "grin" ? 34 : m === "laugh" ? 46 + Math.abs(Math.sin(t * 18)) * 14 : 30 + talk * 22;
    const w = m === "open" ? 40 : 58;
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

// cloth: base colour with weave noise, seams, optional belt
const clothCache = new Map<string, THREE.Texture>();
const cloth = (base: string, belt?: string, apron?: string) => {
  const k = `${base}${belt}${apron}`;
  if (!clothCache.has(k))
    clothCache.set(
      k,
      canvasTex(512, 512, (c) => {
        c.fillStyle = base;
        c.fillRect(0, 0, 512, 512);
        for (let i = 0; i < 3500; i++) {
          const x = Math.random() * 512, y = Math.random() * 512;
          c.fillStyle = Math.random() > 0.5 ? "rgba(255,255,255,0.05)" : "rgba(0,0,0,0.07)";
          c.fillRect(x, y, 3, 1);
        }
        c.strokeStyle = "rgba(0,0,0,0.25)";
        c.lineWidth = 3;
        c.setLineDash([8, 6]);
        for (const x of [128, 384]) {
          c.beginPath();
          c.moveTo(x, 0);
          c.lineTo(x, 512);
          c.stroke();
        }
        c.setLineDash([]);
        if (apron) {
          c.fillStyle = apron;
          c.fillRect(64, 200, 128, 312);
        }
        if (belt) {
          c.fillStyle = belt;
          c.fillRect(0, 330, 512, 36);
          c.fillStyle = "#c9a24a";
          c.fillRect(110, 334, 30, 28);
        }
        // neckline (front of the lathe is u ~ 0.25 after our rotation)
        c.fillStyle = "rgba(0,0,0,0.35)";
        c.beginPath();
        c.ellipse(128, 0, 50, 46, 0, 0, Math.PI);
        c.fill();
      }),
    );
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
        [0.17, 0.02],
        [0.24, 0.1],
        [0.255, 0.22],
        [0.235, 0.36],
        [0.19, 0.46],
        [0.11, 0.52],
        [0.0, 0.54],
      ].map(([r, y]) => new THREE.Vector2(r, y));
      g = new THREE.LatheGeometry(pts, 32);
    }
    return g;
  };
})();

export const Toon: React.FC<{ look: Look; face: Face; rig?: Rig; t: number; p: V3; rot?: number; s?: number }> = ({ look, face, rig = {}, t, p, rot = 0, s = 1 }) => {
  const skin = look.skin ?? "#f6ede0";
  const faceTex = useFace(skin, face, t);
  const headMat = useMemo(() => new THREE.MeshStandardMaterial({ map: faceTex, roughness: 0.65 }), [faceTex]);
  const shirtMat = useMemo(() => new THREE.MeshStandardMaterial({ map: cloth(look.shirt, look.shirt2, look.apron), roughness: 0.9 }), [look.shirt, look.shirt2, look.apron]);
  const limb = std(INK, 0.6);
  const hairMat = std(look.hair ?? "#5b3a22", 0.85);
  const hatMat = std(look.hatColor ?? "#8a6a3a", 0.95);
  const pants = std(look.pants ?? "#4a3c2e", 0.9);

  const sq = rig.squash ?? 1;
  const hipY = 0.6 + (rig.bob ?? 0);
  const R = 0.36; // head radius
  const bodyTop = hipY + 0.5 * sq;
  const headY = bodyTop + R * 0.92;
  const lean = rad(rig.lean ?? 0);

  // legs (world-ish, in character space)
  const leg = (side: number, [sw, knee]: [number, number]) => {
    const hip = new THREE.Vector3(side * 0.1, hipY + 0.04, 0);
    const k = hip.clone().add(limbDir(sw, 4, side).multiplyScalar(0.3));
    const foot = k.clone().add(limbDir(sw - knee, 2, side).multiplyScalar(0.3));
    return { hip, k, foot };
  };
  const L = leg(-1, rig.legL ?? [0, 0]);
  const Rl = leg(1, rig.legR ?? [0, 0]);

  // arms in body space (they lean with the body)
  const arm = (side: number, [sw, raise, elbow]: [number, number, number]) => {
    const sh = new THREE.Vector3(side * 0.2, 0.4 * sq, 0);
    const e = sh.clone().add(limbDir(sw, raise, side).multiplyScalar(0.27));
    const h = e.clone().add(limbDir(sw + elbow, raise * 0.7, side).multiplyScalar(0.25));
    return { sh, e, h };
  };
  const AL = arm(-1, rig.armL ?? [0, 12, 10]);
  const AR = arm(1, rig.armR ?? [0, 12, 10]);

  return (
    <group position={p} rotation={[0, rot, 0]} scale={s}>
      {/* legs + shoes */}
      {[L, Rl].map((g, i) => (
        <React.Fragment key={i}>
          <Bone a={g.hip} b={g.k} r={0.05} mat={pants} />
          <Bone a={g.k} b={g.foot} r={0.045} mat={limb} />
          <mesh position={[g.foot.x, g.foot.y, g.foot.z + 0.05]} scale={[0.08, 0.055, 0.13]} material={std("#3a2a1c", 0.8)} castShadow>
            <sphereGeometry args={[1, 16, 10]} />
          </mesh>
        </React.Fragment>
      ))}
      {/* upper body pivots at the hips */}
      <group position={[0, hipY, 0]} rotation={[lean, rad(rig.twist ?? 0), 0]}>
        <group scale={[1 / Math.sqrt(sq), sq, 1 / Math.sqrt(sq)]}>
          <mesh geometry={bodyGeo()} material={shirtMat} rotation={[0, -Math.PI / 2, 0]} castShadow />
          <mesh geometry={bodyGeo()} material={OUTLINE} scale={[1.06, 1.03, 1.06]} position={[0, -0.01, 0]} />
        </group>
        {[AL, AR].map((g, i) => (
          <React.Fragment key={i}>
            <Bone a={g.sh} b={g.e} r={0.05} mat={shirtMat} />
            <Bone a={g.e} b={g.h} r={0.042} mat={limb} />
            <mesh position={g.h} material={limb} castShadow>
              <sphereGeometry args={[0.06, 16, 12]} />
            </mesh>
          </React.Fragment>
        ))}
        {/* head */}
        <group position={[0, headY - hipY, 0]} rotation={[rad(rig.headNod ?? 0), rad(rig.headTurn ?? 0), rad(rig.headTilt ?? 0)]}>
          <mesh material={headMat} castShadow>
            <sphereGeometry args={[R, 48, 32]} />
          </mesh>
          <mesh material={OUTLINE}>
            <sphereGeometry args={[R + 0.022, 48, 32]} />
          </mesh>
          {/* ears */}
          {[-1, 1].map((sd) => (
            <mesh key={sd} position={[sd * R * 0.98, -0.02, 0]} scale={[0.4, 1, 0.7]} material={std(skin, 0.7)}>
              <sphereGeometry args={[0.07, 12, 10]} />
            </mesh>
          ))}
          {look.hairStyle !== "bald" && look.hat !== "hood" && (
            <group rotation={[-0.2, 0, 0]}>
              <mesh material={hairMat} castShadow>
                <sphereGeometry args={[R * 1.035, 40, 20, 0, Math.PI * 2, 0, look.hairStyle === "long" ? 1.55 : 1.05]} />
              </mesh>
              {/* tufts */}
              {(look.hairStyle === "messy" ? [-0.18, -0.06, 0.06, 0.18] : []).map((x, i) => (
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
          {look.hat === "coif" && (
            <mesh material={hatMat} rotation={[-0.35, 0, 0]} castShadow>
              <sphereGeometry args={[R * 1.05, 40, 20, 0, Math.PI * 2, 0, 1.35]} />
            </mesh>
          )}
          {look.beard && (
            <mesh position={[0, -R * 0.55, R * 0.45]} scale={[1.1, 0.8, 0.7]} material={std(look.beard, 0.9)} castShadow>
              <sphereGeometry args={[R * 0.55, 24, 16, 0, Math.PI * 2, Math.PI * 0.35, Math.PI * 0.65]} />
            </mesh>
          )}
          {look.mustache && (
            <mesh position={[0, -R * 0.2, R * 0.95]} scale={[1.6, 0.45, 0.5]} material={std(look.mustache, 0.9)}>
              <sphereGeometry args={[0.07, 16, 10]} />
            </mesh>
          )}
        </group>
      </group>
      {/* contact shadow */}
      <mesh position={[0, 0.005, 0]} rotation={[-Math.PI / 2, 0, 0]}>
        <circleGeometry args={[0.32, 24]} />
        <meshBasicMaterial color="#000" transparent opacity={0.22} depthWrite={false} />
      </mesh>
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
