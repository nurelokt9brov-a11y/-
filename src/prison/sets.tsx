import React, { useMemo } from "react";
import * as THREE from "three";
import { usePbr, Model } from "../ghost/assets";
import { tex } from "../ghost/sets";
import { Box, Cyl, Bulb, Shaft, rand } from "../rat/kit";

// Sets for "What Happens If You Escape the World's Most Secure Prison?"
type V3 = [number, number, number];

// ---------- materials ----------
export const usePbrMat = (id: string, repeat: [number, number], color = "#ffffff", rough = 1, metal = 0) => {
  const p = usePbr(id, repeat);
  return useMemo(() => new THREE.MeshStandardMaterial({ ...(p ?? {}), color, roughness: rough, metalness: metal }), [p, color, rough, metal]);
};

const useBasic = (color: string, rough = 0.6, metal = 0) => useMemo(() => new THREE.MeshStandardMaterial({ color, roughness: rough, metalness: metal }), [color, rough, metal]);

export const Slab: React.FC<{ p: V3; s: V3; mat: THREE.Material; rot?: V3; shadow?: boolean }> = ({ p, s, mat, rot, shadow = true }) => (
  <mesh position={p} rotation={rot} material={mat} castShadow={shadow} receiveShadow>
    <boxGeometry args={s} />
  </mesh>
);

// UV-correct wall: a box whose texture repeat is set from its size (1 repeat per `per` metres)
export const TexBox: React.FC<{ p: V3; s: V3; id: string; per?: number; color?: string; rot?: V3; rough?: number; metal?: number }> = ({ p, s, id, per = 2, color = "#fff", rot, rough = 1, metal = 0 }) => {
  const big = Math.max(s[0], s[2]);
  const mat = usePbrMat(id, [Math.max(1, big / per), Math.max(1, s[1] / per)], color, rough, metal);
  return <Slab p={p} s={s} mat={mat} rot={rot} />;
};

// ---------- canvas textures ----------
export const useCanvas = (w: number, h: number, draw: (c: CanvasRenderingContext2D) => void, deps: unknown[] = []) =>
  // eslint-disable-next-line react-hooks/exhaustive-deps
  useMemo(() => tex(w, h, draw), deps);

const font = "MontserratLocal, Montserrat, DejaVu Sans, sans-serif";

// a flat textured card (signs, newspaper, calendars, screens)
export const Card: React.FC<{ p: V3; w: number; h: number; map: THREE.Texture; rot?: V3; emissive?: number; basic?: boolean; side?: THREE.Side }> = ({ p, w, h, map, rot, emissive = 0, basic, side }) => (
  <mesh position={p} rotation={rot} receiveShadow={!basic} castShadow={!basic}>
    <planeGeometry args={[w, h]} />
    {basic ? (
      <meshBasicMaterial map={map} toneMapped={false} side={side} />
    ) : (
      <meshStandardMaterial map={map} roughness={0.8} emissive="#ffffff" emissiveMap={emissive ? map : null} emissiveIntensity={emissive} side={side} />
    )}
  </mesh>
);

// ---------- rain ----------
export const Rain: React.FC<{ t: number; c: V3; spread: V3; n?: number; len?: number; speed?: number; color?: string; opacity?: number }> = ({ t, c, spread, n = 1500, len = 0.6, speed = 18, color = "#a9c4d6", opacity = 0.45 }) => {
  const geo = useMemo(() => new THREE.BufferGeometry(), []);
  const base = useMemo(() => Array.from({ length: n }, (_, i) => [rand(i * 3.3 + 1), rand(i * 7.1 + 2), rand(i * 1.7 + 3), 0.8 + rand(i * 9) * 0.4]), [n]);
  const pos = new Float32Array(n * 6);
  base.forEach(([a, b, d, sp], i) => {
    const y = ((b - (t * speed * sp) / spread[1]) % 1 + 1) % 1;
    const x = c[0] + (a - 0.5) * spread[0];
    const yy = c[1] + (y - 0.5) * spread[1];
    const z = c[2] + (d - 0.5) * spread[2];
    pos.set([x, yy, z, x + 0.06 * len, yy + len, z], i * 6);
  });
  geo.setAttribute("position", new THREE.BufferAttribute(pos, 3));
  return (
    <lineSegments geometry={geo} frustumCulled={false}>
      <lineBasicMaterial color={color} transparent opacity={opacity} depthWrite={false} />
    </lineSegments>
  );
};

