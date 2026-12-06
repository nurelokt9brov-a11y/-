import React, { useLayoutEffect, useMemo } from "react";
import * as THREE from "three";
import { mergeGeometries } from "three/examples/jsm/utils/BufferGeometryUtils.js";
import { useThree } from "@react-three/fiber";
import { Dust, rand } from "../rat/kit";
import type { CharSpec } from "../rat/characters";
import { usePbr, Sky, Model } from "../ghost/assets";
import { tex } from "../ghost/sets";
import { useRipple } from "../ghost/envs";

type V3 = [number, number, number];

// ---------- people ----------
export const Worker: CharSpec = { skin: "#f1d2b0", outfit: "#e3b48b", kilt: "#f3ecdc", hat: "headcloth", hatColor: "#f4efe2" };
export const Worker2: CharSpec = { ...Worker, skin: "#e9c39c", outfit: "#d9a57c", hatColor: "#e8dcc2" };
export const Worker3: CharSpec = { ...Worker, skin: "#f6dcc0", outfit: "#e8bd96", hat: "wig" };
export const Archaeologist: CharSpec = { outfit: "#c4aa7a", outfit2: "#6b4f32", hat: "pith", hatColor: "#e6d7b0", buttons: true, mustache: true, hair: "#5a3d26", scarf: "#b5523a" };
export const Pharaoh: CharSpec = { skin: "#f3d6b4", outfit: "#e6ba90", kilt: "#f6f0e0", collar: "#2a5fb0", hat: "nemes" };
export const Scribe: CharSpec = { skin: "#f3d6b4", outfit: "#e2b48a", kilt: "#f3ecdc", collar: "#3a8a7a", hat: "wig" };
export const Scientist: CharSpec = { outfit: "#f2f2f0", outfit2: "#3c4a5c", hat: "none", hair: "#3a2a1e", tie: true };

// the camera's far plane has to reach the pyramids on the horizon; also enables section cuts
export const World: React.FC = () => {
  const { camera, gl } = useThree();
  useLayoutEffect(() => {
    gl.localClippingEnabled = true;
  });
  const pc = camera as THREE.PerspectiveCamera;
  if (pc.far !== 4000) {
    pc.far = 4000;
    pc.near = 0.1;
    pc.updateProjectionMatrix();
  }
  gl.localClippingEnabled = true;
  return null;
};

const useEdgeFade = () =>
  useMemo(
    () =>
      tex(256, 256, (c) => {
        const g = c.createRadialGradient(128, 128, 0, 128, 128, 128);
        g.addColorStop(0, "#fff");
        g.addColorStop(0.7, "#fff");
        g.addColorStop(1, "#000");
        c.fillStyle = g;
        c.fillRect(0, 0, 256, 256);
      }),
    [],
  );

export type Light = "day" | "sunset" | "night";
const LOOK: Record<Light, { hdri: string; sun: V3; color: string; i: number; env: number; rot: number; sand: string; farSand: string }> = {
  day: { hdri: "aarfontein_pan", sun: [-22, 36, 44], color: "#fff0d6", i: 4.6, env: 1.15, rot: 0, sand: "#e9cf9e", farSand: "#b48a5c" },
  sunset: { hdri: "minedump_flats", sun: [-40, 16, 30], color: "#ffa060", i: 3.2, env: 0.7, rot: 0, sand: "#e7bf8c", farSand: "#a87850" },
  night: { hdri: "minedump_flats", sun: [20, 30, 10], color: "#8fa6d8", i: 0.6, env: 0.12, rot: 0, sand: "#9a8a78", farSand: "#3e3a40" },
};

// Sand plain to the horizon under a photo sky
export const Desert: React.FC<{ frame: number; light?: Light; rot?: number; sunSize?: number; dust?: boolean; rocks?: boolean; envBg?: number }> = ({
  frame,
  light = "day",
  rot,
  sunSize = 16,
  dust = true,
  rocks = true,
  envBg = 1,
}) => {
  const L = LOOK[light];
  const sand = usePbr("aerial_sand", [30, 30]);
  const fade = useEdgeFade();
  return (
    <group>
      <World />
      <Sky id={L.hdri} intensity={L.env} rotation={rot ?? L.rot} bg={light === "day" ? envBg : 0} />
      {light === "sunset" && <SunsetSky />}
      <directionalLight
        position={L.sun}
        intensity={L.i}
        color={L.color}
        castShadow
        shadow-mapSize={[4096, 4096]}
        shadow-camera-left={-sunSize}
        shadow-camera-right={sunSize}
        shadow-camera-top={sunSize}
        shadow-camera-bottom={-sunSize}
        shadow-camera-far={160}
        shadow-bias={-0.0004}
        shadow-normalBias={0.02}
      />
      {/* far plain: flat colour so the texture tiling never shows on the horizon */}
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, -0.03, 0]} receiveShadow>
        <circleGeometry args={[2600, 64]} />
        <meshStandardMaterial color={L.farSand} roughness={1} />
      </mesh>
      {sand && (
        <mesh rotation={[-Math.PI / 2, 0, 0]} receiveShadow>
          <circleGeometry args={[110, 96]} />
          <meshStandardMaterial {...sand} color={L.sand} alphaMap={fade} transparent roughness={1} />
        </mesh>
      )}
      {rocks && (
        <>
          <Model id="namaqualand_boulder_02" p={[-9, 0, -8]} s={1.4} r={0.6} />
          <Model id="sand_rocks_small_01" p={[5, 0, -3]} s={1.6} r={1.2} />
          <Model id="sand_rocks_small_01" p={[-4, 0, 2]} s={1.2} r={2.6} />
        </>
      )}
      {dust && <Dust center={[0, 1.4, 0]} spread={[10, 2.5, 6]} frame={frame} n={36} color="#fff1cf" />}
    </group>
  );
};

