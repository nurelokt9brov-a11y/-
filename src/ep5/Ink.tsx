// Shared "cartoon ink" look for ep5: matte soft toon materials, inverted-hull outlines,
// screen-space depth outlines for EVERYTHING (props, walls), painted canvas textures.
import React, { useMemo } from "react";
import * as THREE from "three";
import { Effect, EffectAttribute } from "postprocessing";

export const INK_C = "#17131c";

// soft 4-step toon ramp — matte, no specular (like the references)
const ramp = (() => { const d = new Uint8Array([196, 222, 242, 255]); const t = new THREE.DataTexture(d, 4, 1, THREE.RedFormat); t.minFilter = t.magFilter = THREE.NearestFilter; t.needsUpdate = true; return t; })();
export const matte = (c: string, o: Partial<THREE.MeshToonMaterialParameters> = {}) => new THREE.MeshToonMaterial({ color: c, gradientMap: ramp, ...o });
export const flat = (c: string, o: Partial<THREE.MeshBasicMaterialParameters> = {}) => new THREE.MeshBasicMaterial({ color: c, ...o });

// inverted hull pushed along normals: constant-width outline regardless of mesh size
export const inkMat = (w: number) => {
  // screen-constant width: push along view-space normal proportional to depth
  const m = new THREE.MeshBasicMaterial({ color: INK_C, side: THREE.BackSide });
  m.onBeforeCompile = (sh) => {
    sh.vertexShader = sh.vertexShader.replace("#include <project_vertex>", `
      vec4 mvPosition = modelViewMatrix * vec4(transformed, 1.0);
      vec3 nv = normalize(normalMatrix * normal);
      mvPosition.xyz += nv * ${w.toFixed(5)} * (-mvPosition.z);
      gl_Position = projectionMatrix * mvPosition;`);
  };
  m.customProgramCacheKey = () => "ink" + w;
  return m;
};
const INK = { s: inkMat(0.0024), m: inkMat(0.0034), l: inkMat(0.0046) };

// mesh + outline
export const I: React.FC<{ g: THREE.BufferGeometry; m: THREE.Material; p?: [number, number, number]; r?: [number, number, number]; s?: [number, number, number] | number; w?: "s" | "m" | "l" | null; shadow?: boolean }> = ({ g, m, p, r, s, w = "m", shadow = true }) => (
  <group position={p} rotation={r} scale={s as any}>
    <mesh geometry={g} material={m} castShadow={shadow} receiveShadow />
    {w && <mesh geometry={g} material={INK[w]} />}
  </group>
);

// screen-space depth edges -> ink lines on everything
const frag = /* glsl */ `
uniform float uT;
uniform vec3 uC;
uniform float uK;
void mainImage(const in vec4 inputColor, const in vec2 uv, const in float depth, out vec4 outputColor) {
  vec2 px = texelSize * uT;
  float z0 = getViewZ(depth);
  float e = 0.0;
  float zr = getViewZ(readDepth(uv + vec2(px.x, 0.0)));
  float zl = getViewZ(readDepth(uv - vec2(px.x, 0.0)));
  float zu = getViewZ(readDepth(uv + vec2(0.0, px.y)));
  float zd = getViewZ(readDepth(uv - vec2(0.0, px.y)));
  // second derivative: ignores smooth slopes (floors), catches steps (silhouettes)
  float dx = abs(zr + zl - 2.0 * z0);
  float dy = abs(zu + zd - 2.0 * z0);
  e = max(dx, dy) / max(abs(z0), 0.05);
  float k = smoothstep(uK, uK * 2.2, e);
  outputColor = vec4(mix(inputColor.rgb, uC, k), inputColor.a);
}`;
export class InkEdgesEffect extends Effect {
  constructor(thick = 1.6, sens = 0.02) {
    super("InkEdges", frag, {
      attributes: EffectAttribute.DEPTH,
      uniforms: new Map<string, THREE.Uniform>([["uT", new THREE.Uniform(thick)], ["uC", new THREE.Uniform(new THREE.Color(INK_C))], ["uK", new THREE.Uniform(sens)]]),
    });
  }
}
export const InkEdges: React.FC<{ thick?: number; sens?: number }> = ({ thick = 1.6, sens = 0.02 }) => {
  const fx = useMemo(() => new InkEdgesEffect(thick, sens), [thick, sens]);
  return <primitive object={fx} dispose={null} />;
};

// painted canvas textures with hand-drawn ink detail
export const paint = (w: number, h: number, draw: (x: CanvasRenderingContext2D) => void, rep: [number, number] = [1, 1]) => {
  if (typeof document === "undefined") return null;
  const c = document.createElement("canvas"); c.width = w; c.height = h; draw(c.getContext("2d")!);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(rep[0], rep[1]); return t;
};
const rnd = (s: number) => () => (s = (s * 9301 + 49297) % 233280) / 233280;
export const planks = (base: string, dark: string, n = 6, seed = 3) => paint(512, 512, (x) => {
  const r = rnd(seed); x.fillStyle = base; x.fillRect(0, 0, 512, 512);
  const pw = 512 / n;
  for (let i = 0; i < n; i++) {
    x.fillStyle = `rgba(0,0,0,${0.03 + r() * 0.07})`; x.fillRect(i * pw, 0, pw, 512);
    // grain
    x.strokeStyle = dark; x.globalAlpha = 0.35; x.lineWidth = 2;
    for (let k = 0; k < 4; k++) { const gx = i * pw + 8 + r() * (pw - 16); x.beginPath(); x.moveTo(gx, 0); x.bezierCurveTo(gx + 6, 160, gx - 6, 340, gx + 3, 512); x.stroke(); }
    x.globalAlpha = 1;
    // knot
    if (r() > 0.5) { x.strokeStyle = dark; x.lineWidth = 3; x.beginPath(); x.ellipse(i * pw + pw / 2, r() * 512, 7, 12, 0, 0, Math.PI * 2); x.stroke(); }
    // seam + nails
    x.strokeStyle = "#17131c"; x.lineWidth = 5; x.beginPath(); x.moveTo(i * pw, 0); x.lineTo(i * pw, 512); x.stroke();
    x.fillStyle = "#17131c"; [40, 470].forEach((y) => { x.beginPath(); x.arc(i * pw + 10, y, 4, 0, 7); x.fill(); x.beginPath(); x.arc(i * pw + pw - 10, y, 4, 0, 7); x.fill(); });
  }
});
export const damask = (base: string, ink: string) => paint(512, 512, (x) => {
  x.fillStyle = base; x.fillRect(0, 0, 512, 512);
  x.strokeStyle = ink; x.globalAlpha = 0.45; x.lineWidth = 4;
  for (let i = 0; i < 4; i++) for (let j = 0; j < 4; j++) {
    const cx = i * 128 + (j % 2) * 64 + 32, cy = j * 128 + 64;
    x.beginPath(); x.moveTo(cx, cy - 40); x.bezierCurveTo(cx + 30, cy - 20, cx + 30, cy + 20, cx, cy + 40); x.bezierCurveTo(cx - 30, cy + 20, cx - 30, cy - 20, cx, cy - 40); x.stroke();
    x.beginPath(); x.arc(cx, cy, 8, 0, 7); x.stroke();
  }
  x.globalAlpha = 1;
}, [2, 2]);
