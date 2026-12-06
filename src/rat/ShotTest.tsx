import React from "react";
import { useCurrentFrame } from "remotion";
import * as Shots from "./shots";

export const ShotTest: React.FC<{ shot: string; dur: number }> = ({ shot, dur }) => {
  const f = useCurrentFrame();
  const C = (Shots as Record<string, React.FC<{ f: number; dur: number }>>)[shot];
  return <C f={f} dur={dur} />;
};
