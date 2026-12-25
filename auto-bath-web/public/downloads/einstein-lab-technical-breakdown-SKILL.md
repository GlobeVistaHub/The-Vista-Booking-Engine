---
name: einstein-lab-technical-breakdown
description: Architect, script, render, and ship 9:16 4K programmatic 3D pipeline-breakdown shorts starring the GLSL normal-map relit clay Einstein performer inside an IOR 1.77 darkroom portal—combining WaveB 30fps syllable lip-sync, eye-band isolated blinking, PCHIP splines, Blender Cycles/EEVEE multi-world camera racks, single-GPU Remotion rendering, Lanczos 2:1 1080p supersampling, -14.7 LUFS mastering, and goodbrains.pro/studio + YouTube Shorts publishing.
allowed-tools: Read, Write, Edit, run_command
---

# Einstein Lab Technical Breakdown Skill
## *The 4-Living-Worlds Blender-to-Remotion 4K Architecture (`EinsteinLabEp01` Standard)*

> **Mission:** Convert deep technical engineering pipelines (Blender BPY / Cycles / EEVEE + Python SciPy DSP + Three.js GLSL + Remotion 4.0) into high-retention `55–60s` vertical (`9:16`) explainer reels starring clay Einstein in an optical darkroom portal—and ship every asset atomically to YouTube Shorts and `goodbrains.pro/studio`.

---

## 1. Non-Negotiable Visual & Audio Invariants

