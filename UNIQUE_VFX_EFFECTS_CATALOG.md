# 🎬 GOODBRAINS STUDIO — UNIQUE VFX & SIGNATURE MOTION CATALOG
> **The Living Vault of Cinematic Micro-Interactions, Transitions & Visual Physics**  
> *Every time we spot or architect a breakthrough visual effect, it is broken down, codified, and cataloged here for drop-in deployment across GoodBrains commercials and Remotion pipelines.*

---

## ⚡ EFFECT #01: The Vertical Pixel-Sort Luma Slit-Scan Wipe
* **Aesthetic Identity:** Holographic Silhouette Deconstruction / Cyber-Scanline Transition
* **Signature Appearance:** Seen in Beeble AI (*SwitchX 3.0* by Rourke Sefton-Minns)
* **Best Used For:** 
  * Character environment swaps (e.g., bedroom $\to$ cinematic desert)
  * Fast-snap typography reveals with heavy neo-grotesque type
  * High-velocity 30s commercial beat-drops and mindset shifts

---

### 🔬 1. Visual Anatomy & Physical Behavior

```
[ Frame 0 - 2 ] ──► [ Frame 3 - 4 ] ──────────────────────► [ Frame 5 - 6 ]
  Clean Plate         Max Vertical Slit-Scan (Peak Beat)       Clean Target Plate
  (Real World)        • Silhouette Y-axis Pixel Streaks        (3D Environment / Text)
                      • Chromatic Aberration (RGB Shift)       • Phosphor Bloom Settle
                      • Luma Threshold Extraction              • Zero Lingering Trails
```

1. **Luma Threshold Masking:** The effect operates strictly on high-luminance pixels and character contours, leaving background shadows intact.
2. **Directional Vertical Smear:** Pixels are mathematically pulled downward and upward along the Y-axis (`uv.y \pm \text{noise}`), creating fine laser-thin column streaks.
3. **The Micro-Snap (Exponential Easing):** The entire visual rupture lasts only **4 to 6 frames (under 0.25 seconds)**. It does not linger or drag; it hits like an electrical spark on the audio transient.

---

### 💻 2. Remotion (React & Canvas) Implementation Blueprint

```typescript
// src/vfx/VerticalPixelSortWipe.tsx
import React, { useRef, useEffect } from 'react';
import { useCurrentFrame, useVideoConfig, spring, interpolate } from 'remotion';

interface PixelSortProps {
  triggerFrame: number;
  threshold?: number; // 0 to 255
  maxStreakHeight?: number;
}

export const VerticalPixelSortWipe: React.FC<PixelSortProps> = ({
  triggerFrame,
  threshold = 180,
  maxStreakHeight = 120,
}) => {
  const frame = useCurrentFrame();
  const { fps, width, height } = useVideoConfig();
  const canvasRef = useRef<HTMLCanvasElement>(null);

  // Snappy exponential spring curve for sub-second impact
  const progress = spring({
    frame: frame - triggerFrame,
    fps,
    config: {
      damping: 10,
      mass: 0.35,
      stiffness: 240,
    },
  });

  const streakMultiplier = interpolate(
    progress,
    [0, 0.4, 1],
    [0, 1, 0] // Surges up to 100% on frame 3, snaps back to 0 on frame 6
  );

  useEffect(() => {
    const canvas = canvasRef.current;
    if (!canvas || streakMultiplier <= 0.01) return;
    const ctx = canvas.getContext('2d');
    if (!ctx) return;

    const imgData = ctx.getImageData(0, 0, width, height);
    const data = imgData.data;

    // Scan vertical columns
    for (let x = 0; x < width; x += 2) {
      for (let y = 0; y < height; y++) {
        const i = (y * width + x) * 4;
        const brightness = (data[i] + data[i + 1] + data[i + 2]) / 3;

        if (brightness > threshold) {
          const streakLen = Math.floor(streakMultiplier * maxStreakHeight * Math.random());
          for (let s = 1; s <= streakLen && (y + s) < height; s++) {
            const targetI = ((y + s) * width + x) * 4;
            data[targetI] = data[i];         // R
            data[targetI + 1] = data[i + 1]; // G
            data[targetI + 2] = data[i + 2]; // B
            data[targetI + 3] = 255;         // Alpha
          }
        }
      }
    }
    ctx.putImageData(imgData, 0, 0);
  }, [frame, streakMultiplier, width, height, threshold, maxStreakHeight]);

  return (
    <canvas
      ref={canvasRef}
      width={width}
      height={height}
      style={{
        position: 'absolute',
        top: 0,
        left: 0,
        pointerEvents: 'none',
        filter: streakMultiplier > 0.2 ? 'drop-shadow(0 0 8px rgba(0,255,200,0.6))' : 'none',
      }}
    />
  );
};
```

