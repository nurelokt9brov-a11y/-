import React from "react";
import { Composition } from "remotion";
import { StickWorldShort } from "./StickWorldShort";
import { Part1, PART1_FRAMES } from "./episode/Part1";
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
  <Composition id="Part1" component={Part1} durationInFrames={PART1_FRAMES} fps={30} width={1920} height={1080} />
  <Composition
    id="StickWorldShort"
    component={StickWorldShort}
    durationInFrames={180}
    fps={30}
    width={1080}
    height={1920}
  />
  </>
);
