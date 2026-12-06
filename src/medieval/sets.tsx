import React from "react";
import { Sky } from "../ghost/assets";
import { Ground } from "../mystery/land";
import { Far } from "../mystery/sea";
import { usePbrMat, Slab } from "../prison/sets";
import { House, WoodFence, Tree, Haystack, Barrel, Cloud, Sun, Water, Flame } from "./props";
import { std } from "./toon";

type V3 = [number, number, number];
export type TimeOfDay = "dawn" | "day" | "sunset" | "night";

const SKY: Record<TimeOfDay, { hdri: string; sun: string; sunI: number; amb: string; ambI: number; fog: string; bg: number; rot: number }> = {
  dawn: { hdri: "qwantani_sunrise_puresky", sun: "#ffc890", sunI: 2.4, amb: "#ffe0c8", ambI: 0.55, fog: "#e9cdb0", bg: 0.75, rot: 1.2 },
  day: { hdri: "kloofendal_48d_partly_cloudy_puresky", sun: "#fff2dc", sunI: 2.6, amb: "#ffffff", ambI: 0.7, fog: "#cfe2f0", bg: 0.9, rot: 0 },
  sunset: { hdri: "qwantani_dusk_2_puresky", sun: "#ff9a5a", sunI: 2.2, amb: "#ffc8a8", ambI: 0.5, fog: "#e8a888", bg: 0.8, rot: 2.4 },
  night: { hdri: "qwantani_night_puresky", sun: "#8aa8ff", sunI: 0.7, amb: "#6a80c0", ambI: 0.45, fog: "#1c2440", bg: 0.6, rot: 0 },
};

// sky + sun + ambient for outdoor shots
export const Outdoor: React.FC<{ time: TimeOfDay; sunDir?: V3; shadowR?: number; children?: React.ReactNode }> = ({ time, sunDir = [-10, 12, 8], shadowR = 14, children }) => {
  const k = SKY[time];
  return (
    <>
      <Far far={900} />
      <Sky id={k.hdri} intensity={time === "night" ? 0.35 : 0.65} bg={k.bg} rotation={k.rot} />
      <directionalLight position={sunDir} intensity={k.sunI} color={k.sun} castShadow shadow-mapSize={[2048, 2048]} shadow-camera-left={-shadowR} shadow-camera-right={shadowR} shadow-camera-top={shadowR} shadow-camera-bottom={-shadowR} shadow-camera-far={120} shadow-bias={-0.0004} />
      <ambientLight intensity={k.ambI} color={k.amb} />
      <hemisphereLight args={[k.amb, "#8a7050", 0.25]} />
      {children}
    </>
  );
};

export const fogFor = (time: TimeOfDay, near = 18, far = 110): [string, number, number] => [SKY[time].fog, near, far];

// village street: houses both sides, fences, trees, hay, barrels
export const Village: React.FC<{ t: number; lit?: number; ground?: string }> = ({ t, lit = 0, ground = "muddy_tracks" }) => (
  <>
    <Ground id={ground} color="#c8b090" repeat={70} amp={0.15} flat={16} />
    <House p={[-5.2, 0, -4]} rot={0.5} lit={lit} />
    <House p={[5.6, 0, -6]} rot={-0.6} wall="#e8d6b4" roof="#b8944a" lit={lit} />
    <House p={[-6.5, 0, -13]} rot={0.3} wall="#f0e4cc" lit={lit} />
    <House p={[4.5, 0, -16]} rot={-0.2} s={1.1} lit={lit} />
    <House p={[-1.5, 0, -20]} rot={0.05} s={1.1} wall="#e4d2ae" lit={lit} />
    <WoodFence a={[1.8, 0, -2.5]} len={4.5} rot={-0.15} />
    <WoodFence a={[-8.5, 0, -1]} len={4} rot={0.1} />
    <Haystack p={[3.2, 0, -3.6]} s={0.9} />
    <Haystack p={[-3.3, 0, -8.5]} s={0.8} />
    <Barrel p={[-2.6, 0, -1.6]} />
    <Barrel p={[-2.1, 0, -2.0]} s={0.9} />
    {[[-10, -8, 1.2], [9, -10, 1.3], [-12, -18, 1.5], [11, -22, 1.6], [0, -30, 1.8], [-6, -28, 1.4], [7, -30, 1.5]].map(([x, z, s], i) => (
      <Tree key={i} p={[x, 0, z]} s={s} t={t} color={i % 2 ? "#5f9a3e" : "#6aa84a"} />
    ))}
  </>
);

