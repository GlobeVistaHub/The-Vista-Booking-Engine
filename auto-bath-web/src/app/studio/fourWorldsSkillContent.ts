export interface FourWorldsSkillStep {
  step: string;
  title: string;
  body: string;
  snippet: string;
}

export const FOUR_WORLDS_SKILL_META = {
  slug: "four-living-worlds-pipeline",
  fileName: "four-living-worlds-pipeline-SKILL.md",
  targetPath: ".agent/skills/four-living-worlds-pipeline/SKILL.md",
  compatibility: "Claude Code · Antigravity IDE · Cursor · Blender 5.2 · Remotion 4.0",
  summary:
    "Drop-in deterministic 3D pipeline skill replacing melted generative video retries with Python PCHIP camera splines, Blender Cycles IOR 1.77 watch refraction, SciPy 10ms audio gears, 460-frame EEVEE motion-control racks, and Three.js/Remotion 4K finishing.",
} as const;

export const FOUR_WORLDS_SKILL_STEPS: FourWorldsSkillStep[] = [
  {
    step: "01",
    title: "Save SKILL.md into your project",
    body: "Drop four-living-worlds-pipeline-SKILL.md into your coding agent skills folder (.agent/skills or .claude/skills).",
    snippet: ".agent/skills/four-living-worlds-pipeline/SKILL.md",
  },
  {
    step: "02",
    title: "Trigger the 4-Stage Pipeline",
    body: "Ask Claude Code or Antigravity to scaffold your PCHIP dive splines, Blender Cycles/EEVEE scenes, and 10ms SciPy RMS audio sync.",
    snippet:
      "Use @four-living-worlds-pipeline to build a 9:16 3D magazine-dive commercial with PCHIP camera curves and Cycles refraction.",
  },
  {
    step: "03",
    title: "Render Single-GPU 4K & Master Audio",
    body: "Serialize Remotion WebGL capture (--concurrency=1), downsample 2:1 via Lanczos, and verify -14.7 LUFS broadcast loudness.",
    snippet:
      "npx remotion render remotion_studio/index.tsx EinsteinLabEp01 out/Master_4K.mp4 --width=2160 --height=3840 --scale=2 --concurrency=1 --gl=angle",
  },
];