// Painted sunset dome: warm horizon, violet zenith, sun glow
export const SunsetSky: React.FC<{ sun?: V3 }> = ({ sun = [0.55, 0.06, -0.83] }) => {
  const mat = useMemo(
    () =>
      new THREE.ShaderMaterial({
        side: THREE.BackSide,
        depthWrite: false,
        fog: false,
        toneMapped: false,
        uniforms: { uSun: { value: new THREE.Vector3(...sun).normalize() } },
        vertexShader: "varying vec3 vDir; void main(){ vDir = normalize(position); gl_Position = projectionMatrix * modelViewMatrix * vec4(position,1.0); }",
        fragmentShader: `varying vec3 vDir; uniform vec3 uSun;
          void main(){
            float h = clamp(vDir.y, -0.1, 1.0);
            vec3 horizon = vec3(1.0, 0.55, 0.25);
            vec3 mid = vec3(0.85, 0.42, 0.38);
            vec3 top = vec3(0.22, 0.2, 0.42);
            vec3 col = mix(horizon, mid, smoothstep(0.0, 0.12, h));
            col = mix(col, top, smoothstep(0.1, 0.6, h));
            float d = max(dot(normalize(vDir), uSun), 0.0);
            col += vec3(1.0, 0.6, 0.25) * pow(d, 8.0) * 0.6 + vec3(1.0, 0.85, 0.6) * pow(d, 400.0) * 3.0;
            col = mix(col, horizon * 0.9, smoothstep(0.0, -0.1, vDir.y));
            gl_FragColor = vec4(col, 1.0);
          }`,
      }),
    [sun[0], sun[1], sun[2]],
  );
  return (
    <mesh material={mat} renderOrder={-1}>
      <sphereGeometry args={[3500, 48, 24]} />
    </mesh>
  );
};

// ---------- pyramids ----------
// Real Great Pyramid: 230 m base, 146.6 m tall. One scene unit = 1 m * scale.
export const KHUFU = { base: 230, height: 146.6 };

// Stepped core, UVs in world units so the block texture keeps its size on every course
function steppedGeometry(base: number, height: number, n: number, tile: number, built = 1) {
  const parts: THREE.BufferGeometry[] = [];
  const h = height / n;
  for (let i = 0; i < Math.max(1, Math.round(n * built)); i++) {
    const s = base * (1 - (i + 0.5) / n) + h * 0.35;
    const g = new THREE.BoxGeometry(s, h, s);
    g.translate(0, h * (i + 0.5), 0);
    parts.push(g.toNonIndexed());
  }
  const geo = mergeGeometries(parts)!;
  const pos = geo.attributes.position, nor = geo.attributes.normal;
  const uv = new Float32Array(pos.count * 2);
  for (let k = 0; k < pos.count; k++) {
    const x = pos.getX(k), y = pos.getY(k), z = pos.getZ(k);
    const nx = Math.abs(nor.getX(k)), ny = Math.abs(nor.getY(k));
    const [u, v] = ny > 0.5 ? [x, z] : nx > 0.5 ? [z, y] : [x, y];
    uv[k * 2] = u / tile;
    uv[k * 2 + 1] = v / tile;
  }
  geo.setAttribute("uv", new THREE.BufferAttribute(uv, 2));
  return geo;
}

