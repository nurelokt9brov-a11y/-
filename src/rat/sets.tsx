import React from "react";
import * as THREE from "three";
import { Box, Bulb, Cyl, Shaft, Dust, usePlaster, usePlanks, useBrick, useSign, useTiles, rand, shade } from "./kit";

// Reusable 3D sets and props for the Hanoi rat story.

export const Officer = {
  outfit: "#efe6cf",
  outfit2: "#d9ccae",
  hat: "pith" as const,
  hatColor: "#e8dcbc",
  hair: "#3a2a1e",
  mustache: true,
  buttons: true,
};
export const Clerk = { outfit: "#3b4a6b", outfit2: "#2a3550", hat: "kepi" as const, hatColor: "#2d3b63", hair: "#2a1f18", tie: true };
export const Villager = { outfit: "#5a7f6a", outfit2: "#3f4f45", hat: "nonla" as const, hatColor: "#dcc58e", skin: "#f3e2c8" };
export const Villager2 = { outfit: "#9a5b3c", outfit2: "#5a3b2a", hat: "nonla" as const, hatColor: "#d6bd85", skin: "#f1dfc2" };
export const Catcher = { outfit: "#6b5a46", outfit2: "#4a3f33", hat: "cap" as const, hatColor: "#3d3a35", skin: "#f1dfc2", apron: "#8a7a5a" };
export const Lady = { outfit: "#b05a7a", outfit2: "#b05a7a", hat: "bun" as const, hair: "#3a2418", skin: "#fbf1e6" };

// Jar full of rat tails (glass cylinder + pink squiggles inside)
export const TailJar: React.FC<{ p: [number, number, number]; h?: number; fill?: number }> = ({ p, h = 0.45, fill = 0.8 }) => (
  <group position={p}>
    <Cyl p={[0, (h * fill) / 2, 0]} r={0.15} h={h * fill} color="#d98d93" rough={0.9} />
    {Array.from({ length: 7 }).map((_, i) => (
      <mesh key={i} position={[(rand(i) - 0.5) * 0.18, h * fill * rand(i + 9), 0.13]} rotation={[0, 0, rand(i * 3) * 3]}>
        <torusGeometry args={[0.035, 0.008, 6, 12, Math.PI * 1.3]} />
        <meshStandardMaterial color="#b9666e" />
      </mesh>
    ))}
    <Cyl p={[0, h / 2, 0]} r={0.165} h={h} color="#cfe8ef" rough={0.05} metal={0.1} opacity={0.28} />
    <Cyl p={[0, h + 0.02, 0]} r={0.17} h={0.04} color="#6b5a3e" />
  </group>
);

