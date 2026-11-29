# Procedural 10-Style 3D Character Walk Engine
> **Broadcast-Grade 9:16 Vertical Video (1080x1920 @ 30fps / 12.0s / 360 Frames)**  
> **Engine:** Three.js + Remotion + WebGL GLSL Post-Processing + Python DSP Audio

---

## 1. System Architecture

```
[3D Skeletal Mocap Rig] ───► [Decoupled Stepping (12fps/8fps)] ───► [10 GLSL Uber Shaders]
      (mannequin.glb)               (Spider-Verse Cadence)             (Every 36 Frames = 1.2s)
                                                                            │
                                                                            ▼
[Bilingual Remotion Root] ◄── [Bespoke DSP Audio Stems] ◄────── [1080x1920 ThreeCanvas]
  • Walk10Styles (EN)           • 120 BPM Synthwave Score         • PCF Soft Shadows
  • Walk10StylesAr (AR)         • 10 Tactile Micro-Foley Cues      • Anamorphic Flare Streak
                                • Google Flash TTS (Egyptian)      • Road-Aligned Sole Ripples
```

---

## 2. The 10 Procedural Style Presets (36 Frames / 1.2s Each)

| # | Style Preset | Visual Shaders & Lighting | Tactile Micro-Foley SFX | Prompt Telemetry Snippet |
| :-: | :--- | :--- | :--- | :--- |
| **01** | **BLUEPRINT CAD** | Cyan wireframe, isometric grid, dimension callouts | Vector laser chirp (45ms) | `"cyan technical blueprint, vector cad schematics, isometric grid"` |
| **02** | **TERMINAL ASCII** | Phosphor-green matrix character density stream | Mechanical typewriter relay snap (40ms) | `"monochrome phosphor ascii art, terminal cli matrix character stream"` |
| **03** | **RETRO PS1** | Low-poly flat shading, 240p dither, affine jitter | 8-bit power chime blip (60ms) | `"ps1 retro low poly 3d model, affine texture mapping, 240p dither"` |
| **04** | **SPIDER-VERSE 2.5D** | Halftone CMYK rosettes, stepped 12fps, chromatic shift | Comic paper snap / shutter pop (60ms) | `"spiderverse 2.5d comic book, dynamic halftone dots, chromatic snap"` |
| **05** | **CYBERPUNK NEON** | Emissive neon edges, additive bloom, xenon discharge | Xenon electrical arc zap (70ms) | `"cyberpunk neon glow, volumetric dark city, emissive edge lighting"` |
| **06** | **CHALKBOARD** | Charcoal slate texture, rough hand-drawn chalk lines | Slate chalk tap ping (50ms) | `"chalkboard rough chalk sketch, classroom slate, architectural sketch"` |
| **07** | **POP-ART COMIC** | High-contrast cel-shaded ink outlines, Ben-Day dots | CMYK ink stamp slap (70ms) | `"pop art comic roy lichtenstein, bold ink outlines, ben-day screen"` |
| **08** | **VOXEL / BRICK** | Procedural 3D cubic voxelization | Lego brick snap & click (80ms, dipped in AR) | `"voxel art 3d cubic characters, lego plastic brick assembly"` |
| **09** | **TACTILE CLAYMATION** | Stepped 8fps cadence, plasticine fingerprints, studio AO | Fading clay squelch & settle (850ms) | `"stop motion clay animation, claymation fingerprints, aardman studio"` |
| **10** | **CINEMATIC REALISM** | Glossy PBR metallic reflection, three-point lighting | Hollywood Anamorphic Lens Whip + Hero Slam (950ms) | `"photoreal cinematic 35mm film, anamorphic lens flare, three point lighting"` |

---

## 3. Core Technical Innovations

1. **Decoupled Stepping Architecture (`fr` vs `frame`):**
   * The character's mocap animation steps on the 2s or 3s (`fr = cfg.step ? Math.floor(frame / stepFrames) * stepFrames : frame`), giving authentic stop-motion / comic book tactile cadence.
   * Simultaneously, the Three.js camera rig (`CameraRig`) and world lights track at silky smooth **30fps**, producing the signature *Spider-Verse* cinematic contrast.
2. **Road-Relative 3D Geometry:**
   * Runway rotated by $\theta = 1.0\text{ rad}$ ($57.3^\circ$). All objects, sole ripples, and dashes calculate road-space with:
     $$\vec{P} = \text{along}(\text{forwardOffset}, \text{lateralOffset}, y)$$
     $$\text{rotation} = \left[-\frac{\pi}{2}, 0, -\text{FACING}\right]$$
3. **Anti-Aliased High-Contrast Typography:**
   * Prompt snippet container rendered with native `'Consolas', 'Segoe UI', system-ui, sans-serif` at `fontWeight: 700` and `27px` to eliminate Windows Courier New typewriter artifacts.
   * Studio header line localized for Arabic with `isArabic` support:
     $$\text{استوديو حرفين و لكن // حركة إجرائية}$$
     boosted to `27px` Tajawal bold typography with clean RTL alignment.
4. **Bespoke DSP Audio Pipeline (`scripts/mix_walk10_master.py`):**
   * 120 BPM driving synthwave score with automatic $-8\text{ dB}$ sidechain ducking under voiceover.
   * 10 style-specific diegetic micro-foley cues (zero repetitive whooshes).
   * Voxel SFX intelligently dipped by $-22\text{ dB}$ during the Arabic voiceover delivering *"حرفين"*.
   * Native Egyptian colloquial voiceover generated via Google Gemini Flash TTS (`gemini-3.8-flash-tts`).

---

## 4. Reusable Agent Skill Blueprint

This pipeline is engineered to be packaged directly into a standalone agent skill (`procedural-motion-reel`) with:
* `SKILL.md` (Workflow orchestrator, style catalog, shader parameters)
* `scripts/` (Audio mixer, batch renderer, Poly Haven asset ingest)
* `components/` (Three.js rig, GLSL shaders, HUD overlay)
