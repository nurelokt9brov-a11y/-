import React, { useMemo } from "react";
import { AbsoluteFill, interpolate, Easing } from "remotion";
import * as THREE from "three";
import { Stage } from "../rat/Stage";
import { CameraRig, Box, Cyl, Bulb, Shaft, Dust, rand } from "../rat/kit";
import { Char, ContactShadow, Crowd, drawChar, type CharSpec, type Pose } from "../rat/characters";
import { Sky, Model } from "../ghost/assets";
import { Ocean, StormSky, Bolt, strikes, Far, SEA } from "../mystery/sea";
import { RockIsle } from "../mystery/land";
import { PCAST } from "./cast";
import { CellRoom, Fortress, Tower, Block, Rain, Room, Bars, Monitor, SteelDoor, Fence, Card, useCanvas, useNewspaper, usePbrMat, Slab, TexBox, SpotAt, Searchlight, Blob, useScrape } from "./sets";
import { Counter, Title, Stamp, Flash, Zzz, MapInset, Calendar, Ruler, shake } from "./overlays";

export type ShotProps = { f: number; dur: number };
type V3 = [number, number, number];
const T = (f: number) => f / 60;
const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
const io = Easing.inOut(Easing.cubic);
const ramp = (f: number, a: number, b: number, e = io) => interpolate(f, [a, b], [0, 1], { ...clamp, easing: e });
const lerp = (a: number, b: number, k: number) => a + (b - a) * k;
const walk = (t: number, speed = 1) => Math.sin(t * Math.PI * 2 * 1.5 * speed);

const LEO = PCAST.Leo;
const GUARD = PCAST.Guard;

const P: React.FC<{ spec: CharSpec; pose: Pose; t: number; p: V3; h?: number; flip?: boolean; light?: number; face?: number; shadow?: boolean }> = ({ spec, pose, t, p, h = 1.8, flip, light = 0.05, face, shadow = true }) => (
  <>
    <Char spec={spec} pose={pose} t={t} p={p} height={h} flip={flip} light={light} face={face} />
    {shadow && <ContactShadow p={[p[0], Math.max(0, p[1]) + 0.01, p[2]]} r={0.26 * (h / 1.8)} opacity={0.4} />}
  </>
);

// screen-space shake wrapper
const Shake: React.FC<{ xy: number[]; children: React.ReactNode }> = ({ xy, children }) => <AbsoluteFill style={{ transform: `translate(${xy[0]}px, ${xy[1]}px) scale(1.04)` }}>{children}</AbsoluteFill>;

// ============ night sea around the island ============
const NightSea: React.FC<{ t: number; f: number; flashAt?: number[]; amp?: number; rain?: V3 }> = ({ t, f, flashAt = [], amp = 1, rain }) => {
  const fl = strikes(f, flashAt);
  return (
    <>
      <Far />
      <Sky id="qwantani_moonrise_puresky" intensity={0.25 + fl} bg={0} />
      <StormSky t={t} flash={fl} dark={1.25} tint="#7f9fc0" horizon="#1c2c3e" />
      <directionalLight position={[-60, 80, -100]} intensity={0.9 + fl * 4} color="#9db8e0" castShadow shadow-mapSize={[2048, 2048]} shadow-camera-left={-80} shadow-camera-right={80} shadow-camera-top={80} shadow-camera-bottom={-80} shadow-camera-far={400} />
      <ambientLight intensity={0.12 + fl * 0.8} color="#7f9fc0" />
      <Ocean t={t} look={SEA.night} amp={amp} flash={fl} />
      {rain && <Rain t={t} c={rain} spread={[60, 40, 60]} n={2400} len={0.9} speed={26} />}
    </>
  );
};

const Island: React.FC<{ t: number; lit?: number; spots?: boolean }> = ({ t, lit = 1, spots }) => (
  <>
    <RockIsle p={[0, -2, 0]} s={1.6} />
    <group position={[0, 9.6, 0]} scale={0.72}>
      <Fortress p={[0, 0, 0]} t={t} lit={lit} spots={spots} />
    </group>
  </>
);

// 1 Hook (0-3.8s): storm, rain, the fortress island lit by searchlights
export const S01: React.FC<ShotProps> = ({ f, dur }) => {
  const t = T(f);
  return (
    <Stage bg="#0a1420" exposure={1.05} bloom={1.2} bloomThreshold={0.85} fog={["#0e1a26", 90, 900]}>
      <CameraRig frame={f} keys={[{ f: 0, pos: [70, 10, 190], look: [0, 16, 0], fov: 38 }, { f: dur, pos: [34, 17, 96], look: [0, 17, 0], fov: 42 }]} />
      <NightSea t={t + 5} f={f} flashAt={[14, 150]} amp={1.25} rain={[40, 16, 120 - t * 20]} />
      <Island t={t} />
      <Bolt from={[-300, 360, -700]} to={[-250, 0, -700]} seed={5} on={strikes(f, [14])} width={2} />
      <Bolt from={[260, 360, -800]} to={[230, 0, -800]} seed={9} on={strikes(f, [150])} width={1.8} />
    </Stage>
  );
};

// cell lighting stage
const CellStage: React.FC<{ children: React.ReactNode; exposure?: number; bloom?: number }> = ({ children, exposure = 1.1, bloom = 0.9 }) => (
  <Stage bg="#07080b" exposure={exposure} bloom={bloom} bloomThreshold={0.8}>
    <ambientLight intensity={0.05} color="#8899bb" />
    {children}
  </Stage>
);

// 2 "Meet Leo." — cell under a warm hanging bulb, Leo waves
export const S02: React.FC<ShotProps> = ({ f, dur }) => {
  const t = T(f);
  const wave = Math.sin(t * 9) * 18;
  return (
    <CellStage>
      <CameraRig frame={f} keys={[{ f: 0, pos: [0.5, 1.45, 3.9], look: [0, 1.35, -0.2], fov: 46 }, { f: dur, pos: [0.15, 1.55, 2.6], look: [0, 1.45, -0.2], fov: 42 }]} />
      <CellRoom t={t} moon={0.6} bars={false} />
      <P spec={LEO} pose={{ eyes: "sly", mouth: "smirk", armR: [150 + wave, 30], armL: [10, 10] }} t={t} p={[0.15, 0, -0.3]} />
    </CellStage>
  );
};

// 3 "Sentence. Five years." — mugshot wall with height lines, placard, camera flash
const useMugWall = () =>
  useCanvas(512, 1024, (c) => {
    c.fillStyle = "#9fa6ae";
    c.fillRect(0, 0, 512, 1024);
    c.strokeStyle = "#2a2e36";
    c.fillStyle = "#2a2e36";
    c.font = "bold 30px sans-serif";
    for (let i = 0; i <= 20; i++) {
      const y = 1024 - i * 50;
      c.lineWidth = i % 2 ? 3 : 6;
      c.beginPath();
      c.moveTo(0, y);
      c.lineTo(512, y);
      c.stroke();
      if (i % 2 === 0) c.fillText(`${i * 10}`, 12, y - 10);
    }
  });
const usePlacard = () =>
  useCanvas(512, 300, (c) => {
    c.fillStyle = "#16181c";
    c.fillRect(0, 0, 512, 300);
    c.strokeStyle = "#f4f1e8";
    c.lineWidth = 8;
    c.strokeRect(12, 12, 488, 276);
    c.fillStyle = "#f4f1e8";
    c.textAlign = "center";
    c.font = "900 64px MontserratLocal, sans-serif";
    c.fillText("INMATE 4127", 256, 105);
    c.fillStyle = "#ffd34d";
    c.font = "900 92px MontserratLocal, sans-serif";
    c.fillText("5 YEARS", 256, 225);
  });
