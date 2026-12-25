import React from "react";
import { Composition } from "remotion";
import { StickWorldShort } from "./StickWorldShort";
import { Part1, PART1_FRAMES } from "./episode/Part1";
import { MotionTest } from "./test/MotionTest";
import { Part2, PART2_FRAMES } from "./episode/Part2";
import { Part3, PART3_FRAMES } from "./episode/Part3";
import { Part4, PART4_FRAMES } from "./episode/Part4";
import { Part5, PART5_FRAMES } from "./episode/Part5";
import { Part6, PART6_FRAMES } from "./episode/Part6";
import { Part7, PART7_FRAMES } from "./episode/Part7";
import { Part8, PART8_FRAMES } from "./episode/Part8";
import { Part9, PART9_FRAMES } from "./episode/Part9";
import { Thumbnail } from "./Thumbnail";
import { Thumbnail2 } from "./Thumbnail2";
import { Thumbnail3 } from "./Thumbnail3";
import { Thumbnail4 } from "./Thumbnail4";
import { Thumbnail5 } from "./Thumbnail5";
import { Ep2Part1, EP2_PART1_FRAMES } from "./ep2/Part1";
import { Ep2Part2, EP2_PART2_FRAMES } from "./ep2/Part2";
import { Ep2Part3, EP2_PART3_FRAMES } from "./ep2/Part3";
import { Ep2Part4, EP2_PART4_FRAMES } from "./ep2/Part4";
import { Ep2Part5, EP2_PART5_FRAMES } from "./ep2/Part5";
import { Ep2Part6, EP2_PART6_FRAMES } from "./ep2/Part6";
import { Ep2Part7, EP2_PART7_FRAMES } from "./ep2/Part7";
import { Ep3Teaser } from "./ep3/Teaser";
import { Ep3Test3D } from "./ep3/three/TestScene";
import { Ep3Scene2 } from "./ep3/three/Scene2";
import { Ep3Turn } from "./ep3/three/Turn";
import { Ep3Part1, P1_FRAMES, Ep3Thumb } from "./ep3/Part1";
import { Ep3Thumb2 } from "./ep3/Thumb";
import { Ep4Demo, DEMO_FRAMES } from "./ep4/Demo";
import { KingTest, KINGTEST_FRAMES } from "./ep5/KingTest";
import { ServantTest, SERVANTTEST_FRAMES } from "./ep5/ServantTest";
import { Ep5Short, SHORT_FRAMES } from "./ep5/Short";
import { StickTest } from "./ep5/StickTest";
import { Ep7Test, EP7_TEST_FRAMES } from "./ep7/Test";
import { Ep7Full, EP7_FULL_FRAMES, FPS7 } from "./ep7/Full";
import { Ep7Drawn, EP7_2D_FRAMES, FPS2D } from "./ep7/Draw2D";
import { Ep8Plates, EP8_PLATES } from "./ep8/Plates";
import { Ep8Test } from "./ep8/Test8";
import { Ep8Drawn, EP8_FRAMES, FPS8 } from "./ep8/Draw8";
import { Ep9Test, EP9_TEST_FRAMES, FPS9 } from "./ep9/Test9";
import { Ep9, EP9_FRAMES } from "./ep9/Ep9";
import { Ep10, EP10_FRAMES } from "./ep10/Ep10";
import { Ep11, EP11_FRAMES } from "./ep11/Ep11";
import { Ep12, EP12_FRAMES } from "./ep12/Ep12";
import { Ep13, EP13_FRAMES } from "./ep13/Ep13";
import { Ep14, EP14_FRAMES } from "./ep14/Ep14";
import { Ep3Cast, Ep3Mira } from "./ep3/three/Cast";
import { Ep3Part2, P2_FRAMES } from "./ep3/Part2";
import { Ep3Part3, P3_FRAMES } from "./ep3/Part3";
import { Ep3Part4, P4_FRAMES } from "./ep3/Part4";
import { Ep3Part5, P5_FRAMES } from "./ep3/Part5";
import { Ep3Part6, P6_FRAMES } from "./ep3/Part6";
import { Ep3Part7, P7_FRAMES } from "./ep3/Part7";
import {
  AllCharactersLineup, ExtrasSheet, HeroExpressionsSheet, HeroOutfitsSheet, MainCastSheet, SupportingSheet,
} from "./characters/CharacterSheets";

