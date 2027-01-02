import { Metadata } from "next";
import StudioClient from "./StudioClient";

export const metadata: Metadata = {
  title: "Good Brains Studio | Cinematic AI & Optical Engineering",
  description: "Broadcast-quality commercial video production, DaVinci Resolve 20 Fusion color science, and programmatic motion design. Hollywood optical physics for high-ticket enterprise trust.",
  keywords: [
    "AI commercial video production",
    "DaVinci Resolve 20 color science",
    "Good Brains Studio",
    "high retention video editor",
    "TikTok Reels short form video ads",
    "luxury commercial video production",
    "programmatic video Remotion",
    "Fairlight broadcast audio mastering"
  ],
  alternates: {
    canonical: "https://www.goodbrains.pro/studio/",
  },
  icons: {
    icon: "/goodbrains-logo.png",
    shortcut: "/goodbrains-logo.png",
    apple: "/goodbrains-logo.png",
  },
  openGraph: {
    title: "Good Brains Studio | Cinematic AI Commercials & Optical Engineering",
    description: "Transforming raw AI generations into broadcast-grade 4K cinema. Hollywood color science (DaVinci Resolve 20), 35mm anamorphic halation, and Fairlight 32-bit audio mastering.",
    url: "https://www.goodbrains.pro/studio/",
    siteName: "Good Brains Studio",
    images: [
      {
        url: "https://img.youtube.com/vi/r2Sj6q4Mq_s/maxresdefault.jpg",
        width: 1280,
        height: 720,
        alt: "Good Brains Studio Hollywood Cinema Pipeline",
      },
    ],
    locale: "en_US",
    type: "website",
  },
  twitter: {
    card: "summary_large_image",
    title: "Good Brains Studio | Transforming Raw AI Into Hollywood Cinema",
    description: "DaVinci Resolve 20 Fusion color science, anamorphic halation, and Fairlight 32-bit audio mastering.",
    images: ["https://img.youtube.com/vi/r2Sj6q4Mq_s/maxresdefault.jpg"],
  },
  robots: {
    index: true,
    follow: true,
    googleBot: {
      index: true,
      follow: true,
      "max-video-preview": -1,
      "max-image-preview": "large",
      "max-snippet": -1,
    },
  },
};

