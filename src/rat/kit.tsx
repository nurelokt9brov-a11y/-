import React, { useMemo } from "react";
import * as THREE from "three";
import { useThree } from "@react-three/fiber";
import { Easing, interpolate } from "remotion";

// ---------- deterministic random ----------
export const rand = (seed: number) => {
  const x = Math.sin(seed * 127.1 + 311.7) * 43758.5453;
  return x - Math.floor(x);
};

// ---------- canvas textures ----------
const canvasTex = (w: number, h: number, draw: (c: CanvasRenderingContext2D) => void, repeat?: [number, number]) => {
  const cv = document.createElement("canvas");
  cv.width = w;
  cv.height = h;
  const c = cv.getContext("2d")!;
  draw(c);
  const t = new THREE.CanvasTexture(cv);
  t.colorSpace = THREE.SRGBColorSpace;
  t.anisotropy = 4;
  if (repeat) {
    t.wrapS = t.wrapT = THREE.RepeatWrapping;
    t.repeat.set(repeat[0], repeat[1]);
  }
  return t;
};

export const useBrick = (base: string, mortar: string, repeat: [number, number], seed = 1) =>
  useMemo(
    () =>
      canvasTex(
        256,
        256,
        (c) => {
          c.fillStyle = mortar;
          c.fillRect(0, 0, 256, 256);
          const bw = 64, bh = 28;
          for (let r = 0; r < 256 / bh + 1; r++) {
            for (let k = -1; k < 5; k++) {
              const x = k * bw + (r % 2 ? bw / 2 : 0);
              const v = rand(seed + r * 13 + k) * 0.18 - 0.09;
              c.fillStyle = shade(base, v);
              c.fillRect(x + 3, r * bh + 3, bw - 6, bh - 6);
            }
          }
        },
        repeat,
      ),
    [base, mortar, repeat[0], repeat[1], seed],
  );

export const usePlaster = (base: string, repeat: [number, number], seed = 2) =>
  useMemo(
    () =>
      canvasTex(
        256,
        256,
        (c) => {
          c.fillStyle = base;
          c.fillRect(0, 0, 256, 256);
          for (let i = 0; i < 900; i++) {
            const v = rand(seed + i) * 0.16 - 0.08;
            c.fillStyle = shade(base, v);
            c.globalAlpha = 0.35;
            const s = 4 + rand(seed * 3 + i) * 22;
            c.fillRect(rand(seed * 7 + i) * 256, rand(seed * 11 + i) * 256, s, s);
          }
          c.globalAlpha = 1;
        },
        repeat,
      ),
    [base, repeat[0], repeat[1], seed],
  );

export const usePlanks = (base: string, repeat: [number, number], seed = 3) =>
  useMemo(
    () =>
      canvasTex(
        256,
        256,
        (c) => {
          for (let i = 0; i < 8; i++) {
            c.fillStyle = shade(base, rand(seed + i) * 0.2 - 0.1);
            c.fillRect(0, i * 32, 256, 32);
            c.fillStyle = "rgba(0,0,0,0.35)";
            c.fillRect(0, i * 32, 256, 2);
            for (let k = 0; k < 6; k++) {
              c.fillStyle = "rgba(0,0,0,0.08)";
              c.fillRect(rand(seed + i * 9 + k) * 256, i * 32 + 6 + k * 4, 60 + rand(k + i) * 80, 1.5);
            }
          }
        },
        repeat,
      ),
    [base, repeat[0], repeat[1], seed],
  );

export const useTiles = (a: string, b: string, repeat: [number, number]) =>
  useMemo(
    () =>
      canvasTex(
        128,
        128,
        (c) => {
          c.fillStyle = a;
          c.fillRect(0, 0, 128, 128);
          c.fillStyle = b;
          c.fillRect(0, 0, 64, 64);
          c.fillRect(64, 64, 64, 64);
          c.strokeStyle = "rgba(0,0,0,0.15)";
          c.lineWidth = 2;
          c.strokeRect(0, 0, 64, 64);
          c.strokeRect(64, 64, 64, 64);
        },
        repeat,
      ),
    [a, b, repeat[0], repeat[1]],
  );

