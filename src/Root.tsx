import React from "react";
import { Composition } from "remotion";
import { StickWorldShort } from "./StickWorldShort";
import { StickWorldWave, WAVE_DURATION, WAVE_FPS } from "./StickWorldWave";
import { GLTest } from "./rat/GLTest";
import { ShotTest } from "./rat/ShotTest";
import { GhostVideo, GHOST_DURATION } from "./ghost/GhostVideo";
import { RatVideo, RAT_DURATION } from "./rat/RatVideo";
import { PyramidVideo, PYR_DURATION } from "./pyramid/PyramidVideo";
import { MysteryCast } from "./mystery/cast";
import { MysteryVideo, MYS_DURATION } from "./mystery/MysteryVideo";
import { PrisonCast } from "./prison/cast";
import { MedTest, MedCompare } from "./medieval/test";
import { MedCast } from "./medieval/castsheet";
import { MedEmotions } from "./medieval/emotions";
import { MedVideo, MED_DURATION } from "./medieval/MedVideo";
import { PrisonVideo, PR_DURATION } from "./prison/PrisonVideo";
import { StoryHeroTest } from "./story/test";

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
    <Composition id="RatEffect" component={RatVideo} durationInFrames={RAT_DURATION} fps={30} width={1080} height={1920} />
    <Composition id="ShotTest" component={ShotTest} durationInFrames={300} fps={30} width={1080} height={1920} defaultProps={{ shot: "S01", dur: 156 }} />
    <Composition id="GhostArmy" component={GhostVideo} durationInFrames={GHOST_DURATION} fps={30} width={1080} height={1920} />
    <Composition id="Pyramids" component={PyramidVideo} durationInFrames={PYR_DURATION} fps={30} width={1080} height={1920} />
    <Composition id="Mysteries" component={MysteryVideo} durationInFrames={MYS_DURATION} fps={30} width={1080} height={1920} />
    <Composition id="MysteryCast" component={MysteryCast} durationInFrames={1} fps={30} width={1920} height={1600} />
    <Composition id="Prison" component={PrisonVideo} durationInFrames={PR_DURATION} fps={60} width={1080} height={1920} />
    <Composition id="Medieval" component={MedVideo} durationInFrames={MED_DURATION} fps={60} width={1080} height={1920} />
    <Composition id="MedEmotions" component={MedEmotions} durationInFrames={10} fps={60} width={768} height={864} />
    <Composition id="MedCast" component={MedCast} durationInFrames={1} fps={60} width={1920} height={1080} />
    <Composition id="MedCompare" component={MedCompare} durationInFrames={1} fps={60} width={1080} height={1920} />
    <Composition id="MedTest" component={MedTest} durationInFrames={180} fps={60} width={1080} height={1920} />
    <Composition id="PrisonCast" component={PrisonCast} durationInFrames={1} fps={30} width={1920} height={1600} />
    <Composition id="StoryHeroTest" component={StoryHeroTest} durationInFrames={30} fps={30} width={1080} height={1920} defaultProps={{ shot: "portrait" }} />
    <Composition id="GLTest" component={GLTest} durationInFrames={30} fps={30} width={1080} height={1920} />
  </>
);