export const S03: React.FC<ShotProps> = ({ f, dur }) => {
  const t = T(f);
  const wall = useMugWall();
  const plac = usePlacard();
  const five = 56;
  return (
    <>
      <Stage bg="#111317" exposure={1.05} bloom={0.6} bloomThreshold={0.95}>
        <CameraRig frame={f} keys={[{ f: 0, pos: [0, 1.25, 3.6], look: [0, 1.0, 0], fov: 44 }, { f: dur, pos: [0, 1.3, 3.0], look: [0, 1.05, 0], fov: 44 }]} />
        <ambientLight intensity={0.12} />
        <SpotAt p={[0.8, 2.6, 3.5]} at={[0, 1.2, 0]} angle={0.5} intensity={30} distance={12} color="#fff6ea" />
        <Card p={[0, 1.8, -0.45]} w={3.6} h={3.6} map={wall} />
        <Slab p={[0, -0.05, 0]} s={[6, 0.1, 4]} mat={useMemo(() => new THREE.MeshStandardMaterial({ color: "#4a4e55", roughness: 0.9 }), [])} />
        <P spec={LEO} pose={{ eyes: f > five ? "worried" : "sly", mouth: f > five ? "teeth" : "flat", armL: [60, 70], armR: [60, 70] }} t={t} p={[0, 0, 0]} />
        <Card p={[0, 1.08, 0.08]} w={0.82} h={0.48} map={plac} />
      </Stage>
      <Flash f={f} at={[8, five]} />
    </>
  );
};

// 4 "Cell. Two by three meters." — high view into the open-top cell, dimension arrows
const useDimLabel = (text: string) =>
  useCanvas(256, 128, (c) => {
    c.clearRect(0, 0, 256, 128);
    c.fillStyle = "#ffd34d";
    c.strokeStyle = "#16121c";
    c.lineWidth = 14;
    c.textAlign = "center";
    c.textBaseline = "middle";
    c.font = "900 92px MontserratLocal, sans-serif";
    c.strokeText(text, 128, 64);
    c.fillText(text, 128, 64);
  }, [text]);
const Arrow: React.FC<{ a: V3; b: V3; k: number }> = ({ a, b, k }) => {
  const d = new THREE.Vector3(b[0] - a[0], b[1] - a[1], b[2] - a[2]);
  const L = d.length() * k;
  if (L < 0.01) return null;
  const dir = d.clone().normalize();
  const mid = new THREE.Vector3(...a).addScaledVector(dir, L / 2);
  const q = new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 1, 0), dir);
  const e = new THREE.Euler().setFromQuaternion(q);
  const mat = new THREE.MeshBasicMaterial({ color: new THREE.Color("#ffd34d").multiplyScalar(1.6), toneMapped: false });
  const tip = new THREE.Vector3(...a).addScaledVector(dir, L);
  return (
    <>
      <mesh position={mid} rotation={e} material={mat}>
        <cylinderGeometry args={[0.03, 0.03, L, 10]} />
      </mesh>
      <mesh position={tip} rotation={e} material={mat}>
        <coneGeometry args={[0.09, 0.2, 14]} />
      </mesh>
      <mesh position={a} rotation={new THREE.Euler(e.x + Math.PI, e.y, e.z)} material={mat}>
        <coneGeometry args={[0.09, 0.2, 14]} />
      </mesh>
    </>
  );
};
export const S04: React.FC<ShotProps> = ({ f, dur }) => {
  const t = T(f);
  const two = useDimLabel("2 M");
  const three = useDimLabel("3 M");
  const k1 = ramp(f, 48, 72), k2 = ramp(f, 70, 96);
  return (
    <CellStage exposure={1.15}>
      <CameraRig frame={f} keys={[{ f: 0, pos: [1.2, 4.6, 5.0], look: [0, 0.5, -0.4], fov: 46 }, { f: dur, pos: [0.4, 4.9, 4.5], look: [0, 0.4, -0.4], fov: 46 }]} />
      <CellRoom t={t} ceiling={false} moon={0.4} bars={false} />
      <P spec={LEO} pose={{ eyes: "big", mouth: "o", armL: [20, 10], armR: [20, 10] }} t={t} p={[0.2, 0, 0.3]} face={0.1} h={1.9} />
      <group position={[0, 0.06, 0]}>
        <Arrow a={[-1.45, 0, 2.05]} b={[1.45, 0, 2.05]} k={k1} />
        <Arrow a={[1.45, 0, 1.95]} b={[1.45, 0, -1.95]} k={k2} />
      </group>
      {k1 > 0.5 && <Card p={[0, 0.12, 1.65]} w={1.1 * k1} h={0.55 * k1} map={two} rot={[-Math.PI / 2 + 0.6, 0, 0]} basic />}
      {k2 > 0.5 && <Card p={[1.0, 0.12, 0]} w={1.1 * k2} h={0.55 * k2} map={three} rot={[-Math.PI / 2 + 0.6, 0, 0]} basic />}
      <ambientLight intensity={0.25} color="#ffe2c0" />
    </CellStage>
  );
};

// 5 "Four hundred guards." — long cell block, rows of guards
export const S05: React.FC<ShotProps> = ({ f, dur }) => {
  const t = T(f);
  const rows = useMemo(() => {
    const a: V3[] = [], b: V3[] = [];
    for (let i = 0; i < 18; i++) {
      a.push([-1.25, 0, 1 - i * 1.6]);
      b.push([1.25, 0, 0.2 - i * 1.6]);
    }
    return [a, b];
  }, []);
  return (
    <>
      <Stage bg="#0d1014" exposure={1.1} bloom={0.9} bloomThreshold={0.85} fog={["#151a20", 8, 34]}>
        <Far far={200} />
        <CameraRig frame={f} keys={[{ f: 0, pos: [0, 1.45, 6.5], look: [0, 1.5, -10], fov: 50 }, { f: dur, pos: [0, 1.75, 2.8], look: [0, 1.55, -10], fov: 48 }]} />
        <ambientLight intensity={0.15} color="#a9b8cc" />
        <group position={[0, 0, -14]}>
          <Room size={[6, 4.5, 40]} wall="brushed_concrete" floor="anti_slip_concrete" wallColor="#9da3a8" floorColor="#7d7f82" per={3} open={["front"]} />
        </group>
        {/* yellow floor line */}
        <Box p={[0, 0.01, -14]} s={[0.12, 0.01, 40]} color="#d8b21c" rough={0.6} noShadow />
        {Array.from({ length: 9 }, (_, i) => (
          <React.Fragment key={i}>
            <Bars p={[-2.95, 0, 2 - i * 4.2]} w={3} h={3} rot={Math.PI / 2} />
            <Bars p={[2.95, 0, 2 - i * 4.2]} w={3} h={3} rot={-Math.PI / 2} />
            <Bulb p={[0, 4.1, 2 - i * 4.2]} color="#ffd9a0" intensity={7} distance={8} size={0.07} shadow={i < 2} glow={7} />
            <Box p={[0, 4.3, 2 - i * 4.2]} s={[0.9, 0.1, 0.3]} color="#2a2e34" metal={0.5} />
          </React.Fragment>
        ))}
        <Crowd spec={GUARD} pose={{ eyes: "fierce", mouth: "flat", armL: [8, 8], armR: [8, 8] }} at={rows[0]} height={1.8} face={0.25} />
        <Crowd spec={PCAST.Guard2} pose={{ eyes: "fierce", mouth: "flat", armL: [8, 8], armR: [8, 8] }} at={rows[1]} height={1.8} face={-0.25} />
      </Stage>
      <Counter f={f} at={10} to={400} label="GUARDS" dur={45} />
    </>
  );
};

