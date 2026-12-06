import React, { useMemo } from "react";
import * as THREE from "three";
import { Bulb, Shaft, Dust, rand } from "../rat/kit";
import { usePbr, Sky, Model, GrassField } from "./assets";
import { tex, RB, CY, Tank } from "./sets";
import { useCanvasCloth } from "./props";

type V3 = [number, number, number];

const Floor: React.FC<{ id: string; size: number; repeat: number; color?: string; y?: number }> = ({ id, size, repeat, color = "#ffffff", y = 0 }) => {
  const pbr = usePbr(id, [repeat, repeat]);
  if (!pbr) return null;
  return (
    <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, y, 0]} receiveShadow>
      <planeGeometry args={[size, size]} />
      <meshStandardMaterial {...pbr} color={color} roughness={1} />
    </mesh>
  );
};

const Sun: React.FC<{ p: V3; i: number; color?: string; size?: number }> = ({ p, i, color = "#fff1d8", size = 12 }) => (
  <directionalLight
    position={p}
    intensity={i}
    color={color}
    castShadow
    shadow-mapSize={[4096, 4096]}
    shadow-camera-left={-size}
    shadow-camera-right={size}
    shadow-camera-top={size}
    shadow-camera-bottom={-size}
    shadow-camera-far={80}
    shadow-bias={-0.0004}
    shadow-normalBias={0.02}
  />
);

// Stencilled cloth banner / paper with text
export const useStencil = (lines: string[], o: { bg: string; fg: string; w?: number; h?: number; font?: string; border?: string; rot?: number }) =>
  useMemo(() => {
    const w = o.w ?? 512, h = o.h ?? 256;
    return tex(w, h, (c) => {
      c.fillStyle = o.bg;
      c.fillRect(0, 0, w, h);
      for (let i = 0; i < 400; i++) {
        c.fillStyle = `rgba(60,45,20,${rand(i) * 0.06})`;
        c.fillRect(rand(i * 3) * w, rand(i * 7) * h, 3 + rand(i) * 14, 3 + rand(i * 5) * 14);
      }
      if (o.border) {
        c.strokeStyle = o.border;
        c.lineWidth = 10;
        c.strokeRect(16, 16, w - 32, h - 32);
      }
      c.save();
      c.translate(w / 2, h / 2);
      c.rotate(o.rot ?? 0);
      c.fillStyle = o.fg;
      c.textAlign = "center";
      c.textBaseline = "middle";
      let size = (h * 0.62) / lines.length;
      const fam = o.font ?? "Impact, 'DejaVu Sans', sans-serif";
      c.font = `900 ${size}px ${fam}`;
      while (size > 8 && Math.max(...lines.map((l) => c.measureText(l).width)) > w * 0.82) {
        size -= 3;
        c.font = `900 ${size}px ${fam}`;
      }
      lines.forEach((l, i) => c.fillText(l, 0, (i - (lines.length - 1) / 2) * size * 1.1));
      c.restore();
    });
  }, [lines.join("|"), o.bg, o.fg, o.w, o.h, o.border, o.rot]);