// Colonial office interior: plaster walls, wood floor, tall shuttered window, desk + lamp, shelves.
export const Office: React.FC<{ frame: number; night?: boolean; jars?: number; windowLight?: boolean }> = ({
  frame,
  night = true,
  jars = 6,
  windowLight = true,
}) => {
  const wall = usePlaster("#c9a77a", [3, 2]);
  const floor = usePlanks("#7a5232", [3, 3]);
  const sign = useSign(["1¢", "PER RAT"], { bg: "#efe2c2", fg: "#7a1d25", border: "#7a1d25", w: 512, h: 512 });
  return (
    <group>
      <hemisphereLight args={[night ? "#5c79b8" : "#bcd3ff", "#4a3320", night ? 0.35 : 0.8]} />
      {/* floor */}
      <mesh rotation={[-Math.PI / 2, 0, 0]} receiveShadow>
        <planeGeometry args={[12, 12]} />
        <meshStandardMaterial map={floor} roughness={0.7} />
      </mesh>
      {/* back wall with window opening */}
      <Box p={[-3.3, 2, -3]} s={[4.6, 4, 0.2]} map={wall} />
      <Box p={[3.3, 2, -3]} s={[4.6, 4, 0.2]} map={wall} />
      <Box p={[0, 3.55, -3]} s={[2, 0.9, 0.2]} map={wall} />
      <Box p={[0, 0.45, -3]} s={[2, 0.9, 0.2]} map={wall} />
      {/* window: night sky plane + shutters + bars */}
      <mesh position={[0, 2, -3.4]}>
        <planeGeometry args={[2.4, 2.6]} />
        <meshBasicMaterial color={night ? new THREE.Color("#2b4a8a").multiplyScalar(1.6) : new THREE.Color("#dff0ff").multiplyScalar(1.4)} toneMapped={false} />
      </mesh>
      {[-0.5, 0, 0.5].map((x) => (
        <Box key={x} p={[x, 2, -2.95]} s={[0.05, 2.2, 0.05]} color="#2a2220" metal={0.4} rough={0.5} />
      ))}
      <Box p={[-1.35, 2, -2.85]} s={[0.6, 2.3, 0.06]} color="#2f5d50" rot={[0, 0.9, 0]} />
      <Box p={[1.35, 2, -2.85]} s={[0.6, 2.3, 0.06]} color="#2f5d50" rot={[0, -0.9, 0]} />
      {/* side walls */}
      <Box p={[-5.5, 2, 0]} s={[0.2, 4, 7]} map={wall} />
      <Box p={[5.5, 2, 0]} s={[0.2, 4, 7]} map={wall} />
      {/* ceiling */}
      <Box p={[0, 4.05, 0]} s={[11, 0.1, 7]} color="#3b2a1e" />
      {/* moon / sky light through window */}
      <directionalLight
        position={[1.5, 5, -9]}
        intensity={night ? 1.4 : 2.5}
        color={night ? "#7fa2ff" : "#fff1d6"}
        castShadow
        shadow-mapSize={[2048, 2048]}
        shadow-camera-left={-6}
        shadow-camera-right={6}
        shadow-camera-top={6}
        shadow-camera-bottom={-6}
        shadow-bias={-0.0005}
      />
      {windowLight && <Shaft p={[0.3, 1.6, -1.2]} rot={[0.62, 0, 0.08]} top={0.9} bottom={1.6} len={4.2} color={night ? "#9db8ff" : "#fff0cc"} opacity={0.12} />}
      <Dust center={[0.2, 1.6, -1]} spread={[2, 2.4, 1.5]} frame={frame} n={50} />
      {/* ceiling fan + hanging bulb */}
      <Cyl p={[0, 3.75, 0]} r={0.02} h={0.6} color="#2a2220" />
      <Bulb p={[0, 3.3, 0.2]} color="#ffb35c" intensity={7} distance={9} size={0.07} shadow />
      <Cyl p={[0, 3.42, 0.2]} r={0.05} r2={0.22} h={0.18} color="#2f5d50" seg={20} />
      {/* desk */}
      <Box p={[0, 0.78, 0.4]} s={[2.6, 0.08, 1.1]} color="#5a3820" rough={0.5} />
      <Box p={[-1.1, 0.38, 0.4]} s={[0.25, 0.76, 1]} color="#4a2e1a" />
      <Box p={[1.1, 0.38, 0.4]} s={[0.25, 0.76, 1]} color="#4a2e1a" />
      <Box p={[0, 0.5, -0.05]} s={[2.2, 0.55, 0.06]} color="#4a2e1a" />
      {/* desk lamp */}
      <Cyl p={[0.95, 0.84, 0.5]} r={0.09} h={0.04} color="#c9a24a" metal={0.6} rough={0.35} />
      <Cyl p={[0.95, 1.0, 0.5]} r={0.015} h={0.32} color="#c9a24a" metal={0.6} rough={0.35} />
      <mesh position={[0.95, 1.18, 0.55]} rotation={[0.25, 0, 0]} castShadow>
        <cylinderGeometry args={[0.07, 0.17, 0.12, 20, 1, true]} />
        <meshStandardMaterial color="#2f6b4e" side={THREE.DoubleSide} roughness={0.4} />
      </mesh>
      <Bulb p={[0.95, 1.13, 0.58]} color="#ffc070" intensity={5} distance={5} size={0.045} shadow />
      {/* papers, stamp pad */}
      <Box p={[-0.4, 0.83, 0.55]} s={[0.42, 0.01, 0.3]} color="#efe7d4" rot={[0, 0.15, 0]} noShadow />
      <Box p={[-0.3, 0.835, 0.5]} s={[0.42, 0.01, 0.3]} color="#f4eedf" rot={[0, -0.1, 0]} noShadow />
      {/* shelves with jars of tails */}
      {[1.1, 1.9].map((y) => (
        <Box key={y} p={[-3.6, y, -2.7]} s={[2.4, 0.06, 0.4]} color="#4a2e1a" />
      ))}
      {Array.from({ length: jars }).map((_, i) => (
        <TailJar key={i} p={[-4.5 + (i % 4) * 0.55, i < 4 ? 1.13 : 1.93, -2.65]} h={0.42} />
      ))}
      {/* wall poster */}
      <mesh position={[3.2, 2.3, -2.88]}>
        <planeGeometry args={[1.1, 1.1]} />
        <meshStandardMaterial map={sign} roughness={0.9} />
      </mesh>
      {/* rug */}
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, 0.004, 1.6]} receiveShadow>
        <planeGeometry args={[3.2, 1.8]} />
        <meshStandardMaterial color="#7a2a2a" roughness={1} />
      </mesh>
    </group>
  );
};