// 6 "Twelve hundred cameras." — control room wall of CCTV monitors
export const S06: React.FC<ShotProps> = ({ f, dur }) => {
  const t = T(f);
  const cols = 7, rows = 5;
  return (
    <>
      <Stage bg="#070a0d" exposure={1.15} bloom={1.0} bloomThreshold={0.7}>
        <CameraRig frame={f} keys={[{ f: 0, pos: [-0.8, 1.7, 4.6], look: [0.3, 2.2, -2], fov: 52 }, { f: dur, pos: [0.5, 1.8, 3.4], look: [0.2, 2.3, -2], fov: 50 }]} />
        <Room size={[9, 4.6, 7]} wall="brushed_concrete" floor="anti_slip_concrete" wallColor="#5a6168" floorColor="#55585c" open={["front"]} />
        <ambientLight intensity={0.08} color="#9fd0ff" />
        <group position={[0, 0, -3.35]}>
          {Array.from({ length: cols * rows }, (_, i) => (
            <Monitor key={i} p={[(i % cols - (cols - 1) / 2) * 1.0, 0.95 + Math.floor(i / cols) * 0.68, 0]} i={i} t={t + i * 0.37} w={0.92} />
          ))}
          <pointLight position={[0, 2.5, 1.2]} intensity={14} distance={9} color="#9fe0ff" />
          <pointLight position={[-2.5, 1.5, 1.2]} intensity={6} distance={6} color="#bfffe0" />
        </group>
        <Model id="metal_office_desk" p={[0.2, 0, -1.9]} s={1.3} />
        {/* security cameras pivoting on the side walls */}
        {[
          [-4.3, 3.9, 1.5, 1],
          [4.3, 3.9, 0.5, -1],
          [-4.3, 3.9, -1.5, 1],
        ].map(([x, y, z, sgn], i) => (
          <group key={i} position={[x, y, z]} rotation={[0.35, sgn * (Math.PI / 2) + Math.sin(t * 1.3 + i) * 0.5, 0]} scale={3}>
            <Model id="security_camera_01" p={[0, 0, 0]} />
          </group>
        ))}
        <P spec={GUARD} pose={{ eyes: "fierce", mouth: "flat", armR: [40, 70], armL: [30, 60] }} t={t} p={[1.7, 0, -1.2]} face={-0.4} />
      </Stage>
      <Counter f={f} at={14} to={1200} label="CAMERAS" dur={50} />
    </>
  );
};

// 7 "Every door, triple-locked." — steel door, three bolts slam shut with red lights
export const S07: React.FC<ShotProps> = ({ f, dur }) => {
  const t = T(f);
  const hits = [66, 80, 94];
  const locks = hits.map((h) => ramp(f, h - 6, h, Easing.in(Easing.quad))) as [number, number, number];
  const glow = hits.map((h) => (f >= h ? 1 : 0)) as [number, number, number];
  const sh = hits.map((h) => shake(f, h, 14, 12)).reduce((a, b) => [a[0] + b[0], a[1] + b[1]], [0, 0]);
  const alarm = (Math.sin(t * 7) + 1) / 2;
  return (
    <Shake xy={sh}>
      <Stage bg="#0a0b0e" exposure={1.1} bloom={1.1} bloomThreshold={0.75}>
        <CameraRig frame={f} keys={[{ f: 0, pos: [1.6, 1.4, 3.6], look: [0.1, 1.3, 0], fov: 44 }, { f: dur, pos: [0.9, 1.3, 2.4], look: [0.25, 1.25, 0], fov: 42 }]} />
        <ambientLight intensity={0.12} />
        <group position={[0, 0, -0.2]}>
          <Room size={[6, 3.4, 6]} wall="brushed_concrete" floor="anti_slip_concrete" wallColor="#8d939a" floorColor="#6d7074" open={["front"]} />
        </group>
        <SteelDoor p={[0, 0, -3.1]} locks={locks} glow={glow} />
        <group position={[0, 0, -3.1 + 3]}>
          <SpotAt p={[1.2, 3.2, 1.0]} at={[0, 1.2, -3]} angle={0.55} intensity={140} distance={12} color="#e8eef6" />
        </group>
        <Bulb p={[1.2, 3.05, -2.9]} color="#ff2a1a" intensity={6 * alarm} distance={7} size={0.09} glow={8 * alarm + 1} />
        <Box p={[1.2, 3.2, -3.05]} s={[0.3, 0.12, 0.2]} color="#222" />
      </Stage>
    </Shake>
  );
};

// 8 "But Leo has a plan." — close-up, swinging lamp, spoon
export const S08: React.FC<ShotProps> = ({ f, dur }) => {
  const t = T(f);
  return (
    <CellStage exposure={1.05}>
      <CameraRig frame={f} keys={[{ f: 0, pos: [-0.5, 1.6, 2.2], look: [0.05, 1.5, -0.3], fov: 40 }, { f: dur, pos: [-0.1, 1.68, 1.25], look: [0.05, 1.6, -0.3], fov: 38 }]} />
      <CellRoom t={t * 1.3} lampSwing={0.18} moon={0.3} bars={false} />
      <P spec={LEO} pose={{ eyes: "sly", mouth: "smirk", armR: [95, 80], propR: "spoon", armL: [10, 10], headTilt: -6 }} t={t} p={[0.05, 0, -0.3]} />
    </CellStage>
  );
};

// 9 "Every night he scrapes the wall with a spoon. 10 cm a week." — moonlight, kneeling, dust
export const S09: React.FC<ShotProps> = ({ f, dur }) => {
  const t = T(f);
  const amount = interpolate(f, [0, dur], [0.15, 0.55], clamp);
  const scr = useScrape(amount);
  const arm = 78 + Math.sin(t * 11) * 12;
  return (
    <>
      <CellStage exposure={1.15} bloom={1}>
        <CameraRig frame={f} keys={[{ f: 0, pos: [-0.6, 1.05, 2.4], look: [0.95, 0.55, -0.6], fov: 46 }, { f: dur, pos: [0.0, 0.95, 1.6], look: [1.05, 0.5, -0.6], fov: 44 }]} />
        <CellRoom t={t} lamp={0} moon={1.2} bars={false} />
        <mesh position={[1.495, 0.45, -0.6]} rotation={[0, -Math.PI / 2, 0]}>
          <planeGeometry args={[0.9, 0.9]} />
          <meshStandardMaterial map={scr} transparent depthWrite={false} roughness={1} />
        </mesh>
        {/* kneeling: feet below the floor so only the upper body shows */}
        <P spec={LEO} pose={{ eyes: "fierce", mouth: "teeth", armR: [arm, 20], propR: "spoon", armL: [20, 40] }} t={t} p={[0.85, -0.6, -0.55]} shadow={false} />
        <Dust center={[1.35, 0.35, -0.6]} spread={[0.3, 0.6, 0.4]} n={70} frame={f * 3} color="#e8dccb" />
        <pointLight position={[0.3, 1.2, 1]} intensity={3} distance={5} color="#6f8fd0" />
        <pointLight position={[0.9, 0.9, 0.2]} intensity={2.5} distance={3} color="#ffb870" />
        <ambientLight intensity={0.1} color="#9fb4e0" />
      </CellStage>
      <Ruler f={f} at={172} />
    </>
  );
};