// Smooth four-sided casing: four outward-facing triangles
function casingGeometry(base: number, height: number, tile: number) {
  const b = base / 2;
  const c: [number, number][] = [[-b, b], [b, b], [b, -b], [-b, -b]];
  const pos: number[] = [], uv: number[] = [];
  for (let i = 0; i < 4; i++) {
    const [x0, z0] = c[i], [x1, z1] = c[(i + 1) % 4];
    pos.push(x0, 0, z0, x1, 0, z1, 0, height, 0);
    const slant = Math.hypot(b, height);
    uv.push(0, 0, base / tile, 0, base / 2 / tile, slant / tile);
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute("position", new THREE.Float32BufferAttribute(pos, 3));
  g.setAttribute("uv", new THREE.Float32BufferAttribute(uv, 2));
  g.computeVertexNormals();
  return g;
}

// Polished limestone casing: off-white with faint course lines and staggered joints (8 courses per tile)
const useCasingTex = () =>
  useMemo(() => {
    const t = tex(512, 512, (c) => {
      c.fillStyle = "#f3ede0";
      c.fillRect(0, 0, 512, 512);
      for (let i = 0; i < 2400; i++) {
        c.fillStyle = `rgba(${200 + rand(i) * 40},${190 + rand(i + 1) * 40},${170 + rand(i + 2) * 40},0.25)`;
        c.fillRect(rand(i * 3) * 512, rand(i * 5) * 512, 3 + rand(i * 7) * 14, 2 + rand(i * 9) * 6);
      }
      c.strokeStyle = "rgba(150,130,100,0.35)";
      c.lineWidth = 2;
      for (let r = 0; r < 8; r++) {
        const y = r * 64;
        c.beginPath();
        c.moveTo(0, y);
        c.lineTo(512, y);
        c.stroke();
        for (let x = (r % 2) * 40; x < 512; x += 80 + rand(r * 13 + x) * 20) {
          c.beginPath();
          c.moveTo(x, y);
          c.lineTo(x, y + 64);
          c.stroke();
        }
      }
    });
    t.wrapS = t.wrapT = THREE.RepeatWrapping;
    return t;
  }, []);

export const Pyramid: React.FC<{
  p: V3;
  scale?: number; // 1 = real size in metres
  courses?: number;
  casing?: number; // 0 bare stepped core, 1 fully cased; values between reveal casing from the bottom
  cap?: number; // Khafre: fraction of height still cased at the top
  cut?: boolean; // cutaway: front half removed, section face shown
  glow?: number; // section: chambers light
  voidGlow?: number; // section: the 2017 Big Void
  shine?: number; // polished casing sheen
  rot?: number;
  dims?: { base: number; height: number };
  scan?: number; // muon scan sweep 0..1 on the section
  built?: number; // fraction of courses laid (construction)
}> = ({ p, built = 1, scale = 0.5, courses = 70, casing = 0, cap = 0, cut = false, glow = 1, voidGlow = 0, shine = 0.4, rot = 0, dims = KHUFU, scan = -1 }) => {
  const B = dims.base * scale, H = dims.height * scale;
  const stone = usePbr("white_sandstone_blocks_02", [1, 1]);
  const lime = usePbr("white_plaster_rough_01", [1, 1]);
  const joints = useCasingTex();
  const core = useMemo(() => steppedGeometry(B, H, courses, 5.2 * scale, built), [B, H, courses, scale, built]);
  const Bc = B * (1 + 1.1 / courses) + (H / courses) * 0.4;
  const shell = useMemo(() => casingGeometry(Bc, (H * Bc) / B, 12 * scale), [B, H, Bc, scale]);
  const clip = useMemo(() => (cut ? [new THREE.Plane(new THREE.Vector3(0, 0, -1), p[2])] : []), [cut, p[2]]);
  // casing reveal: clip from the top down to the current casing level
  const casingClip = useMemo(() => {
    const planes: THREE.Plane[] = [...clip];
    if (casing < 1) planes.push(new THREE.Plane(new THREE.Vector3(0, -1, 0), p[1] + H * casing));
    return planes;
  }, [clip, casing, H, p[1]]);
  const capClip = useMemo(() => [...clip, new THREE.Plane(new THREE.Vector3(0, 1, 0), -(p[1] + H * (1 - cap)))], [clip, cap, H, p[1]]);
  if (!stone || !lime) return null;
  return (
    <group position={p} rotation={[0, rot, 0]}>
      <mesh geometry={core} castShadow receiveShadow>
        <meshStandardMaterial {...stone} color="#f2d9a8" roughness={1} clippingPlanes={clip} clipShadows />
      </mesh>
      {casing > 0 && (
        <mesh geometry={shell} castShadow receiveShadow>
          <meshStandardMaterial
            map={joints}
            roughnessMap={lime.roughnessMap}
            color="#ffffff"
            emissive="#fff4e0"
            emissiveIntensity={0.06 + shine * 0.06}
            roughness={0.5 - shine * 0.3}
            metalness={0}
            envMapIntensity={0.6 + shine}
            clippingPlanes={casingClip}
            clipShadows
          />
        </mesh>
      )}
      {cap > 0 && (
        <mesh geometry={shell}>
          <meshStandardMaterial {...lime} color="#efe3cc" roughness={0.7} clippingPlanes={capClip} />
        </mesh>
      )}
      {cut && <Section B={B} H={H} courses={courses} glow={glow} voidGlow={voidGlow} scan={scan} />}
    </group>
  );
};

// Section drawing in metres of the real pyramid (x from centre, north = -x; y up from the base)
const SECT = {
  gallery: [[-24, 21.7], [2, 43]] as const, // Grand Gallery floor line
  king: [11, 43, 10.5, 5.8], // x, y, w, h
  queen: [-2.9, 21.2, 5.8, 6.2],
  ascending: [[-63, 4], [-24, 21.7]] as const,
  descending: [[-100, 17], [-62, 4]] as const,
  voidA: [[-26, 52], [6, 68]] as const, // ScanPyramids Big Void (2017), ~30 m long
};

function drawSection(c: CanvasRenderingContext2D, W: number, Hc: number, glowOnly: boolean, scan: number) {
  // map real metres to canvas
  const X = (x: number) => ((x + 115) / 230) * W;
  const Y = (y: number) => Hc - (y / 146.6) * Hc;
  c.clearRect(0, 0, W, Hc);
  if (!glowOnly) {
    // cut limestone: block courses
    c.fillStyle = "#c9ab7b";
    c.fillRect(0, 0, W, Hc);
    for (let y = 0; y < 146.6; y += 1.4) {
      const off = (Math.floor(y / 1.4) % 2) * 0.9;
      c.fillStyle = `rgba(${150 + rand(y) * 40},${120 + rand(y + 1) * 30},${80 + rand(y + 2) * 20},0.35)`;
      c.fillRect(0, Y(y + 1.4), W, Y(y) - Y(y + 1.4));
      c.strokeStyle = "rgba(70,50,30,0.35)";
      c.lineWidth = 2;
      c.beginPath();
      c.moveTo(0, Y(y));
      c.lineTo(W, Y(y));
      c.stroke();
      for (let x = -115 + off; x < 115; x += 1.8 + rand(x * 3 + y) * 0.6) {
        c.beginPath();
        c.moveTo(X(x), Y(y));
        c.lineTo(X(x), Y(y + 1.4));
        c.stroke();
      }
    }
    // shading towards the top for depth
    const g = c.createLinearGradient(0, 0, 0, Hc);
    g.addColorStop(0, "rgba(255,220,170,0.15)");
    g.addColorStop(1, "rgba(40,20,10,0.25)");
    c.fillStyle = g;
    c.fillRect(0, 0, W, Hc);
  }
  const passage = (a: readonly (readonly [number, number])[], w: number) => {
    c.lineWidth = (w / 230) * W;
    c.lineCap = "butt";
    c.beginPath();
    c.moveTo(X(a[0][0]), Y(a[0][1]));
    c.lineTo(X(a[1][0]), Y(a[1][1]));
    c.stroke();
  };
  const warm = glowOnly ? "#ffb35a" : "#3a2414";
  c.strokeStyle = warm;
  c.fillStyle = warm;
  passage(SECT.descending, 1.6);
  passage(SECT.ascending, 1.6);
  // grand gallery: tall slanted corridor
  c.beginPath();
  const [[gx0, gy0], [gx1, gy1]] = SECT.gallery;
  c.moveTo(X(gx0), Y(gy0));
  c.lineTo(X(gx1), Y(gy1));
  c.lineTo(X(gx1), Y(gy1 + 8.6));
  c.lineTo(X(gx0), Y(gy0 + 8.6));
  c.closePath();
  c.fill();
  // horizontal passage to the Queen's chamber
  c.fillRect(X(gx0), Y(gy0 + 1.2), X(SECT.queen[0]) - X(gx0), Y(gy0) - Y(gy0 + 1.2));
  const [qx, qy, qw, qh] = SECT.queen;
  c.beginPath();
  c.moveTo(X(qx), Y(qy));
  c.lineTo(X(qx + qw), Y(qy));
  c.lineTo(X(qx + qw), Y(qy + qh - 1.5));
  c.lineTo(X(qx + qw / 2), Y(qy + qh));
  c.lineTo(X(qx), Y(qy + qh - 1.5));
  c.closePath();
  c.fill();
  // antechamber + King's chamber + relieving chambers
  c.fillRect(X(gx1), Y(43 + 1.1), X(11) - X(gx1), Y(43) - Y(44.1));
  const [kx, ky, kw, kh] = SECT.king;
  c.fillRect(X(kx), Y(ky + kh), X(kx + kw) - X(kx), Y(ky) - Y(ky + kh));
  for (let i = 0; i < 5; i++) {
    const yy = ky + kh + 1.2 + i * 2.6;
    c.fillRect(X(kx), Y(yy + 1.1), X(kx + kw) - X(kx), Y(yy) - Y(yy + 1.1));
  }
  // air shafts
  c.lineWidth = 3;
  c.beginPath();
  c.moveTo(X(kx + kw), Y(ky + 1));
  c.lineTo(X(70), Y(80));
  c.moveTo(X(kx), Y(ky + 1));
  c.lineTo(X(-62), Y(78));
  c.stroke();
  if (glowOnly) {
    // the Big Void: blue-white, drawn separately so it can glow on its own
    void scan;
  }
}

function drawVoid(c: CanvasRenderingContext2D, W: number, Hc: number, scan: number) {
  const X = (x: number) => ((x + 115) / 230) * W;
  const Y = (y: number) => Hc - (y / 146.6) * Hc;
  c.clearRect(0, 0, W, Hc);
  const [[ax, ay], [bx, by]] = SECT.voidA;
  c.fillStyle = "#bfe8ff";
  c.beginPath();
  c.moveTo(X(ax), Y(ay));
  c.lineTo(X(bx), Y(by));
  c.lineTo(X(bx), Y(by + 7));
  c.lineTo(X(ax), Y(ay + 7));
  c.closePath();
  c.fill();
  if (scan >= 0) {
    // muon scan: horizontal sweep line plus faint grid
    const sy = Y(scan * 146.6);
    const g = c.createLinearGradient(0, sy - 60, 0, sy + 60);
    g.addColorStop(0, "rgba(120,220,255,0)");
    g.addColorStop(0.5, "rgba(160,235,255,0.9)");
    g.addColorStop(1, "rgba(120,220,255,0)");
    c.fillStyle = g;
    c.fillRect(0, sy - 60, W, 120);
    c.strokeStyle = "rgba(140,220,255,0.25)";
    c.lineWidth = 2;
    for (let x = 0; x < W; x += 64) {
      c.beginPath();
      c.moveTo(x, 0);
      c.lineTo(x, Hc);
      c.stroke();
    }
  }
}

const Section: React.FC<{ B: number; H: number; courses: number; glow: number; voidGlow: number; scan: number }> = ({ B, H, courses, glow, voidGlow, scan }) => {
  const W = 2048, Hc = Math.round((2048 * 146.6) / 230);
  const base = useMemo(() => {
    const cv = document.createElement("canvas");
    cv.width = W;
    cv.height = Hc;
    drawSection(cv.getContext("2d")!, W, Hc, false, -1);
    const t = new THREE.CanvasTexture(cv);
    t.colorSpace = THREE.SRGBColorSpace;
    t.anisotropy = 8;
    return t;
  }, []);
  const glowTex = useMemo(() => {
    const cv = document.createElement("canvas");
    cv.width = W;
    cv.height = Hc;
    drawSection(cv.getContext("2d")!, W, Hc, true, -1);
    const t = new THREE.CanvasTexture(cv);
    t.colorSpace = THREE.SRGBColorSpace;
    return t;
  }, []);
  const voidCv = useMemo(() => {
    const cv = document.createElement("canvas");
    cv.width = W;
    cv.height = Hc;
    const t = new THREE.CanvasTexture(cv);
    t.colorSpace = THREE.SRGBColorSpace;
    return { cv, t };
  }, []);
  drawVoid(voidCv.cv.getContext("2d")!, W, Hc, scan);
  voidCv.t.needsUpdate = true;
  // stepped outline matching the core courses
  const geo = useMemo(() => {
    const s = new THREE.Shape();
    const h = H / courses;
    s.moveTo(-B / 2 - h * 0.17, 0);
    for (let i = 0; i < courses; i++) {
      const half = (B * (1 - (i + 0.5) / courses) + h * 0.35) / 2;
      s.lineTo(-half, h * i);
      s.lineTo(-half, h * (i + 1));
    }
    for (let i = courses - 1; i >= 0; i--) {
      const half = (B * (1 - (i + 0.5) / courses) + h * 0.35) / 2;
      s.lineTo(half, h * (i + 1));
      s.lineTo(half, h * i);
    }
    s.closePath();
    const g = new THREE.ShapeGeometry(s);
    const pos = g.attributes.position;
    const uv = new Float32Array(pos.count * 2);
    for (let k = 0; k < pos.count; k++) {
      uv[k * 2] = (pos.getX(k) + B / 2) / B;
      uv[k * 2 + 1] = pos.getY(k) / H;
    }
    g.setAttribute("uv", new THREE.BufferAttribute(uv, 2));
    return g;
  }, [B, H, courses]);
  return (
    <group>
      <mesh geometry={geo} position={[0, 0, 0.02]} receiveShadow>
        <meshStandardMaterial map={base} emissiveMap={glowTex} emissive="#ffffff" emissiveIntensity={2.2 * glow} roughness={1} />
      </mesh>
      {voidGlow > 0 && (
        <mesh geometry={geo} position={[0, 0, 0.06]}>
          <meshBasicMaterial map={voidCv.t} transparent opacity={Math.min(1, voidGlow)} color={new THREE.Color(0.55, 0.9, 1.3).multiplyScalar(1 + voidGlow * 1.2)} toneMapped={false} depthWrite={false} />
        </mesh>
      )}
    </group>
  );
};

// The Giza skyline: Khufu, Khafre (with its remaining casing cap) and Menkaure
export const Giza: React.FC<{ z?: number; x?: number; scale?: number; casing?: number; shine?: number; rot?: number; khufu?: boolean }> = ({ z = -700, x = 0, scale = 0.5, casing = 0, shine = 0.4, rot = 0.25, khufu = true }) => (
  <group rotation={[0, rot, 0]}>
    {khufu && <Pyramid p={[x, 0, z]} scale={scale} casing={casing} shine={shine} />}
    <Pyramid p={[x - 210 * scale, 0, z - 200 * scale]} scale={scale} dims={{ base: 215, height: 143.5 }} cap={0.18} casing={casing} shine={shine} />
    <Pyramid p={[x - 400 * scale, 0, z - 420 * scale]} scale={scale} dims={{ base: 103, height: 65 }} courses={40} casing={casing} shine={shine} />
  </group>
);

// Mud-brick construction ramp running up the front face
export const Ramp: React.FC<{ from: V3; to: V3; w?: number }> = ({ from, to, w = 8 }) => {
  const mud = usePbr("aerial_sand", [3, 30]);
  const dx = to[0] - from[0], dy = to[1] - from[1], dz = to[2] - from[2];
  const len = Math.hypot(dx, dy, dz);
  const pitch = Math.atan2(dy, Math.hypot(dx, dz));
  const yaw = Math.atan2(dx, dz);
  if (!mud) return null;
  return (
    <group position={[(from[0] + to[0]) / 2, (from[1] + to[1]) / 2 - 1.5, (from[2] + to[2]) / 2]} rotation={[0, yaw, 0]}>
      <mesh rotation={[-pitch, 0, 0]} receiveShadow>
        <boxGeometry args={[w, 3, len]} />
        <meshStandardMaterial {...mud} color="#f0d5a2" roughness={1} />
      </mesh>
    </group>
  );
};

// ---------- props ----------
export const Block: React.FC<{ p: V3; s?: V3; r?: number; granite?: boolean; mark?: THREE.Texture | null }> = ({ p, s = [1.6, 1.0, 1.1], r = 0, granite, mark }) => {
  const stone = usePbr(granite ? "rock_face" : "white_sandstone_blocks_02", [0.5, 0.35]);
  if (!stone) return null;
  return (
    <group position={p} rotation={[0, r, 0]}>
      <mesh position={[0, s[1] / 2, 0]} castShadow receiveShadow>
        <boxGeometry args={s} />
        <meshStandardMaterial {...stone} color={granite ? "#e89a8a" : "#f3dcb0"} roughness={granite ? 0.45 : 1} />
      </mesh>
      {mark && (
        <mesh position={[0, s[1] / 2, s[2] / 2 + 0.006]}>
          <planeGeometry args={[s[0] * 0.92, s[1] * 0.86]} />
          <meshStandardMaterial map={mark} transparent roughness={1} polygonOffset polygonOffsetFactor={-2} />
        </mesh>
      )}
    </group>
  );
};

// Wooden sledge the blocks were dragged on
export const Sledge: React.FC<{ p: V3; r?: number }> = ({ p, r = 0 }) => {
  const wood = usePbr("rough_wood", [1, 2]);
  if (!wood) return null;
  return (
    <group position={p} rotation={[0, r, 0]}>
      {[-0.55, 0.55].map((z) => (
        <mesh key={z} position={[0, 0.09, z]} castShadow receiveShadow>
          <boxGeometry args={[2.4, 0.18, 0.18]} />
          <meshStandardMaterial {...wood} color="#b08a60" />
        </mesh>
      ))}
      {[-0.9, -0.3, 0.3, 0.9].map((x) => (
        <mesh key={x} position={[x, 0.2, 0]} castShadow receiveShadow>
          <boxGeometry args={[0.16, 0.06, 1.4]} />
          <meshStandardMaterial {...wood} color="#a07850" />
        </mesh>
      ))}
    </group>
  );
};

export const Rope: React.FC<{ a: V3; b: V3; sag?: number }> = ({ a, b, sag = 0.08 }) => {
  const geo = useMemo(() => {
    const mid = new THREE.Vector3((a[0] + b[0]) / 2, (a[1] + b[1]) / 2 - sag, (a[2] + b[2]) / 2);
    const curve = new THREE.QuadraticBezierCurve3(new THREE.Vector3(...a), mid, new THREE.Vector3(...b));
    return new THREE.TubeGeometry(curve, 20, 0.025, 6, false);
  }, [a[0], a[1], a[2], b[0], b[1], b[2], sag]);
  return (
    <mesh geometry={geo} castShadow>
      <meshStandardMaterial color="#b89a64" roughness={1} />
    </mesh>
  );
};

// Mud-brick house with a reed roof, for the workers' village
export const House: React.FC<{ p: V3; s?: V3; r?: number }> = ({ p, s = [3.2, 2.2, 2.6], r = 0 }) => {
  const wall = usePbr("white_plaster_rough_01", [1.5, 1]);
  const reed = usePbr("reed_roof_04", [2, 2]);
  if (!wall || !reed) return null;
  return (
    <group position={p} rotation={[0, r, 0]}>
      <mesh position={[0, s[1] / 2, 0]} castShadow receiveShadow>
        <boxGeometry args={s} />
        <meshStandardMaterial {...wall} color="#e2bd8e" roughness={1} />
      </mesh>
      <mesh position={[0, s[1] + 0.08, 0]} castShadow receiveShadow>
        <boxGeometry args={[s[0] + 0.3, 0.16, s[2] + 0.3]} />
        <meshStandardMaterial {...reed} color="#d9c08a" roughness={1} />
      </mesh>
      {/* door */}
      <mesh position={[s[0] * 0.18, 0.75, s[2] / 2 + 0.01]}>
        <planeGeometry args={[0.75, 1.5]} />
        <meshStandardMaterial color="#2a1c12" roughness={1} />
      </mesh>
      {/* small window */}
      <mesh position={[-s[0] * 0.25, s[1] * 0.7, s[2] / 2 + 0.01]}>
        <planeGeometry args={[0.45, 0.3]} />
        <meshStandardMaterial color="#2a1c12" roughness={1} />
      </mesh>
    </group>
  );
};

// Conical bread loaves (bread moulds) and beer jars
export const Bread: React.FC<{ p: V3; n?: number }> = ({ p, n = 5 }) => (
  <group position={p}>
    {Array.from({ length: n }, (_, i) => (
      <mesh key={i} position={[(i % 3) * 0.16 - 0.16, 0.09, Math.floor(i / 3) * 0.16]} rotation={[0, i, 0]} castShadow>
        <coneGeometry args={[0.07, 0.2, 10]} />
        <meshStandardMaterial color="#b9773e" roughness={0.9} />
      </mesh>
    ))}
  </group>
);

export const Table: React.FC<{ p: V3; w?: number; d?: number; h?: number }> = ({ p, w = 2, d = 0.8, h = 0.75 }) => {
  const wood = usePbr("rough_wood", [2, 1]);
  if (!wood) return null;
  return (
    <group position={p}>
      <mesh position={[0, h, 0]} castShadow receiveShadow>
        <boxGeometry args={[w, 0.08, d]} />
        <meshStandardMaterial {...wood} color="#a88360" />
      </mesh>
      {[-1, 1].flatMap((sx) =>
        [-1, 1].map((sz) => (
          <mesh key={`${sx}${sz}`} position={[sx * (w / 2 - 0.08), h / 2, sz * (d / 2 - 0.08)]} castShadow>
            <boxGeometry args={[0.08, h, 0.08]} />
            <meshStandardMaterial {...wood} color="#8a6848" />
          </mesh>
        )),
      )}
    </group>
  );
};

// Red-ochre painted mark on a block
export const useOchre = (lines: string[], cartouche = true) =>
  useMemo(
    () =>
      tex(1024, 640, (c) => {
        c.clearRect(0, 0, 1024, 640);
        c.strokeStyle = "rgba(170,38,18,1)";
        c.fillStyle = "rgba(170,38,18,1)";
        c.lineCap = "round";
        c.lineJoin = "round";
        if (cartouche) {
          // Khufu cartouche: oval ring with simple signs inside
          c.lineWidth = 14;
          c.beginPath();
          c.roundRect(90, 60, 230, 520, 115);
          c.stroke();
          c.beginPath();
          c.moveTo(80, 600);
          c.lineTo(330, 600);
          c.stroke();
          c.beginPath();
          c.arc(205, 150, 44, 0, Math.PI * 2);
          c.stroke();
          c.beginPath();
          c.arc(205, 150, 10, 0, Math.PI * 2);
          c.fill();
          c.beginPath();
          c.moveTo(150, 250);
          c.bezierCurveTo(170, 230, 240, 290, 260, 260);
          c.stroke();
          c.beginPath();
          c.moveTo(165, 330);
          c.quadraticCurveTo(205, 290, 245, 330);
          c.quadraticCurveTo(205, 370, 165, 330);
          c.stroke();
          c.beginPath();
          c.moveTo(150, 430);
          c.bezierCurveTo(170, 410, 240, 470, 260, 440);
          c.stroke();
          c.beginPath();
          c.arc(205, 510, 30, Math.PI, Math.PI * 2);
          c.stroke();
        }
        c.font = "900 112px MontserratLocal, sans-serif";
        c.textAlign = "left";
        lines.forEach((l, i) => {
          c.save();
          c.translate(cartouche ? 360 : 60, 250 + i * 140);
          c.rotate(-0.03);
          c.fillText(l, 0, 0);
          c.restore();
        });
      }),
    [lines.join("|"), cartouche],
  );

// Night sky stars dome for the "true north" shot
export const Stars: React.FC<{ frame: number; spin?: number }> = ({ frame, spin = 0 }) => {
  const lat = (30 * Math.PI) / 180;
  const geo = useMemo(() => {
    const n = 2600;
    const pos = new Float32Array(n * 3);
    const col = new Float32Array(n * 3);
    for (let i = 0; i < n; i++) {
      const u = rand(i * 1.3) * 2 - 1, th = rand(i * 2.7) * Math.PI * 2;
      const y = u;
      const r = Math.sqrt(1 - y * y);
      pos.set([Math.cos(th) * r * 900, y * 900, Math.sin(th) * r * 900], i * 3);
      const b = 0.4 + rand(i * 5.1) ** 3 * 2.4;
      col.set([b, b, b * (0.9 + rand(i) * 0.2)], i * 3);
    }
    const g = new THREE.BufferGeometry();
    g.setAttribute("position", new THREE.BufferAttribute(pos, 3));
    g.setAttribute("color", new THREE.BufferAttribute(col, 3));
    return g;
  }, []);
  // tilt the spin axis so it points at the pole star, which sits still above the north horizon
  return (
    <group rotation={[-(Math.PI / 2 - lat), 0, 0]}>
      <points geometry={geo} rotation={[0, frame * spin, 0]}>
        <pointsMaterial size={2.2} sizeAttenuation={false} vertexColors toneMapped={false} fog={false} />
      </points>
      <mesh position={[0, 880, 0]}>
        <sphereGeometry args={[2.6, 12, 8]} />
        <meshBasicMaterial color={new THREE.Color(4, 4, 3.4)} toneMapped={false} fog={false} />
      </mesh>
    </group>
  );
};

// ---------- Nile ----------
export const Nile: React.FC<{ frame: number; z?: number; w?: number; dark?: boolean }> = ({ frame, z = -6, w = 16, dark }) => {
  const t = frame / 30;
  const ripple = useRipple();
  ripple.offset.set(t * 0.01, t * 0.025);
  return (
    <group>
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, 0.05, z]} receiveShadow>
        <planeGeometry args={[600, w]} />
        <meshPhysicalMaterial color={dark ? "#0b1420" : "#2f5560"} roughness={0.06} metalness={0.1} normalMap={ripple} normalScale={new THREE.Vector2(0.5, 0.5)} clearcoat={1} envMapIntensity={1.3} />
      </mesh>
      <Reeds z={z + w / 2 + 0.2} n={60} seed={3} />
      <Reeds z={z - w / 2 - 0.2} n={60} seed={8} />
    </group>
  );
};

