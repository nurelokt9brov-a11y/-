import React, { useMemo } from "react";
import * as THREE from "three";
import { Box, Bulb, Cyl, Shaft, Dust, rand, shade, useSign, usePlanks } from "../rat/kit";
import type { CharSpec } from "../rat/characters";
import { RoundedBoxGeometry } from "three/examples/jsm/geometries/RoundedBoxGeometry.js";
import { usePbr, Sky, Model, GrassField } from "./assets";

// Sets and props for "The Ghost Army" (France 1944 / Rhine 1945).

// ---------- characters ----------
export const GI: CharSpec = { outfit: "#6b6a43", outfit2: "#5a573a", hat: "helmet", hatColor: "#5c6138", hair: "#4a3424", buttons: true };
export const GI2: CharSpec = { ...GI, skin: "#e9c9a6", outfit: "#716e47" };
export const GI3: CharSpec = { ...GI, skin: "#c99a73", outfit: "#666440" };
export const Artist: CharSpec = { outfit: "#716e47", outfit2: "#5a573a", hat: "none", hair: "#6b4426", buttons: true, apron: "#c9b48a" };
export const SoundMan: CharSpec = { outfit: "#6b6a43", outfit2: "#5a573a", hat: "none", hair: "#2b2018", headphones: true };
export const Cyclist1: CharSpec = { outfit: "#3d5a80", outfit2: "#2d3a4f", hat: "beret", hatColor: "#262a36", hair: "#3a2a1e", mustache: true, scarf: "#b0413e" };
export const Cyclist2: CharSpec = { outfit: "#c9a66b", outfit2: "#5a4632", hat: "cap", hatColor: "#6b5b45", skin: "#f6e6d2", hair: "#7a4a2a" };
export const Scout: CharSpec = { outfit: "#5f6668", outfit2: "#4b5153", hat: "fieldcap", hatColor: "#5f6668", buttons: true };

// ---------- textures ----------
const tex = (w: number, h: number, draw: (c: CanvasRenderingContext2D) => void, repeat?: [number, number]) => {
  const cv = document.createElement("canvas");
  cv.width = w;
  cv.height = h;
  draw(cv.getContext("2d")!);
  const t = new THREE.CanvasTexture(cv);
  t.colorSpace = THREE.SRGBColorSpace;
  t.anisotropy = 4;
  if (repeat) {
    t.wrapS = t.wrapT = THREE.RepeatWrapping;
    t.repeat.set(repeat[0], repeat[1]);
  }
  return t;
};

export const useGrass = (base = "#6f8a3a", repeat: [number, number] = [20, 20]) =>
  useMemo(
    () =>
      tex(
        256,
        256,
        (c) => {
          c.fillStyle = base;
          c.fillRect(0, 0, 256, 256);
          for (let i = 0; i < 1400; i++) {
            c.fillStyle = shade(base, rand(i) * 0.16 - 0.08);
            c.globalAlpha = 0.5;
            c.fillRect(rand(i * 3.3) * 256, rand(i * 7.1) * 256, 2 + rand(i) * 4, 6 + rand(i * 2) * 10);
          }
          c.globalAlpha = 1;
        },
        repeat,
      ),
    [base, repeat[0], repeat[1]],
  );

const useStar = () =>
  useMemo(
    () =>
      tex(256, 256, (c) => {
        c.clearRect(0, 0, 256, 256);
        c.strokeStyle = "#f2efe4";
        c.lineWidth = 14;
        c.beginPath();
        c.arc(128, 128, 104, 0, Math.PI * 2);
        c.stroke();
        c.fillStyle = "#f2efe4";
        c.beginPath();
        for (let i = 0; i < 10; i++) {
          const r = i % 2 ? 38 : 92;
          const a = -Math.PI / 2 + (i * Math.PI) / 5;
          c.lineTo(128 + Math.cos(a) * r, 128 + Math.sin(a) * r);
        }
        c.closePath();
        c.fill();
      }),
    [],
  );

// ---------- Sherman-style tank (real or inflatable) ----------
// Length along x (~5.2 units), height ~2.6. Painted-metal PBR (Poly Haven green_metal_rust).
// `rubber` = inflatable decoy (softer sheen, seams, valve); `sag` 0..1 deflates it; `wobble` jiggles it.
const useTrackTex = () =>
  useMemo(
    () =>
      tex(
        64,
        256,
        (c) => {
          c.fillStyle = "#2b2a26";
          c.fillRect(0, 0, 64, 256);
          for (let i = 0; i < 16; i++) {
            c.fillStyle = i % 2 ? "#3a3832" : "#33312c";
            c.fillRect(0, i * 16, 64, 13);
            c.fillStyle = "#4a4740";
            c.fillRect(6, i * 16 + 4, 52, 3);
          }
        },
        [1, 8],
      ),
    [],
  );

