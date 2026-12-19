// Ep5 look test — plan 16 "Nobody else gets a single bite." (voice 44.1–47.0 s)
// Servant close-up; on "bite" he whips round to the king's pheasant; coat tails + ponytail lag behind.
import React, { useMemo, useState } from "react";
import { AbsoluteFill, Audio, interpolate, Easing, staticFile, useCurrentFrame, useVideoConfig, delayRender, continueRender } from "remotion";
import { ThreeCanvas } from "@remotion/three";
import { EffectComposer, N8AO, DepthOfField, Vignette, Bloom } from "@react-three/postprocessing";
import * as THREE from "three";
import "@react-three/fiber";
import { Cam } from "../ep3/three/Scene2";
import { I, matte, flat, InkEdges, planks, damask, paint } from "./Ink";
import { Servant, springLag } from "./Servant";

export const SERVANTTEST_FRAMES = 90;
const VO_AT = 44.1;
const WORDS: [string, number][] = [["nobody", 0.14], ["else", 0.34], ["gets", 0.76], ["a", 1.06], ["single", 1.24], ["bite.", 1.56]];
const cl = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
const ip = (t: number, a: number[], b: number[], e?: (x: number) => number) => interpolate(t, a, b, { ...cl, easing: e });
const TURN = 1.5;

// body yaw: looking left toward the king, then whips round to the pheasant on "bite"
const yaw = (t: number) => ip(t, [TURN, TURN + 0.32], [-0.55, 0.85], Easing.out(Easing.back(1.6)));

