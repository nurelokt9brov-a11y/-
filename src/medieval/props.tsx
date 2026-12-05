import React, { useMemo } from "react";
import * as THREE from "three";
import { std, OUTLINE, INK } from "./toon";

// Cartoon props: cel-shaded primitives with black inverted-hull outlines, same look as the characters.
type V3 = [number, number, number];

// mesh + outline shell
export const O: React.FC<{ geo: React.ReactNode; color: string; p?: V3; r?: V3; s?: V3 | number; w?: number; noOutline?: boolean }> = ({ geo, color, p = [0, 0, 0], r = [0, 0, 0], s = 1, w = 1.06, noOutline }) => {
  const sc: V3 = typeof s === "number" ? [s, s, s] : s;
  return (
    <group position={p} rotation={r} scale={sc}>
      <mesh material={std(color)} castShadow receiveShadow>
        {geo}
      </mesh>
      {!noOutline && (
        <mesh material={OUTLINE} scale={w}>
          {geo}
        </mesh>
      )}
    </group>
  );
};

const ink = () => std(INK);

// ---------- animals ----------
export const Pig: React.FC<{ p: V3; rot?: number; t: number; s?: number; sleep?: boolean }> = ({ p, rot = 0, t, s = 1, sleep }) => {
  const pink = "#f2a7a8";
  const b = sleep ? Math.sin(t * 2) * 0.015 : Math.abs(Math.sin(t * 6)) * 0.01;
  return (
    <group position={p} rotation={[0, rot, 0]} scale={s}>
      <group position={[0, b, 0]}>
        <O geo={<sphereGeometry args={[0.3, 32, 20]} />} color={pink} p={[0, 0.36, 0]} s={[1, 0.82, 1.35]} />
        <O geo={<sphereGeometry args={[0.2, 28, 18]} />} color={pink} p={[0, 0.44, 0.42]} />
        <O geo={<cylinderGeometry args={[0.085, 0.095, 0.08, 20]} />} color="#e88f92" p={[0, 0.42, 0.6]} r={[Math.PI / 2, 0, 0]} />
        {[-0.03, 0.03].map((x) => (
          <mesh key={x} position={[x, 0.42, 0.645]} material={ink()}>
            <sphereGeometry args={[0.014, 8, 8]} />
          </mesh>
        ))}
        {[-0.08, 0.08].map((x) => (
          <group key={x}>
            <mesh position={[x, 0.5, 0.57]} material={ink()} scale={sleep ? [1, 0.25, 1] : 1}>
              <sphereGeometry args={[0.025, 10, 10]} />
            </mesh>
            <O geo={<coneGeometry args={[0.07, 0.12, 12]} />} color="#e88f92" p={[x * 1.5, 0.6, 0.38]} r={[-0.3, 0, x * 3]} />
          </group>
        ))}
        {[[-0.14, 0.2], [0.14, 0.2], [-0.14, -0.2], [0.14, -0.2]].map(([x, z], i) => (
          <O key={i} geo={<cylinderGeometry args={[0.045, 0.04, 0.22, 12]} />} color={pink} p={[x, 0.11, z]} />
        ))}
        <mesh position={[0, 0.42, -0.42]} rotation={[0.4, 0, 0]} material={std("#e88f92")}>
          <torusGeometry args={[0.04, 0.012, 6, 16, Math.PI * 1.6]} />
        </mesh>
      </group>
    </group>
  );
};

export const Rooster: React.FC<{ p: V3; rot?: number; t: number; crow?: number; s?: number }> = ({ p, rot = 0, t, crow = 0, s = 1 }) => {
  const head = crow * 0.7;
  return (
    <group position={p} rotation={[0, rot, 0]} scale={s}>
      <O geo={<sphereGeometry args={[0.16, 28, 18]} />} color="#c8622e" p={[0, 0.32, 0]} s={[0.9, 1, 1.2]} />
      {/* tail */}
      {[0, 1, 2].map((i) => (
        <O key={i} geo={<sphereGeometry args={[0.1, 16, 12]} />} color={["#1f3b2c", "#2b5a3c", "#173024"][i]} p={[0, 0.42 + i * 0.03, -0.17 - i * 0.02]} r={[0.9 + i * 0.25, 0, (i - 1) * 0.3]} s={[0.35, 1.6, 0.6]} />
      ))}
      <group position={[0, 0.42, 0.12]} rotation={[-head, 0, Math.sin(t * 30) * 0.08 * crow]}>
        <O geo={<sphereGeometry args={[0.09, 24, 16]} />} color="#e8a24a" p={[0, 0.1, 0.03]} />
        <O geo={<coneGeometry args={[0.03, 0.08, 10]} />} color="#f2c230" p={[0, 0.1 - crow * 0.01, 0.14]} r={[Math.PI / 2, 0, 0]} />
        {crow > 0.3 && <O geo={<coneGeometry args={[0.025, 0.06, 10]} />} color="#f2c230" p={[0, 0.06, 0.12]} r={[Math.PI / 2 + 0.6, 0, 0]} />}
        <O geo={<sphereGeometry args={[0.05, 12, 10]} />} color="#d72e2e" p={[0, 0.2, 0.02]} s={[0.5, 1, 1.4]} />
        <O geo={<sphereGeometry args={[0.025, 10, 8]} />} color="#d72e2e" p={[0, 0.04, 0.1]} s={[0.6, 1.4, 0.6]} />
        {[-1, 1].map((sd) => (
          <mesh key={sd} position={[sd * 0.065, 0.12, 0.07]} material={ink()}>
            <sphereGeometry args={[0.016, 10, 8]} />
          </mesh>
        ))}
      </group>
      {[-0.05, 0.05].map((x) => (
        <mesh key={x} position={[x, 0.1, 0]} material={std("#e8b030")}>
          <cylinderGeometry args={[0.012, 0.012, 0.2, 8]} />
        </mesh>
      ))}
    </group>
  );
};

