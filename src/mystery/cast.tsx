import React, { useEffect, useRef, useState } from "react";
import { AbsoluteFill, continueRender, delayRender, staticFile } from "remotion";
import { drawChar, type CharSpec, type Pose } from "../rat/characters";

// Cast for "10 Most Mysterious Disappearances in History".
export const CAST: Record<string, CharSpec> = {
  Colonist: { outfit: "#4a3a2c", hat: "capotain", hatColor: "#24201c", hair: "#5a3b22", beard: "#5a3b22", scarf: "#efe8d6" },
  Captain: { outfit: "#1f2a44", hat: "captain", hatColor: "#1f2a44", hair: "#2b2018", beard: "#3a2a1c", buttons: true },
  ArcticOfficer: { outfit: "#2c3a52", hat: "furhood", hatColor: "#2c3a52", beard: "#7a5a3a", buttons: true },
  Keeper: { outfit: "#e3b82e", hat: "souwester", hatColor: "#e3b82e", beard: "#bdb6aa", buttons: true },
  Passenger: { outfit: "#3b3e46", hat: "bowler", hatColor: "#1c1c20", hair: "#3a2a1c", mustache: true, tie: true, buttons: true },
  NavySailor: { outfit: "#1d2a4d", hat: "dixie", hatColor: "#f5f5f2", hair: "#6b4a2a", scarf: "#111318" },
  Explorer: { outfit: "#b89c6c", outfit2: "#6b5136", hat: "fedora", hatColor: "#7a5e3e", hair: "#8a6a4a", mustache: true, buttons: true },
  Aviatrix: { outfit: "#6b4128", hat: "aviator", hatColor: "#7a4d2e", goggles: true, scarf: "#f4f1ea", buttons: true },
  NavyPilot: { outfit: "#7d6c48", hat: "aviator", hatColor: "#4b3a28", goggles: true, outfit2: "#4a3e28" },
  AirlinePilot: { outfit: "#f3f2ee", hat: "captain", hatColor: "#1a2236", braid: true, hair: "#2b2018", tie: true },
};

const ROLES: [string, string, string, Pose][] = [
  ["Colonist", "Roanoke · 1590", "#1", { armR: [40, 30], eyes: "side", mouth: "o" }],
  ["Captain", "Mary Celeste · 1872", "#2", { armR: [150, 40], propR: "spyglass", eyes: "squint", mouth: "flat" }],
  ["ArcticOfficer", "Franklin · 1845", "#3", { armR: [60, 30], propR: "lantern", eyes: "dot", mouth: "frown" }],
  ["Keeper", "Flannan Isles · 1900", "#4", { armR: [55, 35], propR: "lantern", eyes: "shock", mouth: "o" }],
  ["Passenger", "SS Waratah · 1909", "#5", { armL: [20, 20], armR: [25, 60], eyes: "dot", mouth: "smile" }],
  ["NavySailor", "USS Cyclops · 1918", "#6", { armR: [125, 45], eyes: "dot", mouth: "grin" }],
  ["Explorer", "Percy Fawcett · 1925", "#7", { armR: [70, 50], propR: "map", eyes: "dot", mouth: "smile" }],
  ["Aviatrix", "Amelia Earhart · 1937", "#8", { armR: [120, 50], eyes: "happy", mouth: "grin" }],
  ["NavyPilot", "Flight 19 · 1945", "#9", { armR: [40, 120], eyes: "side", mouth: "flat" }],
  ["AirlinePilot", "MH370 · 2014", "#10", { armR: [30, 25], eyes: "dot", mouth: "smile" }],
];

const font = "MontserratLocal, sans-serif";

const Figure: React.FC<{ spec: CharSpec; pose: Pose }> = ({ spec, pose }) => {
  const ref = useRef<HTMLCanvasElement>(null);
  useEffect(() => {
    const c = ref.current!.getContext("2d")!;
    drawChar(c, spec, pose, 0.4);
  }, [spec, pose]);
  return <canvas ref={ref} width={512} height={1024} style={{ width: 300, height: 600 }} />;
};

export const MysteryCast: React.FC = () => {
  const [h] = useState(() => delayRender("font"));
  useEffect(() => {
    const face = new FontFace("MontserratLocal", `url(${staticFile("fonts/Montserrat-latin.woff2")}) format("woff2")`, { weight: "100 900" });
    face.load().then((f) => {
      document.fonts.add(f);
      continueRender(h);
    });
  }, [h]);
  return (
    <AbsoluteFill style={{ background: "radial-gradient(ellipse at 50% 35%, #2a4a5c 0%, #10202c 55%, #070d14 100%)", fontFamily: font }}>
      <div style={{ textAlign: "center", color: "#e8f4f8", fontWeight: 900, fontSize: 72, marginTop: 40, letterSpacing: 2 }}>
        10 MYSTERIOUS DISAPPEARANCES
      </div>
      <div style={{ textAlign: "center", color: "#8fc4d6", fontWeight: 700, fontSize: 34, marginTop: 4 }}>THE CAST</div>
      <div style={{ display: "grid", gridTemplateColumns: "repeat(5, 1fr)", rowGap: 10, padding: "10px 40px 0" }}>
        {ROLES.map(([k, label, n, pose]) => (
          <div key={k} style={{ display: "flex", flexDirection: "column", alignItems: "center" }}>
            <div style={{ position: "relative" }}>
              <div style={{ position: "absolute", left: "50%", bottom: 14, width: 200, height: 30, marginLeft: -100, borderRadius: "50%", background: "rgba(0,0,0,0.45)", filter: "blur(6px)" }} />
              <Figure spec={CAST[k]} pose={pose} />
            </div>
            <div style={{ color: "#f2c94c", fontWeight: 900, fontSize: 34, marginTop: -6 }}>{n}</div>
            <div style={{ color: "#e8f4f8", fontWeight: 800, fontSize: 28 }}>{label}</div>
          </div>
        ))}
      </div>
    </AbsoluteFill>
  );
};
