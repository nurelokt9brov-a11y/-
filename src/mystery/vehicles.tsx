import React, { useMemo } from "react";
import * as THREE from "three";
import { rand } from "../rat/kit";
import { tex } from "../ghost/sets";
import { usePbr } from "../ghost/assets";

type V3 = [number, number, number];
const std = (color: string, o: Partial<THREE.MeshStandardMaterialParameters> = {}) => new THREE.MeshStandardMaterial({ color, roughness: 0.7, ...o });

// ---------- hull: a box bent into a ship (bow at +x, keel at y=0, deck at y=H) ----------
export const hullGeometry = (L: number, B: number, H: number, bluff = 0.3) => {
  const g = new THREE.BoxGeometry(L, H, B, 32, 8, 10);
  g.translate(0, H / 2, 0);
  const p = g.attributes.position;
  for (let i = 0; i < p.count; i++) {
    const x = p.getX(i), y = p.getY(i), z = p.getZ(i);
    const u = x / (L / 2), v = y / H;
    let s = 1;
    if (u > bluff) s = 1 - Math.pow((u - bluff) / (1 - bluff), 1.7) * 0.97;
    if (u < -0.72) s = 1 - Math.pow((-u - 0.72) / 0.28, 2) * 0.3;
    const depth = 0.22 + 0.78 * Math.pow(v, 0.5);
    const sheer = H * 0.1 * u * u * v;
    const forefoot = u > 0.6 ? Math.pow((u - 0.6) / 0.4, 2) * H * 0.45 * (1 - v) : 0;
    p.setXYZ(i, x, y + sheer + forefoot, z * s * depth);
  }
  g.computeVertexNormals();
  return g;
};

const useHullTex = (top: string, bottom: string, stripe: string, band?: string) =>
  useMemo(
    () =>
      tex(64, 512, (c) => {
        c.fillStyle = top;
        c.fillRect(0, 0, 64, 512);
        if (band) {
          c.fillStyle = band;
          c.fillRect(0, 60, 64, 26);
        }
        c.fillStyle = stripe;
        c.fillRect(0, 512 - 190, 64, 10);
        c.fillStyle = bottom;
        c.fillRect(0, 512 - 180, 64, 180);
        for (let i = 0; i < 40; i++) {
          c.fillStyle = `rgba(0,0,0,${0.05 + rand(i) * 0.08})`;
          c.fillRect(0, rand(i * 3) * 512, 64, 2);
        }
        c.fillStyle = "rgba(120,90,60,0.12)";
        for (let i = 0; i < 30; i++) c.fillRect(rand(i * 7) * 64, 300 + rand(i * 5) * 40, 3, 30 + rand(i) * 60);
      }),
    [top, bottom, stripe, band],
  );

export const Hull: React.FC<{ L: number; B: number; H: number; top: string; bottom?: string; stripe?: string; band?: string; deck?: string; bluff?: number }> = ({ L, B, H, top, bottom = "#6b2a22", stripe = "#e8e2d0", band, deck = "#9c8460", bluff }) => {
  const geo = useMemo(() => hullGeometry(L, B, H, bluff), [L, B, H, bluff]);
  const map = useHullTex(top, bottom, stripe, band);
  const planks = usePbr("weathered_planks", [L / 4, B / 4]);
  const mats = useMemo(() => {
    const side = new THREE.MeshStandardMaterial({ map, roughness: 0.6, metalness: 0.05 });
    const d = new THREE.MeshStandardMaterial({ color: deck, roughness: 0.9, ...(planks ?? {}) });
    return [side, side, d, side, side, side];
  }, [map, planks, deck]);
  return <mesh geometry={geo} material={mats} castShadow receiveShadow />;
};

const Spar: React.FC<{ a: V3; b: V3; r: number; mat: THREE.Material }> = ({ a, b, r, mat }) => {
  const { pos, quat, len } = useMemo(() => {
    const A = new THREE.Vector3(...a), Bv = new THREE.Vector3(...b);
    const d = Bv.clone().sub(A);
    return { pos: A.clone().add(Bv).multiplyScalar(0.5), quat: new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 1, 0), d.clone().normalize()), len: d.length() };
  }, [...a, ...b]);
  return (
    <mesh position={pos} quaternion={quat} material={mat} castShadow>
      <cylinderGeometry args={[r, r, len, 8]} />
    </mesh>
  );
};

