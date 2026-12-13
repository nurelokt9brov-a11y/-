import React, { useMemo } from "react";
import * as THREE from "three";
import { toonMat, std, OUTLINE, INK } from "../medieval/toon";

// KAI - TopVerse story hero ("you" in second-person videos).
// Big pale round head with a calm half-lidded painted face and a RED HEADBAND (his signature, tails at the back),
// slim body: light grey tee, navy trousers, white sneakers with a red stripe. Cel shading + ink outlines.
// Pose fields follow the linelife skill: y, bend, side, twist, headX/Y/Z, lSh/rSh [x,y,z], lEl/rEl, lHip/rHip, lKn/rKn, blink, mouth, lookX/lookY.

type V3 = [number, number, number];

export type Pose = {
  y?: number; // vertical offset
  bend?: number; // torso pitch forward (rad)
  side?: number; // torso roll (rad)
  twist?: number; // torso yaw (rad)
  headX?: number; // nod (+ looks down)
  headY?: number; // turn
  headZ?: number; // tilt
  lSh?: V3; // shoulder euler (rad). x<0 swings the arm forward, z raises it sideways
  rSh?: V3;
  lEl?: number; // elbow bend (rad, >0)
  rEl?: number;
  lHip?: V3;
  rHip?: V3;
  lKn?: number; // knee bend (rad, >0)
  rKn?: number;
  blink?: number; // 0..1
  mouth?: number; // 0..1 open (talk)
  lookX?: number; // -1..1
  lookY?: number;
  eyes?: "calm" | "open" | "wide" | "closed" | "narrow";
  brows?: "calm" | "up" | "down" | "sad";
  smile?: number; // -1 frown .. 1 smile
};

export const mixPose = (a: Pose, b: Pose, k: number): Pose => {
  const out: Pose = { ...a };
  const keys = new Set([...Object.keys(a), ...Object.keys(b)]) as Set<keyof Pose>;
  for (const key of keys) {
    const va = a[key] as unknown, vb = b[key] as unknown;
    if (typeof va === "number" || typeof vb === "number") {
      (out as Record<string, unknown>)[key] = ((va as number) ?? 0) * (1 - k) + ((vb as number) ?? 0) * k;
    } else if (Array.isArray(va) || Array.isArray(vb)) {
      const A = (va as V3) ?? [0, 0, 0], B = (vb as V3) ?? [0, 0, 0];
      (out as Record<string, unknown>)[key] = [0, 1, 2].map((i) => A[i] * (1 - k) + B[i] * k);
    } else {
      (out as Record<string, unknown>)[key] = k < 0.5 ? va : vb;
    }
  }
  return out;
};

const SKIN = "#f3ede6";
const RED = "#d8262e";

