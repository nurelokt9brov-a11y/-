---
name: topverse-story-video
description: Production spec for TopVerse "you are the hero" animated story videos (second-person cinematic narration, dusk/night lighting, 30 fps, -14 LUFS, a cut every ~1.7 s). Use when planning, scripting, lighting, rendering, grading or assembling a TopVerse story video or story Short. Built from measuring two reference long-form animated story videos (Dec 2026).
---

# TopVerse story video — production spec

Measured from two reference videos the channel owner supplied (15:03 and 18:54 long,
2D animated, second-person survival / superpower stories). This file captures the
*craft* (format, pacing, light, sound, structure). It is NOT a licence to copy them.

## Hard rules (never break)

- Do not reproduce the reference channel's mascot (round white head with a single
  curl on top), its other characters, plots, names (e.g. in-world brands, hero teams),
  logo/watermark, or any specific shot. Use TopVerse's own cast (MakeHuman "Leo" and
  other MPFB2 characters) and original stories.
- Do not depict real people. Keep everything original.
- The owner only has a phone: render everything in the container, send finished
  files with SendUserFile, explain in Russian.
- Check every shot at full resolution before sending (hands, interpenetration, text
  and limbs inside frame, no empty/corrupt frames, no audio clipping).

## Technical format (measured)

| Item | Reference | TopVerse target |
|---|---|---|
| Frame rate | 30 fps constant | **30 fps** native render (`FPS = 30`, `FPS_IN=30` for `gum_assemble.py`) |
| Long-form | 1280×720 16:9, H.264 ~1.0–1.1 Mb/s, AAC 128k | 1920×1080 16:9, CRF 18, AAC 192k |
| Short | — | 1080×1920 9:16, same look |
| Colour | BT.709, yuv420p | BT.709, yuv420p |
| Loudness | **-14.1 LUFS integrated** (both) | loudnorm I=-14, TP -1.5; final max_volume ≤ -3 dB |
| Cut rate | 471 cuts / 903 s = **1 per 1.9 s**; 709 / 1134 s = **1 per 1.6 s** | new shot every 1.5–2 s; never hold a static frame > 3 s |

Render cost note: our Cycles CPU pipeline runs ~30–36 s per 1080p frame. 30 fps
×1 min = 1800 frames ≈ 16 h. A 15-min long-form is ~225 h — not realistic in Cycles.
Plan story videos as **45–60 s Shorts** (or short episodes), or switch to a cheap
NPR/toon render (Workbench/EEVEE-style flat shading, few samples) before attempting
anything long. Say the honest ETA to the owner before starting.

## Look: light, contrast, colour (measured on 1 frame / 20 s)

| Metric (0–1 luma) | Ref A | Ref B | Our blue-background shorts |
|---|---|---|---|
| Mean brightness | 0.42 | 0.32 | 0.70 |
| Contrast (luma std) | 0.18 | 0.16 | 0.09 |
| Saturation (HSV mean) | 0.29 | 0.33 | 0.38 |
| Black point (2nd pct) | 0.16 | 0.10 | 0.42 |
| White point (98th pct) | 0.80 | 0.73 | 0.81 |

What that means in practice:

- **Darker and more contrasty than our flat blue backdrop.** Mean brightness 0.3–0.45,
  contrast about double ours. Most scenes are dusk, night, rain, interiors with one
  warm practical light.
- **Blacks are lifted, whites roll off.** Nothing is pure black or pure white
  (black ≈ 0.10–0.16, white ≈ 0.75–0.80). Filmic, soft.
- **Moderate saturation (~0.3),** colour carried by a two-tone palette per scene:
  - golden hour: amber field + purple/pink sky;
  - night city: navy/indigo + warm window yellow;
  - danger: deep red floor + cold grey-blue;
  - lab/prison: desaturated teal-grey + one cold top light.
- **The look comes from lighting the set, not from a post grade.** Tested: grading our
  bright blue frame with curves only muddies it (luma 0.71 → 0.47, contrast barely
  moves). Build it in Blender:
  - real environments (floor, walls, sky gradient), not a flat colour plate;
  - one strong key (sun or practical) + a coloured rim/back light + low fill
    (key:fill ≈ 4:1);
  - World colour = the scene's shadow tone (navy, purple, teal), strength 0.2–0.4;
  - AgX "Medium High Contrast" look, exposure ≈ -0.3 to -0.7;
  - volumetric haze or rain only when cheap (or as 2D overlays in assembly);
  - light vignette (ffmpeg `vignette=PI/5`) is fine; heavy grades are not.
- Captions and HUD text are composited **after** any grade so they stay crisp white.

