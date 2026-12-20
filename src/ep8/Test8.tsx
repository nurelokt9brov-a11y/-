// Ep8 test frame: realistic 3D plate behind, big 2D character doing an action (remarks 44–46 + comparison with their 20 videos).
import React from "react";
import { AbsoluteFill, Img, staticFile, useCurrentFrame, interpolate, Easing } from "remotion";
import { Char, LUSTIG, SuitcaseProp } from "../ep7/Draw2D";

export const Ep8Test: React.FC = () => {
  const f = useCurrentFrame(); const t = f / 60;
  const io = Easing.inOut(Easing.sin);
  const z = interpolate(t, [0, 2], [1.0, 1.06], { easing: io, extrapolateRight: "clamp" });
  const cy = interpolate(t, [0, 2], [0, -30], { easing: io, extrapolateRight: "clamp" });
  const ph = t * 7;
  return (
    <AbsoluteFill style={{ background: "#000", overflow: "hidden" }}>
      <Img src={staticFile("ep8/plates/p0.png")} style={{ position: "absolute", width: 1080, height: 1920, transform: `translateY(${cy}px) scale(${z})` }} />
      <svg width={1080} height={1920} viewBox="0 0 1080 1920" style={{ position: "absolute", transform: `translateY(${cy * 1.6}px) scale(${z * 1.02})`, filter: "sepia(0.18) saturate(1.05) brightness(0.97) drop-shadow(12px 0 18px rgba(60,30,10,0.35))" }}>
        <Char lk={LUSTIG} emo="happy" vol arms="down" x={660} y={2200} s={1.7} walk={ph} lean={-3} blink={(f % 150) < 6} prop={<g transform="translate(0,-10) scale(1.2)"><SuitcaseProp /></g>} />
      </svg>
    </AbsoluteFill>
  );
};