// ---------------- painted face (equirect texture, front at u = 0.25) ----------------
const FW = 1024, FH = 512;
function drawFace(c: CanvasRenderingContext2D, p: Pose) {
  c.fillStyle = SKIN;
  c.fillRect(0, 0, FW, FH);
  const cx = FW * 0.25, cy = FH * 0.585;
  const lx = (p.lookX ?? 0) * 10, ly = (p.lookY ?? 0) * 7;
  const eyes = p.eyes ?? "calm";
  const blink = Math.max(p.blink ?? 0, eyes === "closed" ? 1 : 0);
  // faint cheek warmth
  c.fillStyle = "rgba(235,140,140,0.16)";
  for (const s of [-1, 1]) {
    c.beginPath();
    c.ellipse(cx + s * 86, cy + 40, 26, 12, 0, 0, Math.PI * 2);
    c.fill();
  }
  c.lineCap = "round";
  c.lineJoin = "round";
  for (const s of [-1, 1]) {
    const x = cx + s * 58, y = cy - 6;
    const rx = eyes === "wide" ? 17 : 15, ry = eyes === "wide" ? 21 : 18;
    // lid height: calm = half-lidded, narrow = more closed
    const lidOpen = { calm: 0.42, open: 0.85, wide: 1.15, closed: 0, narrow: 0.25 }[eyes] * (1 - blink);
    const lidY = y + ry - ry * 2 * lidOpen;
    if (lidOpen > 0.03) {
      c.save();
      c.beginPath();
      c.rect(x - 40, lidY, 80, 80);
      c.clip();
      c.fillStyle = INK;
      c.beginPath();
      c.ellipse(x + lx, y + ly, rx, ry, 0, 0, Math.PI * 2);
      c.fill();
      // small highlight
      c.fillStyle = "rgba(255,255,255,0.9)";
      c.beginPath();
      c.arc(x + lx - rx * 0.35, Math.max(y + ly - ry * 0.35, lidY + 6), rx * 0.22, 0, Math.PI * 2);
      c.fill();
      c.restore();
    }
    // upper lid line (slightly heavier, calm look)
    c.strokeStyle = INK;
    c.lineWidth = 7;
    c.beginPath();
    c.moveTo(x - rx * 1.45, lidY + 2 + (eyes === "calm" ? -s * 1 : 0));
    c.quadraticCurveTo(x, lidY - 3, x + rx * 1.45, lidY + 2);
    c.stroke();
    // brows: short and straight
    const brows = p.brows ?? "calm";
    c.lineWidth = 9;
    c.beginPath();
    const by = y - 40;
    if (brows === "up") {
      c.moveTo(x - 22, by - 6);
      c.quadraticCurveTo(x, by - 16, x + 22, by - 6);
    } else if (brows === "down") {
      c.moveTo(x + s * 22, by - 6);
      c.lineTo(x - s * 20, by + 6);
    } else if (brows === "sad") {
      c.moveTo(x + s * 22, by + 4);
      c.lineTo(x - s * 20, by - 8);
    } else {
      c.moveTo(x - 22, by);
      c.lineTo(x + 22, by - 2);
    }
    c.stroke();
  }
  // mouth: small line, opens as a dark oval when talking
  const m = p.mouth ?? 0, sm = p.smile ?? 0;
  const my = cy + 60;
  c.strokeStyle = INK;
  c.lineWidth = 6;
  if (m > 0.08) {
    c.fillStyle = "#5a1a22";
    c.beginPath();
    c.ellipse(cx, my + 2, 13 + m * 4, 5 + m * 15, 0, 0, Math.PI * 2);
    c.fill();
    c.stroke();
  } else {
    c.beginPath();
    c.moveTo(cx - 16, my - sm * 3);
    c.quadraticCurveTo(cx, my + sm * 8, cx + 16, my - sm * 3);
    c.stroke();
  }
}

const canvasTex = (w: number, h: number) => {
  const cv = document.createElement("canvas");
  cv.width = w;
  cv.height = h;
  const t = new THREE.CanvasTexture(cv);
  t.colorSpace = THREE.SRGBColorSpace;
  t.anisotropy = 8;
  return t;
};

// tee texture: light grey, neckline, soft fold lines, red pocket tag
const teeTex = (() => {
  let t: THREE.Texture | null = null;
  return () => {
    if (t) return t;
    const tx = canvasTex(512, 512);
    const c = (tx.image as HTMLCanvasElement).getContext("2d")!;
    c.fillStyle = "#8f9cb3";
    c.fillRect(0, 0, 512, 512);
    for (let i = 0; i < 5000; i++) {
      c.fillStyle = Math.random() > 0.5 ? "rgba(255,255,255,0.05)" : "rgba(0,0,0,0.05)";
      c.fillRect(Math.random() * 512, Math.random() * 512, 3, 1);
    }
    c.fillStyle = "rgba(0,0,0,0.25)";
    c.beginPath();
    c.ellipse(128, 0, 40, 24, 0, 0, Math.PI);
    c.fill();
    c.strokeStyle = "rgba(0,0,0,0.12)";
    c.lineWidth = 4;
    for (const x0 of [128, 384]) {
      for (const d of [-40, 0, 36]) {
        c.beginPath();
        c.moveTo(x0 + d * 0.5, 260);
        c.lineTo(x0 + d, 500);
        c.stroke();
      }
    }
    c.fillStyle = RED;
    c.fillRect(148, 150, 14, 22);
    c.fillStyle = "rgba(0,0,0,0.25)";
    c.fillRect(0, 486, 512, 26);
    t = tx;
    return t;
  };
})();

const Cap: React.FC<{ a: THREE.Vector3; b: THREE.Vector3; r: number; mat: THREE.Material; ow?: number }> = ({ a, b, r, mat, ow = 0.011 }) => {
  const d = b.clone().sub(a);
  const L = Math.max(d.length(), 1e-4);
  const mid = a.clone().add(b).multiplyScalar(0.5);
  const q = new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 1, 0), d.clone().normalize());
  return (
    <group position={mid} quaternion={q}>
      <mesh material={mat} castShadow>
        <capsuleGeometry args={[r, L, 4, 14]} />
      </mesh>
      <mesh material={OUTLINE}>
        <capsuleGeometry args={[r + ow, L, 4, 14]} />
      </mesh>
    </group>
  );
};

