export interface HarfenVideoItem {
  id: string;
  badgeAr: string;
  badgeEn: string;
  titleAr: string;
  titleEn: string;
  taglineAr: string;
  taglineEn: string;
  poster: string;
  /** Optional local 4K/HD MP4 path under /public for direct native video playback & download */
  mp4Url?: string;
  /** Paste YouTube video/Shorts ID here (e.g. "DSky4XCgPy8") to play inline inside the portal */
  youtubeId?: string;
  /** External fallback URL when embedded player is closed or opened on YouTube/IG */
  watchUrl: string;
  duration: string;
  accent: string;
  tags: string[];
}

export interface HarfenPortalUpdate {
  version: string;
  date: string;
  titleAr: string;
  titleEn: string;
  detailAr: string;
  detailEn: string;
  status: "live" | "next";
}

/**
 * SINGLE CONFIG FILE FOR ALL HARFEN W LAKEN LINKS & YOUTUBE EMBEDS
 * When migrating to a fresh Harfen W Laken YouTube channel, update `youtubeChannelUrl`
 * and each item's `youtubeId` / `watchUrl` right here — all components sync automatically.
 */
export const HARFEN_CHANNEL_CONFIG = {
  brandNameAr: "حرفين ولكن",
  brandNameEn: "Harfen W Laken",
  youtubeChannelUrl: "https://www.youtube.com/@HarfenWLaken",
  instagramUrl: "https://www.instagram.com/harfenwlaken/",
  instagramDmUrl: "https://ig.me/m/harfenwlaken",
  upworkUrl: "https://www.upwork.com/freelancers/~01c65e863ec5fb99c7",
  contactEmail: "sherif.seif@globevistahub.com",
  /** Optional WhatsApp link (e.g. "https://wa.me/201XXXXXXXXX") — hidden cleanly until set */
  whatsappUrl: "",
} as const;