// ---------- food & tools ----------
export const Bread: React.FC<{ p?: V3; r?: V3; s?: number; bite?: boolean }> = ({ p = [0, 0, 0], r = [0, 0, 0], s = 1, bite }) => (
  <group position={p} rotation={r} scale={s}>
    <O geo={<sphereGeometry args={[0.09, 24, 16]} />} color="#b97a3a" s={[1.3, 0.7, 0.9]} />
    {bite && <O geo={<sphereGeometry args={[0.04, 12, 10]} />} color="#e8d0a0" p={[0.11, 0.01, 0]} />}
    {[-0.04, 0, 0.04].map((x) => (
      <mesh key={x} position={[x, 0.058, 0]} rotation={[0, 0, 0.5]} material={std("#7a4a1e")}>
        <boxGeometry args={[0.008, 0.008, 0.08]} />
      </mesh>
    ))}
  </group>
);

export const Mug: React.FC<{ p?: V3; r?: V3; s?: number; foam?: boolean }> = ({ p = [0, 0, 0], r = [0, 0, 0], s = 1, foam = true }) => (
  <group position={p} rotation={r} scale={s}>
    <O geo={<cylinderGeometry args={[0.055, 0.05, 0.13, 20]} />} color="#8a5a32" p={[0, 0.065, 0]} />
    <O geo={<torusGeometry args={[0.035, 0.01, 8, 16]} />} color="#8a5a32" p={[0.065, 0.07, 0]} />
    {[0.025, 0.105].map((y) => (
      <mesh key={y} position={[0, y, 0]} material={std("#4a3a2a")}>
        <torusGeometry args={[0.054, 0.005, 6, 24]} />
      </mesh>
    ))}
    {foam && <O geo={<sphereGeometry args={[0.052, 16, 10, 0, Math.PI * 2, 0, Math.PI / 2]} />} color="#f4ead2" p={[0, 0.125, 0]} s={[1, 0.5, 1]} />}
  </group>
);

export const Bucket: React.FC<{ p?: V3; r?: V3; s?: number }> = ({ p = [0, 0, 0], r = [0, 0, 0], s = 1 }) => (
  <group position={p} rotation={r} scale={s}>
    <O geo={<cylinderGeometry args={[0.2, 0.16, 0.34, 24, 1, true]} />} color="#8f6a42" p={[0, 0.17, 0]} w={1.04} />
    <mesh position={[0, 0.02, 0]} material={std("#5a4028")}>
      <cylinderGeometry args={[0.16, 0.16, 0.02, 20]} />
    </mesh>
    {[0.06, 0.28].map((y) => (
      <mesh key={y} position={[0, y, 0]} rotation={[Math.PI / 2, 0, 0]} material={std("#3a3a3a")}>
        <torusGeometry args={[0.165 + (y / 0.34) * 0.035, 0.008, 6, 32]} />
      </mesh>
    ))}
    <mesh position={[0, 0.36, 0]} material={std("#3a3a3a")}>
      <torusGeometry args={[0.2, 0.006, 6, 24, Math.PI]} />
    </mesh>
  </group>
);

