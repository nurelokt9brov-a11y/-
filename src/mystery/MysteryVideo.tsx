import React from "react";
import { Short, mergeWords, type Word } from "../rat/Short";
import { Preload } from "../ghost/assets";
import { SHOTS } from "./shots";
import rawWords from "./words.json";

// "10 Most Mysterious Disappearances in History": one cut-down narration, 59 s.
export const MYS_CUTS = [0, 135, 268, 385, 564, 698, 833, 1005, 1192, 1352, 1512, 1733];
export const MYS_DURATION = 1790;

export const MYS_ASSETS = {
  models: ["wooden_barrels_01", "wooden_crate_01", "tree_small_02", "island_tree_02", "fern_02", "calathea_orbifolia_01", "pachira_aquatica_01", "shrub_01", "shrub_02"],
  hdris: ["kloofendal_overcast_puresky", "snow_field_puresky", "qwantani_dusk_2_puresky", "kloofendal_28d_misty_puresky", "kloofendal_48d_partly_cloudy_puresky"],
  textures: ["weathered_planks", "forest_ground_04", "rough_wood", "reed_roof_04", "snow_02", "dark_rock", "white_plaster_rough_01"],
};

const words = mergeWords(rawWords as Word[]);

export const MysteryVideo: React.FC = () => (
  <Preload {...MYS_ASSETS}>
    <Short shots={SHOTS} cuts={MYS_CUTS} duration={MYS_DURATION} words={words} />
  </Preload>
);
