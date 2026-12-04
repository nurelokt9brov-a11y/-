import React, { useMemo } from "react";
import * as THREE from "three";
import { rand } from "../rat/kit";
import { tex } from "../ghost/sets";
import { usePbr, Model } from "../ghost/assets";
import type { CharSpec } from "../rat/characters";
export { CAST } from "./cast";

type V3 = [number, number, number];

// ---------- ground with gentle noise relief ----------
const reliefGeo = (size: number, seg: number, amp: number, seed = 1, flat = 0) => {
  const g = new THREE.PlaneGeometry(size, size, seg, seg);
  g.rotateX(-Math.PI / 2);
  const p = g.attributes.position;
  for (let i = 0; i < p.count; i++) {
    const x = p.getX(i), z = p.getZ(i);
    const r = Math.hypot(x, z);
    const n = Math.sin(x * 0.11 + seed) * Math.cos(z * 0.09 + seed * 2) + 0.5 * Math.sin(x * 0.31 + z * 0.23 + seed) + 0.25 * Math.sin(x * 0.9 - z * 0.7);
    p.setY(i, n * amp * Math.min(1, Math.max(0, (r - flat) / 6)));
  }
  g.computeVertexNormals();
  return g;
};

export const Ground: React.FC<{ id: string; color?: string; size?: number; repeat?: number; amp?: number; flat?: number; seed?: number }> = ({ id, color = "#fff", size = 400, repeat = 80, amp = 0.4, flat = 8, seed = 1 }) => {
  const pbr = usePbr(id, [repeat, repeat]);
  const geo = useMemo(() => reliefGeo(size, 220, amp, seed, flat), [size, amp, seed, flat]);
  return (
    <mesh geometry={geo} receiveShadow>
      <meshStandardMaterial {...(pbr ?? {})} color={color} roughness={1} />
    </mesh>
  );
};

// ---------- Roanoke ----------
const useCarved = (word: string) =>
  useMemo(
    () =>
      tex(512, 1024, (c) => {
        c.fillStyle = "#7a6248";
        c.fillRect(0, 0, 512, 1024);
        for (let i = 0; i < 90; i++) {
          c.strokeStyle = `rgba(${40 + rand(i) * 30},${30 + rand(i * 2) * 20},20,${0.25 + rand(i * 3) * 0.3})`;
          c.lineWidth = 1 + rand(i * 5) * 3;
          const x = rand(i * 7) * 512;
          c.beginPath();
          c.moveTo(x, 0);
          c.bezierCurveTo(x + 10, 300, x - 12, 700, x + 6, 1024);
          c.stroke();
        }
        c.font = "900 96px serif";
        c.textAlign = "center";
        c.textBaseline = "middle";
        c.save();
        c.translate(256, 470);
        c.scale(0.62, 1);
        c.fillStyle = "#2a1c10";
        c.fillText(word, 3, 4);
        c.fillStyle = "#e9cf9e";
        c.fillText(word, 0, 0);
        c.restore();
      }),
    [word],
  );

export const CarvedPost: React.FC<{ p: V3; glow?: number }> = ({ p, glow = 0 }) => {
  const map = useCarved("CROATOAN");
  const wood = usePbr("rough_wood", [1, 3]);
  const mat = useMemo(() => new THREE.MeshStandardMaterial({ map, roughness: 0.95, emissive: new THREE.Color("#ffc070"), emissiveMap: map, emissiveIntensity: 0 }), [map]);
  const side = useMemo(() => new THREE.MeshStandardMaterial({ ...(wood ?? {}), color: "#9a8268", roughness: 1 }), [wood]);
  mat.emissiveIntensity = glow * 0.5;
  return (
    <group position={p}>
      <mesh position={[0, 2.2, 0]} material={[side, side, side, side, mat, side]} castShadow receiveShadow>
        <boxGeometry args={[1.05, 4.4, 0.7]} />
      </mesh>
      <mesh position={[0, 4.45, 0]} castShadow>
        <coneGeometry args={[0.62, 0.5, 4]} />
        <meshStandardMaterial {...(wood ?? {})} color="#8a7258" />
      </mesh>
    </group>
  );
};