export const Candle: React.FC<{ p?: V3; t: number; s?: number; lit?: number }> = ({ p = [0, 0, 0], t, s = 1, lit = 1 }) => (
  <group position={p} scale={s}>
    <O geo={<cylinderGeometry args={[0.03, 0.03, 0.16, 16]} />} color="#f1e6c8" p={[0, 0.08, 0]} />
    <O geo={<cylinderGeometry args={[0.07, 0.08, 0.02, 20]} />} color="#9a7a3a" p={[0, 0.005, 0]} />
    {lit > 0 && (
      <>
        <mesh position={[0, 0.2, 0]} scale={[1 + Math.sin(t * 20) * 0.1, 1.4 + Math.sin(t * 13) * 0.2, 1].map((v) => v * lit) as V3}>
          <sphereGeometry args={[0.022, 12, 10]} />
          <meshBasicMaterial color="#ffd15a" toneMapped={false} />
        </mesh>
        <pointLight position={[0, 0.25, 0]} intensity={1.6 * lit} distance={3} color="#ffb050" />
      </>
    )}
  </group>
);

export const Hoe: React.FC<{ p?: V3; r?: V3 }> = ({ p = [0, 0, 0], r = [0, 0, 0] }) => (
  <group position={p} rotation={r}>
    <O geo={<cylinderGeometry args={[0.016, 0.016, 1.3, 10]} />} color="#9a7048" p={[0, 0.3, 0]} />
    <O geo={<boxGeometry args={[0.16, 0.12, 0.015]} />} color="#7a7a80" p={[0, -0.35, 0.07]} r={[1.2, 0, 0]} />
  </group>
);

export const Scissors: React.FC<{ p?: V3; r?: V3; open?: number }> = ({ p = [0, 0, 0], r = [0, 0, 0], open = 0.3 }) => (
  <group position={p} rotation={r}>
    {[-1, 1].map((sd) => (
      <group key={sd} rotation={[0, 0, sd * open * 0.5]}>
        <O geo={<boxGeometry args={[0.012, 0.16, 0.006]} />} color="#c8c8d0" p={[0, 0.08, 0]} />
        <O geo={<torusGeometry args={[0.022, 0.007, 6, 14]} />} color="#2a2a30" p={[sd * 0.02, -0.03, 0]} />
      </group>
    ))}
  </group>
);

export const Pliers: React.FC<{ p?: V3; r?: V3; tooth?: boolean }> = ({ p = [0, 0, 0], r = [0, 0, 0], tooth }) => (
  <group position={p} rotation={r}>
    {[-1, 1].map((sd) => (
      <O key={sd} geo={<boxGeometry args={[0.02, 0.26, 0.012]} />} color="#6a6a72" p={[sd * 0.012, 0.1, 0]} r={[0, 0, sd * 0.08]} />
    ))}
    {tooth && <O geo={<sphereGeometry args={[0.03, 14, 10]} />} color="#fffdf2" p={[0, 0.25, 0]} s={[1, 1.3, 1]} />}
  </group>
);

export const Lute: React.FC<{ p?: V3; r?: V3 }> = ({ p = [0, 0, 0], r = [0, 0, 0] }) => (
  <group position={p} rotation={r}>
    <O geo={<sphereGeometry args={[0.16, 24, 16, 0, Math.PI * 2, 0, Math.PI / 2]} />} color="#b5782f" r={[-Math.PI / 2, 0, 0]} s={[1, 1.3, 0.7]} />
    <mesh position={[0, 0, 0.005]} material={std("#e8c890")}>
      <circleGeometry args={[0.15, 24]} />
    </mesh>
    <mesh position={[0, 0.02, 0.01]} material={ink()}>
      <circleGeometry args={[0.035, 16]} />
    </mesh>
    <O geo={<boxGeometry args={[0.05, 0.34, 0.03]} />} color="#6a4220" p={[0, 0.32, 0]} />
    <O geo={<boxGeometry args={[0.06, 0.08, 0.03]} />} color="#6a4220" p={[0, 0.5, -0.02]} r={[-0.6, 0, 0]} />
  </group>
);

export const Torch: React.FC<{ p: V3; t: number; h?: number }> = ({ p, t, h = 1.6 }) => (
  <group position={p}>
    <O geo={<cylinderGeometry args={[0.03, 0.04, h, 10]} />} color="#5a3a20" p={[0, h / 2, 0]} />
    <Flame p={[0, h + 0.08, 0]} t={t} s={0.7} light={2.5} />
  </group>
);

// stylised flame: layered cones, flickering
export const Flame: React.FC<{ p: V3; t: number; s?: number; light?: number }> = ({ p, t, s = 1, light = 3 }) => (
  <group position={p} scale={s}>
    {[
      ["#ff7a1a", 0.22, 0.5, 0],
      ["#ffb52e", 0.15, 0.38, 1.7],
      ["#fff0a0", 0.08, 0.22, 3.1],
    ].map(([c, r, h, ph], i) => (
      <mesh key={i} position={[Math.sin(t * 9 + (ph as number)) * 0.02, (h as number) / 2, 0]} scale={[1, 1 + Math.sin(t * 14 + (ph as number)) * 0.12, 1]}>
        <coneGeometry args={[r as number, h as number, 14]} />
        <meshBasicMaterial color={c as string} toneMapped={false} transparent opacity={0.95} />
      </mesh>
    ))}
    <pointLight position={[0, 0.4, 0]} intensity={light} distance={8} color="#ff9a40" />
  </group>
);

