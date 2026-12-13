---
name: whatif-story-style
description: Story, script and editing rules for viral long-form "What If / You…" animated videos (the Miko-style format the Linelife channel targets), distilled from two top reference videos (15 and 19 min, millions of views). Use when writing or rewriting a script, planning shots/edit pacing, designing a cold open, choosing on-screen UI/overlays, or reviewing a cut for retention. Works together with the linelife-video skill (which does the 3D production).
---

# Viral "What If / You…" story style

Distilled from two reference videos the user supplied (a "100-year simulation" story, 15 min,
and a "kid raised in 100x gravity vs. the world's favourite superhero" story, 19 min).
**Use the FORMAT, never their characters, plots, names, worlds or art.** Our cast and ideas are original.

## 1. Numbers to hit
| | Reference videos | Our old videos (ep2/ep3) |
|---|---|---|
| Length | **15–19 min** | 7–8 min |
| Narration | 2,300–3,200 words (~150–170 wpm incl. pauses) | ~1,100 |
| Median shot | **1.0–1.3 s** | 2–4 s |
| Cuts in first 60 s | **45–75** | ~15 |
| Longest shots (p90) | ~3 s | 5–8 s |

→ Cut 2–3× faster. Any shot > 3 s needs camera motion or an action inside it.
→ Fill time with inserts: hands, feet, eyes, objects, reaction faces, UI cards, wide establishing shots.

## 2. Script rules
- **Second person, present tense, very short sentences.** "You are 15 years old." "One hand." "It's over."
- **Line 1 = an extreme situation already happening to "you"** + a cool contrast detail:
  "The strongest hero on Earth is about to crush you on live television. You haven't taken your hands out of your pockets."
- **Cold open = 30–60 s of the climax-level spectacle**, resolved with a 2–3 word button ("My turn."),
  then jump back: "Yesterday morning…" / "You grew up in…".
- **Rules of the world with hard numbers and real science** every 20–40 s: speeds, weights, watts,
  percentages, counts ("A drop hits the floor at 200 km/h", "a brain burns 20 watts", "712 left").
  Numbers become on-screen UI.
- **Escalation ladder**: a recurring threat on a schedule (a bell every year, a dial turned up),
  each rung bigger. Count the losses on screen.
- **Found family** of 3–4 side characters, each with ONE skill/trait; at least one sacrifice.
- **Antagonist who is loved by everyone / an institution** (a hero, a scientist, a system). Twist reveals who they really are.
- **Dialogue is rare and short** (≤ 10 words). Narrator carries the story; lines are punches.
- **Callbacks**: plant 2–3 phrases early ("somebody came back for you", "warm wind, it smells real")
  and repeat them in the final minute with new meaning.
- **Ending** = mirror of the cold open + a 1-line punch or rhetorical question to the viewer
  ("A thousand went in. How long would you have lasted?"). Then subscribe line (optional, short).
- Write the script in **acts of ~2–3 min**; each act ends on a mini cliffhanger.

## 3. Visual language
- **Hero = simple white round-head character, minimal face** (dot eyes, small mouth, one hair curl in the
  reference). Side characters are more detailed/realistic — the contrast makes the hero iconic.
  (Our equivalent: HERO3 with red headband; keep the hero the simplest design on screen.)
- **One strong colour palette per act**: cold blue steel, red alarm, golden-hour field, purple night.
  Change palette at every act turn.
- **Cinematic framing**: extreme close-ups of hands/feet/eyes, low angles on the antagonist, POV shots,
  tiny hero in huge wide shots, Dutch angles in action, shallow depth of field, rain/snow/dust/sparks in the air.
- **Diegetic UI overlays** carry the numbers: LIVE-TV bug + channel logo, digital timers
  ("RUN 24:00:00"), counters ("× 36,525"), gauges/dials ("100 G"), phone cards ("VILLAIN · 100 G"),
  CCTV timestamps ("INTAKE · YESTERDAY 06:12"). Use them instead of plain captions for facts.
- Emotion beats: tears, trembling hands, a held breath with sound dropping out.

## 4. Edit & sound
- Hard cuts on every sentence, often 2–3 cuts inside one sentence.
- Slow-motion + sound drop before big impacts; impact = flash frame, shake, bass hit, then silence.
- Music swells under emotional lines; total silence for 1–2 s before the final punch line.
- Captions: short word groups, centered low, high contrast.

## 5. Applying it in this repo
- Script: follow §2, target 15 min in 6–8 acts; deliver to the user split by act for ElevenLabs
  (narrator block + separate character lines), with a Russian summary per act.
- Shots: in the shot tables (`{a,b,cam}`) aim for median 1.2 s; add insert shots that reuse the
  current set with a different camera (hands, faces, objects) — cheap to render, big retention gain.
- UI: build overlays as React components on top of the ThreeCanvas (timer, counter, gauge, LIVE bug).
- Palettes: per-act light colour + fog + background colour presets.
- Always render test stills of the cold open first and get the user's OK before a full render.
