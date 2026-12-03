import React, { useMemo } from "react";
import * as THREE from "three";
import { rand } from "../rat/kit";
import { usePbr } from "./assets";
import { tex, RB, CY, useStar } from "./sets";

// Realistic hand-built props for "The Ghost Army" (PBR materials, real proportions in metres).

type V3 = [number, number, number];

// Cylinder from point a to point b
export const Tube: React.FC<{ a: V3; b: V3; r: number; mat: THREE.Material; seg?: number }> = ({ a, b, r, mat, seg = 10 }) => {
  const { pos, quat, len } = useMemo(() => {
    const A = new THREE.Vector3(...a), B = new THREE.Vector3(...b);
    const d = B.clone().sub(A);
    const q = new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 1, 0), d.clone().normalize());
    return { pos: A.add(B).multiplyScalar(0.5), quat: q, len: d.length() };
  }, [a.join(), b.join()]);
  return (
    <mesh position={pos} quaternion={quat} material={mat} castShadow receiveShadow>
      <cylinderGeometry args={[r, r, len, seg]} />
    </mesh>
  );
};

const useMats = () =>
  useMemo(
    () => ({
      rubber: new THREE.MeshStandardMaterial({ color: "#1a1a19", roughness: 0.85 }),
      chrome: new THREE.MeshStandardMaterial({ color: "#d9dde2", roughness: 0.22, metalness: 1 }),
      steel: new THREE.MeshStandardMaterial({ color: "#4a4b4d", roughness: 0.45, metalness: 0.85 }),
      leather: new THREE.MeshStandardMaterial({ color: "#5a3820", roughness: 0.55 }),
      glass: new THREE.MeshPhysicalMaterial({ color: "#2b3a44", roughness: 0.05, metalness: 0.1, transparent: true, opacity: 0.55, clearcoat: 1 }),
      bread: new THREE.MeshStandardMaterial({ color: "#c98a3e", roughness: 0.75 }),
      lampGlass: new THREE.MeshStandardMaterial({ color: "#fff6dc", emissive: new THREE.Color("#fff1c8"), emissiveIntensity: 0.6, roughness: 0.1 }),
    }),
    [],
  );

