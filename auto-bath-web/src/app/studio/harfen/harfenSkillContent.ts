export interface SkillGuideStep {
  step: string;
  titleAr: string;
  titleEn: string;
  bodyAr: string;
  bodyEn: string;
  snippet: string;
}

export interface AdaptationRow {
  pillarAr: string;
  pillarEn: string;
  arabicModeAr: string;
  arabicModeEn: string;
  englishModeAr: string;
  englishModeEn: string;
}

export const SKILL_README_META = {
  slug: "harfen-spatial-reels",
  fileName: "SKILL.md",
  targetPath: ".agent/skills/harfen-spatial-reels/SKILL.md",
  compatibility: "Claude Code · Antigravity IDE · Cursor · Remotion",
  summaryAr:
    "مهارة هندسية جاهزة بتحوّل أي فكرة تعليمية أو عرض خدمة إلى فيديو عمودي (4K 9:16) يدمج شخصيات AI متحركة مع واجهات 2D وعناصر 3D تفاعلية، بمزامنة صوتية 10ms وجودة -14 LUFS متوافقة مع كل المنصات.",
  summaryEn:
    "Drop-in engineering skill turning any educational topic or client service into a deterministic 2D+3D spatial vertical reel (4K 9:16) combining Flow/3D characters, whiteboard camera motion, 10ms RMS voice sync, and broadcast -14 LUFS delivery.",
} as const;

export const FOUR_WORLDS_SKILL_AR_META = {
  slug: "four-living-worlds-pipeline",
  fileName: "four-living-worlds-pipeline-SKILL.md",
  targetPath: ".agent/skills/four-living-worlds-pipeline/SKILL.md",
  compatibility: "Blender 5.2 · Python SciPy · Three.js GLSL · Remotion 4.0",
  summaryAr:
    "المعمارية الحتمية الكاملة بدون كريدت AI Video: تقليب صفحات المجلة بمنحنيات PCHIP بدون اهتزاز، ريندر Blender Cycles بكريستال IOR 1.77، تروس صوتية كل 10ms، كاميرا 3D واحدة عبر 4 عوالم، وتصدير 4K Lanczos.",
  summaryEn:
    "Zero-credit deterministic 4-world 3D pipeline: PCHIP monotone page curls (0.00px drift), Blender Cycles IOR 1.77 sapphire optics, 10ms SciPy RMS gears, 4-portal EEVEE camera rack & Remotion 4K finishing.",
} as const;

export const FOUR_WORLDS_GUIDE_STEPS: SkillGuideStep[] = [
  {
    step: "01",
    titleAr: "احفظ مهارة الـ 4 عوالم في مشروعك",
    titleEn: "Save the 4-Worlds Skill into Your Project",
    bodyAr:
      "انسخ أو نزّل ملف four-living-worlds-pipeline-SKILL.md وضعه داخل .agent/skills/ أو .claude/skills/ لتفعيل البايبلاين فوراً.",
    bodyEn:
      "Copy or download four-living-worlds-pipeline-SKILL.md and place it under .agent/skills/ or .claude/skills/.",
    snippet: ".agent/skills/four-living-worlds-pipeline/SKILL.md",
  },
  {
    step: "02",
    titleAr: "ولّد تقليب الصفحات + ريندر Blender Cycles/EEVEE",
    titleEn: "Build PCHIP Page Curls + Blender Cycles/EEVEE Passes",
    bodyAr:
      "شغّل سكريبتات Python لتحريك الكاميرا على منحنيات PCHIP، وريندر الساعة التيتانيوم بكريستال IOR 1.77 مع مسار الكاميرا المتواصل.",
    bodyEn:
      "Use @four-living-worlds-pipeline to scaffold PCHIP splines, Cycles IOR 1.77 optics, and the 4-portal EEVEE camera rack.",
    snippet: "blender -b --factory-startup --python scratch/render_stage3_3d_camera_rack.py",
  },
  {
    step: "03",
    titleAr: "ريندر 4K بكارت واحد + داون سكيل Lanczos",
    titleEn: "Single-GPU 4K Capture + 2:1 Lanczos 1080p",
    bodyAr:
      "التزم بـ concurrency=1 مع Angle WebGL لتجنب تعليق الـ GLSL، ثم ضغط 1080p بفلتر Lanczos وموازنة صوت -14.7 LUFS.",
    bodyEn:
      "Serialize Remotion WebGL capture (--concurrency=1 --gl=angle), downsample 2:1 via Lanczos, and master audio to -14.7 LUFS.",
    snippet: "npx remotion render remotion_studio/index.tsx EinsteinLabEp01AR out/AR_4K.mp4 --scale=2 --concurrency=1 --gl=angle",
  },
];