const Room: React.FC = () => {
  const T = useMemo(() => ({
    wall: damask("#c9473f", "#7d1f23"),
    wood: planks("#a8693a", "#5c3318", 5, 7),
    floor: planks("#b77b45", "#6a3d1d", 8, 11),
    art: paint(256, 320, (x) => { const g = x.createLinearGradient(0, 0, 0, 320); g.addColorStop(0, "#8fd0ff"); g.addColorStop(1, "#ffe1a8"); x.fillStyle = g; x.fillRect(0, 0, 256, 320); x.fillStyle = "#4f8f4a"; x.beginPath(); x.ellipse(128, 300, 220, 90, 0, 0, 7); x.fill(); x.fillStyle = "#f6e3d3"; x.beginPath(); x.arc(128, 170, 46, 0, 7); x.fill(); x.strokeStyle = "#17131c"; x.lineWidth = 6; x.stroke(); x.fillStyle = "#f2b630"; for (let i = 0; i < 5; i++) { x.beginPath(); x.moveTo(90 + i * 19, 126); x.lineTo(99 + i * 19, 100); x.lineTo(108 + i * 19, 126); x.fill(); } }),
    cloth: paint(256, 256, (x) => { x.fillStyle = "#fbf6ea"; x.fillRect(0, 0, 256, 256); x.strokeStyle = "#d9cdb4"; x.lineWidth = 3; for (let i = 0; i < 8; i++) { x.beginPath(); x.moveTo(i * 32 + 10, 0); x.quadraticCurveTo(i * 32 + 22, 128, i * 32 + 8, 256); x.stroke(); } }),
  }), []);
  if (T.floor) T.floor.repeat.set(4, 4);
  const G = useMemo(() => ({ box: new THREE.BoxGeometry(1, 1, 1), plane: new THREE.PlaneGeometry(1, 1), sph: new THREE.SphereGeometry(1, 32, 24), cyl: new THREE.CylinderGeometry(1, 1, 1, 32), leg: new THREE.CapsuleGeometry(0.035, 0.16, 6, 10), flame: new THREE.ConeGeometry(0.03, 0.09, 10) }), []);
  const M = useMemo(() => ({
    wall: matte("#ffffff", { map: T.wall ?? undefined }), wood: matte("#ffffff", { map: T.wood ?? undefined }), floor: matte("#ffffff", { map: T.floor ?? undefined }),
    gold: matte("#f2b630"), art: flat("#ffffff", { map: T.art ?? undefined }), cloth: matte("#ffffff", { map: T.cloth ?? undefined }), silver: matte("#dfe5ee"),
    roast: matte("#b8642c"), roastD: matte("#8a4520"), sky: flat("#9fdcff"), candle: matte("#fff6df"), flame: flat("#ffd36b"), green: matte("#5aa04a"), wine: matte("#8e1b2e"),
  }), [T]);
  return (
    <group>
      {/* floor */}
      <mesh geometry={G.plane} material={M.floor} rotation={[-Math.PI / 2, 0, 0]} scale={[8, 8, 1]} receiveShadow />
      {/* back wall: damask + wood wainscot + gold rail */}
      <mesh geometry={G.plane} material={M.wall} position={[0, 2.2, -1.3]} scale={[8, 4.4, 1]} receiveShadow />
      <I g={G.box} m={M.wood} p={[0, 0.5, -1.25]} s={[8, 1.0, 0.1]} w="s" />
      <I g={G.box} m={M.gold} p={[0, 1.02, -1.2]} s={[8, 0.06, 0.08]} w="s" />
      {/* painting of the king, gold frame */}
      <group position={[-0.95, 2.05, -1.22]} rotation={[0, 0, 0.03]}>
        <I g={G.box} m={M.gold} s={[0.95, 1.15, 0.08]} w="s" />
        <mesh geometry={G.plane} material={M.art} position={[0, 0, 0.045]} scale={[0.78, 0.98, 1]} />
      </group>
      {/* window with sky */}
      <group position={[1.25, 2.15, -1.24]}>
        <I g={G.box} m={M.gold} s={[0.9, 1.7, 0.06]} w="s" />
        <mesh geometry={G.plane} material={M.sky} position={[0, 0, 0.035]} scale={[0.76, 1.56, 1]} />
        <I g={G.box} m={M.gold} p={[0, 0, 0.05]} s={[0.04, 1.56, 0.03]} w="s" />
        <I g={G.box} m={M.gold} p={[0, 0.2, 0.05]} s={[0.76, 0.04, 0.03]} w="s" />
      </group>
      {/* candle sconce */}
      <group position={[0.15, 1.85, -1.2]}>
        <I g={G.box} m={M.gold} s={[0.06, 0.3, 0.06]} w="s" />
        {[-0.12, 0.12].map((x, i) => <group key={i} position={[x, 0.1, 0.08]}><I g={G.cyl} m={M.candle} s={[0.03, 0.18, 0.03]} w="s" /><mesh geometry={G.flame} material={M.flame} position={[0, 0.14, 0]} /></group>)}
      </group>
      {/* potted orange tree */}
      <group position={[-1.6, 0, -0.9]}>
        <I g={G.cyl} m={M.wood} p={[0, 0.22, 0]} s={[0.22, 0.44, 0.22]} w="s" />
        <I g={G.sph} m={M.green} p={[0, 0.95, 0]} s={[0.4, 0.45, 0.4]} w="s" />
      </group>
      {/* the KING'S TABLE in foreground (right): cloth, roast pheasant, goblet */}
      <group position={[0.8, 0, 0.75]}>
        <I g={G.box} m={M.cloth} p={[0, 0.78, 0]} s={[1.2, 0.08, 1.0]} w="s" />
        <I g={G.box} m={M.cloth} p={[0, 0.5, 0]} s={[1.16, 0.56, 0.96]} w="s" />
        <group position={[-0.25, 0.84, -0.1]}>
          <I g={G.cyl} m={M.silver} s={[0.3, 0.025, 0.3]} w="s" />
          <I g={G.sph} m={M.roast} p={[0, 0.1, 0]} s={[0.2, 0.13, 0.15]} w="s" />
          {[1, -1].map((s) => <I key={s} g={G.leg} m={M.roastD} p={[0.15, 0.12, 0.07 * s]} r={[0, 0, -1.0]} w="s" />)}
        </group>
        <group position={[0.15, 0.84, 0.15]}>
          <I g={G.cyl} m={M.gold} p={[0, 0.02, 0]} s={[0.05, 0.03, 0.05]} w="s" />
          <I g={G.cyl} m={M.gold} p={[0, 0.1, 0]} s={[0.012, 0.16, 0.012]} w="s" />
          <I g={G.cyl} m={M.wine} p={[0, 0.22, 0]} s={[0.055, 0.1, 0.055]} w="s" />
        </group>
      </group>
    </group>
  );
};

const useFont = () => {
  const [h] = useState(() => delayRender("font"));
  useMemo(() => {
    const f = new FontFace("CapFont", `url(${staticFile("fonts/Inter-ExtraBold.otf")})`);
    f.load().then((ff) => { (document as any).fonts.add(ff); continueRender(h); }).catch(() => continueRender(h));
  }, [h]);
};