// 10 "He hides the dust in his pockets and dumps it in the yard." — sunny yard, dust trickling from his trousers
export const S10: React.FC<ShotProps> = ({ f, dur }) => {
  const t = T(f);
  const x = lerp(-3.2, 2.4, f / dur);
  const yardWall = usePbrMat("castle_brick_02_white", [10, 2], "#cfc6b8");
  const crowdAt = useMemo<V3[]>(() => [[-7, 0, -9], [-5.6, 0, -10], [4, 0, -11], [6.5, 0, -8], [9, 0, -12]], []);
  return (
    <Stage bg="#9fc0dd" exposure={0.9} bloom={0.5} bloomThreshold={1.1} fog={["#c3d3de", 40, 160]}>
      <Far far={600} />
      <Sky id="kloofendal_48d_partly_cloudy_puresky" intensity={0.8} bg={1} />
      <directionalLight position={[20, 30, 14]} intensity={2.4} color="#fff1d8" castShadow shadow-mapSize={[2048, 2048]} shadow-camera-left={-20} shadow-camera-right={20} shadow-camera-top={20} shadow-camera-bottom={-20} />
      <CameraRig frame={f} keys={[{ f: 0, pos: [x - 0.6, 1.3, 4.8], look: [x, 1.0, 0], fov: 42 }, { f: dur, pos: [x + 0.6, 1.25, 4.4], look: [x, 0.9, 0], fov: 42 }]} />
      <TexBox p={[0, -0.05, -6]} s={[60, 0.1, 40]} id="chipped_concrete" per={4} color="#b9b4ac" />
      <Slab p={[0, 4, -16]} s={[60, 8, 1]} mat={yardWall} />
      <Fence p={[0, 8, -15.4]} len={60} h={1.6} />
      <Tower p={[12, 0, -14]} h={12} t={t} light={false} />
      <Box p={[-6, 1.2, -15]} s={[3, 2.4, 0.2]} color="#46505a" metal={0.6} rough={0.4} />
      <Crowd spec={{ ...LEO, patch: "2210", hair: "#2b2018" }} pose={{ eyes: "dot", mouth: "flat" }} at={crowdAt} height={1.8} />
      <P spec={LEO} pose={{ eyes: "side", mouth: "smirk", legSwing: walk(t, 0.9), armL: [10 + walk(t) * 15, 10], armR: [10 - walk(t) * 15, 10], lookX: 0.8 }} t={t} p={[x, 0, 0]} />
      {/* dust: falls from the trouser legs and leaves a faint trail */}
      {Array.from({ length: 40 }, (_, i) => {
        const born = (i / 40) * (dur / 60);
        const age = t - born;
        if (age < 0) return null;
        const sx = lerp(-3.2, 2.4, born / (dur / 60)) + (rand(i) - 0.5) * 0.2;
        const y = Math.max(0.02, 0.35 - age * age * 4.9);
        return (
          <mesh key={i} position={[sx, y, 0.05 + (rand(i * 3) - 0.5) * 0.1]}>
            <sphereGeometry args={[y > 0.03 ? 0.025 : 0.05, 8, 6]} />
            <meshStandardMaterial color="#8a7a66" roughness={1} />
          </mesh>
        );
      })}
    </Stage>
  );
};

// 11 "He builds a dummy from soap, paper and his own hair." — items pop onto the bed, the dummy appears
const useDummyFace = () =>
  useCanvas(256, 256, (c) => {
    c.clearRect(0, 0, 256, 256);
    c.fillStyle = "#f4ede0";
    c.strokeStyle = "#1d1a24";
    c.lineWidth = 10;
    c.beginPath();
    c.arc(128, 136, 104, 0, Math.PI * 2);
    c.fill();
    c.stroke();
    c.fillStyle = "#5b3a22";
    c.beginPath();
    c.ellipse(128, 70, 100, 50, 0, Math.PI, Math.PI * 2);
    c.fill();
    c.lineWidth = 8;
    c.beginPath();
    c.moveTo(70, 140);
    c.quadraticCurveTo(90, 152, 108, 140);
    c.moveTo(148, 140);
    c.quadraticCurveTo(166, 152, 186, 140);
    c.moveTo(110, 186);
    c.quadraticCurveTo(128, 196, 146, 186);
    c.stroke();
  });
export const S11: React.FC<ShotProps> = ({ f, dur }) => {
  const t = T(f);
  const face = useDummyFace();
  const pops = [92, 138, 194];
  const k = pops.map((p) => interpolate(f, [p, p + 8, p + 14], [0, 1.25, 1], clamp));
  const dummy = ramp(f, 205, 222);
  const items = 1 - dummy;
  return (
    <CellStage exposure={1.15}>
      <CameraRig frame={f} keys={[{ f: 0, pos: [0.6, 2.2, 1.6], look: [-1.0, 0.6, -0.7], fov: 44 }, { f: dur, pos: [0.3, 1.9, 1.1], look: [-1.0, 0.6, -0.7], fov: 42 }]} />
      <CellRoom t={t} moon={0.5} bars={false} />
      {/* items on the blanket */}
      <group position={[-1.05, 0.68, -0.6]}>
        <Box p={[0.15, 0.04, -0.25]} s={[0.18 * k[0] * items, 0.07 * k[0] * items + 0.001, 0.11 * k[0] * items]} color="#f1f4f6" rough={0.3} />
        <mesh position={[-0.1, 0.07, 0.05]} scale={k[1] * items + 0.001}>
          <icosahedronGeometry args={[0.1, 1]} />
          <meshStandardMaterial color="#f3efe6" roughness={1} flatShading />
        </mesh>
        <mesh position={[0.18, 0.05, 0.3]} scale={[k[2] * items + 0.001, 0.4 * k[2] * items + 0.001, k[2] * items + 0.001]}>
          <sphereGeometry args={[0.1, 12, 8]} />
          <meshStandardMaterial color="#5b3a22" roughness={1} />
        </mesh>
      </group>
      {/* the dummy: a face on the pillow and a lump under the blanket */}
      {dummy > 0 && (
        <group position={[-1.05, 0, -0.7]} scale={[1, dummy, 1]}>
          <Card p={[0, 0.86, -0.7]} w={0.42} h={0.42} map={face} rot={[-0.9, 0, 0]} />
          <mesh position={[0, 0.66, 0.2]} scale={[0.32, 0.16, 0.7]}>
            <sphereGeometry args={[1, 20, 14]} />
            <meshStandardMaterial color="#5d6b4c" roughness={1} />
          </mesh>
        </group>
      )}
      <P spec={LEO} pose={f > 210 ? { eyes: "happy", mouth: "grin", armR: [120, 20], armL: [30, 20] } : { eyes: "sly", mouth: "smirk", armR: [70, 40], armL: [20, 20] }} t={t} p={[-0.25, 0, -1.5]} face={0.6} />
    </CellStage>
  );
};