// papyrus reeds along a bank
export const Reeds: React.FC<{ z: number; n?: number; seed?: number; x?: [number, number] }> = ({ z, n = 40, seed = 1, x = [-30, 30] }) => {
  const items = useMemo(
    () =>
      Array.from({ length: n }, (_, i) => {
        const h = 1.4 + rand(seed + i * 1.7) * 1.4;
        return { x: x[0] + rand(seed + i * 3.1) * (x[1] - x[0]), z: z + (rand(seed + i * 5.3) - 0.5) * 1.2, h, lean: (rand(seed + i * 7.9) - 0.5) * 0.25 };
      }),
    [n, seed, z, x[0], x[1]],
  );
  return (
    <group>
      {items.map((r, i) => (
        <group key={i} position={[r.x, 0, r.z]} rotation={[r.lean, 0, r.lean * 0.7]}>
          <mesh position={[0, r.h / 2, 0]} castShadow>
            <cylinderGeometry args={[0.012, 0.025, r.h, 5]} />
            <meshStandardMaterial color="#5d7a34" roughness={0.9} />
          </mesh>
          {/* papyrus umbel: thin rays splaying from the top */}
          {Array.from({ length: 9 }, (_, k) => {
            const a = (k / 9) * Math.PI * 2;
            return (
              <mesh key={k} position={[Math.cos(a) * 0.09, r.h + 0.07, Math.sin(a) * 0.09]} rotation={[Math.sin(a) * 0.9, 0, -Math.cos(a) * 0.9]}>
                <cylinderGeometry args={[0.004, 0.008, 0.24, 3]} />
                <meshStandardMaterial color="#8aa84a" roughness={0.9} />
              </mesh>
            );
          })}
        </group>
      ))}
    </group>
  );
};