// ---------- big workshop tent (artists, sound engineers) ----------
export const Workshop: React.FC<{ frame: number }> = ({ frame }) => {
  const cloth = useCanvasCloth("#7a7350", [4, 2]);
  const wood = useMemo(() => new THREE.MeshStandardMaterial({ color: "#6b4b2e", roughness: 0.75 }), []);
  const banner = useStencil(["GHOST", "ARMY"], { bg: "#d9cfae", fg: "#3a3f26", border: "#3a3f26", w: 512, h: 400 });
  const painting = useStencil(["★"], { bg: "#efe6cf", fg: "#5b6236", w: 256, h: 256 });
  return (
    <group>
      <Sky id="spaichingen_hill" intensity={0.25} bg={0.0} />
      <hemisphereLight args={["#d9c49a", "#2a1d12", 0.35]} />
      <Floor id="brown_mud" size={16} repeat={4} color="#b8a58a" />
      {/* canvas walls and roof */}
      <mesh position={[0, 2.2, -3.2]} material={cloth} receiveShadow>
        <planeGeometry args={[12, 4.4]} />
      </mesh>
      {[-5.2, 5.2].map((x) => (
        <mesh key={x} position={[x, 2.2, 0]} rotation={[0, Math.PI / 2, 0]} material={cloth} receiveShadow>
          <planeGeometry args={[9, 4.4]} />
        </mesh>
      ))}
      {[-1, 1].map((s) => (
        <mesh key={s} position={[s * 2.6, 4.6, 0]} rotation={[0, 0, s * -0.42]} material={cloth}>
          <boxGeometry args={[5.8, 0.02, 9]} />
        </mesh>
      ))}
      <CY p={[0, 5.65, 0]} r={0.07} h={9} rot={[Math.PI / 2, 0, 0]} mat={wood} />
      {/* light: hanging lanterns + a warm practical, door light from the right */}
      <Model id="wooden_lantern_01" p={[-1.4, 2.7, -0.6]} s={1.2} />
      <Bulb p={[-1.4, 2.85, -0.6]} color="#ffb060" intensity={9} distance={10} size={0.04} glow={5} shadow />
      <Model id="wooden_lantern_01" p={[1.9, 2.7, -1.2]} s={1.2} />
      <Bulb p={[1.9, 2.85, -1.2]} color="#ffb060" intensity={7} distance={9} size={0.04} glow={5} />
      <spotLight position={[5, 3, 1.5]} angle={0.5} penumbra={0.6} intensity={30} color="#fff0d0" target-position={[0, 0.5, -1]} castShadow shadow-mapSize={[2048, 2048]} />
      <Shaft p={[2.8, 2.0, 0.6]} rot={[0, 0, 1.0]} top={0.3} bottom={1.4} len={5} color="#fff0cc" opacity={0.08} />
      <Dust center={[1, 1.8, 0]} spread={[5, 3, 3]} frame={frame} n={70} />
      {/* banner on the back wall */}
      <mesh position={[0, 3.0, -3.15]}>
        <planeGeometry args={[2.4, 1.9]} />
        <meshStandardMaterial map={banner} roughness={0.95} />
      </mesh>
      {/* workbenches, crates, radio, half-inflated decoy */}
      <Model id="WoodenTable_01" p={[1.7, 0, 0.1]} s={1.1} r={Math.PI / 2} />
      <Model id="vintage_radio_transceiver" p={[1.45, 0.82, 0.1]} s={1.3} r={-0.4} />
      <Model id="wooden_military_crate" p={[-3.4, 0, -1.8]} s={1.2} r={0.3} />
      <Model id="old_military_crate" p={[-3.1, 0, -0.6]} s={1.1} r={-0.2} />
      <Model id="metal_jerrycan_green" p={[3.6, 0, -1.6]} s={1} r={0.6} />
      <Model id="folding_wooden_stool" p={[-1.2, 0, 0.6]} s={1} />
      <Tank p={[2.6, 0, -2.0]} rot={-0.25} scale={0.62} rubber sag={0.55} />
      {/* easel with painting */}
      <group position={[-2.0, 0, -0.9]} rotation={[0, 0.4, 0]}>
        <CY p={[-0.35, 0.85, 0]} r={0.022} h={1.75} rot={[0, 0, 0.12]} mat={wood} />
        <CY p={[0.35, 0.85, 0]} r={0.022} h={1.75} rot={[0, 0, -0.12]} mat={wood} />
        <CY p={[0, 0.8, -0.3]} r={0.02} h={1.7} rot={[-0.3, 0, 0]} mat={wood} />
        <mesh position={[0, 1.25, 0.04]} castShadow>
          <boxGeometry args={[0.85, 0.85, 0.03]} />
          <meshStandardMaterial map={painting} roughness={0.9} />
        </mesh>
      </group>
    </group>
  );
};

// ---------- small French/German town street (photo HDRI + cobblestones) ----------
export const Town: React.FC<{ frame: number }> = ({ frame }) => (
  <group>
    <Sky id="cobblestone_parish_road" intensity={0.9} bg={1.0} rotation={0} />
    <Sun p={[-8, 12, 6]} i={2.2} color="#fff0d6" />
    <Floor id="grassy_cobblestone" size={9} repeat={3} color="#cfc8bb" y={0.0} />
    <Model id="round_wooden_table_01" p={[0.15, 0, -0.4]} s={1.0} />
    <Model id="WoodenChair_01" p={[-0.65, 0, -0.5]} s={1.0} r={1.3} />
    <Model id="WoodenChair_01" p={[0.95, 0, -0.6]} s={1.0} r={-1.6} />
    <Model id="wooden_barrels_01" p={[2.4, 0, -2.2]} s={1.0} r={0.4} />
    <Model id="wooden_crate_01" p={[-2.4, 0, -1.8]} s={1.2} r={0.2} />
    <Dust center={[0, 1.6, 0]} spread={[5, 3, 3]} frame={frame} n={30} color="#fff6dd" />
  </group>
);