---

### 🎛️ 3. DaVinci Resolve (Fusion) Node Flow

```
[ MediaIn 1 (Source) ] ──► [ Matte / Luma Keyer ]
                                 │
                                 ▼
                     [ Directional Blur (90° Vertical) ]
                                 │
                                 ▼
                        [ Displace (Noise) ]
                                 │
                                 ▼
                    [ Lens Aberration (RGB Split) ] ──► [ Merge ] ──► [ MediaOut ]
```

* **Directional Blur:** Angle $= 90.0^{\circ}$, Length animated from $0.00 \to 0.25 \to 0.00$ over 5 frames.
* **Prism / Aberration:** Red/Cyan separation $+3\text{ pixels}$ at peak impact.

---

### 🏷️ 4. Audio Pairing & Foley Synchronization
* **Sound Design Anchor:** High-velocity electrical zap + low-frequency sub-boom (80 Hz punch) + brief tape-stop filter sweep.
* **Why it works:** The auditory "pop" sells the visual speed; without foley, the glitch feels like an artifact; with foley, it feels like high-budget sci-fi magic.

---
*Catalog maintained by GoodBrains Creative Technology.*

---

## 🏺 EFFECT #02: The Tactile Clay-Snap Morph (GoodBrains Proprietary)
* **Aesthetic Identity:** Physical Stop-Motion Dough Deformation & Elastic Snap
* **Target Identity:** GoodBrains.pro 3D Stylized Claymation (Episodes 1 & 2 and commercial hooks)
* **Visual Anatomy:**
  * An object, character prop, or 3D letter doesn't morph via a flat digital dissolve.
  * For 2 frames, a virtual thumb indentation presses into the geometry (normal map displacement + clay fingerprint micro-creases).
  * On frame 3, the tension releases like elastic polymer clay and snaps into the new prop or title on a crisp snare/kick transient.
* **Remotion / Three.js Implementation:** 
  * Animated morph target blending with stepped frame interpolation (held for 2 frames to simulate authentic 12fps/24fps stop-motion cadence).
  * High-frequency noise normal map modulating clay surface roughness ($0.75 \to 0.90$).

---

## 🌊 EFFECT #03: The Acoustic-Reactive Sub-Surface Ripple
* **Aesthetic Identity:** Procedural Waveform Shockwave across Clay / Porcelain Surfaces
* **Target Identity:** High-Velocity Voiceover Commercials & Episode Punchlines
* **Visual Anatomy:**
  * When a punchy voiceover syllable or DSP bass impact lands, a subtle sub-surface concentric ripple (like a droplet falling into dense liquid clay) radiates across the character's cheek or prop surface.
  * Sub-surface scattering (SSS) momentarily glows with warm internal amber transmission.
* **Audio Coupling:** Driven directly by Python SciPy audio envelope tracking or Web Audio RMS energy peaks.

---