const useSailMat = (tatter: number) =>
  useMemo(() => {
    const map = tex(256, 256, (c) => {
      c.fillStyle = "#e9e0c8";
      c.fillRect(0, 0, 256, 256);
      c.strokeStyle = "rgba(90,70,40,0.25)";
      c.lineWidth = 2;
      for (let x = 0; x < 256; x += 28) {
        c.beginPath();
        c.moveTo(x, 0);
        c.lineTo(x, 256);
        c.stroke();
      }
      for (let i = 0; i < 40; i++) {
        c.fillStyle = `rgba(80,60,30,${0.04 + rand(i) * 0.07})`;
        c.beginPath();
        c.ellipse(rand(i * 2) * 256, rand(i * 5) * 256, 20 + rand(i) * 40, 10 + rand(i * 9) * 30, 0, 0, Math.PI * 2);
        c.fill();
      }
    });
    const alpha = tex(128, 128, (c) => {
      c.fillStyle = "#fff";
      c.fillRect(0, 0, 128, 128);
      c.fillStyle = "#000";
      for (let i = 0; i < tatter * 14; i++) {
        c.beginPath();
        const x = rand(i * 13) * 128, y = 90 + rand(i * 7) * 40;
        c.moveTo(x, 128);
        c.lineTo(x + 6 + rand(i) * 10, y);
        c.lineTo(x + 14 + rand(i * 3) * 12, 128);
        c.fill();
        c.beginPath();
        c.ellipse(rand(i * 31) * 128, rand(i * 17) * 100, 3 + rand(i) * 7, 2 + rand(i * 2) * 5, rand(i), 0, Math.PI * 2);
        c.fill();
      }
    });
    return new THREE.MeshStandardMaterial({ map, alphaMap: tatter > 0 ? alpha : null, alphaTest: 0.5, side: THREE.DoubleSide, roughness: 0.95 });
  }, [tatter]);

// square sail hanging from a yard, billowed forward along +x
const Sail: React.FC<{ y: number; x: number; w: number; h: number; billow: number; mat: THREE.Material; trap?: number }> = ({ y, x, w, h, billow, mat, trap = 0.85 }) => {
  const geo = useMemo(() => {
    const g = new THREE.PlaneGeometry(w, h, 12, 8);
    const p = g.attributes.position;
    for (let i = 0; i < p.count; i++) {
      const u = p.getX(i) / (w / 2), v = p.getY(i) / (h / 2);
      const sx = 1 - (1 - trap) * (0.5 - v / 2) * -1;
      const bulge = (1 - u * u) * (1 - v * v * 0.6) * billow;
      p.setXYZ(i, p.getX(i) * (v < 0 ? 1 + (1 - trap) * -v : 1), p.getY(i), bulge);
      void sx;
    }
    g.computeVertexNormals();
    g.rotateY(Math.PI / 2);
    return g;
  }, [w, h, billow, trap]);
  return <mesh geometry={geo} material={mat} position={[x + 0.25, y - h / 2, 0]} castShadow />;
};