// inside the family hut
export const Hut: React.FC<{ t: number; fire?: number; window?: number; night?: boolean }> = ({ t, fire = 1, window = 1, night }) => {
  const wall = usePbrMat("clay_plaster", [3, 1.5], "#e8d2b0");
  const floor = usePbrMat("brown_mud", [3, 3], "#b89878");
  const beam = std("#5a3a22");
  return (
    <>
      <ambientLight intensity={night ? 0.18 : 0.45} color={night ? "#5a6aa0" : "#ffe2c4"} />
      <hemisphereLight args={["#ffe8d0", "#6a5040", night ? 0.1 : 0.25]} />
      <Slab p={[0, -0.05, 0]} s={[8, 0.1, 7]} mat={floor} />
      <Slab p={[0, 1.6, -3]} s={[8, 3.2, 0.2]} mat={wall} />
      <Slab p={[-3.6, 1.6, 0]} s={[0.2, 3.2, 7]} mat={wall} />
      <Slab p={[3.6, 1.6, 0]} s={[0.2, 3.2, 7]} mat={wall} />
      <Slab p={[0, 3.25, 0]} s={[8, 0.1, 7]} mat={wall} shadow={false} />
      {[-2.4, -0.8, 0.8, 2.4].map((x) => (
        <mesh key={x} position={[x, 3.05, 0]} material={beam}>
          <boxGeometry args={[0.2, 0.22, 7]} />
        </mesh>
      ))}
      {[-3.45, 3.45].map((x) => (
        <mesh key={x} position={[x, 1.6, -2.85]} material={beam}>
          <boxGeometry args={[0.18, 3.2, 0.18]} />
        </mesh>
      ))}
      {/* small window with morning light */}
      <group position={[1.4, 1.9, -2.88]}>
        <mesh material={beam}>
          <boxGeometry args={[0.8, 0.7, 0.06]} />
        </mesh>
        <mesh position={[0, 0, 0.04]}>
          <planeGeometry args={[0.62, 0.52]} />
          <meshBasicMaterial color={night ? "#1a2244" : "#ffe4b0"} toneMapped={false} />
        </mesh>
      </group>
      {window > 0 && !night && (
        <spotLight position={[1.4, 2.0, -3.6]} target-position={[0.2, 0, 0.8]} angle={0.45} penumbra={0.7} intensity={40 * window} distance={12} color="#ffd6a0" castShadow shadow-mapSize={[1024, 1024]} />
      )}
      {/* hearth */}
      <group position={[-2.6, 0, -2.2]}>
        {Array.from({ length: 8 }, (_, i) => (
          <mesh key={i} position={[Math.cos((i / 8) * 6.28) * 0.45, 0.07, Math.sin((i / 8) * 6.28) * 0.45]} material={std("#7a7268")}>
            <dodecahedronGeometry args={[0.11, 0]} />
          </mesh>
        ))}
        {fire > 0 && <Flame p={[0, 0.05, 0]} t={t} s={0.9 * fire} light={5 * fire} />}
      </group>
      {/* pots and shelf */}
      <mesh position={[-1.2, 1.6, -2.8]} material={beam}>
        <boxGeometry args={[1.4, 0.06, 0.3]} />
      </mesh>
      {[-1.7, -1.3, -0.9].map((x, i) => (
        <mesh key={x} position={[x, 1.75, -2.78]} material={std(["#a86a3a", "#8a7a5a", "#b88050"][i])}>
          <cylinderGeometry args={[0.1, 0.08, 0.24, 14]} />
        </mesh>
      ))}
      <Barrel p={[2.8, 0, -2.4]} s={0.9} />
    </>
  );
};

// wheat field with the village far behind
export const FieldBG: React.FC<{ t: number }> = ({ t }) => (
  <>
    <Ground id="sparse_grass" color="#a8b070" repeat={60} amp={0.1} flat={20} />
    <House p={[-14, 0, -30]} rot={0.3} />
    <House p={[-7, 0, -34]} rot={-0.2} wall="#e8d6b4" />
    {[[-22, -26, 1.6], [12, -34, 1.8], [20, -28, 1.5], [26, -40, 2], [-30, -40, 2]].map(([x, z, s], i) => (
      <Tree key={i} p={[x, 0, z]} s={s} t={t} />
    ))}
    {[[-30, 30, -60, 3], [18, 34, -70, 4], [50, 40, -80, 3.5]].map(([x, y, z, s], i) => (
      <Cloud key={i} p={[x + t * 0.4, y, z]} s={s} />
    ))}
  </>
);