// ---------- searchlight: housing + spot + visible cone ----------
export const Searchlight: React.FC<{ p: V3; yaw: number; pitch: number; len?: number; on?: number; color?: string; cone?: number; spot?: boolean }> = ({ p, yaw, pitch, len = 60, on = 1, color = "#fff4d8", cone = 0.13, spot = true }) => {
  const target = useMemo(() => new THREE.Object3D(), []);
  const dir = new THREE.Vector3(Math.sin(yaw) * Math.cos(pitch), Math.sin(pitch), Math.cos(yaw) * Math.cos(pitch));
  target.position.set(p[0] + dir.x * 10, p[1] + dir.y * 10, p[2] + dir.z * 10);
  target.updateMatrixWorld();
  const q = new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, -1, 0), dir);
  const e = new THREE.Euler().setFromQuaternion(q);
  const mid: V3 = [p[0] + (dir.x * len) / 2, p[1] + (dir.y * len) / 2, p[2] + (dir.z * len) / 2];
  return (
    <>
      <group position={p} rotation={e}>
        <mesh position={[0, 0.25, 0]}>
          <cylinderGeometry args={[0.45, 0.35, 0.8, 20]} />
          <meshStandardMaterial color="#2a2d33" metalness={0.6} roughness={0.4} />
        </mesh>
        <mesh position={[0, -0.16, 0]} rotation={[Math.PI / 2, 0, 0]}>
          <circleGeometry args={[0.42, 24]} />
          <meshBasicMaterial color={new THREE.Color(color).multiplyScalar(8 * on)} toneMapped={false} side={THREE.DoubleSide} />
        </mesh>
      </group>
      {on > 0.01 && <Shaft p={mid} rot={[e.x, e.y, e.z]} top={0.4} bottom={len * Math.tan(cone)} len={len} color={color} opacity={0.22 * on} />}
      {spot && on > 0.01 && (
        <>
          <primitive object={target} />
          <spotLight position={p} target={target} angle={cone} penumbra={0.5} intensity={4000 * on} distance={len * 2} decay={1.6} color={color} castShadow shadow-mapSize={[1024, 1024]} />
        </>
      )}
    </>
  );
};

// spot light aimed at a point
export const SpotAt: React.FC<{ p: V3; at: V3; angle?: number; penumbra?: number; intensity: number; distance?: number; color?: string; shadow?: boolean }> = ({ p, at, angle = 0.4, penumbra = 0.5, intensity, distance = 20, color = "#fff", shadow = true }) => {
  const target = useMemo(() => new THREE.Object3D(), []);
  target.position.set(...at);
  target.updateMatrixWorld();
  return (
    <>
      <primitive object={target} />
      <spotLight position={p} target={target} angle={angle} penumbra={penumbra} intensity={intensity} distance={distance} decay={1.5} color={color} castShadow={shadow} shadow-mapSize={[1024, 1024]} shadow-bias={-0.0005} />
    </>
  );
};

// ---------- the fortress on its rock ----------
const useWindows = (cols: number, rows: number, seed: number) =>
  useCanvas(
    256,
    256,
    (c) => {
      c.fillStyle = "#000";
      c.fillRect(0, 0, 256, 256);
      const cw = 256 / cols, rh = 256 / rows;
      for (let i = 0; i < cols; i++)
        for (let j = 0; j < rows; j++) {
          const on = rand(seed + i * 13.1 + j * 7.3) > 0.45;
          c.fillStyle = on ? (rand(seed + i + j * 3) > 0.3 ? "#ffcf7a" : "#bfe2ff") : "#0a0c10";
          c.fillRect(i * cw + cw * 0.35, j * rh + rh * 0.3, cw * 0.3, rh * 0.45);
        }
    },
    [cols, rows, seed],
  );