export const FOUR_WORLDS_SKILL_MARKDOWN_RAW = `---
name: four-living-worlds-pipeline
description: Build zero-credit deterministic 4-world 3D product commercials and candlelit magazine dive-throughs in pure code using Python (NumPy, Pillow, SciPy PCHIP & 10ms DSP), Blender 5.2 (BPY, Cycles IOR 1.77, EEVEE camera rack), Three.js GLSL, and Remotion 4.0.
allowed-tools: Read, Write, Edit, run_command
---

# 4 Living Worlds Pipeline Skill ($0 AI Video Generator Architecture)

> **Mission:** Replace prompt-melted AI video retries with a deterministic 4-stage Blender + Python + Three.js + Remotion pipeline that flies seamlessly across multiple photoreal 3D worlds in one unbroken camera path—plus interactive WebGL presenter support.

---

## Core Architectural Invariants

1. **Monotone \`PCHIP\` Camera Splines (\`0.00px\` Overshoot):** Never use cubic Bezier or Catmull-Rom splines for high-magnification dive-throughs; use Fritsch-Carlson monotone piecewise cubic Hermite interpolation (\`scipy.interpolate.PchipInterpolator\`) across position, rotation, and focal length (\`56mm -> 66mm\`, \`f/3.0\` DoF) so lenses glide into macro targets without rebound jitter.
2. **Mathematical Curl + 3D UV Grid Calibration (\`export_portal_grid.py\` + \`apply_paper_grade\`):** Deform printed editorial spreads mathematically (\`curl_page(u, bend=0.42)\`), export screen-space portal lattice grids per frame (\`map_coordinates\`), and match native 3D render percentile tone curves (\`luts\` + \`sigma=56.0\` spatial luminance balance) into the paper window—preserving specular highlights (\`>= 230\` luma) instead of washing them flat.
3. **Cycles Optical Physics + \`10ms\` Audio-Driven Gears:** Model domed watch crystals with real \`IOR = 1.77\` sapphire dispersion, anodized copper Qi coils, and Grade-5 Titanium geometry; drive escapement gear rotation proportionally to \`10ms\` SciPy bandpass RMS transients (\`build_v2_audio.py\`) so mechanical movement snaps dynamically to percussive beats.
4. **Sequential Blender Motion Control + Look-Dev Compositing (\`render_stage3_3d_camera_rack.py\`):** Fly a single articulated \`EEVEE\` camera rig along an emerald \`PCHIP\` rail past 4 live product portals (**Streetwear Hoodie -> Amber Oud -> Titanium Watch -> 9-Bar Espresso**) onto the candlelit magazine spread framed with soft Gaussian warm-gold bevel glow (\`closing_clean/\`).
5. **Single-GPU Remotion + \`-14.7 LUFS\` Soundstage:** Serialize all GPU renders (\`--concurrency=1 --gl=angle\`), drive presenter relighting via camera-space Sobel normal-map Fresnel shaders + eye-band isolated blinking (\`vUv.y 0.535..0.695\`), lock \`30fps\` syllable visemes, downsample \`4K -> 1080p\` via \`lanczos\`, and master audio to \`-14.7 LUFS / -1.3 dBTP\`.

---

## Stage-by-Stage Production Blueprint

### Stage 01 — Editorial Assets, Curl & \`PCHIP\` Camera Spine
- Render crisp typography & archival metallic seals via headless Chrome + Pillow (\`build_page1_textures.py\`..\`build_spread5_textures.py\`).
- Compute smooth monotone \`PchipInterpolator\` camera keyframes between open magazine spreads and dive portals (\`56mm -> 66mm\`, \`f/3.0\`).
- Sample deformed page quads via bicubic \`scipy.ndimage.map_coordinates\` with sub-pixel lock (\`_best_shift_subpx\`) for zero-seam transitions.

### Stage 02 — Cycles \`IOR = 1.77\` Sapphire & SciPy Audio Gears
- Run Blender Cycles exploded macro passes (\`render_shot3_watch.py\`) revealing recessed titanium chassis, coiled copper Qi induction rings, and \`IOR = 1.77\` sapphire optics.
- Extract \`10ms\` (\`100 Hz\`) RMS envelopes via SciPy signal filtering so gear teeth, aperture blades, and CAD laser wipes accelerate and lock directly to the audio score (\`-14.7 LUFS\`).

### Stage 03 — 4-World \`EEVEE\` Camera Rack & Candlelit Magazine Spread
- Render \`460\` frames (\`frame_0000..frame_0459\`) of the continuous titanium camera rig passing the 4 product portals (\`render_stage3_3d_camera_rack.py\`), composited seamlessly with soft Gaussian warm-gold edge illumination (\`build_stage3_sources.py\`).
- Layer low-gain (\`0.16..0.20\`) tactile \`whoosh\` / \`ui_pop\` transients synced frame-for-frame to each portal pass.

### Stage 04 — WebGL Relighting, Remotion Assembly & Dual-Res Export
\`\`\`powershell
$env:REMOTION_TMP = "e:\\Projects\\the-vista_booking_engine\\remotion-tmp\\lab"
npx remotion render remotion_studio/index.tsx EinsteinLabEp01 out/Master_4K.mp4 --width=2160 --height=3840 --scale=2 --concurrency=1 --gl=angle
ffmpeg -y -i out/Master_4K.mp4 -vf "scale=1080:1920:flags=lanczos" -c:v libx264 -crf 17 -preset slow -pix_fmt yuv420p -c:a copy -movflags +faststart out/Master_1080p.mp4
\`\`\`
- Verify spot frames directly from the encoded \`4K\` MP4 before publishing, and wire \`VideoObject\` schema (\`embedUrl\` + \`sameAs\` + poster/OG stills) to \`/studio\`.
`;