// Colonial street at dusk: two rows of shophouses, balconies, lanterns, trees, cobbles.
export const Street: React.FC<{ frame: number; dusk?: boolean; len?: number }> = ({ frame, dusk = true, len = 7 }) => {
  const road = useTiles("#6f665a", "#776e61", [6, 24]);
  const walls = ["#d9b36e", "#c98d6a", "#a9c2b0", "#e0cfa2", "#b8a3c9", "#d6a05a", "#9fb6c9"];
  return (
    <group>
      <hemisphereLight args={[dusk ? "#7f93d6" : "#cfe0ff", "#5a4630", dusk ? 0.55 : 0.9]} />
      <directionalLight
        position={[-8, 7, -6]}
        intensity={dusk ? 2.2 : 3}
        color={dusk ? "#ffae6b" : "#fff3dc"}
        castShadow
        shadow-mapSize={[2048, 2048]}
        shadow-camera-left={-14}
        shadow-camera-right={14}
        shadow-camera-top={14}
        shadow-camera-bottom={-14}
        shadow-bias={-0.0005}
      />
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, 0, -10]} receiveShadow>
        <planeGeometry args={[30, 60]} />
        <meshStandardMaterial map={road} roughness={0.95} />
      </mesh>
      {/* sidewalks */}
      <Box p={[-3.2, 0.06, -10]} s={[1.6, 0.12, 60]} color="#9b9284" />
      <Box p={[3.2, 0.06, -10]} s={[1.6, 0.12, 60]} color="#9b9284" />
      {[-1, 1].map((side) =>
        Array.from({ length: len }).map((_, i) => {
          const z = 3 - i * 3.2;
          const h = 3.6 + rand(i * 7 + side) * 1.6;
          const col = walls[(i * 3 + (side > 0 ? 2 : 0)) % walls.length];
          const x = side * 5.2;
          return (
            <group key={`${side}-${i}`}>
              <Box p={[x, h / 2, z]} s={[3, h, 3.1]} color={col} rough={0.95} />
              {/* roof */}
              <Box p={[x, h + 0.1, z]} s={[3.3, 0.2, 3.3]} color={shade(col, -0.25)} />
              {/* shop opening (dark) + warm lit interior */}
              <mesh position={[x - side * 1.51, 1.1, z]} rotation={[0, -side * Math.PI / 2, 0]}>
                <planeGeometry args={[2, 2]} />
                <meshStandardMaterial color="#2a1a10" emissive="#ff9a40" emissiveIntensity={dusk ? 0.35 : 0.05} />
              </mesh>
              {/* upper windows with shutters */}
              {[-0.7, 0.7].map((dz) => (
                <group key={dz}>
                  <mesh position={[x - side * 1.51, 2.8, z + dz]} rotation={[0, -side * Math.PI / 2, 0]}>
                    <planeGeometry args={[0.6, 0.9]} />
                    <meshStandardMaterial
                      color="#1c1a20"
                      emissive="#ffb766"
                      emissiveIntensity={dusk && rand(i * 5 + dz * 10 + side) > 0.45 ? 1.6 : 0}
                      toneMapped={false}
                    />
                  </mesh>
                  <Box p={[x - side * 1.53, 2.8, z + dz - 0.42]} s={[0.04, 0.95, 0.22]} color="#2f6b55" />
                  <Box p={[x - side * 1.53, 2.8, z + dz + 0.42]} s={[0.04, 0.95, 0.22]} color="#2f6b55" />
                </group>
              ))}
              {/* balcony */}
              <Box p={[x - side * 1.75, 2.15, z]} s={[0.5, 0.08, 2.8]} color="#4b3a2c" />
              <Box p={[x - side * 1.98, 2.4, z]} s={[0.04, 0.45, 2.8]} color="#2a2220" />
              {/* awning */}
              <Box p={[x - side * 1.85, 1.95, z]} s={[0.7, 0.05, 2.6]} rot={[side * 0.35, 0, 0]} color={i % 2 ? "#a33a2e" : "#2e6a8a"} />
            </group>
          );
        }),
      )}
      {/* lantern posts */}
      {Array.from({ length: Math.ceil(len / 2) + 1 }).map((_, i) => {
        const z = 2 - i * 6;
        return (
          <group key={i}>
            {[-1, 1].map((side) => (
              <group key={side}>
                <Cyl p={[side * 2.55, 1.4, z]} r={0.05} h={2.8} color="#1f1f24" metal={0.5} rough={0.4} />
                <Box p={[side * 2.55, 2.85, z]} s={[0.22, 0.32, 0.22]} color="#1f1f24" emissive="#ffc77a" emissiveIntensity={dusk ? 0.6 : 0} />
                {dusk && i < 3 && <Bulb p={[side * 2.55, 2.85, z]} color="#ffb35c" intensity={5} distance={7} size={0.07} />}
              </group>
            ))}
          </group>
        );
      })}
      {/* trees */}
      {[[-3.4, -4], [3.4, -9], [-3.4, -14], [3.4, -1]].map(([x, z], i) => (
        <group key={i} position={[x, 0, z]}>
          <Cyl p={[0, 1.2, 0]} r={0.1} r2={0.07} h={2.4} color="#4a3626" />
          {[0, 1, 2, 3].map((k) => (
            <mesh key={k} position={[Math.sin(k * 2.1) * 0.5, 2.6 + (k % 2) * 0.4, Math.cos(k * 2.1) * 0.4]} castShadow>
              <icosahedronGeometry args={[0.65 + rand(k + i) * 0.2, 1]} />
              <meshStandardMaterial color={shade("#4f7a3a", rand(k * 3 + i) * 0.1 - 0.05)} flatShading roughness={1} />
            </mesh>
          ))}
        </group>
      ))}
      <Dust center={[0, 1.5, -2]} spread={[5, 3, 6]} frame={frame} n={40} color="#ffd9a0" />
    </group>
  );
};