export const Campfire: React.FC<{ p: V3; t: number; s?: number }> = ({ p, t, s = 1 }) => (
  <group position={p} scale={s}>
    {[0, 1, 2, 3].map((i) => (
      <O key={i} geo={<cylinderGeometry args={[0.05, 0.05, 0.7, 10]} />} color="#5a3a22" p={[0, 0.08, 0]} r={[Math.PI / 2 - 0.25, (i / 4) * Math.PI, 0]} />
    ))}
    {Array.from({ length: 9 }, (_, i) => (
      <O key={`s${i}`} geo={<dodecahedronGeometry args={[0.09, 0]} />} color="#8a8478" p={[Math.cos((i / 9) * 6.28) * 0.42, 0.05, Math.sin((i / 9) * 6.28) * 0.42]} />
    ))}
    <Flame p={[0, 0.08, 0]} t={t} s={1.6} light={6} />
  </group>
);

// straw mattress on the floor
export const StrawBed: React.FC<{ p: V3; w?: number; d?: number; rot?: number }> = ({ p, w = 1.9, d = 0.9, rot = 0 }) => {
  const tex = useMemo(() => {
    const cv = document.createElement("canvas");
    cv.width = cv.height = 256;
    const c = cv.getContext("2d")!;
    c.fillStyle = "#d8b860";
    c.fillRect(0, 0, 256, 256);
    let s = 7;
    const r = () => ((s = (s * 16807) % 2147483647) / 2147483647);
    for (let i = 0; i < 900; i++) {
      c.strokeStyle = ["#b8942e", "#e8cf7a", "#a88028", "#f0dc90"][i % 4];
      c.lineWidth = 1 + r() * 2;
      const x = r() * 256, y = r() * 256, a = r() * 0.8 - 0.4;
      c.beginPath();
      c.moveTo(x, y);
      c.lineTo(x + Math.cos(a) * 30, y + Math.sin(a) * 30);
      c.stroke();
    }
    const t = new THREE.CanvasTexture(cv);
    t.colorSpace = THREE.SRGBColorSpace;
    t.wrapS = t.wrapT = THREE.RepeatWrapping;
    t.repeat.set(2, 1);
    return t;
  }, []);
  return (
    <group position={p} rotation={[0, rot, 0]}>
      <mesh position={[0, 0.09, 0]} scale={[w / 2, 0.1, d / 2]} castShadow receiveShadow>
        <sphereGeometry args={[1, 32, 16]} />
        <meshToonMaterial map={tex} color="#e8d090" />
      </mesh>
      <mesh position={[0, 0.09, 0]} scale={[w / 2 + 0.02, 0.11, d / 2 + 0.02]} material={OUTLINE}>
        <sphereGeometry args={[1, 32, 16]} />
      </mesh>
      {Array.from({ length: 14 }, (_, i) => (
        <mesh key={i} position={[(i / 13 - 0.5) * w * 0.95, 0.05, (i % 2 ? 1 : -1) * d * 0.5]} rotation={[0, 0, (i % 3) - 1]} material={std("#d8b048")}>
          <cylinderGeometry args={[0.004, 0.004, 0.18, 4]} />
        </mesh>
      ))}
    </group>
  );
};

// blanket that covers sleepers
export const Blanket: React.FC<{ p: V3; w: number; d: number; color: string; rot?: number; breathe?: number }> = ({ p, w, d, color, rot = 0, breathe = 0 }) => (
  <O geo={<sphereGeometry args={[1, 32, 16, 0, Math.PI * 2, 0, Math.PI / 2]} />} color={color} p={p} r={[0, rot, 0]} s={[w / 2, 0.16 + breathe, d / 2]} w={1.03} />
);

// water splash droplets (burst at time `at`, seconds)
export const Splash: React.FC<{ p: V3; t: number; at: number; n?: number; power?: number; loop?: number }> = ({ p, t, at, n = 26, power = 1, loop = 0 }) => {
  let dt = t - at;
  if (loop > 0 && dt > 0) dt = dt % loop;
  if (dt < 0 || dt > 1.2) return null;
  return (
    <group position={p}>
      {Array.from({ length: n }, (_, i) => {
        const a = (i / n) * Math.PI * 2 + i;
        const sp = (0.6 + ((i * 37) % 10) / 10) * power;
        const x = Math.cos(a) * sp * dt * 1.1;
        const z = Math.sin(a) * sp * dt * 1.1;
        const y = sp * 2.6 * dt - 4.9 * dt * dt;
        if (y < -0.05) return null;
        return (
          <mesh key={i} position={[x, y, z]} scale={0.035 + (i % 3) * 0.012}>
            <sphereGeometry args={[1, 10, 8]} />
            <meshToonMaterial color="#d8f2ff" />
          </mesh>
        );
      })}
    </group>
  );
};