const RB: React.FC<{ p: [number, number, number]; s: [number, number, number]; r?: number; rot?: [number, number, number]; mat: THREE.Material }> = ({ p, s, r = 0.08, rot, mat }) => {
  const geo = useMemo(() => new RoundedBoxGeometry(s[0], s[1], s[2], 3, Math.min(r, s[0] / 2, s[1] / 2, s[2] / 2)), [s[0], s[1], s[2], r]);
  return <mesh position={p} rotation={rot} geometry={geo} material={mat} castShadow receiveShadow />;
};
const CY: React.FC<{ p: [number, number, number]; r: number; r2?: number; h: number; rot?: [number, number, number]; mat: THREE.Material; seg?: number }> = ({ p, r, r2, h, rot, mat, seg = 24 }) => (
  <mesh position={p} rotation={rot} material={mat} castShadow receiveShadow>
    <cylinderGeometry args={[r2 ?? r, r, h, seg]} />
  </mesh>
);

export const Tank: React.FC<{
  p: [number, number, number];
  rot?: number;
  scale?: number;
  rubber?: boolean;
  sag?: number;
  wobble?: number;
  t?: number;
  color?: string;
}> = ({ p, rot = 0, scale = 1, rubber = false, sag = 0, wobble = 0, t = 0, color = "#7d8457" }) => {
  const star = useStar();
  const pbr = usePbr("green_metal_rust", [2, 1]);
  const trackTex = useTrackTex();
  const mats = useMemo(() => {
    const body = new THREE.MeshStandardMaterial({
      color,
      roughness: rubber ? 0.45 : 0.8,
      metalness: rubber ? 0 : 0.35,
      ...(pbr ? { map: pbr.map, normalMap: pbr.normalMap, roughnessMap: rubber ? null : pbr.roughnessMap } : {}),
    });
    const dark = body.clone();
    dark.color = new THREE.Color(color).multiplyScalar(0.82);
    const steel = new THREE.MeshStandardMaterial({ color: "#3b3a35", roughness: 0.55, metalness: rubber ? 0 : 0.7 });
    const track = new THREE.MeshStandardMaterial({ map: trackTex, roughness: 0.9, metalness: rubber ? 0 : 0.4 });
    const rubberW = new THREE.MeshStandardMaterial({ color: "#1d1d1b", roughness: 0.85 });
    return { body, dark, steel, track, rubberW };
  }, [pbr, color, rubber, trackTex]);
  const wob = wobble * Math.sin(t * 14) * 0.04;
  const sy = (1 - sag * 0.78) * (1 + wob);
  const sxz = (1 + sag * 0.25) * (1 - wob * 0.5);
  const droop = sag * 0.5;
  const { body, dark, steel, track, rubberW } = mats;
  return (
    <group position={p} rotation={[0, rot, 0]} scale={[scale * sxz, scale * sy, scale * sxz]}>
      {/* running gear, both sides */}
      {[-1, 1].map((side) => (
        <group key={side} position={[0, 0, side * 1.02]}>
          <RB p={[0, 0.5, 0]} s={[4.9, 0.95, 0.5]} r={0.42} mat={track} />
          {[-1.55, -0.55, 0.45, 1.45].map((x) => (
            <group key={x}>
              <RB p={[x + 0.25, 0.62, side * 0.27]} s={[0.55, 0.42, 0.12]} r={0.05} mat={dark} />
              {[-0.18, 0.18].map((dx) => (
                <CY key={dx} p={[x + 0.25 + dx * 1.4, 0.36, side * 0.3]} r={0.24} h={0.12} rot={[Math.PI / 2, 0, 0]} mat={rubberW} />
              ))}
            </group>
          ))}
          {/* drive sprocket (front) + idler (rear) */}
          <CY p={[2.2, 0.72, side * 0.28]} r={0.34} h={0.14} rot={[Math.PI / 2, 0, 0]} mat={steel} seg={12} />
          <CY p={[-2.25, 0.62, side * 0.28]} r={0.3} h={0.14} rot={[Math.PI / 2, 0, 0]} mat={steel} />
          {[-0.9, 0.3, 1.4].map((x) => (
            <CY key={x} p={[x, 0.98, side * 0.28]} r={0.08} h={0.12} rot={[Math.PI / 2, 0, 0]} mat={steel} />
          ))}
        </group>
      ))}
      {/* hull */}
      <RB p={[-0.2, 1.12, 0]} s={[4.4, 0.5, 2.0]} r={0.06} mat={body} />
      <RB p={[-0.45, 1.6, 0]} s={[3.6, 0.56, 2.5]} r={0.12} mat={body} />
      {/* sloped glacis + transmission cover */}
      <RB p={[1.72, 1.42, 0]} s={[1.3, 0.22, 2.4]} r={0.1} rot={[0, 0, -0.62]} mat={body} />
      <CY p={[2.15, 1.0, 0]} r={0.42} h={2.1} rot={[Math.PI / 2, 0, 0]} mat={body} seg={20} />
      {/* driver hatches, headlight guards, tow hooks */}
      {[-0.45, 0.45].map((z) => (
        <CY key={z} p={[1.05, 1.92, z]} r={0.24} h={0.08} mat={dark} />
      ))}
      {[-0.95, 0.95].map((z) => (
        <RB key={z} p={[2.35, 1.48, z]} s={[0.14, 0.2, 0.2]} r={0.03} mat={steel} />
      ))}
      {/* engine deck grilles + tools */}
      <RB p={[-1.7, 1.9, 0]} s={[1.0, 0.04, 1.6]} r={0.01} mat={dark} />
      <RB p={[-1.1, 1.9, 1.05]} s={[1.4, 0.06, 0.12]} r={0.02} mat={steel} />
      {/* turret */}
      <group position={[-0.25, 1.88, 0]} rotation={[0, 0, droop * 0.4]}>
        <CY p={[0, 0.36, 0]} r={0.98} r2={0.86} h={0.72} mat={body} seg={32} />
        <mesh position={[0, 0.72, 0]} material={body} castShadow scale={[1, 0.28, 1]}>
          <sphereGeometry args={[0.86, 32, 12, 0, Math.PI * 2, 0, Math.PI / 2]} />
        </mesh>
        <CY p={[0.25, 0.92, 0.3]} r={0.26} h={0.1} mat={dark} />
        <CY p={[-0.3, 0.92, -0.3]} r={0.22} h={0.1} mat={dark} />
        {/* .50 cal on the hatch ring + antenna */}
        <CY p={[0.25, 1.1, 0.3]} r={0.025} h={0.4} mat={steel} />
        <CY p={[0.55, 1.28, 0.3]} r={0.03} h={0.75} rot={[0, 0, Math.PI / 2 - 0.15]} mat={steel} />
        <CY p={[-0.6, 1.7, -0.5]} r={0.012} h={2.0} rot={[0, 0, 0.18]} mat={steel} seg={6} />
        {/* mantlet + gun */}
        <group position={[0.95, 0.38, 0]} rotation={[0, 0, -droop * 0.9]}>
          <RB p={[0.06, 0, 0]} s={[0.36, 0.5, 0.9]} r={0.12} mat={dark} />
          <CY p={[1.25, 0, 0]} r={0.085} r2={0.075} h={2.2} rot={[0, 0, Math.PI / 2]} mat={dark} seg={16} />
          <CY p={[2.33, 0, 0]} r={0.11} h={0.22} rot={[0, 0, Math.PI / 2]} mat={dark} seg={16} />
        </group>
      </group>
      {/* white stars: hull sides + turret */}
      {[1.255, -1.255].map((z) => (
        <mesh key={z} position={[-0.5, 1.6, z]} rotation={[0, z > 0 ? 0 : Math.PI, 0]}>
          <planeGeometry args={[0.6, 0.6]} />
          <meshStandardMaterial map={star} transparent alphaTest={0.3} roughness={0.8} polygonOffset polygonOffsetFactor={-2} />
        </mesh>
      ))}
      {rubber && (
        <>
          <mesh position={[-0.45, 1.88, 1.25]}>
            <boxGeometry args={[3.5, 0.02, 0.02]} />
            <meshStandardMaterial color="#3d4128" />
          </mesh>
          <CY p={[-2.4, 1.3, 0.8]} r={0.05} h={0.16} rot={[0, 0, Math.PI / 2]} mat={steel} />
        </>
      )}
    </group>
  );
};

