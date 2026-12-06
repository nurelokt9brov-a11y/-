import React from "react";
import { Stage } from "../rat/Stage";
import { CameraRig } from "../rat/kit";
import { Toon, type Look } from "./toon";
import { TOM } from "./test";

const MOM: Look = { shirt: "#6f7f52", apron: "#e8dcc0", hat: "coif", hatColor: "#b5583e", hair: "#5a3a22", pants: "#4a3c2e", shirt2: "#4a3220", collar: "#efe6d2" };
const DAD: Look = { shirt: "#8a7a5a", vest: "#4e5a3a", shirt2: "#3a2a1c", pants: "#4a3c2e", hair: "#4a3020", beard: "#4a3020", hat: "felt", hatColor: "#5a4630", collar: "#c9b99a", buttons: true };
const SIS: Look = { shirt: "#c9a46a", apron: "#efe6d2", hair: "#7a4a26", hairStyle: "long", shirt2: "#7a4a26", collar: "#efe6d2" };
const BARBER: Look = { shirt: "#e8e0d0", apron: "#ffffff", hair: "#2a2020", mustache: "#2a2020", hat: "felt", hatColor: "#2f3a4a", pants: "#2f2a28", shirt2: "#2a2020" };

const L = (x: number) => [x, 0, 0] as [number, number, number];

export const MedCast: React.FC = () => (
  <Stage bg="#f3e6cf" exposure={1} bloom={0.2} bloomThreshold={0.98}>
    <directionalLight position={[-4, 8, 9]} intensity={2.3} color="#fff4e6" castShadow shadow-mapSize={[2048, 2048]} shadow-camera-left={-6} shadow-camera-right={6} shadow-camera-top={6} shadow-camera-bottom={-6} />
    <ambientLight intensity={0.85} color="#fff0de" />
    <hemisphereLight args={["#ffffff", "#e0c8a0", 0.4]} />
    <CameraRig frame={0} keys={[{ f: 0, pos: [0, 1.05, 6.2], look: [0, 1.0, 0], fov: 27 }]} />
    <mesh rotation={[-Math.PI / 2, 0, 0]} receiveShadow>
      <planeGeometry args={[40, 40]} />
      <shadowMaterial opacity={0.18} />
    </mesh>
    <Toon look={SIS} s={0.75} face={{ eyes: "big", brows: "up", mouth: "grin" }} rig={{ armL: [0, 12, 10], armR: [40, 70, 60], headTilt: 6 }} t={0} p={L(-1.85)} rot={0.25} />
    <Toon look={MOM} face={{ eyes: "open", brows: "calm", mouth: "smile" }} rig={{ armL: [20, 10, 90], armR: [20, 10, 90], headTilt: -4 }} t={0} p={L(-1.05)} rot={0.15} />
    <Toon look={TOM} s={1.08} face={{ eyes: "sly", brows: "calm", mouth: "smile" }} rig={{ armL: [10, 10, 20], armR: [-10, 150, 30], headTilt: 4 }} t={0} p={[0, 0, 0.3]} />
    <Toon look={DAD} s={1.08} face={{ eyes: "open", brows: "angry", mouth: "flat" }} rig={{ armL: [30, 25, 110], armR: [30, 25, 110] }} t={0} p={L(1.05)} rot={-0.15} />
    <Toon look={BARBER} face={{ eyes: "sly", brows: "up", mouth: "teeth" }} rig={{ armL: [0, 12, 10], armR: [50, 20, 80] }} t={0} p={L(1.95)} rot={-0.3} />
  </Stage>
);
