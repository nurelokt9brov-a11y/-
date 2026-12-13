import React, { useMemo } from "react";
import * as THREE from "three";
import { std, OUTLINE } from "../medieval/toon";

// Night street for the "3:00 AM" story: navy sky, dark facades with warm lit windows, sodium street lamps,
// wet asphalt, frozen raindrops hanging in the air. Toon-shaded to match the hero.
type V3 = [number, number, number];

const facadeTex = (seed: number, cols: number, rows: number) => {
  const cv = document.createElement("canvas");
  cv.width = 256;
  cv.height = 512;
  const c = cv.getContext("2d")!;
  let s = seed * 9301 + 49297;
  const r = () => ((s = (s * 9301 + 49297) % 233280) / 233280);
  c.fillStyle = ["#202842", "#252c47", "#1c2238", "#2a2f4a"][seed % 4];
  c.fillRect(0, 0, 256, 512);
  const w = 256 / cols, h = 512 / rows;
  for (let i = 0; i < cols; i++)
    for (let j = 0; j < rows; j++) {
      const lit = r() > 0.62;
      c.fillStyle = lit ? (r() > 0.3 ? "#ffc874" : "#ffe3a6") : "#121828";
      c.fillRect(i * w + w * 0.22, j * h + h * 0.2, w * 0.56, h * 0.55);
      if (lit) {
        c.fillStyle = "rgba(0,0,0,0.25)";
        c.fillRect(i * w + w * 0.22, j * h + h * 0.2 + h * 0.36, w * 0.56, h * 0.04);
      }
    }
  const t = new THREE.CanvasTexture(cv);
  t.colorSpace = THREE.SRGBColorSpace;
  return t;
};

const Building: React.FC<{ p: V3; w: number; d: number; h: number; seed: number }> = ({ p, w, d, h, seed }) => {
  const mats = useMemo(() => {
    const tex = facadeTex(seed, Math.max(2, Math.round(d / 1.6)), Math.max(3, Math.round(h / 2.6)));
    const lit = new THREE.MeshBasicMaterial({ map: tex, toneMapped: true });
    const side = std("#1a2036");
    return [lit, lit, side, side, lit, lit];
  }, [seed, d, h]);
  return (
    <group position={[p[0], p[1] + h / 2, p[2]]}>
      <mesh material={mats}>
        <boxGeometry args={[w, h, d]} />
      </mesh>
    </group>
  );
};

const Lamp: React.FC<{ p: V3; dir: number }> = ({ p, dir }) => (
  <group position={p}>
    <mesh position={[0, 2.1, 0]} material={std("#1c1f2a")}>
      <cylinderGeometry args={[0.05, 0.07, 4.2, 10]} />
    </mesh>
    <mesh position={[dir * 0.35, 4.15, 0]} rotation={[0, 0, Math.PI / 2]} material={std("#1c1f2a")}>
      <cylinderGeometry args={[0.035, 0.035, 0.7, 8]} />
    </mesh>
    <mesh position={[dir * 0.7, 4.08, 0]}>
      <boxGeometry args={[0.45, 0.08, 0.22]} />
      <meshBasicMaterial color="#ffd9a0" toneMapped={false} />
    </mesh>
    <pointLight position={[dir * 0.7, 3.9, 0]} color="#ffb067" intensity={26} distance={11} decay={1.6} castShadow shadow-mapSize={[1024, 1024]} />
    {/* light pool on the ground */}
    <mesh position={[dir * 0.7, 0.012, 0]} rotation={[-Math.PI / 2, 0, 0]}>
      <circleGeometry args={[2.2, 40]} />
      <meshBasicMaterial color="#ffb067" transparent opacity={0.13} depthWrite={false} />
    </mesh>
  </group>
);