export const SKILL_GUIDE_STEPS: SkillGuideStep[] = [
  {
    step: "01",
    titleAr: "أنشئ مجلد المهارة داخل مشروعك",
    titleEn: "Create the Skill Folder in Your Workspace",
    bodyAr:
      "انسخ محتوى SKILL.md أو نزّله بضغطة واحدة، واحفظه داخل مسار المهارات الخاص بمساعد البرمجة (Claude Code أو Antigravity أو Cursor).",
    bodyEn:
      "Copy or download SKILL.md below and save it inside your coding assistant's skills directory (.agent/skills or .claude/skills).",
    snippet: ".agent/skills/harfen-spatial-reels/SKILL.md",
  },
  {
    step: "02",
    titleAr: "فعّل المهارة بالبرومبت المناسب",
    titleEn: "Trigger the Skill with Your Topic or Service",
    bodyAr:
      "اذكر اسم المهارة + الخدمة أو الفكرة (بالعربي أو الإنجليزي) واطلب تفعيل معمارية الـ 5 فصول والسبورة اللانهائية ومناطق الأمان.",
    bodyEn:
      "Reference @harfen-spatial-reels, pass your topic or service offer, and let the agent scaffold scenes, beats, and Remotion TSX.",
    snippet: 'Use harfen-spatial-reels to build a 28s 4K 2D+3D reel showcasing our AI booking automation.',
  },
  {
    step: "03",
    titleAr: "صُدّر بجودة 4K وحمّل غلاف مخصص",
    titleEn: "Export Single-GPU 4K + Custom Cover",
    bodyAr:
      "تلتزم المهارة تلقائياً بعدم تقطع الحواف، ومنع نقاط شفافية الحروف العربية، ومناطق أمان IG وTikTok وShorts قبل التصدير النهائي.",
    bodyEn:
      "Built-in guardrails enforce -14 LUFS loudness, zero Arabic rgba() ligature dots, universal safe zones, and concurrency=1 4K export.",
    snippet: "npx remotion render ... --scale=2 --concurrency=1 --crf=15 --pixel-format=yuv420p",
  },
];

export const AR_TO_EN_ADAPTATION: AdaptationRow[] = [
  {
    pillarAr: "1. الخطاف (0–6 ثواني)",
    pillarEn: "1. Opening Hook (0–6s)",
    arabicModeAr: "هوك مصري يومي سريع ومألوف (كوميديا مألوفة + ردود فعل حية)",
    arabicModeEn: "Conversational Egyptian comedy + relatable everyday creator frustration",
    englishModeAr: "ابدأ بسؤال هندسي أو فضول مهني مباشر لجمهور LinkedIn وYouTube العالمي",
    englishModeEn: "Lead with a direct engineering intrigue hook ('0 manual keyframes — driven by code')",
  },
  {
    pillarAr: "2. الإيقاع والصوت",
    pillarEn: "2. Voice & Pacing",
    arabicModeAr: "أصوات Google Flow حقيقية 1.0x مع تقسيم الجمل لسطر واحد نظيف",
    arabicModeEn: "Preserve natural 1.0x lip-sync + crisp 1-line Egyptian subtitle beats",
    englishModeAr: "نبرة واثقة سريعة + حذف أي مصطلحات محلية، مع بقاء نفس الـ 10ms RMS Sync",
    englishModeEn: "Tight 130–145 WPM studio delivery, zero idioms, identical 10ms RMS cut timing",
  },
  {
    pillarAr: "3. الاتجاه والتصميم (RTL ↔ LTR)",
    pillarEn: "3. Layout & Direction (RTL ↔ LTR)",
    arabicModeAr: "نصوص RTL مع ألوان Hex صلبة (#FFFFFF / #7D8694) لمنع نقط الوصل بالعربي",
    arabicModeEn: "dir='rtl' + opaque hex subtitle colors (never rgba() on Arabic glyphs)",
    englishModeAr: "عكس محاذاة الأزرار والـ HUD لـ LTR + الحفاظ على الكاميرا الفضائية 3D",
    englishModeEn: "Flip badge pills & conductor flow to dir='ltr' while reusing the exact 3D stage",
  },
  {
    pillarAr: "4. دعوة الفعل (CTA)",
    pillarEn: "4. Conversion CTA",
    arabicModeAr: "تحدي تعليقات بكلمة سهلة («حرفين» / «مهارة») لبناء تفاعل ومبيعات مباشرة",
    arabicModeEn: "Interactive keyword challenge ('حرفين' / 'مهارة') fueling DMs & follows",
    englishModeAr: "سؤال تقني أو دعوة لتجربة البورتفوليو الهندسي (Upwork / Studio Portal)",
    englishModeEn: "Technical discussion prompt + direct link to live interactive studio demo",
  },
];

