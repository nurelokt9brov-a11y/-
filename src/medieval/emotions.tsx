import React from "react";
import { AbsoluteFill, useCurrentFrame } from "remotion";
import { Stage } from "../rat/Stage";
import { CameraRig } from "../rat/kit";
import { Toon, type Face, type Rig } from "./toon";
import { TOM } from "./test";
import { font, OUT } from "../prison/overlays";

const E: { name: string; face: Face; rig: Rig }[] = [
  { name: "РАДОСТЬ", face: { eyes: "happy", brows: "up", mouth: "laugh" }, rig: { armL: [30, 30, 100], armR: [30, 30, 100], headNod: -10 } },
  { name: "ГРУСТЬ", face: { eyes: "open", brows: "sad", mouth: "frown", tears: true, look: [0, 0.6] }, rig: { headNod: 14, headTilt: 8 } },
  { name: "ЗЛОСТЬ", face: { eyes: "open", brows: "angry", mouth: "teeth" }, rig: { armL: [20, 20, 120], armR: [20, 20, 120], lean: 6 } },
  { name: "УДИВЛЕНИЕ", face: { eyes: "wide", brows: "up", mouth: "o" }, rig: { headNod: -6 } },
  { name: "СТРАХ", face: { eyes: "wide", brows: "sad", mouth: "teeth", sweat: true }, rig: { armL: [40, 30, 130], armR: [40, 30, 130], lean: -6 } },
  { name: "СОНЛИВОСТЬ", face: { eyes: "closed", brows: "calm", mouth: "flat" }, rig: { headTilt: 14, headNod: 8 } },
  { name: "ОТВРАЩЕНИЕ", face: { eyes: "squint", brows: "angry", mouth: "frown" }, rig: { headTurn: -18, lean: -6 } },
  { name: "ХИТРОСТЬ", face: { eyes: "sly", brows: "up", mouth: "smile", look: [0.6, 0] }, rig: { headTilt: 6 } },
  { name: "БОЛЬ", face: { eyes: "closed", brows: "sad", mouth: "teeth", tears: true, sweat: true }, rig: { headTilt: -8 } },
  { name: "ВОСТОРГ", face: { eyes: "big", brows: "up", mouth: "grin" }, rig: { armL: [10, 150, 20], armR: [10, 150, 20] } },
];

// one emotion per frame (frame i = emotion i), tiled into a sheet afterwards
export const MedEmotions: React.FC = () => {
  const i = Math.min(E.length - 1, useCurrentFrame());
  const e = E[i];
  return (
    <AbsoluteFill style={{ background: "#f3e6cf" }}>
      <Stage bg="#f3e6cf" exposure={1} bloom={0.15} bloomThreshold={0.98}>
        <directionalLight position={[-4, 8, 9]} intensity={2.3} color="#fff4e6" />
        <ambientLight intensity={0.85} color="#fff0de" />
        <hemisphereLight args={["#ffffff", "#e0c8a0", 0.4]} />
        <CameraRig frame={0} keys={[{ f: 0, pos: [0, 1.35, 5], look: [0, 1.3, 0], fov: 17 }]} />
        <Toon look={TOM} face={e.face} rig={e.rig} t={0.3} p={[0, 0, 0]} shadow={false} />
      </Stage>
      <div style={{ position: "absolute", bottom: 40, width: "100%", textAlign: "center", fontFamily: font, fontWeight: 900, fontSize: 64, color: "#fff", textShadow: OUT(6) }}>{e.name}</div>
    </AbsoluteFill>
  );
};
