---
name: harfen-spatial-reels
description: Production architecture for Harfen W Laken 2D+3D Spatial Storytelling & Fourth-Wall Reels (22s–35s) combining animated Google Flow characters, infinite whiteboard camera travel, disciplined palette contrast flips, Electric Signal Conductor triggers, tactile 3D props, SciPy 10ms RMS audio sync, and cross-platform 4K lossless delivery.
---

# Harfen W Laken — Spatial Storytelling & Fourth-Wall Reels (`2D + 3D`)

Build scroll-stopping educational, comedic, and service-showcase vertical reels (`1080x1920` design space → `2160x3840` 4K render) that collide animated 3D/claymation characters with spatial motion graphics and interactive UI worlds.

---

## 1. The 5-Act Edutainment-to-CTA Narrative Arc (`22s–35s`)

Every reel follows a proven retention + value curve so viewers learn something tangible and earn the CTA:

1. **Act 1 — Living Character Hook (`0s–6s`):**
   - Start inside an immediate relatable human tension or comedy beat (*never* a generic static logo or cold explainer).
   - Use **animated characters** (Mazen, Mariya, Goggled Clay Einstein from Google Flow at exact `1.0x` real-time lip-sync) reacting physically to the UI or prop.
   - Use crisp **jump-in / pull-out framing cuts** (`wide` → `tight close-up` → `medium` → `wide prop beat`) synced to key dialogue beats.
2. **Act 2 — Spatial Infinite-Whiteboard Breakdown (`6s–16s`):**
   - Hand off seamlessly from the character hook via our **Electric Signal Conductor Dot** into one continuous virtual whiteboard world (`<SpatialCameraStage>`).
   - Travel across connected visual beats (**1 hero object + 1 short line of text per frame**) with generous breathing space (`0–20%` edge clutter).
3. **Act 3 — Palette Contrast Flip = Core Insight Reveal (`16s–22s`):**
   - Execute a sharp **high-contrast background flip** (e.g., light cream/slate → deep obsidian `#04070D` with teal/gold/magenta aura) strictly on the **"Here's what actually changes everything"** mindset turn.
4. **Act 4 — Live 2D + 3D Tangible Proof (`22s–27s`):**
   - Lift real interactive cards, fanned tilted cards, or deterministic Blender / Three.js 3D assemblies into foreground depth (`perspective(1200px)`) with live motion inside them — proving real capability instead of listing bullet points.
5. **Act 5 — Earned Action-to-Call (`27s–32s`):**
   - Detonate directly from the conductor dot into a **boxless 3D kinetic finale** (extruded numerals/headlines, zero generic rectangle cards), ending with a specific interactive comment keyword (`"اكتب «...»"`) or crisp next step.

---

## 2. Infinite Whiteboard Camera Architecture & Staging Rules

- **Continuous World Coordinates (`translate3d` + `scale` + subtle tilt):** Position cards, UI widgets, dropdowns, waveforms, and 3D props along a mapped `(x, y)` whiteboard stage (`600–1200px` apart) so panning/scrolling reveals physical cause-and-effect (*System Step 1 → Step 2 → Output Preview*).
- **Tactile UI Widgets Over Text Lists:** Replace dry bullet text with miniature UI forms, interactive dropdown menus selecting an option live, waveform pills, live counter scrambles, and 3 fanned photo cards rotating independently before locking into a clean structured board.
- **Quiet Canvas Discipline:** Maximum **1 active focal hero** inside the viewport at any moment; soft tinted elevation shadows (`20–24px` radius) matching dark or light mood.
- **3–4 Disciplined Palettes Max:** Keep background color shifts purposeful and atmospheric (subtle moving ambient radial blobs / GLSL aura), saving the sharpest brightness polarity switch solely for the Act 3 Mindset Reveal.

---

## 3. Character Compositing & Dot-Triggered 2D/3D Transitions

- **Google Flow `1.0x` Audio & Chroma-Keyed VP9 Plates:**
  - Preserve original character speech at strict `1.0x` tempo for authentic lip-sync (`450x800` lightweight `yuva420p` VP9 alpha `.webm` for characters, faststart `.mp4` for opaque reaction tiles).
  - Probe edge pixels (`right_edge_px == 0`) or loop clean ping-pong windows so waving hands/props never clip at video edges.
  - When characters emerge out of circular portals/UI containers, blend clipped busts naturally via portal emergence springs + optional rim mist/gradient fade masks matching the ring geometry.
  - Animate reaction tiles smoothly back to a neutral rest state (e.g. reverse recovery tail to calm portrait) after the punchline finishes so they don't stay frozen mid-gasp.