// ring of sharpened logs
export const Palisade: React.FC<{ c: V3; r: number; from: number; to: number; gap?: [number, number] }> = ({ c, r, from, to, gap }) => {
  const wood = usePbr("rough_wood", [1, 3]);
  const mat = useMemo(() => new THREE.MeshStandardMaterial({ ...(wood ?? {}), color: "#9a8268", roughness: 1 }), [wood]);
  const logs: { x: number; z: number; h: number }[] = [];
  const step = 0.36 / r;
  for (let a = from; a < to; a += step) {
    if (gap && a > gap[0] && a < gap[1]) continue;
    logs.push({ x: c[0] + Math.cos(a) * r, z: c[2] + Math.sin(a) * r, h: 3.4 + rand(a * 100) * 0.6 });
  }
  return (
    <group>
      {logs.map((l, i) => (
        <group key={i} position={[l.x, 0, l.z]} rotation={[0, rand(i) * 6, (rand(i * 3) - 0.5) * 0.05]}>
          <mesh position={[0, l.h / 2, 0]} material={mat} castShadow receiveShadow>
            <cylinderGeometry args={[0.18, 0.2, l.h, 8]} />
          </mesh>
          <mesh position={[0, l.h + 0.2, 0]} material={mat} castShadow>
            <coneGeometry args={[0.18, 0.4, 8]} />
          </mesh>
        </group>
      ))}
    </group>
  );
};

// 16th-century timber cottage with thatched roof (empty, door ajar)
export const Cottage: React.FC<{ p: V3; r?: number; s?: number }> = ({ p, r = 0, s = 1 }) => {
  const wall = usePbr("weathered_planks", [2, 1]);
  const thatch = usePbr("reed_roof_04", [2, 2]);
  const roof = useMemo(() => {
    const g = new THREE.CylinderGeometry(0.01, 3.6, 2.6, 4, 1);
    g.rotateY(Math.PI / 4);
    g.scale(1.35, 1, 1);
    return g;
  }, []);
  return (
    <group position={p} rotation={[0, r, 0]} scale={s}>
      <mesh position={[0, 1.2, 0]} castShadow receiveShadow>
        <boxGeometry args={[6, 2.4, 4]} />
        <meshStandardMaterial {...(wall ?? {})} color="#b8a088" />
      </mesh>
      <mesh geometry={roof} position={[0, 3.6, 0]} castShadow receiveShadow>
        <meshStandardMaterial {...(thatch ?? {})} color="#c9b48a" roughness={1} />
      </mesh>
      <mesh position={[0.8, 0.95, 2.02]} rotation={[0, -0.7, 0]}>
        <boxGeometry args={[0.95, 1.9, 0.08]} />
        <meshStandardMaterial color="#4a3826" />
      </mesh>
      <mesh position={[0.6, 0.95, 2.0]}>
        <planeGeometry args={[0.95, 1.9]} />
        <meshBasicMaterial color="#0b0a09" />
      </mesh>
    </group>
  );
};

export const Trees: React.FC<{ n: number; x: [number, number]; z: [number, number]; seed?: number; s?: number; ids?: string[]; avoid?: (x: number, z: number) => boolean }> = ({ n, x, z, seed = 1, s = 1, ids = ["tree_small_02"], avoid }) => {
  const list = useMemo(() => {
    const out: { p: V3; r: number; s: number; id: string }[] = [];
    for (let i = 0; i < n * 3 && out.length < n; i++) {
      const px = x[0] + rand(seed + i * 3.1) * (x[1] - x[0]);
      const pz = z[0] + rand(seed + i * 7.7) * (z[1] - z[0]);
      if (avoid?.(px, pz)) continue;
      out.push({ p: [px, 0, pz], r: rand(i + seed) * 6.28, s: s * (0.75 + rand(i * 5 + seed) * 0.6), id: ids[i % ids.length] });
    }
    return out;
  }, [n, x[0], x[1], z[0], z[1], seed, s, ids.join()]);
  return (
    <>
      {list.map((t, i) => (
        <Model key={i} id={t.id} p={t.p} r={t.r} s={t.s} />
      ))}
    </>
  );
};

