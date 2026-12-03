import React from "react";
import { Composition } from "remotion";
import { StickWorldShort } from "./StickWorldShort";

export const RemotionRoot: React.FC = () => (
  <Composition
    id="StickWorldShort"
    component={StickWorldShort}
    durationInFrames={180}
    fps={30}
    width={1080}
    height={1920}
  />
);