// Brick sewer tunnel along -z with water channel, ledges, grates with light shafts.
export const Sewer: React.FC<{ frame: number; len?: number; lit?: "grate" | "lantern" }> = ({ frame, len = 30, lit = "grate" }) => {
  const brick = useBrick("#7a5a46", "#3a2c24", [8, 3], 5);
  const brickFloor = useBrick("#5a4a3e", "#2a221c", [2, 12], 9);
  const segs = Math.floor(len / 4);
  return (
    <group>
      <hemisphereLight args={["#4b6a8a", "#1a120c", 0.4]} />
      {/* arched tunnel: half cylinder shell */}
      <mesh position={[0, 0.6, -len / 2 + 3]} rotation={[Math.PI / 2, 0, 0]} receiveShadow>
        <cylinderGeometry args={[2.4, 2.4, len, 40, 1, true, -Math.PI / 2, Math.PI]} />
        <meshStandardMaterial map={brick} side={THREE.BackSide} roughness={0.9} />
      </mesh>
      <Box p={[-2.4, 0.3, -len / 2 + 3]} s={[0.1, 0.6, len]} map={brick} />
      <Box p={[2.4, 0.3, -len / 2 + 3]} s={[0.1, 0.6, len]} map={brick} />
      {/* ledges */}
      <Box p={[-1.6, 0.25, -len / 2 + 3]} s={[1.5, 0.5, len]} map={brickFloor} />
      <Box p={[1.6, 0.25, -len / 2 + 3]} s={[1.5, 0.5, len]} map={brickFloor} />
      {/* water */}
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, 0.08, -len / 2 + 3]} receiveShadow>
        <planeGeometry args={[1.8, len]} />
        <meshStandardMaterial color="#1d2b2a" roughness={0.08} metalness={0.6} />
      </mesh>
      {/* arches ribs */}
      {Array.from({ length: segs }).map((_, i) => (
        <mesh key={i} position={[0, 0.6, 2 - i * 4]}>
          <torusGeometry args={[2.35, 0.08, 6, 32, Math.PI]} />
          <meshStandardMaterial color="#5a3f30" roughness={0.9} />
        </mesh>
      ))}
      {/* pipes */}
      <Cyl p={[-2.1, 1.6, -len / 2 + 3]} r={0.09} h={len} rot={[Math.PI / 2, 0, 0]} color="#6b6f73" metal={0.6} rough={0.4} />
      {/* grates with light from the street */}
      {lit === "grate" &&
        Array.from({ length: Math.ceil(segs / 2) }).map((_, i) => {
          const z = 0 - i * 8;
          return (
            <group key={i}>
              <mesh position={[0, 3.02, z]} rotation={[Math.PI / 2, 0, 0]}>
                <planeGeometry args={[0.9, 0.9]} />
                <meshBasicMaterial color={new THREE.Color("#fff1d0").multiplyScalar(3)} toneMapped={false} />
              </mesh>
              <spotLight position={[0, 3, z]} target-position={[0, 0, z + 0.4]} angle={0.42} penumbra={0.6} intensity={10} distance={6} color="#ffe6b8" castShadow={i < 2} />
              <Shaft p={[0, 1.6, z]} top={0.45} bottom={1.1} len={2.9} color="#ffe6b8" opacity={0.09} />
              <Dust center={[0, 1.5, z]} spread={[1.2, 2.6, 1.2]} frame={frame} n={25} />
            </group>
          );
        })}
      {/* wall lanterns every 6 m (warm practicals, as in the references) */}
      {Array.from({ length: Math.ceil(len / 6) }).map((_, i) => (
        <Bulb key={`wl${i}`} p={[i % 2 ? 2.1 : -2.1, 1.5, -1 - i * 6]} color="#ffa24a" intensity={4} distance={6} size={0.05} />
      ))}
      {lit === "lantern" && (
        <>
          <Bulb p={[-1.2, 1.2, -1]} color="#ffb35c" intensity={8} distance={8} size={0.06} shadow />
          <Bulb p={[1.4, 1.2, -6]} color="#ffb35c" intensity={6} distance={8} size={0.06} />
        </>
      )}
      {/* far darkness glow */}
      <pointLight position={[0, 1.5, -len + 5]} color="#3a6a8a" intensity={3} distance={12} />
    </group>
  );
};