export const HARFEN_VIDEOS: HarfenVideoItem[] = [
  {
    id: "einstein-lab-ep02-ar",
    badgeAr: "جديد · دليل المبتدئين (PDF مجاني)",
    badgeEn: "NEW · BEGINNER CODE-VIDEO GUIDE (AR)",
    titleAr: "اعمل فيديوهات 4K بالكود في ٣ خطوات بسيطة (+ PDF مجاني)",
    titleEn: "Make 4K Videos With Code — 3 Simple Steps (AR + Free PDF)",
    taglineAr:
      "بصفر كريدت فيديو AI: مقارنة حقيقية قبل/بعد لأخطاء كرتون Pip، شرح بلاجنز كلود جوه الكارت فلو، أوسيلوسكوب صوتي كامل، وماستر صوت House Engine v3 مع دليل PDF مجاني.",
    taglineEn:
      "Zero AI video credits: real StatLocked before/after bug crops, Claude Plugins → Card Flow diagram, full-bleed 10ms voice oscilloscope, and House Audio Engine v3 master with free Arabic PDF.",
    poster: "/images/studio/einstein_lab_ep02_ar_poster.jpg",
    mp4Url: "/einstein_lab_ep02_ar.mp4",
    youtubeId: "TaDIZbGLgSg",
    watchUrl: "https://youtube.com/shorts/TaDIZbGLgSg",
    duration: "01:08",
    accent: "#FFB400",
    tags: ["1080×1920", "House Audio v3", "Claude Plugins", "Free PDF"],
  },
  {
    id: "einstein-lab-4worlds-ar",
    badgeAr: "جديد · معمل أينشتاين 4K بالكود",
    badgeEn: "NEW · EINSTEIN LAB 4K (AR)",
    titleAr: "معمارية 4 عوالم 3D بالكود.. من Blender لـ Remotion ($0 AI)",
    titleEn: "Blender 5.2 → Remotion 4.0: Zero-Credit 4-World Breakdown (AR)",
    taglineAr:
      "تفكيك هندسي كامل بالعربية: تقليب الصفحات بمنحنيات PCHIP، كريستال سافاير IOR 1.77، تروس صوتية 10ms، ومسار كاميرا 3D واحد عبر 4 عوالم حية في 4K.",
    taglineEn:
      "Full Cairo Arabic breakdown of our $0-credit deterministic pipeline: PCHIP page curls, Cycles IOR 1.77 sapphire optics, 10ms SciPy audio gears & 4-world camera rack.",
    poster: "/images/harfen/reel_einstein_lab_ar_cover.jpg",
    mp4Url: "/einstein_lab_4worlds_breakdown_ar.mp4",
    youtubeId: "Aq3X0ZSHa7c",
    watchUrl: "https://youtube.com/shorts/Aq3X0ZSHa7c",
    duration: "01:01",
    accent: "#00E5CC",
    tags: ["4K 2160×3840", "Blender 5.2", "Cycles IOR 1.77", "Egyptian AR"],
  },
  {
    id: "waveb-5-plugins-4k",
    badgeAr: "جديد · 5 إضافات AI بالكود",
    badgeEn: "NEW · 4K 3D AI PLUGINS",
    titleAr: "الـ AI بتاعك لسه أعمى؟! 5 إضافات مجانية",
    titleEn: "Your AI Is Still Blind?! 5 Free AI Plugins",
    taglineAr:
      "5 إضافات مجانية بتدي الذكاء الاصطناعي عيون وإيدين (Agent Browser · Claude Security · Figma MCP · Context7 · CLI-Anything) في عرض 4K 3D ومزامنة شفايف برمجية.",
    taglineEn:
      "5 free plugins giving Claude Code Playwright eyes, 80+ security checks, 1:1 Figma tokens, live Context7 docs & desktop CLI control — 100% programmatic 4K 3D.",
    poster: "/images/harfen/reel_waveb_ar_cover.jpg",
    mp4Url: "/waveb_plugins_ar_4k.mp4",
    youtubeId: "Ha45bppHSwQ",
    watchUrl: "https://youtube.com/shorts/Ha45bppHSwQ",
    duration: "00:53",
    accent: "#00E5CC",
    tags: ["4K 2160×3840", "Three.js + GLSL", "Clay Visemes", "Egyptian AR"],
  },
  {
    id: "magazine-4worlds-4k",
    badgeAr: "الأحدث · 4 عوالم 3D بالكود",
    badgeEn: "NEW · 4K 3D MAGAZINE",
    titleAr: "4 عوالم 3D جوه مجلة واحدة… بالكود",
    titleEn: "4 Living 3D Worlds Inside 1 Magazine",
    taglineAr:
      "هودي، عطر عنبر عود، ساعة تيتانيوم بتتفكك على الإيقاع، وماكينة إسبريسو 9 بار — كلها مبنية 100% بالكود وبثلاث لغات (عربي · EN · FR).",
    taglineEn:
      "Streetwear, Amber Oud parfum, exploding Titanium chronograph, and 9-bar E61 espresso machine — 100% deterministic Blender/Python code in AR, EN & FR.",
    poster: "/images/harfen/reel_4worlds_cover.jpg",
    mp4Url: "/harfen_master_4worlds_4k.mp4",
    youtubeId: "gYQjcvaSO-Y",
    watchUrl: "https://youtube.com/shorts/gYQjcvaSO-Y",
    duration: "01:07",
    accent: "#FFB400",
    tags: ["4K 2160×3840", "Blender 5.2", "Trilingual RTL", "Zero AI Video"],
  },
  {
    id: "reel-15",
    badgeAr: "الهدية التفاعلية · #15",
    badgeEn: "VIRAL 4TH-WALL HIT",
    titleAr: "50 بوست و14 متابع بس؟! مازن حاول يغش",
    titleEn: "50 Posts & Only 14 Followers?! Mazen Tried to Cheat",
    taglineAr:
      "كوميديا كسر الجدار الرابع بالكود: مازن بيمسح العداد، ماريا بتقفشه لايف، وأينشتاين مذهول مع سوبرنوفا 3D.",
    taglineEn:
      "Code-driven fourth-wall comedy: Genie Mazen scrubs the follower count live while Mariya & Clay Einstein break the UI frame.",
    poster: "/images/harfen/reel_15_cover.jpg",
    youtubeId: "veesqdCwsZ8",
    watchUrl: "https://youtube.com/shorts/veesqdCwsZ8",
    duration: "00:22",
    accent: "#00C2D4",
    tags: ["Remotion 4K", "SciPy 10ms RMS", "VP9 Alpha", "3D HUD"],
  },
  {
    id: "walk10-styles",
    badgeAr: "Three.js + GLSL Shaders",
    badgeEn: "ZERO MANUAL KEYFRAMES",
    titleAr: "10 ستايلات بصرية 3D.. صفر فريم يدوي",
    titleEn: "10 Visual 3D Styles. Zero Manual Keyframes.",
    taglineAr:
      "محرك حركة واحدة بيتحول عبر 10 خامات وشادرز مبرمجة في ثواني من السيليكون للنيون والزجاج.",
    taglineEn:
      "Single procedural rig morphing cleanly across 10 shader materials in pure React Three Fiber & GLSL.",
    poster: "/images/harfen/reel_walk10_cover.jpg",
    youtubeId: "sQ77Ltw2WXY",
    watchUrl: "https://youtube.com/shorts/sQ77Ltw2WXY",
    duration: "00:12",
    accent: "#FF2E93",
    tags: ["Three.js", "GLSL", "10 Materials", "Code-to-Cinema"],
  },
  {
    id: "ep5-out-of-scope",
    badgeAr: "ملف 05 · خارج النطاق",
    badgeEn: "EPISODE 05 TEASER",
    titleAr: "ليه الوكيل الذكي فشل في اختبار الأمان؟",
    titleEn: "Out of Scope — Autonomous AI Investigative Teaser",
    taglineAr:
      "قتال 3D مصمم بالكامل بالكود مع إضاءة ديناميكية في Blender وThree.js وتتبع صوتي دقيق.",
    taglineEn:
      "Deterministic 3D choreography rendered cleanly from Blender 5.2 blockers, Three.js lighting rigs & DSP foley.",
    poster: "/images/harfen/reel_ep5_cover.jpg",
    youtubeId: "O31PxDBo470",
    watchUrl: "https://youtube.com/shorts/O31PxDBo470",
    duration: "00:35",
    accent: "#FFB400",
    tags: ["Blender Python", "2048px Shadows", "DSP Foley", "True 4K"],
  },
  {
    id: "alexandria-1953",
    badgeAr: "ثبات الشخصيات · 1953",
    badgeEn: "CHARACTER CONSISTENCY",
    titleAr: "رجعنا بالإسكندرية سنة 1953 بنفس الشخصيات",
    titleEn: "Time Travel to 1953 Alexandria — Zero Drift",
    taglineAr:
      "دمج مازن وماريا وأينشتاين جوه مشاهد سينمائية تاريخية مع الحفاظ على الملامح والروح.",
    taglineEn:
      "Consistent identity anchoring for Mazen, Mariya & Clay Einstein across multi-era lighting & camera shifts.",
    poster: "/images/harfen/reel_time_cover.jpg",
    youtubeId: "BbNSFCzl0sM",
    watchUrl: "https://youtube.com/shorts/BbNSFCzl0sM",
    duration: "00:28",
    accent: "#10B981",
    tags: ["Google Flow", "Seed Consistency", "Color Science", "AR Storytelling"],
  },
];