// 19th-century two-masted sailing ship (brigantine). `bare`: no sails (frozen in), `tatter`: torn sails
export const SailShip: React.FC<{ hull?: string; band?: string; sails?: number; tatter?: number; bare?: boolean; wind?: number; lantern?: number }> = ({ hull = "#20201f", band, sails = 1, tatter = 0, bare = false, wind = 0, lantern = 0 }) => {
  const L = 30, B = 7, H = 5;
  const wood = useMemo(() => std("#5a4026", { roughness: 0.8 }), []);
  const rope = useMemo(() => std("#2a241c", { roughness: 1 }), []);
  const sail = useSailMat(tatter);
  const deckY = H + 0.2;
  const masts: { x: number; h: number; square: boolean }[] = [
    { x: 6.5, h: 24, square: true },
    { x: -5, h: 25, square: false },
  ];
  const b = 1.2 + Math.sin(wind) * 0.25;
  return (
    <group>
      <Hull L={L} B={B} H={H} top={hull} band={band} bottom="#5c3a28" stripe="#d9cfb4" deck="#8c7350" />
      {/* bulwark rail */}
      {[-1, 1].map((s) => (
        <mesh key={s} position={[-1, deckY + 0.45, s * (B / 2 - 0.35)]} material={wood} castShadow>
          <boxGeometry args={[L * 0.72, 0.15, 0.15]} />
        </mesh>
      ))}
      {/* deckhouse */}
      <mesh position={[-1, deckY + 0.7, 0]} material={wood} castShadow receiveShadow>
        <boxGeometry args={[5, 1.4, 3.2]} />
      </mesh>
      <mesh position={[-1, deckY + 1.45, 0]} material={rope} castShadow>
        <boxGeometry args={[5.4, 0.12, 3.6]} />
      </mesh>
      {/* bowsprit */}
      <Spar a={[L / 2 - 2, deckY + 0.5, 0]} b={[L / 2 + 9, deckY + 3.5, 0]} r={0.22} mat={wood} />
      {masts.map((m, i) => (
        <group key={i}>
          <Spar a={[m.x, H - 1, 0]} b={[m.x, deckY + m.h, 0]} r={0.32} mat={wood} />
          {/* shrouds */}
          {[-1, 1].map((s) => (
            <React.Fragment key={s}>
              <Spar a={[m.x - 1.2, deckY + 0.5, s * (B / 2)]} b={[m.x, deckY + m.h * 0.62, 0]} r={0.04} mat={rope} />
              <Spar a={[m.x + 0.6, deckY + 0.5, s * (B / 2)]} b={[m.x, deckY + m.h * 0.62, 0]} r={0.04} mat={rope} />
              <Spar a={[m.x - 2.2, deckY + 0.5, s * (B / 2)]} b={[m.x, deckY + m.h * 0.95, 0]} r={0.035} mat={rope} />
            </React.Fragment>
          ))}
          {m.square &&
            [0.4, 0.62, 0.82].map((k, j) => {
              const w = 13 - j * 2.6, y = deckY + m.h * k;
              return (
                <group key={j}>
                  <Spar a={[m.x, y, -w / 2]} b={[m.x, y, w / 2]} r={0.14} mat={wood} />
                  {!bare && sails > j / 3 && <Sail x={m.x} y={y} w={w * 0.98} h={j === 0 ? 5.2 : 4.3} billow={b * (1 - j * 0.15)} mat={sail} />}
                </group>
              );
            })}
          {!m.square && (
            <>
              <Spar a={[m.x, deckY + 2.5, 0]} b={[m.x - 11, deckY + 3, 0]} r={0.16} mat={wood} />
              <Spar a={[m.x, deckY + m.h * 0.6, 0]} b={[m.x - 9, deckY + m.h * 0.66, 0]} r={0.13} mat={wood} />
              {!bare && sails > 0.3 && <GaffSail x0={m.x} y0={deckY + 2.6} y1={deckY + m.h * 0.6} len={10.5} billow={b} mat={sail} />}
            </>
          )}
        </group>
      ))}
      {/* stays */}
      <Spar a={[6.5, deckY + 24, 0]} b={[L / 2 + 9, deckY + 3.5, 0]} r={0.04} mat={rope} />
      <Spar a={[-5, deckY + 25, 0]} b={[6.5, deckY + 20, 0]} r={0.04} mat={rope} />
      {!bare && sails > 0.5 && <Jib a={[6.5, deckY + 20, 0]} b={[L / 2 + 8, deckY + 3.4, 0]} c={[L / 2 - 1, deckY + 1.5, 0]} mat={sail} />}
      {lantern > 0 && (
        <group position={[-L / 2 + 2, deckY + 2.2, 0]}>
          <mesh>
            <sphereGeometry args={[0.25, 12, 8]} />
            <meshBasicMaterial color={new THREE.Color(3 * lantern, 2.2 * lantern, 1 * lantern)} toneMapped={false} />
          </mesh>
          <pointLight intensity={14 * lantern} distance={14} color="#ffc070" />
        </group>
      )}
    </group>
  );
};