export const Block: React.FC<{ p: V3; s: V3; rot?: number; lit?: number; seed?: number }> = ({ p, s, rot = 0, lit = 1, seed = 1 }) => {
  const wall = usePbrMat("brushed_concrete", [Math.max(1, s[0] / 6), Math.max(1, s[1] / 6)], "#9aa0a4");
  const win = useWindows(Math.round(s[0] / 2.4), Math.round(s[1] / 3.2), seed);
  return (
    <group position={p} rotation={[0, rot, 0]}>
      <Slab p={[0, s[1] / 2, 0]} s={s} mat={wall} />
      {lit > 0 && (
        <mesh position={[0, s[1] / 2, s[2] / 2 + 0.03]}>
          <planeGeometry args={[s[0] * 0.94, s[1] * 0.86]} />
          <meshBasicMaterial map={win} transparent blending={THREE.AdditiveBlending} color={new THREE.Color(1, 1, 1).multiplyScalar(2.5 * lit)} toneMapped={false} depthWrite={false} />
        </mesh>
      )}
      <Slab p={[0, s[1] + 0.3, 0]} s={[s[0] + 0.6, 0.6, s[2] + 0.6]} mat={wall} />
    </group>
  );
};

export const Tower: React.FC<{ p: V3; h?: number; t: number; yaw?: number; sweep?: number; light?: boolean; spot?: boolean }> = ({ p, h = 22, t, yaw = 0, sweep = 0.9, light = true, spot = false }) => {
  const wall = usePbrMat("brushed_concrete", [2, 4], "#8e9498");
  const dark = useBasic("#24272c", 0.5, 0.5);
  const glass = useMemo(() => new THREE.MeshBasicMaterial({ color: new THREE.Color("#ffd08a").multiplyScalar(2.2), toneMapped: false }), []);
  return (
    <group position={p}>
      <mesh position={[0, h / 2, 0]} material={wall} castShadow receiveShadow>
        <cylinderGeometry args={[2.2, 2.8, h, 24]} />
      </mesh>
      <mesh position={[0, h + 1.2, 0]} material={glass}>
        <cylinderGeometry args={[3.1, 3.1, 2.2, 8]} />
      </mesh>
      <mesh position={[0, h + 0.05, 0]} material={dark} castShadow>
        <cylinderGeometry args={[3.6, 3.6, 0.3, 8]} />
      </mesh>
      <mesh position={[0, h + 2.6, 0]} material={dark} castShadow>
        <coneGeometry args={[4.2, 1.8, 8]} />
      </mesh>
      {light && <Searchlight p={[0, h + 3.9, 0]} yaw={yaw + Math.sin(t * 0.7 + p[0]) * sweep} pitch={-0.32} len={90} spot={spot} />}
    </group>
  );
};

// fortress: outer wall ring with towers, central blocks; sits on top of a rock plateau at y=top
export const Fortress: React.FC<{ p: V3; t: number; lit?: number; spots?: boolean }> = ({ p, t, lit = 1, spots = false }) => {
  const wall = usePbrMat("brushed_concrete", [12, 2], "#868c90");
  const R = 34;
  const segs = 8;
  return (
    <group position={p}>
      {Array.from({ length: segs }, (_, i) => {
        const a0 = (i / segs) * Math.PI * 2, a1 = ((i + 1) / segs) * Math.PI * 2;
        const m = (a0 + a1) / 2;
        const len = 2 * R * Math.sin(Math.PI / segs);
        return <Slab key={i} p={[Math.cos(m) * R * Math.cos(Math.PI / segs), 5, Math.sin(m) * R * Math.cos(Math.PI / segs)]} s={[1.6, 10, len]} rot={[0, -m, 0]} mat={wall} />;
      })}
      {Array.from({ length: segs }, (_, i) => {
        const a = (i / segs) * Math.PI * 2;
        return <Tower key={i} p={[Math.cos(a) * R, 0, Math.sin(a) * R]} h={16} t={t} yaw={Math.atan2(Math.cos(a), Math.sin(a))} light={i % 2 === 0} spot={spots && i === 2} />;
      })}
      <Block p={[0, 0, 4]} s={[36, 18, 12]} lit={lit} seed={3} />
      <Block p={[-14, 0, -12]} s={[12, 26, 12]} lit={lit} seed={7} />
      <Block p={[12, 0, -10]} s={[18, 14, 14]} lit={lit} seed={11} />
      <Tower p={[0, 18, 4]} h={12} t={t * 1.3} yaw={Math.PI} light />
    </group>
  );
};