// ---------- the Rhine at night ----------
export const useRipple = () =>
  useMemo(() => {
    const t = tex(
      256,
      256,
      (c) => {
        c.fillStyle = "rgb(128,128,255)";
        c.fillRect(0, 0, 256, 256);
        for (let i = 0; i < 900; i++) {
          const x = rand(i) * 256, y = rand(i * 3.3) * 256, w = 10 + rand(i * 7) * 40;
          c.fillStyle = `rgba(${100 + rand(i * 5) * 56},${110 + rand(i * 9) * 36},255,0.35)`;
          c.fillRect(x, y, w, 2 + rand(i) * 3);
        }
      },
      [30, 14],
    );
    t.colorSpace = THREE.NoColorSpace;
    return t;
  }, []);

export const NightRiver: React.FC<{ frame: number; decoys?: boolean }> = ({ frame, decoys = true }) => {
  const t = frame / 30;
  const ripple = useRipple();
  ripple.offset.set(t * 0.01, t * 0.02);
  const bank = usePbr("leafy_grass", [20, 6]);
  return (
    <group>
      <Sky id="qwantani_night_puresky" intensity={0.5} bg={1.4} />
      <hemisphereLight args={["#4060a0", "#0a0d10", 0.25]} />
      <directionalLight position={[8, 12, -14]} intensity={0.9} color="#9db4ff" castShadow shadow-mapSize={[2048, 2048]} shadow-camera-left={-14} shadow-camera-right={14} shadow-camera-top={14} shadow-camera-bottom={-14} />
      {/* near bank */}
      {bank && (
        <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, 0, 6]} receiveShadow>
          <planeGeometry args={[70, 14]} />
          <meshStandardMaterial {...bank} color="#6f7f5e" roughness={1} />
        </mesh>
      )}
      <GrassField x={[-6, 6]} z={[0.4, 8]} n={420} seed={9} s={1.4} />
      {/* water */}
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, -0.2, -12]} receiveShadow>
        <planeGeometry args={[120, 25]} />
        <meshPhysicalMaterial color="#0c1520" roughness={0.08} metalness={0.2} normalMap={ripple} normalScale={new THREE.Vector2(0.6, 0.6)} clearcoat={1} envMapIntensity={1.5} />
      </mesh>
      {/* far bank: dark tree line */}
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, 0.1, -32]}>
        <planeGeometry args={[140, 16]} />
        <meshStandardMaterial color="#10150e" roughness={1} />
      </mesh>
      {Array.from({ length: 30 }).map((_, i) => (
        <mesh key={i} position={[-45 + i * 3.2 + rand(i) * 2, 1.4 + rand(i * 3) * 1.2, -28 - rand(i * 5) * 3]} scale={[1.4 + rand(i) * 1.2, 1.8 + rand(i * 2), 1.4]}>
          <sphereGeometry args={[1, 10, 8]} />
          <meshStandardMaterial color="#0d120c" roughness={1} />
        </mesh>
      ))}
      {/* flares hanging in the sky */}
      {[-7, 2, 9].map((x, i) => {
        const ph = (t * 0.1 + i * 0.33) % 1;
        return <Bulb key={i} p={[x, 10 - ph * 5, -18 - i * 3]} color="#ffcf7a" intensity={18 * (1 - ph * 0.5)} distance={40} size={0.1} glow={10} />;
      })}
      {/* searchlights sweeping */}
      <Shaft p={[-10, 6, -24]} rot={[0.15, 0, -0.45 + Math.sin(t * 0.5) * 0.18]} top={0.08} bottom={1.8} len={16} color="#d8e4ff" opacity={0.09} />
      <Shaft p={[11, 6, -24]} rot={[0.15, 0, 0.45 + Math.sin(t * 0.4 + 1) * 0.18]} top={0.08} bottom={1.8} len={16} color="#d8e4ff" opacity={0.09} />
      <Model id="portable_searchlight" p={[3.2, 0, 1.2]} s={1.3} r={-2.4} />
      <Bulb p={[3.0, 1.05, 0.9]} color="#e8f0ff" intensity={8} distance={14} size={0.05} glow={8} />
      {decoys &&
        [-5, -1.5, 3.5].map((x, i) => <Tank key={i} p={[x, 0, -0.5 - i * 1.3]} rot={0.2 + i * 0.1} scale={0.75} rubber />)}
    </group>
  );
};

