import React from "react";
import { Short, mergeWords, type Word } from "../rat/Short";
import { Preload } from "../ghost/assets";
import { MED_SHOTS } from "./shots";
import rawWords from "./words.json";

// "What Was Life Really Like 500 Years Ago?" — 60 fps, 60.6 s.
export const MED_CUTS = [0, 213, 396, 525, 627, 744, 981, 1077, 1257, 1371, 1542, 1638, 1785, 1848, 1956, 2109, 2250, 2343, 2544, 2673, 2904, 3168, 3381];
export const MED_DURATION = 3636;

export const MED_ASSETS = {
  models: [] as string[],
  hdris: ["qwantani_sunrise_puresky", "kloofendal_48d_partly_cloudy_puresky", "qwantani_dusk_2_puresky", "qwantani_night_puresky"],
  textures: ["muddy_tracks", "sparse_grass", "clay_plaster", "brown_mud", "leafy_grass", "painted_plaster_wall", "wood_floor_worn"],
};

const words = mergeWords(rawWords as Word[]);

export const MedVideo: React.FC = () => (
  <Preload {...MED_ASSETS}>
    <Short shots={MED_SHOTS} cuts={MED_CUTS} duration={MED_DURATION} words={words} />
  </Preload>
);