// ---------- bicycle (side view along x) ----------
export const Bike: React.FC<{ p: [number, number, number]; t: number; color?: string; flip?: boolean }> = ({ p, t, color = "#3b2f2a", flip }) => {
  const spin = -t * 7;
  return (
    <group position={p} scale={[flip ? -1 : 1, 1, 1]}>
      {[-0.52, 0.52].map((x) => (
        <group key={x} position={[x, 0.34, 0]} rotation={[0, 0, spin]}>
          <mesh castShadow>
            <torusGeometry args={[0.32, 0.025, 8, 32]} />
            <meshStandardMaterial color="#1b1b1b" roughness={0.6} />
          </mesh>
          {[0, 1, 2, 3].map((k) => (
            <mesh key={k} rotation={[0, 0, (k * Math.PI) / 4]}>
              <boxGeometry args={[0.62, 0.008, 0.008]} />
              <meshStandardMaterial color="#9aa0a6" metalness={0.6} roughness={0.3} />
            </mesh>
          ))}
        </group>
      ))}
      {/* frame */}
      <Cyl p={[-0.2, 0.55, 0]} r={0.02} h={0.62} rot={[0, 0, -1.0]} color={color} metal={0.4} rough={0.4} />
      <Cyl p={[0.18, 0.55, 0]} r={0.02} h={0.62} rot={[0, 0, 0.95]} color={color} metal={0.4} rough={0.4} />
      <Cyl p={[0, 0.78, 0]} r={0.02} h={0.6} rot={[0, 0, Math.PI / 2]} color={color} metal={0.4} rough={0.4} />
      <Cyl p={[0.45, 0.62, 0]} r={0.02} h={0.6} rot={[0, 0, 0.3]} color={color} metal={0.4} rough={0.4} />
      <Box p={[-0.3, 0.86, 0]} s={[0.22, 0.05, 0.1]} color="#2a1d14" />
      <Cyl p={[0.5, 0.95, 0]} r={0.018} h={0.45} rot={[Math.PI / 2, 0, 0]} color="#888" metal={0.7} rough={0.3} />
      {/* basket with baguettes */}
      <Box p={[0.68, 0.82, 0]} s={[0.25, 0.16, 0.3]} color="#a0703f" />
      <Cyl p={[0.7, 0.98, 0.04]} r={0.03} h={0.4} rot={[0.3, 0, 0.5]} color="#d9a55a" />
    </group>
  );
};

