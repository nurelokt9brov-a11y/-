import React, { useMemo } from "react";
import * as THREE from "three";
import { Pose, DEF } from "./Char2";

// Cel-shaded minimalist character with ink outlines.
const grad = (() => { const d = new Uint8Array([90, 170, 255]); const t = new THREE.DataTexture(d, 3, 1, THREE.RedFormat); t.minFilter = t.magFilter = THREE.NearestFilter; t.needsUpdate = true; return t; })();
const toon = (c: string, extra: Partial<THREE.MeshToonMaterialParameters> = {}) => new THREE.MeshToonMaterial({ color: c, gradientMap: grad, ...extra });
const INK = new THREE.MeshBasicMaterial({ color: "#15121c", side: THREE.BackSide });
const INKF = new THREE.MeshBasicMaterial({ color: "#15121c", side: THREE.DoubleSide });
const TEETH = new THREE.MeshBasicMaterial({ color: "#ffffff", side: THREE.DoubleSide });

const absTex = (() => {
  if (typeof document === "undefined") return null;
  const c = document.createElement("canvas"); c.width = 1024; c.height = 512; const x = c.getContext("2d")!;
  x.fillStyle = "#ffffff"; x.fillRect(0, 0, 1024, 512);
  const cx = 512, Y = (v: number) => 512 * (1 - v);
  x.strokeStyle = "#8d8aa6"; x.lineCap = "round"; x.lineWidth = 5;
  [-1, 1].forEach((s) => { x.beginPath(); x.moveTo(cx + s * 8, Y(0.71)); x.bezierCurveTo(cx + s * 50, Y(0.63), cx + s * 95, Y(0.65), cx + s * 118, Y(0.76)); x.stroke(); });
  x.lineWidth = 4; x.beginPath(); x.moveTo(cx, Y(0.66)); x.lineTo(cx, Y(0.24)); x.stroke();
  [0.55, 0.43].forEach((v) => [-1, 1].forEach((s) => { x.beginPath(); x.moveTo(cx + s * 6, Y(v)); x.quadraticCurveTo(cx + s * 24, Y(v - 0.015), cx + s * 40, Y(v + 0.01)); x.stroke(); }));
  [-1, 1].forEach((s) => { x.beginPath(); x.moveTo(cx + s * 88, Y(0.4)); x.quadraticCurveTo(cx + s * 62, Y(0.2), cx + s * 26, Y(0.06)); x.stroke(); });
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t;
})();

const O: React.FC<{ g: THREE.BufferGeometry; m: THREE.Material; p?: [number, number, number]; r?: [number, number, number]; s?: [number, number, number]; w?: number; ns?: boolean }> = ({ g, m, p, r, s, w = 0.018, ns }) => {
  // outline thickness roughly constant: scale hull by (1 + w / size)
  g.computeBoundingSphere(); const R = g.boundingSphere!.radius; const k = 1 + w / R;
  return (
    <group position={p} rotation={r} scale={s}>
      <mesh geometry={g} material={m} castShadow={!ns} receiveShadow />
      <mesh geometry={g} material={INK} scale={[k, k, k]} />
    </group>
  );
};

export type Look3 = { skin: string; pants: string; band?: string; shoes?: string; shirt?: string; shirtless?: boolean; hair?: "bob" | "buzz" | "spiky" | "none" | "grandpa"; hairColor?: string; sleeves?: boolean; glasses?: boolean; mustache?: string; browColor?: string; helmet?: "space" | "pilot"; coat?: string; fem?: boolean; clip?: string; skirt?: string };
export const HERO3: Look3 = { skin: "#eceaf4", pants: "#6f7282", band: "#c8323c", shirtless: true };
export const HERO3_SCHOOL: Look3 = { skin: "#eceaf4", pants: "#3b3f52", band: "#c8323c", shirt: "#8e96a8" };
export const MIRA3: Look3 = { skin: "#f3e6dc", pants: "#1f2030", shirt: "#2f6b4f", sleeves: true, hair: "bob", hairColor: "#16121c", shoes: "#e8e8ee", fem: true, clip: "#ffd23f", skirt: "#3a2f55" };
export const KID3: Look3 = { skin: "#eceaf4", pants: "#3d5a99", shirt: "#7d9be0", sleeves: true, shoes: "#eceaf4" };
export const GRANDPA3: Look3 = { skin: "#f0dccb", pants: "#6f7480", shirt: "#8a5a3a", sleeves: true, hair: "grandpa", hairColor: "#f4f4f4", glasses: true, mustache: "#f4f4f4", browColor: "#f4f4f4", shoes: "#5a3a2a" };
export const DOCTOR3: Look3 = { skin: "#c99a74", pants: "#3a4a6a", shirt: "#f4f6fa", sleeves: true, hair: "buzz", hairColor: "#222", glasses: true, shoes: "#222" };
export const MAN3: Look3 = { skin: "#e8bf9a", pants: "#2f4f7a", shirt: "#d98a2b", sleeves: true, hair: "buzz", hairColor: "#5a3a22", mustache: "#5a3a22", shoes: "#3a2a1a" };
export const ASTRO3: Look3 = { skin: "#eceaf4", pants: "#f2f2f4", shirt: "#f2f2f4", sleeves: true, shoes: "#d0d0d8", helmet: "space" };
export const PILOT3: Look3 = { skin: "#e8bf9a", pants: "#5b6b3a", shirt: "#5b6b3a", sleeves: true, shoes: "#2a2a2a", helmet: "pilot" };
export const DAX3: Look3 = { skin: "#c99a74", pants: "#b3202c", shirt: "#d62d3a", sleeves: true, hair: "buzz", hairColor: "#141014", shoes: "#f2f2f2" };