// ---------- bicycle (side view along x, wheels r 0.34) ----------
export const Bike: React.FC<{ p: V3; t: number; color?: string; flip?: boolean; speed?: number }> = ({ p, t, color = "#2f4a3a", flip, speed = 1 }) => {
  const m = useMats();
  const paint = useMemo(() => new THREE.MeshPhysicalMaterial({ color, roughness: 0.35, metalness: 0.3, clearcoat: 0.8, clearcoatRoughness: 0.3 }), [color]);
  const wicker = usePbr("weathered_planks", [1, 1]);
  const basket = useMemo(() => new THREE.MeshStandardMaterial({ color: "#b58a55", roughness: 0.9, ...(wicker ? { map: wicker.map, normalMap: wicker.normalMap } : {}) }), [wicker]);
  const spin = -t * 6.2 * speed;
  const R: V3 = [-0.52, 0.34, 0], F: V3 = [0.52, 0.34, 0], B: V3 = [-0.04, 0.3, 0], S: V3 = [-0.17, 0.86, 0], H: V3 = [0.38, 0.88, 0], Hb: V3 = [0.42, 0.74, 0];
  const handle = useMemo(() => {
    const c = new THREE.CatmullRomCurve3([new THREE.Vector3(0.36, 0.98, -0.24), new THREE.Vector3(0.3, 1.0, -0.1), new THREE.Vector3(0.38, 1.0, 0), new THREE.Vector3(0.3, 1.0, 0.1), new THREE.Vector3(0.36, 0.98, 0.24)]);
    return new THREE.TubeGeometry(c, 24, 0.012, 8, false);
  }, []);
  const wheel = (c: V3, k: number) => (
    <group key={k} position={c} rotation={[0, 0, spin]}>
      <mesh material={m.rubber} castShadow>
        <torusGeometry args={[0.33, 0.022, 10, 48]} />
      </mesh>
      <mesh material={m.chrome}>
        <torusGeometry args={[0.305, 0.009, 6, 48]} />
      </mesh>
      {Array.from({ length: 18 }).map((_, i) => (
        <mesh key={i} rotation={[0, 0, (i * Math.PI) / 9]} material={m.chrome}>
          <cylinderGeometry args={[0.0025, 0.0025, 0.6, 4]} />
        </mesh>
      ))}
      <CY p={[0, 0, 0]} r={0.025} h={0.08} rot={[Math.PI / 2, 0, 0]} mat={m.steel} />
    </group>
  );
  return (
    <group position={p} scale={[flip ? -1 : 1, 1, 1]}>
      {wheel(R, 0)}
      {wheel(F, 1)}
      {/* frame */}
      <Tube a={S} b={B} r={0.016} mat={paint} />
      <Tube a={B} b={Hb} r={0.019} mat={paint} />
      <Tube a={S} b={H} r={0.016} mat={paint} />
      <Tube a={[B[0], B[1], 0.04]} b={[R[0], R[1], 0.04]} r={0.01} mat={paint} />
      <Tube a={[S[0], S[1] - 0.04, 0.04]} b={[R[0], R[1], 0.04]} r={0.009} mat={paint} />
      <Tube a={[B[0], B[1], -0.04]} b={[R[0], R[1], -0.04]} r={0.01} mat={paint} />
      <Tube a={[S[0], S[1] - 0.04, -0.04]} b={[R[0], R[1], -0.04]} r={0.009} mat={paint} />
      <Tube a={H} b={Hb} r={0.022} mat={paint} />
      <Tube a={[Hb[0], Hb[1], 0.04]} b={[F[0], F[1], 0.04]} r={0.011} mat={m.chrome} />
      <Tube a={[Hb[0], Hb[1], -0.04]} b={[F[0], F[1], -0.04]} r={0.011} mat={m.chrome} />
      {/* fenders */}
      {[R, F].map((c, i) => (
        <mesh key={i} position={c} rotation={[0, 0, i ? 0.2 : 0.9]} material={paint}>
          <torusGeometry args={[0.37, 0.018, 6, 24, Math.PI * 0.75]} />
        </mesh>
      ))}
      {/* seat post, saddle, stem, bars */}
      <Tube a={S} b={[-0.2, 0.95, 0]} r={0.011} mat={m.chrome} />
      <RB p={[-0.2, 0.97, 0]} s={[0.25, 0.06, 0.15]} r={0.03} mat={m.leather} />
      <Tube a={H} b={[0.36, 0.99, 0]} r={0.011} mat={m.chrome} />
      <mesh geometry={handle} material={m.chrome} castShadow />
      {/* crank + pedals turning */}
      <group position={B} rotation={[0, 0, spin * 0.7]}>
        <CY p={[0, 0, 0.05]} r={0.09} h={0.01} rot={[Math.PI / 2, 0, 0]} mat={m.steel} seg={20} />
        <Tube a={[0, 0, 0.07]} b={[0, 0.16, 0.07]} r={0.008} mat={m.steel} />
        <Tube a={[0, 0, -0.07]} b={[0, -0.16, -0.07]} r={0.008} mat={m.steel} />
        <RB p={[0, 0.16, 0.12]} s={[0.09, 0.02, 0.08]} r={0.008} mat={m.rubber} />
        <RB p={[0, -0.16, -0.12]} s={[0.09, 0.02, 0.08]} r={0.008} mat={m.rubber} />
      </group>
      {/* chain */}
      <Tube a={[B[0], B[1] + 0.09, 0.05]} b={[R[0], R[1] + 0.04, 0.05]} r={0.005} mat={m.steel} />
      <Tube a={[B[0], B[1] - 0.09, 0.05]} b={[R[0], R[1] - 0.04, 0.05]} r={0.005} mat={m.steel} />
      {/* headlamp, front basket with baguettes */}
      <CY p={[0.46, 0.86, 0]} r={0.04} h={0.06} rot={[0, 0, Math.PI / 2]} mat={m.chrome} />
      <RB p={[0.58, 0.82, 0]} s={[0.26, 0.17, 0.3]} r={0.02} mat={basket} />
      {[0.06, -0.05].map((z, i) => (
        <mesh key={z} position={[0.6, 0.98 + i * 0.02, z]} rotation={[0.25 * (i ? -1 : 1), 0, 0.45]} material={m.bread} castShadow>
          <capsuleGeometry args={[0.03, 0.42, 4, 10]} />
        </mesh>
      ))}
    </group>
  );
};