// Text sign: draws text in a rounded panel, returns texture and aspect
export const useSign = (lines: string[], opts: { bg: string; fg: string; border?: string; font?: string; w?: number; h?: number }) =>
  useMemo(() => {
    const w = opts.w ?? 512, h = opts.h ?? 256;
    return canvasTex(w, h, (c) => {
      c.fillStyle = opts.bg;
      c.fillRect(0, 0, w, h);
      if (opts.border) {
        c.strokeStyle = opts.border;
        c.lineWidth = 14;
        c.strokeRect(10, 10, w - 20, h - 20);
      }
      c.fillStyle = opts.fg;
      c.textAlign = "center";
      c.textBaseline = "middle";
      let size = (h * 0.7) / lines.length;
      const fam = opts.font ?? "Montserrat, DejaVu Sans, sans-serif";
      c.font = `900 ${size}px ${fam}`;
      while (size > 8 && Math.max(...lines.map((l) => c.measureText(l).width)) > w * 0.8) {
        size -= 4;
        c.font = `900 ${size}px ${fam}`;
      }
      lines.forEach((l, i) => c.fillText(l, w / 2, h / 2 + (i - (lines.length - 1) / 2) * size * 1.1));
    });
  }, [lines.join("|"), opts.bg, opts.fg, opts.border, opts.w, opts.h]);

export function shade(hex: string, v: number) {
  const c = new THREE.Color(hex);
  c.offsetHSL(0, 0, v);
  return `#${c.getHexString()}`;
}

// ---------- geometry helpers ----------
export const Box: React.FC<{
  p: [number, number, number];
  s: [number, number, number];
  color?: string;
  map?: THREE.Texture;
  rough?: number;
  metal?: number;
  rot?: [number, number, number];
  emissive?: string;
  emissiveIntensity?: number;
  noShadow?: boolean;
}> = ({ p, s, color = "#fff", map, rough = 0.85, metal = 0, rot, emissive, emissiveIntensity, noShadow }) => (
  <mesh position={p} rotation={rot} castShadow={!noShadow} receiveShadow>
    <boxGeometry args={s} />
    <meshStandardMaterial
      color={color}
      map={map}
      roughness={rough}
      metalness={metal}
      emissive={emissive ?? "#000"}
      emissiveIntensity={emissiveIntensity ?? 0}
    />
  </mesh>
);

export const Cyl: React.FC<{
  p: [number, number, number];
  r: number;
  r2?: number;
  h: number;
  color?: string;
  rot?: [number, number, number];
  seg?: number;
  rough?: number;
  metal?: number;
  map?: THREE.Texture;
  opacity?: number;
  emissive?: string;
  emissiveIntensity?: number;
}> = ({ p, r, r2, h, color = "#fff", rot, seg = 24, rough = 0.8, metal = 0, map, opacity, emissive, emissiveIntensity }) => (
  <mesh position={p} rotation={rot} castShadow={opacity === undefined} receiveShadow>
    <cylinderGeometry args={[r2 ?? r, r, h, seg]} />
    <meshStandardMaterial
      color={color}
      roughness={rough}
      metalness={metal}
      map={map}
      transparent={opacity !== undefined}
      opacity={opacity ?? 1}
      depthWrite={opacity === undefined}
      emissive={emissive ?? "#000"}
      emissiveIntensity={emissiveIntensity ?? 0}
    />
  </mesh>
);

// Glowing practical light: bright emissive bulb (for bloom) + point light
export const Bulb: React.FC<{
  p: [number, number, number];
  color?: string;
  intensity?: number;
  distance?: number;
  size?: number;
  shadow?: boolean;
  glow?: number;
}> = ({ p, color = "#ffb35c", intensity = 6, distance = 12, size = 0.08, shadow = false, glow = 6 }) => {
  const c = new THREE.Color(color).multiplyScalar(glow);
  return (
    <group position={p}>
      <mesh>
        <sphereGeometry args={[size, 16, 12]} />
        <meshBasicMaterial color={c} toneMapped={false} />
      </mesh>
      <pointLight
        color={color}
        intensity={intensity}
        distance={distance}
        decay={1.6}
        castShadow={shadow}
        shadow-mapSize={[1024, 1024]}
        shadow-bias={-0.002}
      />
    </group>
  );
};