const torsoGeo = (() => {
  let g: THREE.LatheGeometry | null = null;
  return () => {
    if (!g) {
      const pts = [
        [0.0, 0.0], [0.135, 0.0], [0.15, 0.03], [0.152, 0.12], [0.158, 0.3], [0.17, 0.42], [0.165, 0.47], [0.12, 0.5], [0.05, 0.515], [0.0, 0.517],
      ].map(([r, y]) => new THREE.Vector2(r, y));
      g = new THREE.LatheGeometry(pts, 36);
    }
    return g;
  };
})();

// joint chain helper: rotate a down-vector by euler then return end point
const seg = (from: THREE.Vector3, e: THREE.Euler, len: number) => from.clone().add(new THREE.Vector3(0, -len, 0).applyEuler(e));

export const Kai: React.FC<{ pose?: Pose; p?: V3; rot?: number; s?: number; t?: number; shadow?: boolean; holdR?: React.ReactNode }> = ({ pose = {}, p = [0, 0, 0], rot = 0, s = 1, t = 0, shadow = true, holdR }) => {
  const faceKey = JSON.stringify([pose.blink, pose.mouth, pose.lookX, pose.lookY, pose.eyes, pose.brows, pose.smile].map((v) => (typeof v === "number" ? Math.round(v * 20) / 20 : v)));
  const faceTex = useMemo(() => canvasTex(FW, FH), []);
  useMemo(() => {
    drawFace((faceTex.image as HTMLCanvasElement).getContext("2d")!, pose);
    faceTex.needsUpdate = true;
  }, [faceKey]);
  const headMat = useMemo(() => toonMat({ map: faceTex }), [faceTex]);
  const tee = useMemo(() => toonMat({ map: teeTex() }), []);
  const skin = std(SKIN);
  const navy = std("#27304a");
  const red = std(RED);
  const white = std("#f2f2f0");
  const sole = std("#d9d6d0");

  const y0 = pose.y ?? 0;
  const hipY = 0.88 + y0;
  const R = 0.25; // head radius
  // legs
  const leg = (side: number, hip: V3 | undefined, kn: number | undefined) => {
    const h = new THREE.Vector3(side * 0.075, hipY + 0.04, 0);
    const e = new THREE.Euler(...(hip ?? [0, 0, side * 0.03]), "ZXY");
    const k = seg(h, e, 0.43);
    const e2 = new THREE.Euler(e.x + (kn ?? 0), e.y, e.z, "ZXY");
    const f = seg(k, e2, 0.42);
    return { h, k, f, footRot: e2.x - (kn ?? 0) * 0.0 };
  };
  const LL = leg(-1, pose.lHip, pose.lKn);
  const RL = leg(1, pose.rHip, pose.rKn);
  // arms (body space)
  const arm = (side: number, sh: V3 | undefined, el: number | undefined) => {
    const a = new THREE.Vector3(side * 0.165, 0.44, 0);
    const base: V3 = sh ?? [0, 0, side * 0.12];
    const e = new THREE.Euler(base[0], base[1], base[2], "ZXY");
    const elbow = seg(a, e, 0.29);
    const e2 = new THREE.Euler(base[0] - (el ?? 0.12), base[1], base[2] * 0.8, "ZXY");
    const hand = seg(elbow, e2, 0.27);
    const sleeve = seg(a, e, 0.13);
    return { a, elbow, hand, sleeve };
  };
  const AL = arm(-1, pose.lSh, pose.lEl);
  const AR = arm(1, pose.rSh, pose.rEl);
  const bodyTop = 0.515;
  const headY = bodyTop + 0.05 + R * 0.86;

  // headband tails sway
  const sway = Math.sin(t * 2.2) * 0.12;
  return (
    <group position={p} rotation={[0, rot, 0]} scale={s}>
      {/* legs: trousers + sneakers */}
      {[LL, RL].map((g, i) => (
        <React.Fragment key={i}>
          <Cap a={g.h} b={g.k} r={0.05} mat={navy} />
          <Cap a={g.k} b={g.f} r={0.045} mat={navy} />
          <group position={[g.f.x, g.f.y - 0.01, g.f.z + 0.045]}>
            <mesh scale={[0.06, 0.045, 0.115]} material={white} castShadow>
              <sphereGeometry args={[1, 18, 12]} />
            </mesh>
            <mesh scale={[0.06 + 0.011, 0.045 + 0.011, 0.115 + 0.011]} material={OUTLINE}>
              <sphereGeometry args={[1, 18, 12]} />
            </mesh>
            <mesh position={[0, -0.03, 0]} scale={[0.064, 0.016, 0.12]} material={sole}>
              <sphereGeometry args={[1, 18, 8]} />
            </mesh>
            <mesh position={[i === 0 ? -0.058 : 0.058, 0.0, 0.0]} rotation={[0.5, 0, 0]} scale={[0.004, 0.012, 0.05]} material={red}>
              <boxGeometry args={[1, 1, 1]} />
            </mesh>
          </group>
        </React.Fragment>
      ))}
      {/* upper body pivots at the hips */}
      <group position={[0, hipY, 0]} rotation={[pose.bend ?? 0, pose.twist ?? 0, pose.side ?? 0]}>
        <mesh geometry={torsoGeo()} material={tee} rotation={[0, -Math.PI / 2, 0]} castShadow />
        <mesh geometry={torsoGeo()} material={OUTLINE} scale={[1.08, 1.025, 1.08]} position={[0, -0.006, 0]} />
        {/* belt line */}
        <mesh position={[0, 0.02, 0]} rotation={[Math.PI / 2, 0, 0]} material={navy}>
          <torusGeometry args={[0.138, 0.022, 8, 36]} />
        </mesh>
        {[AL, AR].map((g, i) => (
          <React.Fragment key={i}>
            {/* short sleeve */}
            <Cap a={g.a} b={g.sleeve} r={0.052} mat={tee} />
            <Cap a={g.sleeve} b={g.elbow} r={0.036} mat={skin} />
            <Cap a={g.elbow} b={g.hand} r={0.033} mat={skin} />
            {/* mitten hand */}
            <group position={g.hand}>
              <mesh scale={[0.05, 0.06, 0.04]} material={skin} castShadow>
                <sphereGeometry args={[1, 16, 12]} />
              </mesh>
              <mesh scale={[0.061, 0.071, 0.051]} material={OUTLINE}>
                <sphereGeometry args={[1, 16, 12]} />
              </mesh>
              {i === 1 && holdR}
            </group>
          </React.Fragment>
        ))}
        {/* neck */}
        <mesh position={[0, bodyTop + 0.03, 0]} material={skin} castShadow>
          <cylinderGeometry args={[0.045, 0.05, 0.1, 14]} />
        </mesh>
        {/* head */}
        <group position={[0, headY, 0]} rotation={[pose.headX ?? 0, pose.headY ?? 0, pose.headZ ?? 0]}>
          <group scale={[1.1, 0.95, 1.0]}>
            <mesh material={headMat} castShadow>
              <sphereGeometry args={[R, 56, 36]} />
            </mesh>
            <mesh material={OUTLINE}>
              <sphereGeometry args={[R + 0.016, 48, 32]} />
            </mesh>
            {/* red headband */}
            <group position={[0, R * 0.42, 0]} rotation={[-0.08, 0, 0]}>
              <mesh material={red} castShadow>
                <cylinderGeometry args={[R * 0.925, R * 0.95, 0.07, 48, 1, true]} />
              </mesh>
              <mesh material={OUTLINE}>
                <cylinderGeometry args={[R * 0.925 + 0.014, R * 0.95 + 0.014, 0.085, 48, 1, true]} />
              </mesh>
              {/* knot + two tails at the back */}
              <mesh position={[0, 0, -R * 0.95]} scale={[0.05, 0.045, 0.03]} material={red}>
                <sphereGeometry args={[1, 14, 10]} />
              </mesh>
              {[-1, 1].map((sd) => (
                <group key={sd} position={[sd * 0.02, -0.01, -R * 0.97]} rotation={[0.55 + sway * sd * 0.5, sd * 0.35, sd * (0.25 + sway)]}>
                  <mesh position={[0, -0.09, -0.01]} material={red} castShadow>
                    <boxGeometry args={[0.055, 0.18, 0.012]} />
                  </mesh>
                  <mesh position={[0, -0.09, -0.01]} material={OUTLINE}>
                    <boxGeometry args={[0.07, 0.195, 0.022]} />
                  </mesh>
                </group>
              ))}
            </group>
            {/* ears */}
            {[-1, 1].map((sd) => (
              <mesh key={sd} position={[sd * R * 0.98, -R * 0.05, 0]} scale={[0.03, 0.055, 0.04]} material={skin}>
                <sphereGeometry args={[1, 12, 10]} />
              </mesh>
            ))}
          </group>
        </group>
      </group>
      {shadow && (
        <mesh position={[0, 0.004, 0]} rotation={[-Math.PI / 2, 0, 0]}>
          <circleGeometry args={[0.28, 28]} />
          <meshBasicMaterial color="#000" transparent opacity={0.3} depthWrite={false} />
        </mesh>
      )}
    </group>
  );
};