// expanding ripple rings on water
export const Ripples: React.FC<{ p: V3; t: number; every?: number; n?: number; size?: number }> = ({ p, t, every = 0.6, n = 4, size = 1.4 }) => (
  <group position={p}>
    {Array.from({ length: n }, (_, i) => {
      const k = ((t / every + i / n) % 1 + 1) % 1;
      return (
        <mesh key={i} rotation={[-Math.PI / 2, 0, 0]} scale={0.2 + k * size}>
          <ringGeometry args={[0.92, 1, 48]} />
          <meshBasicMaterial color="#ffffff" transparent opacity={(1 - k) * 0.7} depthWrite={false} />
        </mesh>
      );
    })}
  </group>
);

// cartoon water surface with drifting stripes
export const Water: React.FC<{ t: number; y?: number; size?: number; color?: string; p?: V3 }> = ({ t, y = 0, size = 60, color = "#3fa7d6", p = [0, 0, 0] }) => {
  const tex = useMemo(() => {
    const cv = document.createElement("canvas");
    cv.width = cv.height = 512;
    const c = cv.getContext("2d")!;
    c.fillStyle = color;
    c.fillRect(0, 0, 512, 512);
    let s = 3;
    const r = () => ((s = (s * 16807) % 2147483647) / 2147483647);
    for (let i = 0; i < 70; i++) {
      c.strokeStyle = `rgba(255,255,255,${0.25 + r() * 0.35})`;
      c.lineWidth = 3 + r() * 4;
      c.lineCap = "round";
      const x = r() * 512, yy = r() * 512, L = 30 + r() * 60;
      c.beginPath();
      c.moveTo(x, yy);
      c.quadraticCurveTo(x + L / 2, yy - 6, x + L, yy);
      c.stroke();
    }
    const tx = new THREE.CanvasTexture(cv);
    tx.colorSpace = THREE.SRGBColorSpace;
    tx.wrapS = tx.wrapT = THREE.RepeatWrapping;
    tx.repeat.set(size / 6, size / 6);
    return tx;
  }, [color, size]);
  tex.offset.set(t * 0.03, t * 0.05);
  return (
    <mesh position={[p[0], y, p[2]]} rotation={[-Math.PI / 2, 0, 0]} receiveShadow>
      <planeGeometry args={[size, size]} />
      <meshToonMaterial map={tex} transparent opacity={0.93} side={THREE.DoubleSide} />
    </mesh>
  );
};

// little jumping fleas (black dots)
export const Fleas: React.FC<{ c: V3; t: number; n?: number; spread?: number }> = ({ c, t, n = 14, spread = 0.5 }) => (
  <group position={c}>
    {Array.from({ length: n }, (_, i) => {
      const per = 0.45 + (i % 5) * 0.08;
      const k = ((t + i * 0.137) % per) / per;
      const a = i * 2.39;
      const r = spread * (0.4 + ((i * 53) % 10) / 16);
      return (
        <mesh key={i} position={[Math.cos(a + Math.floor((t + i * 0.137) / per)) * r, Math.sin(k * Math.PI) * 0.25 + (i % 4) * 0.12, Math.sin(a) * r * 0.5]}>
          <sphereGeometry args={[0.012, 6, 6]} />
          <meshBasicMaterial color="#1a1410" />
        </mesh>
      );
    })}
  </group>
);

// wheat field: instanced stalks
export const Wheat: React.FC<{ x: [number, number]; z: [number, number]; n?: number; t: number; seed?: number; h?: number }> = ({ x, z, n = 2500, t, seed = 5, h = 0.75 }) => {
  const { geo, mat, data } = useMemo(() => {
    const g = new THREE.ConeGeometry(0.025, h, 4);
    g.translate(0, h / 2, 0);
    const m = new THREE.MeshToonMaterial({ color: "#e2bb4a" });
    let s = seed;
    const r = () => ((s = (s * 16807) % 2147483647) / 2147483647);
    const d = Array.from({ length: n }, () => ({ x: x[0] + r() * (x[1] - x[0]), z: z[0] + r() * (z[1] - z[0]), s: 0.75 + r() * 0.5, ph: r() * 6, c: r() }));
    return { geo: g, mat: m, data: d };
  }, [n, seed, h, x[0], x[1], z[0], z[1]]);
  const ref = React.useRef<THREE.InstancedMesh>(null);
  React.useLayoutEffect(() => {
    const im = ref.current;
    if (!im) return;
    const o = new THREE.Object3D();
    const col = new THREE.Color();
    data.forEach((d, i) => {
      o.position.set(d.x, 0, d.z);
      o.rotation.set(Math.sin(t * 1.6 + d.ph + d.x * 0.3) * 0.12, 0, Math.cos(t * 1.3 + d.ph) * 0.08);
      o.scale.setScalar(d.s);
      o.updateMatrix();
      im.setMatrixAt(i, o.matrix);
      im.setColorAt(i, col.set(d.c < 0.3 ? "#c99a32" : d.c < 0.7 ? "#e2bb4a" : "#f0d070"));
    });
    im.instanceMatrix.needsUpdate = true;
    if (im.instanceColor) im.instanceColor.needsUpdate = true;
  });
  return <instancedMesh ref={ref} args={[geo, mat, n]} castShadow receiveShadow />;
};