const jsonLd = {
  "@context": "https://schema.org",
  "@graph": [
    {
      "@type": "Organization",
      "@id": "https://www.goodbrains.pro/#organization",
      "name": "Good Brains Studio",
      "url": "https://www.goodbrains.pro",
      "logo": "https://auto-bath-detailing-melbourne.vercel.app/goodbrains-logo.png",
      "description": "Cinema-grade AI commercial production, Hollywood color science (DaVinci Resolve 20), and programmatic motion design.",
      "sameAs": [
        "https://www.youtube.com/@goodbrains",
        "https://www.linkedin.com/company/goodbrains"
      ]
    },
    {
      "@type": "ProfessionalService",
      "@id": "https://www.goodbrains.pro/studio/#service",
      "name": "Good Brains Studio // Cinematic Video Engineering",
      "url": "https://www.goodbrains.pro/studio/",
      "provider": {
        "@id": "https://www.goodbrains.pro/#organization"
      },
      "serviceType": [
        "Commercial Video Production",
        "Hollywood Color Grading (DaVinci Resolve 20)",
        "High-Retention Short Form Video Ads",
        "Interactive Client Acquisition Portals"
      ],
      "areaServed": "Worldwide"
    },
    {
      "@type": "VideoObject",
      "@id": "https://www.goodbrains.pro/studio/#video-akkari",
      "name": "Akkari Tiling — Transforming Luxury Architectural Surfaces | 4K Commercial Cinema Ad",
      "description": "Cinema commercial engineered for Akkari Tiling Melbourne with DaVinci Resolve 20 color science, 35mm optical halation, and Fairlight 32-bit audio mastering.",
      "thumbnailUrl": [
        "https://img.youtube.com/vi/r2Sj6q4Mq_s/maxresdefault.jpg"
      ],
      "uploadDate": "2026-11-01T00:00:00+00:00",
      "duration": "PT42S",
      "embedUrl": "https://www.youtube-nocookie.com/embed/r2Sj6q4Mq_s",
      "contentUrl": "https://youtube.com/shorts/r2Sj6q4Mq_s",
      "publisher": {
        "@id": "https://www.goodbrains.pro/#organization"
      }
    },
    {
      "@type": "VideoObject",
      "@id": "https://www.goodbrains.pro/studio/#video-belong",
      "name": "Belong — Stop Traveling Like a Tourist | Cultural Intelligence & Narrative Commercial",
      "description": "58-second commercial narrative engineered by Sherif Seif Eldin with DaVinci Resolve color science, dynamic multi-panel split-screen compositing, and acoustic-reactive typographic pacing.",
      "thumbnailUrl": [
        "https://img.youtube.com/vi/ADtXSEZal-Q/maxresdefault.jpg"
      ],
      "uploadDate": "2026-11-19T00:00:00+00:00",
      "duration": "PT58S",
      "embedUrl": "https://www.youtube-nocookie.com/embed/ADtXSEZal-Q",
      "contentUrl": "https://youtube.com/shorts/ADtXSEZal-Q",
      "publisher": {
        "@id": "https://www.goodbrains.pro/#organization"
      }
    },
    {
      "@type": "VideoObject",
      "@id": "https://www.goodbrains.pro/studio/#video-clay",
      "name": "Clay Commercial Suite — Flagship Broadcast Masterpiece | GoodBrains Studio",
      "description": "34-second flagship 3D broadcast commercial with continuous optical flight, custom sound design, and acoustic waveform subtitles for Clay.com.",
      "thumbnailUrl": [
        "https://www.goodbrains.pro/clay-review/thumbnails/clay_master_og.jpg"
      ],
      "uploadDate": "2026-11-05T00:00:00+00:00",
      "duration": "PT34S",
      "contentUrl": "https://www.goodbrains.pro/clay_flagship_33s_masterpiece.mp4",
      "publisher": {
        "@id": "https://www.goodbrains.pro/#organization"
      }
    },
    {
      "@type": "VideoObject",
      "@id": "https://www.goodbrains.pro/studio/#video-ai-workflows",
      "name": "Autonomous AI Workflows — The Assistant Era is Dead",
      "description": "Dynamic 9:16 vertical commercial reframed for viral retention on TikTok, Reels, and YouTube Shorts.",
      "thumbnailUrl": [
        "https://img.youtube.com/vi/FYcQeFGnW3o/maxresdefault.jpg"
      ],
      "uploadDate": "2026-10-25T00:00:00+00:00",
      "duration": "PT55S",
      "embedUrl": "https://www.youtube-nocookie.com/embed/FYcQeFGnW3o",
      "publisher": {
        "@id": "https://www.goodbrains.pro/#organization"
      }
    },
    {
      "@type": "VideoObject",
      "@id": "https://www.goodbrains.pro/studio/#video-walk10-styles",
      "name": "10 Styles. 0 Manual Frames — Pure Code 3D Walk Engine",
      "description": "Procedural Three.js and GLSL shader transformation showcase rendering 10 distinct 3D visual styles over a single skeletal walk cycle with zero manual keyframes.",
      "thumbnailUrl": [
        "https://www.goodbrains.pro/images/studio/walk10_styles_en_poster.jpg"
      ],
      "uploadDate": "2026-11-30T00:00:00+00:00",
      "duration": "PT12S",
      "contentUrl": "https://www.goodbrains.pro/walk10_styles_en_master.mp4",
      "embedUrl": "https://www.youtube-nocookie.com/embed/DSky4XCgPy8",
      "sameAs": "https://youtube.com/shorts/DSky4XCgPy8",
      "publisher": {
        "@id": "https://www.goodbrains.pro/#organization"
      }
    },
    {
      "@type": "VideoObject",
      "@id": "https://www.goodbrains.pro/studio/#video-ep5-out-of-scope",
      "name": "Out of Scope (Episode 05) — Autonomous AI Investigative Teaser",
      "description": "35-second True 4K programmatic 3D documentary teaser engineered with Blender 5.2, Three.js 2048px shadows, 3-camera optical grammar, and 10ms SciPy DSP vocal-locked subtitles.",
      "thumbnailUrl": [
        "https://www.goodbrains.pro/images/studio/ep5_teaser_en_poster.jpg"
      ],
      "uploadDate": "2026-12-02T00:00:00+00:00",
      "duration": "PT35S",
      "contentUrl": "https://www.goodbrains.pro/ep5_teaser_en_master.mp4",
      "publisher": {
        "@id": "https://www.goodbrains.pro/#organization"
      }
    },
    {
      "@type": "VideoObject",
      "@id": "https://www.goodbrains.pro/studio/#video-einstein-lab-4worlds",
      "name": "4 Living 3D Worlds in Pure Python — Blender 5.2 + Remotion 4.0 Architecture Breakdown",
      "description": "57.6-second technical breakdown engineered with Blender 5.2 BPY geometry, Fritsch-Carlson PCHIP zero-overshoot camera splines, Cycles IOR 1.77 sapphire refraction, 10ms SciPy audio-driven gears, WebGL Normal-Map clay Einstein relighting, and -14.7 LUFS ducked mastering.",
      "thumbnailUrl": [
        "https://www.goodbrains.pro/images/studio/einstein_lab_4worlds_og.jpg"
      ],
      "uploadDate": "2026-12-15T00:00:00+00:00",
      "duration": "PT58S",
      "contentUrl": "https://www.goodbrains.pro/einstein_lab_4worlds_breakdown.mp4",
      "embedUrl": "https://www.youtube-nocookie.com/embed/c6iikkPvouE",
      "sameAs": "https://youtube.com/shorts/c6iikkPvouE",
      "publisher": {
        "@id": "https://www.goodbrains.pro/#organization"
      }
    },
    {
      "@type": "VideoObject",
      "@id": "https://www.goodbrains.pro/studio/#video-pip-2d-to-3d",
      "name": "2D to 3D in Pure Blender Python ($0, No AI Video) — GoodBrains × StatLocked",
      "description": "11.2-second procedural 3D character rebuild engineered in Blender 5.2 Python (BPY) with symmetric 2-bone analytic IK, 3-band cel shading, Solidify ink outlines, and EEVEE Next rendering at 2.1s/frame on a Quadro K2200.",
      "thumbnailUrl": [
        "https://www.goodbrains.pro/images/studio/goodbrains_pip_2d_to_3d_og.jpg"
      ],
      "uploadDate": "2026-12-29T00:00:00+00:00",
      "duration": "PT11S",
      "contentUrl": "https://www.goodbrains.pro/goodbrains_pip_2d_to_3d.mp4",
      "embedUrl": "https://www.youtube-nocookie.com/embed/uzl092flyFY",
      "sameAs": "https://youtube.com/shorts/uzl092flyFY",
      "publisher": {
        "@id": "https://www.goodbrains.pro/#organization"
      }
    },
    {
      "@type": "VideoObject",
      "@id": "https://www.goodbrains.pro/studio/#video-statlocked-ep01-breakdown",
      "name": "$100 vs $400M Heist — Built 100% in Pure Python + Blender 5.2 | GoodBrains × StatLocked",
      "description": "28-second vertical pipeline breakdown showcasing StatLocked Episode 01 Chapter 1: pure Blender 5.2 BPY casino heist with 100+ procedural 3D guests, live 3D CCTV control room, ±0.35mm raycasted table contact, 4-frame monotonic V-fold bill animation, ElevenLabs v4 heist narration, and zero-phase NumPy FFT audio mastering (46.4% → 3.0% sub mud).",
      "thumbnailUrl": [
        "https://www.goodbrains.pro/images/studio/goodbrains_statlocked_ep01_og.jpg"
      ],
      "uploadDate": "2027-01-02T00:00:00+00:00",
      "duration": "PT28S",
      "contentUrl": "https://www.goodbrains.pro/goodbrains_statlocked_ep01_breakdown.mp4",
      "embedUrl": "https://www.youtube-nocookie.com/embed/WRQIn2y8bos",
      "sameAs": "https://youtube.com/shorts/WRQIn2y8bos",
      "publisher": {
        "@id": "https://www.goodbrains.pro/#organization"
      }
    }
  ]
};

export default function StudioPage() {
  return (
    <>
      <script
        type="application/ld+json"
        dangerouslySetInnerHTML={{ __html: JSON.stringify(jsonLd) }}
      />
      <StudioClient />
    </>
  );
}