// ---------- Arctic ----------
export const IceField: React.FC<{ n?: number; seed?: number; R?: number }> = ({ n = 40, seed = 3, R = 120 }) => {
  const mat = useMemo(() => new THREE.MeshPhysicalMaterial({ color: "#dff2fa", roughness: 0.35, transmission: 0.0, clearcoat: 0.6, sheen: 0.2, emissive: new THREE.Color("#7fb8d0"), emissiveIntensity: 0.06 }), []);
  const geos = useMemo(
    () =>
      [0, 1, 2, 3].map((k) => {
        const g = new THREE.IcosahedronGeometry(1, 1);
        const p = g.attributes.position;
        for (let i = 0; i < p.count; i++) p.setXYZ(i, p.getX(i) * (1 + (rand(i + k * 50) - 0.5) * 0.5), p.getY(i) * (0.5 + rand(i * 3 + k) * 0.5), p.getZ(i) * (1 + (rand(i * 7 + k) - 0.5) * 0.5));
        g.computeVertexNormals();
        return g;
      }),
    [],
  );
  const blocks = useMemo(
    () =>
      Array.from({ length: n }, (_, i) => {
        const a = rand(seed + i) * Math.PI * 2, r = 12 + rand(seed + i * 3) * R;
        return { p: [Math.cos(a) * r, 0, Math.sin(a) * r] as V3, s: [1 + rand(i) * 3, 0.6 + rand(i * 2) * 2.2, 1 + rand(i * 9) * 3] as V3, r: [rand(i * 4) * 0.6, rand(i * 5) * 6, rand(i * 6) * 0.6] as V3, g: i % 4 };
      }),
    [n, seed, R],
  );
  return (
    <>
      {blocks.map((b, i) => (
        <mesh key={i} geometry={geos[b.g]} material={mat} position={b.p} scale={b.s} rotation={b.r} castShadow receiveShadow />
      ))}
    </>
  );
};

// falling snow / rain streaks
let dotTex: THREE.Texture | null = null;
const getDot = () =>
  (dotTex ??= tex(64, 64, (c) => {
    const g = c.createRadialGradient(32, 32, 0, 32, 32, 30);
    g.addColorStop(0, "rgba(255,255,255,1)");
    g.addColorStop(0.5, "rgba(255,255,255,0.7)");
    g.addColorStop(1, "rgba(255,255,255,0)");
    c.fillStyle = g;
    c.fillRect(0, 0, 64, 64);
  }));

export const Flakes: React.FC<{ t: number; n?: number; c: V3; spread: V3; color?: string; size?: number; fall?: number; wind?: number; streak?: number }> = ({ t, n = 400, c, spread, color = "#ffffff", size = 0.06, fall = 1.2, wind = 0.6, streak = 1 }) => {
  const geo = useMemo(() => new THREE.BufferGeometry(), []);
  const base = useMemo(() => Array.from({ length: n }, (_, i) => [rand(i * 3.3), rand(i * 7.1), rand(i * 1.7), 0.7 + rand(i * 9) * 0.6]), [n]);
  const pos = new Float32Array(n * 3);
  base.forEach(([a, b, d, sp], i) => {
    const y = ((b - t * fall * sp / spread[1]) % 1 + 1) % 1;
    pos[i * 3] = c[0] + (a - 0.5) * spread[0] + Math.sin(t * 0.7 + i) * 0.3 + t * wind * 0.2;
    pos[i * 3 + 1] = c[1] + (y - 0.5) * spread[1];
    pos[i * 3 + 2] = c[2] + (d - 0.5) * spread[2];
  });
  geo.setAttribute("position", new THREE.BufferAttribute(pos, 3));
  return (
    <points geometry={geo} frustumCulled={false}>
      <pointsMaterial color={color} map={getDot()} size={size * streak} sizeAttenuation transparent opacity={0.9} depthWrite={false} />
    </points>
  );
};