// medieval cottage, cartoon: plaster + timber frame + thatch
export const House: React.FC<{ p: V3; rot?: number; s?: number; wall?: string; roof?: string; lit?: number; door?: boolean }> = ({ p, rot = 0, s = 1, wall = "#efe2c4", roof = "#c9a456", lit = 0, door = true }) => {
  const roofGeo = useMemo(() => {
    const sh = new THREE.Shape();
    sh.moveTo(-2.3, 0);
    sh.lineTo(0, 1.9);
    sh.lineTo(2.3, 0);
    sh.lineTo(-2.3, 0);
    const g = new THREE.ExtrudeGeometry(sh, { depth: 3.6, bevelEnabled: true, bevelSize: 0.08, bevelThickness: 0.08, bevelSegments: 2 });
    g.translate(0, 0, -1.8);
    return g;
  }, []);
  const timber = "#5a3a22";
  return (
    <group position={p} rotation={[0, rot, 0]} scale={s}>
      <O geo={<boxGeometry args={[4, 2.2, 3]} />} color={wall} p={[0, 1.1, 0]} w={1.012} />
      {/* timber frame */}
      {[-1.95, -0.65, 0.65, 1.95].map((x) => (
        <mesh key={x} position={[x, 1.1, 1.51]} material={std(timber)}>
          <boxGeometry args={[0.12, 2.2, 0.04]} />
        </mesh>
      ))}
      <mesh position={[0, 2.15, 1.51]} material={std(timber)}>
        <boxGeometry args={[4, 0.12, 0.04]} />
      </mesh>
      <mesh position={[0, 0.06, 1.51]} material={std(timber)}>
        <boxGeometry args={[4, 0.12, 0.04]} />
      </mesh>
      {[-1.3, 1.3].map((x) => (
        <mesh key={x} position={[x, 1.1, 1.52]} rotation={[0, 0, x > 0 ? 0.55 : -0.55]} material={std(timber)}>
          <boxGeometry args={[0.1, 2.4, 0.03]} />
        </mesh>
      ))}
      {/* roof */}
      <group position={[0, 2.2, 0]}>
        <mesh geometry={roofGeo} material={std(roof)} castShadow receiveShadow />
        <mesh geometry={roofGeo} material={OUTLINE} scale={1.02} />
      </group>
      {/* door */}
      {door && <O geo={<boxGeometry args={[0.8, 1.55, 0.06]} />} color="#6a4428" p={[0, 0.78, 1.53]} w={1.03} />}
      {/* windows */}
      {[-1.35, 1.35].map((x) => (
        <group key={x} position={[x, 1.3, 1.52]}>
          <mesh material={std(timber)}>
            <boxGeometry args={[0.62, 0.55, 0.04]} />
          </mesh>
          <mesh position={[0, 0, 0.025]}>
            <planeGeometry args={[0.5, 0.43]} />
            <meshBasicMaterial color={lit > 0 ? new THREE.Color("#ffb347").multiplyScalar(0.4 + lit) : "#2a2018"} toneMapped={lit === 0} />
          </mesh>
          <mesh position={[0, 0, 0.03]} material={std(timber)}>
            <boxGeometry args={[0.04, 0.43, 0.02]} />
          </mesh>
        </group>
      ))}
    </group>
  );
};

// simple wooden fence
export const WoodFence: React.FC<{ a: V3; len: number; rot?: number }> = ({ a, len, rot = 0 }) => {
  const n = Math.max(2, Math.round(len / 0.9));
  return (
    <group position={a} rotation={[0, rot, 0]}>
      {Array.from({ length: n + 1 }, (_, i) => (
        <O key={i} geo={<boxGeometry args={[0.08, 0.9, 0.08]} />} color="#8a6440" p={[(i / n) * len, 0.45, 0]} w={1.08} />
      ))}
      {[0.35, 0.7].map((y) => (
        <O key={y} geo={<boxGeometry args={[len, 0.06, 0.04]} />} color="#9a7048" p={[len / 2, y, 0.05]} w={1.03} />
      ))}
    </group>
  );
};

