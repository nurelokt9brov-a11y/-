import React from "react";
import { Composition } from "remotion";
import { StickWorldShort } from "./StickWorldShort";
import { StickWorldWave, WAVE_DURATION, WAVE_FPS } from "./StickWorldWave";

export const RemotionRoot: React.FC = () => (
  <>
    <Composition
      id="StickWorldShort"
      component={StickWorldShort}
      durationInFrames={180}
      fps={30}
      width={1080}
      height={1920}
    />
    <Composition
      id="StickWorldWave"
      component={StickWorldWave}
      durationInFrames={WAVE_DURATION}
      fps={WAVE_FPS}
      width={1080}
      height={1920}
    />
  </>
);