1. **Neutral Clay Skin Integrity:** Keep neutral clay lighting on base cutouts; apply all moody amber/cyan portal & screen-cast bounces via the WebGL **camera-space Sobel normal-map Fresnel shader** (`EinsteinVolumetricPerformer.tsx`). Never bake dark tan/orange washes into source pose textures.
2. **Eye-Band Isolated Blinking (Zero Jaw-Bite Bug):** Keep `uDiffuse` strictly locked to the live mouth viseme texture (`_closed`, `_mid`, or open base), and composite `uBlinkTex` **only across the eye/lid UV band** (`vUv.y` `0.535..0.695`). Suppress blinking near the end of the timeline (`rawFrame < durationInFrames - 12`) so loops never blink-glitch on the final frame.
3. **30fps Syllabic Lip-Sync (Match WaveB Cadence):** Sample `EINSTEIN_LAB_MOUTH_RMS[frame]` once per `30fps` frame (`3`-frame moving average normalized `0..1`, thresholds `< 0.14` closed / `< 0.44` mid / `>= 0.44` wide open). Verify zero non-zero frames (`>= 0.14`) across >2-frame speech pauses and `0.0` post-CTA silence.
4. **Portal Cutout & Contour Drop Shadow:** Place `drop-shadow(0 14px 20px rgba(3, 6, 12, 0.90))` **outside** `<clipPath>` (`0.755` portal horizon) with tight front lip masking (`72% → 75%`) so extended props/hands (`pose6_present`) cast clean natural shadows over the portal bezel with zero flat clipping or yellow smear.
5. **Prop Continuity Across Stages:** Never drop held props mid-beat (e.g., lock `Stage 2` to **`pose4 → pose4`** so the brass loupe stays in Einstein's hand cleanly through the entire Cycles inspection sequence).
6. **Clean Backdrop Hierarchies (Zero Template Clutter):** Keep optical darkroom `IOR = 1.77` caustics (`EinsteinLabAmbienceShader.tsx`), bright `10ms` VO oscilloscope (`oscVocal`), and softened (`opacity={0.30}`) Bezier seesaw/spline rails (`EinsteinLabSpatialBackdrop.tsx`); skip noisy vertical scanline sweeps.
7. **Zero AI Repetition on Cover Thumbnails:** Feature hero 3D technical geometry (e.g., `EinsteinLabThumbVert` / `EinsteinLabThumbWide` CAD X-Ray ↔ Cycles `IOR = 1.77` Clock Explosion) on the cover rather than repeating the host portrait.

---

## 2. Proven 4-Stage Pipeline Architecture (`57.60s` @ `30fps` / `1,728` frames)

| Segment | Performer Pose | Visual Architecture & Camera Grammar | Audio & SFX Layer |
|---|---|---|---|
| **Hook + Stage 01** | `pose1_shock` → `pose2_point` → `pose3_inspect` | Problem contrast (`20×` melted AI retries) → `curl_page(u, bend=0.42)` Bezier deformation + Fritsch-Carlson monotone `PCHIP` lens glide (`56mm → 66mm`, `f/3.0`, `0.00px` overshoot). | Bright VO (`-14.7 LUFS`, zero `200–500 Hz` boxy crests), look-ahead bed ducking (`mk_digital_clouds.mp3`), punchy `stage1` hit. |
| **Stage 02** | `pose4_loupe` → `pose4_loupe` (locked) | Single-pass CAD laser curtain (`84% → 0%`) revealing Cycles PBR copper Qi coil & `IOR = 1.77` sapphire watch gears spinning proportionally to `10ms` SciPy bandpass transients; closes once (`0% → 100%`) at `beatDur - 9` (`00:31.22`) into damped mechanical shutter whip + emerald flash across Stage 3 entry. | `stage2` hit + subtle shutter snap into Stage 3. |
| **Stage 03** | `pose5_eureka` | Full `460`-frame (`frame_0000..frame_0459`) Blender 5.2 `EEVEE` 3D Cinema Camera Rack riding an emerald `PCHIP` spline past 4 live portals (**Hoodie → Oud → Watch → Espresso**) onto the open candlelit spread with soft Gaussian warm-gold bevel glow (`closing_clean/`). | Word-synced cues + low-gain tactile camera-whip `whoosh` / `ui_pop` foley per portal swing (`0.16–0.20` gain). |
| **CTA Tunnel** | `pose6_present` | Persistent GPU `translate3d + scale` (`1100 / (1100 - z)`) 3-card Z-depth emerge that locks dead-still on arrival, with `+15f` delayed `GOODBRAINS.PRO/STUDIO` badge and clean `goodbrains.pro.` end subtitle cue (exact spoken phonetic pronunciation). | `cta` hit → clean post-CTA decay tail (`RMS = 0.0`). |

---

## 3. Single-GPU Render, Verification & Dual-Resolution Pipeline

Always respect Windows single-GPU stability (never run concurrent Chromium/Blender GPU renders):

1. **Blender Stage 3 Rack (`render_stage3_3d_camera_rack.py`):**
   - Run headless sequentially (`blender --background --factory-startup`), pack all `460` frames (`frame_0000..frame_0459`), and verify `public/footage/stage3_3d_rack.mp4` mirrors identically to `scratch/einstein_lab_public/footage/stage3_3d_rack.mp4`.
2. **Remotion Studio Preview & Check:**
   - Start Studio with `--public-dir=scratch/einstein_lab_public --concurrency=1`; inspect hero transition frames (`stage1`, `stage2` laser close, `stage3` gold bevel, `cta` hand contour) via `read_file`.
3. **4K Master + 2:1 Lanczos `1080p` Supersample + Audio Check:**
   ```powershell
   $env:REMOTION_TMP = "e:\Projects\the-vista_booking_engine\remotion-tmp\lab"
   npx remotion render remotion_studio/index.tsx EinsteinLabEp01 out/Einstein_Lab_Breakdown_4Worlds_4K.mp4 --width=2160 --height=3840 --scale=2 --concurrency=1 --gl=angle --public-dir=scratch/einstein_lab_public
   ```
   - Downsample cleanly to web/mobile master using FFmpeg `scale=1080:1920:flags=lanczos` with `-c:a copy`.
   - Extract final verification frames from the **actual rendered MP4** (`ffmpeg -ss 57.4 -i out/Einstein_Lab_Breakdown_4Worlds_4K.mp4 -frames:v 1`) and inspect visually with `read_file`.
   - Render cover stills: `EinsteinLabThumbVert` (`1080×1920`) and `EinsteinLabThumbWide` (`1280×720`).

---

## 4. `goodbrains.pro/studio` & YouTube Shorts Publishing Checklist

Whenever shipping a new episode (`auto-bath-web`):

1. **Reverse-Chronological Arrangement:** Inside [StudioClient.tsx](file:///e:/Projects/the-vista_booking_engine/auto-bath-web/src/app/studio/StudioClient.tsx), place all vertical breakdown reels **exclusively under `OMNICHANNEL PIPELINE // 9:16 MOBILE ARCHITECTURE` (`Vertical Social Campaigns & Generative Systems`) in newest-first chronological order** (`09 → 08 → 07 → ... → 01`), keeping `Commercial Spot 01 & 02` (2.39:1 landscape) above the 9:16 section.
2. **Media + JSON-LD Sync:**
   - Copy supersampled `1080p` MP4 to `auto-bath-web/public/` and poster/OG stills (`1280×720` / `1080×1920`) to `auto-bath-web/public/images/studio/`.
   - Add matching `VideoObject` schema in [page.tsx](file:///e:/Projects/the-vista_booking_engine/auto-bath-web/src/app/studio/page.tsx) with `contentUrl`, `embedUrl`, and `sameAs`.
   - Stage **only** the episode's `auto-bath-web/` files (never commit unrelated root scratch/WIP files), run `Push-Location auto-bath-web; npx tsc --noEmit; Pop-Location`, commit, and `git push origin main`.
3. **YouTube Package:** Deliver search-first title (`three js` + `remotion` + `blender python`), `<500` character tag list, deep-linked description (`https://www.goodbrains.pro/studio#einstein-lab-4worlds`), and `"PIPELINE"` pinned comment; wire the live Shorts URL back into the card CTA + `VideoObject` immediately after upload.

---

## Key Workspace References

- **Compositions & Performers:** `remotion_studio/youtube/EinsteinLab/` (`EinsteinLabBreakdownReel.tsx`, `EinsteinVolumetricPerformer.tsx`, `EinsteinLabSpatialBackdrop.tsx`, `EinsteinLabAmbienceShader.tsx`, `EinsteinLabThumbnail.tsx`, `einsteinLabCues.ts`)
- **Stage & Audio Builders:** `scratch/build_einstein_lab_audio.py`, `scratch/prepare_einstein_lab_6poses.py`, `scratch/build_stage3_sources.py`, `scratch/render_stage3_3d_camera_rack.py`
- **Portal Destination:** `auto-bath-web/src/app/studio/StudioClient.tsx` & `auto-bath-web/src/app/studio/page.tsx`
