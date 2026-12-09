# The Vista Booking Engine & GoodBrains Programmatic Studio

A multi-subsystem production repository combining a high-concurrency **Next.js 16 + PostgreSQL/Supabase** booking engine, a standalone **Next.js + Stripe + Three.js** studio portal (`auto-bath-web/`), a **Remotion + Three.js** programmatic video composition engine (`remotion_studio/`), and a deterministic **Blender Python (`bpy`) + SciPy DSP** 3D cinema pipeline (`explosion_studio/`).

---

## Architecture Overview

| Subsystem | Path | Primary Stack | Responsibility |
|---|---|---|---|
| **Booking Engine** | [`src/`](./src) | Next.js 16.2 (App Router), React 19, TypeScript, Supabase PostgreSQL, Clerk, Zod v4, Zustand v5, Mapbox GL | Property search, spatial browsing, booking checkout, occupancy locking, webhook recovery, and admin workflows |
| **Studio & Commerce Portal** | [`auto-bath-web/`](./auto-bath-web) | Next.js 16.3.8, React 19, Stripe (`@stripe/stripe-js`), Sentry, Resend, Three.js / R3F, AI SDK | Multilingual showcase & service portal (`/studio`, `/harfen`, `/insights`, `/booking`) with transactional checkout and observability |
| **Programmatic Motion Studio** | [`remotion_studio/`](./remotion_studio) | Remotion 4, `@remotion/three`, Three.js, React | Frame-accurate vertical/horizontal video pipelines, 3D visual metaphors, GLSL shaders, and DSP-locked kinetic subtitles |
| **3D Cinema Pipeline** | [`explosion_studio/`](./explosion_studio) | Python, Blender (`bpy`), Cycles, SciPy/NumPy, Pillow, FFmpeg | Procedural 3D scene builders, PCHIP camera choreography, seamless curl transitions, texture synthesis, and 4K audio/video mastering |
| **Automation & DSP Tooling** | [`scripts/`](./scripts) | Python, TypeScript | Audio RMS envelope extraction, spectral mastering, asset inspection, and render orchestration |

---

## Key Engineering Highlights

### 1. Concurrency Control & Booking Integrity (`src/`)
- **Ghost Bridge Occupancy Filtering** ([`src/app/actions/bookings.ts`](./src/app/actions/bookings.ts)): Server-side occupancy resolution separating permanently `confirmed` reservations from active checkout holds.
- **Denial-of-Inventory Mitigation:** Pending/interrupted checkouts enforce a strict **15-minute Cart Hold window** paired with validation boundaries (`Zod`) and transactional payment/webhook routes (`src/app/api/payments/`, `src/app/api/webhooks/`, `src/app/api/trigger-recovery/`).
- **Isolated Client State:** Fine-grained Zustand stores prevent calendar/map re-render cascades across interactive search and booking views.

### 2. Multi-Brand Portal & Interactive 3D (`auto-bath-web/`)
- **End-to-End Transactional Stack:** Stripe payment integration, Resend + `@react-email` receipts, Supabase SSR/auth guards, and Sentry telemetry.
- **Interactive Media Showcases:** Dedicated `/studio`, `/studio/harfen`, and `/harfen` routes delivering 4K Three.js / WebGL product storytelling alongside multilingual copy (`English`, `Arabic RTL`, `French`).

### 3. Deterministic 3D Rendering & Audio Synchronization (`explosion_studio/` & `remotion_studio/`)
- **Zero-AI-Video Procedural Pipeline (`explosion_studio/v2/`):** Python scripts drive Blender Cycles geometry, physically calibrated watch dials (`build_watch_dial.py`), espresso pressure gauges (`build_espresso_gauge_tex.py`), smooth non-overshooting PCHIP camera splines, and multi-pass curl transitions (`composite_shot1_to_watch_curl.py`) into master 4K H.264/HEVC streams (`export_cinema_masters.py`).
- **Frame-Locked Kinetic Typography:** Remotion compositions consume pre-computed DSP envelope cues (`remotion_studio/youtube/Episode5/ep5SubtitleCuesEN.ts`) so typography springs snap strictly to vocal transients.

---

## Repository Layout

```text
.
├── src/                        # Vista Booking Engine (Next.js 16 App Router)
│   └── app/
│       ├── actions/            # Server Actions (Ghost Bridge occupancy queries)
│       ├── api/                # Payments, webhooks, TTS/speech, verification & recovery
│       ├── checkout/           # Reservation & payment flow
│       ├── property/           # Property detail & availability UI
│       ├── search/             # Mapbox GL / spatial search experience
│       └── admin/              # Internal operations dashboard
├── auto-bath-web/              # Standalone Next.js 16.3.8 production portal
│   └── src/app/                # /studio, /harfen, /booking, /insights, /api
├── remotion_studio/            # Remotion 4 + @remotion/three video compositions
├── explosion_studio/           # Blender Python (bpy) v1 + v2 3D cinema pipeline
└── scripts/                    # Audio DSP, mastering & build helper scripts
```

---

## Local Development

### Root Booking Engine (`src/`)
```bash
npm install
npm run dev       # Start Next.js development server
npm run lint      # Run ESLint validation
npm run build     # Production build check
```

### Portal App (`auto-bath-web/`)
```bash
cd auto-bath-web
npm install
npm run dev
npx tsc --noEmit
npm run build
```

### Remotion Motion Studio
```bash
npm run video:preview
```

---

## Active Engineering Roadmap

Ongoing terminal & Git milestones in active development:
- [ ] **Automated Integration & Concurrency Test Suite:** Expanded Playwright E2E and concurrency race-condition regression tests across booking/checkout Server Actions and webhook handlers.
- [ ] **Schema & API Boundary Hardening:** Full TypeScript strictness and Zod boundary coverage across API routes (`src/app/api/` & `auto-bath-web/src/app/api/`).
- [ ] **Deterministic 3D Pipeline Automation:** Parameterized CLI runner and visual seam-audit assertions across `explosion_studio/v2/` multi-shot Blender + FFmpeg compositing workflows.
- [ ] **Performance & Bundle Auditing:** Core Web Vitals profiling, selective dynamic imports for heavy WebGL/Mapbox views, and asset caching verification.