export const Char3: React.FC<{ pose: Pose; look: Look3; position?: [number, number, number]; rotationY?: number; scale?: number; t?: number; prop?: "phone" | "brush" }> = ({ pose, look, position = [0, 0, 0], rotationY = 0, scale = 1, t = 0, prop }) => {
  const G = useMemo(() => ({
    head: new THREE.SphereGeometry(0.42, 48, 40),
    neck: new THREE.CylinderGeometry(0.055, 0.065, 0.16, 16),
    torso: (() => { const pr: [number, number][] = [[0.0, -0.08], [0.15, -0.06], [0.145, 0.06], [0.155, 0.2], [0.19, 0.33], [0.22, 0.44], [0.225, 0.5], [0.2, 0.56], [0.12, 0.6], [0.0, 0.62]]; return new THREE.LatheGeometry(pr.map(([r, y]) => new THREE.Vector2(r, y)), 40); })(),
    shirt: new THREE.CapsuleGeometry(0.19, 0.3, 8, 20),
    limb: new THREE.CapsuleGeometry(0.055, 0.27, 6, 12),
    hand: new THREE.SphereGeometry(0.068, 16, 12),
    thumb: new THREE.CapsuleGeometry(0.022, 0.045, 4, 8),
    hips: new THREE.CapsuleGeometry(0.16, 0.1, 8, 16),
    pantLeg: new THREE.CapsuleGeometry(0.085, 0.32, 6, 14),
    shin: new THREE.CapsuleGeometry(0.075, 0.3, 6, 14),
    foot: new THREE.CapsuleGeometry(0.055, 0.13, 6, 12),
    eye: new THREE.CircleGeometry(0.05, 24),
    lid: new THREE.PlaneGeometry(0.15, 0.022),
    brow: new THREE.PlaneGeometry(0.12, 0.024),
    mouth: new THREE.RingGeometry(0.04, 0.055, 24, 1, Math.PI * 1.15, Math.PI * 0.7),
    mouthLine: new THREE.PlaneGeometry(0.12, 0.02),
    mouthO: new THREE.CircleGeometry(0.07, 32),
    teeth: new THREE.PlaneGeometry(0.1, 0.032),
    band: new THREE.CylinderGeometry(0.43, 0.43, 0.075, 48, 1, true),
    tail: new THREE.PlaneGeometry(0.07, 0.3, 1, 6),
    knot: new THREE.SphereGeometry(0.045, 12, 10),
    wrist: new THREE.CylinderGeometry(0.062, 0.062, 0.07, 16),
    hairCap: new THREE.SphereGeometry(0.445, 40, 30, 0, Math.PI * 2, 0, Math.PI * 0.5),
    bobCap: new THREE.SphereGeometry(0.46, 40, 30, Math.PI * 0.76, Math.PI * 1.48, 0, Math.PI * 0.7),
    fringe: new THREE.SphereGeometry(0.462, 32, 16, Math.PI * 0.14, Math.PI * 0.72, Math.PI * 0.08, Math.PI * 0.22),
    spike: new THREE.ConeGeometry(0.11, 0.3, 8),
    phone: new THREE.BoxGeometry(0.11, 0.2, 0.015),
    tuft: new THREE.SphereGeometry(0.16, 16, 12),
    lens: new THREE.TorusGeometry(0.085, 0.012, 8, 28),
    bridge: new THREE.BoxGeometry(0.07, 0.012, 0.012),
    stache: new THREE.CapsuleGeometry(0.035, 0.14, 4, 10),
    bubble: new THREE.SphereGeometry(0.56, 40, 30),
    ring: new THREE.TorusGeometry(0.3, 0.05, 10, 32),
    pilot: new THREE.SphereGeometry(0.47, 40, 30, 0, Math.PI * 2, 0, Math.PI * 0.55),
    visor: new THREE.SphereGeometry(0.49, 32, 16, Math.PI * 0.15, Math.PI * 0.7, Math.PI * 0.3, Math.PI * 0.18),
    mask: new THREE.CapsuleGeometry(0.09, 0.06, 6, 12),
    lash: new THREE.PlaneGeometry(0.05, 0.016),
    blush: new THREE.CircleGeometry(0.055, 20),
    longHair: new THREE.SphereGeometry(0.468, 40, 30, Math.PI * 0.82, Math.PI * 1.36, Math.PI * 0.4, Math.PI * 0.4),
    clip: new THREE.BoxGeometry(0.12, 0.04, 0.03),
    skirt: new THREE.CylinderGeometry(0.17, 0.27, 0.36, 28, 1, true),
    screen: new THREE.PlaneGeometry(0.095, 0.17),
  }), []);
  const M = useMemo(() => ({
    skin: toon(look.skin), pants: toon(look.pants), band: toon(look.band ?? "#c8323c", { side: THREE.DoubleSide }), shirt: toon(look.shirt ?? "#9aa0ad"),
    torso: toon(look.skin, absTex ? { map: absTex } : {}), shoes: toon(look.shoes ?? look.skin),
    hair: toon(look.hairColor ?? "#1d1820", { side: THREE.DoubleSide }), phone: toon("#22222a"), screen: new THREE.MeshBasicMaterial({ color: "#9fd0ff" }),
    stache: toon(look.mustache ?? "#eee"), blush: new THREE.MeshBasicMaterial({ color: "#f29aa6", transparent: true, opacity: 0.55, depthWrite: false }), clip: toon(look.clip ?? "#ffd23f"), skirt: toon(look.skirt ?? "#2a2440", { side: THREE.DoubleSide }), brow: new THREE.MeshBasicMaterial({ color: look.browColor ?? "#15121c", side: THREE.DoubleSide }),
    glass: new THREE.MeshPhysicalMaterial({ color: "#ddeeff", transparent: true, opacity: 0.18, roughness: 0, metalness: 0, clearcoat: 1, side: THREE.DoubleSide, depthWrite: false }),
    helm: toon(look.helmet === "pilot" ? "#5b6b3a" : "#f2f2f4"), visor: new THREE.MeshStandardMaterial({ color: "#1a2a3a", metalness: 0.9, roughness: 0.15 }),
  }), [look]);
  const P = { ...DEF, ...pose } as Required<Pose>;
  const s = P.strain;
  const Arm = ({ side }: { side: 1 | -1 }) => {
    const sh = side === 1 ? P.lSh : P.rSh, el = side === 1 ? P.lEl : P.rEl;
    return (
      <group position={[(look.fem ? 0.2 : 0.23) * side, look.fem ? 0.42 : 0.44, 0]} rotation={sh} scale={look.fem ? [0.88, 0.97, 0.88] : [1, 1, 1]}>
        <O g={G.limb} m={look.shirtless ? M.skin : M.shirt} p={[0, -0.18, 0]} s={[1.15, 1, 1.15]} />
        <group position={[0, -0.36, 0]} rotation={[-el, 0, 0]}>
          <O g={G.limb} m={look.sleeves ? M.shirt : M.skin} p={[0, -0.16, 0]} />
          {side === 1 && look.band && <O g={G.wrist} m={M.band} p={[0, -0.27, 0]} />}
          <group position={[0, -0.36, 0]}>
            <O g={G.hand} m={M.skin} s={[0.85, 1.1, 0.7]} />
            <O g={G.thumb} m={M.skin} p={[-0.055 * side, 0.01, 0.03]} r={[0, 0, 0.6 * side]} />
            {prop === "brush" && side === -1 && <group position={[0, -0.02, 0.05]} rotation={[1.3, 0, 0]}><mesh geometry={G.phone} material={M.screen} scale={[0.25, 1.1, 1]} /><mesh geometry={G.phone} material={TEETH} position={[0, 0.12, 0.012]} scale={[0.3, 0.18, 2]} /></group>}
            {prop === "phone" && side === -1 && <group position={[0, -0.05, 0.07]} rotation={[-0.3, 0, 0]}><mesh geometry={G.phone} material={M.phone} /><mesh geometry={G.screen} material={M.screen} position={[0, 0, -0.009]} rotation={[0, Math.PI, 0]} /></group>}
          </group>
        </group>
      </group>
    );
  };
  const Leg = ({ side }: { side: 1 | -1 }) => {
    const hip = side === 1 ? P.lHip : P.rHip, kn = side === 1 ? P.lKn : P.rKn;
    return (
      <group position={[0.09 * side, 0, 0]} rotation={hip}>
        <O g={G.pantLeg} m={M.pants} p={[0, -0.22, 0]} />
        <group position={[0, -0.44, 0]} rotation={[kn, 0, 0]}>
          <O g={G.pantLeg} m={M.pants} p={[0, -0.2, 0]} s={[0.95, 1, 0.95]} />
          <O g={G.foot} m={M.shoes} p={[0, -0.45, 0.07]} r={[Math.PI / 2, 0, 0]} />
        </group>
      </group>
    );
  };
  const lid = Math.max(0, Math.min(1, (look.fem ? 0.15 : 0.32) + P.blink * 0.7 + s * 0.15)); // default half-lidded calm look
  const wave = (i: number) => Math.sin(t * 0.25 + i) * 0.25;
  return (
    <group position={position} rotation={[0, rotationY, 0]} scale={scale}>
      <group position={[0, 0.93 + P.y, 0]}>
        <O g={G.hips} m={M.pants} r={[0, 0, Math.PI / 2]} s={[0.75, 1, 0.8]} />
        {look.skirt && <group rotation={[P.bend * 0.3, 0, 0]}><mesh geometry={G.skirt} material={M.skirt} position={[0, -0.1, 0]} castShadow /><mesh geometry={G.skirt} material={INK} position={[0, -0.1, 0]} scale={[1.05, 1.01, 1.05]} /></group>}
        <Leg side={1} /><Leg side={-1} />
        <group rotation={[P.bend, P.twist, P.side]}>
          {look.shirtless ? <O g={G.torso} m={M.torso} r={[0, Math.PI, 0]} s={[1, 1, 0.72]} /> : <O g={G.shirt} m={M.shirt} p={[0, 0.27, 0]} s={look.fem ? [0.9, 0.98, 0.7] : [1.05, 1, 0.75]} />}
          <Arm side={1} /><Arm side={-1} />
          <O g={G.neck} m={M.skin} p={[0, 0.66, 0]} s={look.fem ? [0.85, 1, 0.85] : [1, 1, 1]} />
          <group position={[0, 1.08, 0]} rotation={[P.headX, P.headY, P.headZ]}>
            <O g={G.head} m={M.skin} w={0.022} />
            {/* face: flat ink shapes on the sphere front */}
            {[1, -1].map((sd) => (
              <group key={sd} position={[0.13 * sd, 0.02, 0.398]} rotation={[0, 0.32 * sd, 0]}>
                <mesh geometry={G.eye} material={INKF} scale={[(look.fem ? 0.85 : 0.75) + P.lookX * 0.05, (look.fem ? 1.45 : 1.25) * (1 - lid * 0.55), 1]} position={[P.lookX * 0.015, P.lookY * 0.01 - lid * 0.02, 0]} />
                <mesh geometry={G.lid} material={INKF} position={[0, 0.06 - lid * 0.05, 0.002]} rotation={[0, 0, -sd * (0.05 + s * 0.3)]} />
                <mesh geometry={G.brow} material={look.browColor ? M.brow : INKF} position={[0, (look.fem ? 0.16 : 0.14) - s * 0.03, look.browColor ? 0.004 : 0.0]} scale={look.browColor ? [1.25, 2.2, 1] : look.fem ? [0.8, 0.55, 1] : [1, 1, 1]} rotation={[0, 0, look.fem ? sd * (-0.05 + s * 0.4) : sd * (0.15 + s * 0.45)]} />
                {look.glasses && <mesh geometry={G.lens} material={INKF} position={[0, 0.0, 0.03]} />}
                {look.fem && [0, 1].map((j) => <mesh key={j} geometry={G.lash} material={INKF} position={[sd * (0.045 + j * 0.018), 0.055 - lid * 0.05 + j * 0.012, 0.003]} rotation={[0, 0, sd * (0.5 + j * 0.45)]} />)}
                {look.fem && <mesh geometry={G.blush} material={M.blush} position={[sd * 0.03, -0.1, 0.004]} scale={[1.3, 0.8, 1]} />}
              </group>
            ))}
            <group position={[0, -0.425 * Math.sin(0.4), 0.425 * Math.cos(0.4)]} rotation={[0.4, 0, 0]}>
              {P.mouth >= 1.5 ? (
                <mesh geometry={G.mouthO} material={INKF} scale={[0.9, 0.75 + (P.mouth - 1.5) * 0.4, 1]} position={[0, 0, 0.002]} />
              ) : P.mouth < 0.5 ? (
                <mesh geometry={G.mouthLine} material={INKF} position={[0.015, 0, 0.002]} rotation={[0, 0, 0.06]} />
              ) : (
                <group>
                  <mesh geometry={G.mouthO} material={INKF} scale={[1.05, 0.48 + s * 0.12, 1]} position={[0, 0, 0.002]} />
                  <mesh geometry={G.teeth} material={TEETH} position={[0, 0.0, 0.004]} />
                  <mesh geometry={G.mouthLine} material={INKF} scale={[0.85, 0.5, 1]} position={[0, 0, 0.006]} />
                </group>
              )}
            </group>
            {look.glasses && <mesh geometry={G.bridge} material={INKF} position={[0, 0.03, 0.44]} />}
            {look.mustache && <group position={[0, -0.075, 0.405]} rotation={[0.2, 0, 0]}>{[1, -1].map((sd) => <O key={sd} g={G.stache} m={M.stache} p={[0.065 * sd, 0, 0]} r={[0, 0, sd * 1.25]} w={0.008} />)}</group>}
            {look.hair === "grandpa" && [1, -1].map((sd) => <O key={sd} g={G.tuft} m={M.hair} p={[0.36 * sd, 0.02, -0.12]} s={[0.7, 1.1, 1.3]} w={0.01} />)}
            {look.hair === "grandpa" && <O g={G.tuft} m={M.hair} p={[0, -0.02, -0.36]} s={[1.6, 0.9, 0.7]} w={0.01} />}
            {look.helmet === "space" && <>
              <mesh geometry={G.bubble} material={M.glass} />
              <O g={G.ring} m={M.helm} p={[0, -0.42, 0]} r={[Math.PI / 2, 0, 0]} />
            </>}
            {look.helmet === "pilot" && <>
              <O g={G.pilot} m={M.helm} r={[-0.25, 0, 0]} w={0.012} />
              <mesh geometry={G.visor} material={M.visor} rotation={[-0.25, 0, 0]} />
              <O g={G.mask} m={M.helm} p={[0, -0.2, 0.38]} r={[0, 0, Math.PI / 2]} w={0.01} />
            </>}
            {look.hair === "buzz" && <O g={G.hairCap} m={M.hair} r={[-0.5, 0, 0]} w={0.012} />}
            {look.hair === "bob" && <>
              <O g={G.bobCap} m={M.hair} w={0.012} ns />
              <O g={G.fringe} m={M.hair} w={0.008} ns />
              {look.fem && <O g={G.longHair} m={M.hair} s={[0.98, 1.22, 0.94]} p={[0, -0.08, -0.03]} w={0.008} ns />}
              {look.clip && <O g={G.clip} m={M.clip} p={[0.27, 0.3, 0.27]} r={[0, 0.8, 0.5]} w={0.006} />}
            </>}
            {look.hair === "spiky" && <>
              <O g={G.hairCap} m={M.hair} r={[-0.45, 0, 0]} w={0.012} />
              {[[0, 0.42, 0.05, -0.1, 0], [-0.18, 0.37, 0.05, 0, 0.5], [0.18, 0.37, 0.05, 0, -0.5], [-0.1, 0.38, -0.15, -0.5, 0.3], [0.1, 0.38, -0.15, -0.5, -0.3], [0, 0.3, -0.3, -1.1, 0]].map(([x, y, z, rx, rz], i) => <O key={i} g={G.spike} m={M.hair} p={[x, y, z]} r={[rx, 0, rz]} w={0.01} />)}
            </>}
            {look.band && <>
              <mesh geometry={G.band} material={M.band} position={[0, 0.13, 0]} rotation={[-0.12, 0, 0]} />
              <mesh geometry={G.band} material={INK} position={[0, 0.13, 0]} rotation={[-0.12, 0, 0]} scale={[1.02, 1.25, 1.02]} />
              <O g={G.knot} m={M.band} p={[0, 0.16, -0.425]} />
              {[0.18, -0.18].map((rz, i) => (
                <group key={i} position={[0.02 * (i ? -1 : 1), 0.12, -0.44]} rotation={[0.55 + wave(i) * 0.3, 0, rz + wave(i + 2) * 0.3]}>
                  <mesh geometry={G.tail} material={M.band} position={[0, -0.15, 0]} />
                </group>
              ))}
            </>}
          </group>
        </group>
      </group>
    </group>
  );
};
