---
name: claude-animation-skill
description: Make a ~55-70 s vertical (9:16) animated cartoon story short in the "2D characters in a colourful 3D world" style - flat bean-head cartoon cards with plum ink outlines, a painted 3D town/world with black ink lines, saturated sky, lens-blur backgrounds, gliding cameras, voice narration, synthesized SFX and an original march-style score - rendered locally with three.js inside Remotion (no AI video generator). Ships the full proven source of "The Bridge That Fell for a Song" as the starting template, plus setup, stills, QA, sandbox and final-render scripts. Use when the user asks for an animated short / YouTube Short / TikTok / Reel in this cartoon 3D style, a history or science story short with cartoon characters in 3D, "a video like the bridge video", "viral animated shorts with Claude", or says "use the animated shorts skill" / "claude-animation-skill" / "cartoon short skill".
---

# Animated cartoon 3D story shorts (three.js + Remotion)

`SKILL_DIR` below = the folder containing this file. Everything is rendered locally: three.js scenes inside Remotion,
Canvas2D-drawn characters on billboards, post-processing in WebGL, sound synthesized in numpy.

Proven example (the template): **The Bridge That Fell for a Song**, a 67.5 s short about the 1831 Broughton bridge
and 74 soldiers marching in step. Its full source is `templates/bridge/`; its script is `templates/SCRIPT_example.md`;
its sound pipeline is `templates/audio/` (with `cues.md`, the bridge's cue sheet). Every new short **starts as a copy of
the bridge** and is reshaped: the look lives in the engine values, the story lives in story.ts / build.ts layout /
cast.ts roles.

## What's in this skill
| Path | Use |
|---|---|
| `scripts/setup_project.mjs` | create/extend a Remotion project and add one short (pinned stack, Root.tsx, folders) |
| `scripts/stills.mjs` | render look-check stills of any composition / sandbox, with `--props` post toggles |
| `scripts/words_from_whisper.py`, `check_words.py` | voice -> `words.json` word timings; frame table + sanity checks |
| `scripts/sandboxes.py` | look-match loop: per-owner sandbox copies, merge owned files, re-sync |
| `scripts/sbs_sheet.py` | side-by-side sheet (ours vs reference) for the verifier |
| `scripts/shots_json.py`, `short_qa.py`, `finalize.py` | final 2K render, mux, frame-by-frame QA |
| `templates/bridge/` | engine + bridge story (13 files) |
| `templates/audio/` | timeline.py, sfx_gen.py, sfx.py, instruments.py, music.py, dsp.py, mix.py, cues.md |
| `references/guides/` | **read these before editing code**: story_camera, world_materials, characters, post_fx, audio, look_spec |
| `references/STYLE_BIBLE.md`, `reports/*.md` | measured look targets from 20 reference shorts (numbers, not adjectives) |
| `references/frames/`, `sheets/` | 38 reference frames (540x960) + 20 contact sheets, to compare our frames against |
| `references/kenney.md` | optional CC0 prop models (trees, stalls, lantern...) |

Which guide for which job: new script/shots/camera -> `story_camera.md`; new set/buildings/sky/light ->
`world_materials.md`; new characters/expressions/crowds/fx cards -> `characters.md`; outlines/blur/bloom/grade ->
`post_fx.md`; sound -> `audio.md`; "does it look right?" -> `look_spec.md` (targets, verifier rubric + prompt).

## Rules (always)
- The reference shorts in `references/` are **private style study material**. Never upload, publish or send the
  frames/sheets; never copy their scripts, characters or shots; never name the reference channel in a voice-over or
  description. Story, characters and voice are always the user's OWN. Use the references for the look only.
- No captions or labels in the video. English only (unless the user says otherwise). Voice: one steady tone.
- Jokes are researched real facts. Facts get a source at the top of `SCRIPT.md`.
- Standard mix: music +3 dB, SFX -6 dB, voice unchanged (already the defaults in `mix.py`).
- Final export 2K vertical: 1440x2560 (`--scale 1.3333`), h264 crf 16, 30 fps.
- Verify every look check with the strongest available model (a fresh verifier sub-agent; see the loop below).
- Save after every step (files on disk, notes in `shorts/<name>/NOTES.md`).
- Get the user's approval on the script; after that, "just do it": run the rest of the pipeline without asking at each step.

## 0. Setup (once per machine / project)
Needs Node 18+, Python 3.10+ with `numpy scipy pillow`, ffmpeg on PATH, and Chrome (Remotion falls back to its own
headless shell). Then:
```
node "SKILL_DIR/scripts/setup_project.mjs" --project <project dir> --name <slug> [--comp <CompId>]
```
This writes package.json with the **pinned, tested stack**: remotion / @remotion/{cli,three,bundler,renderer} 4.0.290,
three 0.175.0, @react-three/fiber 9.1.2, @react-three/postprocessing 3.0.4, postprocessing 6.37.2, React 19.1. (All
@remotion/* must be the same exact version. The React 18 stack, with fiber 8 and r3f-postprocessing 2, also renders.)
It also copies `templates/bridge` to `src/videos/<slug>/` and registers `<CompId>` (default `<Slug>Short`) in
`src/Root.tsx`. Helper scripts go to `<project>/scripts/`, and the sound pipeline goes to `shorts/<slug>/audio/`. Into an
existing Remotion project it only adds what is missing.
Then from the project root: `npx tsc --noEmit` and a first still to prove the GPU path works:
`node scripts/stills.mjs --comp <CompId> --out out/<slug>/x_ --frames 100,700,1500 --scale 0.5`
(First run of an untouched copy shows the bridge story. That is expected.)

**Disk:** every Remotion bundle copies `public/` into the temp folder and never deletes it. Always set
`REMOTION_TMP=<folder on a big drive>` (stills.mjs/finalize.py honour it; default `./remotion-tmp`). Write paths with
forward slashes in JS strings (`"D:/remotion-tmp"`, never `"D:\remotion-tmp"`: `\r` becomes a carriage return).

## Pipeline
1. **Topic and facts.** Pick one surprising true story with a physical cause and effect that can be shown on screen,
   plus a simple everyday analogy that explains it. Write the facts and their sources at the top of
   `shorts/<slug>/SCRIPT.md` (format: `templates/SCRIPT_example.md`).
2. **Script.** ~3.7 words/s, 55-70 s (~200-250 words). This is the beat formula from the bridge short:
   - **Hook:** the absurd fact in one line ("Seventy-four soldiers knocked down an iron bridge just by walking across it.").
   - **Setting:** year, place, pride.
   - **Action:** escalation over three or four beats, each a little bigger.
   - **Snap:** the moment it breaks.
   - **Deadpan double line:** "Luckily ... / Unluckily ...".
   - **Explanation:** one physics idea through an everyday analogy (the kid on a swing).
   - **Consequence:** the rule it created.
   - **Callback twist:** the ending.
   Never describe on screen what the viewer already sees. Show the script to the user and **wait for approval**.
3. **Voice.** Record or generate `shorts/<slug>/voice/voice.wav` (48 kHz mono or stereo), one steady tone. Then:
   `python scripts/words_from_whisper.py shorts/<slug>/voice/voice.wav` (faster-whisper/openai-whisper, or
   `--from <word-timed json>` from a TTS that returns alignment) -> `words.json` = `[{"w","s","e"}, ...]` in seconds.
   `python scripts/check_words.py shorts/<slug>/voice/words.json --script shorts/<slug>/SCRIPT.md` prints the
   frame of every word. Hand-fix the timings; **everything is timed to words.json**. TOTAL = last word end + ~1 s.
4. **Shot plan** in `src/videos/<slug>/story.ts` (guide: `story_camera.md`, keep its exported shapes):
   - `SHOTS`: id 1..N in order, a/b frames, light day/golden, crowd mode, `tau` story time.
   - `XFADE`: crossfades at place/time changes.
   - `FLASH_AT`: a white flash after the hook.
   - `CAMS`: per-shot keys `{f, dur?, cut?, s: f => {pos, look, fov, roll}}`.
   - `KICKS`: impact flip-shakes.
   - `DOF`/`dofAt`: lens blur per beat.
   - `FOREGROUND`: near framing props.
   - Every visual reaction lands **0-3 frames before its word**.
   - Before you delete any bridge-only export (`bridgeState`, `deckY`, `SNAP`, `PARK`...), rewire the `world.ts` and
     `cast.ts` code that reads it, and the hard-coded shot ids there. Keep `npx tsc --noEmit` clean after every step.
5. **World** (guide: `world_materials.md`).
   - `lights.ts`: `LIGHTS` plus the `LOOK` sky/river/cloud palette per light.
   - `shade.ts`: two-tone shading and `untone()`.
   - `build.ts`: town, houses and Kenney CC0 kit props, recoloured, with sight-line culling of anything blocking a camera.
   - `paint.ts`: HD Canvas2D painted textures, seams painted as dark tints.
   - `world.ts`: sky shader, fog = horizon colour, river, per-frame posing, sun frozen per shot and camera-relative.
   - Replace the bridge set pieces with the new story's set. Keep the generic engine (Batch, lam/ctex caches,
     twoTone, culler, sky/fog).
6. **Characters** (guide: `characters.md`).
   - `toon.ts`: the Canvas2D `Pen` API, 600x1000 design canvas, soles at y = 975, bean heads, stick limbs, plum
     variable-width outline, face library.
   - `cast.ts`: camera-facing billboards, crowds, effect cards, blinks, walk cycles. All billboards go on the
     `NOINK` layer.
   - `cardshade.ts`: cards lit by the scene light, no emissive.
   - Put every drawing input in the Pool key, and quantise animated values.
7. **Post** (`Bridge.tsx` + `ink.ts` + `lensblur.ts` + `grade.ts`; guide: `post_fx.md`). Usually untouched.
   - Composer order: ink -> lens pre -> lens main -> bloom -> NEUTRAL tone map -> grade, with MSAA 4.
   - Every pixel parameter scales with output height / 1920.
   - Debug any still with `--props '{"post":{"ink":false}}'` (also lens, pre, bloom, grade, grain, dpr).
8. **Sound** (`shorts/<slug>/audio/`; guide: `audio.md`).
   - Lock the picture's time constants first, then mirror them into `timeline.py` (SHOTS, TOTAL, events) and build
     the event table.
   - SFX are synthesized in `sfx_gen.py` and placed by `sfx.py`. The original score comes from `music.py` and
     `instruments.py` (key, tempo and sections fitted to the story).
   - Run `cd shorts/<slug>/audio && python mix.py`. Run it plainly, not with `python -I`, which breaks the sibling imports.
   - Output: `mix.wav` (48 kHz, 24-bit, exact length, -15 LUFS, <= -1.2 dBTP), stems, `cues.md`. Stems are cached in `_cache/`.
   - Any later picture timing change means re-running the sound.
9. **Look checks** (loop below).
   - `node scripts/stills.mjs --comp <CompId> --out out/<slug>/x_ --frames 100,400,... --scale 0.5`
   - `python scripts/sbs_sheet.py out/<slug>/sbs.jpg --ours out/<slug>/x_100.jpg ... --ref SKILL_DIR/references/frames/short03_0060.jpg ...`
   - Send the sheet to a verifier agent: 1-3 images, a <=200-word verdict, scored with the rubric in `look_spec.md`.
10. **Final render + QA**: `python scripts/finalize.py <slug> <CompId>`.
    - Renders 2K (`--scale 1.3333`, crf 16, ~4 fps, ≈10 min for 67 s).
    - Muxes `mix.wav` with `-map 0:v:0 -map 1:a:0`, because Remotion writes a silent audio track.
    - Writes `out/<slug>/shots.json` and runs `short_qa.py`, which checks every frame for black, white, frozen and
      pop frames, plus loudness, and makes contact sheets.
    - Look at every sheet and fix every finding, then run a deep final audit with a fresh verifier.
11. **Deliver.** Send the user `out/<slug>/final.mp4` (SendUserFile if available). Write `shorts/<slug>/NOTES.md`
    (what changed, scores, open issues), and update memory if it is available.

## Final look values (bridge, after 4 verifier rounds; all already in `templates/bridge/`)
Verifier scores at the end: colour day 7, golden 5-6, lighting 5-6, ink 6, textures 5-6, characters 7, depth 6-7,
composition 6-7 (from 5/3/4/5/4/7/4/6 at the start).
- **Light presets** (`lights.ts`, sun camera-relative and frozen per shot):
  - day: az 75 / el 48, lit [1.58,1.5,1.33], shade [.30,.29,.36], lift [.05,.06,.11] (cool tint ONLY in shade), sky
    top #3e7fd2 -> horizon #b8d0ec, fog = horizon, 25->300 m, uSat 1.08, ~15 % blue haze past 60 m.
  - golden: az 6 / el 7 (backlit low sun), key toward #FFB36B x1.5, violet-blue shade (facade ≈ #444380), sky
    #ffc47c -> #8a6f8a, peach fog only past 50 m, sun disc #ffcf9e + bloom, contact blobs + real card shadows.
- **Albedos** (`paint.ts`/`build.ts`): muted brick / cream / ochre / terracotta houses with plinth, cornice, sills,
  hoods, door step, chimney + pot, heights 7 / 8.4 / 9.8 m; warm grey/beige stone (saturation -35 % from "storybook");
  ochre wood deck C* ~51-58 with near-black seams; iron dark and desaturated. Never lemon, never lavender lit faces.
- **Ink** (`ink.ts`): #030303, 5.1 px near (6 m) -> 3.3 px far (90 m) at 1080x1920, creases x0.8 from 35°, depth
  jumps from 1 %, fog tint 0.3 only far; character cards on layer `NOINK` (they carry their own plum ink).
- **Lens** (`lensblur.ts` + `dofAt` in story.ts): cInf px at 1080: hook/river CU 15-16, close-ups 12-14, MS 10-12,
  park 7, golden sway 5, wides/aerials 0. Focus on the eyes of the front row.
- **Post** (`Bridge.tsx`): ink -> lens pre -> lens main -> bloom (thr 1.0, int .5, 6 levels, radius .6) -> NEUTRAL tone
  map -> grade; MSAA 4. Film grain exists but is OFF (reference measures no grain; it quadruples the file size).
- **Characters**: bean heads h/w .94, plum ink #241726, eyes .26 W apart, no blush, 14 expressions; adults 3.5
  head-heights; walk bob 5 %, lean 1-7°, planted 0.8 m stride; blinks 0.5-2.3 s; tight contact shadow ~.5 under the
  feet + sun-direction tail by day; golden rim inner only (never an offset outer copy).
- **Camera** (`story.ts`): cuts on big jumps, smootherstep glides 18-40 f, every hold creeps (no static hold ≥4 f),
  flip kicks decaying over 7 f on impacts, 4-4.6° rolls, foreground props (`FOREGROUND`) in ~1/3 of shots.

## Look targets (measured from the reference; details + how to measure in `guides/look_spec.md`)
- **Ink:** world lines ~3 px at 1080 wide, near-black #0b0a0c, nearly constant with distance; silhouettes, depth
  jumps and normal creases only; no line on wall/floor joins or the horizon; character cards never outlined by the world
  ink. Character ink dark plum #201628-#2f1d28, thicker on the bottom/shadow side.
- **Colour:** day median luma ~.57, non-ink p5 ~.23 (no crushed blacks), lit chroma C* p90 ~55, day sky top ~#5e93d9,
  horizon 1.28x brighter. Golden: peach horizon #ffd08a, violet-blue shadows (never brown), backlit sun.
- **Depth:** DOF on ~1/3 of screen time (CU, MS, inserts), cInf 10-16 px at 1080, focus on the eyes; establishing and
  wide shots sharp. Fog = horizon colour, 25->420 m day, 20->360 m golden. Bloom only on HDR emissives (threshold 1.0).
- **Camera:** hard cuts on big jumps; everything else a smootherstep glide of 18-40 f, peak ≤ 25 px/f at 720p; every
  hold pushes in 0.15-0.35 %/f (0.6 %/f on punch words); rolls 4-5°; no hand-held float; impact shakes flip sign every
  frame and decay over 7 f.
- **Characters:** ~3.5 head-heights, legs 1.4 HH; stick limbs ~0.055 of head width, ink-dot hands; bean head (h/w
  ~0.93, narrower chin, pointier crown); no blush or eye highlights; faces at brightness ~.93; walk bob 3-7 %, lean
  1-7°, planted feet; blinks every 0.5-2.3 s lasting 4 f.

## Look-match loop (how the bridge look was reached; reuse for any "make it look like X" pass)
1. **Measure the reference first.** The 7 reports in `references/reports/` already hold the numbers for this style; for a
   new target style, run one analysis agent per topic (motion, depth, textures, characters, lighting, outlines, grade),
   each writing numbers, not adjectives, to `references/reports/<topic>.md` (shared brief: `reports/CONTEXT.md`).
2. **Sandboxes, one owner per file.** `python scripts/sandboxes.py create <slug> <CompId>` makes
   `src/videos/<slug>_{cam,world,mat,char,post}` + entries `src/sandboxes/<slug>_<box>/index.tsx`. Ownership:
   - cam: story.ts (camera keys, cuts, kicks, DOF table, foreground props)
   - world: world.ts, lights.ts, shade.ts, grade.ts (sun, sky, fog, river, colour, grade)
   - mat: paint.ts, build.ts (painted textures, buildings, props)
   - char: toon.ts, cast.ts, cardshade.ts (character drawing, posing, card lighting, fx cards)
   - post: ink.ts, Bridge.tsx, lensblur.ts (outline pass, composer, lens blur, bloom)
   One sub-agent per box edits only its own files in its own sandbox and renders with
   `node scripts/stills.mjs --comp <CompId> --entry src/sandboxes/<slug>_<box>/index.tsx --out out/<slug>/<box>/x_ --frames ...`.
   Ask each for a ≤150-word final message and save it yourself to `out/<slug>/<box>/REPORT.md`.
3. **Merge** `python scripts/sandboxes.py merge <slug> [cam,world,...]` (backs main up to `backup/`, copies owned files
   only), then `npx tsc --noEmit`, then **re-sync** `python scripts/sandboxes.py sync <slug>` before the next round.
4. **Verify** with a fresh, strongest-model agent: side-by-side sheets, a score for each area out of 10 (colour day /
   golden, lighting, ink, textures, characters, depth, composition), plus a numbered fix list with frame numbers (prompt
   in `look_spec.md`). Map each fix to its file owner and resume that owner's agent with SendMessage, which keeps its
   context. Repeat until the scores stop rising (bridge: 4 rounds).
5. Contracts between owners live in exported constants: `NOINK` from ink.ts, `dofAt`/`FOREGROUND` from story.ts,
   `LIGHTS`/`LOOK` from lights.ts. Changing a contract means telling every owner that reads it.
Without sub-agents, run the same loop yourself, one owner area at a time.

## Gotchas
- Kenney nature-kit materials are teal: recolour them by material name in build.ts (`RECOLOR`). The models are
  optional (`references/kenney.md`); missing ones are skipped silently.
- Cameras end up inside houses: the sight-line culler in build.ts/world.ts removes anything blocking a camera ray.
  It only culls inside `buildTown`.
- Ink in the same merged effect pass as DOF gets overwritten. Ink must be its own pass before the blur.
- Pixel-sized post parameters must scale with resolution: stills are at 0.5, the final at 1.333. R3F clamps dpr to ≥ 1,
  so `--scale 0.5` stills still render a 1080x1920 buffer (`{"post":{"dpr":0.5}}` forces a real half buffer).
- `lam`/`ctex`/Pool caches are keyed by string: a reused key silently returns the old material/texture/canvas.
- Shot ids must run 1..N; `world.ts`/`cast.ts` check bridge shot ids directly. `shots_json.py` parses story.ts by
  exact text (`{ id: N, a: N, b: N,`, `{ f: N, cut: true`, `TOTAL = N`, `FLASH_AT = N`, KICKS times = numbers or
  numeric consts). `audio/timeline.py` mirrors the timings by hand: update both together.
- Remotion writes a silent audio track: mux with `-map 0:v:0 -map 1:a:0` (finalize.py does).
- Scratch `.ts` files inside `out/` break `tsc`: name them `.txt`.
- 2K renders run ~4 fps (≈10 min for 67 s). Stills at 0.5 take 3-10 s each after a ~40 s bundle.
- Film grain at 2.5 % made the 2K file 910 MB instead of ~250 MB and turns to mush on YouTube; keep it off.
- When a project is finished and nothing is rendering, the `remotion-webpack-bundle-*` and
  `puppeteer_dev_chrome_profile-*` folders in REMOTION_TMP can be deleted. Ask the user before deleting
  anything outside the project.

## Readability traps the verifier caught (check every new prop/shot for these)
- **A swing drawn as one rope that disappears behind the kid reads as a HANGING.** Always two ropes to a wide plank
  with the kid between them (`swingKid` in toon.ts), and a frame whose legs clear the arc (A-frame at each end).
- Props or flotsam closer than ~2 m to a lens become huge cut-off blobs at the frame edge. When a camera moves, re-check
  every prop near its new position.
- A foreground bush cut by the frame edge reads as a "green ball"; a foreground prop must be recognisable or gone.
- Flags: red + yellow star/diamond reads as Vietnam's. Use a period-correct flag (St George's cross for England 1831).
- Painted signs lit by a side sun go grey-blue and unreadable: give the sign face an unlit material.
- Golden rim light done as an offset outer copy turns every hat into a picture frame: inner rim only, head/torso only.
- Balcony/railing rails at chest height through characters: put the lens ~2.5 m up so rails cross legs, not torsos.
- Flat holds read as freezes in QA (frozen span ≥12 f): every hold needs a creeping push-in.
