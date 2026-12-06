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
export const tex = (w: number, h: number, draw: (c: CanvasRenderingContext2D) => void, repeat?: [number, number]) => {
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

export const useStar = () =>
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

export const RB: React.FC<{ p: [number, number, number]; s: [number, number, number]; r?: number; rot?: [number, number, number]; mat: THREE.Material }> = ({ p, s, r = 0.08, rot, mat }) => {
  const geo = useMemo(() => new RoundedBoxGeometry(s[0], s[1], s[2], 3, Math.min(r, s[0] / 2, s[1] / 2, s[2] / 2)), [s[0], s[1], s[2], r]);
  return <mesh position={p} rotation={rot} geometry={geo} material={mat} castShadow receiveShadow />;
};
export const CY: React.FC<{ p: [number, number, number]; r: number; r2?: number; h: number; rot?: [number, number, number]; mat: THREE.Material; seg?: number }> = ({ p, r, r2, h, rot, mat, seg = 24 }) => (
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