// ---------- lighthouse ----------
export const RockIsle: React.FC<{ p: V3; s?: number }> = ({ p, s = 1 }) => {
  const rock = usePbr("dark_rock", [6, 6]);
  const geo = useMemo(() => {
    const g = new THREE.IcosahedronGeometry(1, 6);
    const q = g.attributes.position;
    for (let i = 0; i < q.count; i++) {
      const x = q.getX(i), y = q.getY(i), z = q.getZ(i);
      const n = 1 + 0.18 * Math.sin(x * 5 + z * 3) + 0.1 * Math.sin(x * 11 - y * 9 + z * 7) + 0.05 * Math.sin(x * 23 + z * 19);
      q.setXYZ(i, x * n, Math.min(y * n, 0.42), z * n);
    }
    g.computeVertexNormals();
    return g;
  }, []);
  return (
    <mesh geometry={geo} position={p} scale={[26 * s, 18 * s, 20 * s]} castShadow receiveShadow>
      <meshStandardMaterial {...(rock ?? {})} color="#c8c2b8" roughness={1} />
    </mesh>
  );
};

export const Lighthouse: React.FC<{ p: V3; t: number; beam?: number }> = ({ p, t, beam = 1 }) => {
  const tower = useMemo(() => new THREE.LatheGeometry([[2.6, 0], [2.5, 2], [2.0, 16], [1.9, 17]].map(([r, y]) => new THREE.Vector2(r, y)), 32), []);
  const white = useMemo(() => new THREE.MeshStandardMaterial({ color: "#f1efe9", roughness: 0.6 }), []);
  const black = useMemo(() => new THREE.MeshStandardMaterial({ color: "#1d2024", roughness: 0.5, metalness: 0.4 }), []);
  const wall = usePbr("white_plaster_rough_01", [2, 1]);
  const a = t * 1.6;
  return (
    <group position={p}>
      <mesh geometry={tower} material={white} castShadow receiveShadow />
      <mesh position={[0, 17.2, 0]} material={black}>
        <cylinderGeometry args={[2.6, 2.6, 0.4, 32]} />
      </mesh>
      <mesh position={[0, 18.6, 0]}>
        <cylinderGeometry args={[1.5, 1.5, 2.4, 24, 1, true]} />
        <meshStandardMaterial color="#fff2c8" emissive="#ffe6a0" emissiveIntensity={2.5 * beam} transparent opacity={0.85} />
      </mesh>
      <mesh position={[0, 20.4, 0]} material={black}>
        <coneGeometry args={[1.8, 1.4, 24]} />
      </mesh>
      <pointLight position={[0, 18.6, 0]} intensity={300 * beam} distance={60} color="#ffe2a0" />
      {/* rotating beam */}
      {beam > 0 && (
        <group position={[0, 18.6, 0]} rotation={[0, a, 0]}>
          <mesh position={[22, 0, 0]} rotation={[0, 0, Math.PI / 2]}>
            <coneGeometry args={[4.5, 44, 24, 1, true]} />
            <meshBasicMaterial color={new THREE.Color(1, 0.92, 0.7).multiplyScalar(0.25 * beam)} transparent blending={THREE.AdditiveBlending} depthWrite={false} side={THREE.DoubleSide} fog={false} />
          </mesh>
        </group>
      )}
      {/* keepers' cottage */}
      <mesh position={[5.5, 2, 0]} castShadow receiveShadow>
        <boxGeometry args={[7, 4, 6]} />
        <meshStandardMaterial {...(wall ?? {})} color="#ece8de" />
      </mesh>
      <mesh position={[5.5, 4.6, 0]} rotation={[0, 0, 0]} castShadow>
        <boxGeometry args={[7.6, 0.4, 6.6]} />
        <meshStandardMaterial color="#3a3f46" />
      </mesh>
      <mesh position={[5.2, 1.1, 3.02]}>
        <planeGeometry args={[1.1, 2.2]} />
        <meshStandardMaterial color="#26313a" />
      </mesh>
      {[3.6, 7.4].map((x) => (
        <mesh key={x} position={[x, 2.4, 3.02]}>
          <planeGeometry args={[0.9, 1.0]} />
          <meshStandardMaterial color="#1a1e22" emissive="#ffb860" emissiveIntensity={0.0} />
        </mesh>
      ))}
    </group>
  );
};