// Wooden cargo boat with upturned ends
export const NileBoat: React.FC<{ p: V3; r?: number; t?: number; len?: number }> = ({ p, r = 0, t = 0, len = 9 }) => {
  const wood = usePbr("rough_wood", [4, 1]);
  const hull = useMemo(() => {
    // a curved hull from a lathe-like sweep: elliptical sections along the length, ends rising
    const segX = 24, segA = 10;
    const pos: number[] = [], idx: number[] = [], uv: number[] = [];
    for (let i = 0; i <= segX; i++) {
      const u = i / segX, x = (u - 0.5) * len;
      const e = Math.abs(u - 0.5) * 2;
      const halfW = 1.3 * Math.sqrt(Math.max(0.02, 1 - e ** 2.4));
      const depth = 0.7 * (1 - e ** 3);
      const lift = 1.2 * e ** 4;
      for (let j = 0; j <= segA; j++) {
        const a = Math.PI * (j / segA);
        pos.push(x, lift - Math.sin(a) * depth + 0.7, Math.cos(a) * halfW);
        uv.push(u * 4, j / segA);
      }
    }
    for (let i = 0; i < segX; i++)
      for (let j = 0; j < segA; j++) {
        const a = i * (segA + 1) + j, b = a + segA + 1;
        idx.push(a, b, a + 1, b, b + 1, a + 1);
      }
    const g = new THREE.BufferGeometry();
    g.setAttribute("position", new THREE.Float32BufferAttribute(pos, 3));
    g.setAttribute("uv", new THREE.Float32BufferAttribute(uv, 2));
    g.setIndex(idx);
    g.computeVertexNormals();
    return g;
  }, [len]);
  if (!wood) return null;
  const bob = Math.sin(t * 1.6) * 0.04;
  return (
    <group position={[p[0], p[1] + bob, p[2]]} rotation={[Math.sin(t * 1.2) * 0.015, r, Math.sin(t * 1.4) * 0.02]}>
      <mesh geometry={hull} castShadow receiveShadow>
        <meshStandardMaterial {...wood} color="#b08860" side={THREE.DoubleSide} roughness={0.9} />
      </mesh>
      {/* deck */}
      <mesh position={[0, 0.68, 0]} receiveShadow castShadow>
        <boxGeometry args={[len * 0.7, 0.06, 2.0]} />
        <meshStandardMaterial {...wood} color="#9c7650" />
      </mesh>
      {/* mast + sail */}
      <mesh position={[-len * 0.1, 3.2, 0]} castShadow>
        <cylinderGeometry args={[0.06, 0.08, 5.2, 8]} />
        <meshStandardMaterial color="#7a5a3a" roughness={0.9} />
      </mesh>
      <mesh position={[-len * 0.1 + 0.05, 3.6, 0]} rotation={[0, 1.15, 0]} castShadow>
        <planeGeometry args={[2.6, 3.2]} />
        <meshStandardMaterial color="#efe6d0" emissive="#8a7f68" emissiveIntensity={0.7} roughness={1} side={THREE.DoubleSide} />
      </mesh>
      {/* steering oar */}
      <mesh position={[len * 0.42, 0.9, 0.5]} rotation={[0.5, 0, -0.9]} castShadow>
        <cylinderGeometry args={[0.04, 0.04, 3, 6]} />
        <meshStandardMaterial color="#7a5a3a" />
      </mesh>
    </group>
  );
};