// frozen rain: instanced thin streaks, deterministic
export const FrozenRain: React.FC<{ n?: number; box?: [V3, V3]; fall?: number; avoid?: [V3, number] }> = ({ n = 1800, box = [[-5, 0, -4], [5, 6, 14]], fall = 0, avoid }) => {
  const mesh = useMemo(() => {
    const g = new THREE.CapsuleGeometry(0.006, 0.09, 2, 6);
    const m = new THREE.MeshBasicMaterial({ color: "#bcd0ff", transparent: true, opacity: 0.85, toneMapped: false });
    const im = new THREE.InstancedMesh(g, m, n);
    return im;
  }, [n]);
  useMemo(() => {
    let s = 12345;
    const r = () => ((s = (s * 16807) % 2147483647) / 2147483647);
    const o = new THREE.Object3D();
    const [a, b] = box;
    for (let i = 0; i < n; i++) {
      const y0 = a[1] + r() * (b[1] - a[1]);
      let y = y0 - fall * 9;
      const span = b[1] - a[1];
      y = a[1] + ((((y - a[1]) % span) + span) % span);
      o.position.set(a[0] + r() * (b[0] - a[0]), y, a[2] + r() * (b[2] - a[2]));
      if (avoid && o.position.distanceTo(new THREE.Vector3(...avoid[0])) < avoid[1]) o.position.y = -50;
      o.rotation.set(0.05, 0, 0.05);
      o.updateMatrix();
      mesh.setMatrixAt(i, o.matrix);
    }
    mesh.instanceMatrix.needsUpdate = true;
  }, [fall, mesh, JSON.stringify(avoid)]);
  return <primitive object={mesh} />;
};

export const NightStreet: React.FC<{ rain?: boolean; fall?: number; avoid?: [V3, number] }> = ({ rain = true, fall = 0, avoid }) => {
  const blds = useMemo(() => {
    const out: { p: V3; w: number; d: number; h: number; seed: number }[] = [];
    let s = 7;
    const r = () => ((s = (s * 16807) % 2147483647) / 2147483647);
    for (const side of [-1, 1]) {
      let z = -6;
      let k = 0;
      while (z < 40) {
        const d = 3 + r() * 3.5;
        out.push({ p: [side * 7.2, 0, z + d / 2], w: 3, d, h: 8 + r() * 16, seed: k * 2 + (side > 0 ? 1 : 0) + 3 });
        z += d + 0.2;
        k++;
      }
    }
    return out;
  }, []);
  return (
    <group>
      <ambientLight color="#4a5a9a" intensity={0.55} />
      <hemisphereLight args={["#3a4a8a", "#120f18", 0.6]} />
      {/* cool moon rim from behind */}
      <directionalLight position={[3, 8, 14]} color="#9fb4ff" intensity={0.9} />
      {/* road + sidewalks */}
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, 0, 15]} receiveShadow>
        <planeGeometry args={[11, 60]} />
        <meshStandardMaterial color="#1b1e28" roughness={0.8} metalness={0.0} />
      </mesh>
      {[-1, 1].map((sd) => (
        <group key={sd}>
          <mesh position={[sd * 4.2, 0.07, 15]} receiveShadow material={std("#2e3344")}>
            <boxGeometry args={[2.6, 0.14, 60]} />
          </mesh>
          <mesh position={[sd * 2.88, 0.07, 15]} material={std("#3a3f52")}>
            <boxGeometry args={[0.12, 0.15, 60]} />
          </mesh>
        </group>
      ))}
      {/* lane dashes */}
      {Array.from({ length: 12 }).map((_, i) => (
        <mesh key={i} position={[0, 0.006, -3 + i * 4]} rotation={[-Math.PI / 2, 0, 0]}>
          <planeGeometry args={[0.14, 1.6]} />
          <meshBasicMaterial color="#8a8f9e" />
        </mesh>
      ))}
      {blds.map((b, i) => (
        <Building key={i} {...b} />
      ))}
      <Lamp p={[-3.3, 0.14, 1.2]} dir={1} />
      <Lamp p={[3.3, 0.14, 8]} dir={-1} />
      <Lamp p={[-3.3, 0.14, 15]} dir={1} />
      <Lamp p={[3.3, 0.14, 22]} dir={-1} />
      {rain && <FrozenRain fall={fall} avoid={avoid} />}
    </group>
  );
};

export const outline = OUTLINE;