const GaffSail: React.FC<{ x0: number; y0: number; y1: number; len: number; billow: number; mat: THREE.Material }> = ({ x0, y0, y1, len, billow, mat }) => {
  const geo = useMemo(() => {
    const g = new THREE.PlaneGeometry(1, 1, 10, 10);
    const p = g.attributes.position;
    for (let i = 0; i < p.count; i++) {
      const u = p.getX(i) + 0.5, v = p.getY(i) + 0.5;
      const top = y1 + u * 1.5;
      const y = y0 + (top - y0) * v;
      const x = x0 - 0.3 - u * len * (0.85 + 0.15 * v);
      p.setXYZ(i, x, y, Math.sin(u * Math.PI) * Math.sin(v * Math.PI) * billow * 0.8);
    }
    g.computeVertexNormals();
    return g;
  }, [x0, y0, y1, len, billow]);
  return <mesh geometry={geo} material={mat} castShadow />;
};

const Jib: React.FC<{ a: V3; b: V3; c: V3; mat: THREE.Material }> = ({ a, b, c, mat }) => {
  const geo = useMemo(() => {
    const g = new THREE.BufferGeometry();
    g.setAttribute("position", new THREE.Float32BufferAttribute([...a, ...b, c[0], c[1], c[2] + 0.6], 3));
    g.setAttribute("uv", new THREE.Float32BufferAttribute([0, 1, 1, 0, 0, 0], 2));
    g.computeVertexNormals();
    return g;
  }, [...a, ...b, ...c]);
  return <mesh geometry={geo} material={mat} />;
};

// window strip texture for superstructures
const useWindows = (base: string, lit: number, rows = 1) =>
  useMemo(
    () =>
      tex(512, 64 * rows, (c) => {
        c.fillStyle = base;
        c.fillRect(0, 0, 512, 64 * rows);
        for (let r = 0; r < rows; r++)
          for (let x = 8; x < 512; x += 22) {
            const on = rand(x + r * 77) < lit;
            c.fillStyle = on ? "#ffd890" : "#2a3440";
            c.beginPath();
            c.arc(x + 6, r * 64 + 30, 6, 0, Math.PI * 2);
            c.fill();
          }
      }),
    [base, lit, rows],
  );

// Edwardian passenger-cargo liner (SS Waratah): black hull, white superstructure, one tall funnel, four masts
export const Steamer: React.FC<{ lit?: number; smoke?: number; t?: number }> = ({ lit = 0.3, smoke = 1, t = 0 }) => {
  const L = 90, B = 14, H = 9;
  const win = useWindows("#efeae0", lit, 2);
  const white = useMemo(() => new THREE.MeshStandardMaterial({ map: win, roughness: 0.6, emissive: new THREE.Color("#ffd890"), emissiveMap: win, emissiveIntensity: lit > 0.5 ? 0.6 : 0 }), [win, lit]);
  const plain = useMemo(() => std("#ece7dc"), []);
  const funnel = useMemo(() => std("#1a1a1a", { roughness: 0.5 }), []);
  const mast = useMemo(() => std("#6b5236"), []);
  const rope = useMemo(() => std("#222"), []);
  return (
    <group>
      <Hull L={L} B={B} H={H} top="#151517" bottom="#7a2a22" stripe="#e9e4d8" deck="#a08a68" bluff={0.45} />
      <mesh position={[2, H + 1.6, 0]} material={[white, white, plain, plain, white, white]} castShadow receiveShadow>
        <boxGeometry args={[38, 3.2, B * 0.82]} />
      </mesh>
      <mesh position={[4, H + 4.6, 0]} material={[white, white, plain, plain, white, white]} castShadow receiveShadow>
        <boxGeometry args={[24, 2.8, B * 0.7]} />
      </mesh>
      <mesh position={[10, H + 7.2, 0]} material={plain} castShadow>
        <boxGeometry args={[6, 2.4, B * 0.9]} />
      </mesh>
      <mesh position={[0, H + 12, 0]} material={funnel} castShadow>
        <cylinderGeometry args={[2.3, 2.6, 13, 24]} />
      </mesh>
      <mesh position={[0, H + 6.2, 0]} material={plain}>
        <cylinderGeometry args={[2.62, 2.62, 1.2, 24]} />
      </mesh>
      {[34, 22, -24, -36].map((x, i) => (
        <React.Fragment key={i}>
          <Spar a={[x, H, 0]} b={[x, H + 24, 0]} r={0.35} mat={mast} />
          <Spar a={[x, H + 22, 0]} b={[i < 2 ? x + 12 : x - 12, H + 0.5, 0]} r={0.05} mat={rope} />
          <Spar a={[x - 2, H + 10, -4]} b={[x - 2, H + 10, 4]} r={0.2} mat={mast} />
        </React.Fragment>
      ))}
      {smoke > 0 && <Smoke p={[0, H + 18.5, 0]} t={t} amount={smoke} />}
    </group>
  );
};