// round cartoon tree
export const Tree: React.FC<{ p: V3; s?: number; t?: number; color?: string }> = ({ p, s = 1, t = 0, color = "#5f9a3e" }) => (
  <group position={p} scale={s} rotation={[0, 0, Math.sin(t * 0.8 + p[0]) * 0.015]}>
    <O geo={<cylinderGeometry args={[0.12, 0.18, 1.6, 12]} />} color="#6a4a2e" p={[0, 0.8, 0]} />
    <O geo={<sphereGeometry args={[0.9, 24, 18]} />} color={color} p={[0, 2.1, 0]} w={1.03} />
    <O geo={<sphereGeometry args={[0.6, 20, 14]} />} color={color} p={[0.55, 1.8, 0.2]} w={1.04} />
    <O geo={<sphereGeometry args={[0.55, 20, 14]} />} color={color} p={[-0.55, 1.75, 0.1]} w={1.04} />
  </group>
);

export const Haystack: React.FC<{ p: V3; s?: number }> = ({ p, s = 1 }) => (
  <O geo={<sphereGeometry args={[0.7, 24, 16, 0, Math.PI * 2, 0, Math.PI / 2]} />} color="#e0bd56" p={p} s={[s, s * 1.3, s]} w={1.03} />
);

export const Barrel: React.FC<{ p: V3; s?: number }> = ({ p, s = 1 }) => (
  <group position={p} scale={s}>
    <O geo={<cylinderGeometry args={[0.26, 0.26, 0.7, 20]} />} color="#8a5a32" p={[0, 0.35, 0]} s={[1, 1, 1]} w={1.04} />
    {[0.1, 0.6].map((y) => (
      <mesh key={y} position={[0, y, 0]} rotation={[Math.PI / 2, 0, 0]} material={std("#3a3a3a")}>
        <torusGeometry args={[0.265, 0.015, 6, 32]} />
      </mesh>
    ))}
  </group>
);

export const Table: React.FC<{ p: V3; w?: number; d?: number; h?: number; rot?: number; color?: string }> = ({ p, w = 1.6, d = 0.8, h = 0.75, rot = 0, color = "#8a5c34" }) => (
  <group position={p} rotation={[0, rot, 0]}>
    <O geo={<boxGeometry args={[w, 0.07, d]} />} color={color} p={[0, h, 0]} w={1.02} />
    {[[-1, -1], [1, -1], [-1, 1], [1, 1]].map(([a, b], i) => (
      <O key={i} geo={<boxGeometry args={[0.07, h, 0.07]} />} color={color} p={[a * (w / 2 - 0.08), h / 2, b * (d / 2 - 0.08)]} w={1.06} />
    ))}
  </group>
);

export const Bench: React.FC<{ p: V3; w?: number; rot?: number }> = ({ p, w = 1.4, rot = 0 }) => (
  <group position={p} rotation={[0, rot, 0]}>
    <O geo={<boxGeometry args={[w, 0.06, 0.3]} />} color="#7a4e2c" p={[0, 0.45, 0]} w={1.03} />
    {[-1, 1].map((a) => (
      <O key={a} geo={<boxGeometry args={[0.06, 0.45, 0.25]} />} color="#7a4e2c" p={[a * (w / 2 - 0.1), 0.225, 0]} w={1.05} />
    ))}
  </group>
);

// barber chair with arms
export const Chair: React.FC<{ p: V3; rot?: number }> = ({ p, rot = 0 }) => (
  <group position={p} rotation={[0, rot, 0]}>
    <O geo={<boxGeometry args={[0.6, 0.08, 0.55]} />} color="#6a3a22" p={[0, 0.5, 0]} />
    <O geo={<boxGeometry args={[0.6, 0.9, 0.08]} />} color="#6a3a22" p={[0, 0.95, -0.25]} />
    {[-1, 1].map((a) => (
      <group key={a}>
        <O geo={<boxGeometry args={[0.07, 0.07, 0.5]} />} color="#6a3a22" p={[a * 0.3, 0.75, 0]} />
        <O geo={<boxGeometry args={[0.06, 0.25, 0.06]} />} color="#6a3a22" p={[a * 0.3, 0.62, 0.2]} />
        {[-0.22, 0.22].map((z) => (
          <O key={z} geo={<boxGeometry args={[0.07, 0.5, 0.07]} />} color="#6a3a22" p={[a * 0.26, 0.25, z]} />
        ))}
      </group>
    ))}
    <O geo={<boxGeometry args={[0.5, 0.06, 0.45]} />} color="#9a2a2a" p={[0, 0.56, 0]} w={1.03} />
  </group>
);

