import React from "react";
import { Short, mergeWords, type Word } from "../rat/Short";
import { Preload } from "./assets";
import { SHOTS } from "./shots";
import rawWords from "./words.json";

// "The Ghost Army": France 1944 / Rhine 1945. Narration part 2 starts at 30.2 s.
export const GHOST_CUTS = [0, 138, 228, 366, 519, 630, 730, 901, 1018, 1099, 1258, 1320, 1407, 1474, 1531, 1665, 1767, 1870];
export const GHOST_DURATION = 2013;

export const GHOST_ASSETS = {
  models: [
    "grass_medium_01", "grass_medium_02", "shrub_01", "shrub_02", "rock_moss_set_01",
    "wooden_military_crate", "old_military_crate", "metal_jerrycan_green", "wooden_barrels_01", "vintage_radio_transceiver",
    "portable_searchlight", "binoculars", "Lantern_01", "WoodenTable_01", "folding_wooden_stool", "round_wooden_table_01",
    "WoodenChair_01", "wooden_crate_01", "vintage_cabinet_01", "wooden_lantern_01",
  ],
  hdris: ["spaichingen_hill", "spruit_sunrise", "cobblestone_parish_road", "qwantani_night_puresky"],
  textures: ["leafy_grass", "muddy_tracks", "green_metal_rust", "weathered_planks", "brown_mud", "grassy_cobblestone", "painted_plaster_wall", "wood_floor_worn", "dark_wooden_planks"],
};

const words = mergeWords(rawWords as Word[]);

export const GhostVideo: React.FC = () => (
  <Preload {...GHOST_ASSETS}>
    <Short shots={SHOTS} cuts={GHOST_CUTS} duration={GHOST_DURATION} words={words} />
  </Preload>
);

