import React, { useEffect, useRef, useState } from "react";
import { AbsoluteFill, continueRender, delayRender, staticFile } from "remotion";
import { drawChar, type CharSpec, type Pose } from "../rat/characters";

// Cast for "What Happens If You Escape the World's Most Secure Prison?" (new big-head style).
export const PCAST: Record<string, CharSpec> = {
  Leo: { outfit: "#ef7a1f", hair: "#5b3a22", patch: "4127", headScale: 1.32 },
  Guard: { outfit: "#1f2b45", hat: "captain", hatColor: "#18213a", hair: "#2b2018", buttons: true, tie: true, headScale: 1.28 },
  Guard2: { outfit: "#1f2b45", hat: "captain", hatColor: "#18213a", hair: "#7a5a3a", mustache: true, buttons: true, tie: true, headScale: 1.28 },
  Judge: { outfit: "#16161c", hair: "#e4e1da", mustache: true, tie: true, headScale: 1.3 },
  Waiter: { outfit: "#f4f2ec", apron: "#2b2b30", hair: "#1e1a16", mustache: true, tie: true, headScale: 1.28 },
};

export const LEO_FACES: [string, Pose][] = [
  ["sly", { eyes: "sly", mouth: "smirk", armR: [30, 40] }],
  ["shock", { eyes: "big", mouth: "o", armL: [140, 30], armR: [140, 30] }],
  ["worried", { eyes: "worried", mouth: "teeth", sweat: true }],
  ["fierce", { eyes: "fierce", mouth: "teeth", armR: [70, 90] }],
  ["happy", { eyes: "happy", mouth: "grin", armL: [160, 10], armR: [160, 10] }],
];

const ROLES: [string, string, Pose][] = [
  ["Guard", "Guard", { eyes: "fierce", mouth: "flat", armR: [20, 60] }],
  ["Guard2", "Night guard", { blink: true, mouth: "open", headTilt: 14 }],
  ["Judge", "Judge", { eyes: "sly", mouth: "flat", armR: [110, 40] }],
  ["Waiter", "Waiter", { eyes: "dot", mouth: "smile", armR: [100, 70] }],
];

const font = "MontserratLocal, sans-serif";

const Figure: React.FC<{ spec: CharSpec; pose: Pose; w?: number }> = ({ spec, pose, w = 300 }) => {
  const ref = useRef<HTMLCanvasElement>(null);
  useEffect(() => {
    drawChar(ref.current!.getContext("2d")!, spec, pose, 0.4);
  }, [spec, pose]);
  return <canvas ref={ref} width={512} height={1024} style={{ width: w, height: w * 2 }} />;
};

const Cell: React.FC<{ spec: CharSpec; pose: Pose; label: string; w?: number }> = ({ spec, pose, label, w }) => (
  <div style={{ display: "flex", flexDirection: "column", alignItems: "center" }}>
    <div style={{ position: "relative" }}>
      <div style={{ position: "absolute", left: "50%", bottom: 14, width: 200, height: 30, marginLeft: -100, borderRadius: "50%", background: "rgba(0,0,0,0.45)", filter: "blur(6px)" }} />
      <Figure spec={spec} pose={pose} w={w} />
    </div>
    <div style={{ color: "#f4e6c8", fontWeight: 800, fontSize: 30, marginTop: -4 }}>{label}</div>
  </div>
);

export const PrisonCast: React.FC = () => {
  const [h] = useState(() => delayRender("font"));
  useEffect(() => {
    const face = new FontFace("MontserratLocal", `url(${staticFile("fonts/Montserrat-latin.woff2")}) format("woff2")`, { weight: "100 900" });
    face.load().then((f) => {
      document.fonts.add(f);
      continueRender(h);
    });
  }, [h]);
  return (
    <AbsoluteFill style={{ background: "radial-gradient(ellipse at 50% 30%, #6b4a2e 0%, #2a1c14 55%, #0e0907 100%)", fontFamily: font }}>
      <div style={{ textAlign: "center", color: "#fff1d6", fontWeight: 900, fontSize: 66, marginTop: 36 }}>THE PRISON ESCAPE · CAST</div>
      <div style={{ textAlign: "center", color: "#f0a050", fontWeight: 800, fontSize: 34 }}>LEO · INMATE 4127</div>
      <div style={{ display: "flex", justifyContent: "space-around", padding: "0 30px" }}>
        {LEO_FACES.map(([k, pose]) => (
          <Cell key={k} spec={PCAST.Leo} pose={pose} label={k} w={330} />
        ))}
      </div>
      <div style={{ display: "flex", justifyContent: "space-around", padding: "10px 160px 0" }}>
        {ROLES.map(([k, label, pose]) => (
          <Cell key={k} spec={PCAST[k]} pose={pose} label={label} w={300} />
        ))}
      </div>
    </AbsoluteFill>
  );
};