- **Zero Generic Fades or Cross-Dissolves:**
  - Every character entrance/exit must be physically triggered by an impact from our **Electric Signal Conductor Dot** paired with matched transitions:
    - `genie-zip` (portal stretch-in / spiral suck-out)
    - `comic-zap` (Spider-Verse halftone impact starburst + chromatic jitter shatter)
    - `portal-pop` (claymation squash-and-stretch spin vanish)

---

## 4. Audio, Typography & Rendering Engineering Rules

- **Audio (`10ms` SciPy RMS + Clean Foley):**
  - Align every subtitle word and visual beat via `10ms` bandpass SciPy RMS valleys; apply broadcast EQ/de-essing + **measured `-14.0 LUFS` (`TP <= -1.0 dBTP`)** across all platforms.
  - **Forbidden:** Continuous synthetic hi-hat ticking loops under dialogue (they read as distracting clicks on phone speakers). Use tactile story-synced foley hits (`glass knock`, `squeak_wipe` stereo sweeps across the full wipe window, `pop_bubble`, `comic_zap_sfx`, `portal_pop_sfx`, `supernova_boom_sfx`) ducked cleanly around voice.
- **Arabic Typography & Anti-Jitter Rules:**
  - **Opaque Hex Colors Only on Arabic Subtitles & Web UI:** Never use semi-transparent `rgba(...)` or Tailwind opacity classes (`text-white/70`, `text-white/65`, `text-*/<opacity>`) on Arabic text — overlapping cursive glyph ligatures double-blend into bright white dots in Chromium. Always use solid opaque hex (e.g., `#FFFFFF`, `#B8C4D4`, `#A8B5C6`, `#7D8694`).
  - **No Sub-Pixel Wobble:** Wrap GPU-scaled/translated headline text in `translate3d`, `backfaceVisibility: "hidden"`, `textRendering: "geometricPrecision"`, and snap settled springs cleanly to exact `1` / `0`. Avoid continuous micro-bobbing on Arabic body lines with small dots (`ت`, `ن`, `ي`).
- **Cross-Platform Safe Zone (IG Reels + TikTok + YouTube Shorts):**
  - Anchor subtitle pills from **`top`** strictly *below* active character/grid visuals (around `top: 1515` in `1080x1920`) and break long sentences into compact **1-line karaoke beats** (`fontSize ~34px`) so captions never grow upward over faces AND stay safely above the bottom `315px` platform UI chrome (`y <= 1605`).
- **Single-GPU 4K Export & Preview Hygiene:**
  - In Remotion Studio previews, guard `prefetch()` handles cleanly (never revoke on unmount to avoid `TypeError: Failed to fetch`).
  - Match `objectPosition` inside preview tiles so baked-in lower/upper borders or badges never peek along card edges.
  - Final production render: `--scale=2` (`2160x3840`), `--concurrency=1`, `--codec=h264 --crf=15 --pixel-format=yuv420p --audio-bitrate=320k --image-format=png --public-dir=scratch/empty_public`.
  - Pair every master reel with a custom **Option B 4K vertical cover poster (`2160x3840` PNG + 95% JPEG)** featuring the main characters + visual conflict hook with zero cluttered small text.

---

## 5. Optional Service-Showcase Extension & Whiteboard Scroll Triggers

*(Keep separated from the core 4th-wall comedy template above — activate when turning a reel into a client-converting service showcase for Next.js engines, AI agents, booking platforms, or 3D automation.)*

### A. When Vertical Whiteboard Scrolling Feels Mandatory & Natural
Avoid generic slide-scrolling on comedy punchlines (use crisp jump-in framing cuts there). Use continuous `<SpatialCameraStage>` whiteboard scrolling **only when movement shows causality**:

1. **Multi-Step Service Pipelines (`Input -> Process -> Live Result`):** Top of canvas shows the bottleneck (e.g., slow legacy site or manual workflow) → camera glides smoothly downward as the Electric Signal Dot wires each node → bottom of canvas reveals the automated live dashboard/output. Scrolling = *watching the system execute*.
2. **Zoom-Out Architecture Reveals (`Detail -> Whole System`):** Open tight on 1 relatable pain metric (e.g., `4.8s slow load` or a single prompt card) → pull the camera back smoothly on the spatial board to reveal how 3–4 integrated modules lock together.
3. **Interactive UI Scroll & Option Pick:** Scroll continuously down a real widget from input field → live dropdown selection → glowing Action button → angled output preview below it.

### B. Bonus Lead-Conversion Beat: 3-Second "Real Live Screen Inside 3D"
Right after the **Act 3 Contrast Flip**, replace static portfolio screenshots with:
- A tilted `perspective(1200px)` **3D glass device frame** running a real working recording of the built product (live booking confirmation, instant quote, or AI workflow execution).
- One crisp cursor interaction inside the live UI paired with **2–3 floating 3D metric callouts** (e.g., `0.7s Load`, `+240% Conversion`, `Zero Manual Work`) popping forward in Z-depth before handing off to the Act 5 CTA.