// ---------- archive office (top secret) ----------
export const Office: React.FC<{ frame: number }> = ({ frame }) => {
  const wall = usePbr("painted_plaster_wall", [3, 2]);
  return (
    <group>
      <Sky id="spaichingen_hill" intensity={0.15} bg={0.0} />
      <hemisphereLight args={["#8090b0", "#2a1d12", 0.25]} />
      <Floor id="wood_floor_worn" size={12} repeat={3} />
      {wall && (
        <>
          <mesh position={[0, 2.2, -2.6]} receiveShadow>
            <planeGeometry args={[10, 4.4]} />
            <meshStandardMaterial {...wall} color="#a9b39a" />
          </mesh>
          <mesh position={[-3.2, 2.2, 0]} rotation={[0, Math.PI / 2, 0]} receiveShadow>
            <planeGeometry args={[8, 4.4]} />
            <meshStandardMaterial {...wall} color="#a9b39a" />
          </mesh>
        </>
      )}
      <Model id="vintage_cabinet_01" p={[-2.4, 0, -2.2]} s={1.1} />
      <Model id="WoodenTable_01" p={[0, 0, 0]} s={1.15} />
      <Model id="wooden_military_crate" p={[2.2, 0, -1.8]} s={1.1} r={-0.3} />
      {/* desk lamp */}
      <group position={[0.75, 0.86, -0.15]}>
        <CY p={[0, 0.02, 0]} r={0.09} h={0.04} mat={new THREE.MeshStandardMaterial({ color: "#2f3a2a", metalness: 0.6, roughness: 0.4 })} />
        <CY p={[0, 0.22, 0]} r={0.012} h={0.4} mat={new THREE.MeshStandardMaterial({ color: "#2f3a2a", metalness: 0.6, roughness: 0.4 })} />
        <mesh position={[-0.08, 0.42, 0.05]} rotation={[0.3, 0, 0.5]}>
          <cylinderGeometry args={[0.06, 0.15, 0.16, 24, 1, true]} />
          <meshStandardMaterial color="#2f5a3e" side={THREE.DoubleSide} metalness={0.5} roughness={0.35} />
        </mesh>
      </group>
      <Bulb p={[0.68, 1.22, -0.1]} color="#ffc278" intensity={9} distance={6} size={0.035} glow={6} shadow />
      {/* window light from the left */}
      <spotLight position={[-3, 3.2, 1.5]} angle={0.45} penumbra={0.7} intensity={18} color="#bcd0ff" target-position={[0, 0.8, 0]} castShadow shadow-mapSize={[2048, 2048]} />
      <Shaft p={[-1.8, 2.2, 0.8]} rot={[0.3, 0, -0.9]} top={0.4} bottom={1.2} len={4} color="#cfe0ff" opacity={0.08} />
      <Dust center={[-0.5, 1.6, 0.4]} spread={[3, 2.5, 2]} frame={frame} n={60} />
    </group>
  );
};

// ---------- map table seen from above ----------
export const useMap = (t: number) =>
  useMemo(() => {
    const cv = document.createElement("canvas");
    cv.width = 1024;
    cv.height = 1024;
    const tx = new THREE.CanvasTexture(cv);
    tx.colorSpace = THREE.SRGBColorSpace;
    tx.anisotropy = 8;
    return { cv, tx };
  }, []);