// ---------- sound truck with horn speakers ----------
export const SoundTruck: React.FC<{ p: [number, number, number]; rot?: number }> = ({ p, rot = 0 }) => (
  <group position={p} rotation={[0, rot, 0]}>
    {[-1.1, 1.0].map((x) =>
      [-0.75, 0.75].map((z) => <Cyl key={`${x}${z}`} p={[x, 0.4, z]} r={0.4} h={0.25} rot={[Math.PI / 2, 0, 0]} color="#1f1f1a" />),
    )}
    <Box p={[1.15, 1.0, 0]} s={[1.0, 1.0, 1.5]} color="#5b6236" rough={0.7} />
    <Box p={[1.35, 1.25, 0]} s={[0.62, 0.4, 1.4]} color="#9fc0d8" rough={0.1} metal={0.2} />
    <Box p={[-0.5, 0.95, 0]} s={[2.4, 0.9, 1.6]} color="#555b31" rough={0.75} />
    {/* speaker stack */}
    {[-0.5, 0.5].map((z) => (
      <group key={z} position={[-0.6, 1.75, z]} rotation={[0, 0, Math.PI / 2]}>
        <mesh castShadow>
          <cylinderGeometry args={[0.38, 0.1, 0.9, 24, 1, true]} />
          <meshStandardMaterial color="#3a3a35" side={THREE.DoubleSide} roughness={0.5} metalness={0.3} />
        </mesh>
      </group>
    ))}
    <Box p={[-0.15, 1.5, 0]} s={[0.4, 0.3, 1.4]} color="#2c2c28" />
  </group>
);

// expanding sound-wave rings (additive)
export const SoundWaves: React.FC<{ p: [number, number, number]; t: number; color?: string; rot?: number }> = ({ p, t, color = "#ffd79a", rot = 0 }) => (
  <group position={p} rotation={[0, rot, 0]}>
    {[0, 1, 2, 3].map((k) => {
      const ph = (t * 0.9 + k / 4) % 1;
      return (
        <mesh key={k} rotation={[0, Math.PI / 2, 0]} position={[-ph * 3, 0, 0]} scale={0.3 + ph * 2.2}>
          <torusGeometry args={[0.5, 0.025, 6, 48]} />
          <meshBasicMaterial color={new THREE.Color(color).multiplyScalar(2)} transparent opacity={(1 - ph) * 0.6} toneMapped={false} blending={THREE.AdditiveBlending} depthWrite={false} />
        </mesh>
      );
    })}
  </group>
);