// 12 "Three years later, the wall breaks." — title card, then the wall bursts open
export const S12: React.FC<ShotProps> = ({ f, dur }) => {
  const t = T(f);
  const hit = 106;
  const scr = useScrape(f >= hit ? 1 : 0.85);
  const after = Math.max(0, (f - hit) / 60);
  const chunks = useMemo(() => Array.from({ length: 26 }, (_, i) => ({ v: [-(0.8 + rand(i) * 2.2), 0.5 + rand(i * 3) * 2.4, (rand(i * 7) - 0.5) * 2.4], s: 0.04 + rand(i * 11) * 0.07, r: rand(i * 13) * 6 })), []);
  return (
    <>
      <Shake xy={shake(f, hit, 26, 22)}>
        <CellStage exposure={1.15} bloom={1.3}>
          <CameraRig frame={f} keys={[{ f: 0, pos: [-0.3, 1.0, 1.9], look: [1.1, 0.5, -0.6], fov: 46 }, { f: dur, pos: [-0.5, 1.1, 2.3], look: [1.1, 0.55, -0.6], fov: 48 }]} />
          <CellRoom t={t} lamp={0} moon={1} bars={false} />
          <mesh position={[1.495, 0.45, -0.6]} rotation={[0, -Math.PI / 2, 0]}>
            <planeGeometry args={[0.9, 0.9]} />
            <meshStandardMaterial map={scr} transparent depthWrite={false} roughness={1} />
          </mesh>
          {f >= hit && (
            <>
              <Bulb p={[1.75, 0.45, -0.6]} color="#bfe0ff" intensity={8} distance={5} size={0.1} glow={4} />
              <Shaft p={[0.9, 0.45, -0.6]} rot={[0, 0, Math.PI / 2]} top={0.6} bottom={0.25} len={1.3} color="#cfe6ff" opacity={0.35} />
              {chunks.map((c, i) => (
                <mesh key={i} position={[1.45 + c.v[0] * after, Math.max(c.s / 2, 0.45 + c.v[1] * after - 4.9 * after * after), -0.6 + c.v[2] * after]} rotation={[c.r + after * 5, c.r * 2 + after * 4, 0]}>
                  <boxGeometry args={[c.s, c.s * 0.8, c.s]} />
                  <meshStandardMaterial color="#9a9288" roughness={1} />
                </mesh>
              ))}
            </>
          )}
          <P spec={LEO} pose={f >= hit ? { eyes: "big", mouth: "grin", armR: [150, 20], armL: [150, 20], propR: "spoon" } : { eyes: "fierce", mouth: "teeth", armR: [80 + Math.sin(t * 13) * 12, 20], propR: "spoon" }} t={t} p={[0.75, -0.6, -0.4]} shadow={false} />
          <Dust center={[1.2, 0.5, -0.6]} spread={[0.9, 1, 0.9]} n={f >= hit ? 120 : 30} frame={f * 4} color="#efe4d4" />
        </CellStage>
      </Shake>
      <Title f={f} at={0} until={70} text="3 YEARS" sub="LATER" color="#ffd34d" top={330} size={150} />
      <Flash f={f} at={[hit]} peak={0.5} len={10} />
    </>
  );
};

// 13 "He crawls through the vents" — cutaway duct, Leo crawling along it
export const S13: React.FC<ShotProps> = ({ f, dur }) => {
  const t = T(f);
  const x = lerp(-2.2, 1.4, f / dur);
  const metal = usePbrMat("blue_metal_plate", [6, 1], "#a3acb6", 0.45, 0.6);
  return (
    <CellStage exposure={1.2} bloom={1}>
      <CameraRig frame={f} keys={[{ f: 0, pos: [x - 0.6, 0.75, 3.6], look: [x + 0.2, 0.45, 0], fov: 44 }, { f: dur, pos: [x - 0.2, 0.7, 3.2], look: [x + 0.3, 0.45, 0], fov: 44 }]} />
      <ambientLight intensity={0.1} />
      {/* duct: floor, roof, back (front cut away) */}
      <Slab p={[0, 0, 0]} s={[12, 0.05, 1]} mat={metal} />
      <Slab p={[0, 0.95, 0]} s={[12, 0.05, 1]} mat={metal} />
      <Slab p={[0, 0.48, -0.5]} s={[12, 0.95, 0.05]} mat={metal} />
      {/* cut edge trim */}
      <Box p={[0, 0.0, 0.5]} s={[12, 0.08, 0.04]} color="#2d333a" metal={0.8} />
      <Box p={[0, 0.95, 0.5]} s={[12, 0.08, 0.04]} color="#2d333a" metal={0.8} />
      {/* wall cutaway around the duct */}
      <Box p={[0, 1.7, 0.2]} s={[12, 1.4, 1.6]} color="#3a3d42" />
      <Box p={[0, -0.6, 0.2]} s={[12, 1.1, 1.6]} color="#3a3d42" />
      {/* light slatted grilles on the roof */}
      {[-1.5, 0.5, 2.5].map((gx) => (
        <React.Fragment key={gx}>
          <Box p={[gx, 0.97, 0]} s={[0.5, 0.02, 0.5]} color="#e8f2ff" emissive="#cfe4ff" emissiveIntensity={3} noShadow />
          <pointLight position={[gx, 0.8, 0.1]} intensity={1.6} distance={2.2} color="#cfe4ff" />
        </React.Fragment>
      ))}
      <group position={[x, 0.3, 0]} rotation={[0, 0, -Math.PI / 2]}>
        <Char spec={LEO} pose={{ eyes: "worried", mouth: "teeth", armL: [170 + walk(t, 1.4) * 12, 0], armR: [170 - walk(t, 1.4) * 12, 0], legSwing: walk(t, 1.4) * 0.6 }} t={t} p={[0, -0.82, 0.05]} height={1.6} />
      </group>
    </CellStage>
  );
};

// 14 "slips past the sleeping guard" — night desk, snoring guard, Leo tiptoes behind
export const S14: React.FC<ShotProps> = ({ f, dur }) => {
  const t = T(f);
  const lx = lerp(-2.4, 2.2, f / dur);
  return (
    <>
      <Stage bg="#06070a" exposure={1.15} bloom={1} bloomThreshold={0.75}>
        <CameraRig frame={f} keys={[{ f: 0, pos: [0.3, 2.1, 3.6], look: [0, 1.25, -1.2], fov: 48 }, { f: dur, pos: [-0.1, 2.0, 3.2], look: [0, 1.25, -1.2], fov: 48 }]} />
        <ambientLight intensity={0.14} color="#7f9fc0" />
        <pointLight position={[0, 2.8, -2]} intensity={4} distance={7} color="#9fb8e0" />
        <group position={[0, 0, -1.5]}>
          <Room size={[7, 3.2, 5]} wall="brushed_concrete" floor="anti_slip_concrete" wallColor="#6f767d" floorColor="#5c5f63" open={["front"]} />
        </group>
        <Model id="metal_office_desk" p={[0, 0, 0.3]} s={1} />
        <Model id="desk_lamp_arm_01" p={[-0.6, 0.79, 0.35]} s={1.2} r={0.6} />
        <Bulb p={[-0.5, 1.5, 0.45]} color="#ffc070" intensity={6} distance={5} size={0.04} glow={6} shadow />
        <Monitor p={[0.45, 1.05, 0.25]} i={3} t={t} w={0.45} />
        <P spec={PCAST.Guard2} pose={{ blink: true, mouth: "open", headTilt: 16 + Math.sin(t * 2) * 3, armL: [25, 80], armR: [25, 80] }} t={t} p={[0.05, -0.25, 0.0]} shadow={false} />
        <P spec={LEO} pose={{ eyes: "worried", mouth: "teeth", armL: [110, 60], armR: [110, 60], legSwing: walk(t, 0.7) * 0.5, lookX: 0.6 }} t={t} p={[lx, 0, -2.4]} />
      </Stage>
      <Zzz f={f} x={600} y={560} />
    </>
  );
};

