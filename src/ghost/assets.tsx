import React, { useLayoutEffect, useMemo, useState } from "react";
import * as THREE from "three";
import { GLTFLoader } from "three/examples/jsm/loaders/GLTFLoader.js";
import { RGBELoader } from "three/examples/jsm/loaders/RGBELoader.js";
import { useThree } from "@react-three/fiber";
import { continueRender, delayRender, staticFile } from "remotion";
import { rand } from "../rat/kit";

// Poly Haven (CC0) assets, fetched with scripts/ph_fetch.py into public/ph/.
// Loaders are cached per URL; each first use holds the frame with delayRender until loaded.

const cache = new Map<string, Promise<unknown>>();
const done = new Map<string, unknown>();

function useLoaded<T>(key: string, load: () => Promise<T>): T | null {
  const [, force] = useState(0);
  if (done.has(key)) return done.get(key) as T;
  if (!cache.has(key)) {
    const h = delayRender(`asset ${key}`, { timeoutInMilliseconds: 170000 });
    cache.set(
      key,
      load().then(
        (v) => {
          done.set(key, v);
          continueRender(h);
          return v;
        },
        (e) => {
          console.error("asset failed", key, e);
          continueRender(h);
        },
      ),
    );
  }
  cache.get(key)!.then(() => force((x) => x + 1));
  return null;
}

const loadGltf = (id: string) =>
  new GLTFLoader().loadAsync(staticFile(`ph/models/${id}/${id}.gltf`)).then((g) => {
    g.scene.traverse((o) => {
      const m = o as THREE.Mesh;
      if (m.isMesh) {
        m.castShadow = true;
        m.receiveShadow = true;
      }
    });
    return g.scene;
  });
export const useGltf = (id: string) => useLoaded(`m:${id}`, () => loadGltf(id));

const loadHdri = (id: string) =>
  new RGBELoader().loadAsync(staticFile(`ph/hdri/${id}.hdr`)).then((t) => {
    t.mapping = THREE.EquirectangularReflectionMapping;
    return t;
  });
export const useHdri = (id: string) => useLoaded(`h:${id}`, () => loadHdri(id));

type Pbr = { map: THREE.Texture; normalMap: THREE.Texture; roughnessMap: THREE.Texture };
const loadPbr = (id: string): Promise<Pbr> => {
  const L = new THREE.TextureLoader();
  return Promise.all(["diff", "nor", "rough"].map((n) => L.loadAsync(staticFile(`ph/tex/${id}/${n}.jpg`)))).then(([map, normalMap, roughnessMap]) => {
    map.colorSpace = THREE.SRGBColorSpace;
    return { map, normalMap, roughnessMap };
  });
};

// Load everything a video needs before any 3D shot mounts: the 3D canvas only redraws on frame
// changes, so an asset arriving after the first draw would otherwise be missing from that frame.
const need = (key: string, load: () => Promise<unknown>) => {
  if (!cache.has(key)) cache.set(key, load().then((v) => (done.set(key, v), v)));
  return cache.get(key)!;
};
export const Preload: React.FC<{ models?: string[]; hdris?: string[]; textures?: string[]; children: React.ReactNode }> = ({ models = [], hdris = [], textures = [], children }) => {
  const keys = [...models.map((m) => `m:${m}`), ...hdris.map((h) => `h:${h}`), ...textures.map((t) => `t:${t}`)];
  const ready = keys.every((k) => done.has(k));
  const [, force] = useState(0);
  const [handle] = useState(() => (ready ? null : delayRender("preload assets", { timeoutInMilliseconds: 170000 })));
  if (!ready) {
    Promise.all([
      ...models.map((m) => need(`m:${m}`, () => loadGltf(m))),
      ...hdris.map((h) => need(`h:${h}`, () => loadHdri(h))),
      ...textures.map((t) => need(`t:${t}`, () => loadPbr(t))),
    ]).then(
      () => force((x) => x + 1),
      (e) => console.error("preload failed", e),
    );
    return null;
  }
  if (handle !== null) setTimeout(() => continueRender(handle), 0);
  return <>{children}</>;
};

export const usePbr = (id: string, repeat: [number, number]) => {
  const set = useLoaded(`t:${id}`, () => loadPbr(id));
  return useMemo(() => {
    if (!set) return null;
    const out = { map: set.map.clone(), normalMap: set.normalMap.clone(), roughnessMap: set.roughnessMap.clone() };
    for (const t of Object.values(out)) {
      t.wrapS = t.wrapT = THREE.RepeatWrapping;
      t.repeat.set(repeat[0], repeat[1]);
      t.anisotropy = 8;
      t.needsUpdate = true;
    }
    return out;
  }, [set, repeat[0], repeat[1]]);
};

// HDRI as sky + image-based lighting
export const Sky: React.FC<{ id: string; intensity?: number; bg?: number; rotation?: number }> = ({ id, intensity = 1, bg = 1, rotation = 0 }) => {
  const tex = useHdri(id);
  const { scene } = useThree();
  const apply = () => {
    if (!tex) return;
    scene.environment = tex;
    scene.environmentIntensity = intensity;
    scene.environmentRotation.set(0, rotation, 0);
    if (bg > 0) {
      // set after the Stage's <color attach="background"> so the photo sky wins
      scene.background = tex;
      scene.backgroundIntensity = bg;
      scene.backgroundRotation.set(0, rotation, 0);
    }
  };
  apply();
  useLayoutEffect(apply);
  return null;
};

// One model placed in the world (cloned so it can be used many times)
export const Model: React.FC<{ id: string; p: [number, number, number]; s?: number; r?: number; node?: string }> = ({ id, p, s = 1, r = 0, node }) => {
  const scene = useGltf(id);
  const obj = useMemo(() => {
    if (!scene) return null;
    const src = node ? scene.getObjectByName(node) ?? scene : scene;
    const c = src.clone(true);
    if (node) c.position.set(0, 0, 0);
    return c;
  }, [scene, node]);
  if (!obj) return null;
  return <primitive object={obj} position={p} scale={s} rotation={[0, r, 0]} />;
};

// Scatter grass clumps over a rectangle (deterministic)
export const GrassField: React.FC<{ x: [number, number]; z: [number, number]; n: number; seed?: number; s?: number; avoid?: (x: number, z: number) => boolean }> = ({ x, z, n, seed = 1, s = 1, avoid }) => {
  const g1 = useGltf("grass_medium_01");
  const g2 = useGltf("grass_medium_02");
  const items = useMemo(() => {
    if (!g1 || !g2) return [];
    const parts: THREE.Object3D[] = [];
    for (const sc of [g1, g2]) sc.traverse((o) => (o as THREE.Mesh).isMesh && parts.push(o));
    const out: THREE.Object3D[] = [];
    for (let i = 0; i < n; i++) {
      const px = x[0] + rand(seed + i * 1.37) * (x[1] - x[0]);
      const pz = z[0] + rand(seed + i * 2.91) * (z[1] - z[0]);
      if (avoid && avoid(px, pz)) continue;
      const src = parts[Math.floor(rand(seed + i * 5.13) * parts.length)];
      const m = src.clone();
      m.position.set(px, 0, pz);
      m.rotation.set(0, rand(seed + i * 7.7) * Math.PI * 2, 0);
      m.scale.setScalar(s * (0.8 + rand(seed + i * 3.3) * 0.7));
      out.push(m);
    }
    return out;
  }, [g1, g2, n, seed, s, x[0], x[1], z[0], z[1]]);
  return (
    <group>
      {items.map((o, i) => (
        <primitive key={i} object={o} />
      ))}
    </group>
  );
};