// US Navy collier (USS Cyclops): grey, tall bridge forward, rows of coaling gantries
export const Collier: React.FC<{ t?: number; smoke?: number }> = ({ t = 0, smoke = 1 }) => {
  const L = 100, B = 16, H = 10;
  const grey = useMemo(() => std("#8a9096", { roughness: 0.65 }), []);
  const dark = useMemo(() => std("#5d6368", { roughness: 0.7 }), []);
  const win = useWindows("#8a9096", 0.1, 1);
  const bridge = useMemo(() => new THREE.MeshStandardMaterial({ map: win, roughness: 0.6 }), [win]);
  return (
    <group>
      <Hull L={L} B={B} H={H} top="#80868c" bottom="#6a2c24" stripe="#2a2a2a" deck="#7a7468" bluff={0.5} />
      {/* bridge castle forward */}
      <mesh position={[36, H + 4, 0]} material={[bridge, bridge, grey, grey, bridge, bridge]} castShadow>
        <boxGeometry args={[8, 8, B * 0.75]} />
      </mesh>
      <mesh position={[36, H + 9, 0]} material={dark} castShadow>
        <boxGeometry args={[5, 2.2, B * 0.85]} />
      </mesh>
      {/* coaling gantries: tall goalposts with crossbeams and booms */}
      {[24, 14, 4, -6, -16, -26].map((x, i) => (
        <group key={i}>
          {[-1, 1].map((s) => (
            <Spar key={s} a={[x, H, s * 5.5]} b={[x, H + 24, s * 5.5]} r={0.45} mat={grey} />
          ))}
          <Spar a={[x, H + 24, -6.5]} b={[x, H + 24, 6.5]} r={0.5} mat={grey} />
          <Spar a={[x, H + 16, -5.5]} b={[x, H + 16, 5.5]} r={0.3} mat={grey} />
          {[-1, 1].map((s) => (
            <Spar key={`b${s}`} a={[x, H + 2, s * 5.5]} b={[x - 6, H + 14, s * 9]} r={0.22} mat={dark} />
          ))}
        </group>
      ))}
      {/* aft superstructure and funnel */}
      <mesh position={[-38, H + 3, 0]} material={grey} castShadow>
        <boxGeometry args={[14, 6, B * 0.7]} />
      </mesh>
      <mesh position={[-38, H + 11, 0]} material={dark} castShadow>
        <cylinderGeometry args={[1.8, 2, 12, 20]} />
      </mesh>
      <Spar a={[44, H + 4, 0]} b={[44, H + 30, 0]} r={0.4} mat={grey} />
      <Spar a={[-44, H + 4, 0]} b={[-44, H + 26, 0]} r={0.4} mat={grey} />
      {smoke > 0 && <Smoke p={[-38, H + 17.5, 0]} t={t} amount={smoke} />}
    </group>
  );
};