// river with grassy banks
export const RiverBG: React.FC<{ t: number }> = ({ t }) => {
  const bank = usePbrMat("leafy_grass", [8, 8], "#b8c890");
  return (
    <>
      <Water t={t} y={0} size={80} color="#3d9fd0" />
      <mesh position={[-9, -0.4, 0]} rotation={[0, 0, -0.08]} material={bank} receiveShadow>
        <boxGeometry args={[12, 1, 80]} />
      </mesh>
      <mesh position={[9.5, -0.4, 0]} rotation={[0, 0, 0.08]} material={bank} receiveShadow>
        <boxGeometry args={[12, 1, 80]} />
      </mesh>
      {[[-5.5, -6, 1.4], [-6.5, 2, 1.2], [6, -8, 1.5], [6.5, -1, 1.2], [-6, -16, 1.6], [7, -18, 1.7]].map(([x, z, s], i) => (
        <Tree key={i} p={[x, 0.1, z]} s={s} t={t} color={i % 2 ? "#5f9a3e" : "#4f8a36"} />
      ))}
      {Array.from({ length: 16 }, (_, i) => (
        <mesh key={i} position={[(i % 2 ? 3.4 : -3.3) + Math.sin(i) * 0.3, 0.25, -12 + i * 1.6]} rotation={[0, 0, (i % 3 - 1) * 0.2]} material={std("#5a8a3a")}>
          <cylinderGeometry args={[0.02, 0.03, 0.7, 5]} />
        </mesh>
      ))}
    </>
  );
};

// barber's room
export const BarberRoom: React.FC<{ t: number }> = ({ t }) => {
  const wall = usePbrMat("painted_plaster_wall", [3, 1.5], "#e8dcc4");
  const floor = usePbrMat("wood_floor_worn", [3, 3], "#c8a888");
  const wood = std("#6a4428");
  return (
    <>
      <ambientLight intensity={0.55} color="#ffe8d0" />
      <hemisphereLight args={["#fff0e0", "#6a5040", 0.3]} />
      <directionalLight position={[3, 6, 5]} intensity={1.6} color="#fff0dc" castShadow shadow-mapSize={[2048, 2048]} shadow-camera-left={-6} shadow-camera-right={6} shadow-camera-top={6} shadow-camera-bottom={-6} />
      <Slab p={[0, -0.05, 0]} s={[8, 0.1, 7]} mat={floor} />
      <Slab p={[0, 1.6, -3]} s={[8, 3.2, 0.2]} mat={wall} />
      <Slab p={[-3.6, 1.6, 0]} s={[0.2, 3.2, 7]} mat={wall} />
      <Slab p={[3.6, 1.6, 0]} s={[0.2, 3.2, 7]} mat={wall} />
      {/* shelf with tools and jars */}
      <mesh position={[1.4, 1.7, -2.8]} material={wood}>
        <boxGeometry args={[2.2, 0.06, 0.3]} />
      </mesh>
      {[0.6, 1.0, 1.4, 1.8, 2.2].map((x, i) => (
        <mesh key={x} position={[x, 1.86, -2.78]} material={std(["#5a8aa8", "#a86a3a", "#7aa05a", "#c8a050", "#8a5aa0"][i])}>
          <cylinderGeometry args={[0.08, 0.08, 0.26, 12]} />
        </mesh>
      ))}
      {/* striped barber pole */}
      {Array.from({ length: 8 }, (_, i) => (
        <mesh key={i} position={[-3.0, 0.9 + i * 0.18, -2.7]} material={std(i % 2 ? "#d83a3a" : "#f4f0e8")}>
          <cylinderGeometry args={[0.08, 0.08, 0.18, 14]} />
        </mesh>
      ))}
      {/* small mirror */}
      <mesh position={[-0.6, 1.9, -2.88]} material={wood}>
        <boxGeometry args={[0.7, 0.9, 0.05]} />
      </mesh>
      <mesh position={[-0.6, 1.9, -2.85]}>
        <planeGeometry args={[0.58, 0.78]} />
        <meshToonMaterial color="#b8d0dc" />
      </mesh>
      <Sun p={[0, 0, -50]} s={0} />
      {t < 0 && null}
    </>
  );
};