// ---------- canvas texture (procedural weave) ----------
export const useCanvasCloth = (base: string, repeat: [number, number]) =>
  useMemo(() => {
    const map = tex(
      256,
      256,
      (c) => {
        c.fillStyle = base;
        c.fillRect(0, 0, 256, 256);
        for (let y = 0; y < 256; y += 2) {
          c.fillStyle = `rgba(0,0,0,${0.04 + rand(y) * 0.05})`;
          c.fillRect(0, y, 256, 1);
        }
        for (let x = 0; x < 256; x += 2) {
          c.fillStyle = `rgba(255,255,255,${0.02 + rand(x * 3) * 0.04})`;
          c.fillRect(x, 0, 1, 256);
        }
        for (let i = 0; i < 60; i++) {
          c.fillStyle = `rgba(40,30,10,${0.05 + rand(i) * 0.08})`;
          c.beginPath();
          c.ellipse(rand(i * 2) * 256, rand(i * 5) * 256, 10 + rand(i) * 30, 6 + rand(i * 9) * 20, rand(i) * 3, 0, Math.PI * 2);
          c.fill();
        }
      },
      repeat,
    );
    return new THREE.MeshStandardMaterial({ map, roughness: 0.95, side: THREE.DoubleSide });
  }, [base, repeat[0], repeat[1]]);

// ---------- pyramidal army tent with walls, guy ropes, pegs ----------
export const Tent: React.FC<{ p: V3; rot?: number; s?: number; open?: boolean }> = ({ p, rot = 0, s = 1, open = true }) => {
  const cloth = useCanvasCloth("#6f6a48", [3, 3]);
  const rope = useMemo(() => new THREE.MeshStandardMaterial({ color: "#c9b892", roughness: 0.9 }), []);
  const wood = useMemo(() => new THREE.MeshStandardMaterial({ color: "#6b4b2e", roughness: 0.8 }), []);
  const dark = useMemo(() => new THREE.MeshStandardMaterial({ color: "#15130e", roughness: 1 }), []);
  return (
    <group position={p} rotation={[0, rot, 0]} scale={s}>
      <mesh position={[0, 0.55, 0]} material={cloth} castShadow receiveShadow>
        <boxGeometry args={[3.2, 1.1, 3.2]} />
      </mesh>
      <mesh position={[0, 1.95, 0]} rotation={[0, Math.PI / 4, 0]} material={cloth} castShadow receiveShadow>
        <coneGeometry args={[2.45, 1.7, 4, 1, true]} />
      </mesh>
      {open && (
        <mesh position={[0, 0.55, 1.61]} material={dark}>
          <planeGeometry args={[0.9, 1.1]} />
        </mesh>
      )}
      <CY p={[0, 2.95, 0]} r={0.03} h={0.3} mat={wood} />
      {[
        [1, 1],
        [1, -1],
        [-1, 1],
        [-1, -1],
      ].map(([x, z], i) => (
        <group key={i}>
          <Tube a={[x * 1.6, 1.1, z * 1.6]} b={[x * 2.6, 0, z * 2.6]} r={0.008} mat={rope} />
          <CY p={[x * 2.6, 0.08, z * 2.6]} r={0.02} h={0.16} mat={wood} />
        </group>
      ))}
    </group>
  );
};

