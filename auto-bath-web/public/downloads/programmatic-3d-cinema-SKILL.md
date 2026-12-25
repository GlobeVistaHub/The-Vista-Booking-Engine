---
name: programmatic-3d-cinema
description: Build deterministic, photoreal or stylized (Spider-Verse / claymation / technical) 3D cinematic shorts and B-rolls purely in code (Blender 5.2 Python bpy, Three.js, WebGL/GLSL, Remotion, and FFmpeg) with zero AI video generators. Enforces shotlist synchronization, procedural geometry/volume patterns (match-cuts, exploded assemblies, volumetric chases, desk-reveal pull-outs), single-GPU render safety, programmatic exposure auditing, and BPM/SciPy DSP audio mastering.
---

# Programmatic 3D Cinema in Code (`0`-Credit Video Pipeline)

Use this skill whenever building cinematic B-rolls, product reveals, documentary metaphors, or short films **purely in code** — bypassing diffusion video generators (`0` per-second generation fees, exact frame-accurate camera grammar, Git-tracked scenes).

- **Full Architectural Reference:** [PROGRAMMATIC_CINEMA_IN_CODE_GUIDE.md](file:///e:/Projects/the-vista_booking_engine/PROGRAMMATIC_CINEMA_IN_CODE_GUIDE.md)
- **Studio Character/Calibration Companion:** [blender-claymation-choreography/SKILL.md](file:///e:/Projects/the-vista_booking_engine/.agent/skills/blender-claymation-choreography/SKILL.md)
- **Look-Dev & Audio Standards:** [HARFEN_PRODUCTION_VFX_AND_CAMERA_BIBLE.md](file:///e:/Projects/the-vista_booking_engine/HARFEN_PRODUCTION_VFX_AND_CAMERA_BIBLE.md)

---

## Core Prohibitions

1. **NO Generative Video for Deterministic B-Rolls:** Never spend credits on Sora/Runway/Kling/Seedance when the shot consists of hard-surface assemblies, architecture, clockwork, UI/HUD spaces, terrain chases, desk reveals, or camera fly-throughs that `bpy` or Three.js renders cleanly in native 4K.
2. **NO Multi-Instance Parallel GPU Rendering:** On Windows / integrated / single-GPU machines, never launch two Blender EEVEE/Cycles processes or Remotion multi-tab WebGL workers simultaneously (`0x119` driver crash risk). Always serialize Blender jobs and pass `--concurrency=1` to Remotion.
3. **NO Blind Full-Length Renders:** Never render a `100–300` frame shot before passing a programmatic **exposure check** + visual `read_file` inspection on hero keyframe stills.
4. **NO Unstyled Raw PBR Plastic for Harfen Hosts:** When characters (Mazen, Mariya) enter a pure-code 3D scene, enforce the **Spider-Verse × Mixed-Media Paper-Cutout NPR Shader Stack** (`Shader to RGB` → stepped Cel → Ben-Day halftone shadow dots → ink outlines → `12fps` on-twos animation curve).

---

## The 5-Stage Production Pipeline

### Stage 1: Single Source of Truth (`BRIEF.md` + `shotlist.json` + `cues.json`)
Before writing scene scripts, define structured timing files:
- **`shotlist.json`:** Ordered list of shots with exact `start_frame`, `end_frame`, `fps` (`30` default), camera lens (`28mm`–`105mm`), match-cut handoff screen coordinate (`world_to_camera_view`), and lighting mood.
- **`cues.json`:** Master BPM grid (e.g., `120 BPM` = `15 frames/beat` @ `30fps`) or `10ms` SciPy RMS vocal timestamps driving transitions, mechanical slams, and SFX transients.

### Stage 2: Modular `lib/` + `shots/` Procedural Scene Engineering
Split geometry, materials, and lighting builders cleanly from per-shot choreography:
- **`lib/materials.py`:** Reusable procedural PBR shaders (brushed brass, machined aluminum, Principled Volume fog/dust, glossy wet floor) **and** NPR shader nodes (3-band stepped Cel, screen-space halftones, paper grain bump).
- **`lib/geometry.py`:** Lathe profiles (`Screw` / bevel gears / optical loupes), beveled architectural bays, terrain/canyon spline extrusion, and `world_to_camera_view` framing checks.
- **6 Go-To Cinematic B-Roll Recipes:**
  1. **1-Frame Radial Silhouette Match-Cut:** Lock circular prop center + pixel radius at `shot_N.end` and `shot_N+1.start` for invisible object swaps (e.g. Gear → Radar → Iris → Wheel).
  2. **Exploded 3D Assembly Slam:** Displace sub-parts along normals inside a dark reflective studio bay (`emissive strip lights`), ease parts inward along cubic Bezier curves on musical slams.
  3. **Spline Chase + Volumetric Mist:** Camera tracking a procedural `BezierCurve` path through canyon/corridor geometry inside a low-density `Principled Volume` box lit by directional rim lamps (`3200K`–`5600K`).
  4. **Raytraced Mirror / Glass POV:** Angle a true `Metallic=1.0, Roughness=0.01` surface inside the edge of frame to catch off-screen movement behind the subject.
  5. **Desk Reveal Pull-Out:** Start tight inside an illustrated postcard, CRT display, or evidence map; pull smoothly backward to reveal it physically resting on a desk cutting mat beside studio props.
  6. **Brass Loupe Dive-Through:** Push camera through a modeled magnifying lens (`cutaway` or `IOR 1.52`) directly back into macro clockwork/code for seamless looping transitions.

### Stage 3: Single-GPU Execution & Hardware Safety
- Execute headless Blender renders (`blender --background --factory-startup --python shot_N.py`) **one shot at a time** via a sequential queue/lock.
- In Blender Python (`bpy`), configure EEVEE Next / EEVEE for clean `2048px` shadows, soft volumetric step rates, and AgX / Filmic color management before baking frames.

### Stage 4: Programmatic Exposure Audit + Visual Proof Gate
Run an automated NumPy/Pillow check on 3 hero frames per shot (`start`, `mid`, `end`) before encoding video:
- Verify **no > 2% clipped pure white pixels (`luma >= 252`)** unless intentional strobe flash.
- Verify **luma median & contrast spread** (avoid uniform grey washes or crushed `< 5` unreadable shadows).
- Inspect the rendered hero stills directly via `read_file` to confirm framing, silhouette readability, and directional lighting contrast.

### Stage 5: Deterministic Code Finishing & Broadcast Audio Master
- Assemble shot PNG sequences / WebGL captures via **Remotion** (`--concurrency=1 --gl=angle`) or **FFmpeg**, adding optional subtle film grain, `1f–4f` optical match-cuts, and clean scaling (`2160×3840` vertical or `3840×2160` horizontal `CRF 1` / `19` web).
- Sync score, beat foley (`cues.json`), and dialogue stems (`80 Hz` HPF, STFT de-essing, `acompressor`, `alimiter`) and run final two-step **broadcast loudness verification**:
  - Apply `-c:v copy -af "loudnorm=I=-14:TP=-1.3:LRA=11"` (`-ar 48000 -ac 2 -b:a 320k -movflags +faststart`) and verify final `input_i` in `-14.5..-13.5 LUFS` and `input_tp <= -1.0 dBTP`.

---

## Decision Rule: When Pure Code Is Enough vs. Scenario MCP

| Asset / Shot Type | Tool to Use | Credit Cost |
|---|---|---|
| Hard-surface props, gears, studios, canyons, rooms, monitors, cards, match-cuts, camera choreography | **Pure Code (`programmatic-3d-cinema` Skill: Blender `bpy` + Three.js + Remotion)** | **`$0` (`0` credits)** |
| Organic sculpted hero characters (360° Mazen, Mariya, Watchmaker, animals) or custom SFX foley | **Scenario MCP (`Rodin Gen-2/2.5` + `Gemini 3.0 Pro` + `ElevenLabs SFX`)** | Paid credits (once per reusable asset) |
| Photoreal live-footage V2V swaps | **Scenario MCP (`scenario-alter` + `Seedance 2.5` `480p` draft → `1080p`)** | Paid credits |