export const drawMap = (cv: HTMLCanvasElement, fake: number, enemy: number, real: number) => {
  const c = cv.getContext("2d")!;
  c.fillStyle = "#e6dcc0";
  c.fillRect(0, 0, 1024, 1024);
  for (let i = 0; i < 700; i++) {
    c.fillStyle = `rgba(120,95,50,${rand(i) * 0.06})`;
    c.fillRect(rand(i * 3) * 1024, rand(i * 7) * 1024, 4 + rand(i) * 30, 4 + rand(i * 5) * 30);
  }
  // grid
  c.strokeStyle = "rgba(90,80,60,0.25)";
  c.lineWidth = 2;
  for (let i = 0; i <= 1024; i += 128) {
    c.beginPath();
    c.moveTo(i, 0);
    c.lineTo(i, 1024);
    c.moveTo(0, i);
    c.lineTo(1024, i);
    c.stroke();
  }
  // forests
  c.fillStyle = "rgba(110,140,80,0.35)";
  for (let i = 0; i < 18; i++) {
    c.beginPath();
    c.ellipse(rand(i * 11) * 1024, rand(i * 13) * 1024, 30 + rand(i) * 60, 20 + rand(i * 2) * 40, rand(i) * 3, 0, Math.PI * 2);
    c.fill();
  }
  // the Rhine
  c.strokeStyle = "#5d86b5";
  c.lineWidth = 34;
  c.lineCap = "round";
  c.beginPath();
  c.moveTo(520, -20);
  c.bezierCurveTo(430, 250, 640, 420, 520, 620);
  c.bezierCurveTo(420, 800, 560, 900, 500, 1050);
  c.stroke();
  c.fillStyle = "#2a2620";
  c.font = "italic 700 34px 'DejaVu Serif', serif";
  c.save();
  c.translate(600, 330);
  c.rotate(1.2);
  c.fillText("RHEIN", 0, 0);
  c.restore();
  c.font = "700 26px 'DejaVu Sans', sans-serif";
  for (const [n, x, y] of [
    ["WESEL", 640, 230],
    ["VIERSEN", 180, 760],
    ["DÜSSELDORF", 640, 840],
  ] as const) {
    c.fillStyle = "#2a2620";
    c.fillRect(x - 8, y - 8, 16, 16);
    c.fillText(n, x + 16, y + 8);
  }
  const arrow = (x0: number, y0: number, x1: number, y1: number, k: number, col: string, dash = false) => {
    if (k <= 0) return;
    const x = x0 + (x1 - x0) * k, y = y0 + (y1 - y0) * k;
    c.strokeStyle = col;
    c.fillStyle = col;
    c.lineWidth = 16;
    c.setLineDash(dash ? [30, 20] : []);
    c.beginPath();
    c.moveTo(x0, y0);
    c.lineTo(x, y);
    c.stroke();
    c.setLineDash([]);
    const a = Math.atan2(y1 - y0, x1 - x0);
    c.beginPath();
    c.moveTo(x + Math.cos(a) * 30, y + Math.sin(a) * 30);
    c.lineTo(x + Math.cos(a + 2.5) * 34, y + Math.sin(a + 2.5) * 34);
    c.lineTo(x + Math.cos(a - 2.5) * 34, y + Math.sin(a - 2.5) * 34);
    c.closePath();
    c.fill();
  };
  // fake crossing (dashed green), enemy pulled toward it (red), real crossing (blue)
  arrow(200, 720, 470, 690, fake, "#3f6b2e", true);
  arrow(820, 420, 600, 660, enemy, "#b3262e");
  arrow(300, 260, 520, 170, real, "#1f4e8c");
};

export const MapTable: React.FC<{ frame: number; fake: number; enemy: number; real: number }> = ({ frame, fake, enemy, real }) => {
  const { cv, tx } = useMap(frame);
  drawMap(cv, fake, enemy, real);
  tx.needsUpdate = true;
  const wood = usePbr("dark_wooden_planks", [2, 2]);
  return (
    <group>
      <Sky id="spaichingen_hill" intensity={0.2} bg={0.0} />
      <hemisphereLight args={["#e0d0b0", "#2a1d12", 0.4]} />
      {wood && (
        <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, 0.78, 0]} receiveShadow>
          <planeGeometry args={[4, 4]} />
          <meshStandardMaterial {...wood} />
        </mesh>
      )}
      <mesh rotation={[-Math.PI / 2, 0, 0.05]} position={[0, 0.79, 0]} receiveShadow>
        <planeGeometry args={[1.6, 1.6]} />
        <meshStandardMaterial map={tx} roughness={0.9} />
      </mesh>
      <Bulb p={[0.5, 2.1, -0.6]} color="#ffc078" intensity={5} distance={6} size={0.04} glow={5} shadow />
      <Model id="binoculars" p={[0.95, 0.79, 0.45]} s={1} r={0.7} />
      <Model id="Lantern_01" p={[-0.95, 0.79, -0.6]} s={1} />
    </group>
  );
};