// ---------- 2.5-ton army truck (CCKW-like) with horn speakers ----------
export const Truck: React.FC<{ p: V3; rot?: number; speakers?: boolean; rubber?: boolean; sag?: number }> = ({ p, rot = 0, speakers = false, rubber = false, sag = 0 }) => {
  const m = useMats();
  const pbr = usePbr("green_metal_rust", [1, 1]);
  const planks = usePbr("weathered_planks", [2, 1]);
  const body = useMemo(
    () => new THREE.MeshStandardMaterial({ color: "#7d8457", roughness: rubber ? 0.45 : 0.75, metalness: rubber ? 0 : 0.3, ...(pbr ? { map: pbr.map, normalMap: pbr.normalMap } : {}) }),
    [pbr, rubber],
  );
  const wood = useMemo(() => new THREE.MeshStandardMaterial({ color: "#8b8f6a", roughness: 0.85, ...(planks ? { map: planks.map, normalMap: planks.normalMap } : {}) }), [planks]);
  const cloth = useCanvasCloth("#6b6a47", [2, 1]);
  const star = useStar();
  const sy = 1 - sag * 0.75;
  return (
    <group position={p} rotation={[0, rot, 0]} scale={[1 + sag * 0.2, sy, 1 + sag * 0.2]}>
      {/* wheels: front + tandem rear */}
      {[2.0, -0.9, -2.05].map((x) =>
        [-0.85, 0.85].map((z) => (
          <group key={`${x}${z}`} position={[x, 0.48, z]} rotation={[Math.PI / 2, 0, 0]}>
            <CY p={[0, 0, 0]} r={0.48} h={0.3} mat={m.rubber} seg={28} />
            <CY p={[0, z > 0 ? 0.16 : -0.16, 0]} r={0.24} h={0.02} mat={body} />
          </group>
        )),
      )}
      {/* chassis */}
      <RB p={[0, 0.85, 0]} s={[5.6, 0.22, 1.2]} r={0.04} mat={m.steel} />
      {/* hood + grille + fenders */}
      <RB p={[2.35, 1.35, 0]} s={[1.3, 0.75, 1.1]} r={0.1} mat={body} />
      <RB p={[3.02, 1.3, 0]} s={[0.06, 0.7, 0.95]} r={0.02} mat={m.steel} />
      {[-0.75, 0.75].map((z) => (
        <RB key={z} p={[2.2, 1.0, z]} s={[1.5, 0.08, 0.55]} r={0.04} mat={body} />
      ))}
      {[-0.42, 0.42].map((z) => (
        <group key={z}>
          <CY p={[3.06, 1.55, z]} r={0.11} h={0.1} rot={[0, 0, Math.PI / 2]} mat={m.steel} />
          <mesh position={[3.12, 1.55, z]} rotation={[0, Math.PI / 2, 0]} material={m.lampGlass}>
            <circleGeometry args={[0.09, 20]} />
          </mesh>
        </group>
      ))}
      {/* cab */}
      <RB p={[1.25, 1.65, 0]} s={[1.0, 1.35, 2.1]} r={0.08} mat={body} />
      <mesh position={[1.76, 2.0, 0]} rotation={[0, Math.PI / 2, 0]} material={m.glass}>
        <planeGeometry args={[1.8, 0.5]} />
      </mesh>
      {[-1.06, 1.06].map((z) => (
        <mesh key={z} position={[1.3, 2.0, z]} rotation={[0, z > 0 ? 0 : Math.PI, 0]} material={m.glass}>
          <planeGeometry args={[0.6, 0.45]} />
        </mesh>
      ))}
      {/* cargo bed with wooden sides */}
      <RB p={[-1.4, 1.05, 0]} s={[3.4, 0.14, 2.2]} r={0.03} mat={wood} />
      {[-1.08, 1.08].map((z) => (
        <RB key={z} p={[-1.4, 1.45, z]} s={[3.4, 0.7, 0.06]} r={0.02} mat={wood} />
      ))}
      <RB p={[-3.08, 1.45, 0]} s={[0.06, 0.7, 2.2]} r={0.02} mat={wood} />
      {[1.08, -1.08].map((z) => (
        <mesh key={z} position={[-1.4, 1.45, z * 1.03]} rotation={[0, z > 0 ? 0 : Math.PI, 0]}>
          <planeGeometry args={[0.5, 0.5]} />
          <meshStandardMaterial map={star} transparent alphaTest={0.3} roughness={0.8} />
        </mesh>
      ))}
      {!speakers && (
        <mesh position={[-1.4, 1.85, 0]} rotation={[0, 0, Math.PI / 2]} scale={[1, 1, 1.0]} material={cloth} castShadow>
          <cylinderGeometry args={[1.1, 1.1, 3.4, 20, 1, true, 0, Math.PI]} />
        </mesh>
      )}
      {speakers && (
        <group position={[-1.6, 1.15, 0]}>
          {/* amplifier racks */}
          <RB p={[0.9, 0.35, 0]} s={[0.7, 0.7, 1.4]} r={0.03} mat={m.steel} />
          {[0, 1, 2].map((i) => (
            <mesh key={i} position={[1.26, 0.18 + i * 0.22, 0]} rotation={[0, Math.PI / 2, 0]} material={m.lampGlass}>
              <planeGeometry args={[1.2, 0.04]} />
            </mesh>
          ))}
          {/* huge horn speakers aimed sideways (+z) */}
          {[
            [-0.6, 0.85, -0.45],
            [-0.6, 0.85, 0.45],
            [-0.6, 1.75, 0],
          ].map(([x, y, z], i) => (
            <group key={i} position={[x, y, z]} rotation={[0, 0, Math.PI / 2]}>
              <mesh material={m.steel} castShadow>
                <cylinderGeometry args={[0.55, 0.12, 1.2, 4, 1, true]} />
              </mesh>
              <RB p={[0, -0.75, 0]} s={[0.4, 0.35, 0.4]} r={0.04} mat={body} />
            </group>
          ))}
        </group>
      )}
    </group>
  );
};

