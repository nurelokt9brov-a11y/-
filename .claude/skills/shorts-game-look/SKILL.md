---
name: shorts-game-look
description: Measured rules (numbers, not guesses) from the author's 20 reference Shorts, plus the "computer-game" 3D look and the unusual story formats they use. Use when picking an idea, writing a Shorts script, planning cameras/shots, mixing audio, or checking a finished Short before sending it. Run scripts/refstudy.py on our render and compare with the numbers below.
---

# Shorts "game look" — what the 20 reference videos do, measured

Source: 20 reference Shorts (local study only, never commit their frames). Measured with
`python3 scripts/refstudy.py out.json <videos...>` (cuts via ffmpeg scdet, motion, colour, EBU R128 loudness)
and faster-whisper transcripts. Raw numbers: `scripts/refstudy_ref.json`.
Use their FORMAT only. Characters, plots, art are ours (remark rule: original only).

## 1. Hard numbers (target ranges = their p10..p90)
| metric | theirs | Ep10 / Ep11 (ours) | rule |
|---|---|---|---|
| length | 39–91 s, median 62 s | 60 s | 55–65 s |
| loudness | **−14 LUFS** (all 20!), LRA 1.5–3.5 | −21.5 / −23.1, LRA 6 | **loudnorm I=−14 LRA=3 TP=−1** on the final mix |
| speech rate | 3.4–3.9 words/s (median 3.6) | ~2.5 | cut pauses, voice ~3.6 w/s |
| motion (median frame diff) | 6–24, median 15.7 | 13.9 / 11.0 | ≥ 14; camera never still |
| motion first 1 s | median 15, often 29–38 | 14–15 | first second must MOVE hard (≥ 25) |
| saturation | 27–52, median 39 | 23 / 37 | 35–45 |
| brightness | 25–58, median 43 | 60 / 44 | 35–50; night scenes allowed dark |
| hard cuts | half have 0–4 (one flowing camera), half 50–115 | 1 | either one continuous camera that flies between places, or fast cuts — never a static held shot |

## 2. The "computer game" look (как в компьютерных играх)
Their worlds look like a game engine: real 3D, big scale, sun + soft shadows, clouds, fog/depth, tiny drawn people.
- **Wide 3D world shots**: castle walls, battlefields, ships at sea, a city road from a drone, a space station with Earth outside. The set is big and the character is small in it at least every ~5 s.
- **Game cameras** (use them all, change every 1–3 s):
  1. drone fly-over / top-down "strategy game" view of the whole battlefield or map;
  2. low hero angle from the ground (wide fov 60–75) looking up at the character;
  3. over-the-shoulder 3rd-person follow, like a racing or action game;
  4. POV through something: binoculars, sniper scope circle, window, peephole, eyes;
  5. projectile follow-cam: camera rides the cannonball / bomb / car, slow-mo at the hit;
  6. big close-up face with the 3D world blurred behind (DOF);
  7. "replay" moment: same action again from a second angle.
- Camera always moving: push-in, orbit, crane up. Hermite keys every 1–2 s; no key holds longer than 3 s.
- Lighting: one strong warm sun, blue sky with volumetric-looking clouds (skydome + HDRI), fog to separate depth, bloom on fire/explosions. Night = moon + warm lamps, not grey.
- Physics moments: debris, splinters, dust, snow sprays, explosions (orange fireball), water splash. At least 3 per video.
- Props are real 3D and textured (CC0 Poly Haven), people stay drawn 2D sprites (remark 45).
- Captions: one or two words at a time, white bold with dark outline, centre-low (they sit in the middle of the frame).

## 3. Story formats they use (all 20 follow these)
Every video explains ONE weird-but-true trick/fact. First sentence = the strange action, no intro.
- **"He [did something crazy] …"** (11 of 20): "He drilled 82 holes into the wood…", "He put skis on a plane…", "He painted a warship in zebra stripes…". The audience asks "why?!" → the rest is the answer.
- **"If you [X], you'll [surprising result]"** (7 of 20): "If you flush the toilet on a spaceship, you'll never make it back to Earth."
- Then **"You see, …"** within 3–5 s: the problem (army coming, submarines sinking 20 ships a week).
- Somebody mocks it: commander/captain line ("Are we fighting them or grating cheese?"). Then **"But it gets weirder."**
- Payoff = the trick works, shown big (explosion, enemy fooled), plus one hard number ("4,000 ships were painted like zebras").
- **Perfect loop** (4 of 20): the last line runs straight into the first line ("…not a single one misses. He loaded his cannon…"). Viewers replay without noticing. Always try to end on words that lead into the first sentence.
- Topics: history war tricks, space, prisons, ships/pirates, Wild West, strange jobs, how things are made, science life-hacks. One hero, one place, one trick.
- Second person "Imagine you're…" for science/psychology ones.

## 4. Checklist before sending a Short
1. `python3 scripts/refstudy.py /tmp/o.json out/<ep>.mp4` → loudness −14 ±1, motion ≥ 14, first-1s motion ≥ 25, sat 35–45.
2. `python3 scripts/framecheck.py test out/<ep>.mp4` (existing check) still passes.
3. Contact sheet: at least 4 different game cameras from §2, a wide world shot every ~5 s.
4. First sentence is the strange action; "But it gets weirder" turn near 40–50 %; loop ending if possible.
5. Then the usual ZAMECHANIYA «Сверка» row (CLAUDE.md).