// Fancy bathroom: tiles, porcelain toilet, mirror, lamp
export const Bathroom: React.FC<{ frame: number; lid: number }> = ({ frame, lid }) => {
  const tiles = useTiles("#e9e3d6", "#2f5d6b", [6, 6]);
  const wall = useTiles("#d7e3e2", "#c3d4d3", [5, 4]);
  return (
    <group>
      <hemisphereLight args={["#ffe7c7", "#3a3530", 0.6]} />
      <mesh rotation={[-Math.PI / 2, 0, 0]} receiveShadow>
        <planeGeometry args={[8, 8]} />
        <meshStandardMaterial map={tiles} roughness={0.25} />
      </mesh>
      <Box p={[0, 2, -2]} s={[8, 4, 0.2]} map={wall} rough={0.4} />
      <Box p={[-2.5, 2, 0]} s={[0.2, 4, 6]} map={wall} rough={0.4} />
      {/* gold wainscot line */}
      <Box p={[0, 1.1, -1.88]} s={[8, 0.06, 0.04]} color="#c9a24a" metal={0.8} rough={0.3} />
      {/* toilet */}
      <group position={[0.3, 0, -1.2]}>
        <Cyl p={[0, 0.22, 0]} r={0.2} r2={0.28} h={0.44} color="#f6f3ee" rough={0.15} />
        <mesh position={[0, 0.47, 0.12]} scale={[1, 0.35, 1.25]} castShadow>
          <sphereGeometry args={[0.3, 24, 16]} />
          <meshStandardMaterial color="#f6f3ee" roughness={0.12} />
        </mesh>
        <mesh position={[0, 0.52, 0.12]} rotation={[-Math.PI / 2, 0, 0]}>
          <circleGeometry args={[0.2, 24]} />
          <meshStandardMaterial color="#34505a" roughness={0.05} metalness={0.3} />
        </mesh>
        <Box p={[0, 0.85, -0.22]} s={[0.55, 0.55, 0.2]} color="#f6f3ee" rough={0.15} />
        {/* lid hinged at the back, opens up */}
        <group position={[0, 0.55, -0.12]} rotation={[-lid * 1.6, 0, 0]}>
          <mesh position={[0, 0, 0.27]} scale={[1, 0.08, 1.2]} castShadow>
            <sphereGeometry args={[0.27, 24, 12]} />
            <meshStandardMaterial color="#c9a24a" metalness={0.7} roughness={0.3} />
          </mesh>
        </group>
        {/* chain + pull */}
        <Cyl p={[0.22, 1.35, -0.25]} r={0.008} h={0.8} color="#c9a24a" metal={0.8} />
      </group>
      {/* mirror + sconces */}
      <Box p={[-1.3, 1.9, -1.88]} s={[0.8, 1.0, 0.04]} color="#c9a24a" metal={0.8} rough={0.3} />
      <Box p={[-1.3, 1.9, -1.85]} s={[0.66, 0.86, 0.02]} color="#9fb4bd" metal={1} rough={0.05} />
      <Bulb p={[-0.7, 2.1, -1.7]} color="#ffc27a" intensity={4} distance={6} size={0.05} shadow />
      <Bulb p={[-1.9, 2.1, -1.7]} color="#ffc27a" intensity={3} distance={6} size={0.05} />
      <Box p={[1.6, 1.3, -1.85]} s={[0.05, 2.6, 0.05]} color="#c9a24a" metal={0.8} rough={0.3} />
      <directionalLight position={[3, 5, 4]} intensity={0.8} color="#ffe1b8" castShadow shadow-mapSize={[1024, 1024]} />
    </group>
  );
};