// 15 "climbs the fence" — night, rain, searchlight sweep, Leo climbing the wire
export const S15: React.FC<ShotProps> = ({ f, dur }) => {
  const t = T(f);
  const y = lerp(0.1, 3.0, ramp(f, 0, dur, Easing.out(Easing.quad)));
  const sweep = -0.9 + (f / dur) * 1.2;
  return (
    <Stage bg="#070b12" exposure={1.15} bloom={1.2} bloomThreshold={0.7} fog={["#0a121c", 10, 70]}>
      <CameraRig frame={f} keys={[{ f: 0, pos: [-1.2, 0.6, 4.6], look: [0, 2.8, 0], fov: 50 }, { f: dur, pos: [-0.8, 0.9, 4.0], look: [0, 3.4, 0], fov: 50 }]} />
      <Sky id="qwantani_moonrise_puresky" intensity={0.15} bg={0} />
      <ambientLight intensity={0.08} color="#8fa8c8" />
      <directionalLight position={[-10, 20, 10]} intensity={0.6} color="#9db8e0" />
      <TexBox p={[0, -0.05, -5]} s={[60, 0.1, 40]} id="chipped_concrete" per={4} color="#55595e" />
      <Fence p={[0, 0, 0]} len={30} h={4.2} />
      <Searchlight p={[8, 9, -10]} yaw={-0.9 + sweep} pitch={-0.55} len={30} />
      <SpotAt p={[8, 9, -10]} at={[-8 + (f / dur) * 14, 0, 2]} angle={0.12} intensity={2600} distance={50} color="#fff4d8" />
      <Rain t={t} c={[0, 5, 0]} spread={[16, 12, 14]} n={1800} len={0.5} speed={20} />
      <P spec={LEO} pose={{ eyes: "fierce", mouth: "teeth", armL: [165 + walk(t, 1.6) * 10, 20], armR: [165 - walk(t, 1.6) * 10, 20], legSwing: walk(t, 1.6) * 0.5 }} t={t} p={[0.2, y, 0.08]} shadow={false} />
    </Stage>
  );
};

// 16 "and dives into the freezing sea." — jump off the rocks, splash
export const S16: React.FC<ShotProps> = ({ f, dur }) => {
  const t = T(f);
  const jump = 28, land = 72;
  const k = ramp(f, jump, land, Easing.linear);
  const jx = lerp(-2.0, 3.2, k);
  const jy = f < jump ? 7.45 : lerp(7.45, -0.7, k * k) + Math.sin(k * Math.PI) * 1.4;
  const after = Math.max(0, (f - land) / 60);
  const drops = useMemo(() => Array.from({ length: 70 }, (_, i) => [(rand(i) - 0.5) * 3.5, 3 + rand(i * 3) * 5, (rand(i * 7) - 0.5) * 3.5]), []);
  return (
    <Stage bg="#0a1420" exposure={1.15} bloom={1.2} bloomThreshold={0.8} fog={["#0e1a26", 40, 500]}>
      <CameraRig frame={f} keys={[{ f: 0, pos: [4.5, 9.2, 7.5], look: [-1.4, 6.6, 0], fov: 46 }, { f: land, pos: [7.5, 2.6, 10], look: [2.2, 1.2, 0], fov: 50 }, { f: dur, pos: [8, 2.2, 10.5], look: [2.8, 1.0, 0], fov: 50 }]} />
      <NightSea t={t + 9} f={f} flashAt={[land - 2]} amp={0.5} rain={[2, 5, 4]} />
      {/* cliff he jumps from */}
      <TexBox p={[-4.5, 2.5, -1]} s={[6, 8, 7]} id="dark_rock" per={3} color="#8a8680" rot={[0, 0.15, 0]} />
      <TexBox p={[-6.5, 4.5, -5]} s={[5, 11, 6]} id="dark_rock" per={3} color="#7a7670" rot={[0, -0.3, 0]} />
      <Fence p={[-4.6, 6.5, -3.5]} len={6} h={2.2} />
      <group position={[-90, 5, -170]} scale={0.5}>
        <Fortress p={[0, 0, 0]} t={t} />
      </group>
      <SpotAt p={[5, 12, 8]} at={[0, 3, 0]} angle={0.6} intensity={180} distance={40} color="#bcd4ff" />
      {f < land + 2 && (
        <group position={[jx, jy, 0.5]} rotation={[0, 0, f < jump ? 0 : -k * 2.6]}>
          <Char spec={LEO} pose={f < jump ? { eyes: "fierce", mouth: "teeth", armL: [150, 20], armR: [150, 20] } : { eyes: "big", mouth: "o", armL: [175, 0], armR: [175, 0] }} t={t} p={[0, -0.9, 0]} height={1.8} light={0.06} />
        </group>
      )}
      {f >= land &&
        drops.map((d, i) => (
          <mesh key={i} position={[3.2 + d[0] * after * 1.2, Math.max(-0.5, d[1] * after - 4.9 * after * after), 0.5 + d[2] * after]}>
            <sphereGeometry args={[0.07 + (i % 3) * 0.04, 8, 6]} />
            <meshStandardMaterial color="#dfeeff" emissive="#9fc8ff" emissiveIntensity={0.6} transparent opacity={Math.max(0, 1 - after * 0.9)} />
          </mesh>
        ))}
      {f >= land && (
        <mesh position={[3.2, 0.25, 0.5]} rotation={[-Math.PI / 2, 0, 0]} scale={0.6 + after * 4}>
          <ringGeometry args={[0.6, 1, 40]} />
          <meshBasicMaterial color="#e6f2ff" transparent opacity={Math.max(0, 0.8 - after * 0.8)} toneMapped={false} />
        </mesh>
      )}
    </Stage>
  );
};

// swimmer: Leo up to the chest in the water, alternating crawl strokes
const Swimmer: React.FC<{ t: number; p: V3; face?: number; pose?: Pose; h?: number; flip?: boolean }> = ({ t, p, face = 0, pose, h = 1.8, flip }) => {
  const s = Math.sin(t * 5);
  return <Char spec={LEO} pose={pose ?? { eyes: "fierce", mouth: "teeth", armL: [90 + s * 80, 20], armR: [90 - s * 80, 20], headTilt: s * 5 }} t={t} p={[p[0], p[1] - 0.95 + Math.sin(t * 2.2) * 0.06, p[2]]} height={h} face={face} light={0.08} flip={flip} />;
};

// 17 "Two kilometers of black water." — swimming in the dark, map inset with the route
export const S17: React.FC<ShotProps> = ({ f, dur }) => {
  const t = T(f);
  const x = t * 0.9;
  return (
    <>
      <Stage bg="#050a12" exposure={1.1} bloom={1.0} bloomThreshold={0.8} fog={["#08121c", 20, 400]}>
        <CameraRig frame={f} keys={[{ f: 0, pos: [x - 0.6, 0.75, 3.4], look: [x, 0.4, 0], fov: 42 }, { f: dur, pos: [x - 0.2, 0.6, 2.8], look: [x, 0.4, 0], fov: 42 }]} />
        <NightSea t={t + 20} f={f} amp={0.65} rain={[x, 4, 0]} />
        <SpotAt p={[x + 2, 6, 4]} at={[x, 0, 0]} angle={0.5} intensity={60} distance={20} color="#a9c4ff" />
        <Swimmer t={t} p={[x, 0, 0]} />
        <group position={[-180, 4, -220]} scale={0.6}>
          <Fortress p={[0, 0, 0]} t={t} />
        </group>
      </Stage>
      <MapInset f={f} at={6} progress={ramp(f, 10, dur, Easing.linear) * 0.9} />
    </>
  );
};