// expanding sound-wave rings (additive glow)
export const SoundWaves: React.FC<{ p: V3; t: number; color?: string; rot?: number; scale?: number }> = ({ p, t, color = "#ffe1a8", rot = 0, scale = 1 }) => (
  <group position={p} rotation={[0, rot, 0]} scale={scale}>
    {[0, 1, 2, 3, 4].map((k) => {
      const ph = (t * 0.8 + k / 5) % 1;
      return (
        <mesh key={k} position={[-ph * 4, 0, 0]} rotation={[0, Math.PI / 2, 0]} scale={0.4 + ph * 3}>
          <torusGeometry args={[0.5, 0.02, 6, 64]} />
          <meshBasicMaterial color={new THREE.Color(color).multiplyScalar(2)} transparent opacity={(1 - ph) * 0.55} toneMapped={false} blending={THREE.AdditiveBlending} depthWrite={false} />
        </mesh>
      );
    })}
  </group>
);

// ---------- inflatable assault boat ----------
export const Boat: React.FC<{ p: V3; rot?: number; t?: number }> = ({ p, rot = 0, t = 0 }) => {
  const rub = useMemo(() => new THREE.MeshStandardMaterial({ color: "#3d4128", roughness: 0.5 }), []);
  const bob = Math.sin(t * 1.6 + p[0]) * 0.04;
  return (
    <group position={[p[0], p[1] + bob, p[2]]} rotation={[Math.sin(t + p[2]) * 0.03, rot, 0]}>
      {[-0.55, 0.55].map((z) => (
        <mesh key={z} position={[0, 0.2, z]} rotation={[0, 0, Math.PI / 2]} material={rub} castShadow>
          <capsuleGeometry args={[0.22, 2.6, 6, 16]} />
        </mesh>
      ))}
      <mesh position={[1.5, 0.2, 0]} rotation={[Math.PI / 2, 0, 0]} material={rub}>
        <capsuleGeometry args={[0.22, 0.7, 6, 16]} />
      </mesh>
      <RB p={[0, 0.06, 0]} s={[2.8, 0.06, 1.1]} r={0.02} mat={rub} />
    </group>
  );
};

// ---------- foot pump with hose ----------
export const Pump: React.FC<{ p: V3; press: number; hoseTo: V3 }> = ({ p, press, hoseTo }) => {
  const m = useMats();
  const hose = useMemo(() => {
    const a = new THREE.Vector3(...p).add(new THREE.Vector3(0.15, 0.05, 0));
    const b = new THREE.Vector3(...hoseTo);
    const mid = a.clone().lerp(b, 0.5);
    mid.y = 0.02;
    return new THREE.TubeGeometry(new THREE.CatmullRomCurve3([a, mid, b]), 30, 0.02, 8, false);
  }, [p.join(), hoseTo.join()]);
  return (
    <group>
      <group position={p}>
        <RB p={[0, 0.03, 0]} s={[0.35, 0.05, 0.2]} r={0.02} mat={m.steel} />
        <group position={[-0.12, 0.05, 0]} rotation={[0, 0, -0.5 + press * 0.35]}>
          <RB p={[0.2, 0.02, 0]} s={[0.38, 0.04, 0.16]} r={0.015} mat={m.rubber} />
        </group>
        <CY p={[0, 0.12, 0]} r={0.05} h={0.14} mat={m.steel} />
      </group>
      <mesh geometry={hose} material={m.rubber} castShadow />
    </group>
  );
};