const Caption: React.FC<{ t: number }> = ({ t }) => {
  let w = ""; for (const [s, at] of WORDS) if (t >= at) w = s;
  if (!w || t > 2.6) return null;
  const at = WORDS.find(([s]) => s === w)![1];
  const pop = ip(t, [at, at + 0.08], [0.85, 1], Easing.out(Easing.back(2)));
  return (
    <AbsoluteFill style={{ justifyContent: "flex-start", alignItems: "center", paddingTop: 1180 }}>
      <div style={{ fontFamily: "CapFont", fontSize: 118, color: "#fff", WebkitTextStroke: "14px #17131c", paintOrder: "stroke fill", transform: `scale(${pop})`, letterSpacing: -1, textShadow: "0 6px 0 rgba(0,0,0,0.35)" }}>{w}</div>
    </AbsoluteFill>
  );
};

export const ServantTest: React.FC = () => {
  useFont();
  const f = useCurrentFrame();
  const { width, height } = useVideoConfig();
  const t = f / 30;
  const y = yaw(t);
  const sp = springLag(yaw, t, 70, 7);
  const lag = sp.x - y; // tails trail behind the body
  const swing = Math.min(1, Math.abs(sp.v) * 0.12);
  const headY = ip(t, [TURN - 0.06, TURN + 0.2], [0, 0.18], Easing.out(Easing.quad)) - ip(t, [TURN + 0.2, TURN + 0.6], [0, 0.18]);
  const chew = t > TURN + 0.45 ? (Math.sin((t - TURN) * 16) > 0 ? 1 : 0.2) : 0; // drooling chew-at-nothing after the turn
  const pose = {
    lag, swing, headY, headX: ip(t, [TURN, TURN + 0.3], [-0.05, 0.12]),
    lookX: ip(t, [TURN - 0.1, TURN + 0.1], [-0.7, 0.8]), lookY: ip(t, [TURN, TURN + 0.3], [0.1, -0.6]),
    brow: ip(t, [0, TURN, TURN + 0.2], [-0.6, -0.6, 0.5]), blink: ip(t, [0.9, 0.97, 1.04], [0, 1, 0]) + ip(t, [TURN - 0.04, TURN, TURN + 0.06], [0, 0.8, 0]),
    mouth: t < TURN ? 0 : chew,
    lSh: [0.05, 0, 0.12] as [number, number, number], rSh: [ip(t, [TURN, TURN + 0.3], [0.05, -0.9]), 0, -0.12] as [number, number, number], lEl: 0.25, rEl: ip(t, [TURN, TURN + 0.3], [0.25, 0.9]),
  };
  // gentle push-in
  const camZ = ip(t, [0, 3], [3.55, 3.2], Easing.inOut(Easing.sin));
  return (
    <AbsoluteFill style={{ background: "#000" }}>
      <ThreeCanvas width={width} height={height} shadows gl={{ antialias: true, toneMapping: THREE.NoToneMapping }} camera={{ fov: 40, near: 0.1, far: 40 }}>
        <color attach="background" args={["#9fdcff"]} />
        <Cam pos={new THREE.Vector3(-0.35, 1.45, camZ)} tgt={new THREE.Vector3(0.25, 1.12, 0)} fov={38} />
        <hemisphereLight args={["#dff1ff", "#e8b07a", 1.45]} />
        <directionalLight position={[-3, 5, 4]} intensity={1.5} color="#fff0d6" castShadow shadow-mapSize={[2048, 2048]} shadow-bias={-0.0005} shadow-camera-left={-4} shadow-camera-right={4} shadow-camera-top={4} shadow-camera-bottom={-4} />
        <directionalLight position={[3, 3, -3]} intensity={0.8} color="#bfe3ff" />
        <Room />
        <Servant pose={pose} rotationY={y} position={[0, 0, 0]} />
        <EffectComposer multisampling={4}>
          <N8AO aoRadius={0.3} intensity={0.9} distanceFalloff={0.5} />
          <InkEdges thick={1.4} sens={0.02} />
          <DepthOfField target={[0, 1.5, 0]} focalLength={0.06} bokehScale={1.2} />
          <Bloom intensity={0.35} luminanceThreshold={0.9} mipmapBlur />
          <Vignette eskil={false} offset={0.35} darkness={0.35} />
        </EffectComposer>
      </ThreeCanvas>
      <Caption t={t} />
      <Audio src={staticFile("ep5/voice.mp3")} startFrom={Math.round(VO_AT * 30)} />
    </AbsoluteFill>
  );
};