// beach at sunrise
const Sunrise: React.FC<{ t: number; children?: React.ReactNode }> = ({ t, children }) => {
  const sand = usePbrMat("coast_sand_01", [40, 14], "#ead2a8");
  return (
    <>
      <Far far={4000} />
      <Sky id="qwantani_sunrise_puresky" intensity={0.9} bg={0.45} rotation={2.2} />
      <directionalLight position={[-40, 12, -80]} intensity={2.6} color="#ffb877" castShadow shadow-mapSize={[2048, 2048]} shadow-camera-left={-20} shadow-camera-right={20} shadow-camera-top={20} shadow-camera-bottom={-20} shadow-camera-far={200} />
      <ambientLight intensity={0.2} color="#ffd8b8" />
      <directionalLight position={[10, 8, 30]} intensity={1.1} color="#ffd6b0" />
      <Ocean t={t + 4} look={SEA.dusk} amp={0.3} />
      <mesh position={[0, 1.37, 40]} rotation={[-Math.PI / 2 - 0.035, 0, 0]} material={sand} receiveShadow>
        <planeGeometry args={[300, 90, 1, 1]} />
      </mesh>
      {children}
    </>
  );
};

// 18 "At sunrise, he reaches the shore. Free." — walks out of the sea, arms up
export const S18: React.FC<ShotProps> = ({ f, dur }) => {
  const t = T(f);
  const free = 160;
  const k = ramp(f, 0, free - 10, Easing.out(Easing.quad));
  const z = lerp(-1.5, 3.6, k);
  const yy = 1.37 - 0.035 * (40 - z) - Math.max(0, 1.1 - z) * 0.35;
  return (
    <Stage bg="#f0b070" exposure={0.72} bloom={0.7} bloomThreshold={1} fog={["#e8b088", 120, 1600]}>
      <CameraRig frame={f} keys={[{ f: 0, pos: [3.2, 1.6, 9.5], look: [0, 1.0, 0], fov: 44 }, { f: dur, pos: [1.6, 1.4, 7.2], look: [0, 1.2, 1.5], fov: 42 }]} />
      <Sunrise t={t}>
        <P
          spec={LEO}
          pose={f > free ? { eyes: "happy", mouth: "grin", armL: [165, 10], armR: [165, 10] } : { eyes: "squint", mouth: "open", legSwing: walk(t, 0.8) * 0.7, armL: [20 + walk(t) * 20, 10], armR: [20 - walk(t) * 20, 10] }}
          t={t}
          p={[0, yy, z]}
          shadow={yy > -0.2}
        />
      </Sunrise>
    </Stage>
  );
};

// 19 "He sits down in a café, opens a newspaper" — sunny terrace by the sea
export const S19: React.FC<ShotProps> = ({ f, dur }) => {
  const t = T(f);
  const open = f > 106;
  const umb = useMemo(() => {
    const c = document.createElement("canvas");
    c.width = 256;
    c.height = 64;
    const x = c.getContext("2d")!;
    for (let i = 0; i < 8; i++) {
      x.fillStyle = i % 2 ? "#f4efe4" : "#d23b33";
      x.fillRect(i * 32, 0, 32, 64);
    }
    const tx = new THREE.CanvasTexture(c);
    tx.colorSpace = THREE.SRGBColorSpace;
    return tx;
  }, []);
  return (
    <Stage bg="#a9cbe6" exposure={0.9} bloom={0.6} bloomThreshold={1} fog={["#cde0ee", 60, 900]}>
      <Far far={3000} />
      <Sky id="kloofendal_48d_partly_cloudy_puresky" intensity={0.8} bg={1} />
      <directionalLight position={[16, 22, 10]} intensity={2.4} color="#fff0d6" castShadow shadow-mapSize={[2048, 2048]} shadow-camera-left={-10} shadow-camera-right={10} shadow-camera-top={10} shadow-camera-bottom={-10} />
      <CameraRig frame={f} keys={[{ f: 0, pos: [1.5, 2.15, 3.4], look: [0, 1.85, -0.6], fov: 44 }, { f: dur, pos: [0.8, 2.1, 2.6], look: [0, 1.9, -0.6], fov: 42 }]} />
      <Ocean t={t} look={SEA.day} amp={0.3} />
      <group position={[0, 0.8, 0]}>
        <TexBox p={[0, -0.05, -2]} s={[14, 0.1, 10]} id="brick_pavement_02" per={2} color="#d8c8b0" />
        <TexBox p={[0, 2, -6.6]} s={[14, 4.2, 0.4]} id="white_plaster_rough_01" per={3} color="#f3e3c6" />
        <Box p={[0, 3.4, -5.6]} s={[14, 0.1, 2]} rot={[0.25, 0, 0]} color="#2f6d5a" />
        <Box p={[-3, 1.2, -6.35]} s={[1.6, 2.4, 0.1]} color="#2b3a46" metal={0.3} rough={0.2} />
        <Box p={[3, 1.6, -6.35]} s={[2.4, 1.6, 0.1]} color="#2b3a46" metal={0.3} rough={0.2} />
        <Model id="outdoor_table_chair_set_01" p={[0.0, 0, -0.1]} s={1.1} r={Math.PI / 2} />
        <Model id="potted_plant_02" p={[-2.2, 0, -1.5]} s={1.8} />
        <Model id="potted_plant_02" p={[2.6, 0, -2.5]} s={1.6} />
        {/* umbrella */}
        <Cyl p={[-1.3, 1.2, -0.9]} r={0.03} h={2.4} color="#d8d2c4" />
        <mesh position={[-1.3, 2.45, -0.9]} castShadow>
          <coneGeometry args={[1.6, 0.6, 16, 1, true]} />
          <meshStandardMaterial map={umb} side={THREE.DoubleSide} roughness={0.9} />
        </mesh>
        <Box p={[0.1, 0.92, 0.1]} s={[0.12, 0.08, 0.12]} color="#f4f2ec" />
        <P spec={LEO} pose={open ? { eyes: "happy", mouth: "smile", armL: [80, 40], armR: [80, 40], propR: "paper" } : { eyes: "happy", mouth: "grin", armR: [60, 40], propR: "paper" }} t={t} p={[0, -0.15, -0.9]} shadow={false} />
        <P spec={PCAST.Waiter} pose={{ eyes: "dot", mouth: "smile", armR: [95, 70], propR: "cup", legSwing: f < 70 ? walk(t) * 0.6 : 0 }} t={t} p={[lerp(2.6, 1.1, ramp(f, 0, 70)), 0, -1.6]} face={-0.3} />
      </group>
    </Stage>
  );
};

// 20 "and sees the date." — newspaper close-up, push into the date line
export const S20: React.FC<ShotProps> = ({ f, dur }) => {
  const t = T(f);
  const paper = useNewspaper("JUNE 14");
  const ring = ramp(f, 40, 70);
  return (
    <>
      <Stage bg="#2a2220" exposure={1.0} bloom={0.5} bloomThreshold={1}>
        <CameraRig frame={f} keys={[{ f: 0, pos: [0.05, 0.2, 2.2], look: [0, 0.2, 0], fov: 40 }, { f: dur, pos: [0, 0.37, 1.25], look: [0, 0.37, 0], fov: 36 }]} />
        <ambientLight intensity={0.25} />
        <SpotAt p={[1, 1.5, 2]} at={[0, 0.2, 0]} angle={0.7} intensity={10} distance={8} color="#fff1dc" />
        <group rotation={[0, 0, 0.02 + Math.sin(t * 2) * 0.01]}>
          <Card p={[0, 0, 0]} w={0.9} h={1.2} map={paper} />
        </group>
      </Stage>
      <AbsoluteFill style={{ pointerEvents: "none" }}>
        <svg width="1080" height="1920" viewBox="0 0 1080 1920">
          <ellipse cx="540" cy="850" rx="340" ry="110" fill="none" stroke="#e3262b" strokeWidth="18" strokeLinecap="round" pathLength={100} strokeDasharray="100" strokeDashoffset={100 - ring * 100} transform="rotate(-4 540 960)" />
        </svg>
      </AbsoluteFill>
    </>
  );
};