// ---------- army tent ----------
export const Tent: React.FC<{ p: [number, number, number]; rot?: number; s?: number; color?: string }> = ({ p, rot = 0, s = 1, color = "#6e6a45" }) => (
  <group position={p} rotation={[0, rot, 0]} scale={s}>
    <mesh position={[0, 0.9, 0]} rotation={[0, Math.PI / 4, 0]} castShadow receiveShadow>
      <coneGeometry args={[1.6, 1.8, 4]} />
      <meshStandardMaterial color={color} roughness={0.95} />
    </mesh>
    <mesh position={[0, 0.5, 1.12]} rotation={[0, 0, 0]}>
      <planeGeometry args={[0.6, 0.9]} />
      <meshStandardMaterial color="#1d1a14" />
    </mesh>
  </group>
);

// ---------- countryside (Normandy-ish) ----------
export const Tree: React.FC<{ p: [number, number, number]; s?: number; poplar?: boolean; seed?: number }> = ({ p, s = 1, poplar, seed = 1 }) => (
  <group position={p} scale={s}>
    <Cyl p={[0, 0.8, 0]} r={0.12} r2={0.08} h={1.6} color="#4a3626" />
    {poplar ? (
      <mesh position={[0, 3.0, 0]} castShadow>
        <sphereGeometry args={[0.75, 14, 12]} />
        <meshStandardMaterial color={shade("#4d6b2a", rand(seed) * 0.1 - 0.05)} roughness={0.95} />
      </mesh>
    ) : (
      [0, 1, 2].map((k) => (
        <mesh key={k} position={[(rand(seed + k) - 0.5) * 0.8, 2.0 + k * 0.35, (rand(seed * 2 + k) - 0.5) * 0.6]} castShadow>
          <sphereGeometry args={[0.85 - k * 0.15, 14, 12]} />
          <meshStandardMaterial color={shade("#55732e", rand(seed + k * 3) * 0.12 - 0.06)} roughness={0.95} />
        </mesh>
      ))
    )}
  </group>
);

export const Countryside: React.FC<{ frame: number; camp?: boolean; evening?: boolean; sign?: boolean }> = ({ frame, camp = true, evening = false, sign = false }) => {
  const grass = useGrass();
  const road = useGrass("#a08a62", [2, 30]);
  const signTex = useSign(["PARIS", "112 km"], { bg: "#f2ead6", fg: "#24324f", border: "#24324f", w: 512, h: 256 });
  const sun = evening ? "#ffb070" : "#ffe6bf";
  return (
    <group>
      <hemisphereLight args={[evening ? "#9a9ad0" : "#bcd6ff", "#5a6a30", evening ? 0.6 : 0.85]} />
      <directionalLight
        position={[-9, 8, 5]}
        intensity={evening ? 2.6 : 3.0}
        color={sun}
        castShadow
        shadow-mapSize={[2048, 2048]}
        shadow-camera-left={-14}
        shadow-camera-right={14}
        shadow-camera-top={14}
        shadow-camera-bottom={-14}
        shadow-bias={-0.0006}
      />
      {/* ground */}
      <mesh rotation={[-Math.PI / 2, 0, 0]} receiveShadow>
        <planeGeometry args={[160, 160]} />
        <meshStandardMaterial map={grass} roughness={1} />
      </mesh>
      {/* dirt road running along x in front */}
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, 0.006, 3]} receiveShadow>
        <planeGeometry args={[80, 2.6]} />
        <meshStandardMaterial map={road} roughness={1} />
      </mesh>
      {/* hedgerow far behind the camp */}
      {Array.from({ length: 26 }).map((_, i) => (
        <mesh key={i} position={[-26 + i * 2.1, 0.45, -11.5 + rand(i) * 0.3]} castShadow receiveShadow>
          <sphereGeometry args={[0.9 + rand(i * 2) * 0.3, 12, 10]} />
          <meshStandardMaterial color={shade("#4c6a28", rand(i * 5) * 0.1 - 0.05)} roughness={1} />
        </mesh>
      ))}
      {/* trees + poplars in the distance */}
      {Array.from({ length: 14 }).map((_, i) => (
        <Tree key={i} p={[-30 + i * 4.6 + rand(i) * 2, 0, -14 - rand(i * 3) * 8]} s={1 + rand(i * 7) * 0.6} poplar={i % 3 === 0} seed={i} />
      ))}
      <Tree p={[-6.5, 0, -3.5]} s={1.25} seed={40} />
      <Tree p={[7.5, 0, -5]} s={1.1} seed={41} />
      {/* farmhouse */}
      <group position={[9, 0, -11]} rotation={[0, -0.4, 0]}>
        <Box p={[0, 1.4, 0]} s={[5, 2.8, 3.2]} color="#d9ccb0" rough={0.95} />
        <mesh position={[0, 3.4, 0]} rotation={[0, 0, 0]} castShadow>
          <cylinderGeometry args={[0.01, 2.0, 1.4, 4, 1, false, Math.PI / 4]} />
          <meshStandardMaterial color="#8a3a2a" roughness={0.9} />
        </mesh>
        <Box p={[0, 3.3, 0]} s={[5.2, 0.1, 3.4]} color="#7a3426" />
        {[-1.4, 0, 1.4].map((x) => (
          <Box key={x} p={[x, 1.7, 1.62]} s={[0.6, 0.8, 0.05]} color="#3f5b6e" />
        ))}
      </group>
      {/* distant hills */}
      {[-40, -12, 18, 46].map((x, i) => (
        <mesh key={x} position={[x, -6, -60]} scale={[22, 12, 8]}>
          <sphereGeometry args={[1, 24, 16]} />
          <meshStandardMaterial color={shade(evening ? "#6f7d6a" : "#7f9a6e", i * 0.02)} roughness={1} />
        </mesh>
      ))}
      {/* sky backdrop */}
      <mesh position={[0, 20, -90]}>
        <planeGeometry args={[260, 70]} />
        <meshBasicMaterial color={new THREE.Color(evening ? "#f2a578" : "#a8cdf0")} toneMapped={false} />
      </mesh>
      {/* sun disc */}
      <mesh position={[-40, evening ? 9 : 30, -88]}>
        <circleGeometry args={[4, 32]} />
        <meshBasicMaterial color={new THREE.Color(sun).multiplyScalar(4)} toneMapped={false} />
      </mesh>
      {camp && (
        <>
          <Tent p={[-4.5, 0, -6]} rot={0.2} />
          <Tent p={[-1.2, 0, -8.5]} rot={-0.1} s={0.9} />
          <Tent p={[3.5, 0, -7.5]} rot={0.3} />
          {/* camo net poles */}
          <Cyl p={[5.5, 1.3, -3.8]} r={0.05} h={2.6} color="#4a3626" />
        </>
      )}
      {sign && (
        <group position={[-1.0, 0, 4.6]}>
          <Cyl p={[0, 0.9, 0]} r={0.05} h={1.8} color="#5a4030" />
          <mesh position={[0.35, 1.6, 0.06]} rotation={[0, 0.3, 0]}>
            <planeGeometry args={[0.9, 0.45]} />
            <meshStandardMaterial map={signTex} roughness={0.9} side={THREE.DoubleSide} />
          </mesh>
        </group>
      )}
      <Dust center={[0, 1.6, 1]} spread={[8, 3, 4]} frame={frame} n={40} color="#fff6dd" />
    </group>
  );
};

