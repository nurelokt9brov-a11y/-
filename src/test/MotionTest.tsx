import React from "react";
import { AbsoluteFill } from "remotion";
import { HeroAcademy, Ryder, Coach, Fish, StudentA, Sprinter } from "../characters/cast";

export const MotionTest: React.FC = () => (
  <AbsoluteFill style={{ background: "#cfe8f3" }}>
    <svg width={1920} height={1080} viewBox="0 0 1920 1080">
      <g transform="translate(200 900) scale(0.9)"><HeroAcademy walk={1} expression="sad" /></g>
      <g transform="translate(500 900) scale(0.9)"><Ryder talk armPose="point" /></g>
      <g transform="translate(820 900) scale(0.9)"><Coach expression="laugh" /></g>
      <g transform="translate(1100 900) scale(0.8)"><Fish armPose="spread" /></g>
      <g transform="translate(1400 900) scale(0.9)"><StudentA armPose="phone" /></g>
      <g transform="translate(1500 500) rotate(90) scale(0.7)"><Sprinter armPose="swim" kick goggles="new" gogglesOnEyes /></g>
      <g transform="translate(1750 900) scale(0.9)"><Fish armPose="throw" t0={0} /></g>
    </svg>
  </AbsoluteFill>
);