// ---------- cell interior ----------
// Room spans x [-1.5,1.5] (wide 3), z [-2,2] (deep 4) — "two by three" in the story is shown with labels.
// Back wall at z=-2 holds the barred window; the bed sits along the left wall; the scraped hole is low on the back wall right.
export const useScrape = (amount: number) =>
  useCanvas(
    256,
    256,
    (c) => {
      c.clearRect(0, 0, 256, 256);
      const r = 30 + amount * 90;
      const g = c.createRadialGradient(128, 128, r * 0.2, 128, 128, r);
      g.addColorStop(0, amount > 0.98 ? "rgba(5,5,8,1)" : "rgba(40,36,34,0.95)");
      g.addColorStop(0.7, "rgba(70,64,60,0.8)");
      g.addColorStop(1, "rgba(90,84,80,0)");
      c.fillStyle = g;
      c.beginPath();
      c.arc(128, 128, r, 0, Math.PI * 2);
      c.fill();
      c.strokeStyle = "rgba(200,190,180,0.6)";
      c.lineWidth = 2;
      for (let i = 0; i < 40; i++) {
        const a = rand(i * 3.7) * Math.PI * 2, d = rand(i * 5.1) * r;
        c.beginPath();
        c.moveTo(128 + Math.cos(a) * d, 128 + Math.sin(a) * d);
        c.lineTo(128 + Math.cos(a) * d + 14, 128 + Math.sin(a) * d + 6);
        c.stroke();
      }
    },
    [Math.round(amount * 40)],
  );

