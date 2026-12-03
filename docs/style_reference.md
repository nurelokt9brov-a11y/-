# Style reference: 2D characters in a 3D world

Source: 10 reference shorts (5 original files from RicksClips3000, 5 iPhone screen
recordings, at least 2 of them from @claudeguyo). Every frame was analysed at 30 fps
with `scripts/analyze_shorts.py`. Aggregated with `scripts/aggregate_shorts.py`.
Screen recordings were cropped to the video area and their iOS menus excluded.
Numbers marked (R) are the median of the 5 RicksClips originals; (C) is @claudeguyo.

## Format
- 9:16, 1080×1920, 30 fps, 40–90 s (most 55–65 s).
- English narrator throughout, one-word-at-a-time captions burned in the
  centre-lower area (RicksClips: bold white with dark outline, ~70% height;
  claudeguyo: italic all-caps, ~60% height).
- Story shape: one-line hook that states a paradox ("He dug a tunnel… it came up
  inside the bank vault"), then "You see, …" explanation, then a twist ending.

## Look
- Characters: flat 2D, thick dark outlines, flat fills; big round heads, stick limbs.
  They are lit by the scene: warm key from practical lights on the face, a rim
  from the moon or sun, and a soft contact shadow on the floor.
- World: full 3D, stylised PBR, clean textures, global illumination and
  ambient occlusion, hard shadows from the sun through windows and bars.
- Atmosphere: volumetric light shafts, bloom around bulbs, lanterns and the moon,
  ground fog at night, dust particles in beams.
- Lens: wide angle, camera at chest height of the characters, frequent
  low angles; strong depth of field in close-ups (background bokeh).
- Palette: teal/orange. Night = cool blue ambient with warm practicals.
  Interiors = tungsten warm. Mean warmth (R−B) +7 (R), ~+11 (C).

| Measure | RicksClips (R) | claudeguyo (C) |
|---|---|---|
| Mean luma (0–255) | 113 | 104 |
| Contrast (luma std) | 50 | 57 |
| Black point p2 / white point p98 | 34 / 225 (lifted blacks) | 23 / 227 |
| Frame area < 40 luma | 11% | 21% |
| Saturation (HSV S) | 96 | 112 |

## Editing
| Measure | RicksClips (R) | claudeguyo (C) |
|---|---|---|
| Median shot length | 3.9 s | 1.4 s |
| Shots per 10 s | 2 | 5.3 |
| Main transition | cross-dissolve ~7 frames (0.23 s) | mix of hard cuts and ~9-frame dissolves |
| Hard cuts | rare (0–4 per video) | 14–18 per video |
| White flashes | 0–1 per video (explosions) | 2–14 per video |

Other transitions seen frame by frame: match dissolve (same framing, the character
changes), zoom through an object into the next scene (e.g. into the iris), a scan
line that sweeps down the frame and reveals an X-ray view, lighting changes inside
one shot (light switches off, character turns blue).

## Camera
- Almost every shot moves (RicksClips 100% median). There are no locked-off shots.
- Default move: slow push-in (57% of shots (R)), eased in and out, ~8% zoom per
  second (R). Pull-outs for reveals (36% (R)).
- Pans and tilts are combined with the push, and are gentle (median ~1.5 px/frame
  at 270 px width (R)).
- Whips (>15 px/frame) are used as accents: about 1 shot in 5 (R), most shots (C).
- Shake: RicksClips has essentially none except for impacts. The claudeguyo
  screen recordings read as 50–80% shake, but some of that is the variable frame
  rate of the recording, so it is likely overstated.
- Small camera roll shows up in about half the shots; not yet confirmed by eye.

## Effects
- Explosions with a full-frame white flash, then a mushroom cloud.
- Lightning, sparks, smoke puffs, motion blur on fast props (bullets, cannonballs).
- Graphic inserts: maps with a red target line, cross-sections (tunnel under the
  street), periscope / scope views with a circular mask, comic "BOOM" text.