// Volumetric light shaft: additive cone with vertical falloff
export const Shaft: React.FC<{
  p: [number, number, number];
  rot?: [number, number, number];
  top: number;
  bottom: number;
  len: number;
  color?: string;
  opacity?: number;
}> = ({ p, rot, top, bottom, len, color = "#ffe2b0", opacity = 0.18 }) => {
  const mat = useMemo(() => {
    const m = new THREE.ShaderMaterial({
      transparent: true,
      depthWrite: false,
      blending: THREE.AdditiveBlending,
      side: THREE.DoubleSide,
      uniforms: { uColor: { value: new THREE.Color(color) }, uOp: { value: opacity } },
      vertexShader: `varying vec2 vUv; varying vec3 vN; varying vec3 vV;
        void main(){ vUv=uv; vec4 mv=modelViewMatrix*vec4(position,1.0); vN=normalize(normalMatrix*normal); vV=normalize(-mv.xyz); gl_Position=projectionMatrix*mv; }`,
      fragmentShader: `uniform vec3 uColor; uniform float uOp; varying vec2 vUv; varying vec3 vN; varying vec3 vV;
        void main(){ float edge=pow(abs(dot(vN,vV)),1.5); float fall=smoothstep(0.0,0.25,vUv.y)*smoothstep(1.0,0.6,1.0-vUv.y*0.4);
        gl_FragColor=vec4(uColor, uOp*edge*vUv.y); }`,
    });
    return m;
  }, [color, opacity]);
  return (
    <mesh position={p} rotation={rot} material={mat}>
      <cylinderGeometry args={[top, bottom, len, 32, 1, true]} />
    </mesh>
  );
};

// Floating dust specks lit by a shaft
export const Dust: React.FC<{ center: [number, number, number]; spread: [number, number, number]; n?: number; frame: number; color?: string }> = ({
  center,
  spread,
  n = 60,
  frame,
  color = "#fff1cf",
}) => {
  const c = new THREE.Color(color).multiplyScalar(1.6);
  return (
    <group position={center}>
      {Array.from({ length: n }).map((_, i) => {
        const x = (rand(i * 3.1) - 0.5) * spread[0] + Math.sin(frame / 50 + i) * 0.05;
        const y = (((rand(i * 7.7) + frame * 0.0015 * (0.5 + rand(i))) % 1) - 0.5) * spread[1];
        const z = (rand(i * 5.3) - 0.5) * spread[2];
        return (
          <mesh key={i} position={[x, y, z]}>
            <sphereGeometry args={[0.003 + rand(i) * 0.004, 6, 4]} />
            <meshBasicMaterial color={c} transparent opacity={0.35} toneMapped={false} />
          </mesh>
        );
      })}
    </group>
  );
};

// ---------- camera ----------
export type CamKey = { f: number; pos: [number, number, number]; look: [number, number, number]; fov?: number };

export const CameraRig: React.FC<{ frame: number; keys: CamKey[]; roll?: number }> = ({ frame, keys, roll = 0 }) => {
  const { camera } = useThree();
  const fs = keys.map((k) => k.f);
  const ease = Easing.inOut(Easing.cubic);
  const get = (sel: (k: CamKey) => number) =>
    keys.length === 1
      ? sel(keys[0])
      : interpolate(frame, fs, keys.map(sel), { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: ease });
  const pos = new THREE.Vector3(get((k) => k.pos[0]), get((k) => k.pos[1]), get((k) => k.pos[2]));
  const look = new THREE.Vector3(get((k) => k.look[0]), get((k) => k.look[1]), get((k) => k.look[2]));
  camera.position.copy(pos);
  camera.up.set(Math.sin(roll), Math.cos(roll), 0);
  camera.lookAt(look);
  const pc = camera as THREE.PerspectiveCamera;
  const fov = get((k) => k.fov ?? 45);
  if (pc.fov !== fov) {
    pc.fov = fov;
    pc.updateProjectionMatrix();
  }
  return null;
};