export const CellRoom: React.FC<{ t: number; lampSwing?: number; lamp?: number; moon?: number; hole?: number; bed?: boolean; ceiling?: boolean; bars?: boolean; frontWall?: boolean }> = ({ t, lampSwing = 0.04, lamp = 1, moon = 0.5, hole = 0, bed = true, ceiling = true, bars = true, frontWall = false }) => {
  const wall = usePbrMat("brushed_concrete", [2, 2], "#b9b0a2");
  const floor = usePbrMat("anti_slip_concrete", [3, 4], "#8d8a86");
  const metal = useBasic("#3b4048", 0.4, 0.7);
  const scrape = useScrape(hole);
  const sw = Math.sin(t * 1.6) * lampSwing;
  return (
    <group>
      <Slab p={[0, -0.05, 0]} s={[3.2, 0.1, 4.4]} mat={floor} />
      {/* back wall with window hole (window: x[-0.35,0.35], y[2.0,2.6]) */}
      <Slab p={[-0.95, 1.5, -2.1]} s={[1.3, 3, 0.2]} mat={wall} />
      <Slab p={[0.95, 1.5, -2.1]} s={[1.3, 3, 0.2]} mat={wall} />
      <Slab p={[0, 1.0, -2.1]} s={[0.6, 2.0, 0.2]} mat={wall} />
      <Slab p={[0, 2.8, -2.1]} s={[0.6, 0.4, 0.2]} mat={wall} />
      {[-0.2, 0, 0.2].map((x) => (
        <Cyl key={x} p={[x, 2.3, -2.05]} r={0.02} h={0.6} color="#2a2e34" metal={0.8} rough={0.3} />
      ))}
      <Slab p={[-1.6, 1.5, 0]} s={[0.2, 3, 4.4]} mat={wall} />
      <Slab p={[1.6, 1.5, 0]} s={[0.2, 3, 4.4]} mat={wall} />
      {ceiling && <Slab p={[0, 3.05, 0]} s={[3.4, 0.1, 4.4]} mat={wall} shadow={false} />}
      {frontWall && <Slab p={[0, 1.5, 2.1]} s={[3.4, 3, 0.2]} mat={wall} />}
      {bars &&
        Array.from({ length: 13 }, (_, i) => <Cyl key={i} p={[-1.44 + i * 0.24, 1.5, 2.15]} r={0.025} h={3} color="#30353c" metal={0.8} rough={0.35} />)}
      {/* scraped patch low on the back wall, right of centre */}
      {hole > 0 && (
        <mesh position={[0.7, 0.45, -1.995]}>
          <planeGeometry args={[0.9, 0.9]} />
          <meshStandardMaterial map={scrape} transparent depthWrite={false} roughness={1} />
        </mesh>
      )}
      {/* moonlight through the window */}
      {moon > 0 && (
        <>
          <Shaft p={[0.15, 1.6, -1.2]} rot={[-0.9, 0, 0.12]} top={0.3} bottom={0.7} len={2.4} color="#9fc4ff" opacity={0.3 * moon} />
          <SpotAt p={[0.2, 2.6, -3.2]} at={[0, 0, 0.5]} angle={0.35} intensity={60 * moon} distance={10} color="#8fb6ff" />
          <mesh position={[0, 2.3, -2.25]}>
            <planeGeometry args={[0.7, 0.6]} />
            <meshBasicMaterial color={new THREE.Color("#8fb3e8").multiplyScalar(1.4 * moon + 0.2)} toneMapped={false} />
          </mesh>
        </>
      )}
      {/* hanging lamp */}
      <group position={[0, 3.0, 0]} rotation={[sw, 0, sw * 0.6]}>
        <Cyl p={[0, -0.35, 0]} r={0.008} h={0.7} color="#111" />
        <Cyl p={[0, -0.75, 0]} r={0.06} r2={0.26} h={0.18} color="#2d3a2f" metal={0.4} rough={0.5} />
        {lamp > 0 && <Bulb p={[0, -0.86, 0]} color="#ffbf6b" intensity={9 * lamp} distance={9} size={0.06} shadow glow={8 * lamp} />}
        {lamp > 0 && <Shaft p={[0, -1.85, 0]} top={0.2} bottom={1.3} len={1.9} color="#ffcf8a" opacity={0.12 * lamp} />}
      </group>
      {bed && <Bunk p={[-1.05, 0, -0.7]} />}
      {/* steel toilet + sink */}
      <group position={[1.25, 0, -1.55]}>
        <Cyl p={[0, 0.22, 0]} r={0.2} r2={0.24} h={0.44} color="#c9ced3" metal={0.85} rough={0.25} />
        <Box p={[0.05, 0.85, -0.25]} s={[0.4, 0.2, 0.25]} color="#c9ced3" metal={0.85} rough={0.25} />
      </group>
      <mesh position={[1.45, 1.0, 0.9]} material={metal}>
        <boxGeometry args={[0.1, 0.05, 0.6]} />
      </mesh>
    </group>
  );
};

export const Bunk: React.FC<{ p: V3; blanket?: string; dummy?: boolean }> = ({ p, blanket = "#5d6b4c" }) => (
  <group position={p}>
    <Box p={[0, 0.42, 0]} s={[0.85, 0.06, 1.95]} color="#3d434b" metal={0.6} rough={0.5} />
    {[-0.9, 0.9].map((z) => [-0.38, 0.38].map((x) => <Cyl key={`${x}${z}`} p={[x, 0.21, z]} r={0.025} h={0.42} color="#3d434b" metal={0.6} rough={0.5} />))}
    <Box p={[0, 0.52, 0]} s={[0.8, 0.14, 1.9]} color="#d8d2c2" rough={1} />
    <Box p={[0, 0.62, -0.75]} s={[0.55, 0.12, 0.32]} color="#efeae0" rough={1} />
    <Box p={[0, 0.61, 0.25]} s={[0.84, 0.08, 1.4]} color={blanket} rough={1} />
  </group>
);

