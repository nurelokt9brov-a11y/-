import React from "react";
import { Short, mergeWords, type Word } from "../rat/Short";
import { Preload } from "../ghost/assets";
import { SHOTS } from "./shots";
import rawWords from "./words.json";

// "What Happens If You Escape the World's Most Secure Prison?" — 60 fps, 57.8 s.
export const PR_CUTS = [0, 228, 318, 435, 576, 675, 777, 903, 1014, 1284, 1449, 1677, 1830, 1917, 2019, 2082, 2208, 2340, 2541, 2718, 2811, 2931, 3156, 3324];
export const PR_DURATION = 3468;

export const PR_ASSETS = {
  models: ["metal_office_desk", "security_camera_01", "desk_lamp_arm_01", "outdoor_table_chair_set_01", "potted_plant_02"],
  hdris: ["qwantani_moonrise_puresky", "qwantani_sunrise_puresky", "kloofendal_48d_partly_cloudy_puresky"],
  textures: ["brushed_concrete", "anti_slip_concrete", "chipped_concrete", "castle_brick_02_white", "blue_metal_plate", "coast_sand_01", "brick_pavement_02", "white_plaster_rough_01", "rough_wood", "dark_wooden_planks", "dark_rock"],
};

const words = mergeWords(rawWords as Word[]);

export const PrisonVideo: React.FC = () => (
  <Preload {...PR_ASSETS}>
    <Short shots={SHOTS} cuts={PR_CUTS} duration={PR_DURATION} words={words} />
  </Preload>
);