// Rice fields at dusk with a bamboo hut and cages (the rat farm)
export const Farm: React.FC<{ frame: number; cages?: boolean }> = ({ frame, cages = true }) => {
  const thatch = usePlanks("#a8874e", [1, 2], 11);
  return (
    <group>
      <hemisphereLight args={["#7d8fd0", "#3a3020", 0.6]} />
      <directionalLight
        position={[-10, 4, -12]}
        intensity={2.6}
        color="#ff9a55"
        castShadow
        shadow-mapSize={[2048, 2048]}
        shadow-camera-left={-12}
        shadow-camera-right={12}
        shadow-camera-top={12}
        shadow-camera-bottom={-12}
        shadow-bias={-0.0005}
      />
      {/* sun disc */}
      <mesh position={[-30, 6, -60]}>
        <circleGeometry args={[3.2, 32]} />
        <meshBasicMaterial color={new THREE.Color("#ffb070").multiplyScalar(3)} toneMapped={false} />
      </mesh>
      {/* ground + paddies (reflective water strips) */}
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, 0, -20]} receiveShadow>
        <planeGeometry args={[80, 80]} />
        <meshStandardMaterial color="#5f6b35" roughness={1} />
      </mesh>
      {Array.from({ length: 6 }).map((_, i) => (
        <group key={i}>
          <mesh rotation={[-Math.PI / 2, 0, 0]} position={[-8 + (i % 3) * 6.5, 0.02, -8 - Math.floor(i / 3) * 7]}>
            <planeGeometry args={[5.6, 5.8]} />
            <meshStandardMaterial color="#8fa6c9" roughness={0.05} metalness={0.7} />
          </mesh>
          {Array.from({ length: 30 }).map((_, k) => (
            <mesh key={k} position={[-8 + (i % 3) * 6.5 + (rand(k + i * 40) - 0.5) * 5, 0.15, -8 - Math.floor(i / 3) * 7 + (rand(k * 3 + i) - 0.5) * 5]}>
              <coneGeometry args={[0.06, 0.32, 4]} />
              <meshStandardMaterial color="#8fbf4a" roughness={1} />
            </mesh>
          ))}
        </group>
      ))}
      {/* hut */}
      <group position={[2.5, 0, -3]}>
        <Box p={[0, 1, 0]} s={[3, 2, 2.4]} color="#9a7a4e" rough={1} />
        <mesh position={[0, 2.55, 0]} rotation={[0, Math.PI / 4, 0]} castShadow>
          <coneGeometry args={[2.6, 1.3, 4]} />
          <meshStandardMaterial map={thatch} color="#c7a462" roughness={1} />
        </mesh>
        <mesh position={[-1.51, 0.9, 0.2]} rotation={[0, -Math.PI / 2, 0]}>
          <planeGeometry args={[0.9, 1.6]} />
          <meshStandardMaterial color="#1a1008" emissive="#ff9a40" emissiveIntensity={0.5} />
        </mesh>
        <Bulb p={[-1.8, 1.9, 0.9]} color="#ffb35c" intensity={5} distance={7} size={0.07} />
      </group>
      {/* palms / trees in distance */}
      {Array.from({ length: 9 }).map((_, i) => (
        <group key={i} position={[-20 + i * 5 + rand(i) * 2, 0, -24 - rand(i * 3) * 8]}>
          <Cyl p={[0, 2, 0]} r={0.12} r2={0.08} h={4} color="#4a3626" />
          <mesh position={[0, 4.1, 0]} castShadow>
            <icosahedronGeometry args={[1.3, 1]} />
            <meshStandardMaterial color="#35562e" flatShading roughness={1} />
          </mesh>
        </group>
      ))}
      {/* cages */}
      {cages &&
        Array.from({ length: 8 }).map((_, i) => {
          const x = -2.6 + (i % 4) * 1.25, z = -0.4 - Math.floor(i / 4) * 1.3, y = (i % 2) * 0;
          return (
            <group key={i} position={[x, y, z]}>
              <Box p={[0, 0.03, 0]} s={[1.05, 0.06, 0.85]} color="#6b4a2a" />
              <Box p={[0, 0.82, 0]} s={[1.05, 0.06, 0.85]} color="#6b4a2a" />
              {Array.from({ length: 8 }).map((__, k) => (
                <Box key={k} p={[-0.5 + k * 0.143, 0.42, 0.42]} s={[0.025, 0.8, 0.025]} color="#3a2a1a" noShadow />
              ))}
              {[-0.5, 0.5].map((dx) => (
                <Box key={dx} p={[dx, 0.42, 0]} s={[0.05, 0.8, 0.85]} color="#5a3c22" />
              ))}
            </group>
          );
        })}
    </group>
  );
};