// ---------- generic interior shell (box room seen from inside) ----------
export const Room: React.FC<{ size: V3; wall: string; floor: string; wallColor?: string; floorColor?: string; per?: number; open?: ("front" | "ceiling")[] }> = ({ size, wall, floor, wallColor = "#fff", floorColor = "#fff", per = 3, open = ["front"] }) => {
  const [w, h, d] = size;
  const wm = usePbrMat(wall, [Math.max(1, w / per), Math.max(1, h / per)], wallColor);
  const sm = usePbrMat(wall, [Math.max(1, d / per), Math.max(1, h / per)], wallColor);
  const fm = usePbrMat(floor, [Math.max(1, w / per), Math.max(1, d / per)], floorColor);
  return (
    <group>
      <Slab p={[0, -0.05, 0]} s={[w, 0.1, d]} mat={fm} />
      <Slab p={[0, h / 2, -d / 2]} s={[w, h, 0.2]} mat={wm} />
      <Slab p={[-w / 2, h / 2, 0]} s={[0.2, h, d]} mat={sm} />
      <Slab p={[w / 2, h / 2, 0]} s={[0.2, h, d]} mat={sm} />
      {!open.includes("ceiling") && <Slab p={[0, h + 0.05, 0]} s={[w, 0.1, d]} mat={wm} shadow={false} />}
      {!open.includes("front") && <Slab p={[0, h / 2, d / 2]} s={[w, h, 0.2]} mat={wm} />}
    </group>
  );
};

// cell-door bars panel
export const Bars: React.FC<{ p: V3; w: number; h: number; rot?: number; n?: number }> = ({ p, w, h, rot = 0, n }) => {
  const k = n ?? Math.round(w / 0.16);
  return (
    <group position={p} rotation={[0, rot, 0]}>
      {Array.from({ length: k }, (_, i) => (
        <Cyl key={i} p={[-w / 2 + (i + 0.5) * (w / k), h / 2, 0]} r={0.022} h={h} color="#2f343b" metal={0.8} rough={0.35} seg={10} />
      ))}
      <Box p={[0, h - 0.05, 0]} s={[w, 0.08, 0.06]} color="#2f343b" metal={0.8} rough={0.35} />
      <Box p={[0, 0.9, 0]} s={[w, 0.05, 0.05]} color="#2f343b" metal={0.8} rough={0.35} />
    </group>
  );
};

// ---------- monitors for the control room ----------
export const useCctv = (i: number, t: number) =>
  useCanvas(
    256,
    160,
    (c) => {
      const g = c.createLinearGradient(0, 0, 0, 160);
      g.addColorStop(0, "#3a4a46");
      g.addColorStop(1, "#1a2422");
      c.fillStyle = g;
      c.fillRect(0, 0, 256, 160);
      // corridor / cell perspective
      c.strokeStyle = "rgba(190,230,210,0.5)";
      c.lineWidth = 2;
      const vx = 80 + rand(i * 3) * 100, vy = 50 + rand(i * 5) * 30;
      for (const [x, y] of [[0, 0], [256, 0], [0, 160], [256, 160]]) {
        c.beginPath();
        c.moveTo(x, y);
        c.lineTo(vx, vy);
        c.stroke();
      }
      for (let k = 0; k < 6; k++) {
        const x = (k / 6) * 256;
        c.beginPath();
        c.moveTo(x, 160);
        c.lineTo(vx + (x - vx) * 0.3, vy + (160 - vy) * 0.3);
        c.stroke();
      }
      // a tiny figure
      c.fillStyle = "rgba(220,240,230,0.85)";
      const fx = 60 + rand(i * 7) * 140;
      c.beginPath();
      c.arc(fx, 92, 9, 0, Math.PI * 2);
      c.fill();
      c.fillRect(fx - 6, 101, 12, 22);
      c.fillRect(fx - 4, 123, 2, 18);
      c.fillRect(fx + 2, 123, 2, 18);
      // scanlines
      c.fillStyle = "rgba(0,0,0,0.18)";
      for (let y = 0; y < 160; y += 3) c.fillRect(0, y, 256, 1);
      c.fillStyle = "#ff3b3b";
      c.beginPath();
      c.arc(16, 16, 6, 0, Math.PI * 2);
      c.fill();
      c.fillStyle = "#e8fff4";
      c.font = `bold 14px ${font}`;
      c.fillText(`CAM ${String(100 + i * 37).padStart(4, "0")}`, 28, 21);
      c.fillText(`02:${String(14 + Math.floor(t)).padStart(2, "0")}:${String(Math.floor((t * 60) % 60)).padStart(2, "0")}`, 168, 150);
    },
    [i, Math.floor(t * 4)],
  );