export const SKILL_MARKDOWN_RAW = `---
name: harfen-spatial-reels
description: Production architecture for Harfen W Laken 2D+3D Spatial Storytelling & Fourth-Wall Reels (22s-35s) combining animated characters, infinite whiteboard camera travel, disciplined palette contrast flips, Electric Signal Conductor triggers, tactile 3D props, SciPy 10ms RMS audio sync, and cross-platform 4K lossless delivery.
---

# Harfen W Laken — Spatial Storytelling & Fourth-Wall Reels (2D + 3D)

Build scroll-stopping educational, comedic, and service-showcase vertical reels (1080x1920 design space -> 2160x3840 4K render) that collide animated 3D/claymation characters with spatial motion graphics and interactive UI worlds.

## 1. The 5-Act Edutainment-to-CTA Narrative Arc (22s-35s)
1. Act 1 — Living Character Hook (0s-6s): Open inside immediate relatable tension/comedy with 1.0x lip-synced characters and crisp jump-in punch cuts.
2. Act 2 — Spatial Infinite-Whiteboard Breakdown (6s-16s): Glide smoothly via a continuous spatial camera stage (<SpatialCameraStage>) across connected visual beats (1 hero + 1 short line per frame).
3. Act 3 — Palette Contrast Flip = Core Insight Reveal (16s-22s): Switch cleanly from warm/editorial light to deep obsidian #04070D right on the secret/mindset reveal.
4. Act 4 — Live 2D + 3D Tangible Proof (22s-27s): Lift interactive cards, tilted fanned cards, or Three.js/Blender 3D assemblies into foreground Z-depth.
5. Act 5 — Earned Action-to-Call (27s-32s): Detonate from the conductor spark into a boxless 3D kinetic finale with a single clear keyword CTA.

## 2. Infinite Whiteboard Camera & Quiet Canvas Rules
- Keep cards and props spaced along continuous world coordinates (600-1200px apart) so scrolling follows cause-and-effect.
- Replace dry text bullets with interactive UI widgets: dropdowns selecting live options, waveform bars, glitch counters, and fanned cards.
- Maximum 1 active hero object inside the viewport with generous breathing space and 3-4 disciplined palettes max.

## 3. Character Compositing & Dot-Triggered Transitions
- Keep original Google Flow voice at strict 1.0x speed inside yuva420p VP9 alpha plates (450x800).
- Never use generic fade-outs or cross-dissolves — trigger exits physically via an Electric Signal Conductor Dot impact: genie-zip, comic-zap, or portal-pop.
- Return reaction characters smoothly to rest poses after punchlines finish.

## 4. Audio, Typography & Safe-Zone Engineering Guardrails
- Align subtitles & foley via 10ms bandpass SciPy RMS valleys; master to -14.0 LUFS (True Peak <= -1.0 dBTP). Zero persistent hi-hat ticking loops under dialogue.
- NEVER use semi-transparent rgba(...) on Arabic text (breaks cursive ligatures into bright white overlap dots). Use solid opaque hex only.
- Eliminate sub-pixel jitter with translate3d, backfaceVisibility: "hidden", textRendering: "geometricPrecision", and spring settle snapping.
- Anchor 1-line karaoke subtitle pills from top (around top: 1515 in 1080x1920) strictly below grids/characters so captions stay inside IG/TikTok/Shorts safe zones.
- Export 4K cleanly with --scale=2 --concurrency=1 --crf=15 --pixel-format=yuv420p.

## 5. Service-Showcase Extension & Whiteboard Scroll Triggers
- Use vertical whiteboard scrolling when showing Input -> Process -> Live Result pipelines, zoom-out architecture reveals, or interactive UI picks.
- Bonus Proof Beat: Run a 3-second real working screen recording inside a tilted perspective(1200px) 3D glass device frame right after the Act 3 contrast flip with floating 3D metrics.
`;
