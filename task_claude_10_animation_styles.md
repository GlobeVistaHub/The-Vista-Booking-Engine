# Task Plan: Procedural 10-Style Character Walk Cycle Engine

**Objective:** Build a viral-grade, broadcast-ready 9:16 vertical animation (1080x1920, 30fps, 12 seconds) showcasing a single unbroken character walk cycle transforming across 10 distinct procedural visual styles in Remotion + Three.js + HTML5 Canvas.

---

## 1. Architecture & Technical Pipeline

```
[Procedural Walk Biomechanics]  -->  [10 Modular Shaders / Canvas Filters]  -->  [Remotion 9:16 Composition]
 (Harmonic Sine Skeletal Rig)        (Every 36 Frames = 1.2s @ 120 BPM)           (1080x1920, 360 Frames Total)
```

### The 10 Procedural Styles (36 Frames / 1.2s Each):
1. **01 // BLUEPRINT CAD:** Technical cyan wireframe, isometric grid, dynamic dimension callouts.
2. **02 // TERMINAL ASCII:** Phosphor-green matrix character density stream.
3. **03 // RETRO PS1/PS2:** Low-poly flat-shading, dithered 240p downscale, affine texture jitter.
4. **04 // 2.5D PAPER CUTOUT:** Spider-Verse stepped 12fps, layered paper edges, halftone dots.
5. **05 // CYBERPUNK NEON:** Emissive glowing edges, additive bloom, dark volumetric background.
6. **06 // CHALKBOARD SKETCH:** Charcoal slate texture, rough dusty hand-drawn chalk vectors.
7. **07 // POP-ART COMIC:** High-contrast cel-shaded ink outlines with Ben-Day dot shading.
8. **08 // VOXEL / BRICK GRID:** Procedural 3D cubic voxelization.
9. **09 // TACTILE CLAYMATION:** Stepped stop-motion cadence, clay thumbprint displacement, warm studio AO.
10. **10 // CINEMATIC STUDIO 3D:** Glossy PBR metallic reflection, three-point studio lighting, anamorphic rim flare.

---

## 2. Component Structure

- `src/remotion/styles_reel/`
  - `ProceduralWalkRig.tsx`: Mathematical harmonic walk cycle generator (hip swing, knee bend, foot plant, arm sway, spine bob).
  - `StyleShaderPasses.tsx`: The 10 visual transformation layers (Canvas 2D + Three.js shader passes).
  - `StyleHUDOverlay.tsx`: Modern cyber/executive HUD showing the active style name, style index counter (`01/10`), and prompt snippet.
  - `StylesReelComposition.tsx`: Master 360-frame timeline with 120 BPM transient beat cuts.
  - `audio/`: Synchronized 120 BPM rhythm track with transient foley impacts on each style slam.

---

## 3. Verification & Milestones

- [ ] Step 1: Implement the parametric walk cycle math in `ProceduralWalkRig.tsx`.
- [ ] Step 2: Implement the 10 distinct visual style renders in `StyleShaderPasses.tsx`.
- [ ] Step 3: Build the 9:16 HUD overlay in `StyleHUDOverlay.tsx`.
- [ ] Step 4: Assemble `StylesReelComposition.tsx` and register in Remotion Root.
- [ ] Step 5: Test and render preview frame inspection across all 10 styles.
