---
name: walk10-styles-engine
description: Build and render a 12-second (360 frames @ 30fps, 9:16 1080x1920) procedural 3D shader showcase in Remotion + React Three Fiber + custom GLSL post-processing — switching a single skinned GLB walk loop (mannequin.glb Walk_Loop) across 10 radically distinct visual aesthetics (Blueprint CAD, Terminal ASCII, PS1/PS2 Retro, Spider-Verse 2.5D, Cyberpunk Neon, Chalkboard Sketch, Pop-Art Comic, Voxel/Brick Grid, Tactile Claymation, and Cinematic Studio 3D) with zero manual keyframes, variable stop-motion frame-stepping, harmonic camera rigs, foot-contact rings, and a locked HUD overlay.
allowed-tools: Read, Write, Edit, run_command
---

# Walk 10 Styles Engine Skill
## *Single Skinned Walk Loop → 10 Procedural GLSL Worlds (`Walk10Styles` Standard)*

> **Mission:** Drive one deterministic `Walk_Loop` character clip through **10 completely different render pipelines** in `12.0s` (`36 frames` / `1.2s` per style at `30fps`, `1080×1920` vertical `9:16`) using **Remotion + Three.js + React Three Fiber + one Uber GLSL `ShaderPass`** — with zero AI video drift and zero manual timeline keyframes.

---

## 1. Core Architecture (4 Files, 1 Render Loop)

| Layer | Workspace File | Responsibility |
|---|---|---|
| **3D Composition & Uber GLSL** | `remotion_studio/walk3d/Walk10Styles.tsx` | Loads `models/mannequin.glb`, swaps PBR/toon/wire/glow materials per style, drives infinite treadmill world & street lamps, runs `EffectComposer` + `UBER` fragment shader pass, overlays vignette, SVG film grain, and style-slam flash. |
| **Style Catalog & Metadata** | `remotion_studio/styles_reel/StyleShaders.tsx` | Exports `STYLES_CATALOG` (`id`, `indexStr`, `name`, `subtitle`, `promptSnippet`, `paletteColor`) in the exact `0..9` order indexed by `CFG[]`. Also contains 2D Canvas renderers for pure procedural fallback reels. |
| **Kinetic Telemetry HUD** | `remotion_studio/styles_reel/StyleHUDOverlay.tsx` | Rock-solid 10-segment progress rail, studio badge (EN & RTL Arabic modes), index counter, left-accent headline card, clean unobstructed center viewport, and bottom prompt/engine readout. |
| **Remotion Entry** | `remotion_studio/index.tsx` | Registers `Walk10Styles` (`audio/walk10_master_en.wav`) and `Walk10StylesAr` (`audio/walk10_master_ar.wav`, `isArabic: true`) at `1080×1920`, `30fps`, `WALK10_DURATION = 360`. |

---

## 2. Exact 10-Style Specification (`CFG[]` Index Order)

Each style holds for `FRAMES_PER_STYLE = 36` frames (`1.2s` @ `30fps`), cycling through `3` camera presets (`low hero`, `side tracking`, `worm's-eye wide`) with smooth harmonic sway (`Math.sin`) and zero sawtooth jumps.

| # | Style (`STYLES_CATALOG`) | Char Material | Step FPS | Pixel | Key GLSL / Post Technique |
|---|---|---|---|---|---|
| `0` | **Blueprint CAD** | `wire` (`#00e5ff`) | `30` (smooth) | `1` | Sobel edge detection (`w=1.5`) + cyan ramp + `48px` drafting grid + wireframe box buildings. |
| `1` | **Terminal ASCII** | `metal` | `30` (smooth) | `1` | `14px` cell quantization sampling a 10-glyph `CanvasTexture` atlas (`" .:-=+*#%@"`) + green phosphor CRT scanlines. |
| `2` | **PS1 / PS2 Retro** | `flat` (`flatShading`) | `15fps` | `5` | `5px` pixelation + ordered hash dither + 7-level color quantization + saturation boost (`1.15`). |
| `3` | **Spider-Verse 2.5D** | `toon` (`3`-band nearest) | `12fps` | `1` | `2.5px` RGB chromatic split + 5-level posterize + 45°-rotated Ben-Day halftone dots in shadows (`L <= 0.5`). |
| `4` | **Cyberpunk Neon** | `glow` (emissive `2.2`) | `30` (smooth) | `1` | 12-tap dual-radius radial bloom (`10px` + `26px`) over reflective floor (`roughness: 0.2`, `metalness: 0.6`). |
| `5` | **Chalkboard Sketch** | `toon` (`3`-band nearest) | `12fps` | `1` | Sobel outline (`w=1.2`) + 12fps animated grain thresholded into cream chalk over dark slate. |
| `6` | **Pop-Art Comic** | `toon` (`3`-band nearest) | `12fps` | `1` | Lichtenstein 4-color quantization + `3.2px` Sobel jet-black ink outline + enlarged `11px` 45° Ben-Day dots in midtones. |
| `7` | **Voxel / Brick Grid** | `flat` (`flatShading`) | `30` (smooth) | `14` | `14px` cubic block quantization + beveled top-left highlight / bottom-right shadow per cell + solid continuous runway rails. |
| `8` | **Tactile Claymation** | `clay` (`roughness: 0.95`) | `8fps` | `1` | Sinusoidal fingerprint ridge modulation + `3px` micro-grain + warm terracotta tint grading. |
| `9` | **Cinematic Studio 3D** | `metal` (`metalness: 1.0`) | `30` (smooth) | `1` | Radial RGB aberration (`0.006`) + 8-tap specular bloom + cool-shadow / warm-highlight film grade. |