// ---------- workshop tent interior (artists, sound engineers) ----------
export const Workshop: React.FC<{ frame: number }> = ({ frame }) => {
  const floor = usePlanks("#6b4e32", [3, 3]);
  const banner = useSign(["GHOST", "ARMY"], { bg: "#efe6cf", fg: "#2b3a24", border: "#2b3a24", w: 512, h: 384 });
  const canvasArt = useSign(["★"], { bg: "#f4efe2", fg: "#5b6236", w: 256, h: 256 });
  return (
    <group>
      <hemisphereLight args={["#c9b48a", "#3a2a1a", 0.45]} />
      <mesh rotation={[-Math.PI / 2, 0, 0]} receiveShadow>
        <planeGeometry args={[14, 14]} />
        <meshStandardMaterial map={floor} roughness={0.85} />
      </mesh>
      {/* canvas tent walls */}
      <mesh position={[0, 2.4, -3]} receiveShadow>
        <planeGeometry args={[12, 4.8]} />
        <meshStandardMaterial color="#8a8158" roughness={1} side={THREE.DoubleSide} />
      </mesh>
      {[-5, 5].map((x) => (
        <mesh key={x} position={[x, 2.4, 0]} rotation={[0, Math.PI / 2, 0]} receiveShadow>
          <planeGeometry args={[8, 4.8]} />
          <meshStandardMaterial color="#7d7550" roughness={1} side={THREE.DoubleSide} />
        </mesh>
      ))}
      {/* tent ridge */}
      <Cyl p={[0, 4.2, 0]} r={0.06} h={10} rot={[0, 0, Math.PI / 2]} color="#4a3626" />
      <Cyl p={[0, 2.1, -2.6]} r={0.07} h={4.2} color="#4a3626" />
      {/* banner */}
      <mesh position={[0, 3.0, -2.9]}>
        <planeGeometry args={[2.2, 1.65]} />
        <meshStandardMaterial map={banner} roughness={0.9} />
      </mesh>
      {/* hanging work lamps */}
      <Bulb p={[-1.6, 3.4, -0.6]} color="#ffb860" intensity={8} distance={9} size={0.07} shadow />
      <Bulb p={[1.8, 3.4, -0.4]} color="#ffb860" intensity={7} distance={9} size={0.07} />
      <Shaft p={[-1.6, 1.9, -0.6]} top={0.08} bottom={1.3} len={3} color="#ffd59a" opacity={0.07} />
      <Dust center={[-1, 2, -0.5]} spread={[3, 3, 2]} frame={frame} n={50} />
      {/* easel with painting */}
      <group position={[-1.9, 0, -0.9]} rotation={[0, 0.35, 0]}>
        <Cyl p={[-0.35, 0.8, 0]} r={0.025} h={1.6} rot={[0, 0, 0.12]} color="#7a5230" />
        <Cyl p={[0.35, 0.8, 0]} r={0.025} h={1.6} rot={[0, 0, -0.12]} color="#7a5230" />
        <mesh position={[0, 1.25, 0.04]} castShadow>
          <planeGeometry args={[0.8, 0.8]} />
          <meshStandardMaterial map={canvasArt} roughness={0.9} />
        </mesh>
      </group>
      {/* half-inflated tank in the back */}
      <Tank p={[2.3, 0, -1.9]} rot={-0.2} scale={0.55} rubber sag={0.45} />
      {/* workbench with paint cans, reel-to-reel */}
      <Box p={[1.6, 0.75, 0.3]} s={[1.6, 0.07, 0.7]} color="#5a3820" />
      <Box p={[1.0, 0.37, 0.3]} s={[0.07, 0.74, 0.6]} color="#4a2e1a" />
      <Box p={[2.2, 0.37, 0.3]} s={[0.07, 0.74, 0.6]} color="#4a2e1a" />
      {[0, 1, 2].map((i) => (
        <Cyl key={i} p={[1.2 + i * 0.18, 0.86, 0.45]} r={0.07} h={0.16} color={["#5b6236", "#c9b48a", "#3e4a2a"][i]} metal={0.3} rough={0.5} />
      ))}
      <Box p={[1.95, 0.92, 0.25]} s={[0.42, 0.28, 0.3]} color="#3a3530" rough={0.5} />
      {[1.84, 2.06].map((x) => (
        <Cyl key={x} p={[x, 1.08, 0.25]} r={0.09} h={0.02} rot={[Math.PI / 2, 0, 0]} color="#1b1b1b" />
      ))}
    </group>
  );
};