// tombstone
export const Grave: React.FC<{ p: V3; rot?: number; s?: number }> = ({ p, rot = 0, s = 1 }) => (
  <group position={p} rotation={[0, rot, 0]} scale={s}>
    <O geo={<boxGeometry args={[0.45, 0.6, 0.12]} />} color="#9a9a9e" p={[0, 0.3, 0]} />
    <O geo={<cylinderGeometry args={[0.225, 0.225, 0.12, 20, 1, false, 0, Math.PI]} />} color="#9a9a9e" p={[0, 0.6, 0]} r={[Math.PI / 2, Math.PI / 2, 0]} />
    <mesh position={[0, 0.5, 0.065]} material={std("#6a6a70")}>
      <boxGeometry args={[0.05, 0.25, 0.01]} />
    </mesh>
    <mesh position={[0, 0.54, 0.065]} material={std("#6a6a70")}>
      <boxGeometry args={[0.16, 0.05, 0.01]} />
    </mesh>
  </group>
);

// church with bell tower
export const Church: React.FC<{ p: V3; rot?: number; s?: number }> = ({ p, rot = 0, s = 1 }) => (
  <group position={p} rotation={[0, rot, 0]} scale={s}>
    <O geo={<boxGeometry args={[4, 3.2, 7]} />} color="#d8ccb4" p={[0, 1.6, 0]} w={1.01} />
    <O geo={<boxGeometry args={[2, 6.5, 2]} />} color="#d0c4aa" p={[0, 3.25, 4]} w={1.015} />
    <O geo={<coneGeometry args={[1.6, 2.8, 4]} />} color="#6a4a3a" p={[0, 7.9, 4]} r={[0, Math.PI / 4, 0]} w={1.02} />
    <O geo={<cylinderGeometry args={[0.01, 3.1, 2.2, 4]} />} color="#7a5a48" p={[0, 4.3, 0]} r={[0, Math.PI / 4, 0]} s={[1, 1, 1.75]} w={1.02} />
    <mesh position={[0, 5.4, 5.01]}>
      <circleGeometry args={[0.45, 24]} />
      <meshToonMaterial color="#3a2a2a" />
    </mesh>
    <O geo={<boxGeometry args={[1.0, 1.8, 0.1]} />} color="#5a3420" p={[0, 0.9, 5.02]} />
    <O geo={<boxGeometry args={[0.08, 0.7, 0.08]} />} color="#c9a24a" p={[0, 9.6, 4]} />
    <O geo={<boxGeometry args={[0.4, 0.08, 0.08]} />} color="#c9a24a" p={[0, 9.75, 4]} />
  </group>
);

// string of colourful flags
export const Bunting: React.FC<{ a: V3; b: V3; n?: number; t: number }> = ({ a, b, n = 14, t }) => {
  const cols = ["#e04848", "#f2c230", "#3a8ad6", "#4aaa58", "#f08a30"];
  return (
    <group>
      {Array.from({ length: n }, (_, i) => {
        const k = (i + 0.5) / n;
        const sag = Math.sin(k * Math.PI) * 0.6;
        const x = a[0] + (b[0] - a[0]) * k, y = a[1] + (b[1] - a[1]) * k - sag, z = a[2] + (b[2] - a[2]) * k;
        return (
          <mesh key={i} position={[x, y - 0.15, z]} rotation={[Math.sin(t * 3 + i) * 0.2, Math.atan2(b[0] - a[0], b[2] - a[2]) + Math.PI / 2, 0]}>
            <coneGeometry args={[0.13, 0.3, 3]} />
            <meshToonMaterial color={cols[i % cols.length]} side={THREE.DoubleSide} />
          </mesh>
        );
      })}
    </group>
  );
};

export const Sun: React.FC<{ p: V3; s?: number; color?: string }> = ({ p, s = 1, color = "#ffe08a" }) => (
  <mesh position={p} scale={s}>
    <circleGeometry args={[1, 40]} />
    <meshBasicMaterial color={color} toneMapped={false} fog={false} />
  </mesh>
);

// cartoon cloud
export const Cloud: React.FC<{ p: V3; s?: number }> = ({ p, s = 1 }) => (
  <group position={p} scale={s}>
    {[[0, 0, 0, 1], [1.1, -0.2, 0, 0.75], [-1.1, -0.25, 0, 0.7], [0.5, 0.45, 0, 0.7]].map(([x, y, z, r], i) => (
      <mesh key={i} position={[x, y, z]} scale={r}>
        <sphereGeometry args={[1, 20, 14]} />
        <meshToonMaterial color="#ffffff" fog={false} />
      </mesh>
    ))}
  </group>
);