// soft smoke puffs drifting back (-x)
export const Smoke: React.FC<{ p: V3; t: number; amount?: number; color?: string }> = ({ p, t, amount = 1, color = "#3a3a3c" }) => {
  const map = useMemo(
    () =>
      tex(128, 128, (c) => {
        const g = c.createRadialGradient(64, 64, 4, 64, 64, 62);
        g.addColorStop(0, "rgba(255,255,255,0.9)");
        g.addColorStop(0.5, "rgba(255,255,255,0.4)");
        g.addColorStop(1, "rgba(255,255,255,0)");
        c.fillStyle = g;
        c.fillRect(0, 0, 128, 128);
      }),
    [],
  );
  const n = 16;
  return (
    <group position={p}>
      {Array.from({ length: n }, (_, i) => {
        const age = ((t * 0.35 + i / n) % 1);
        const s = 3 + age * 14;
        return (
          <sprite key={i} position={[-age * 40 - rand(i) * 3, age * 10 + rand(i * 3) * 2, (rand(i * 7) - 0.5) * 4 * age]} scale={[s, s, s]}>
            <spriteMaterial map={map} color={color} transparent opacity={(1 - age) * 0.55 * amount} depthWrite={false} />
          </sprite>
        );
      })}
    </group>
  );
};

// ---------- aircraft (nose at +x) ----------
const lathe = (prof: [number, number][], seg = 28) => {
  const g = new THREE.LatheGeometry(prof.map(([x, r]) => new THREE.Vector2(Math.max(r, 0.001), x)), seg);
  g.rotateZ(-Math.PI / 2);
  return g;
};
const wingGeo = (span: number, root: number, tip: number, sweep: number, th: number, dihedral = 0.05) => {
  const g = new THREE.BoxGeometry(1, th, 1, 1, 1, 8);
  const p = g.attributes.position;
  for (let i = 0; i < p.count; i++) {
    const zN = p.getZ(i) + 0.5; // 0 root .. 1 tip (one side)
    const chord = root + (tip - root) * zN;
    const x = p.getX(i) * chord - sweep * zN;
    p.setXYZ(i, x, p.getY(i) * (1 - zN * 0.5) + dihedral * span * zN, zN * span);
  }
  g.computeVertexNormals();
  return g;
};
const Wing: React.FC<{ span: number; root: number; tip: number; sweep?: number; th?: number; p?: V3; mat: THREE.Material; dihedral?: number }> = ({ span, root, tip, sweep = 0, th = 0.3, p = [0, 0, 0], mat, dihedral }) => {
  const g = useMemo(() => wingGeo(span, root, tip, sweep, th, dihedral), [span, root, tip, sweep, th, dihedral]);
  return (
    <group position={p}>
      <mesh geometry={g} material={mat} castShadow />
      <mesh geometry={g} material={mat} scale={[1, 1, -1]} castShadow />
    </group>
  );
};
const Prop: React.FC<{ p: V3; r: number; t: number; mat: THREE.Material }> = ({ p, r, t, mat }) => (
  <group position={p}>
    <mesh rotation={[t * 40, 0, 0]}>
      <circleGeometry args={[r, 32]} />
      <meshBasicMaterial color="#c8ccd0" transparent opacity={0.18} side={THREE.DoubleSide} depthWrite={false} />
    </mesh>
    <mesh material={mat} rotation={[0, 0, Math.PI / 2]}>
      <coneGeometry args={[0.25 * r, 0.5 * r, 16]} />
    </mesh>
  </group>
);

// Grumman TBF Avenger (Flight 19): navy blue-grey, big greenhouse canopy
export const Avenger: React.FC<{ t: number; lit?: number; clear?: boolean }> = ({ t, lit = 0, clear }) => {
  const body = useMemo(() => std("#4c6173", { roughness: 0.55, metalness: 0.2 }), []);
  const glass = useMemo(() => std("#9cc4d8", { roughness: 0.1, metalness: 0.4, emissive: new THREE.Color("#7ab0c8"), emissiveIntensity: lit, ...(clear ? { transparent: true, opacity: 0.25, depthWrite: false } : {}) }), [lit, clear]);
  const fus = useMemo(() => lathe([[5.2, 0.05], [5.0, 0.7], [4.4, 0.85], [2, 0.95], [-1, 0.85], [-4.5, 0.45], [-6.2, 0.15]]), []);
  return (
    <group>
      <mesh geometry={fus} material={body} castShadow />
      <mesh position={[1.4, 0.9, 0]} scale={[3.6, 0.7, 0.62]} material={glass}>
        <sphereGeometry args={[1, 20, 12]} />
      </mesh>
      <mesh position={[-0.6, 0.95, 0]} material={body}>
        <sphereGeometry args={[0.55, 16, 10]} />
      </mesh>
      <Wing span={8} root={3} tip={1.4} sweep={-0.4} th={0.35} p={[1.4, -0.45, 0]} mat={body} dihedral={0.06} />
      <Wing span={2.8} root={1.6} tip={0.8} sweep={-0.2} th={0.14} p={[-5.4, 0.1, 0]} mat={body} />
      <mesh position={[-5.4, 1.2, 0]} rotation={[0, 0, -0.35]} material={body}>
        <boxGeometry args={[1.8, 2.2, 0.14]} />
      </mesh>
      <Prop p={[5.3, 0, 0]} r={2} t={t} mat={body} />
    </group>
  );
};

