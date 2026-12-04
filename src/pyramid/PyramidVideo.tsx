import React from "react";
import { Short, mergeWords, type Word } from "../rat/Short";
import { Preload } from "../ghost/assets";
import { SHOTS } from "./shots";
import rawWords from "./words.json";

// "10 Secrets of the Egyptian Pyramids"
// part 2 cut points are provisional (~4.5 s per secret) until the second narration arrives
export const PYR_CUTS = [0, 160, 240, 428, 580, 660, 798, 950, 1090, 1230, 1370, 1510, 1650, 1800];
export const PYR_DURATION = 1950;

export const PYR_ASSETS = {
  models: ["ceramic_vase_01", "jug_01", "wicker_basket_01", "namaqualand_boulder_02", "sand_rocks_small_01", "wooden_hammer_01", "stone_fire_pit"],
  hdris: ["goegap", "minedump_flats"],
  textures: ["aerial_sand", "large_sandstone_blocks_01", "white_plaster_rough_01", "rock_face", "clay_plaster", "reed_roof_04", "dark_rock", "rough_wood", "white_sandstone_blocks_02"],
};

const words = mergeWords(rawWords as Word[]);

export const PyramidVideo: React.FC = () => (
  <Preload {...PYR_ASSETS}>
    <Short shots={SHOTS} cuts={PYR_CUTS} duration={PYR_DURATION} words={words} />
  </Preload>
);
