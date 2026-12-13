---
name: linelife-video
description: Makes long-form 3D "What If…" videos for the YouTube channel Linelife (Remotion + three.js in this repo) — script, voiceover sync, 3D scenes, SFX/music, render, assembly, Miko-style thumbnail and YouTube metadata. Use whenever the user asks to make a video, a part, a scene, test frames, a thumbnail, a title/description/tags, or sends ElevenLabs mp3 voice files.
---

# Linelife video pipeline

> Note for this repo (TopVerse, `nurelokt9brov-a11y/-`): the `src/ep3/...` files below live in the
> Linelife repo, not here. Here the story hero is `Kai` in `src/story/hero.tsx` (pale round head,
> red headband, calm half-lidded face; pose fields as below, plus `mixPose`), the night street is
> `src/story/street.tsx`, test stills come from the `StoryHeroTest` composition. Commit to the
> session branch, not `main`.

The user (Russian/Kyrgyz speaker, on a phone) runs the channel **Linelife**: long videos (7–9 min) in
the "What If…" format, own original characters, reference style = viral channels like Miko
(do NOT copy their characters, art or plots — same format, our own cast).
Always reply in **Russian**, short and concrete. When the user says **«Стоп»** — stop everything and wait.

## Format that works
- Open with ACTION in the first 5–10 s (fight / catastrophe), then "X seconds/weeks earlier".
- One hero, life changes for years, emotional payoff (grandpa / friend), CTA "subscribe" at the end.
- Second-person narration ("you"), English, short punchy sentences.
- Few locations, many small details (cracks, dust, sparks, shockwaves, slow-mo, camera shake).

## Cast (src/ep3/three/Char3.tsx, `Char3` + `Look3`)
- HERO3 / HERO3_SCHOOL — pale skin, red headband, calm half-lidded face.
- MIRA3 (girl, bob hair, yellow clip, scale ~0.86–0.9), DAX3 (loud friend, red), GRANDPA3 (glasses, mustache).
- BRICK3 (src/ep4/Demo.tsx) — big rival, shirtless, scale 1.28.
- Pose fields: y, bend, side, twist, headX/Y/Z, lSh/rSh [x,y,z], lEl/rEl, lHip/rHip, lKn/rKn,
  strain, blink, mouth, lookX/lookY. Blend with `mixPose`. `rotationY = +π/2` faces +x.
  Arm forward = sh.x ≈ -π/2; above horizontal = more negative.

## Workflow (one part at a time)
1. **Script**: write the full script split into parts (~55–75 s each). Narration for the voice
   "Alex" + each character line as a separate block with the speaker name, plus a short Russian translation.
2. **Voice**: the user records in ElevenLabs and uploads mp3s in order. Narration →
   `public/ep3/partN.mp3`-style file; lines → `public/<ep>/lines/<char>/<id>.mp3`.
   Word timings: `.venv` has faster-whisper → `wordsN.json` `{dur, words:[{w,s,e}]}`.
   Lines: `lines.json` holds `dur` + amplitude `env` for lip sync.
3. **Timeline**: `src/ep3/Timeline.tsx` `makeTL(narrDur, inserts)` → `{segs, lines, A, total, mouth, lineAt}`.
   `A(at)` already includes earlier inserts; shot before a line starts at `L.t0-0.15`, after it at `A(at+0.01)`.
   `TLAudio` plays narration segments, captions, lines and LineCaption.
4. **Scenes**: shot table `{a,b,cam(u,t)}` with punch-in fov at each cut, shake, LEAD=0.3.
   Sets live in `src/ep3/three/Sets*.tsx`, gym/crowd in `Gym.tsx`, bedroom/cracks in `Scene2.tsx`.
5. **Test stills BEFORE rendering** (render them ONE AT A TIME — parallel stills hang):
   `npx remotion still src/index.ts <Comp> previews/pNtest/fX.png --frame=X --scale=0.5 --gl=angle --log=error --timeout=240000`
   Make a contact sheet, look at it, fix, and send the user 5–6 frames for approval.
6. **SFX/music**: numpy/scipy scripts in `scripts/sfx/` (lp, braam, whoosh, thud, bell, beat) →
   `public/<ep>/sfx/*.wav`. Mirror the TL insert offsets in the script.
7. **Render** (~45–60 min per part) detached so it survives the 2 h tool limit:
   `nohup setsid bash -c 'npx remotion render src/index.ts <Comp> out/x.mp4 --gl=angle --concurrency=3 --timeout=240000 --log=error ...' &`
   then watch a status file with Monitor. Preview: `ffmpeg -vf scale=1280:-2 -crf 22`.
8. **Verify** (ffprobe duration + frame grabs) → send `previews/...mp4` with SendUserFile.
9. **Assemble**: `scripts/assemble_ep3.sh` pattern (concat + loudnorm I=-14). Upload copy for
   the user must be < 500 MB → 720p crf 19.

## Quality checklist (mistakes we already fixed — don't repeat)
- Camera never inside a head/body, never behind ropes/walls, never above the ceiling.
- Heads/props must not block the subject; check every shot in a still.
- No white blow-out: flash point lights ≤ ~5 intensity; bloom threshold ≥ 0.75.
- Contacts must touch (fist ↔ hand, hand ↔ collar) — check positions in stills.
- Varied crowd, correct scale (hero not giant), interesting first second.
- RB (rounded box) bevel grows the box ~rad*0.9 per side → use `B` under thin planes.
- No React hooks after an early `return` / inside conditions.

## Thumbnail (Miko style)
Dedicated 3D comp (see `src/ep3/Thumb.tsx`), hero big on the left with a strong emotion,
cracked floor/impact, then `scripts/thumb_ep3_v2.py`: 2–3 huge words (Anton font,
`/root/.fonts/Anton-Regular.ttf`), yellow + white with thick black stroke, slight tilt, red tag.

## YouTube metadata
Title (≤ 70 chars, "What If…?"), description with hook paragraph + chapters + subscribe line +
3–5 hashtags at the end, tags < 500 chars. Remind: free ElevenLabs plan has no commercial licence.

## Git
Commit and push everything after each step (stop hook requires it):
`git -c user.name="Claude" -c user.email="noreply@anthropic.com" commit -m "..."` then `git push origin main`.
Never commit reference screenshots of other channels (`previews/ref_hero/` is gitignored) or big renders in `out/`.