export const Monitor: React.FC<{ p: V3; i: number; t: number; w?: number }> = ({ p, i, t, w = 0.9 }) => {
  const m = useCctv(i, t);
  const h = w * 0.62;
  return (
    <group position={p}>
      <Box p={[0, 0, -0.06]} s={[w + 0.08, h + 0.08, 0.1]} color="#15181c" rough={0.4} metal={0.3} />
      <mesh position={[0, 0, 0.0]}>
        <planeGeometry args={[w, h]} />
        <meshBasicMaterial map={m} color={new THREE.Color(1.6, 1.6, 1.6)} toneMapped={false} />
      </mesh>
    </group>
  );
};

// ---------- heavy steel door with three bolts ----------
export const SteelDoor: React.FC<{ p: V3; locks: [number, number, number]; glow: [number, number, number] }> = ({ p, locks, glow }) => {
  const plate = usePbrMat("blue_metal_plate", [1, 2], "#c4cdd8", 0.5, 0.35);
  const frame = useBasic("#2a2e34", 0.45, 0.7);
  return (
    <group position={p}>
      <Slab p={[0, 1.25, 0]} s={[1.5, 2.5, 0.16]} mat={plate} />
      <Slab p={[-0.85, 1.35, 0]} s={[0.2, 2.9, 0.3]} mat={frame} />
      <Slab p={[0.85, 1.35, 0]} s={[0.2, 2.9, 0.3]} mat={frame} />
      <Slab p={[0, 2.7, 0]} s={[1.9, 0.2, 0.3]} mat={frame} />
      {/* rivets */}
      {Array.from({ length: 12 }, (_, i) => (
        <mesh key={i} position={[-0.62 + (i % 2) * 1.24, 0.25 + Math.floor(i / 2) * 0.4, 0.09]}>
          <sphereGeometry args={[0.025, 8, 6]} />
          <meshStandardMaterial color="#c0c8d0" metalness={0.9} roughness={0.3} />
        </mesh>
      ))}
      {/* small window */}
      <Box p={[0, 1.95, 0.085]} s={[0.4, 0.26, 0.02]} color="#0c1218" rough={0.1} metal={0.2} />
      {[0, 1, 2].map((k) => {
        const y = 0.75 + k * 0.5;
        const out = locks[k];
        return (
          <group key={k} position={[0, y, 0.12]}>
            <Box p={[0.35, 0, 0]} s={[0.42, 0.2, 0.1]} color="#2b2f36" metal={0.8} rough={0.35} />
            <Cyl p={[0.68 + out * 0.32, 0, 0]} rot={[0, 0, Math.PI / 2]} r={0.055} h={0.5} color="#d9dee4" metal={0.95} rough={0.2} />
            <mesh position={[0.2, 0, 0.06]}>
              <circleGeometry args={[0.035, 16]} />
              <meshBasicMaterial color={new THREE.Color(glow[k] > 0.5 ? "#ff3030" : "#30ff80").multiplyScalar(4)} toneMapped={false} />
            </mesh>
          </group>
        );
      })}
    </group>
  );
};

// ---------- chain link fence with barbed coil ----------
export const useChain = () =>
  useCanvas(128, 128, (c) => {
    c.clearRect(0, 0, 128, 128);
    c.strokeStyle = "#c9ced4";
    c.lineWidth = 5;
    for (let k = -2; k < 4; k++) {
      c.beginPath();
      c.moveTo(k * 64, 0);
      c.lineTo(k * 64 + 128, 128);
      c.moveTo(k * 64 + 128, 0);
      c.lineTo(k * 64, 128);
      c.stroke();
    }
  });

