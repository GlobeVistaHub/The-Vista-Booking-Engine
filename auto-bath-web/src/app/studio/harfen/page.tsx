import { Metadata } from "next";
import HarfenLabClient from "./HarfenLabClient";

export const metadata: Metadata = {
  title: "Harfen W Laken | Arabic AI Cinema, 2D+3D Motion Skills & Guides",
  description:
    "Interactive Harfen W Laken hub on Good Brains Studio: download the 2D+3D Spatial Reel SKILL.md, learn Arabic-to-English viral adaptation, watch YouTube/Reels breakdowns, and explore AI automation services.",
  alternates: {
    canonical: "https://www.goodbrains.pro/studio/harfen/",
  },
  openGraph: {
    title: "Harfen W Laken | 2D+3D Spatial Reels Skill & Arabic AI Studio Lab",
    description:
      "Free SKILL.md, explanatory documentation, Arabic-to-English localization blueprint, and live YouTube showcase powered by Code-to-Cinema.",
    url: "https://www.goodbrains.pro/studio/harfen/",
    siteName: "Good Brains Studio",
    images: [
      {
        url: "https://www.goodbrains.pro/images/harfen/reel_einstein_lab_ar_cover.jpg",
        width: 1080,
        height: 1920,
        alt: "Harfen W Laken — Blender to Remotion 4-Living-Worlds 3D Pipeline (4K AR)",
      },
    ],
    type: "website",
  },
};

export default function HarfenLabPage() {
  return <HarfenLabClient />;
}