// ---------- Rhine at night ----------
export const River: React.FC<{ frame: number; flares?: boolean }> = ({ frame, flares = true }) => {
  const t = frame / 30;
  const grass = useGrass("#2f3b24", [20, 20]);
  const water = useMemo(() => {
    const m = new THREE.MeshStandardMaterial({ color: "#16263d", roughness: 0.18, metalness: 0.6 });
    return m;
  }, []);
  return (
    <group>
      <hemisphereLight args={["#3c5590", "#121a12", 0.45]} />
      <directionalLight position={[6, 9, -10]} intensity={1.1} color="#8fa9ff" castShadow shadow-mapSize={[2048, 2048]} shadow-camera-left={-12} shadow-camera-right={12} shadow-camera-top={12} shadow-camera-bottom={-12} />
      {/* near bank */}
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, 0, 6]} receiveShadow>
        <planeGeometry args={[80, 16]} />
        <meshStandardMaterial map={grass} roughness={1} />
      </mesh>
      {/* water */}
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, -0.15, -8]} material={water} receiveShadow>
        <planeGeometry args={[80, 28, 1, 1]} />
      </mesh>
      {/* moon reflection streak */}
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[3, -0.12, -10]}>
        <planeGeometry args={[0.6 + Math.sin(t * 3) * 0.05, 16]} />
        <meshBasicMaterial color={new THREE.Color("#9fb8ff").multiplyScalar(0.9)} transparent opacity={0.35} toneMapped={false} />
      </mesh>
      {/* far bank */}
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, 0.2, -30]}>
        <planeGeometry args={[100, 16]} />
        <meshStandardMaterial color="#1c2418" roughness={1} />
      </mesh>
      {Array.from({ length: 16 }).map((_, i) => (
        <mesh key={i} position={[-30 + i * 4 + rand(i) * 2, 1.2, -26 - rand(i * 3) * 4]}>
          <sphereGeometry args={[1.4 + rand(i) * 0.8, 12, 10]} />
          <meshStandardMaterial color="#141b12" roughness={1} />
        </mesh>
      ))}
      {/* moon + sky */}
      <mesh position={[3, 14, -60]}>
        <circleGeometry args={[2.2, 32]} />
        <meshBasicMaterial color={new THREE.Color("#dfe8ff").multiplyScalar(3)} toneMapped={false} />
      </mesh>
      <mesh position={[0, 15, -70]}>
        <planeGeometry args={[200, 60]} />
        <meshBasicMaterial color="#121c36" toneMapped={false} />
      </mesh>
      {/* flares drifting down */}
      {flares &&
        [-6, 1.5, 8].map((x, i) => {
          const ph = (t * 0.12 + i * 0.33) % 1;
          return <Bulb key={i} p={[x, 9 - ph * 5, -16 - i * 2]} color="#ffcf7a" intensity={14 * (1 - ph * 0.5)} distance={30} size={0.12} glow={9} />;
        })}
      {/* searchlight beams */}
      <Shaft p={[-8, 5, -22]} rot={[0.2, 0, -0.5 + Math.sin(t * 0.5) * 0.15]} top={0.1} bottom={1.6} len={14} color="#cfe0ff" opacity={0.08} />
      <Shaft p={[9, 5, -22]} rot={[0.2, 0, 0.5 + Math.sin(t * 0.4 + 1) * 0.15]} top={0.1} bottom={1.6} len={14} color="#cfe0ff" opacity={0.08} />
    </group>
  );
};