const sheets = [
  ["CastMain", MainCastSheet],
  ["CastSupporting", SupportingSheet],
  ["HeroOutfits", HeroOutfitsSheet],
  ["HeroExpressions", HeroExpressionsSheet],
  ["CastExtras", ExtrasSheet],
  ["CastLineup", AllCharactersLineup],
] as const;

export const RemotionRoot: React.FC = () => (
  <>
  {sheets.map(([id, C]) => (
    <Composition key={id} id={id} component={C} durationInFrames={1} fps={30} width={1920} height={1080} />
  ))}
  <Composition id="MotionTest" component={MotionTest} durationInFrames={60} fps={30} width={1920} height={1080} />
  <Composition id="Part2" component={Part2} durationInFrames={PART2_FRAMES} fps={30} width={1920} height={1080} />
  <Composition id="Part3" component={Part3} durationInFrames={PART3_FRAMES} fps={30} width={1920} height={1080} />
  <Composition id="Part4" component={Part4} durationInFrames={PART4_FRAMES} fps={30} width={1920} height={1080} />
  <Composition id="Part5" component={Part5} durationInFrames={PART5_FRAMES} fps={30} width={1920} height={1080} />
  <Composition id="Part6" component={Part6} durationInFrames={PART6_FRAMES} fps={30} width={1920} height={1080} />
  <Composition id="Part7" component={Part7} durationInFrames={PART7_FRAMES} fps={30} width={1920} height={1080} />
  <Composition id="Part8" component={Part8} durationInFrames={PART8_FRAMES} fps={30} width={1920} height={1080} />
  <Composition id="Ep2Part1" component={Ep2Part1} durationInFrames={EP2_PART1_FRAMES} fps={30} width={1920} height={1080} />
  <Composition id="Ep2Part2" component={Ep2Part2} durationInFrames={EP2_PART2_FRAMES} fps={30} width={1920} height={1080} />
  <Composition id="Ep2Part3" component={Ep2Part3} durationInFrames={EP2_PART3_FRAMES} fps={30} width={1920} height={1080} />
  <Composition id="Ep2Part4" component={Ep2Part4} durationInFrames={EP2_PART4_FRAMES} fps={30} width={1920} height={1080} />
  <Composition id="Ep2Part5" component={Ep2Part5} durationInFrames={EP2_PART5_FRAMES} fps={30} width={1920} height={1080} />
  <Composition id="Ep2Part6" component={Ep2Part6} durationInFrames={EP2_PART6_FRAMES} fps={30} width={1920} height={1080} />
  <Composition id="Ep2Part7" component={Ep2Part7} durationInFrames={EP2_PART7_FRAMES} fps={30} width={1920} height={1080} />
  <Composition id="Ep3Teaser" component={Ep3Teaser} durationInFrames={120} fps={30} width={1920} height={1080} />
  <Composition id="Ep3Test3D" component={Ep3Test3D} durationInFrames={120} fps={30} width={1920} height={1080} />
  <Composition id="Ep3Scene2" component={Ep3Scene2} durationInFrames={150} fps={30} width={1920} height={1080} />
  <Composition id="Ep3Turn" component={Ep3Turn} durationInFrames={10} fps={30} width={1080} height={1080} />
  <Composition id="Ep3Part1" component={Ep3Part1} durationInFrames={P1_FRAMES} fps={30} width={1920} height={1080} />
  <Composition id="Ep3Thumb" component={Ep3Thumb} durationInFrames={1} fps={30} width={1920} height={1080} />
  <Composition id="Ep3Thumb2" component={Ep3Thumb2} durationInFrames={1} fps={30} width={1920} height={1080} />
  <Composition id="Ep4Demo" component={Ep4Demo} durationInFrames={DEMO_FRAMES} fps={30} width={1920} height={1080} />
  <Composition id="Ep3Part2" component={Ep3Part2} durationInFrames={P2_FRAMES} fps={30} width={1920} height={1080} />
  <Composition id="Ep3Part3" component={Ep3Part3} durationInFrames={P3_FRAMES} fps={30} width={1920} height={1080} />
  <Composition id="Ep3Part4" component={Ep3Part4} durationInFrames={P4_FRAMES} fps={30} width={1920} height={1080} />
  <Composition id="Ep3Part5" component={Ep3Part5} durationInFrames={P5_FRAMES} fps={30} width={1920} height={1080} />
  <Composition id="Ep3Part6" component={Ep3Part6} durationInFrames={P6_FRAMES} fps={30} width={1920} height={1080} />
  <Composition id="Ep3Part7" component={Ep3Part7} durationInFrames={P7_FRAMES} fps={30} width={1920} height={1080} />
  <Composition id="Ep3Cast" component={Ep3Cast} durationInFrames={1} fps={30} width={1920} height={1080} />
  <Composition id="Ep3Mira" component={Ep3Mira} durationInFrames={1} fps={30} width={1920} height={1080} />
  <Composition id="Thumbnail5" component={Thumbnail5} durationInFrames={1} fps={30} width={1920} height={1080} />
  <Composition id="Thumbnail4" component={Thumbnail4} durationInFrames={1} fps={30} width={1920} height={1080} />
  <Composition id="Thumbnail3" component={Thumbnail3} durationInFrames={1} fps={30} width={1920} height={1080} />
  <Composition id="Thumbnail2" component={Thumbnail2} durationInFrames={30} fps={30} width={1920} height={1080} />
  <Composition id="Thumbnail" component={Thumbnail} durationInFrames={1} fps={30} width={1920} height={1080} />
  <Composition id="Part9" component={Part9} durationInFrames={PART9_FRAMES} fps={30} width={1920} height={1080} />
  <Composition id="Part1" component={Part1} durationInFrames={PART1_FRAMES} fps={30} width={1920} height={1080} />
  <Composition
    id="StickWorldShort"
    component={StickWorldShort}
    durationInFrames={180}
    fps={30}
    width={1080}
    height={1920}
  />
    <Composition id="KingTest" component={KingTest} durationInFrames={KINGTEST_FRAMES} fps={30} width={1080} height={1920} />
    <Composition id="ServantTest" component={ServantTest} durationInFrames={SERVANTTEST_FRAMES} fps={30} width={1080} height={1920} />
    <Composition id="Ep5Short" component={Ep5Short} durationInFrames={SHORT_FRAMES} fps={30} width={1080} height={1920} />
    <Composition id="StickTest" component={StickTest} durationInFrames={30} fps={30} width={1080} height={1920} />
    <Composition id="Ep7Test" component={Ep7Test} durationInFrames={EP7_TEST_FRAMES} fps={30} width={1080} height={1920} />
    <Composition id="Ep7Full" component={Ep7Full} durationInFrames={EP7_FULL_FRAMES} fps={FPS7} width={1080} height={1920} />
    <Composition id="Ep7Drawn" component={Ep7Drawn} durationInFrames={EP7_2D_FRAMES} fps={FPS2D} width={1080} height={1920} />
    <Composition id="Ep8Plates" component={Ep8Plates} durationInFrames={EP8_PLATES} fps={30} width={1080} height={1920} />
    <Composition id="Ep8Test" component={Ep8Test} durationInFrames={120} fps={60} width={1080} height={1920} />
    <Composition id="Ep8Drawn" component={Ep8Drawn} durationInFrames={EP8_FRAMES} fps={FPS8} width={1080} height={1920} />
    <Composition id="Ep9Test" component={Ep9Test} durationInFrames={EP9_TEST_FRAMES} fps={FPS9} width={1080} height={1920} />
    <Composition id="Ep9" component={Ep9} durationInFrames={EP9_FRAMES} fps={FPS9} width={1080} height={1920} />
    <Composition id="Ep10" component={Ep10} durationInFrames={EP10_FRAMES} fps={60} width={1080} height={1920} />
    <Composition id="Ep11" component={Ep11} durationInFrames={EP11_FRAMES} fps={60} width={1080} height={1920} />
    <Composition id="Ep12" component={Ep12} durationInFrames={EP12_FRAMES} fps={60} width={1080} height={1920} />
    <Composition id="Ep13" component={Ep13} durationInFrames={EP13_FRAMES} fps={60} width={1080} height={1920} />
    <Composition id="Ep14" component={Ep14} durationInFrames={EP14_FRAMES} fps={60} width={1080} height={1920} />
  </>
);