// World position of a flat character's hand (mirrors the canvas maths in drawChar/drawLimb)
export function handPos(p: V3, h: number, arm: [number, number], side: 1 | -1, flip = false): V3 {
  const sx = 256 + side * 62, sy = 460;
  const r1 = (arm[0] * side * Math.PI) / 180;
  const ex = sx + Math.sin(r1) * 105, ey = sy + Math.cos(r1) * 105;
  const r2 = r1 + (arm[1] * side * Math.PI) / 180;
  const hx = ex + Math.sin(r2) * 100, hy = ey + Math.cos(r2) * 100;
  const w = h / 2;
  return [p[0] + (hx / 512 - 0.5) * w * (flip ? -1 : 1), p[1] + h / 2 - 0.02 + (0.5 - hy / 1024) * h, p[2] + 0.04];
}

// One continuous rope through a list of points (sledge -> each hauler's hands)
export const RopeLine: React.FC<{ pts: V3[]; r?: number }> = ({ pts, r = 0.028 }) => {
  const geo = useMemo(() => {
    const curve = new THREE.CatmullRomCurve3(pts.map((q) => new THREE.Vector3(...q)), false, "centripetal");
    return new THREE.TubeGeometry(curve, pts.length * 16, r, 8, false);
  }, [JSON.stringify(pts), r]);
  return (
    <mesh geometry={geo} castShadow>
      <meshStandardMaterial color="#a88a58" roughness={1} />
    </mesh>
  );
};