export const HARFEN_PORTAL_UPDATES: HarfenPortalUpdate[] = [
  {
    version: "v1.5",
    date: "Dec 2026",
    titleAr: "حلقة أينشتاين للمبتدئين بالكود (عربي) + دليل البداية المجاني PDF",
    titleEn: "Released Arabic Beginner Code-Video Guide (Ep. 02) + Free Arabic PDF",
    detailAr:
      "أضفنا حلقة الـ 3 خطوات بالكود بصوت أينشتاين المصري (تزامن كامل مع فترات الصمت الحقيقية + قبل وبعد من كرتون Pip + شرح بلاجنز كلود) مع ملف دليل البداية المجاني PDF للتحميل المباشر.",
    detailEn:
      "Added EinsteinLab Ep. 02 (Arabic) with silence-locked phrase sync, real Pip before/after crops, Claude Plugins flow card, animated YouTube sonar badge & direct Arabic Starter Guide PDF download.",
    status: "live",
  },
  {
    version: "v1.4",
    date: "Dec 2026",
    titleAr: "حلقة معمل أينشتاين بالعربي (Blender → Remotion 4K) + مهارة الـ 4 عوالم الكاملة",
    titleEn: "Released Arabic Einstein Lab 4-Worlds Breakdown (4K) + 4-Worlds Skill",
    detailAr:
      "إضافة التفكيك الهندسي الكامل بالعربية لمشروع الـ 4 عوالم (PCHIP + Cycles IOR 1.77 + كاميرا EEVEE المتواصلة + مزامنة شفايف أينشتاين) مع إتاحة مهارة four-living-worlds-pipeline مباشرة للنسخ والتحميل.",
    detailEn:
      "Published the Egyptian Arabic 4K breakdown of the 4-Living-Worlds Blender-to-Remotion pipeline and added direct access to four-living-worlds-pipeline SKILL.md inside the Harfen Lab hub.",
    status: "live",
  },
  {
    version: "v1.3",
    date: "Dec 2026",
    titleAr: "حلقة الـ 5 إضافات مجانية لـ Claude Code بـ 4K + مزامنة شفايف أينشتاين بالكود",
    titleEn: "Released 5 Free AI Plugins 4K 3D Reel (GLSL Aura + Viseme Lip-Sync)",
    detailAr:
      "إضافة أحدث عرض تعليمي 4K مع شخصيات أينشتاين الصلصال ثلاثية الأبعاد، بوابات Spider-Verse، وموسيقى متزامنة مع الموجات الصوتية بتقنية Remotion و Three.js.",
    detailEn:
      "Added the Arabic 4K 3D technical reel showcasing 5 free Claude Code / MCP plugins with beat-synced FaaFlow GLSL silk veins, 3D sculptures, and code-driven clay visemes.",
    status: "live",
  },
  {
    version: "v1.2",
    date: "Dec 2026",
    titleAr: "فيلم المجلة الـ 3D (4 عوالم في 4K) + تقنية تقليب الصفحات والعدسات بالكود",
    titleEn: "Released 4-Worlds 3D Magazine Showcase (True 4K + PCHIP Camera + AR/EN/FR)",
    detailAr:
      "إضافة أحدث عرض تجاري ثلاثي الأبعاد بالكامل بالكود (Blender 5.2 + Cycles + EEVEE + SciPy DSP) مع ملف الـ 4K المباشر ورابط يوتيوب شورتس.",
    detailEn:
      "Added the flagship 67s deterministic 3D product showcase (Blender 5.2, Fritsch-Carlson PCHIP camera paths, trilingual wipes, and -14 LUFS audio DSP).",
    status: "live",
  },
  {
    version: "v1.1",
    date: "Dec 2026",
    titleAr: "إطلاق مهارة الـ 2D + 3D Spatial Reels + دليل التحويل للإنجليزية",
    titleEn: "Released Harfen Spatial 2D+3D Reel Skill + AR-to-EN Guide",
    detailAr:
      "أول حزمة مفتوحة لمجتمع حرفين ولكن: المعمارية الكاملة + كود الصوت والـ Safe Zones + شروحات الاستخدام.",
    detailEn:
      "Includes complete SKILL.md, 5-act retention template, Arabic opacity fix, -14 LUFS DSP checklist & install steps.",
    status: "live",
  },
  {
    version: "v1.5",
    date: "Coming Next",
    titleAr: "تحديث بوابات الخدمات + دمج شخصيات 3D أصلية (Blender + Rodin MCP)",
    titleEn: "Next Drop: Service Whiteboard Templates + Native 3D Rig Pipeline",
    detailAr:
      "هنحدث البوابة باستمرار بأمثلة عملية لأتمتة الذكاء الاصطناعي، صفحات الخدمات، ودمج مجسمات Blender 3D — ولو عندك أي سؤال ابعتلنا في أي وقت.",
    detailEn:
      "Continuous portal updates adding AI automation breakdowns, live service demos, and Rodin/Blender 3D rigs — direct Q&A open anytime.",
    status: "next",
  },
];