// Lockheed Electra 10E (Earhart): polished aluminium, twin engines, twin fins
export const Electra: React.FC<{ t: number; clear?: boolean }> = ({ t, clear }) => {
  const alu = useMemo(() => std("#c9cdd2", { roughness: 0.25, metalness: 0.85 }), []);
  const glass = useMemo(() => std("#2a3a48", { roughness: 0.1, metalness: 0.5, ...(clear ? { transparent: true, opacity: 0.45, depthWrite: false } : {}) }), [clear]);
  const fus = useMemo(() => lathe([[6, 0.05], [5.8, 0.6], [4.5, 0.95], [1, 1.0], [-3, 0.8], [-6, 0.25]]), []);
  const nac = useMemo(() => lathe([[2.2, 0.05], [2.0, 0.55], [1, 0.6], [-1.2, 0.35]], 20), []);
  return (
    <group>
      <mesh geometry={fus} material={alu} castShadow />
      <mesh position={[4.6, 0.55, 0]} scale={[1.1, 0.42, 0.75]} material={glass}>
        <sphereGeometry args={[1, 16, 10]} />
      </mesh>
      {[-1.2, 0.2, 1.6].map((x) =>
        [-1, 1].map((s) => (
          <mesh key={`${x}${s}`} position={[x, 0.3, s * 0.98]} material={glass}>
            <boxGeometry args={[0.6, 0.35, 0.05]} />
          </mesh>
        )),
      )}
      <Wing span={8.4} root={3.2} tip={1.4} sweep={-0.5} th={0.3} p={[1.6, -0.5, 0]} mat={alu} dihedral={0.04} />
      {[-1, 1].map((s) => (
        <group key={s}>
          <mesh geometry={nac} material={alu} position={[2.6, -0.4, s * 2.6]} castShadow />
          <Prop p={[4.85, -0.4, s * 2.6]} r={1.3} t={t} mat={alu} />
        </group>
      ))}
      <Wing span={2.8} root={1.6} tip={1.1} th={0.12} p={[-5.6, 0.2, 0]} mat={alu} />
      {[-1, 1].map((s) => (
        <mesh key={s} position={[-5.9, 0.9, s * 2.8]} material={alu}>
          <boxGeometry args={[1.3, 1.9, 0.1]} />
        </mesh>
      ))}
    </group>
  );
};