// ---------- photoreal field (HDRI sky + PBR ground + Poly Haven vegetation) ----------
const useEdgeFade = () =>
  useMemo(
    () =>
      tex(256, 256, (c) => {
        const g = c.createRadialGradient(128, 128, 0, 128, 128, 128);
        g.addColorStop(0, "#fff");
        g.addColorStop(0.55, "#fff");
        g.addColorStop(1, "#000");
        c.fillStyle = g;
        c.fillRect(0, 0, 256, 256);
      }),
    [],
  );

export const RealField: React.FC<{
  frame: number;
  hdri?: string;
  sun?: [number, number, number];
  sunColor?: string;
  sunI?: number;
  env?: number;
  road?: boolean;
  grassN?: number;
  trees?: boolean;
  focus?: [number, number]; // x,z centre for the grass scatter
  rot?: number;
}> = ({ frame, hdri = "spaichingen_hill", sun = [-12, 14, 8], sunColor = "#fff1d8", sunI = 3.2, env = 1, road = true, grassN = 900, trees = true, focus = [0, 0], rot = 0 }) => {
  const ground = usePbr("leafy_grass", [36, 36]);
  const mud = usePbr("muddy_tracks", [16, 1]);
  const fade = useEdgeFade();
  const R = 55;
  return (
    <group>
      <Sky id={hdri} intensity={env} rotation={rot} />
      <directionalLight
        position={sun}
        intensity={sunI}
        color={sunColor}
        castShadow
        shadow-mapSize={[4096, 4096]}
        shadow-camera-left={-16}
        shadow-camera-right={16}
        shadow-camera-top={16}
        shadow-camera-bottom={-16}
        shadow-camera-far={80}
        shadow-bias={-0.0004}
        shadow-normalBias={0.02}
      />
      {ground && (
        <mesh rotation={[-Math.PI / 2, 0, 0]} receiveShadow>
          <circleGeometry args={[R, 64]} />
          <meshStandardMaterial {...ground} color="#9fc27a" alphaMap={fade} transparent roughness={1} />
        </mesh>
      )}
      {road && mud && (
        <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, 0.01, 3]} receiveShadow>
          <planeGeometry args={[90, 3.2]} />
          <meshStandardMaterial {...mud} color="#a89a86" roughness={1} />
        </mesh>
      )}
      <GrassField x={[focus[0] - 9, focus[0] + 9]} z={[focus[1] - 9, focus[1] + 7]} n={grassN} seed={3} s={1.5} avoid={road ? (_x, z) => Math.abs(z - 3) < 1.9 : undefined} />
      {trees && (
        <>
          <Model id="island_tree_01" p={[-11, 0, -16]} s={1.0} r={0.4} />
          <Model id="tree_small_02" p={[10, 0, -13]} s={1.1} r={1.3} />
          <Model id="shrub_02" p={[-5.5, 0, -6.5]} s={1.6} />
          <Model id="shrub_02" p={[6.5, 0, -7.5]} s={1.9} r={2} />
          <Model id="shrub_01" p={[-8, 0, -2]} s={1.3} r={0.7} />
          <Model id="rock_moss_set_01" p={[5.5, 0, -4]} s={1.0} />
        </>
      )}
      <Dust center={[0, 1.6, 1]} spread={[8, 3, 4]} frame={frame} n={30} color="#fff6dd" />
    </group>
  );
};