export const Fence: React.FC<{ p: V3; len: number; h?: number; rot?: number }> = ({ p, len, h = 5, rot = 0 }) => {
  const chain = useChain();
  const m = useMemo(() => {
    const tx = chain.clone();
    tx.wrapS = tx.wrapT = THREE.RepeatWrapping;
    tx.repeat.set(len / 0.5, h / 0.5);
    tx.needsUpdate = true;
    return new THREE.MeshStandardMaterial({ map: tx, alphaTest: 0.4, side: THREE.DoubleSide, metalness: 0.7, roughness: 0.4, color: "#b5bcc4" });
  }, [chain, len, h]);
  const coil = useMemo(() => {
    const pts: THREE.Vector3[] = [];
    for (let i = 0; i <= 600; i++) {
      const a = (i / 600) * Math.PI * 2 * (len / 0.35);
      pts.push(new THREE.Vector3(-len / 2 + (i / 600) * len, Math.sin(a) * 0.35, Math.cos(a) * 0.35));
    }
    return new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), 1200, 0.012, 4);
  }, [len]);
  return (
    <group position={p} rotation={[0, rot, 0]}>
      <mesh position={[0, h / 2, 0]} material={m} castShadow receiveShadow>
        <planeGeometry args={[len, h]} />
      </mesh>
      {Array.from({ length: Math.round(len / 3) + 1 }, (_, i) => (
        <Cyl key={i} p={[-len / 2 + i * 3, h / 2 + 0.2, 0]} r={0.05} h={h + 0.4} color="#6d747c" metal={0.8} rough={0.4} seg={10} />
      ))}
      <mesh geometry={coil} position={[0, h + 0.4, 0]}>
        <meshStandardMaterial color="#c8ced6" metalness={0.9} roughness={0.3} />
      </mesh>
    </group>
  );
};

// ---------- newspaper texture ----------
export const useNewspaper = (date: string) =>
  useCanvas(
    768,
    1024,
    (c) => {
      c.fillStyle = "#efe9dc";
      c.fillRect(0, 0, 768, 1024);
      c.fillStyle = "#1b1a1a";
      c.textAlign = "center";
      c.font = `900 82px Georgia, serif`;
      c.fillText("THE COAST TIMES", 384, 110);
      c.fillRect(30, 135, 708, 6);
      c.font = `900 60px ${font}`;
      c.fillText(date, 384, 192);
      c.fillRect(30, 205, 708, 3);
      c.font = `900 70px ${font}`;
      c.fillText("PRISON ESCAPE!", 384, 300);
      c.font = `600 34px ${font}`;
      c.fillText("Inmate 4127 vanished overnight", 384, 352);
      // photo block
      c.fillStyle = "#cfc7b6";
      c.fillRect(60, 390, 300, 260);
      c.fillStyle = "#3a3632";
      c.beginPath();
      c.arc(210, 490, 62, 0, Math.PI * 2);
      c.fill();
      c.fillRect(160, 548, 100, 102);
      c.fillStyle = "#efe9dc";
      c.beginPath();
      c.arc(210, 490, 54, 0, Math.PI * 2);
      c.fill();
      c.fillStyle = "#1b1a1a";
      c.fillRect(186, 478, 12, 12);
      c.fillRect(222, 478, 12, 12);
      // body text
      c.fillStyle = "rgba(30,30,30,0.55)";
      for (let i = 0; i < 26; i++) {
        const y = 400 + i * 23;
        if (y > 660 && y < 690) continue;
        c.fillRect(i < 12 ? 390 : 60, y, i < 12 ? 318 : 648 * (0.7 + rand(i) * 0.3), 9);
      }
    },
    [date],
  );

// soft round shadow blob (for floating figures)
export const Blob: React.FC<{ p: V3; r: number; o?: number }> = ({ p, r, o = 0.4 }) => {
  const m = useCanvas(64, 64, (c) => {
    const g = c.createRadialGradient(32, 32, 2, 32, 32, 32);
    g.addColorStop(0, "rgba(0,0,0,1)");
    g.addColorStop(1, "rgba(0,0,0,0)");
    c.fillStyle = g;
    c.fillRect(0, 0, 64, 64);
  });
  return (
    <mesh position={p} rotation={[-Math.PI / 2, 0, 0]}>
      <planeGeometry args={[r * 2, r * 2]} />
      <meshBasicMaterial map={m} transparent opacity={o} depthWrite={false} />
    </mesh>
  );
};

export { Model };