## 🥊 EFFECT #04: The Tape-Stop Optical Punch (24fps Retimed Blur)
* **Aesthetic Identity:** Psychological Attention Reset / Micro-Scene Pacing Transition
* **Target Identity:** 30s High-Velocity Commercials (The 5-Beat Retention Arc)
* **Visual Anatomy:**
  * Extreme camera push-in (Focal length punch from 35mm to 85mm in 3 frames).
  * Optical-flow motion blur with 360° simulated shutter angle, wiping the screen into abstract streaks.
  * Snaps into dead tape-stop silence for 12 frames, locking the viewer's eyes onto the core value proposition.

---

## 🔤 EFFECT #05: Spatial Z-Depth Kinetic Typography (Foreground Occlusion & Luma Bloom)
* **Aesthetic Identity:** Volumetric Text Embedded in 3D Video Space (Behind Subject)
* **Signature Appearance:** Seen in modern high-retention video essays and Rourke's *Switch X 3.0* hook
* **Best Used For:** 
  * High-impact hook phrases and title cards in GoodBrains commercials
  * Making bold typography feel physically seated in the scene rather than flat on top of the screen
* **Visual Anatomy:**
  1. **Z-Index Layering (The "Behind-the-Head" Pop):**  
     The text is placed between the background environment and the actor. The actor’s head and shoulders naturally **occlude (hide)** the center of the text, giving the viewer an instant 3D depth cue.
  2. **Kinetic Spring Reveal (3-Frame Snap):**  
     * Frame 0: Scale $= 85\%$, Opacity $= 0$, Tracking $= +15\text{px}$ (wide letter-spacing).
     * Frame 3: Scale $= 105\%$ (spring overshoot), Opacity $= 1.0$, Tracking snaps to tight $-2\text{px}$.
     * Frame 5: Settles rock-solid at Scale $= 100\%$.
  3. **Luma Edge Spill (Phosphor CRT Glow):**  
     A high-intensity glow (Cyan/Emerald `#00FF88` or Laser Amber) bleeds around the contours of the actor's silhouette, making it look like real light is being emitted behind them in the physical room.

* **Remotion Implementation Blueprint:**
```tsx
// src/vfx/SpatialZDepthText.tsx
import { useCurrentFrame, useVideoConfig, spring, interpolate } from 'remotion';

export const SpatialZDepthText: React.FC<{ text: string; actorMaskSrc: string }> = ({
  text,
  actorMaskSrc,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  // Snappy spring pop
  const pop = spring({
    frame,
    fps,
    config: { damping: 11, mass: 0.4, stiffness: 220 },
  });

  const scale = interpolate(pop, [0, 1], [0.85, 1]);
  const letterSpacing = interpolate(pop, [0, 1], [15, -2]);

  return (
    <div style={{ position: 'relative', width: '100%', height: '100%' }}>
      {/* LAYER 1: Background Scene */}
      <div style={{ position: 'absolute', inset: 0, zIndex: 1 }}>{/* Background */}</div>

      {/* LAYER 2: Spatial Kinetic Text (Z-Depth) */}
      <div
        style={{
          position: 'absolute',
          inset: 0,
          zIndex: 2,
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
          transform: `scale(${scale})`,
          letterSpacing: `${letterSpacing}px`,
          fontFamily: 'Impact, sans-serif',
          fontSize: '110px',
          color: '#00FF88',
          textShadow: '0 0 25px rgba(0, 255, 136, 0.8), 0 0 50px rgba(0, 255, 136, 0.4)',
        }}
      >
        {text}
      </div>

      {/* LAYER 3: Foreground Actor (Occlusion Mask) */}
      <img
        src={actorMaskSrc}
        alt="Actor"
        style={{ position: 'absolute', inset: 0, zIndex: 3, pointerEvents: 'none' }}
      />
    </div>
  );
};
```

---

## 🎨 EFFECT #06: The 4-Layer Echo Graffiti Snap (The Multi-Pass Offset Stack)
* **Aesthetic Identity:** Typographic Pattern Interrupt with Multi-Layered Sub-Frame Decay
* **Discovered & Diagnosed By:** Sherif Seif Eldin (GoodBrains Creative Technology)
* **Best Used For:** 
  * Climax anchor words ("KEY", "HYBRID", "CRITICAL") in video scripts
  * Transforming flat subtitles into dimensional, tactile neon decals that slap the screen