// 21 "Tomorrow was his release day" — shocked close-up with a calendar
export const S21: React.FC<ShotProps> = ({ f, dur }) => {
  const t = T(f);
  return (
    <>
      <Shake xy={shake(f, 4, 16, 16)}>
        <Stage bg="#a9cbe6" exposure={0.9} bloom={0.6} bloomThreshold={1}>
          <Sky id="kloofendal_48d_partly_cloudy_puresky" intensity={0.8} bg={1} />
          <directionalLight position={[16, 22, 10]} intensity={2.2} color="#fff0d6" />
          <CameraRig frame={f} keys={[{ f: 0, pos: [0, 1.0, 1.6], look: [0, 1.05, 0], fov: 40 }, { f: dur, pos: [0, 1.05, 1.15], look: [0, 1.1, 0], fov: 38 }]} />
          <TexBox p={[0, 2, -3.0]} s={[14, 4.2, 0.4]} id="white_plaster_rough_01" per={3} color="#f3e3c6" />
          <P spec={LEO} pose={{ eyes: "big", mouth: "o", armL: [140, 40], armR: [140, 40], sweat: f > 60 }} t={t} p={[0, -0.25, -0.4]} shadow={false} />
        </Stage>
      </Shake>
      <Calendar f={f} at={8} circle={ramp(f, 60, 90)} />
    </>
  );
};

// 22 "and escaping is a crime. Plus five more years." — courtroom, gavel, +5 stamp
export const S22: React.FC<ShotProps> = ({ f, dur }) => {
  const t = T(f);
  const bang = 82, plus = 100;
  const g = f > bang - 8 && f < bang + 6 ? { armR: [150, 80] as [number, number] } : { armR: [110, 40] as [number, number] };
  return (
    <>
      <Shake xy={[shake(f, bang, 18, 14)[0] + shake(f, plus + 7, 30, 20)[0], shake(f, bang, 18, 14)[1] + shake(f, plus + 7, 30, 20)[1]]}>
        <Stage bg="#1a120c" exposure={1.1} bloom={0.8} bloomThreshold={0.85}>
          <CameraRig frame={f} keys={[{ f: 0, pos: [0.8, 1.6, 5.2], look: [0, 1.7, -1], fov: 46 }, { f: dur, pos: [0.2, 1.5, 4.0], look: [0, 1.6, -1], fov: 44 }]} />
          <ambientLight intensity={0.3} color="#ffd8b0" />
          <SpotAt p={[0, 4.4, -1]} at={[0, 2, -3.7]} angle={0.5} intensity={22} distance={10} color="#ffe2b8" />
          <group position={[0, 0, -1]}>
            <Room size={[9, 5, 8]} wall="rough_wood" floor="dark_wooden_planks" wallColor="#8a5a3a" floorColor="#6a4a32" open={["front"]} />
          </group>
          {/* judge's bench */}
          <TexBox p={[0, 0.8, -3.2]} s={[3.6, 1.6, 0.9]} id="rough_wood" per={1.5} color="#7a4a2a" />
          <Box p={[0, 1.62, -3.2]} s={[3.8, 0.08, 1.0]} color="#4a2a18" rough={0.5} />
          <P spec={PCAST.Judge} pose={{ eyes: "fierce", mouth: "flat", ...g, propR: "gavel", armL: [30, 50] }} t={t} p={[0, 0.1, -3.75]} h={2.7} shadow={false} />
          <Bulb p={[0, 4.2, -2]} color="#ffcf8a" intensity={10} distance={10} size={0.08} glow={7} shadow />
          <Shaft p={[0, 3.0, -2.3]} top={0.3} bottom={1.6} len={2.6} color="#ffcf8a" opacity={0.1} />
          <SpotAt p={[2, 4, 2]} at={[0, 1, 0]} angle={0.5} intensity={40} distance={12} color="#ffe6c8" />
          <P spec={LEO} pose={f > bang ? { eyes: "worried", mouth: "teeth", sweat: true, armL: [20, 20], armR: [20, 20] } : { eyes: "sly", mouth: "flat" }} t={t} p={[0.6, 0, 0.6]} face={-0.15} />
          <P spec={GUARD} pose={{ eyes: "fierce", mouth: "flat" }} t={t} p={[-0.9, 0, 0.2]} face={0.2} />
        </Stage>
      </Shake>
      <Flash f={f} at={[bang]} peak={0.35} len={8} />
      <Stamp f={f} at={plus} text="+5 YEARS" />
    </>
  );
};

// 23 "So Leo did the only logical thing." — on the beach, thinking
export const S23: React.FC<ShotProps> = ({ f, dur }) => {
  const t = T(f);
  return (
    <Stage bg="#f0b070" exposure={0.72} bloom={0.7} bloomThreshold={1} fog={["#e8b088", 120, 1600]}>
      <CameraRig frame={f} keys={[{ f: 0, pos: [-1.8, 1.4, 6.6], look: [0, 1.4, 3.6], fov: 40 }, { f: dur, pos: [0.6, 1.5, 5.6], look: [0, 1.5, 3.6], fov: 38 }]} />
      <Sunrise t={t + 6}>
        <P spec={LEO} pose={f > 80 ? { eyes: "sly", mouth: "smirk", armR: [130, 150], armL: [20, 30], headTilt: -8 } : { eyes: "side", mouth: "flat", armR: [130, 150], armL: [20, 30], lookX: -0.8 }} t={t} p={[0, 0.09, 3.6]} />
      </Sunrise>
    </Stage>
  );
};

// 24 "He swam back." — morning sea, swimming back towards the prison island
export const S24: React.FC<ShotProps> = ({ f, dur }) => {
  const t = T(f);
  const x = -t * 0.9;
  return (
    <Stage bg="#a9cbe6" exposure={0.9} bloom={0.7} bloomThreshold={1} fog={["#cfe0ea", 200, 2200]}>
      <Far />
      <Sky id="kloofendal_48d_partly_cloudy_puresky" intensity={0.9} bg={1} />
      <directionalLight position={[30, 40, 20]} intensity={2.4} color="#fff0d6" castShadow />
      <CameraRig frame={f} keys={[{ f: 0, pos: [x + 0.4, 0.8, 3.0], look: [x - 0.3, 0.5, 0], fov: 42 }, { f: dur, pos: [x + 2.5, 2.2, 7.5], look: [x - 6, 2.0, -20], fov: 46 }]} />
      <Ocean t={t} look={SEA.day} amp={0.5} />
      <Swimmer t={t} p={[x, 0, 0]} flip pose={{ eyes: "happy", mouth: "grin", armL: [90 + Math.sin(t * 5) * 80, 20], armR: [90 - Math.sin(t * 5) * 80, 20] }} />
      <group position={[-140, 0, -170]}>
        <RockIsle p={[0, -2, 0]} s={1.6} />
        <group position={[0, 9.6, 0]} scale={0.72}>
          <Fortress p={[0, 0, 0]} t={t} lit={0} />
        </group>
      </group>
    </Stage>
  );
};

export const SHOTS = [S01, S02, S03, S04, S05, S06, S07, S08, S09, S10, S11, S12, S13, S14, S15, S16, S17, S18, S19, S20, S21, S22, S23, S24];