// ---------- radar scope (2D overlay) ----------
export const Radar: React.FC<{ t: number; blip: number; size?: number }> = ({ t, blip, size = 760 }) => {
  const a = (t * 1.4) % (Math.PI * 2);
  const bx = 0.32, by = -0.22;
  const ba = Math.atan2(by, bx);
  const since = ((a - ba) % (Math.PI * 2) + Math.PI * 2) % (Math.PI * 2);
  const fade = Math.exp(-since * 0.9) * blip;
  return (
    <svg width={size} height={size} viewBox="-1.1 -1.1 2.2 2.2" style={{ filter: "drop-shadow(0 0 18px rgba(60,255,140,0.35))" }}>
      <defs>
        <radialGradient id="rg" cx="0" cy="0" r="1" gradientUnits="userSpaceOnUse">
          <stop offset="0" stopColor="#06301c" />
          <stop offset="1" stopColor="#01120a" />
        </radialGradient>
        <linearGradient id="sw" x1="0" y1="0" x2="1" y2="0">
          <stop offset="0" stopColor="rgba(80,255,150,0)" />
          <stop offset="1" stopColor="rgba(80,255,150,0.55)" />
        </linearGradient>
      </defs>
      <circle r="1.04" fill="#1c2428" stroke="#0a0c0e" strokeWidth="0.04" />
      <circle r="1" fill="url(#rg)" />
      {[0.25, 0.5, 0.75, 1].map((r) => (
        <circle key={r} r={r} fill="none" stroke="rgba(80,255,150,0.25)" strokeWidth="0.008" />
      ))}
      <line x1="-1" y1="0" x2="1" y2="0" stroke="rgba(80,255,150,0.2)" strokeWidth="0.006" />
      <line x1="0" y1="-1" x2="0" y2="1" stroke="rgba(80,255,150,0.2)" strokeWidth="0.006" />
      {Array.from({ length: 24 }, (_, i) => {
        const aa = a - (i / 24) * 0.9;
        return <path key={i} d={`M0 0 L${Math.cos(aa)} ${Math.sin(aa)} A1 1 0 0 0 ${Math.cos(aa - 0.04)} ${Math.sin(aa - 0.04)} Z`} fill={`rgba(80,255,150,${0.35 * (1 - i / 24)})`} />;
      })}
      <line x1="0" y1="0" x2={Math.cos(a)} y2={Math.sin(a)} stroke="#8fffbf" strokeWidth="0.012" />
      <circle cx={bx} cy={by} r={0.035} fill={`rgba(160,255,190,${0.15 + fade})`} />
      <circle cx={bx} cy={by} r={0.07 + fade * 0.04} fill="none" stroke={`rgba(160,255,190,${fade * 0.6})`} strokeWidth="0.008" />
      <text x={bx + 0.07} y={by - 0.06} fontSize="0.08" fill={`rgba(160,255,190,${0.25 + fade * 0.75})`} fontFamily="monospace" fontWeight="bold">
        MH370
      </text>
    </svg>
  );
};

export type { CharSpec };