// Generic wide-body twin jet (MH370 was a Boeing 777); white with grey belly, no airline livery
export const Jet: React.FC<{ lights?: number; t?: number }> = ({ lights = 1, t = 0 }) => {
  const white = useMemo(() => std("#f2f3f5", { roughness: 0.35, metalness: 0.2 }), []);
  const grey = useMemo(() => std("#9aa0a8", { roughness: 0.4, metalness: 0.5 }), []);
  const dark = useMemo(() => std("#1c2028", { roughness: 0.3 }), []);
  const fus = useMemo(() => lathe([[32, 0.05], [31, 1.4], [28.5, 2.9], [24, 3.1], [-18, 3.1], [-26, 2.0], [-31, 0.6], [-32, 0.2]], 36), []);
  const eng = useMemo(() => lathe([[3, 1.7], [2.5, 1.95], [-2, 1.8], [-3.6, 1.0]], 28), []);
  const blink = Math.sin(t * Math.PI * 2 * 1.1) > 0.85 ? 1 : 0;
  return (
    <group>
      <mesh geometry={fus} material={white} castShadow />
      <mesh position={[29.5, 1.4, 0]} scale={[1.6, 0.5, 2.2]} material={dark}>
        <sphereGeometry args={[1, 16, 8, 0, Math.PI * 2, 0, Math.PI / 2]} />
      </mesh>
      <Wing span={30} root={12} tip={2.5} sweep={14} th={0.8} p={[4, -1.6, 0]} mat={white} dihedral={0.06} />
      {[-1, 1].map((s) => (
        <mesh key={s} geometry={eng} material={grey} position={[2.5, -3.4, s * 9.5]} castShadow />
      ))}
      <Wing span={10} root={6} tip={2} sweep={6} th={0.4} p={[-26, 0.6, 0]} mat={white} />
      <mesh position={[-28, 6.5, 0]} rotation={[0, 0, -0.6]} material={white}>
        <boxGeometry args={[7, 10, 0.4]} />
      </mesh>
      {/* nav lights: red left (+z when nose is +x... port side is +z here), green right, white strobe */}
      <mesh position={[-6, 0.4, 30]}>
        <sphereGeometry args={[0.35, 8, 6]} />
        <meshBasicMaterial color={new THREE.Color(4 * lights, 0.2, 0.2)} toneMapped={false} />
      </mesh>
      <mesh position={[-6, 0.4, -30]}>
        <sphereGeometry args={[0.35, 8, 6]} />
        <meshBasicMaterial color={new THREE.Color(0.2, 4 * lights, 0.4)} toneMapped={false} />
      </mesh>
      <mesh position={[0, 3.3, 0]}>
        <sphereGeometry args={[0.3 + blink * 0.3, 8, 6]} />
        <meshBasicMaterial color={new THREE.Color(1 + blink * 8 * lights, 0.3, 0.3)} toneMapped={false} />
      </mesh>
    </group>
  );
};

// Martin PBM Mariner flying boat (the Flight 19 rescue plane): gull wing, twin engines, twin fins
export const Mariner: React.FC<{ t: number }> = ({ t }) => {
  const body = useMemo(() => std("#5a6e80", { roughness: 0.5, metalness: 0.2 }), []);
  const belly = useMemo(() => std("#d9dde0", { roughness: 0.5 }), []);
  const hull = useMemo(() => lathe([[11, 0.1], [10, 1.1], [7, 1.6], [0, 1.7], [-6, 1.2], [-12, 0.35]]), []);
  const nac = useMemo(() => lathe([[2.4, 0.05], [2.2, 0.7], [0, 0.75], [-2.5, 0.35]], 20), []);
  return (
    <group>
      <mesh geometry={hull} material={body} castShadow />
      <mesh position={[0, -0.9, 0]} scale={[9, 0.8, 1.2]} material={belly}>
        <sphereGeometry args={[1, 20, 8]} />
      </mesh>
      {[-1, 1].map((s) => (
        <group key={s}>
          <mesh position={[1.5, 2.6, s * 3.2]} rotation={[s * -0.5, 0, 0]} material={body} castShadow>
            <boxGeometry args={[3.2, 0.35, 6.4]} />
          </mesh>
          <mesh position={[1.4, 3.9, s * 13]} material={body} castShadow>
            <boxGeometry args={[2.6, 0.3, 14]} />
          </mesh>
          <mesh geometry={nac} material={body} position={[2.6, 3.6, s * 6.6]} castShadow />
          <Prop p={[5.1, 3.6, s * 6.6]} r={1.8} t={t} mat={body} />
          <mesh position={[0.8, 2.3, s * 19]} material={belly}>
            <boxGeometry args={[1.4, 0.6, 0.5]} />
          </mesh>
          <mesh position={[-11.2, 2.2, s * 3.3]} material={body}>
            <boxGeometry args={[1.8, 2.6, 0.15]} />
          </mesh>
        </group>
      ))}
      <mesh position={[-11, 1.0, 0]} material={body}>
        <boxGeometry args={[2.2, 0.15, 7]} />
      </mesh>
    </group>
  );
};