* **Visual Anatomy (The 4-Layer Shifted Stack):**
  1. **Layer 1 (The Core Razor Stroke):** The topmost sharp graffiti calligraphy in pure crimson (`#FF0033`) at $100\%$ opacity.
  2. **Layer 2 (Sub-Frame Echo Trail #1):** Offset $-4\text{px}$ along the motion curve at $70\%$ opacity.
  3. **Layer 3 (Sub-Frame Echo Trail #2):** Offset $-8\text{px}$ along the motion curve at $40\%$ opacity.
  4. **Layer 4 (Atmospheric Halation & Drop Shadow):** A wide $25\text{px}$ diffuse red neon halo that bleeds outward into the scene.
* **The Spring-Echo Physics:**
  * Driven by a violent 3-frame elastic spring snap ($124\% \to 100\%$ scale).
  * During the rapid deceleration, an **Echo / Trails node** renders $4$ distinct sub-frame decay steps (`Decay = 0.65`, `Time Offset = -0.015s`), creating the optical appearance of 4 translucent, stacked physical layers snapping into alignment.
* **Remotion Implementation Formula:**
  ```tsx
  // Render 4 stacked spans with staggered springs and decreasing opacities
  const ECHO_OFFSETS = [
    { scale: 1.0,  opacity: 1.0,  blur: 0 },
    { scale: 1.08, opacity: 0.65, blur: 2 },
    { scale: 1.16, opacity: 0.35, blur: 4 },
    { scale: 1.24, opacity: 0.15, blur: 8 },
  ];
  ```

---

## ⏱️ EFFECT #07: The High-Velocity 1.3s Micro-Scene Pacing Arc (The Psychological Retention Grid)
* **Aesthetic Identity:** Fast-Cutting Cinematic Montage with 50+ Visual Cuts in 60s
* **Signature Appearance:** Seen in Rourke's *Digital Burnout* viral manifesto (66s total, 50 distinct visual scenes)
* **Best Used For:** 
  * High-retention short-form commercials, brand manifestos, and trailer teasers
  * Eliminating viewer drop-off by resetting dopamine attention spans every 1.0 to 1.5 seconds
* **The Pacing Formula:**
  * **Average Shot Duration:** Strictly between **$1.1\text{s}$ and $1.4\text{s}$** (33 to 42 frames at 30fps).
  * **Rhythm Structure:** 3 fast visual micro-shots (0.9s each) $\longrightarrow$ 1 anchor lingering breath shot (2.0s) timed to the climax rhyme.
  * **Remotion Implementation:**
    ```tsx
    // Remotion dynamic micro-scene timeline sequencer
    <Series>
      <Series.Sequence durationInFrames={35}><Shot1_FastBlur /></Series.Sequence>
      <Series.Sequence durationInFrames={32}><Shot2_ScreenPing /></Series.Sequence>
      <Series.Sequence durationInFrames={38}><Shot3_DeskSilhouette /></Series.Sequence>
      <Series.Sequence durationInFrames={60}><Shot4_GoldenHandcuffsAnchor /></Series.Sequence>
    </Series>
    ```

---

## 🌅 EFFECT #08: The Color-Temperature Mindset Shift (Cold Screen-Blue to Golden Sunlight)
* **Aesthetic Identity:** Emotional Narrative Arc driven by Global Color Timing
* **Visual Anatomy:**
  * **Act 1 & 2 (The Problem / Stress - 0s to 45s):**  
    Cold, muted, desaturated tones. RGB dominated by Cool Blue/Cyan ($B > R + 15\text{px}$) and dark vignette silhouettes representing the cold glow of computer screens and isolation.
  * **Act 3 (The Mindset Shift / Resolution - 46s to 66s):**  
    A dramatic optical shift into warm amber, golden-hour sunlight ($R > B + 25\text{px}$), lifted shadows, natural outdoor depth, and warm skin tones.
* **Why it clicks:** The audience subconsciously *feels* the relief before the speaker even finishes the sentence. The color grade does 50% of the emotional storytelling.

---

## 👁️ EFFECT #09: The Macro Iris Screen Reflection (The "Digital Gaze" Pupil Matte)
* **Aesthetic Identity:** Macro Optic Intimacy with Digital Screen Reflection
* **Visual Anatomy:**
  * Extreme macro close-up of a human eye filling the entire 16:9 frame.
  * Inside the dark pupil and green/amber iris, a curved screen reflection (timeline, code editor, or glowing UI cards) is composited using a spherical distortion map (`Spherize / Lens Warp`).
* **Why it clicks:** Connects the digital tool directly to the human soul. The viewer is literally looking through the eyes of the creator.
* **DaVinci Fusion Recipe:** `MediaIn (Eye Plate)` $\to$ `Corner Pin / Lens Distort (UI Screen)` $\to$ `Screen Blend Mode` with `Luma Matte on Pupil`.

---

## ⏳ EFFECT #10: The Masked Partial-Frame Time-Lapse (Dual-Temporal Split)
* **Aesthetic Identity:** Time Dilation Split — One Half Rushing, One Half Frozen
* **Visual Anatomy:**
  * Instead of speeding up the entire camera shot, a soft linear or radial mask isolates a portion of the frame (e.g. a window, background crowd, or street).
  * The background speeds up by $800\%$ (hyper-lapse light streaks), while the foreground subject sits frozen or moving at real-time 24fps.
* **Remotion Implementation:**
  ```tsx
  // Split time-rates between layers
  <AbsoluteFill>
    <Video src="city_timelapse.mp4" playbackRate={8.0} style={{ clipPath: 'inset(0 0 0 50%)' }} />
    <Video src="actor_realtime.mp4" playbackRate={1.0} style={{ clipPath: 'inset(0 50% 0 0)' }} />
  </AbsoluteFill>
  ```

---

## ✨ EFFECT #11: Anamorphic Optical Flares & Vintage Light-Leak Wipes
* **Aesthetic Identity:** Cinematic Transition via Horizontal Lens Flares & Warm Light Burns
* **Visual Anatomy:**
  * Seen at $11.5\text{s}$ and $35.5\text{s}$ (the "golden handcuffs" transition).
  * A blinding horizontal anamorphic cyan streak or golden-amber light leak sweeps across the lens, washing out the frame for 3 frames, hiding the cut into the next shot.
* **Foley Sound Pairing:** Subtle organic glass ring / shutter chime.

---

## 🧬 EFFECT #12: Bouncy Pure-Code Motion Graphic Loops (30-Line Zero-Keyframe Primitives)
* **Aesthetic Identity:** Agent-Engineered Mathematical Motion Loops (12s Seamless Cycles)
* **The Core Philosophy:**
  > *"Every AI video needs moments that aren't footage — a transition, a logo beat, something moving while the voice-over hits. There are no keyframes and no generation, so nothing warps or flickers. When agents can write easing curves, the craft is knowing where the pause belongs."*
* **The 5 Core Families (40 Primitives):**
  1. **Morph:** Circle to square, organic fluid blobs, origami paper fold.
  2. **Bounce:** Droplets hitting liquid, jelly wobbles, Newton’s cradle momentum.
  3. **Burst:** Confetti particle spray, radial shockwaves, vector fireworks.
  4. **Rhythm:** Tipping dominoes, audio equalizers, stepped loading dots.
  5. **Draw:** Self-drawing vector checkmarks, path arrows, geometric spirographs.
* **Remotion / SVG Blueprint:** 30 lines of pure math utilizing `Math.sin()`, spring damping, and trigonometric looping ($t \pmod{12\text{s}}$) that never drifts or degrades.

---
*End of Master Catalog — Continuously expanding for GoodBrains Studio productions.*