*Global post-pass finishing:* ACES Filmic tone mapping (`uExposure`) → gamma `1/2.2` → horizontal anamorphic lens flare streak across specular highlights (`> 0.74`) → radial vignette (`0.55`) → animated SVG `feTurbulence` film grain (`opacity: 0.2`, `overlay`).

---

## 3. Non-Negotiable Engineering Invariants

1. **Deterministic Time Only (Zero `useFrame` Delta Drift):** Always call `mixer.setTime(fr / fps)` inside `useLayoutEffect`, never `mixer.update(delta)`. Wrap asset loading (`GLTFLoader`) in `delayRender()` / `continueRender()` / `cancelRender()`.
2. **Stop-Motion Stepping on Character Only:** Quantize **only** the mannequin pose time (`stepFrames = fps / cfg.step`, `fr = Math.floor(frame / stepFrames) * stepFrames`) for `PS2 (15fps)`, `Spider-Verse (12fps)`, `Chalkboard (12fps)`, `Pop-Art (12fps)`, and `Clay (8fps)` — keep the **camera smooth at `30fps`** for that authentic feature-film feel.
3. **Z-Fighting-Free Treadmill World:** Elevate runway dashes cleanly above `y = 0` (`0.022`, `0.025`, `0.028`) with `depthWrite={false}`, wrap coordinates modulo `LOOP_LEN = 36`, and sync subtle shoe-contact rings (`phase: 0.40s` left, `1.07s` right across the `1.333s` / 40-frame mocap loop).
4. **Clean Center Viewport:** Keep the HUD top card and bottom terminal strictly pinned to top/bottom margins — zero text or reticles ever cross the walking character silhouette.
5. **Transition Polish Without Jitter:** Use a crisp 2-frame `screen`-blend palette flash (`opacity: 0.45 → 0.18`) on each style cut with `uGlitch = 0` so cuts punch cleanly with zero screen tearing.
6. **Hardware-Safe Shadows & Env:** Pair `RoomEnvironment` via `PMREMGenerator` for convincing metallic reflections (`Terminal ASCII`, `Cinematic 3D`) with a single `2048×2048` directional shadow map (`shadow-bias={-0.0004}`).

---

## 4. Minimal Starter Pattern (`Uber ShaderPass`)

```tsx
const rt = new THREE.WebGLRenderTarget(size.width, size.height, {
  type: THREE.HalfFloatType,
  samples: 4,
});
const composer = new EffectComposer(gl, rt);
composer.addPass(new RenderPass(scene, camera));
const pass = new ShaderPass(UBER);
pass.uniforms.uAtlas.value = asciiAtlasTexture; // 160x16 CanvasTexture: " .:-=+*#%@"
composer.addPass(pass);

// Inside useFrame(..., priority = 1):
pass.uniforms.uMode.value = cfg.mode;       // 0..9 style switch
pass.uniforms.uTime.value = frame / fps;    // deterministic clock
pass.uniforms.uPixel.value = cfg.pixel;     // 1, 5, or 14
pass.uniforms.uExposure.value = cfg.exposure;
composer.render();
```

---

## 5. Single-GPU Render Command (`1080×1920`, `30fps`)

Always render sequentially on Windows (`--concurrency=1 --gl=angle`) so Chromium WebGL handles never crash or race:

```powershell
# English Master (12.0s / 360 frames)
npx remotion render remotion_studio/index.tsx Walk10Styles out/walk10_styles_en_master.mp4 --width=1080 --height=1920 --concurrency=1 --gl=angle

# Arabic RTL Master (same 3D scene, Arabic HUD + VO)
npx remotion render remotion_studio/index.tsx Walk10StylesAr out/walk10_styles_ar_master.mp4 --width=1080 --height=1920 --concurrency=1 --gl=angle
```

**Fast QA Gate Before Publishing:** Extract 1 frame per style (`f = 18, 54, 90, ..., 342`) with `npx remotion still` or FFmpeg and verify clean leg/foot contact, legible HUD contrast, zero clipped highlights, and crisp style-slam transitions.

---

## 6. How to Reuse This Skill With Your Own Character

1. Drop any rigged `.glb` with a looping `Walk_Loop` animation clip into `public/models/mannequin.glb` (or update the clip name in `Mannequin`).
2. Swap your `120 BPM` beat-locked soundtrack (`public/audio/walk10_master_en.wav`), keeping `FRAMES_PER_STYLE = 36` (`1.2s` cuts) or retuning to `15` / `30` frames per beat.
3. Add or remix styles in **two paired spots**: append one metadata entry to `STYLES_CATALOG` in `StyleShaders.tsx` and one matching entry + `else if (isMode(10.0))` branch in `Walk10Styles.tsx`.
4. To adapt this into a **YouTube Shorts / Reels portfolio piece**, link directly to the live showcase card (`https://www.goodbrains.pro/studio#video-walk10-styles`).

---

## Key Workspace References

- `remotion_studio/walk3d/Walk10Styles.tsx` — Main 3D composition, `CFG[]`, `UBER` GLSL shader, `Mannequin`, `World`, `CameraRig`
- `remotion_studio/styles_reel/StyleShaders.tsx` — `STYLES_CATALOG` metadata + pure-2D Canvas style fallbacks
- `remotion_studio/styles_reel/StyleHUDOverlay.tsx` — Top progress rail, EN/AR badge, headline card, bottom terminal
- `remotion_studio/index.tsx` — `Walk10Styles` & `Walk10StylesAr` Remotion composition registrations
- `public/models/mannequin.glb` — Skinned `Walk_Loop` character mesh