## On-screen graphics used by the format

- HUD/diegetic text in a clean condensed sans:
  - counters and timers ("00:43", "10,000 HOURS", "1,000 HORSEPOWER");
  - status lines ("YEAR 27 · 848 OUTSIDE", "INTAKE · YESTERDAY 06:12").
- Pop-in numbers next to the object they describe (we already do this with the books
  "1/2…1/8" labels).
- Fake broadcast overlays for "the world is watching" beats: lower third, LIVE tag,
  ticker. Invent our own channel name; never reuse theirs.
- Big gauges/dials, close-ups of hands, eyes, wristbands with numbers: insert shots
  that land a single number.

## Story & narration formula (from the transcripts)

- **Second person, present tense, short sentences.** "You just woke up from a
  100-year simulation. You are 15 years old." The viewer IS the hero.
- **Cold open on the climax (0–10 s):** the most extreme moment and one shocking
  number, then flash back.
  - "The strongest hero on Earth is about to crush you on live television.
    You haven't taken your hands out of your pockets."
- **Rewind marker:** "Yesterday morning, …" / "Which is why at five years old, …".
- **Concrete numbers every few lines:**
  - 1,000 kids, 24 hours = 100 years;
  - 100× gravity, a drop hitting at 200 km/h, 60 tons of bronze.
- **One clear rule of the world, stated plainly, then exploited:**
  - "One day out here is 100 years in there."
  - "Nothing that breaks in you stays broken."
- **Short dialogue lines from other characters,** voiced or captioned, max ~8 words.
- **Reversal at the end** that recontextualises the open; the last line is short.
- Tone: calm, matter-of-fact narrator, no hype words. Dread and wonder come from facts.

### Short (45–60 s) story template

| Time | Beat |
|---|---|
| 0–3 s | Climax image + "You …" line with one number. No title card, no "What if". |
| 3–8 s | The impossible detail ("You haven't taken your hands out of your pockets."). |
| 8–12 s | Rewind: "Yesterday morning, …" |
| 12–40 s | Setup → rule of the world → escalation (new number every 4–6 s, a cut every 1.5–2 s). |
| 40–55 s | Back to the opening moment, now understood; the reversal. |
| Last 2 s | One short line + an image that loops back to frame 1 (helps replays). |

## Pipeline (reuse what exists)

- Characters: `L.make_leo()` and other MPFB2 humans. Faces via `h.face_all` ARKit keys.
  Avoid logo clothes (`male_casualsuit06`, `male_casualsuit02`, `female_casualsuit01`).
- Render: Cycles CPU, 16 samples, `fast()` + `soft_lights` from
  `scripts/bl/water/water.py` as a base, then darken / colour the lights per the
  look above.
  - Use resumable 40-frame chunks (`render_all.sh` pattern) and `FPS = 30`.
  - Render RGBA only when the background is composited later. Story scenes normally
    render their own environment (opaque).
- Voice: the owner uploads ElevenLabs mp3s ("Alex"). Captions:
  `scripts/words.py <audio> <out.json> en ""` → `[s, e, w]` list.
- Assembly: `FPS_IN=30 python3 scripts/gum_assemble.py <frames> <words_l.json> <mix.wav> <out.mp4> 0 N`.
  The assembler silently repeats the previous frame if one is missing, so scan all
  frames (exists, loads, correct size, non-empty) before assembling.
- Final audio: `volume=-2dB,alimiter=limit=0.75:level=false`, check max_volume.
- Before sending:
  1. Extract ~18 frames across the video and check captions vs. graphics.
  2. Check that no text overlaps.
  3. Check lighting matches the targets above: mean luma 0.3–0.45, luma std ≥ 0.15.

## Quick self-check script (luma / contrast / saturation of a finished video)

```python
import subprocess, io, numpy as np
from PIL import Image
def look(path, dur, step=2):
    L, C, S = [], [], []
    for t in np.arange(0.5, dur, step):
        b = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(t), "-i", path, "-frames:v", "1",
                            "-vf", "scale=320:-2", "-f", "image2pipe", "-vcodec", "png", "-"],
                           capture_output=True).stdout
        im = Image.open(io.BytesIO(b)).convert("RGB")
        a = np.asarray(im, float) / 255
        y = a @ [0.2126, 0.7152, 0.0722]
        L.append(y.mean()); C.append(y.std())
        S.append((np.asarray(im.convert("HSV"))[..., 1] / 255).mean())
    print(f"luma {np.mean(L):.2f} (target 0.30-0.45)  contrast {np.mean(C):.2f} (>=0.15)  sat {np.mean(S):.2f} (~0.30)")
```
