"use client";

import { useState, useEffect, useRef } from "react";
import { motion, AnimatePresence, useMotionValue, useSpring, useTransform } from "framer-motion";
import Link from "next/link";
import { 
  Film, 
  Layers, 
  Sparkles, 
  Sliders, 
  Eye, 
  CheckCircle2, 
  ArrowRight, 
  ShieldCheck, 
  ExternalLink,
  Cpu,
  MonitorPlay,
  Activity,
  Play,
  RotateCw,
  Zap,
  Volume2,
  VolumeX,
  Wand2,
  Crosshair,
  Gauge,
  BarChart3,
  AlertTriangle,
  Radio,
  ArrowUp,
  Smartphone,
  Copy,
  Download,
  Terminal,
  ChevronDown,
  ChevronUp,
  Mail
} from "lucide-react";
import {
  FOUR_WORLDS_SKILL_META,
  FOUR_WORLDS_SKILL_STEPS,
  FOUR_WORLDS_SKILL_MARKDOWN_RAW,
} from "./fourWorldsSkillContent";

interface NodeData {
  id: string;
  name: string;
  category: "input" | "color" | "optical" | "tracking" | "composite" | "output";
  role: string;
  whyAILacksThis: string;
  clientROI: string;
  status: string;
  ireLevel: string;
  x: number;
  y: number;
  scopeProfile: {
    saturation: string;
    statusText: string;
    isLegal: boolean;
    lumaPeak: string;
    blackFloor: string;
    activeTargets: string[];
    tracePath: string;
    redIRE: number;
    greenIRE: number;
    blueIRE: number;
  };
}

const FUSION_NODES: NodeData[] = [
  {
    id: "MediaIn1",
    name: "MediaIn 1 [AI Diffusion]",
    category: "input",
    role: "Ingests raw high-resolution diffusion passes with strict seed & character prompt adherence.",
    whyAILacksThis: "Raw AI generation has plastic skin texture, digital edge artifacts, and zero physical lens physics.",
    clientROI: "Allows rapid conceptual generation at 10% the cost of practical production filming.",
    status: "100% RAW PASS",
    ireLevel: "0 - 100 IRE",
    x: 40,
    y: 85,
    scopeProfile: {
      saturation: "118.4%",
      statusText: "NON-LEGAL CHROMA CLIPPING",
      isLegal: false,
      lumaPeak: "109 IRE (CLIPPING)",
      blackFloor: "0.0 IRE (CRUSHED)",
      activeTargets: ["R", "B", "Mg"],
      tracePath: "M 95 105 Q 60 70 35 45 Q 65 30 110 50 Q 170 65 160 140 Q 120 170 75 145 Z",
      redIRE: 98,
      greenIRE: 65,
      blueIRE: 95
    }
  },
  {
    id: "BrightnessContrast1",
    name: "BrightnessContrast 1",
    category: "color",
    role: "Compresses hyper-blown digital highlights and recovers shadow detail into a cinema-grade Log curve.",
    whyAILacksThis: "Standard AI outputs suffer from crushed blacks and oversaturated neon highlights.",
    clientROI: "Guarantees broadcast compliance for commercial television and premium streaming specs.",
    status: "LOG COMPRESSION",
    ireLevel: "18% MID-GREY",
    x: 230,
    y: 85,
    scopeProfile: {
      saturation: "28.5%",
      statusText: "LOG S-CURVE COMPRESSION",
      isLegal: true,
      lumaPeak: "72 IRE (EXPANDABLE)",
      blackFloor: "12 IRE (PROTECTED)",
      activeTargets: [],
      tracePath: "M 98 102 Q 90 92 85 88 Q 95 85 105 90 Q 112 95 110 108 Q 105 112 98 102 Z",
      redIRE: 55,
      greenIRE: 52,
      blueIRE: 50
    }
  },
  {
    id: "LumaKeyer1",
    name: "LumaKeyer 1 [Highlight Isolation]",
    category: "optical",
    role: "Separates luminance highlights (>85 IRE) to generate organic light-bleed around subjects.",
    whyAILacksThis: "Without highlight isolation, digital lighting feels 'pasted on' rather than emanating from the scene.",
    clientROI: "Creates subconscious viewer belief that physical light sources genuinely exist in the room.",
    status: "LUMA ISOLATION",
    ireLevel: ">85 IRE",
    x: 420,
    y: 35,
    scopeProfile: {
      saturation: "34.0%",
      statusText: "HIGHLIGHT LUMA ISOLATION",
      isLegal: true,
      lumaPeak: "89 IRE (ISOLATED)",
      blackFloor: "0.0 IRE",
      activeTargets: ["Yl", "R"],
      tracePath: "M 97 103 Q 92 80 88 55 Q 102 50 112 60 Q 118 78 108 104 Z",
      redIRE: 88,
      greenIRE: 82,
      blueIRE: 60
    }
  },
  {
    id: "ColorCorrector1",
    name: "ColorCorrector 1 [Film Print LUT]",
    category: "color",
    role: "Applies custom Kodak 2383 density curves, shifting highlights into warm amber and shadows into deep teal.",
    whyAILacksThis: "Stock AI color palettes look like generic video-game graphics without film stock chemistry.",
    clientROI: "Instantly communicates luxury prestige and cinematic production value to high-net-worth buyers.",
    status: "KODAK 2383 MATRIX",
    ireLevel: "DCI-P3 GAMUT",
    x: 420,
    y: 135,
    scopeProfile: {
      saturation: "68.2%",
      statusText: "KODAK 2383 TEAL/AMBER SPLIT",
      isLegal: true,
      lumaPeak: "94 IRE",
      blackFloor: "4.5 IRE",
      activeTargets: ["R", "Yl", "Cy"],
      tracePath: "M 96 104 Q 80 82 55 60 Q 75 65 95 85 Q 120 115 145 135 Q 125 130 96 104 Z",
      redIRE: 78,
      greenIRE: 60,
      blueIRE: 72
    }
  },
  {
    id: "SoftGlow1",
    name: "SoftGlow 1 [Anamorphic Halation]",
    category: "optical",
    role: "Simulates optical light halation where intense photons bleed across camera sensor photodiode wells.",
    whyAILacksThis: "AI generators produce razor-sharp, sterile pixel edges that immediately register as fake.",
    clientROI: "Softens digital edges into authentic cinema glass, eliminating viewer skepticism.",
    status: "HALATION ACTIVE",
    ireLevel: "RED-FRINGE 650nm",
    x: 610,
    y: 35,
    scopeProfile: {
      saturation: "74.5%",
      statusText: "650nm RED OPTICAL HALATION",
      isLegal: true,
      lumaPeak: "96 IRE",
      blackFloor: "5.0 IRE",
      activeTargets: ["R", "Mg"],
      tracePath: "M 95 105 Q 75 75 42 58 Q 68 50 92 78 Q 112 90 120 108 Q 105 118 95 105 Z",
      redIRE: 92,
      greenIRE: 64,
      blueIRE: 58
    }
  },
  {
    id: "FilmGrain1",
    name: "FilmGrain 1 [35mm Photochemical]",
    category: "optical",
    role: "Synthesizes randomized silver-halide organic grain clusters responding non-linearly to luminance.",
    whyAILacksThis: "AI videos have static digital noise or unnatural digital smoothing during motion.",
    clientROI: "Binds CGI/AI composite layers into a unified cinematic photographic texture.",
    status: "35MM 500T GRAIN",
    ireLevel: "ORGANIC DITHER",
    x: 610,
    y: 135,
    scopeProfile: {
      saturation: "56.8%",
      statusText: "35MM SILVER-HALIDE DITHER",
      isLegal: true,
      lumaPeak: "95 IRE",
      blackFloor: "6.2 IRE",
      activeTargets: ["Cy", "Yl"],
      tracePath: "M 94 106 Q 84 88 72 78 Q 90 74 104 84 Q 124 96 116 112 Q 102 116 94 106 Z",
      redIRE: 70,
      greenIRE: 68,
      blueIRE: 69
    }
  },
  {
    id: "LensDistort1",
    name: "LensDistort 1 [Anamorphic Barrel]",
    category: "optical",
    role: "Adds subtle 1.33x horizontal optical squeeze and radial barrel chromatic aberration at edge boundaries.",
    whyAILacksThis: "AI images are rendered mathematically flat with zero physical optical aberration.",
    clientROI: "Replicates high-end Master Anamorphic glass ($45,000 lenses) on a fractional digital budget.",
    status: "BARREL CHROMATIC",
    ireLevel: "0.015 SQUEEZE",
    x: 800,
    y: 35,
    scopeProfile: {
      saturation: "62.0%",
      statusText: "1.33x ANAMORPHIC GLASS SQUEEZE",
      isLegal: true,
      lumaPeak: "95 IRE",
      blackFloor: "5.5 IRE",
      activeTargets: ["B", "Cy"],
      tracePath: "M 92 108 Q 78 95 65 92 Q 85 80 110 82 Q 135 90 130 112 Q 110 118 92 108 Z",
      redIRE: 68,
      greenIRE: 65,
      blueIRE: 76
    }
  },
  {
    id: "PlanarTracker1",
    name: "PlanarTracker 1 [Sub-Pixel Track]",
    category: "tracking",
    role: "Locks UI graphics, brand logos, or replacement textures to surface geometry in perspective 3D space.",
    whyAILacksThis: "AI cannot naturally composite client trademarks onto shifting fabric or curved glass without drifting.",
    clientROI: "Enables flawless client product placement and hyper-accurate brand identity compliance.",
    status: "SURFACE LOCK 99.8%",
    ireLevel: "6-DOF PERSPECTIVE",
    x: 800,
    y: 135,
    scopeProfile: {
      saturation: "54.2%",
      statusText: "6-DOF 0.02px SUB-PIXEL LOCK",
      isLegal: true,
      lumaPeak: "93 IRE",
      blackFloor: "5.0 IRE",
      activeTargets: ["G", "Cy"],
      tracePath: "M 96 104 Q 88 92 80 85 Q 100 82 110 88 Q 118 98 112 110 Q 104 112 96 104 Z",
      redIRE: 66,
      greenIRE: 74,
      blueIRE: 68
    }
  },
  {
    id: "Polygon1",
    name: "Polygon 1 [Power Window Alpha]",
    category: "composite",
    role: "Feathered Bezier masks isolating actor faces and commercial focal points for localized exposure enhancement.",
    whyAILacksThis: "Generic prompt modifications alter the entire frame, destroying composition consistency.",
    clientROI: "Maintains absolute editorial control over lighting emphasis, directing viewer gaze directly to the CTA.",
    status: "FEATHERED ALPHA",
    ireLevel: "64-PT BEZIER",
    x: 990,
    y: 85,
    scopeProfile: {
      saturation: "59.4%",
      statusText: "FEATHERED POWER WINDOW MASK",
      isLegal: true,
      lumaPeak: "97 IRE",
      blackFloor: "4.8 IRE",
      activeTargets: ["R", "Yl"],
      tracePath: "M 95 105 Q 82 85 68 70 Q 92 68 112 80 Q 128 100 115 115 Q 102 118 95 105 Z",
      redIRE: 82,
      greenIRE: 70,
      blueIRE: 62
    }
  },
  {
    id: "MediaOut1",
    name: "MediaOut 1 [ProRes 4444 XQ / 4K]",
    category: "output",
    role: "Delivers 12-bit RGB 4:4:4 master stream formatted for global broadcast and digital cinema distribution.",
    whyAILacksThis: "Standard AI downloads are 8-bit compressed H.264 MP4s riddled with compression macroblocking.",
    clientROI: "Gives clients pristine broadcast-grade assets that never degrade on 85-inch 4K HDR displays.",
    status: "PRORES 4444 MASTER",
    ireLevel: "REC.2020 HDR",
    x: 1180,
    y: 85,
    scopeProfile: {
      saturation: "74.9%",
      statusText: "100% EBU R103 / REC.709 LEGAL",
      isLegal: true,
      lumaPeak: "95.0 IRE (LEGAL)",
      blackFloor: "5.0 IRE (LEGAL)",
      activeTargets: ["R", "Mg", "B", "Cy", "G", "Yl"],
      tracePath: "M 96 104 Q 72 82 50 65 Q 70 55 96 75 Q 128 85 142 125 Q 118 135 96 104 Z",
      redIRE: 80,
      greenIRE: 72,
      blueIRE: 75
    }
  }
];

// Node Connections for SVG Bezier cables
const NODE_EDGES = [
  { from: "MediaIn1", to: "BrightnessContrast1" },
  { from: "BrightnessContrast1", to: "LumaKeyer1" },
  { from: "BrightnessContrast1", to: "ColorCorrector1" },
  { from: "LumaKeyer1", to: "SoftGlow1" },
  { from: "ColorCorrector1", to: "FilmGrain1" },
  { from: "SoftGlow1", to: "LensDistort1" },
  { from: "FilmGrain1", to: "PlanarTracker1" },
  { from: "LensDistort1", to: "Polygon1" },
  { from: "PlanarTracker1", to: "Polygon1" },
  { from: "Polygon1", to: "MediaOut1" },
];

// Kinetic text animation variants
const kineticText: any = {
  hidden: { opacity: 0, rotateX: -90, y: 50 },
  visible: {
    opacity: 1,
    rotateX: 0,
    y: 0,
    transition: { type: "spring", damping: 15, stiffness: 100 }
  }
};

const staggerContainer: any = {
  hidden: { opacity: 0 },
  visible: { opacity: 1, transition: { staggerChildren: 0.08 } }
};

// Cinematic Anamorphic Optical Flare & Bokeh Horizon (Touch & Audio-Reactive)
interface HorizonProps {
  coreBeamRef?: React.MutableRefObject<HTMLDivElement | null>;
  diamondStarRef?: React.MutableRefObject<HTMLDivElement | null>;
  halationRef?: React.MutableRefObject<HTMLDivElement | null>;
  outerStreakRef?: React.MutableRefObject<HTMLDivElement | null>;
  ambientBloomRef?: React.MutableRefObject<HTMLDivElement | null>;
}

function AnamorphicOpticalHorizon({
  coreBeamRef,
  diamondStarRef,
  halationRef,
  outerStreakRef,
  ambientBloomRef
}: HorizonProps = {}) {
  const containerRef = useRef<HTMLDivElement>(null);
  const [isInteracting, setIsInteracting] = useState(false);

  // Motion physics spring for silky responsive glint tracking
  const rawX = useMotionValue(0);
  const springX = useSpring(rawX, { stiffness: 180, damping: 22, mass: 0.5 });
  const bloomX = useTransform(springX, (v) => v * 0.65);

  // Parallax transforms for the 6 bokeh motes
  const mote0X = useTransform(springX, (v) => v * 0.22);
  const mote1X = useTransform(springX, (v) => v * 0.38);
  const mote2X = useTransform(springX, (v) => v * 0.16);
  const mote3X = useTransform(springX, (v) => v * 0.42);
  const mote4X = useTransform(springX, (v) => v * 0.28);
  const mote5X = useTransform(springX, (v) => v * 0.34);
  const moteTransforms = [mote0X, mote1X, mote2X, mote3X, mote4X, mote5X];

  const handlePointerMove = (e: React.PointerEvent<HTMLDivElement>) => {
    if (!containerRef.current) return;
    const rect = containerRef.current.getBoundingClientRect();
    const relX = e.clientX - (rect.left + rect.width / 2);
    const maxRange = rect.width * 0.44;
    const clampedX = Math.max(-maxRange, Math.min(maxRange, relX));
    rawX.set(clampedX);
    setIsInteracting(true);
  };

  const handlePointerDown = (e: React.PointerEvent<HTMLDivElement>) => {
    try {
      (e.currentTarget as HTMLElement).setPointerCapture(e.pointerId);
    } catch {}
    handlePointerMove(e);
  };

  const handlePointerUp = (e: React.PointerEvent<HTMLDivElement>) => {
    try {
      (e.currentTarget as HTMLElement).releasePointerCapture(e.pointerId);
    } catch {}
    rawX.set(0);
    setIsInteracting(false);
  };

  const handlePointerLeave = () => {
    rawX.set(0);
    setIsInteracting(false);
  };

  return (
    <div 
      ref={containerRef}
      onPointerDown={handlePointerDown}
      onPointerMove={handlePointerMove}
      onPointerUp={handlePointerUp}
      onPointerLeave={handlePointerLeave}
      onPointerCancel={handlePointerLeave}
      className="relative my-7 sm:my-9 w-full max-w-5xl mx-auto flex flex-col items-center justify-center select-none group cursor-ew-resize touch-pan-y py-4 px-2 overflow-visible"
    >
      {/* 1. Ambient Volumetric Lens Bloom (Behind Streak - Broad, Reactive, Anamorphic) */}
      <div 
        ref={ambientBloomRef}
        className="absolute w-full h-12 sm:h-16 bg-gradient-to-r from-transparent via-[#00C2D4]/25 via-white/35 to-transparent blur-xl pointer-events-none -top-4 transition-[opacity,transform] duration-75" 
        style={{ opacity: 0.15, transform: 'scaleY(1)' }}
      />
      <motion.div 
        style={{ x: bloomX }}
        className="absolute w-1/2 h-8 bg-gradient-to-r from-transparent via-[#FF6600]/10 to-transparent blur-lg pointer-events-none -top-4" 
      />

      {/* 2. Horizontal Anamorphic Flare Streak Beam */}
      <div className="relative w-full flex items-center justify-center pointer-events-none overflow-visible">
        {/* Outer Tapering Flare Horizon (Audio-Reactive: expands scale on kick hits) */}
        <div 
          ref={outerStreakRef}
          className="w-full h-[1.5px] bg-gradient-to-r from-transparent via-[#00C2D4]/50 via-white/70 to-transparent transition-[opacity,transform] duration-75 pointer-events-none" 
          style={{ opacity: 0.45, transform: 'scaleX(1)' }}
        />

        {/* High-Intensity Core Laser Beam (Audio-Reactive: physically surges across screen 44% -> 96% width on kick drum hits!) */}
        <div
          ref={coreBeamRef}
          className="absolute h-[3px] rounded-full bg-gradient-to-r from-transparent via-[#00C2D4] via-white to-transparent transition-[width,height,filter,opacity] duration-75 pointer-events-none"
          style={{
            width: "44%",
            height: "3px",
            filter: "drop-shadow(0 0 10px rgba(0, 194, 212, 0.7))",
            opacity: 0.65
          }}
        />

        {/* 3. Central Optical Aperture Star & Diamond Glint */}
        <motion.div 
          style={{ x: springX }}
          className="absolute flex items-center justify-center"
        >
          {/* Audio-reactive Diamond star container */}
          <div ref={diamondStarRef} className="flex items-center justify-center transition-transform duration-75">
            {/* Subtle Precision Lens Reticle */}
            <div className="absolute w-6 h-[1px] bg-white/40 pointer-events-none" />
            <div className="absolute h-3 w-[1px] bg-white/40 pointer-events-none" />

            {/* 4-Point Cinema Diamond Star Flare */}
            <motion.svg
              viewBox="0 0 24 24"
              className="w-4 h-4 sm:w-5 sm:h-5 text-white filter drop-shadow-[0_0_8px_rgba(0,194,212,0.9)] pointer-events-none"
              animate={{ 
                rotate: [0, 90, 0] 
              }}
              transition={{ duration: 4.5, repeat: Infinity, ease: "easeInOut" }}
            >
              <path
                d="M 12 0 Q 12 12 24 12 Q 12 12 12 24 Q 12 12 0 12 Q 12 12 12 0 Z"
                fill="#FFFFFF"
                fillOpacity="0.9"
              />
            </motion.svg>

            {/* Core White Photon Point */}
            <div className="w-1.5 h-1.5 rounded-full bg-white blur-[0.4px] filter drop-shadow-[0_0_4px_rgba(255,255,255,0.9)]" />
          </div>

          {/* Chromatic Red/Amber Halation Edge (Audio-Reactive: expands on bass drop) */}
          <div
            ref={halationRef}
            className="absolute w-8 h-8 rounded-full bg-gradient-to-tr from-[#00C2D4]/35 via-white/20 to-[#FF6600]/35 blur-[3px] pointer-events-none transition-[transform,opacity] duration-75"
            style={{ transform: "scale(1)", opacity: 0.3 }}
          />
        </motion.div>
      </div>

      {/* 4. Film Optics Demarcation (Lowered with mt-5, boosted size for crisp desktop & mobile legibility) */}
      <motion.div 
        initial={{ opacity: 0 }}
        animate={{ opacity: 1 }}
        className="mt-4 sm:mt-5 flex items-center justify-center flex-wrap gap-2 sm:gap-3 text-[10px] sm:text-[11.5px] font-mono font-medium tracking-[0.18em] sm:tracking-[0.24em] uppercase text-white/80 pointer-events-none"
      >
        <span className="text-[#00C2D4] font-bold">2.39:1</span>
        <span className="w-1.5 h-1.5 rounded-full bg-[#00C2D4]/40" />
        <span className="text-white/90 font-semibold tracking-wider">1.33x ANAMORPHIC OPTICAL FLARE</span>
        <span className="w-1.5 h-1.5 rounded-full bg-[#FF6600]/40" />
        <span className="text-[#FF6600] font-bold">650nm HALATION</span>
      </motion.div>

      {/* 5. Interactive Scrubber Indicator Badge (High contrast & crystal-clear readability on mobile) */}
      <div className="mt-2.5 px-3.5 py-1 rounded-full bg-black/60 border border-white/15 backdrop-blur-md flex items-center justify-center gap-2 text-[10px] sm:text-xs font-mono tracking-wider uppercase text-white/90 shadow-[0_0_15px_rgba(0,194,212,0.15)] pointer-events-none transition-all">
        <span className={`w-2 h-2 rounded-full shrink-0 ${isInteracting ? "bg-[#FF6600] animate-ping" : "bg-[#00C2D4] animate-pulse"}`} />
        <span className={isInteracting ? "text-[#FF6600] font-bold" : "text-[#00C2D4] font-bold"}>
          {isInteracting ? "OPTICAL FLARE DEFLECTING" : "SCRUB WITH CURSOR OR TOUCH TO DEFLECT FLARE"}
        </span>
      </div>

      {/* 6. Cinematic Floating Bokeh Motes / Dust Light Particles (With Parallax Cursor/Finger Deflection) */}
      <div className="absolute inset-x-0 -top-6 -bottom-6 pointer-events-none overflow-visible">
        {[
          { x: "16%", y: "25%", size: 3, delay: 0, color: "#00C2D4" },
          { x: "26%", y: "75%", size: 2, delay: 0.8, color: "#FFFFFF" },
          { x: "38%", y: "20%", size: 2.5, delay: 1.4, color: "#00C2D4" },
          { x: "62%", y: "80%", size: 2, delay: 0.5, color: "#FF6600" },
          { x: "74%", y: "30%", size: 3, delay: 1.9, color: "#00C2D4" },
          { x: "85%", y: "70%", size: 2, delay: 1.1, color: "#FFFFFF" },
        ].map((mote, i) => (
          <motion.div
            key={`mote-${i}`}
            className="absolute rounded-full"
            style={{
              left: mote.x,
              top: mote.y,
              width: `${mote.size}px`,
              height: `${mote.size}px`,
              backgroundColor: mote.color,
              boxShadow: `0 0 8px ${mote.color}`,
              x: moteTransforms[i]
            }}
            animate={{
              y: [0, -12, 0],
              opacity: [0.15, 0.75, 0.15]
            }}
            transition={{
              duration: 3.2 + (i * 0.4),
              repeat: Infinity,
              delay: mote.delay,
              ease: "easeInOut"
            }}
          />
        ))}
      </div>
    </div>
  );
}


const DSP_BAR_DURATIONS = [
  '0.65s', '0.85s', '0.5s', '1.1s', '0.7s', '0.95s', '0.6s', '1.2s',
  '0.75s', '0.9s', '0.55s', '1.05s', '0.8s', '0.65s', '1.15s', '0.7s',
  '0.9s', '0.6s', '1.0s', '0.8s'
];

const DSP_BAR_DELAYS = [
  '0ms', '120ms', '40ms', '200ms', '80ms', '160ms', '30ms', '180ms',
  '90ms', '140ms', '60ms', '220ms', '100ms', '50ms', '170ms', '70ms',
  '130ms', '40ms', '190ms', '110ms'
];

interface AudioControlsProps {
  isPlaying: boolean;
  isDucked: boolean;
  togglePlay: () => void;
  headerBarsRef: React.MutableRefObject<(HTMLDivElement | null)[]>;
  headerPeakCapsRef: React.MutableRefObject<(HTMLDivElement | null)[]>;
  headerContainerRef: React.MutableRefObject<HTMLDivElement | null>;
}

function HeaderFrequencyVisualizer({
  isPlaying,
  isDucked,
  togglePlay,
  headerBarsRef,
  headerPeakCapsRef,
  headerContainerRef
}: AudioControlsProps) {
  return (
    <div className="flex items-center justify-center sm:justify-start gap-2 w-full sm:w-auto">
      {/* Interactive Sound Engine Toggle */}
      <button
        onClick={togglePlay}
        onTouchStart={() => {}}
        className={`flex items-center gap-1 sm:gap-1.5 px-2 sm:px-3 py-1 sm:py-1.5 rounded-lg border text-xs font-mono transition-all duration-300 shrink-0 active:scale-95 active:brightness-125 ${
          isPlaying
            ? 'bg-[#00C2D4]/20 border-[#00C2D4] text-[#00C2D4] shadow-[0_0_20px_rgba(0,194,212,0.45)]'
            : isDucked
            ? 'bg-amber-500/15 border-amber-500/40 text-amber-300 shadow-[0_0_15px_rgba(245,158,11,0.2)]'
            : 'bg-black/70 border-white/15 text-white/70 hover:text-white hover:border-white/30'
        }`}
        title={isPlaying ? 'Mute Studio Audio' : isDucked ? 'Video Active (Click to force resume)' : 'Start 48kHz DSP Studio Audio'}
      >
        {isPlaying ? (
          <Volume2 size={12} className="text-[#00C2D4] animate-pulse shrink-0" />
        ) : isDucked ? (
          <VolumeX size={12} className="text-amber-400 shrink-0" />
        ) : (
          <VolumeX size={12} className="text-white/40 shrink-0" />
        )}
        <span className="font-bold tracking-wider text-[9px] sm:text-[11px] whitespace-nowrap">
          {isPlaying ? 'DSP LIVE' : isDucked ? 'DUCKED' : 'DSP'}
        </span>
      </button>

      {/* Real-time Mastering Grade Spectrum Analyzer: Visible on Mobile (8 bars) & Full Desktop (20 bars) */}
      <div 
        ref={headerContainerRef}
        onClick={togglePlay}
        onTouchStart={() => {}}
        className="flex items-end gap-[2px] sm:gap-[3px] h-6 sm:h-7 px-1.5 sm:px-2.5 py-1 bg-black/80 border border-white/15 rounded-lg cursor-pointer transition-[transform] duration-150 select-none shadow-[0_0_12px_rgba(0,194,212,0.15)] active:scale-95 active:border-[#00C2D4]/50 shrink-0"
        title="Fairlight Mastering Spectrum Analyzer - Click to Toggle"
      >
        {Array.from({ length: 20 }).map((_, i) => (
          <div 
            key={i} 
            className={`relative w-[2px] sm:w-[3px] h-full flex items-end ${i >= 12 ? 'hidden sm:flex' : 'flex'}`}
          >
            {/* Multi-Color Mastering Gradient Stem: Cyan -> Amber -> Coral */}
            <div
              ref={(el) => {
                if (headerBarsRef.current) headerBarsRef.current[i] = el;
              }}
              className="w-full rounded-t-[1px] sm:rounded-t-[1.5px] transition-[height] duration-75"
              style={{
                height: '4px',
                background: 'linear-gradient(to top, #00C2D4 0%, #00C2D4 55%, #FFB800 82%, #FF2E93 100%)',
                boxShadow: '0 0 6px rgba(0,194,212,0.45)'
              }}
            />
            {/* Floating Phosphor Peak-Cap with Gravity Decay */}
            <div
              ref={(el) => {
                if (headerPeakCapsRef.current) headerPeakCapsRef.current[i] = el;
              }}
              className="absolute left-0 w-full h-[1.5px] bg-white rounded-full transition-[bottom] duration-75 pointer-events-none opacity-40 shadow-[0_0_6px_#FFFFFF]"
              style={{
                bottom: '4px',
              }}
            />
          </div>
        ))}

        {/* Live Broadcast Audio Telemetry Badge */}
        <div className="flex items-center gap-1.5 ml-2 pl-2 border-l border-white/10 hidden xl:flex">
          <div className={`w-1.5 h-1.5 rounded-full transition-all duration-150 ${isPlaying ? 'bg-[#00C2D4] shadow-[0_0_8px_#00C2D4] animate-pulse' : 'bg-white/20'}`} />
          <span className="text-[9.5px] font-mono tracking-wider text-white/50 uppercase">
            {isPlaying ? 'FAIRLIGHT -14 LUFS' : '32-Bit Float'}
          </span>
        </div>
      </div>
    </div>
  );
}

// Live Interactive Reactive Vectorscope & RGB Parade Inspector
interface ScopeProps {
  node: NodeData;
}

function OpticalScopeInspector({ node }: ScopeProps) {
  const [scopeMode, setScopeMode] = useState<"vectorscope" | "rgbParade">("vectorscope");
  const p = node.scopeProfile;

  return (
    <div className={`p-5 rounded-3xl bg-[#090909] border transition-all duration-300 relative overflow-hidden shadow-2xl ${
      p.isLegal ? "border-[#00C2D4]/30" : "border-red-500/50 shadow-[0_0_30px_rgba(239,68,68,0.2)]"
    }`}>
      
      {/* Scope Header & Mode Switcher */}
      <div className="flex items-center justify-between mb-3 border-b border-white/10 pb-3">
        <div className="flex items-center gap-2">
          <Crosshair size={14} className={p.isLegal ? "text-[#00C2D4]" : "text-red-400 animate-pulse"} />
          <span className="text-[11px] font-mono uppercase tracking-wider font-bold text-white">
            OPTICAL SCOPE
          </span>
        </div>

        <div className="flex items-center gap-1 bg-white/5 p-1 rounded-lg border border-white/10 text-[10px] font-mono">
          <button
            onClick={() => setScopeMode("vectorscope")}
            className={`px-2 py-0.5 rounded transition-all ${
              scopeMode === "vectorscope" ? "bg-[#00C2D4] text-black font-bold" : "text-white/60 hover:text-white"
            }`}
          >
            VECTORSCOPE
          </button>
          <button
            onClick={() => setScopeMode("rgbParade")}
            className={`px-2 py-0.5 rounded transition-all ${
              scopeMode === "rgbParade" ? "bg-[#00C2D4] text-black font-bold" : "text-white/60 hover:text-white"
            }`}
          >
            RGB PARADE
          </button>
        </div>
      </div>

      {/* Scope Status Banner */}
      <div className={`mb-4 px-3 py-1.5 rounded-xl border flex items-center justify-between text-[10px] font-mono font-bold ${
        p.isLegal 
          ? "bg-[#00C2D4]/10 border-[#00C2D4]/30 text-[#00C2D4]" 
          : "bg-red-500/15 border-red-500/40 text-red-400"
      }`}>
        <span className="flex items-center gap-1.5">
          {!p.isLegal && <AlertTriangle size={12} className="animate-bounce" />}
          {p.statusText}
        </span>
        <span>SAT: {p.saturation}</span>
      </div>

      {/* Scope Mode 1: Dynamic Vectorscope with Node-Reactive Trace */}
      {scopeMode === "vectorscope" ? (
        <div className="relative w-full aspect-square max-w-[210px] mx-auto flex items-center justify-center my-2">
          <svg viewBox="0 0 200 200" className="w-full h-full">
            {/* Circular Graticule Rings */}
            <circle cx="100" cy="100" r="92" fill="none" stroke="#222" strokeWidth="1" />
            <circle cx="100" cy="100" r="67" fill="none" stroke="#00C2D4" strokeOpacity="0.25" strokeDasharray="3 3" />
            <circle cx="100" cy="100" r="35" fill="none" stroke="#333" strokeWidth="1" />

            {/* Crosshairs */}
            <line x1="8" y1="100" x2="192" y2="100" stroke="#222" strokeWidth="1" />
            <line x1="100" y1="8" x2="100" y2="192" stroke="#222" strokeWidth="1" />

            {/* Skin Tone Indicator Line (I-Bar) */}
            <line x1="100" y1="100" x2="45" y2="45" stroke="#FF6600" strokeWidth="1.5" strokeDasharray="4 2" />
            <text x="32" y="38" fill="#FF6600" fontSize="7" fontFamily="monospace">I-SKIN</text>

            {/* Target Boxes (R, Mg, B, Cy, G, Yl) - Dynamic Glow on Target Hit */}
            {[
              { id: "R", x: 45, y: 70, color: "#FF4444" },
              { id: "Mg", x: 70, y: 45, color: "#E6007A" },
              { id: "B", x: 145, y: 70, color: "#0066FF" },
              { id: "Cy", x: 145, y: 125, color: "#00C2D4" },
              { id: "G", x: 70, y: 145, color: "#00FF66" },
              { id: "Yl", x: 45, y: 125, color: "#FFCC00" }
            ].map((target) => {
              const isHit = p.activeTargets.includes(target.id);
              return (
                <g key={target.id}>
                  <rect
                    x={target.x}
                    y={target.y}
                    width="10"
                    height="10"
                    fill={isHit ? target.color : "none"}
                    fillOpacity={isHit ? 0.4 : 0}
                    stroke={target.color}
                    strokeWidth={isHit ? 1.8 : 0.8}
                    className={isHit ? "filter drop-shadow-[0_0_6px_currentColor]" : ""}
                  />
                  <text
                    x={target.x > 100 ? target.x + 13 : target.x - 10}
                    y={target.y + 8}
                    fill={isHit ? target.color : "#666"}
                    fontSize="7"
                    fontFamily="monospace"
                    fontWeight={isHit ? "bold" : "normal"}
                  >
                    {target.id}
                  </text>
                </g>
              );
            })}

            {/* Dynamic Node-Specific Chroma Cloud Path */}
            <motion.path
              key={node.id}
              d={p.tracePath}
              initial={{ scale: 0.8, opacity: 0 }}
              animate={{ scale: 1, opacity: 1 }}
              transition={{ duration: 0.35, ease: "easeOut" }}
              fill={p.isLegal ? "#00C2D4" : "#EF4444"}
              fillOpacity={p.isLegal ? 0.35 : 0.55}
              stroke={p.isLegal ? "#00C2D4" : "#EF4444"}
              strokeWidth="2"
            />
          </svg>
        </div>
      ) : (
        /* Scope Mode 2: RGB Waveform Parade */
        <div className="h-[200px] flex items-end justify-between gap-3 px-3 py-2 bg-black/60 rounded-xl border border-white/10 my-2">
          {/* Red Channel */}
          <div className="flex-1 flex flex-col items-center h-full justify-between">
            <span className="text-[9px] font-mono text-red-400 font-bold">R CHANNEL</span>
            <div className="w-full flex-1 flex items-end justify-center px-2">
              <motion.div
                initial={{ height: 0 }}
                animate={{ height: `${p.redIRE}%` }}
                transition={{ duration: 0.4 }}
                className="w-full bg-gradient-to-t from-red-950 to-red-500 rounded-t-sm relative shadow-[0_0_15px_rgba(239,68,68,0.5)]"
              >
                <span className="absolute -top-4 left-1/2 -translate-x-1/2 text-[8px] font-mono text-red-300">
                  {p.redIRE}%
                </span>
              </motion.div>
            </div>
            <span className="text-[8px] font-mono text-white/30">0-100 IRE</span>
          </div>

          {/* Green Channel */}
          <div className="flex-1 flex flex-col items-center h-full justify-between">
            <span className="text-[9px] font-mono text-green-400 font-bold">G CHANNEL</span>
            <div className="w-full flex-1 flex items-end justify-center px-2">
              <motion.div
                initial={{ height: 0 }}
                animate={{ height: `${p.greenIRE}%` }}
                transition={{ duration: 0.4 }}
                className="w-full bg-gradient-to-t from-green-950 to-green-500 rounded-t-sm relative shadow-[0_0_15px_rgba(34,197,94,0.5)]"
              >
                <span className="absolute -top-4 left-1/2 -translate-x-1/2 text-[8px] font-mono text-green-300">
                  {p.greenIRE}%
                </span>
              </motion.div>
            </div>
            <span className="text-[8px] font-mono text-white/30">0-100 IRE</span>
          </div>

          {/* Blue Channel */}
          <div className="flex-1 flex flex-col items-center h-full justify-between">
            <span className="text-[9px] font-mono text-blue-400 font-bold">B CHANNEL</span>
            <div className="w-full flex-1 flex items-end justify-center px-2">
              <motion.div
                initial={{ height: 0 }}
                animate={{ height: `${p.blueIRE}%` }}
                transition={{ duration: 0.4 }}
                className="w-full bg-gradient-to-t from-blue-950 to-blue-500 rounded-t-sm relative shadow-[0_0_15px_rgba(59,130,246,0.5)]"
              >
                <span className="absolute -top-4 left-1/2 -translate-x-1/2 text-[8px] font-mono text-blue-300">
                  {p.blueIRE}%
                </span>
              </motion.div>
            </div>
            <span className="text-[8px] font-mono text-white/30">0-100 IRE</span>
          </div>
        </div>
      )}

      {/* Scope Footer Telemetry */}
      <div className="grid grid-cols-2 gap-2 text-[9px] font-mono pt-3 border-t border-white/10 text-white/60">
        <div>PEAK: <span className="text-white font-bold">{p.lumaPeak}</span></div>
        <div>BLACK: <span className="text-white font-bold">{p.blackFloor}</span></div>
      </div>

    </div>
  );
}

// ================= FAIRLIGHT AUDIO PIPELINE DATA & COMPONENTS =================

interface EQBand {
  id: number;
  name: string;
  type: "HPF" | "Bell" | "Notch" | "HighShelf" | "DeEsser";
  freq: string;
  gain: string;
  q: string;
  cx: number;
  cy: number;
  role: string;
  whyAILacksThis: string;
  clientROI: string;
  fairlightModule: string;
  curvePath: string;
  fillPath: string;
  telemetryNote: string;
}

const FLAT_BYPASS_PATH = "M 0 110 C 60 110 70 110 85 110 C 130 110 160 110 195 110 C 230 110 270 110 310 110 C 350 110 380 110 415 110 C 450 110 470 110 495 110 C 515 110 530 110 550 110 C 570 110 590 110 600 110";
const FLAT_BYPASS_FILL = "M 0 110 C 60 110 70 110 85 110 C 130 110 160 110 195 110 C 230 110 270 110 310 110 C 350 110 380 110 415 110 C 450 110 470 110 495 110 C 515 110 530 110 550 110 C 570 110 590 110 600 110 L 600 110 L 0 110 Z";

const EQ_RTA_BARS = [
  { x: 28, width: 9, baseY: 178, height: 16 },
  { x: 46, width: 9, baseY: 172, height: 24 },
  { x: 64, width: 9, baseY: 164, height: 36 },
  { x: 82, width: 9, baseY: 156, height: 48 },
  { x: 100, width: 9, baseY: 150, height: 58 },
  { x: 118, width: 9, baseY: 145, height: 68 },
  { x: 136, width: 9, baseY: 140, height: 76 },
  { x: 154, width: 9, baseY: 136, height: 84 },
  { x: 172, width: 9, baseY: 132, height: 92 },
  { x: 190, width: 9, baseY: 128, height: 96 }, // 420Hz mud region
  { x: 208, width: 9, baseY: 134, height: 86 },
  { x: 226, width: 9, baseY: 138, height: 80 },
  { x: 244, width: 9, baseY: 142, height: 72 },
  { x: 262, width: 9, baseY: 146, height: 66 },
  { x: 280, width: 9, baseY: 142, height: 74 },
  { x: 298, width: 9, baseY: 137, height: 82 },
  { x: 316, width: 9, baseY: 132, height: 89 },
  { x: 334, width: 9, baseY: 127, height: 94 },
  { x: 352, width: 9, baseY: 124, height: 90 },
  { x: 370, width: 9, baseY: 120, height: 86 },
  { x: 388, width: 9, baseY: 116, height: 92 },
  { x: 406, width: 9, baseY: 110, height: 102 }, // 3.4kHz dialogue presence region
  { x: 424, width: 9, baseY: 118, height: 90 },
  { x: 442, width: 9, baseY: 126, height: 78 },
  { x: 460, width: 9, baseY: 134, height: 70 },
  { x: 478, width: 9, baseY: 140, height: 64 },
  { x: 496, width: 9, baseY: 146, height: 56 }, // 7.2kHz sibilance region
  { x: 514, width: 9, baseY: 150, height: 48 },
  { x: 532, width: 9, baseY: 156, height: 40 },
  { x: 550, width: 9, baseY: 160, height: 34 },
  { x: 568, width: 9, baseY: 166, height: 26 }
];

const FAIRLIGHT_EQ_BANDS: EQBand[] = [
  {
    id: 1,
    name: "Band 1: High-Pass Filter (HPF)",
    type: "HPF",
    freq: "80 Hz",
    gain: "-18 dB/oct",
    q: "0.71 (Butterworth)",
    cx: 80,
    cy: 165,
    role: "Sub-bass roll-off eliminating non-musical infrasonic mud, microphone wind rumble, and AI generator low-frequency artifacts.",
    whyAILacksThis: "Generative voice and ambient sound engines produce unnatural sub-40Hz DC rumble that distorts smartphone speakers and car subwoofers.",
    clientROI: "Prevents blown speaker distortion; maximizes acoustic headroom so master sounds louder and punchier at equal volume.",
    fairlightModule: "Fairlight Channel HPF Filter",
    curvePath: "M 0 215 C 30 215 55 200 80 165 C 115 130 160 120 195 148 C 230 148 270 110 310 125 C 350 120 380 90 415 82 C 450 78 470 110 495 138 C 515 125 530 90 550 86 C 570 84 590 85 600 85",
    fillPath: "M 0 215 C 30 215 55 200 80 165 C 115 130 160 120 195 148 C 230 148 270 110 310 125 C 350 120 380 90 415 82 C 450 78 470 110 495 138 C 515 125 530 90 550 86 C 570 84 590 85 600 85 L 600 110 L 0 110 Z",
    telemetryNote: "SUB-BASS HPF ACTIVE: Infrasonic DC mud rolled off (-18dB/oct at 80Hz)"
  },
  {
    id: 2,
    name: "Band 2: Low-Mid Resonant Scoop",
    type: "Notch",
    freq: "420 Hz",
    gain: "-4.8 dB",
    q: "3.4 (Surgical)",
    cx: 195,
    cy: 148,
    role: "Deep surgical attenuation of the synthetic 'cardboard box' resonance inherent in generative neural speech models.",
    whyAILacksThis: "AI voice clones and diffusion ambiances exhibit severe 350-500Hz algorithmic boxiness that instantly flags the commercial as amateur or fake.",
    clientROI: "Transforms hollow, robotic AI voiceovers into intimate, warm, physical studio-recorded vocal tracks.",
    fairlightModule: "Fairlight 6-Band Parametric EQ",
    curvePath: "M 0 200 C 60 195 70 170 85 140 C 130 115 155 110 195 168 C 235 168 270 110 310 125 C 350 120 380 90 415 82 C 450 78 470 110 495 138 C 515 125 530 90 550 86 C 570 84 590 85 600 85",
    fillPath: "M 0 200 C 60 195 70 170 85 140 C 130 115 155 110 195 168 C 235 168 270 110 310 125 C 350 120 380 90 415 82 C 450 78 470 110 495 138 C 515 125 530 90 550 86 C 570 84 590 85 600 85 L 600 110 L 0 110 Z",
    telemetryNote: "420Hz NOTCH ACTIVE: Synthetic AI cardboard boxiness scooped (-4.8dB, Q=3.4)"
  },
  {
    id: 3,
    name: "Band 3: Formant Neutralizer",
    type: "Bell",
    freq: "1.4 kHz",
    gain: "-1.5 dB",
    q: "2.1 (Moderate)",
    cx: 310,
    cy: 125,
    role: "Gentle dip in the nasal acoustic register to tame harsh phase whistling and digital comb filtering.",
    whyAILacksThis: "Diffusion vocoders introduce metallic phase cancellations and telephone-like nasal spikes between 1kHz and 2kHz.",
    clientROI: "Ensures the voiceover sits naturally in the mix, giving the commercial believable human warmth.",
    fairlightModule: "Fairlight 6-Band Parametric EQ",
    curvePath: "M 0 200 C 60 195 70 170 85 140 C 130 115 160 115 195 148 C 230 148 265 110 310 142 C 355 142 380 90 415 82 C 450 78 470 110 495 138 C 515 125 530 90 550 86 C 570 84 590 85 600 85",
    fillPath: "M 0 200 C 60 195 70 170 85 140 C 130 115 160 115 195 148 C 230 148 265 110 310 142 C 355 142 380 90 415 82 C 450 78 470 110 495 138 C 515 125 530 90 550 86 C 570 84 590 85 600 85 L 600 110 L 0 110 Z",
    telemetryNote: "1.4kHz FORMANT ATTENUATED: Nasal digital vocoder whistling smoothed"
  },
  {
    id: 4,
    name: "Band 4: Commercial Presence Peak",
    type: "Bell",
    freq: "3.4 kHz",
    gain: "+3.2 dB",
    q: "1.8 (Musical)",
    cx: 415,
    cy: 82,
    role: "Hollywood dialogue punch and clarity boost that cuts through complex cinematic orchestral scores and sound effects.",
    whyAILacksThis: "AI tracks sound muffled and submerged behind background music because synthetic stems lack transient bite.",
    clientROI: "100% dialogue intelligibility on Instagram, TikTok, YouTube, and noisy mobile environments without raising volume.",
    fairlightModule: "Fairlight 6-Band Parametric EQ",
    curvePath: "M 0 200 C 60 195 70 170 85 140 C 130 115 160 115 195 148 C 230 148 270 110 310 125 C 350 115 375 70 415 62 C 455 62 470 110 495 138 C 515 125 530 90 550 86 C 570 84 590 85 600 85",
    fillPath: "M 0 200 C 60 195 70 170 85 140 C 130 115 160 115 195 148 C 230 148 270 110 310 125 C 350 115 375 70 415 62 C 455 62 470 110 495 138 C 515 125 530 90 550 86 C 570 84 590 85 600 85 L 600 110 L 0 110 Z",
    telemetryNote: "3.4kHz PRESENCE LIFTED: Hollywood dialogue punch boosted (+3.2dB, Q=1.8)"
  },
  {
    id: 5,
    name: "Band 5: Spectral De-Esser",
    type: "DeEsser",
    freq: "7.2 kHz",
    gain: "-5.5 dB",
    q: "4.2 (Dynamic)",
    cx: 495,
    cy: 138,
    role: "Frequency-targeted dynamic de-essing that eliminates ear-piercing sibilance ('S', 'T', 'SH') without dulling overall brilliance.",
    whyAILacksThis: "Neural text-to-speech generates piercing sibilant hiss that physically hurts listener ears on AirPods and high-end headphones.",
    clientROI: "Eliminates listener acoustic fatigue, driving 40% higher commercial video completion rates.",
    fairlightModule: "Fairlight Dynamic Spectral De-Esser",
    curvePath: "M 0 200 C 60 195 70 170 85 140 C 130 115 160 115 195 148 C 230 148 270 110 310 125 C 350 120 380 90 415 82 C 450 78 465 115 495 156 C 525 156 530 90 550 86 C 570 84 590 85 600 85",
    fillPath: "M 0 200 C 60 195 70 170 85 140 C 130 115 160 115 195 148 C 230 148 270 110 310 125 C 350 120 380 90 415 82 C 450 78 465 115 495 156 C 525 156 530 90 550 86 C 570 84 590 85 600 85 L 600 110 L 0 110 Z",
    telemetryNote: "7.2kHz SIBILANCE DAMPENED: Ear-piercing vocal sibilants clamped (-5.5dB dynamic)"
  },
  {
    id: 6,
    name: "Band 6: Hollywood Silk High-Shelf",
    type: "HighShelf",
    freq: "12.5 kHz",
    gain: "+2.8 dB",
    q: "0.8 (Smooth)",
    cx: 550,
    cy: 86,
    role: "Ultra-high-frequency shelf adding air, acoustic space, and high-fidelity sheen reminiscent of million-dollar cinema dubbing stages.",
    whyAILacksThis: "AI audio models are typically trained on 22kHz or 32kHz sample rates with steep 10kHz low-pass cutoffs that sound flat and dead.",
    clientROI: "Bestows an immediate luxury acoustic polish that commands enterprise brand prestige.",
    fairlightModule: "Fairlight High-Frequency Silk Shelf",
    curvePath: "M 0 200 C 60 195 70 170 85 140 C 130 115 160 115 195 148 C 230 148 270 110 310 125 C 350 120 380 90 415 82 C 450 78 470 110 495 138 C 515 110 530 75 550 68 C 570 65 590 65 600 65",
    fillPath: "M 0 200 C 60 195 70 170 85 140 C 130 115 160 115 195 148 C 230 148 270 110 310 125 C 350 120 380 90 415 82 C 450 78 470 110 495 138 C 515 110 530 75 550 68 C 570 65 590 65 600 65 L 600 110 L 0 110 Z",
    telemetryNote: "12.5kHz SILK SHELF ACTIVE: Luxury 20kHz acoustic air & sheen engaged (+2.8dB)"
  }
];

interface DynamicsBand {
  id: string;
  range: string;
  role: string;
  ratio: string;
  attack: string;
  release: string;
  threshold: string;
  gainReduction: number;
  color: string;
}

const FAIRLIGHT_DYNAMICS_BANDS: DynamicsBand[] = [
  {
    id: "LOW",
    range: "20 Hz – 160 Hz",
    role: "Sub-weight stabilization; prevents bass thumps from triggering global limiter pumping.",
    ratio: "3.2:1",
    attack: "15 ms",
    release: "120 ms",
    threshold: "-22 dBFS",
    gainReduction: -3.5,
    color: "#00C2D4"
  },
  {
    id: "LOW-MID",
    range: "160 Hz – 1.2 kHz",
    role: "Tames acoustic body and vocal warmth; prevents muddy clouding during loud orchestral climaxes.",
    ratio: "2.5:1",
    attack: "25 ms",
    release: "180 ms",
    threshold: "-18 dBFS",
    gainReduction: -2.8,
    color: "#FF6600"
  },
  {
    id: "HIGH-MID",
    range: "1.2 kHz – 6.0 kHz",
    role: "Voice intelligibility lock; holds spoken word upfront regardless of background Foley intensity.",
    ratio: "3.0:1",
    attack: "10 ms",
    release: "90 ms",
    threshold: "-16 dBFS",
    gainReduction: -4.5,
    color: "#00FF66"
  },
  {
    id: "HIGH",
    range: "6.0 kHz – 20 kHz",
    role: "Air and transient peak limiter; keeps high-frequency sparkle pristine under lossy streaming compression.",
    ratio: "2.0:1",
    attack: "5 ms",
    release: "60 ms",
    threshold: "-14 dBFS",
    gainReduction: -1.8,
    color: "#E6007A"
  }
];

// Animated Studio Sound Engineer with Headphones and Thumbs Up!
function SoundEngineerAvatar() {
  return (
    <div className="relative w-40 h-40 sm:w-56 sm:h-56 mx-auto flex items-center justify-center">
      {/* Outer Acoustic Waves */}
      <motion.div
        animate={{ scale: [1, 1.15, 1], opacity: [0.25, 0.65, 0.25] }}
        transition={{ duration: 2, repeat: Infinity, ease: "easeInOut" }}
        className="absolute inset-0 rounded-full border border-[#00C2D4]/30 bg-[#00C2D4]/5 blur-[2px]"
      />
      <motion.div
        animate={{ scale: [1.1, 1.3, 1.1], opacity: [0.1, 0.4, 0.1] }}
        transition={{ duration: 2, repeat: Infinity, delay: 0.35, ease: "easeInOut" }}
        className="absolute inset-0 rounded-full border border-[#00C2D4]/20 blur-[6px]"
      />

      {/* Main Character SVG */}
      <motion.svg
        viewBox="0 0 240 240"
        className="w-full h-full relative z-10 overflow-visible"
        animate={{ y: [0, -3.5, 0] }}
        transition={{ duration: 1.4, repeat: Infinity, ease: "easeInOut" }}
      >
        <defs>
          <linearGradient id="headphoneGrad" x1="0%" y1="0%" x2="100%" y2="100%">
            <stop offset="0%" stopColor="#00E5FF" />
            <stop offset="100%" stopColor="#00838F" />
          </linearGradient>
          <linearGradient id="skinGrad" x1="0%" y1="0%" x2="0%" y2="100%">
            <stop offset="0%" stopColor="#E0AC69" />
            <stop offset="100%" stopColor="#C68642" />
          </linearGradient>
          <linearGradient id="hoodieGrad" x1="0%" y1="0%" x2="100%" y2="100%">
            <stop offset="0%" stopColor="#1E232A" />
            <stop offset="100%" stopColor="#0F1216" />
          </linearGradient>
          <filter id="cyanGlow" x="-20%" y="-20%" width="140%" height="140%">
            <feGaussianBlur stdDeviation="4" result="blur" />
            <feComposite in="SourceGraphic" in2="blur" operator="over" />
          </filter>
        </defs>

        {/* Shoulders & Studio Hoodie */}
        <path
          d="M 40 220 C 50 170 85 160 120 160 C 155 160 190 170 200 220 Z"
          fill="url(#hoodieGrad)"
          stroke="#2A303C"
          strokeWidth="2"
        />
        {/* Hoodie Collar / Drawstrings */}
        <path d="M 105 162 L 120 185 L 135 162" stroke="#00C2D4" strokeWidth="2" fill="none" opacity="0.6" />

        {/* Neck */}
        <rect x="106" y="132" width="28" height="34" rx="4" fill="#C68642" />

        {/* Head Base */}
        <g>
          {/* Face */}
          <ellipse cx="120" cy="105" rx="36" ry="42" fill="url(#skinGrad)" />

          {/* Hair / Cap Style */}
          <path
            d="M 84 95 C 84 62 100 52 120 52 C 140 52 156 62 156 95 C 150 82 135 80 120 80 C 105 80 90 82 84 95 Z"
            fill="#1A1C20"
          />

          {/* Stylish Studio Glasses */}
          <rect x="92" y="94" width="22" height="14" rx="3" fill="#111" stroke="#00C2D4" strokeWidth="1.8" />
          <rect x="126" y="94" width="22" height="14" rx="3" fill="#111" stroke="#00C2D4" strokeWidth="1.8" />
          <line x1="114" y1="101" x2="126" y2="101" stroke="#00C2D4" strokeWidth="2" />
          {/* Glasses Lens Reflection */}
          <line x1="95" y1="97" x2="105" y2="105" stroke="#00C2D4" strokeWidth="1" opacity="0.6" />
          <line x1="129" y1="97" x2="139" y2="105" stroke="#00C2D4" strokeWidth="1" opacity="0.6" />

          {/* Nose & Confident Smirk */}
          <path d="M 119 110 L 117 118 L 122 118" stroke="#9E642A" strokeWidth="1.8" fill="none" strokeLinecap="round" />
          <path d="M 110 128 Q 120 135 130 128" stroke="#3D2314" strokeWidth="2.5" fill="none" strokeLinecap="round" />

          {/* Studio Headphone Headband */}
          <path
            d="M 76 102 C 72 50 168 50 164 102"
            fill="none"
            stroke="#1E232A"
            strokeWidth="10"
            strokeLinecap="round"
          />
          <path
            d="M 82 95 C 80 56 160 56 158 95"
            fill="none"
            stroke="#00C2D4"
            strokeWidth="2.5"
            opacity="0.8"
          />

          {/* Left Headphone Earcup */}
          <g>
            <rect x="70" y="85" width="16" height="42" rx="8" fill="#15181E" stroke="#00C2D4" strokeWidth="2" />
            <circle cx="78" cy="106" r="4" fill="#00C2D4" filter="url(#cyanGlow)" />
            {/* Audio Wave lines from Left Ear */}
            <motion.path
              d="M 64 96 A 12 12 0 0 0 64 116"
              fill="none"
              stroke="#00C2D4"
              strokeWidth="2"
              animate={{ opacity: [0.2, 1, 0.2], x: [0, -4, 0] }}
              transition={{ duration: 1.2, repeat: Infinity }}
            />
            <motion.path
              d="M 58 90 A 18 18 0 0 0 58 122"
              fill="none"
              stroke="#00C2D4"
              strokeWidth="2"
              animate={{ opacity: [0.1, 0.8, 0.1], x: [0, -6, 0] }}
              transition={{ duration: 1.2, repeat: Infinity, delay: 0.2 }}
            />
          </g>

          {/* Right Headphone Earcup */}
          <g>
            <rect x="154" y="85" width="16" height="42" rx="8" fill="#15181E" stroke="#00C2D4" strokeWidth="2" />
            <circle cx="162" cy="106" r="4" fill="#00C2D4" filter="url(#cyanGlow)" />
            {/* Audio Wave lines from Right Ear */}
            <motion.path
              d="M 176 96 A 12 12 0 0 1 176 116"
              fill="none"
              stroke="#00C2D4"
              strokeWidth="2"
              animate={{ opacity: [0.2, 1, 0.2], x: [0, 4, 0] }}
              transition={{ duration: 1.2, repeat: Infinity }}
            />
            <motion.path
              d="M 182 90 A 18 18 0 0 1 182 122"
              fill="none"
              stroke="#00C2D4"
              strokeWidth="2"
              animate={{ opacity: [0.1, 0.8, 0.1], x: [0, 6, 0] }}
              transition={{ duration: 1.2, repeat: Infinity, delay: 0.2 }}
            />
          </g>
        </g>

        {/* THUMBS UP HAND (Bottom Right Foreground) */}
        <motion.g
          animate={{ scale: [1, 1.08, 1], y: [0, -3, 0] }}
          transition={{ duration: 1.4, repeat: Infinity, ease: "easeInOut" }}
        >
          {/* Forearm / Wrist */}
          <path d="M 175 220 L 180 185 L 198 190 L 195 220 Z" fill="#C68642" />
          <path d="M 170 215 L 202 215" stroke="#1E232A" strokeWidth="5" strokeLinecap="round" />

          {/* Fist Body */}
          <circle cx="186" cy="178" r="13" fill="#E0AC69" stroke="#9E642A" strokeWidth="1.5" />
          
          {/* Folded Fingers Detail */}
          <path d="M 178 174 Q 186 172 194 174" stroke="#9E642A" strokeWidth="1.5" fill="none" />
          <path d="M 177 180 Q 186 178 194 180" stroke="#9E642A" strokeWidth="1.5" fill="none" />
          <path d="M 178 186 Q 186 184 194 186" stroke="#9E642A" strokeWidth="1.5" fill="none" />

          {/* EXTENDED THUMB UP */}
          <path
            d="M 179 174 C 176 155 178 142 186 142 C 193 142 193 154 191 172 Z"
            fill="#E0AC69"
            stroke="#9E642A"
            strokeWidth="1.8"
          />

          {/* Thumbs Up Glow / Star Accent */}
          <motion.path
            d="M 186 134 L 188 138 L 192 138 L 189 141 L 190 145 L 186 143 L 182 145 L 183 141 L 180 138 L 184 138 Z"
            fill="#00C2D4"
            filter="url(#cyanGlow)"
            animate={{ scale: [0.8, 1.25, 0.8], rotate: [0, 20, 0] }}
            transition={{ duration: 1.4, repeat: Infinity }}
          />
        </motion.g>
      </motion.svg>
    </div>
  );
}

// Interactive Block-by-Block Fairlight Audio Console
function FairlightAudioConsole() {
  const [currentStage, setCurrentStage] = useState<number>(1);
  const [selectedBand, setSelectedBand] = useState<EQBand>(FAIRLIGHT_EQ_BANDS[1]); // Band 2 (420Hz Notch)
  const [isSimulatingAudio, setIsSimulatingAudio] = useState<boolean>(false);
  const [autoCameraActive, setAutoCameraActive] = useState<boolean>(false);
  const [isEqBypassed, setIsEqBypassed] = useState<boolean>(false);

  // Autonomous vertical camera glide references
  const stageAreaRef = useRef<HTMLDivElement>(null);
  const headerRef = useRef<HTMLDivElement>(null);

  const stages = [
    { num: 1, label: "Parametric EQ", desc: "6-Band Surgical Sculpting" },
    { num: 2, label: "Spectral De-Esser", desc: "Sibilance Suppression" },
    { num: 3, label: "Multiband Dynamics", desc: "4-Band Pumping Prevention" },
    { num: 4, label: "Loudness & Limiter", desc: "-14 LUFS & True Peak" },
    { num: 5, label: "Master Approved", desc: "Sound Engineer Sign-off 👍" }
  ];

  // Autonomous Camera Glide: Smoothly frames and centers active audio stage in viewport
  const glideCameraToStage = (stageNum: number = currentStage) => {
    if (typeof window === "undefined" || !stageAreaRef.current) return;
    
    // Defer slightly to ensure the new stage DOM element has mounted
    setTimeout(() => {
      if (!stageAreaRef.current) return;
      const rect = stageAreaRef.current.getBoundingClientRect();
      const scrollTop = window.pageYOffset || document.documentElement.scrollTop;
      const viewportHeight = window.innerHeight;
      const navBarClearance = 72; // sticky header clearance
      const availableHeight = viewportHeight - navBarClearance;

      let targetY: number;

      if (stageNum === 5) {
        // Stage 5 is the animated Sound Engineer Avatar
        // Center the avatar and sign-off card directly in the visible screen!
        const centerOffset = Math.max(0, (availableHeight - rect.height) / 2);
        targetY = rect.top + scrollTop - navBarClearance - centerOffset;
      } else if (rect.height <= availableHeight) {
        // If block fits within available viewport, center it smoothly!
        const centerOffset = (availableHeight - rect.height) / 2;
        targetY = rect.top + scrollTop - navBarClearance - Math.max(10, centerOffset);
      } else {
        // If card is taller than viewport (e.g. mobile Stage 1), position comfortably with breathing room
        targetY = rect.top + scrollTop - navBarClearance - 8;
      }

      window.scrollTo({
        top: Math.max(0, Math.round(targetY)),
        behavior: "smooth"
      });
    }, 90);
  };

  const scrollToHeader = () => {
    if (typeof window === "undefined" || !headerRef.current) return;
    const rect = headerRef.current.getBoundingClientRect();
    const scrollTop = window.pageYOffset || document.documentElement.scrollTop;
    window.scrollTo({
      top: Math.max(0, rect.top + scrollTop - 85),
      behavior: "smooth"
    });
  };

  const handleSelectStage = (num: number) => {
    setCurrentStage(num);
    // On mobile screens, smoothly glide camera to show stage grid
    if (typeof window !== "undefined" && window.innerWidth < 1024) {
      setTimeout(() => {
        glideCameraToStage(num);
      }, 60);
    }
  };

  const runAudioSimulation = () => {
    if (isSimulatingAudio) return;
    setIsSimulatingAudio(true);
    setAutoCameraActive(true);
    let stage = 1;
    setCurrentStage(1);

    // AUTONOMOUS CAMERA TRACKING: Glide down immediately so mobile viewers see Stage 1 live!
    glideCameraToStage(1);

    const interval = setInterval(() => {
      stage += 1;
      if (stage <= 5) {
        setCurrentStage(stage);
        // Autonomously keep the active grid centered in view
        glideCameraToStage(stage);
      } else {
        clearInterval(interval);
        // Final Stage 5 Sign-off: Calmly stay on Stage 5 and smoothly fade out tracking indicator with ZERO jerk
        setTimeout(() => {
          setIsSimulatingAudio(false);
          setAutoCameraActive(false);
        }, 2500);
      }
    }, 2100); // 2.1s per stage gives optimal tempo for camera tracking and telemetry absorption
  };

  return (
    <section className="max-w-7xl mx-auto px-4 sm:px-6 py-8 sm:py-10 space-y-8 sm:space-y-10 relative z-10">
      
      {/* Fairlight Header */}
      <div ref={headerRef} className="bg-[#0A0A0A] border border-white/10 rounded-2xl sm:rounded-3xl p-5 sm:p-8 shadow-2xl relative overflow-hidden">
        <div className="flex flex-col lg:flex-row items-start lg:items-center justify-between gap-6 border-b border-white/10 pb-6 mb-6">
          <div>
            <div className="flex flex-wrap items-center gap-2 mb-2">
              <span className="px-2.5 py-1 bg-[#00C2D4]/10 border border-[#00C2D4]/30 text-[#00C2D4] font-mono text-[10px] sm:text-xs uppercase tracking-widest font-bold rounded">
                DaVinci Resolve 20 Fairlight
              </span>
              <span className="px-2.5 py-1 bg-white/5 border border-white/10 text-white/60 font-mono text-[10px] sm:text-xs uppercase tracking-widest rounded">
                32-Bit Float 48kHz Broadcast Engine
              </span>
            </div>
            <h2 className="text-2xl sm:text-3xl md:text-4xl font-heading font-bold uppercase tracking-tight text-white">
              Raw AI Audio → Broadcast-Ready Cinema Sound
            </h2>
            <p className="text-white/60 text-xs sm:text-sm md:text-base mt-2 max-w-3xl leading-relaxed">
              Generative video tools (Runway, Kling, Sora, ElevenLabs) spit out thin, mono audio riddled with 400Hz room mud, ear-piercing sibilance, and dynamic distortion. We process every stem block-by-block through DaVinci Fairlight's multichannel mastering chain until certified broadcast ready.
            </p>
          </div>

          {/* Autonomous Signal Chain Simulation Trigger */}
          <div className="shrink-0 w-full lg:w-auto">
            <button
              onClick={runAudioSimulation}
              disabled={isSimulatingAudio}
              className={`w-full lg:w-auto px-5 py-3 rounded-xl font-mono text-xs font-bold uppercase tracking-wider transition-all flex items-center justify-center gap-2.5 ${
                isSimulatingAudio
                  ? "bg-amber-500 text-black shadow-[0_0_25px_rgba(245,158,11,0.5)] animate-pulse"
                  : "bg-[#00C2D4] text-black hover:bg-white shadow-[0_0_25px_rgba(0,194,212,0.4)] active:scale-95"
              }`}
            >
              <RotateCw size={14} className={isSimulatingAudio ? "animate-spin" : ""} />
              {isSimulatingAudio ? `Processing Stage 0${currentStage}/05...` : "Run Fairlight Mastering Chain"}
            </button>

            {/* Live Camera Glide Mobile Hint (Fixed h-5 to prevent layout shift jerk when stopping) */}
            <div className={`mt-2 h-5 flex items-center justify-center lg:justify-end gap-1.5 text-amber-400 font-mono text-[11px] transition-opacity duration-300 ${
              isSimulatingAudio ? "opacity-100" : "opacity-0 pointer-events-none"
            }`}>
              <span className="inline-block w-2 h-2 rounded-full bg-amber-400 shrink-0 animate-ping" />
              <span>Autonomous camera tracking Stage 0{currentStage}/05...</span>
            </div>
          </div>
        </div>

        {/* Step-by-Step Block Navigation (Clickable Stages) */}
        <div className="grid grid-cols-2 sm:grid-cols-5 gap-2 font-mono">
          {stages.map((stg) => {
            const isActive = currentStage === stg.num;
            const isCompleted = currentStage > stg.num;
            return (
              <button
                key={stg.num}
                onClick={() => handleSelectStage(stg.num)}
                className={`p-3 rounded-xl border text-left transition-all ${
                  stg.num === 5 ? "col-span-2 sm:col-span-1" : ""
                } ${
                  isActive
                    ? "bg-[#00C2D4]/15 border-[#00C2D4] text-white shadow-[0_0_20px_rgba(0,194,212,0.3)]"
                    : isCompleted
                    ? "bg-white/5 border-[#00C2D4]/40 text-white/80"
                    : "bg-black/40 border-white/10 text-white/40 hover:text-white/70"
                }`}
              >
                <div className="flex items-center justify-between text-[10px] mb-1">
                  <span className={isActive ? "text-[#00C2D4] font-bold" : isCompleted ? "text-green-400" : "text-white/40"}>
                    STAGE 0{stg.num}
                  </span>
                  {isCompleted && <CheckCircle2 size={12} className="text-green-400" />}
                </div>
                <div className="text-xs font-bold text-white leading-tight">{stg.label}</div>
                <div className="text-[9px] text-white/50 mt-0.5 truncate">{stg.desc}</div>
              </button>
            );
          })}
        </div>
      </div>

      {/* ================= DYNAMIC STAGE CONTAINER WITH AUTONOMOUS CAMERA TRACKING ================= */}
      <div ref={stageAreaRef} className="scroll-mt-24 space-y-5">

        {/* LIVE AUTONOMOUS FAIRLIGHT TELEMETRY HUD */}
        <div className="bg-[#050505] border border-white/10 rounded-2xl p-3 sm:p-4 shadow-xl flex flex-col sm:flex-row items-center justify-between gap-3">
          <div className="flex items-center gap-3 w-full sm:w-auto">
            {/* Live 10-Band Animated VU Equalizer */}
            <div className="flex items-end gap-1 h-6 px-2 py-1 bg-black/60 rounded-lg border border-white/10 shrink-0">
              {[60, 85, 45, 95, 70, 50, 90, 65, 40, 80].map((h, i) => (
                <motion.div
                  key={i}
                  animate={{
                    height: isSimulatingAudio 
                      ? [`${Math.max(15, (h * 0.3))}%`, `${h}%`, `${Math.max(20, (h * 0.5))}%`]
                      : `${h * 0.55}%`
                  }}
                  transition={{
                    duration: 0.5 + (i % 3) * 0.2,
                    repeat: Infinity,
                    repeatType: "reverse",
                    ease: "easeInOut"
                  }}
                  className={`w-1 rounded-sm ${
                    i < 6 ? "bg-[#00C2D4]" : i < 8 ? "bg-[#00FF66]" : "bg-[#FF6600]"
                  }`}
                />
              ))}
            </div>

            <div className="min-w-0 flex-1">
              <div className="flex items-center gap-2">
                <span className={`w-2 h-2 rounded-full shrink-0 ${autoCameraActive ? "bg-amber-400 animate-ping" : "bg-[#00C2D4]"}`} />
                <span className="text-[10px] font-mono text-[#00C2D4] uppercase font-bold tracking-wider truncate">
                  {autoCameraActive ? "AUTONOMOUS CAMERA TRACKING" : "FAIRLIGHT MASTER BUS"}
                </span>
              </div>
              <div className="text-xs sm:text-sm font-bold text-white uppercase tracking-tight truncate">
                STAGE 0{currentStage}/05: {stages[currentStage - 1].label}
              </div>
            </div>
          </div>

          {/* Right Controls */}
          <div className="flex items-center gap-2 w-full sm:w-auto justify-between sm:justify-end text-xs font-mono">
            <span className="text-[10px] text-white/50 hidden md:inline truncate max-w-[220px]">
              {stages[currentStage - 1].desc}
            </span>
            
            <button
              onClick={scrollToHeader}
              className="px-2.5 py-1.5 rounded-lg border border-white/10 bg-white/5 text-white/70 hover:text-white hover:bg-white/10 text-[10px] flex items-center gap-1 transition-all"
            >
              <ArrowUp size={11} /> Top Controls
            </button>
          </div>
        </div>

        {/* ================= STAGE 1: 6-BAND PARAMETRIC EQUALIZER ================= */}
      {currentStage === 1 && (
        <motion.div
          initial={{ opacity: 0, y: 15 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.4 }}
          className="grid grid-cols-1 lg:grid-cols-12 gap-6 items-start"
        >
          {/* Left: Interactive 6-Band EQ Screen (7 Cols) */}
          <div className="lg:col-span-7 bg-[#0A0A0A] border border-white/10 rounded-2xl sm:rounded-3xl p-4 sm:p-6 shadow-2xl relative">
            <div className="flex items-center justify-between border-b border-white/10 pb-4 mb-4 gap-2 flex-wrap">
              <div className="flex items-center gap-2">
                <Sliders size={16} className="text-[#00C2D4]" />
                <h3 className="text-sm sm:text-base font-mono uppercase font-bold text-white tracking-wider">
                  Fairlight 6-Band Parametric Equalizer
                </h3>
              </div>
              <div className="flex items-center gap-2">
                {/* A/B Bypass Toggle: Mastered vs Raw AI Audio */}
                <button
                  onClick={() => setIsEqBypassed(!isEqBypassed)}
                  title="Toggle between Fairlight master sculpting and unmastered Raw AI Audio"
                  className={`px-2.5 py-1 rounded-md text-[10px] font-mono font-bold tracking-wider uppercase border transition-all flex items-center gap-1.5 ${
                    isEqBypassed
                      ? "bg-red-500/20 border-red-500/60 text-red-400 shadow-[0_0_12px_rgba(239,68,68,0.3)] animate-pulse"
                      : "bg-[#00C2D4]/15 border-[#00C2D4]/50 text-[#00C2D4] hover:bg-[#00C2D4]/25 shadow-[0_0_12px_rgba(0,194,212,0.25)]"
                  }`}
                >
                  <span className={`w-1.5 h-1.5 rounded-full ${isEqBypassed ? "bg-red-400" : "bg-[#00C2D4] animate-ping"}`} />
                  {isEqBypassed ? "BYPASS: Raw AI (Flat)" : "ENGAGED: Fairlight Master"}
                </button>
                <span className="hidden sm:inline-block text-[10px] font-mono text-white/40 uppercase">
                  STAGE 01
                </span>
              </div>
            </div>

            <div className="relative bg-[#050505] rounded-xl border border-white/10 p-3 overflow-hidden shadow-inner">
              {/* Frequency Demarcations */}
              <div className="absolute top-2 left-3 right-3 flex justify-between text-[9px] font-mono text-white/30 pointer-events-none">
                <span>20Hz</span>
                <span>100Hz</span>
                <span>500Hz</span>
                <span>1kHz</span>
                <span>5kHz</span>
                <span>10kHz</span>
                <span>20kHz</span>
              </div>

              {/* dB Scale */}
              <div className="absolute left-2 top-8 bottom-8 flex flex-col justify-between text-[8px] font-mono text-white/30 pointer-events-none">
                <span>+12dB</span>
                <span>+6dB</span>
                <span className="text-white/60 font-bold">0dB</span>
                <span>-6dB</span>
                <span>-12dB</span>
              </div>

              {/* SVG Frequency Curve */}
              <div className="pt-6 pb-2 px-4 sm:px-6">
                <svg viewBox="0 0 600 220" className="w-full h-[220px] overflow-visible">
                  <defs>
                    {/* Fairlight Master Gradient Fill */}
                    <linearGradient id="eqFillMaster" x1="0%" y1="0%" x2="0%" y2="100%">
                      <stop offset="0%" stopColor="#00C2D4" stopOpacity="0.45" />
                      <stop offset="60%" stopColor="#00C2D4" stopOpacity="0.12" />
                      <stop offset="100%" stopColor="#00C2D4" stopOpacity="0.0" />
                    </linearGradient>

                    {/* Bypassed Flat Audio Gradient Fill */}
                    <linearGradient id="eqFillBypass" x1="0%" y1="0%" x2="0%" y2="100%">
                      <stop offset="0%" stopColor="#EF4444" stopOpacity="0.3" />
                      <stop offset="100%" stopColor="#EF4444" stopOpacity="0.0" />
                    </linearGradient>

                    {/* Live RTA Spectrum Analyzer Bar Gradient */}
                    <linearGradient id="rtaBarGrad" x1="0%" y1="0%" x2="0%" y2="100%">
                      <stop offset="0%" stopColor="#00C2D4" stopOpacity="0.35" />
                      <stop offset="100%" stopColor="#005B66" stopOpacity="0.05" />
                    </linearGradient>
                  </defs>

                  {/* Grid Lines */}
                  <line x1="0" y1="55" x2="600" y2="55" stroke="rgba(255,255,255,0.06)" strokeDasharray="3 3" />
                  <line x1="0" y1="82" x2="600" y2="82" stroke="rgba(255,255,255,0.06)" strokeDasharray="3 3" />
                  <line x1="0" y1="110" x2="600" y2="110" stroke={isEqBypassed ? "rgba(239,68,68,0.5)" : "rgba(255,255,255,0.2)"} strokeWidth={isEqBypassed ? "1.5" : "1"} />
                  <line x1="0" y1="138" x2="600" y2="138" stroke="rgba(255,255,255,0.06)" strokeDasharray="3 3" />
                  <line x1="0" y1="165" x2="600" y2="165" stroke="rgba(255,255,255,0.06)" strokeDasharray="3 3" />

                  {/* LIVE REAL-TIME AUDIO SPECTRUM ANALYZER (RTA) BARS */}
                  <g className="pointer-events-none">
                    {EQ_RTA_BARS.map((bar, idx) => {
                      // Modulate bar height if bypassed vs engaged
                      const animHeight = isEqBypassed ? [bar.height * 0.4, bar.height * 0.7, bar.height * 0.4] : [bar.height * 0.7, bar.height * 1.25, bar.height * 0.6];
                      const animY = isEqBypassed ? [200 - bar.height * 0.4, 200 - bar.height * 0.7, 200 - bar.height * 0.4] : [200 - bar.height * 0.7, 200 - bar.height * 1.25, 200 - bar.height * 0.6];
                      return (
                        <motion.rect
                          key={`rta-${idx}`}
                          x={bar.x}
                          width={bar.width}
                          rx={1.5}
                          fill={isEqBypassed ? "rgba(239,68,68,0.15)" : "url(#rtaBarGrad)"}
                          animate={{
                            height: animHeight,
                            y: animY
                          }}
                          transition={{
                            duration: 0.8 + ((idx % 5) * 0.15),
                            repeat: Infinity,
                            ease: "easeInOut",
                            delay: (idx * 0.03) % 0.4
                          }}
                        />
                      );
                    })}
                  </g>

                  {/* Vertical Frequency Laser Guide at Selected Band */}
                  <g className="pointer-events-none">
                    <line
                      x1={selectedBand.cx}
                      y1={25}
                      x2={selectedBand.cx}
                      y2={205}
                      stroke={isEqBypassed ? "rgba(239,68,68,0.35)" : "rgba(0,194,212,0.4)"}
                      strokeWidth="1"
                      strokeDasharray="2 3"
                    />
                    {/* Acoustic Ripple Pulse radiating from selected band node */}
                    {!isEqBypassed && (
                      <motion.circle
                        cx={selectedBand.cx}
                        cy={selectedBand.cy}
                        animate={{ r: [10, 26], opacity: [0.75, 0] }}
                        transition={{ duration: 1.8, repeat: Infinity, ease: "easeOut" }}
                        fill="none"
                        stroke="#FF6600"
                        strokeWidth="1.2"
                      />
                    )}
                  </g>

                  {/* Shaded Fill Under Curve (Morphs dynamically between bands & bypass) */}
                  <motion.path
                    animate={{
                      d: isEqBypassed ? FLAT_BYPASS_FILL : selectedBand.fillPath
                    }}
                    transition={{
                      duration: 0.55,
                      ease: [0.25, 1, 0.5, 1]
                    }}
                    fill={isEqBypassed ? "url(#eqFillBypass)" : "url(#eqFillMaster)"}
                    className="pointer-events-none"
                  />

                  {/* Dynamic Morphing Curve Line */}
                  <motion.path
                    animate={{
                      d: isEqBypassed ? FLAT_BYPASS_PATH : selectedBand.curvePath
                    }}
                    transition={{
                      duration: 0.55,
                      ease: [0.25, 1, 0.5, 1]
                    }}
                    fill="none"
                    stroke={isEqBypassed ? "#EF4444" : "#00C2D4"}
                    strokeWidth="2.5"
                    className={isEqBypassed ? "filter drop-shadow-[0_0_8px_rgba(239,68,68,0.7)]" : "filter drop-shadow-[0_0_10px_rgba(0,194,212,0.85)]"}
                  />

                  {/* Traveling Electric Audio Signal Pulse (Flows continuously along the curve) */}
                  {!isEqBypassed && (
                    <motion.path
                      animate={{
                        d: selectedBand.curvePath,
                        strokeDashoffset: [0, -480]
                      }}
                      transition={{
                        d: { duration: 0.55, ease: [0.25, 1, 0.5, 1] },
                        strokeDashoffset: { duration: 2.2, repeat: Infinity, ease: "linear" }
                      }}
                      fill="none"
                      stroke="#FFFFFF"
                      strokeWidth="3.2"
                      strokeDasharray="18 200"
                      strokeLinecap="round"
                      className="pointer-events-none filter drop-shadow-[0_0_8px_#FFFFFF]"
                    />
                  )}

                  {/* Clickable Band Handles (Flicker-Free with 22px Hit Targets) */}
                  {FAIRLIGHT_EQ_BANDS.map((band) => {
                    const isSelected = selectedBand.id === band.id;
                    const nodeY = isEqBypassed ? 110 : band.cy;

                    return (
                      <g 
                        key={band.id} 
                        onClick={() => setSelectedBand(band)}
                        className="cursor-pointer group select-none"
                      >
                        {/* 1. Large 22px Stable Hit Target: Mouse never loses hover boundary */}
                        <circle
                          cx={band.cx}
                          cy={nodeY}
                          r={22}
                          fill="transparent"
                          className="cursor-pointer"
                        />

                        {/* 2. Ambient Hover Halo (Zero coordinate displacement) */}
                        <circle
                          cx={band.cx}
                          cy={nodeY}
                          r={isSelected ? 16 : 13}
                          fill={isEqBypassed ? "rgba(239,68,68,0.2)" : (isSelected ? "rgba(255,102,0,0.25)" : "rgba(0,194,212,0.2)")}
                          className={`transition-opacity duration-200 pointer-events-none ${
                            isSelected ? "opacity-100" : "opacity-0 group-hover:opacity-100"
                          }`}
                        />

                        {/* 3. Outer Selected Dashed Ring */}
                        {isSelected && (
                          <circle
                            cx={band.cx}
                            cy={nodeY}
                            r={14}
                            fill="none"
                            stroke={isEqBypassed ? "#EF4444" : "#FF6600"}
                            strokeWidth="1.5"
                            strokeDasharray="3 3"
                            className="pointer-events-none animate-spin"
                            style={{ transformOrigin: `${band.cx}px ${nodeY}px`, animationDuration: "8s" }}
                          />
                        )}

                        {/* 4. Core Node Circle */}
                        <circle
                          cx={band.cx}
                          cy={nodeY}
                          r={isSelected ? 9.5 : 7.5}
                          fill={isEqBypassed ? "#EF4444" : (isSelected ? "#FF6600" : "#00C2D4")}
                          stroke="#050505"
                          strokeWidth="2.5"
                          className="transition-colors duration-200 filter drop-shadow-[0_0_8px_currentColor] pointer-events-none"
                        />

                        {/* 5. Frequency Band Text Label */}
                        <text
                          x={band.cx}
                          y={nodeY - 14}
                          textAnchor="middle"
                          fill={isEqBypassed ? "#EF4444" : (isSelected ? "#FF6600" : "#FFFFFF")}
                          fontSize="10"
                          fontFamily="monospace"
                          fontWeight="bold"
                          className="select-none pointer-events-none drop-shadow-[0_1px_3px_rgba(0,0,0,0.9)]"
                        >
                          B{band.id}
                        </text>
                      </g>
                    );
                  })}
                </svg>
              </div>

              {/* Live Relatable Acoustic Telemetry Readout Banner */}
              <div className="mb-3 px-3 py-2 rounded-lg bg-black/40 border border-white/10 flex items-center justify-between text-[10px] font-mono gap-2 flex-wrap">
                <div className="flex items-center gap-2">
                  <span className={`w-2 h-2 rounded-full ${isEqBypassed ? "bg-red-500" : "bg-[#00C2D4] animate-pulse"}`} />
                  <span className={isEqBypassed ? "text-red-400 font-bold" : "text-[#00C2D4] font-bold"}>
                    {isEqBypassed ? "AI RAW BYPASS (FLAT 0dB)" : `ACTIVE TELEMETRY [B${selectedBand.id}]`}
                  </span>
                  <span className="text-white/70 hidden sm:inline">
                    {isEqBypassed 
                      ? "Unmastered 48kHz feed: 420Hz boxiness & 7.2kHz sibilance uncorrected" 
                      : selectedBand.telemetryNote}
                  </span>
                </div>
                <div className="text-white/40 text-[9px]">
                  {selectedBand.freq} // {selectedBand.gain} // Q:{selectedBand.q.split(" ")[0]}
                </div>
              </div>

              {/* Band Quick Switcher */}
              <div className="grid grid-cols-3 sm:grid-cols-6 gap-1.5 pt-3 border-t border-white/10">
                {FAIRLIGHT_EQ_BANDS.map((b) => {
                  const isSelected = selectedBand.id === b.id;
                  return (
                    <button
                      key={b.id}
                      onClick={() => setSelectedBand(b)}
                      className={`p-2 rounded-lg text-left transition-all font-mono border ${
                        isSelected
                          ? "bg-[#FF6600]/20 border-[#FF6600] text-white shadow-[0_0_15px_rgba(255,102,0,0.4)]"
                          : "bg-white/5 border-white/10 text-white/60 hover:text-white"
                      }`}
                    >
                      <div className="text-[10px] font-bold text-[#00C2D4]">B{b.id} {b.type}</div>
                      <div className="text-[11px] font-bold text-white mt-0.5">{b.freq}</div>
                      <div className="text-[9px] text-white/50">{b.gain}</div>
                    </button>
                  );
                })}
              </div>
            </div>
          </div>

          {/* Right: Selected Band Engineering Card (5 Cols) */}
          <div className="lg:col-span-5 bg-[#0A0A0A] border border-white/10 rounded-2xl sm:rounded-3xl p-4 sm:p-6 shadow-2xl">
            <div className="flex items-center justify-between border-b border-white/10 pb-3 mb-3 sm:pb-4 sm:mb-4">
              <div>
                <span className="text-[10px] font-mono text-[#00C2D4] uppercase font-bold tracking-wider block">
                  {selectedBand.fairlightModule}
                </span>
                <h4 className="text-base sm:text-lg font-bold text-white uppercase tracking-tight">
                  {selectedBand.name}
                </h4>
              </div>
              <span className="px-2.5 py-1 bg-[#FF6600]/10 border border-[#FF6600]/30 text-[#FF6600] font-mono text-xs font-bold rounded">
                {selectedBand.freq}
              </span>
            </div>

            <div className="grid grid-cols-3 gap-1.5 sm:gap-2 p-2.5 sm:p-3 bg-white/5 rounded-xl border border-white/10 font-mono text-center mb-3 sm:mb-5">
              <div>
                <span className="text-[8px] sm:text-[9px] text-white/40 uppercase block">Gain / Slope</span>
                <span className="text-xs sm:text-sm font-bold text-[#00C2D4]">{selectedBand.gain}</span>
              </div>
              <div>
                <span className="text-[8px] sm:text-[9px] text-white/40 uppercase block">Q / Bandwidth</span>
                <span className="text-xs sm:text-sm font-bold text-white">{selectedBand.q}</span>
              </div>
              <div>
                <span className="text-[8px] sm:text-[9px] text-white/40 uppercase block">Filter Type</span>
                <span className="text-xs sm:text-sm font-bold text-[#FF6600]">{selectedBand.type}</span>
              </div>
            </div>

            <div className="space-y-2 sm:space-y-3 text-xs sm:text-sm">
              <div className="p-2.5 sm:p-3.5 rounded-xl bg-red-500/10 border border-red-500/20 space-y-1">
                <h5 className="font-mono text-[9px] sm:text-[10px] uppercase font-bold text-red-400 flex items-center gap-1.5">
                  <AlertTriangle size={12} /> The Raw AI Audio Flaw
                </h5>
                <p className="text-white/80 leading-relaxed text-[11px] sm:text-xs">
                  {selectedBand.whyAILacksThis}
                </p>
              </div>

              <div className="p-2.5 sm:p-3.5 rounded-xl bg-white/5 border border-white/10 space-y-1">
                <h5 className="font-mono text-[9px] sm:text-[10px] uppercase font-bold text-white/90 flex items-center gap-1.5">
                  <Sliders size={12} className="text-[#00C2D4]" /> Fairlight Action
                </h5>
                <p className="text-white/70 leading-relaxed text-[11px] sm:text-xs">
                  {selectedBand.role}
                </p>
              </div>

              <div className="p-2.5 sm:p-3.5 rounded-xl bg-green-500/10 border border-green-500/20 space-y-1">
                <h5 className="font-mono text-[9px] sm:text-[10px] uppercase font-bold text-green-400 flex items-center gap-1.5">
                  <CheckCircle2 size={12} /> Conversion ROI
                </h5>
                <p className="text-white/80 leading-relaxed text-[11px] sm:text-xs">
                  {selectedBand.clientROI}
                </p>
              </div>
            </div>
          </div>
        </motion.div>
      )}

      {/* ================= STAGE 2: SPECTRAL DE-ESSER ================= */}
      {currentStage === 2 && (
        <motion.div
          initial={{ opacity: 0, y: 15 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.4 }}
          className="bg-[#0A0A0A] border border-white/10 rounded-2xl sm:rounded-3xl p-4 sm:p-6 md:p-8 shadow-2xl"
        >
          <div className="flex items-center justify-between border-b border-white/10 pb-3 mb-4 sm:pb-4 sm:mb-6">
            <div>
              <span className="text-[10px] font-mono text-[#00C2D4] uppercase font-bold">
                STAGE 02 // DYNAMICS
              </span>
              <h3 className="text-lg sm:text-2xl font-bold uppercase tracking-tight text-white mt-1">
                Fairlight Dynamic Spectral De-Esser
              </h3>
            </div>
            <span className="px-2.5 sm:px-3 py-1 bg-green-500/10 border border-green-500/30 text-green-400 font-mono text-[10px] sm:text-xs font-bold rounded">
              Active Suppression
            </span>
          </div>

          <div className="grid grid-cols-1 lg:grid-cols-3 gap-3 sm:gap-6">
            <div className="p-4 sm:p-5 bg-white/5 rounded-xl sm:rounded-2xl border border-white/10 space-y-1.5 sm:space-y-3">
              <span className="text-[10px] sm:text-xs font-mono font-bold text-[#00C2D4] uppercase">Listening Band</span>
              <div className="text-xl sm:text-2xl font-bold text-white font-mono">6,800 Hz – 8,400 Hz</div>
              <p className="text-[11px] sm:text-xs text-white/60 leading-relaxed">
                Targets the exact resonant whistle frequency generated by diffusion text-to-speech vocoders.
              </p>
            </div>

            <div className="p-4 sm:p-5 bg-white/5 rounded-xl sm:rounded-2xl border border-white/10 space-y-1.5 sm:space-y-3">
              <span className="text-[10px] sm:text-xs font-mono font-bold text-[#FF6600] uppercase">Dynamic Threshold</span>
              <div className="text-xl sm:text-2xl font-bold text-white font-mono">-24.0 dBFS // -5.5 dB GR</div>
              <p className="text-[11px] sm:text-xs text-white/60 leading-relaxed">
                Only triggers when harsh sibilants ("S", "T", "CH") occur, preserving high-frequency acoustic brilliance.
              </p>
            </div>

            <div className="p-4 sm:p-5 bg-white/5 rounded-xl sm:rounded-2xl border border-white/10 space-y-1.5 sm:space-y-3">
              <span className="text-[10px] sm:text-xs font-mono font-bold text-green-400 uppercase">Acoustic Result</span>
              <div className="text-xl sm:text-2xl font-bold text-white font-mono">Zero Ear Fatigue</div>
              <p className="text-[11px] sm:text-xs text-white/60 leading-relaxed">
                Listeners on AirPods and studio headphones experience silky, comfortable dialogue without piercing hiss.
              </p>
            </div>
          </div>
        </motion.div>
      )}

      {/* ================= STAGE 3: 4-BAND MULTIBAND DYNAMICS ================= */}
      {currentStage === 3 && (
        <motion.div
          initial={{ opacity: 0, y: 15 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.4 }}
          className="bg-[#0A0A0A] border border-white/10 rounded-2xl sm:rounded-3xl p-6 sm:p-8 shadow-2xl"
        >
          <div className="flex items-center justify-between border-b border-white/10 pb-4 mb-6">
            <div>
              <span className="text-[10px] font-mono text-[#00C2D4] uppercase font-bold">
                STAGE 03 // COMPRESSION
              </span>
              <h3 className="text-xl sm:text-2xl font-bold uppercase tracking-tight text-white mt-1">
                Fairlight 4-Band Multiband Dynamics Compressor
              </h3>
            </div>
            <span className="text-[10px] font-mono text-[#00C2D4] uppercase font-bold">
              Zero Pumping // Independent Bands
            </span>
          </div>

          <div className="grid grid-cols-2 lg:grid-cols-4 gap-2.5 sm:gap-4">
            {FAIRLIGHT_DYNAMICS_BANDS.map((band, idx) => (
              <div 
                key={band.id}
                className="p-3 sm:p-4 rounded-xl sm:rounded-2xl bg-black/60 border border-white/10 flex flex-col justify-between"
              >
                <div>
                  <div className="flex items-center justify-between mb-1">
                    <span className="font-mono text-[11px] sm:text-xs font-bold" style={{ color: band.color }}>
                      {band.id} BAND
                    </span>
                    <span className="text-[9px] sm:text-[10px] font-mono text-white/50">{band.ratio}</span>
                  </div>
                  <div className="text-[10px] sm:text-[11px] font-mono text-white/70 mb-2 truncate">{band.range}</div>
                  <p className="text-[10px] sm:text-[11px] text-white/60 leading-relaxed mb-3 line-clamp-2 sm:line-clamp-none">{band.role}</p>
                </div>

                {/* Animated GR Meter */}
                <div className="space-y-1 my-1.5">
                  <div className="flex justify-between text-[8px] sm:text-[9px] font-mono text-white/50">
                    <span>GAIN REDUCTION</span>
                    <span className="text-[#00C2D4] font-bold">{band.gainReduction} dB</span>
                  </div>
                  <div className="w-full h-2.5 sm:h-3 bg-white/10 rounded-full overflow-hidden flex justify-end">
                    <motion.div
                      animate={{ width: ["20%", "55%", "30%", "70%", "25%"] }}
                      transition={{
                        duration: 1.4 + idx * 0.3,
                        repeat: Infinity,
                        repeatType: "reverse",
                        ease: "easeInOut"
                      }}
                      className="h-full rounded-full bg-gradient-to-l from-[#00C2D4] to-[#00FF66]"
                    />
                  </div>
                </div>

                <div className="text-[8px] sm:text-[9px] font-mono text-white/40 pt-2 border-t border-white/10 flex justify-between">
                  <span>ATT: {band.attack}</span>
                  <span>REL: {band.release}</span>
                </div>
              </div>
            ))}
          </div>
        </motion.div>
      )}

      {/* ================= STAGE 4: BROADCAST LOUDNESS RADAR & LIMITER ================= */}
      {currentStage === 4 && (
        <motion.div
          initial={{ opacity: 0, y: 15 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.4 }}
          className="bg-[#0A0A0A] border border-white/10 rounded-2xl sm:rounded-3xl p-4 sm:p-6 md:p-8 shadow-2xl"
        >
          <div className="flex items-center justify-between border-b border-white/10 pb-4 mb-4 sm:mb-6">
            <div>
              <span className="text-[10px] font-mono text-[#00C2D4] uppercase font-bold">
                STAGE 04 // BROADCAST COMPLIANCE
              </span>
              <h3 className="text-lg sm:text-2xl font-bold uppercase tracking-tight text-white mt-1">
                EBU R128 & True Peak Limiter Telemetry
              </h3>
            </div>
            <span className="px-2.5 sm:px-3 py-1 bg-green-500/10 border border-green-500/30 text-green-400 font-mono text-[10px] sm:text-xs font-bold rounded flex items-center gap-1.5">
              <CheckCircle2 size={13} /> ITU BS.1770-4 PASS
            </span>
          </div>

          <div className="grid grid-cols-2 lg:grid-cols-4 gap-2.5 sm:gap-4 font-mono">
            <div className="p-3 sm:p-4 bg-white/5 rounded-xl sm:rounded-2xl border border-white/10">
              <span className="text-[9px] sm:text-[10px] text-white/40 uppercase block mb-1">Integrated Loudness</span>
              <div className="text-lg sm:text-xl font-bold text-green-400">-14.0 LUFS</div>
              <span className="text-[9px] sm:text-[10px] text-white/50 block mt-1">Web / YouTube Legal</span>
            </div>

            <div className="p-3 sm:p-4 bg-white/5 rounded-xl sm:rounded-2xl border border-white/10">
              <span className="text-[9px] sm:text-[10px] text-white/40 uppercase block mb-1">True Peak Ceiling</span>
              <div className="text-lg sm:text-xl font-bold text-[#00C2D4]">-1.00 dBTP</div>
              <span className="text-[9px] sm:text-[10px] text-white/50 block mt-1">Zero DAC Clipping</span>
            </div>

            <div className="p-3 sm:p-4 bg-white/5 rounded-xl sm:rounded-2xl border border-white/10">
              <span className="text-[9px] sm:text-[10px] text-white/40 uppercase block mb-1">Loudness Range (LRA)</span>
              <div className="text-lg sm:text-xl font-bold text-[#FF6600]">6.5 LU</div>
              <span className="text-[9px] sm:text-[10px] text-white/50 block mt-1">Cinema Cohesion</span>
            </div>

            <div className="p-3 sm:p-4 bg-white/5 rounded-xl sm:rounded-2xl border border-white/10">
              <span className="text-[9px] sm:text-[10px] text-white/40 uppercase block mb-1">Stereo Phase Correlation</span>
              <div className="text-lg sm:text-xl font-bold text-white">+0.92</div>
              <span className="text-[9px] sm:text-[10px] text-white/50 block mt-1">100% Mono-Safe Playback</span>
            </div>
          </div>
        </motion.div>
      )}

      {/* ================= STAGE 5: FINAL APPROVAL - ANIMATED SOUND ENGINEER WITH HEADPHONES & THUMBS UP! ================= */}
      {currentStage === 5 && (
        <motion.div
          initial={{ opacity: 0, scale: 0.98 }}
          animate={{ opacity: 1, scale: 1 }}
          transition={{ duration: 0.4 }}
          className="bg-[#0A0A0A] border border-[#00C2D4]/40 rounded-2xl sm:rounded-3xl p-4 sm:p-8 md:p-10 shadow-[0_0_50px_rgba(0,194,212,0.15)] relative overflow-hidden text-center"
        >
          {/* Cyan Ambient Glow */}
          <div className="absolute top-1/2 left-1/2 -translate-x-1/2 -translate-y-1/2 w-[500px] h-[300px] bg-[#00C2D4]/10 rounded-full blur-[140px] pointer-events-none" />

          {/* THE ANIMATED SOUND ENGINEER AVATAR! */}
          <SoundEngineerAvatar />

          <div className="max-w-2xl mx-auto space-y-2.5 sm:space-y-3 mt-3 sm:mt-4 relative z-10">
            <span className="inline-flex items-center gap-1.5 px-3 py-1 sm:px-3.5 sm:py-1.5 rounded-full bg-green-500/10 border border-green-500/30 text-green-400 font-mono text-[10px] sm:text-xs uppercase tracking-widest font-bold">
              <CheckCircle2 size={13} /> Sound Engineer Approved // 100% Broadcast Ready
            </span>

            <h3 className="text-xl sm:text-3xl md:text-4xl font-heading font-bold uppercase tracking-tight text-white">
              Pristine Hollywood Master Verified
            </h3>

            <p className="text-white/70 text-xs sm:text-sm md:text-base leading-relaxed font-sans max-w-xl mx-auto">
              "The audio stem has been sculpted through DaVinci Resolve Fairlight. The 420Hz boxy AI resonance is eliminated, sibilants are tamed without dulling highs, and loudness is locked at -14.0 LUFS with a -1.0 dBTP ceiling. This commercial will sound immense on Apple AirPods, OLED TVs, and smartphone speakers."
            </p>

            <div className="pt-2 sm:pt-4 flex flex-wrap items-center justify-center gap-1.5 sm:gap-2 text-[10px] sm:text-xs font-mono">
              <span className="px-2.5 py-1 bg-white/5 rounded-full border border-white/10 text-white/80">32-Bit Float 48kHz</span>
              <span className="px-2.5 py-1 bg-white/5 rounded-full border border-white/10 text-white/80">EBU R128 Certified</span>
              <span className="px-2.5 py-1 bg-white/5 rounded-full border border-white/10 text-white/80">Linear Phase EQ</span>
              <span className="px-2.5 py-1 bg-white/5 rounded-full border border-white/10 text-white/80">Dialogue Intimacy Lock</span>
            </div>
          </div>
        </motion.div>
      )}

      </div>

      {/* Navigation Controls: Previous / Next Stage */}
      <div className="flex items-center justify-between pt-2">
        <button
          onClick={() => handleSelectStage(Math.max(1, currentStage - 1))}
          disabled={currentStage === 1}
          className="px-4 py-2 rounded-xl border border-white/10 bg-white/5 text-xs font-mono font-bold uppercase tracking-wider text-white/60 hover:text-white disabled:opacity-30 disabled:pointer-events-none transition-all"
        >
          ← Previous Stage
        </button>

        <span className="font-mono text-xs text-white/40">
          STAGE {currentStage} OF 5
        </span>

        <button
          onClick={() => handleSelectStage(Math.min(5, currentStage + 1))}
          disabled={currentStage === 5}
          className="px-4 py-2 rounded-xl border border-white/10 bg-white/5 text-xs font-mono font-bold uppercase tracking-wider text-[#00C2D4] hover:bg-[#00C2D4]/10 disabled:opacity-30 disabled:pointer-events-none transition-all"
        >
          Next Stage →
        </button>
      </div>

    </section>
  );
}

interface StudioLocalPlayerProps {
  src: string;
  poster: string;
  title: string;
  fallbackSrc?: string;
}

/** Unified on-site 9:16 HTML5 player across ALL 10 Vertical Spots:
 *  - Before click: crisp local poster + classic centered Play button (0ms load, zero YouTube jump)
 *  - After click: native HTML5 <video controls> with 3-dots menu, fullscreen square, volume & scrubber */
function StudioLocalPlayer({ src, poster, title, fallbackSrc }: StudioLocalPlayerProps) {
  const [started, setStarted] = useState(false);

  if (!started) {
    return (
      <button
        type="button"
        onClick={() => setStarted(true)}
        onTouchStart={() => {}}
        aria-label={`Play ${title}`}
        className="group absolute inset-0 w-full h-full bg-[#050505] overflow-hidden cursor-pointer focus:outline-none"
      >
        <img
          src={poster}
          alt={title}
          decoding="async"
          className="w-full h-full object-cover transition-transform duration-500 group-hover:scale-[1.02] group-active:scale-[1.02]"
        />
        <div className="absolute inset-0 bg-black/15 group-hover:bg-black/5 group-active:bg-black/5 transition-colors" />
        <div className="absolute inset-0 flex items-center justify-center">
          <span className="w-16 h-16 rounded-full bg-black/65 backdrop-blur-sm border border-white/25 flex items-center justify-center text-white shadow-2xl group-hover:bg-black/80 group-active:bg-black/80 group-hover:scale-105 group-active:scale-105 transition-all duration-200">
            <Play size={26} className="translate-x-0.5 fill-white" />
          </span>
        </div>
      </button>
    );
  }

  return (
    <video
      controls
      autoPlay
      playsInline
      preload="metadata"
      poster={poster}
      className="absolute inset-0 w-full h-full object-contain bg-black"
    >
      <source src={src} type="video/mp4" />
      {fallbackSrc && <source src={fallbackSrc} type="video/mp4" />}
      Your browser does not support HTML5 video.
    </video>
  );
}

/** Unified on-site 16:9 YouTube poster player for horizontal showcase spots:
 *  - Desktop hover + mobile touch listeners (iOS/Android instant red play button + zoom feedback)
 *  - After click: loads live youtube-nocookie iframe with autoplay */
function StudioYouTubePoster({ videoId, poster, title }: { videoId: string; poster: string; title: string }) {
  const [started, setStarted] = useState(false);
  const [imgSrc, setImgSrc] = useState(poster);
  const [isActive, setIsActive] = useState(false);

  if (started) {
    return (
      <iframe
        src={`https://www.youtube-nocookie.com/embed/${videoId}?autoplay=1&rel=0&modestbranding=1&enablejsapi=1`}
        title={title}
        allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture"
        allowFullScreen
        className="absolute inset-0 w-full h-full border-0"
      />
    );
  }

  return (
    <button
      type="button"
      onClick={() => setStarted(true)}
      onTouchStart={() => setIsActive(true)}
      onTouchEnd={() => setIsActive(false)}
      onTouchCancel={() => setIsActive(false)}
      onPointerEnter={(e) => {
        if (e.pointerType === "mouse") setIsActive(true);
      }}
      onPointerLeave={(e) => {
        if (e.pointerType === "mouse") setIsActive(false);
      }}
      aria-label={`Play ${title}`}
      className="group absolute inset-0 w-full h-full bg-black overflow-hidden cursor-pointer focus:outline-none"
    >
      <img
        src={imgSrc}
        alt={title}
        decoding="async"
        onError={() => setImgSrc(`https://i.ytimg.com/vi/${videoId}/hqdefault.jpg`)}
        className={`w-full h-full object-cover transition-transform duration-500 group-hover:scale-[1.03] group-active:scale-[1.03] ${
          isActive ? "scale-[1.03]" : "scale-100"
        }`}
      />
      <div
        className={`absolute inset-0 transition-colors duration-300 group-hover:bg-black/5 group-active:bg-black/5 ${
          isActive ? "bg-black/5" : "bg-black/15"
        }`}
      />
      <div className="absolute inset-0 flex items-center justify-center">
        <span
          className={`w-[68px] h-[48px] rounded-[12px] flex items-center justify-center transition-all duration-200 group-hover:bg-[#FF0000] group-active:bg-[#FF0000] group-hover:scale-105 group-active:scale-105 group-hover:shadow-[0_0_24px_rgba(255,0,0,0.55)] group-active:shadow-[0_0_24px_rgba(255,0,0,0.55)] ${
            isActive
              ? "bg-[#FF0000] scale-105 shadow-[0_0_24px_rgba(255,0,0,0.55)]"
              : "bg-[#212121]/85 shadow-2xl"
          }`}
        >
          <svg viewBox="0 0 24 24" className="w-7 h-7 fill-white translate-x-[1px]" aria-hidden="true">
            <path d="M8 5v14l11-7z" />
          </svg>
        </span>
      </div>
    </button>
  );
}

const UPWORK_PROFILE_URL = "https://www.upwork.com/freelancers/~01c65e863ec5fb99c7";

interface StudioActionBarProps {
  commissionLabel?: string;
  youtubeUrl?: string;
  downloadHref?: string;
  downloadName?: string;
  downloadLabel?: string;
  extra?: React.ReactNode;
}

/** Unified Good Brains signature action bar across all Studio Showcase spots:
 *  1. Primary (ONE solid Royal Gold #FFB400) -> Upwork commission
 *  2. Secondary (Outlined Electric Cyan #00E5CC) -> YouTube Shorts
 *  3. Optional Extra -> interactive portal / SKILL.md toggle / PDF proposal
 *  4. Tertiary (Subtle hairline + real Download icon) -> master MP4 download
 */
function StudioActionBar({
  commissionLabel = "Commission Similar",
  youtubeUrl,
  downloadHref,
  downloadName,
  downloadLabel = "Download Master MP4",
  extra,
}: StudioActionBarProps) {
  return (
    <div className="flex flex-wrap items-center gap-2.5 pt-2">
      <a
        href={UPWORK_PROFILE_URL}
        target="_blank"
        rel="noopener noreferrer"
        className="inline-flex items-center gap-2 px-4 py-2 rounded-lg bg-[#FFB400] text-black font-mono text-xs font-bold uppercase tracking-wider hover:bg-[#FFC433] transition-all shadow-[0_0_20px_rgba(255,180,0,0.3)]"
      >
        {commissionLabel} <ExternalLink size={13} />
      </a>
      {youtubeUrl && (
        <a
          href={youtubeUrl}
          target="_blank"
          rel="noopener noreferrer"
          className="inline-flex items-center gap-2 px-3.5 py-2 rounded-lg bg-[#00E5CC]/10 border border-[#00E5CC]/45 text-[#00E5CC] font-mono text-xs font-bold uppercase tracking-wider hover:bg-[#00E5CC]/20 hover:border-[#00E5CC]/70 transition-all"
        >
          <Play size={13} /> Watch on YouTube
        </a>
      )}
      {extra}
      {downloadHref && (
        <a
          href={downloadHref}
          download={downloadName}
          className="inline-flex items-center gap-2 px-3.5 py-2 rounded-lg bg-white/5 border border-white/15 text-white/75 font-mono text-xs font-medium uppercase tracking-wider hover:text-white hover:border-white/35 transition-all"
        >
          <Download size={13} /> {downloadLabel}
        </a>
      )}
    </div>
  );
}

export function StudioClient() {
  const [activeNode, setActiveNode] = useState<NodeData>(FUSION_NODES[4]); // SoftGlow
  const [isPlaying, setIsPlaying] = useState(false);
  const [isDucked, setIsDucked] = useState(false);
  const audioRef = useRef<HTMLAudioElement | null>(null);
  const isPlayingRef = useRef(false);
  const wasPlayingBeforeVideoRef = useRef(false);

  // Direct DOM Visualizer Refs & Peak Hold Memory (Zero React Re-renders, Zero Distortion)
  const headerBarsRef = useRef<(HTMLDivElement | null)[]>([]);
  const headerPeakCapsRef = useRef<(HTMLDivElement | null)[]>([]);
  const mobileBarsRef = useRef<(HTMLDivElement | null)[]>([]);
  const mobilePeakCapsRef = useRef<(HTMLDivElement | null)[]>([]);
  const miniBarsRef = useRef<(HTMLDivElement | null)[]>([]);
  const miniPeakCapsRef = useRef<(HTMLDivElement | null)[]>([]);
  const headerContainerRef = useRef<HTMLDivElement | null>(null);
  const mobileContainerRef = useRef<HTMLDivElement | null>(null);
  const pillButtonRef = useRef<HTMLButtonElement | null>(null);

  // Option 1: Audio-Reactive Anamorphic Horizon Refs
  const horizonCoreBeamRef = useRef<HTMLDivElement | null>(null);
  const horizonDiamondStarRef = useRef<HTMLDivElement | null>(null);
  const horizonHalationRef = useRef<HTMLDivElement | null>(null);
  const horizonOuterStreakRef = useRef<HTMLDivElement | null>(null);
  const horizonAmbientBloomRef = useRef<HTMLDivElement | null>(null);

  // DSP Transient & Peak Tracking Memory
  const peakHeightsRef = useRef<number[]>(new Array(20).fill(4));
  const miniPeakHeightsRef = useRef<number[]>(new Array(5).fill(4));
  const kickBaselineRef = useRef<number>(140);

  const audioCtxRef = useRef<AudioContext | null>(null);
  const analyserRef = useRef<AnalyserNode | null>(null);
  const sourceRef = useRef<MediaElementAudioSourceNode | null>(null);
  const dataArrayRef = useRef<Uint8Array | null>(null);
  const rafRef = useRef<number | null>(null);

  // Direct Audio element accessor (Guaranteed single hardware instance)
  const getAudio = () => {
    if (typeof window === 'undefined') return null;
    if (!audioRef.current) {
      audioRef.current = document.getElementById('studio-audio-player') as HTMLAudioElement;
    }
    return audioRef.current;
  };

  // Initialize Web Audio API Real-time FFT Analyser
  const initAudioContext = () => {
    if (typeof window === 'undefined') return;
    try {
      if (!audioCtxRef.current) {
        const AudioCtx = window.AudioContext || (window as any).webkitAudioContext;
        const ctx = new AudioCtx();
        audioCtxRef.current = ctx;

        const analyser = ctx.createAnalyser();
        analyser.fftSize = 256; // 128 frequency bins
        analyser.smoothingTimeConstant = 0.55;
        analyserRef.current = analyser;
        dataArrayRef.current = new Uint8Array(analyser.frequencyBinCount);

        const audio = getAudio();
        if (audio && !sourceRef.current) {
          try {
            const source = ctx.createMediaElementSource(audio);
            source.connect(analyser);
            analyser.connect(ctx.destination);
            sourceRef.current = source;
          } catch (e) {
            // Safe ignore if media element is already connected
          }
        }
      }
    } catch (err) {
      console.warn('Web Audio API FFT notice:', err);
    }
  };

  // Complete Clean Reset of all Audio Visualizer and Horizon elements to baseline
  const resetAllVisualizersToZero = () => {
    // 1. Force all 20 Header Bars and Peak Caps to 4px flatline
    if (headerBarsRef.current) {
      headerBarsRef.current.forEach((el) => {
        if (el) el.style.height = '4px';
      });
    }
    if (headerPeakCapsRef.current) {
      headerPeakCapsRef.current.forEach((el) => {
        if (el) {
          el.style.bottom = '4px';
          el.style.opacity = '0.3';
        }
      });
    }
    if (mobileBarsRef.current) {
      mobileBarsRef.current.forEach((el) => {
        if (el) el.style.height = '4px';
      });
    }
    if (mobilePeakCapsRef.current) {
      mobilePeakCapsRef.current.forEach((el) => {
        if (el) {
          el.style.bottom = '4px';
          el.style.opacity = '0.3';
        }
      });
    }
    peakHeightsRef.current.fill(4);

    // 2. Force Mini Floating Bars in bottom-right pill to 4px
    if (miniBarsRef.current) {
      miniBarsRef.current.forEach((el) => {
        if (el) el.style.height = '4px';
      });
    }
    if (miniPeakCapsRef.current) {
      miniPeakCapsRef.current.forEach((el) => {
        if (el) el.style.bottom = '4px';
      });
    }
    miniPeakHeightsRef.current.fill(4);
    kickBaselineRef.current = 140;

    // 3. Reset Horizon Laser Beam to resting state
    if (horizonCoreBeamRef.current) {
      horizonCoreBeamRef.current.style.width = '44%';
      horizonCoreBeamRef.current.style.height = '3px';
      horizonCoreBeamRef.current.style.filter = 'drop-shadow(0 0 10px rgba(0, 194, 212, 0.7))';
      horizonCoreBeamRef.current.style.opacity = '0.55';
    }
    if (horizonOuterStreakRef.current) {
      horizonOuterStreakRef.current.style.transform = 'scaleX(1)';
      horizonOuterStreakRef.current.style.opacity = '0.45';
    }
    if (horizonDiamondStarRef.current) {
      horizonDiamondStarRef.current.style.transform = 'scale(1)';
    }
    if (horizonHalationRef.current) {
      horizonHalationRef.current.style.transform = 'scale(1)';
      horizonHalationRef.current.style.opacity = '0.25';
    }
    if (horizonAmbientBloomRef.current) {
      horizonAmbientBloomRef.current.style.opacity = '0.12';
      horizonAmbientBloomRef.current.style.transform = 'scaleY(1)';
    }

    // 4. Reset Container Glows
    if (headerContainerRef.current) {
      headerContainerRef.current.style.boxShadow = '';
      headerContainerRef.current.style.borderColor = '';
    }
    if (mobileContainerRef.current) {
      mobileContainerRef.current.style.boxShadow = '';
      mobileContainerRef.current.style.borderColor = '';
    }
    if (pillButtonRef.current) {
      pillButtonRef.current.style.boxShadow = '';
    }
  };

  // 60 FPS Dual-Engine Visualizer Loop: Synchronized Beat DSP + Web Audio Real-Time FFT
  const startVisualizerLoop = () => {
    if (rafRef.current) cancelAnimationFrame(rafRef.current);

    const bpm = 124; // Studio score tempo
    const beatSec = 60 / bpm; // 0.48387s per beat

    const draw = () => {
      const audio = audioRef.current;
      // If audio is paused, ended, or stopped: cleanly reset and halt
      if (!audio || audio.paused || audio.ended || !isPlayingRef.current) {
        resetAllVisualizersToZero();
        return;
      }

      const curTime = audio.currentTime || 0;

      // 1. Time-Synchronized Beat Metrics (Accurate down to the millisecond)
      const beatPos = curTime / beatSec;
      const beatFract = beatPos % 1; // 0.0 at strike -> 1.0 before next
      // Exponential fast attack, crisp snappy decay:
      const kickBeatEnergy = Math.pow(Math.max(0, 1 - beatFract * 2.8), 2.5);

      // Snare backbeat on beats 2 and 4
      const snarePhase = ((beatPos + 1) / 2) % 1;
      const snareBeatEnergy = Math.pow(Math.max(0, 1 - snarePhase * 3.6), 2.2);

      // Off-beat 8th-note groove
      const groovePhase = (beatPos * 2) % 1;
      const grooveEnergy = Math.pow(Math.max(0, 1 - groovePhase * 3.0), 2.0);

      // 2. Real-time Web Audio FFT (when available)
      let fftKick = 0;
      let fftSnare = 0;
      let hasRealFft = false;
      const data = dataArrayRef.current;

      if (analyserRef.current && data) {
        analyserRef.current.getByteFrequencyData(data as any);
        let energySum = 0;
        for (let k = 1; k < 40; k++) {
          energySum += data[k] || 0;
        }
        const meanEnergy = energySum / 39;
        if (meanEnergy > 10) {
          hasRealFft = true;
          // Sub-bass kick (bins 1 to 3, 40Hz - 160Hz)
          const rawKick = ((data[1] || 0) + (data[2] || 0)) / 2;
          if (rawKick > kickBaselineRef.current + 15) {
            fftKick = Math.min(1.0, (rawKick - kickBaselineRef.current) / 40);
          }
          kickBaselineRef.current = kickBaselineRef.current * 0.94 + rawKick * 0.06;

          // Snare / mid transients (bins 10 to 18)
          const rawSnare = ((data[12] || 0) + (data[16] || 0)) / 2;
          fftSnare = Math.max(0, Math.min(1.0, (rawSnare - 25) / 100));
        }
      }

      // Master Transient Pulses (Dual-Engine: blends FFT with synchronous beat clock)
      const masterKick = Math.min(1.0, Math.max(fftKick, kickBeatEnergy));
      const masterSnare = Math.min(1.0, Math.max(fftSnare, snareBeatEnergy));

      // 3. ANAMORPHIC OPTICAL HORIZON: THE HORIZONTAL LASER BEAM SURGES DRAMATICALLY!
      if (horizonCoreBeamRef.current) {
        // Physical surge from 44% width at rest up to 96% width on every kick drum!
        const widthPct = Math.round(44 + masterKick * 52);
        horizonCoreBeamRef.current.style.width = `${widthPct}%`;

        // Physical beam thickness surge from 3px to 5.5px on kick
        const beamH = (3 + masterKick * 2.5).toFixed(1);
        horizonCoreBeamRef.current.style.height = `${beamH}px`;

        // Explosive cyan lens flare drop shadow (3-layer multi-stage halation)
        const glowCore = Math.round(10 + masterKick * 30);
        const glowOuter = Math.round(20 + masterKick * 55);
        const glowCorona = Math.round(40 + masterKick * 75);
        horizonCoreBeamRef.current.style.filter = 
          `drop-shadow(0 0 ${glowCore}px rgba(0, 194, 212, 1)) drop-shadow(0 0 ${glowOuter}px rgba(0, 194, 212, 0.85)) drop-shadow(0 0 ${glowCorona}px rgba(0, 194, 212, 0.45))`;
        horizonCoreBeamRef.current.style.opacity = (0.60 + masterKick * 0.40).toFixed(2);
      }

      if (horizonOuterStreakRef.current) {
        const outerScale = (1.0 + masterKick * 0.25).toFixed(2);
        horizonOuterStreakRef.current.style.transform = `scaleX(${outerScale})`;
        horizonOuterStreakRef.current.style.opacity = (0.45 + masterKick * 0.55).toFixed(2);
      }

      if (horizonDiamondStarRef.current) {
        // Central aperture star glint scales up dynamically!
        const starScale = (1.0 + masterKick * 0.95 + masterSnare * 0.40).toFixed(2);
        horizonDiamondStarRef.current.style.transform = `scale(${starScale})`;
      }

      if (horizonHalationRef.current) {
        const halationScale = (1.0 + masterKick * 1.5).toFixed(2);
        const halationOp = (0.25 + masterKick * 0.70).toFixed(2);
        horizonHalationRef.current.style.transform = `scale(${halationScale})`;
        horizonHalationRef.current.style.opacity = halationOp;
      }

      if (horizonAmbientBloomRef.current) {
        // Broad volumetric lens bloom flares up across the hero
        horizonAmbientBloomRef.current.style.opacity = (0.12 + masterKick * 0.78).toFixed(2);
        horizonAmbientBloomRef.current.style.transform = `scaleY(${(1.0 + masterKick * 1.3).toFixed(2)})`;
      }

      // Container Optical Glow (Desktop & Mobile) - Responsive beat flash with dark neutral rest
      const updateContainerGlow = (container: HTMLDivElement | null) => {
        if (!container) return;
        // cPulse: 0 at rest between beats, spiking up to 1.0 on every kick transient
        const cPulse = Math.max(0, Math.min(1.0, (masterKick - 0.12) / 0.58));
        if (cPulse > 0.05) {
          const glow = Math.round(10 + cPulse * 18);
          const outerAlpha = (0.20 + cPulse * 0.65).toFixed(2);
          const innerAlpha = (cPulse * 0.35).toFixed(2);
          const borderCyan = (0.28 + cPulse * 0.65).toFixed(2);
          container.style.boxShadow = `0 0 ${glow}px rgba(0, 194, 212, ${outerAlpha}), inset 0 0 6px rgba(0, 194, 212, ${innerAlpha})`;
          container.style.borderColor = `rgba(0, 194, 212, ${borderCyan})`;
        } else {
          // Dark neutral rest state between beats: NEVER stays cyan
          container.style.boxShadow = '0 0 8px rgba(0, 194, 212, 0.08)';
          container.style.borderColor = 'rgba(255, 255, 255, 0.15)';
        }
      };

      updateContainerGlow(headerContainerRef.current);
      updateContainerGlow(mobileContainerRef.current);

      if (pillButtonRef.current) {
        const cPulse = Math.max(0, Math.min(1.0, (masterKick - 0.12) / 0.58));
        if (cPulse > 0.05) {
          const glow = Math.round(16 + cPulse * 22);
          const glowAlpha = (0.40 + cPulse * 0.45).toFixed(2);
          pillButtonRef.current.style.boxShadow = `0 0 ${glow}px rgba(0, 194, 212, ${glowAlpha})`;
        } else {
          pillButtonRef.current.style.boxShadow = '0 0 15px rgba(0, 194, 212, 0.20)';
        }
      }

      // 4. EQUALIZER BARS & FLOATING PHOSPHOR PEAK-CAPS (20 HEADER BARS)
      const hBars = headerBarsRef.current;
      const hCaps = headerPeakCapsRef.current;
      const peaks = peakHeightsRef.current;

      for (let i = 0; i < 20; i++) {
        const stem = hBars[i];
        const cap = hCaps[i];

        // Multi-frequency wave pattern across the frequency spectrum
        const wave1 = Math.sin(curTime * 9 + i * 0.55) * 0.5 + 0.5;
        const wave2 = Math.cos(curTime * 14 - i * 0.35) * 0.5 + 0.5;
        const polyWave = (wave1 * 0.6 + wave2 * 0.4);

        // Band-specific rhythmic excitation
        let bandBeat = 0;
        if (i < 4) {
          // Low Bass: driven dynamically by kick drum transients
          bandBeat = masterKick * 0.85 + polyWave * 0.20;
        } else if (i < 9) {
          // Warm Low-Mids: groove energy
          bandBeat = grooveEnergy * 0.65 + masterKick * 0.35 + polyWave * 0.25;
        } else if (i < 15) {
          // Bright Mids: snare & vocal energy
          bandBeat = masterSnare * 0.70 + grooveEnergy * 0.40 + polyWave * 0.25;
        } else {
          // Highs / Air: shimmer and percussive ticks
          bandBeat = grooveEnergy * 0.55 + wave1 * 0.45;
        }

        let finalNorm = bandBeat;

        // If Web Audio FFT is live, blend real FFT spectrum
        if (hasRealFft && data) {
          const binIndex = Math.min(120, Math.floor(1 + Math.pow(i / 19, 1.4) * 55));
          const rawVal = data[binIndex] || 0;
          const dynamicTilt = 0.75 + (i / 19) * 0.75;
          const fftNorm = Math.max(0, Math.min(1.0, (rawVal * dynamicTilt - 18) / 140));
          finalNorm = Math.max(0, Math.min(1.0, fftNorm * 0.6 + bandBeat * 0.4));
        }

        // Map norm (0..1) to height (4px..26px)
        const h = Math.round(4 + Math.max(0, Math.min(1.0, finalNorm)) * 22);

        if (stem) {
          stem.style.height = `${h}px`;
        }
        const mStem = mobileBarsRef.current[i];
        if (mStem) {
          mStem.style.height = `${h}px`;
        }

        // Floating peak caps with smooth gravity decay
        if (h >= peaks[i]) {
          peaks[i] = h;
        } else {
          peaks[i] = Math.max(4, peaks[i] - 0.75);
        }

        if (cap) {
          cap.style.bottom = `${peaks[i]}px`;
          cap.style.opacity = peaks[i] > 5 ? '1' : '0.3';
        }
        const mCap = mobilePeakCapsRef.current[i];
        if (mCap) {
          mCap.style.bottom = `${peaks[i]}px`;
          mCap.style.opacity = peaks[i] > 5 ? '1' : '0.3';
        }
      }

      // 5. Update 5 Floating Mini Bars in bottom-right corner
      const mBars = miniBarsRef.current;
      const mCaps = miniPeakCapsRef.current;
      const mPeaks = miniPeakHeightsRef.current;
      const miniPulses = [
        masterKick,
        grooveEnergy * 0.75 + masterKick * 0.35,
        masterSnare * 0.80 + grooveEnergy * 0.30,
        grooveEnergy * 0.70 + Math.sin(curTime * 12) * 0.30,
        grooveEnergy * 0.50 + Math.cos(curTime * 15) * 0.50
      ];

      for (let i = 0; i < 5; i++) {
        const stem = mBars[i];
        const cap = mCaps[i];
        const norm = Math.max(0, Math.min(1.0, miniPulses[i]));
        const h = Math.round(4 + norm * 14);

        if (stem) {
          stem.style.height = `${h}px`;
        }

        if (h >= mPeaks[i]) {
          mPeaks[i] = h;
        } else {
          mPeaks[i] = Math.max(4, mPeaks[i] - 0.65);
        }

        if (cap) {
          cap.style.bottom = `${mPeaks[i]}px`;
        }
      }

      rafRef.current = requestAnimationFrame(draw);
    };

    rafRef.current = requestAnimationFrame(draw);
  };

  const stopVisualizerLoop = () => {
    if (rafRef.current) {
      cancelAnimationFrame(rafRef.current);
      rafRef.current = null;
    }
    resetAllVisualizersToZero();
  };

  // Toggle Background Audio & Real-time Beat Sync
  const togglePlay = async () => {
    const audio = getAudio();
    if (!audio) return;

    if (isPlaying) {
      audio.pause();
      setIsPlaying(false);
      isPlayingRef.current = false;
      setIsDucked(false);
      wasPlayingBeforeVideoRef.current = false;
      stopVisualizerLoop();
    } else {
      initAudioContext();
      if (audioCtxRef.current && audioCtxRef.current.state === 'suspended') {
        try {
          await audioCtxRef.current.resume();
        } catch (e) {}
      }
      audio.play().then(() => {
        setIsPlaying(true);
        isPlayingRef.current = true;
        setIsDucked(false);
        wasPlayingBeforeVideoRef.current = true;
        startVisualizerLoop();
      }).catch((e) => {
        console.warn('Audio playback notice:', e);
      });
    }
  };

  const pauseForVideo = () => {
    const audio = getAudio();
    if (audio && !audio.paused) {
      audio.pause();
      setIsPlaying(false);
      isPlayingRef.current = false;
      setIsDucked(true);
      wasPlayingBeforeVideoRef.current = true;
      stopVisualizerLoop();
    }
  };

  const resumeAfterVideo = () => {
    const audio = getAudio();
    if (wasPlayingBeforeVideoRef.current && audio && audio.paused) {
      if (audioCtxRef.current && audioCtxRef.current.state === 'suspended') {
        audioCtxRef.current.resume().catch(() => {});
      }
      audio.play().then(() => {
        setIsPlaying(true);
        isPlayingRef.current = true;
        setIsDucked(false);
        startVisualizerLoop();
      }).catch(() => {});
    }
  };

  // Global Concurrency Relay: YouTube Iframe click (window blur), message events, and native video events
  useEffect(() => {
    const audio = getAudio();

    // Listen for track ending to reset visualizer state cleanly
    const handleEnded = () => {
      setIsPlaying(false);
      isPlayingRef.current = false;
      setIsDucked(false);
      wasPlayingBeforeVideoRef.current = false;
      stopVisualizerLoop();
    };

    const handlePause = () => {
      if (!wasPlayingBeforeVideoRef.current) {
        setIsPlaying(false);
        isPlayingRef.current = false;
        stopVisualizerLoop();
      }
    };

    if (audio) {
      audio.loop = true;
      audio.addEventListener('ended', handleEnded);
      audio.addEventListener('pause', handlePause);
    }

    const handleWindowBlur = () => {
      setTimeout(() => {
        if (document.activeElement && document.activeElement.tagName === 'IFRAME') {
          pauseForVideo();
        }
      }, 80);
    };

    const handleWindowMessage = (event: MessageEvent) => {
      try {
        const data = typeof event.data === 'string' ? JSON.parse(event.data) : event.data;
        if (!data) return;
        let playerState: number | undefined = undefined;
        if (typeof data.info === 'number') {
          playerState = data.info;
        } else if (data.info && typeof data.info.playerState === 'number') {
          playerState = data.info.playerState;
        }
        if (playerState === 1) {
          pauseForVideo();
        } else if (playerState === 2 || playerState === 0) {
          resumeAfterVideo();
        }
      } catch (e) {
        // Safe ignore non-JSON messages
      }
    };

    const handleNativePlay = (e: Event) => {
      const currentAudio = audioRef.current;
      if (currentAudio && e.target !== currentAudio) {
        if (e.target instanceof HTMLVideoElement) {
          document.querySelectorAll('video').forEach((v) => {
            if (v !== e.target && !v.paused) {
              v.pause();
            }
          });
        }
        pauseForVideo();
      }
    };

    const handleNativePause = (e: Event) => {
      const currentAudio = audioRef.current;
      if (currentAudio && e.target !== currentAudio) {
        const anyVideoPlaying = Array.from(document.querySelectorAll('video')).some(
          (v) => v !== e.target && !v.paused && !v.ended
        );
        if (!anyVideoPlaying) {
          resumeAfterVideo();
        }
      }
    };

    window.addEventListener('blur', handleWindowBlur);
    window.addEventListener('message', handleWindowMessage);
    document.addEventListener('play', handleNativePlay, true);
    document.addEventListener('pause', handleNativePause, true);

    // Initial handshake to YouTube iframes
    const sendHandshake = () => {
      const iframes = document.querySelectorAll('iframe');
      iframes.forEach((iframe) => {
        try {
          iframe.contentWindow?.postMessage('{"event":"listening"}', '*');
        } catch (e) {}
      });
    };
    sendHandshake();
    const timer = setTimeout(sendHandshake, 1200);

    return () => {
      clearTimeout(timer);
      if (audio) {
        audio.removeEventListener('ended', handleEnded);
        audio.removeEventListener('pause', handlePause);
      }
      window.removeEventListener('blur', handleWindowBlur);
      window.removeEventListener('message', handleWindowMessage);
      document.removeEventListener('play', handleNativePlay, true);
      document.removeEventListener('pause', handleNativePause, true);
      stopVisualizerLoop();
      if (audioRef.current) {
        audioRef.current.pause();
      }
    };
  }, []);

  // iOS Safari & Mobile WebKit touch active & hover listener trick (Auto-Bath standard)
  useEffect(() => {
    const enableTouchHover = () => {};
    window.addEventListener("touchstart", enableTouchHover, { passive: true });
    return () => {
      window.removeEventListener("touchstart", enableTouchHover);
    };
  }, []);

  const [activeTab, setActiveTab] = useState<"reel" | "fusion" | "fairlight" | "matrix">("reel");
  const [logoError, setLogoError] = useState(false);
  const [isSimulating, setIsSimulating] = useState(false);
  const [simProgress, setSimProgress] = useState(0);
  const [show4WorldsSkill, setShow4WorldsSkill] = useState(false);
  const [showStatLockedPipeline, setShowStatLockedPipeline] = useState(false);
  const [showEp01HeistBreakdown, setShowEp01HeistBreakdown] = useState(false);
  const [showEp02Resources, setShowEp02Resources] = useState(false);
  const [showWalk10Resources, setShowWalk10Resources] = useState(false);
  const [copiedStarterPrompt, setCopiedStarterPrompt] = useState(false);
  const [copiedWalk10Prompt, setCopiedWalk10Prompt] = useState(false);
  const [copied4WorldsSkill, setCopied4WorldsSkill] = useState(false);
  const [copiedContactEmail, setCopiedContactEmail] = useState(false);

  const WALK10_STARTER_PROMPT = `Build a 12-second vertical (1080x1920, 30fps, 360 frames) Remotion + React Three Fiber composition called Walk10Styles.
1. Load a single skinned GLB walk cycle (Walk_Loop) deterministically with mixer.setTime(fr / fps) inside useLayoutEffect.
2. Cycle through 10 distinct styles every 36 frames (1.2s): Blueprint CAD, Terminal ASCII, PS1/PS2 Retro, Spider-Verse 2.5D, Cyberpunk Neon, Chalkboard Sketch, Pop-Art Comic, Voxel Grid, Tactile Claymation, and Cinematic Studio 3D.
3. Step ONLY the character time on stop-motion styles (15fps PS2, 12fps Spider-Verse/Chalk/Pop-Art, 8fps Clay) while keeping the 3-preset harmonic camera smooth at 30fps.
4. Route every style through one EffectComposer + Uber GLSL ShaderPass (Sobel ink, ASCII atlas, Ben-Day halftones, 12-tap neon bloom, ACES filmic + horizontal anamorphic flare) with --concurrency=1 --gl=angle.
5. Do NOT render the full video yet — output commands to inspect 1 still frame per style first.`;

  const handleCopyWalk10Prompt = async () => {
    try {
      await navigator.clipboard.writeText(WALK10_STARTER_PROMPT);
      setCopiedWalk10Prompt(true);
      setTimeout(() => setCopiedWalk10Prompt(false), 2400);
    } catch {
      // Clipboard blocked
    }
  };

  const BEGINNER_STARTER_PROMPT = `Build a 15-second vertical (1080x1920, 30fps) Remotion composition called MyFirstReel.
1. Split into 3 clear beats: Hook (0-3s), One Proof Visual (3-11s), Simple CTA (11-15s).
2. Add a subtle 1.045x to 1.00x punch-in during frames 0-18 so the opening grabs attention.
3. Keep all important text and buttons above y=1600px (safe for Shorts/Reels UI).
4. Use spring physics for card entrances and zero CSS transitions (frame-deterministic!).
5. Do NOT render the full video yet — output commands to render 3 still frames for my review.`;

  const handleCopyStarterPrompt = async () => {
    try {
      await navigator.clipboard.writeText(BEGINNER_STARTER_PROMPT);
      setCopiedStarterPrompt(true);
      setTimeout(() => setCopiedStarterPrompt(false), 2400);
    } catch {
      // Clipboard blocked
    }
  };

  const handleContactEmailClick = async () => {
    try {
      await navigator.clipboard.writeText("sherif.seif@globevistahub.com");
      setCopiedContactEmail(true);
      setTimeout(() => setCopiedContactEmail(false), 3000);
    } catch {
      // Clipboard blocked in restricted context; mailto still triggers
    }
  };

  const handleCopy4WorldsSkill = async () => {
    try {
      await navigator.clipboard.writeText(FOUR_WORLDS_SKILL_MARKDOWN_RAW);
      setCopied4WorldsSkill(true);
      setTimeout(() => setCopied4WorldsSkill(false), 2400);
    } catch {
      // Clipboard blocked in restricted context
    }
  };

  // Canvas auto-scroll reference
  const canvasScrollRef = useRef<HTMLDivElement>(null);

  // Responsive typography auto-fit references
  const titleRef = useRef<HTMLHeadingElement>(null);
  const wordRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    const title = titleRef.current;
    const word = wordRef.current;
    if (!title || !word) return;

    const fit = () => {
      if (window.innerWidth >= 1024) {
        title.style.fontSize = "";
        return;
      }
      const REFERENCE_PX = 100;
      title.style.fontSize = `${REFERENCE_PX}px`;
      const wordWidth = word.offsetWidth;
      const available = title.clientWidth;
      if (!wordWidth || !available) return;
      title.style.fontSize = `${Math.min((available / wordWidth) * REFERENCE_PX * 0.95, 64)}px`;
    };

    fit();
    const fonts = (document as any).fonts;
    fonts?.ready?.then(fit);
    fonts?.addEventListener?.("loadingdone", fit);
    window.addEventListener("load", fit);
    window.addEventListener("resize", fit);
    const timers = [300, 1000, 2500].map((ms) => window.setTimeout(fit, ms));
    return () => {
      fonts?.removeEventListener?.("loadingdone", fit);
      window.removeEventListener("load", fit);
      window.removeEventListener("resize", fit);
      timers.forEach(window.clearTimeout);
    };
  }, []);

  // Autonomous Optical simulation trigger with auto-scrolling
  const runSimulation = () => {
    if (isSimulating) return;
    setIsSimulating(true);
    setSimProgress(0);

    // Scroll smoothly to start (MediaIn1)
    if (canvasScrollRef.current) {
      canvasScrollRef.current.scrollTo({ left: 0, behavior: "smooth" });
    }

    let step = 0;
    const interval = setInterval(() => {
      step += 1;
      const progress = Math.min(100, step * 10);
      setSimProgress(progress);

      if (step < FUSION_NODES.length) {
        const targetNode = FUSION_NODES[step];
        setActiveNode(targetNode);

        // AUTONOMOUS CAMERA TRACKING: Smoothly scroll canvas horizontally to center active node!
        if (canvasScrollRef.current) {
          const container = canvasScrollRef.current;
          const targetScrollX = Math.max(0, targetNode.x - (container.clientWidth / 2) + 70);
          container.scrollTo({ left: targetScrollX, behavior: "smooth" });
        }
      }

      if (step >= 10) {
        clearInterval(interval);
        // Autonomously glide all the way to reveal the final MediaOut node!
        if (canvasScrollRef.current) {
          canvasScrollRef.current.scrollTo({
            left: canvasScrollRef.current.scrollWidth,
            behavior: "smooth"
          });
        }
        setTimeout(() => setIsSimulating(false), 700);
      }
    }, 450);
  };

  const handleSelectNode = (node: NodeData) => {
    setActiveNode(node);
    // Smooth scroll to selected node
    if (canvasScrollRef.current) {
      const container = canvasScrollRef.current;
      const targetScrollX = Math.max(0, node.x - (container.clientWidth / 2) + 70);
      container.scrollTo({ left: targetScrollX, behavior: "smooth" });
    }
  };

  return (
    <main className="min-h-screen bg-[#050505] text-white selection:bg-[#00C2D4] selection:text-black font-sans relative overflow-x-hidden">
      {/* Persistent Native Audio Element (Direct OS Hardware Output) */}
      <audio id="studio-audio-player" ref={audioRef} src="/studio-audio.mp3" preload="auto" playsInline loop crossOrigin="anonymous" />
      


      {/* Optical Ambient Blur Blooms */}
      <div className="fixed top-0 left-1/4 w-[750px] h-[550px] bg-[#00C2D4]/5 rounded-full blur-[170px] pointer-events-none -z-10" />
      <div className="fixed bottom-0 right-1/4 w-[650px] h-[650px] bg-[#FF6600]/5 rounded-full blur-[190px] pointer-events-none -z-10" />

      {/* Navigation Header */}
      <nav className="border-b border-white/10 bg-[#050505]/95 backdrop-blur-2xl sticky top-0 z-50 px-3 sm:px-6 py-2 sm:py-3.5">
        <div className="max-w-7xl mx-auto flex flex-col sm:flex-row sm:items-center justify-between gap-y-2 sm:gap-x-4">
          
          {/* Row 1: Brand on Left, Upwork CTA on Right (Guaranteed Single Row on All Devices) */}
          <div className="flex items-center justify-between w-full sm:w-auto">
            {/* Brand Identity */}
            <div className="flex items-center gap-1.5 sm:gap-3 shrink-0">
              <img 
                src="/goodbrains-logo.png" 
                alt="Good Brains Studio"
                className="w-7 h-7 sm:w-10 sm:h-10 rounded-full object-contain shrink-0 filter drop-shadow-[0_0_12px_rgba(255,180,0,0.5)] border border-amber-500/30"
              />
              <div>
                <span className="font-mono text-[11px] sm:text-sm tracking-tight sm:tracking-widest uppercase font-bold text-white whitespace-nowrap block">
                  GOOD BRAINS <span className="text-[#00C2D4]">STUDIO</span>
                </span>
                <span className="text-[9px] sm:text-[10px] font-mono text-white/40 uppercase tracking-widest hidden md:block">
                  CINEMATIC AI & FAIRLIGHT AUDIO PIPELINE
                </span>
              </div>
            </div>

            {/* Upwork CTA on Mobile: Guaranteed In Row 1 on Top Right */}
            <div className="flex sm:hidden items-center shrink-0">
              <Link 
                href="https://www.upwork.com/freelancers/~01c65e863ec5fb99c7"
                target="_blank"
                onTouchStart={() => {}}
                className="inline-flex items-center gap-1 px-2 py-0.5 rounded-md text-[10px] font-mono font-bold uppercase tracking-tight bg-[#00C2D4] text-black hover:bg-white active:bg-white hover:scale-105 active:scale-95 transition-all shadow-[0_0_12px_rgba(0,194,212,0.35)] active:shadow-[0_0_20px_rgba(0,194,212,0.7)] whitespace-nowrap shrink-0"
              >
                Hire on Upwork <ArrowRight size={10} />
              </Link>
            </div>
          </div>

          {/* Row 2 (Mobile Only): CENTERED Fairlight Spectrum Visualizer Deck */}
          <div className="flex sm:hidden items-center justify-center w-full pt-1.5 border-t border-white/10">
            <HeaderFrequencyVisualizer 
              isPlaying={isPlaying} 
              isDucked={isDucked} 
              togglePlay={togglePlay} 
              headerBarsRef={mobileBarsRef} 
              headerPeakCapsRef={mobilePeakCapsRef} 
              headerContainerRef={mobileContainerRef} 
            />
          </div>

          {/* Desktop Right Controls (Visualizer + GoodBrains.pro + Desktop Upwork) */}
          <div className="hidden sm:flex items-center gap-3 md:gap-4 shrink-0">
            <HeaderFrequencyVisualizer 
              isPlaying={isPlaying} 
              isDucked={isDucked} 
              togglePlay={togglePlay} 
              headerBarsRef={headerBarsRef} 
              headerPeakCapsRef={headerPeakCapsRef} 
              headerContainerRef={headerContainerRef} 
            />

            {/* Visit GoodBrains.pro Header Button */}
            <a 
              href="https://www.goodbrains.pro"
              target="_top"
              rel="noopener noreferrer"
              onTouchStart={() => {}}
              className="hidden md:inline-flex items-center gap-1 px-3 py-1.5 rounded-lg text-xs font-mono font-bold uppercase tracking-wider bg-white/5 border border-white/15 text-white/80 hover:bg-white/10 active:bg-white/15 hover:text-white active:text-white active:scale-95 transition-all"
            >
              GoodBrains.pro <ExternalLink size={12} />
            </a>

            {/* Desktop Upwork CTA */}
            <Link 
              href="https://www.upwork.com/freelancers/~01c65e863ec5fb99c7"
              target="_blank"
              onTouchStart={() => {}}
              className="inline-flex items-center gap-1.5 px-4 py-2 rounded-lg text-xs font-mono font-bold uppercase tracking-wider bg-[#00C2D4] text-black hover:bg-white active:bg-white hover:scale-105 active:scale-95 transition-all shadow-[0_0_20px_rgba(0,194,212,0.4)] active:shadow-[0_0_25px_rgba(0,194,212,0.7)] whitespace-nowrap shrink-0"
            >
              Hire on Upwork <ArrowRight size={13} />
            </Link>
          </div>

        </div>
      </nav>

      {/* Kinetic Typography Hero Section */}
      <section className="max-w-6xl mx-auto px-4 sm:px-6 pt-12 sm:pt-16 md:pt-24 pb-12 sm:pb-16 text-center relative z-10">
        
        {/* Kinetic Badge */}
        <motion.div 
          initial={{ opacity: 0, y: -20, scale: 0.9 }}
          animate={{ opacity: 1, y: 0, scale: 1 }}
          transition={{ duration: 0.6 }}
          className="inline-flex items-center gap-2 px-3.5 py-1.5 rounded-full bg-white/5 border border-[#00C2D4]/30 text-[#00C2D4] font-mono text-[10px] sm:text-xs tracking-widest uppercase mb-6 shadow-[0_0_25px_rgba(0,194,212,0.2)]"
        >
          <Sparkles size={13} /> BEYOND GENERATIVE PROMPTS // TRUE OPTICAL & FAIRLIGHT COMPOSITION
        </motion.div>

        {/* 3D Kinetic Typography Headline (Locked to Exactly 2 Lines) */}
        <motion.div 
          variants={staggerContainer}
          initial="hidden"
          animate="visible"
          className="perspective-1000 mb-6"
        >
          <h1 
            ref={titleRef}
            className="text-4xl sm:text-6xl md:text-7xl lg:text-8xl font-heading font-bold text-white tracking-tight uppercase leading-[1.05] sm:leading-[1.08] mb-6 max-w-5xl mx-auto flex flex-col items-center justify-center text-center"
            style={{ perspective: "1000px" }}
          >
            {/* Line 1: TRANSFORMING alone */}
            <div className="whitespace-nowrap">
              <motion.span variants={kineticText} className="inline-block">
                TRANSFORMING
              </motion.span>
            </div>

            {/* Line 2: RAW AI INTO */}
            <div className="whitespace-nowrap mt-1 sm:mt-2 flex items-center justify-center gap-2.5 sm:gap-4">
              <motion.span variants={kineticText} className="inline-block text-[#00C2D4]">
                RAW AI
              </motion.span>{" "}
              <motion.span variants={kineticText} className="inline-block text-white">
                INTO
              </motion.span>
            </div>

            {/* Line 3: HOLLYWOOD CINEMA (centered, gradient) */}
            <div 
              ref={wordRef}
              className="whitespace-nowrap mt-1 sm:mt-2"
            >
              <motion.span 
                variants={kineticText} 
                className="inline-block bg-gradient-to-r from-white via-[#00C2D4] to-[#FF6600] bg-clip-text text-transparent"
              >
                HOLLYWOOD CINEMA
              </motion.span>
            </div>
          </h1>
        </motion.div>

        {/* Intentional Cinematic Anamorphic Optical Horizon */}
        <AnamorphicOpticalHorizon 
          coreBeamRef={horizonCoreBeamRef}
          diamondStarRef={horizonDiamondStarRef}
          halationRef={horizonHalationRef}
          outerStreakRef={horizonOuterStreakRef}
          ambientBloomRef={horizonAmbientBloomRef}
        />

        {/* Subtitle with Kinetic Fade */}
        <motion.p 
          initial={{ opacity: 0, y: 25 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.7, delay: 0.3 }}
          className="text-white/60 text-sm sm:text-base md:text-xl max-w-2xl mx-auto leading-relaxed mb-8 sm:mb-10 font-sans"
        >
          We do not deliver plastic AI slop. We fuse state-of-the-art generative passes with DaVinci Resolve 20 Fusion color science, anamorphic halation, 35mm photochemical grain, and Fairlight 32-bit broadcast audio mastering—delivering commercials that arrest thumb-scrolling and command high-ticket enterprise trust.
        </motion.p>

        {/* Interactive Tab Navigation */}
        <div className="grid grid-cols-2 sm:grid-cols-4 gap-1.5 sm:gap-2 p-1.5 bg-[#111]/90 border border-white/10 rounded-xl sm:rounded-2xl max-w-2xl mx-auto backdrop-blur-xl shadow-2xl">
          <button 
            onClick={() => setActiveTab("reel")}
            onTouchStart={() => {}}
            className={`py-2.5 px-2 sm:px-3 rounded-lg sm:rounded-xl text-[10px] sm:text-xs font-mono font-bold uppercase tracking-wider transition-all active:scale-95 active:brightness-110 ${
              activeTab === "reel" 
                ? "bg-[#00C2D4] text-black shadow-[0_0_25px_rgba(0,194,212,0.5)]" 
                : "text-white/60 hover:text-white active:text-white active:bg-white/10"
            }`}
          >
            Commercial Reel
          </button>
          <button 
            onClick={() => setActiveTab("fusion")}
            onTouchStart={() => {}}
            className={`py-2.5 px-2 sm:px-3 rounded-lg sm:rounded-xl text-[10px] sm:text-xs font-mono font-bold uppercase tracking-wider transition-all active:scale-95 active:brightness-110 ${
              activeTab === "fusion" 
                ? "bg-[#00C2D4] text-black shadow-[0_0_25px_rgba(0,194,212,0.5)]" 
                : "text-white/60 hover:text-white active:text-white active:bg-white/10"
            }`}
          >
            Fusion Graph
          </button>
          <button 
            onClick={() => setActiveTab("fairlight")}
            onTouchStart={() => {}}
            className={`py-2.5 px-2 sm:px-3 rounded-lg sm:rounded-xl text-[10px] sm:text-xs font-mono font-bold uppercase tracking-wider transition-all flex items-center justify-center gap-1.5 active:scale-95 active:brightness-110 ${
              activeTab === "fairlight" 
                ? "bg-[#00C2D4] text-black shadow-[0_0_25px_rgba(0,194,212,0.5)]" 
                : "text-white/60 hover:text-white active:text-white active:bg-white/10"
            }`}
          >
            <Volume2 size={13} />
            <span>Fairlight Audio</span>
          </button>
          <button 
            onClick={() => setActiveTab("matrix")}
            onTouchStart={() => {}}
            className={`py-2.5 px-2 sm:px-3 rounded-lg sm:rounded-xl text-[10px] sm:text-xs font-mono font-bold uppercase tracking-wider transition-all active:scale-95 active:brightness-110 ${
              activeTab === "matrix" 
                ? "bg-[#00C2D4] text-black shadow-[0_0_25px_rgba(0,194,212,0.5)]" 
                : "text-white/60 hover:text-white active:text-white active:bg-white/10"
            }`}
          >
            ROI Matrix
          </button>
        </div>
      </section>

      {/* ================= TAB 1: COMMERCIAL REEL ================= */}
      {activeTab === "reel" && (
        <section id="commercial-reels" className="max-w-7xl mx-auto px-4 sm:px-6 py-8 sm:py-10 space-y-16 sm:space-y-24 relative z-10">

          {/* NEWEST — ORIGINAL IP SERIES 01: STATLOCKED (2D-IN-3D PILOT 01) */}
          <motion.div
            id="statlocked-pilot-01"
            initial={{ opacity: 0, y: 40 }}
            whileInView={{ opacity: 1, y: 0 }}
            viewport={{ once: true }}
            transition={{ duration: 0.7 }}
            className="bg-[#0A0A0A] border border-[#00E5CC]/25 rounded-2xl sm:rounded-3xl p-4 sm:p-6 md:p-10 shadow-2xl relative overflow-hidden"
          >
            <div className="flex flex-col lg:flex-row gap-6 sm:gap-10 items-center">

              {/* Cinema Player Container */}
              <div className="w-full lg:w-7/12" onPointerDown={pauseForVideo}>
                <div className="relative rounded-xl sm:rounded-2xl overflow-hidden border border-[#00E5CC]/30 bg-black shadow-[0_0_40px_rgba(0,229,204,0.2)]">
                  <div className="relative aspect-video w-full">
                    <StudioYouTubePoster
                      videoId="OXsRldIEIrg"
                      poster="/images/studio/statlocked_pilot01_poster.jpg"
                      title="StatLocked Pilot 01 - What If Your Honesty Was Locked at 100%?"
                    />
                  </div>

                  <div className="px-3 sm:px-4 py-2 sm:py-2.5 bg-[#050505] border-t border-white/10 flex items-center justify-between text-[10px] sm:text-xs font-mono text-white/50">
                    <span className="flex items-center gap-1.5 sm:gap-2 text-[#00E5CC]">
                      <MonitorPlay size={13} /> 4K 30FPS // PURE CODE MASTER
                    </span>
                    <span>ZERO AI VIDEO GENERATORS</span>
                  </div>
                </div>
              </div>

              {/* Series Breakdown */}
              <div className="w-full lg:w-5/12 space-y-4 sm:space-y-6">
                <div>
                  <span className="text-[10px] sm:text-xs font-mono uppercase tracking-widest text-[#00E5CC] font-bold block mb-1">
                    Original IP Series 01 // StatLocked (2D-in-3D) · Latest
                  </span>
                  <h3 className="text-xl sm:text-2xl md:text-3xl font-bold uppercase tracking-tight text-white">
                    "What If Your Honesty Was Locked at 100%?"
                  </h3>
                </div>

                <div className="space-y-3 sm:space-y-4 text-xs sm:text-sm text-white/70">
                  <div className="p-3.5 sm:p-4 rounded-xl bg-white/5 border border-white/10 space-y-1">
                    <h4 className="font-mono text-xs font-bold text-white uppercase tracking-wider flex items-center gap-2">
                      <Sparkles size={14} className="text-[#00E5CC]" /> The Format (Interactive Storytelling)
                    </h4>
                    <p className="leading-relaxed">
                      Our new original animated channel built around audience-voted thought experiments. Every episode traps Pip in one absurd locked rule and ends with an A vs. B dilemma — the top-voted comment decides Episode 1.
                    </p>
                  </div>

                  <div className="p-3.5 sm:p-4 rounded-xl bg-white/5 border border-white/10 space-y-1">
                    <h4 className="font-mono text-xs font-bold text-white uppercase tracking-wider flex items-center gap-2">
                      <Cpu size={14} className="text-[#FF6600]" /> Deterministic Pipeline (100% Code)
                    </h4>
                    <p className="leading-relaxed">
                      Flat 2D illustrated character cards inside real Three.js 3D sets with custom bilinear InkPass outlines, grounded shadows, syllable-locked speech bubbles, 88 BPM Neo-Soul groove, and -14.2 LUFS Python DSP mastering.
                    </p>
                  </div>
                </div>

                <div className="flex flex-wrap gap-2.5 pt-1">
                  <a
                    href="https://youtu.be/OXsRldIEIrg"
                    target="_blank"
                    rel="noopener noreferrer"
                    className="inline-flex items-center gap-2 px-4 py-2 rounded-lg bg-[#00E5CC] text-black text-xs font-mono font-bold uppercase tracking-wider hover:brightness-110 transition"
                  >
                    <Play size={13} /> Watch &amp; Vote A/B
                  </a>
                  <a
                    href="https://www.youtube.com/@StatLocked"
                    target="_blank"
                    rel="noopener noreferrer"
                    className="inline-flex items-center gap-2 px-4 py-2 rounded-lg border border-[#00E5CC]/40 text-[#00E5CC] text-xs font-mono font-bold uppercase tracking-wider hover:bg-[#00E5CC]/10 transition"
                  >
                    @StatLocked <ExternalLink size={12} />
                  </a>
                </div>

                <div className="pt-1 flex flex-wrap gap-1.5 sm:gap-2 text-[10px] sm:text-xs font-mono text-white/50">
                  <span className="px-2.5 sm:px-3 py-1 bg-[#111] rounded border border-white/10">Three.js + Remotion</span>
                  <span className="px-2.5 sm:px-3 py-1 bg-[#111] rounded border border-white/10">2D-in-3D InkPass</span>
                  <span className="px-2.5 sm:px-3 py-1 bg-[#111] rounded border border-white/10">Python DSP (-14.2 LUFS)</span>
                </div>
              </div>

            </div>

            {/* Collapsible Pipeline Breakdown: InkPass / NOINK / boxMats() / Pure-Uncut DSP */}
            <div className="mt-6 pt-5 border-t border-white/10">
              <button
                type="button"
                onClick={() => setShowStatLockedPipeline((v) => !v)}
                aria-expanded={showStatLockedPipeline}
                className="w-full flex items-center justify-between gap-3 px-4 py-3 rounded-xl bg-white/[0.03] hover:bg-white/[0.06] border border-[#00E5CC]/25 text-left transition cursor-pointer"
              >
                <span className="flex items-center gap-2.5 text-xs font-mono font-bold uppercase tracking-wider text-[#00E5CC]">
                  <Terminal size={14} className="shrink-0" />
                  Inspect Pipeline: InkPass · NOINK · boxMats() · Audio DSP
                </span>
                {showStatLockedPipeline ? (
                  <ChevronUp size={16} className="text-[#00E5CC] shrink-0" />
                ) : (
                  <ChevronDown size={16} className="text-white/60 shrink-0" />
                )}
              </button>

              <AnimatePresence initial={false}>
                {showStatLockedPipeline && (
                  <motion.div
                    initial={{ opacity: 0, height: 0 }}
                    animate={{ opacity: 1, height: "auto" }}
                    exit={{ opacity: 0, height: 0 }}
                    transition={{ duration: 0.25 }}
                    className="overflow-hidden"
                  >
                    <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-3 pt-4 text-xs">
                      <div className="p-4 rounded-xl bg-black/50 border border-white/10 space-y-1.5">
                        <div className="font-mono text-[11px] font-bold uppercase tracking-wider text-[#00E5CC]">
                          01 // InkPass AA Kernel
                        </div>
                        <p className="text-white/70 leading-relaxed">
                          Replaced <code className="text-white/90">NearestFilter</code> with <code className="text-white/90">THREE.LinearFilter</code> + a tight <code className="text-white/90">±0.65px</code> bilinear composite kernel (<code className="text-white/90">#0A0712</code>) to kill stair-step edge crawl on camera moves.
                        </p>
                      </div>

                      <div className="p-4 rounded-xl bg-black/50 border border-white/10 space-y-1.5">
                        <div className="font-mono text-[11px] font-bold uppercase tracking-wider text-[#FFB400]">
                          02 // NOINK Layer Mask
                        </div>
                        <p className="text-white/70 leading-relaxed">
                          Isolates rugs, soft plush props, grazing window mullions, and 16-segment ceramic mugs from screen-space edge detection — eliminating blotches, shimmer, and z-fighting flicker.
                        </p>
                      </div>

                      <div className="p-4 rounded-xl bg-black/50 border border-white/10 space-y-1.5">
                        <div className="font-mono text-[11px] font-bold uppercase tracking-wider text-[#FF6600]">
                          03 // boxMats() Borders
                        </div>
                        <p className="text-white/70 leading-relaxed">
                          Bakes aspect-exact <code className="text-white/90">#0A0712</code> borders per face onto laptops, marble bars, and counters with <code className="text-white/90">receiveShadow=false</code> for razor-sharp cartoon edges and zero shadow crawl.
                        </p>
                      </div>

                      <div className="p-4 rounded-xl bg-black/50 border border-white/10 space-y-1.5">
                        <div className="font-mono text-[11px] font-bold uppercase tracking-wider text-[#22C55E]">
                          04 // Pure-Uncut DSP Mix
                        </div>
                        <p className="text-white/70 leading-relaxed">
                          Decodes raw narration whole (zero comb-filtering de-esser or chunk slicing), locks an 88 BPM Neo-Soul groove at <code className="text-white/90">-11 dB</code> mid-band with sidechain ducking + 23 synced SFX, mastered to <code className="text-white/90">-14.2 LUFS</code>.
                        </p>
                      </div>
                    </div>
                  </motion.div>
                )}
              </AnimatePresence>
            </div>
          </motion.div>

          {/* COMMERCIAL 1: REAL ESTATE */}
          <motion.div 
            initial={{ opacity: 0, y: 40 }}
            whileInView={{ opacity: 1, y: 0 }}
            viewport={{ once: true }}
            transition={{ duration: 0.7 }}
            className="bg-[#0A0A0A] border border-white/10 rounded-2xl sm:rounded-3xl p-4 sm:p-6 md:p-10 shadow-2xl relative overflow-hidden"
          >
            <div className="flex flex-col lg:flex-row-reverse gap-6 sm:gap-10 items-center">
              
              {/* Cinema Player Container */}
              <div className="w-full lg:w-7/12" onPointerDown={pauseForVideo}>
                <div className="relative rounded-xl sm:rounded-2xl overflow-hidden border border-white/15 bg-black shadow-[0_0_40px_rgba(0,194,212,0.2)]">
                  <div className="relative aspect-video w-full">
                    <StudioYouTubePoster
                      videoId="f4dQBbeSF2I"
                      poster="https://i.ytimg.com/vi/f4dQBbeSF2I/maxresdefault.jpg"
                      title="Real Estate Commercial - Stop Selling Barren Land"
                    />
                  </div>
                  
                  <div className="px-3 sm:px-4 py-2 sm:py-2.5 bg-[#050505] border-t border-white/10 flex items-center justify-between text-[10px] sm:text-xs font-mono text-white/50">
                    <span className="flex items-center gap-1.5 sm:gap-2 text-[#00C2D4]">
                      <MonitorPlay size={13} /> 4K 60FPS MASTER
                    </span>
                    <span>2.39:1 ANAMORPHIC DCI-P3</span>
                  </div>
                </div>
              </div>

              {/* Client Business Breakdown */}
              <div className="w-full lg:w-5/12 space-y-4 sm:space-y-6">
                <div>
                  <span className="text-[10px] sm:text-xs font-mono uppercase tracking-widest text-[#00C2D4] font-bold block mb-1">
                    Commercial Spot 01 // Luxury Real Estate
                  </span>
                  <h3 className="text-xl sm:text-2xl md:text-3xl font-bold uppercase tracking-tight text-white">
                    "Stop Selling Barren Land — Sell The Dream"
                  </h3>
                </div>

                <div className="space-y-3 sm:space-y-4 text-xs sm:text-sm text-white/70">
                  <div className="p-3.5 sm:p-4 rounded-xl bg-white/5 border border-white/10 space-y-1">
                    <h4 className="font-mono text-xs font-bold text-white uppercase tracking-wider flex items-center gap-2">
                      <ShieldCheck size={14} className="text-[#00C2D4]" /> The Business Hook (Why It Converts)
                    </h4>
                    <p className="leading-relaxed">
                      Pre-construction luxury real estate can't sell vacant dirt at premium valuations. This spot sells emotional aspiration, architectural prestige, and lifestyle status to high-net-worth investors before a single foundation is poured.
                    </p>
                  </div>

                  <div className="p-3.5 sm:p-4 rounded-xl bg-white/5 border border-white/10 space-y-1">
                    <h4 className="font-mono text-xs font-bold text-white uppercase tracking-wider flex items-center gap-2">
                      <Sliders size={14} className="text-[#FF6600]" /> Optical Science (How It Was Engineered)
                    </h4>
                    <p className="leading-relaxed">
                      Color-graded using custom Kodak 2383 emulation curves in DaVinci Resolve. Micro-contrast highlight compression eliminates AI waxiness, creating photorealistic morning golden hour lighting that commands confidence.
                    </p>
                  </div>
                </div>

                <div className="pt-1 sm:pt-2 flex flex-wrap gap-1.5 sm:gap-2 text-[10px] sm:text-xs font-mono text-white/50">
                  <span className="px-2.5 sm:px-3 py-1 bg-[#111] rounded border border-white/10">Architecture Pre-Viz</span>
                  <span className="px-2.5 sm:px-3 py-1 bg-[#111] rounded border border-white/10">Kodak 2383 LUT</span>
                  <span className="px-2.5 sm:px-3 py-1 bg-[#111] rounded border border-white/10">35mm Halation</span>
                </div>
              </div>

            </div>
          </motion.div>

          {/* COMMERCIAL 2: NARRATIVE SCI-FI DRAMA */}
          <motion.div 
            initial={{ opacity: 0, y: 40 }}
            whileInView={{ opacity: 1, y: 0 }}
            viewport={{ once: true }}
            transition={{ duration: 0.7 }}
            className="bg-[#0A0A0A] border border-white/10 rounded-2xl sm:rounded-3xl p-4 sm:p-6 md:p-10 shadow-2xl relative overflow-hidden"
          >
            <div className="flex flex-col lg:flex-row gap-6 sm:gap-10 items-center">
              
              {/* Cinema Player Container */}
              <div className="w-full lg:w-7/12" onPointerDown={pauseForVideo}>
                <div className="relative rounded-xl sm:rounded-2xl overflow-hidden border border-white/15 bg-black shadow-[0_0_40px_rgba(255,102,0,0.2)]">
                  <div className="relative aspect-video w-full">
                    <StudioYouTubePoster
                      videoId="34LMdZ_wU6A"
                      poster="https://i.ytimg.com/vi/34LMdZ_wU6A/maxresdefault.jpg"
                      title="Cinematic Sci-Fi Drama - Stop Lagging, Start Living"
                    />
                  </div>
                  
                  <div className="px-3 sm:px-4 py-2 sm:py-2.5 bg-[#050505] border-t border-white/10 flex items-center justify-between text-[10px] sm:text-xs font-mono text-white/50">
                    <span className="flex items-center gap-1.5 sm:gap-2 text-[#FF6600]">
                      <MonitorPlay size={13} /> 4K 60FPS CINEMATIC MASTER
                    </span>
                    <span>2.39:1 ARRI RAW REC.709</span>
                  </div>
                </div>
              </div>

              {/* Client Business Breakdown */}
              <div className="w-full lg:w-5/12 space-y-4 sm:space-y-6">
                <div>
                  <span className="text-[10px] sm:text-xs font-mono uppercase tracking-widest text-[#FF6600] font-bold block mb-1">
                    Commercial Spot 02 // Tech & Consumer Drama
                  </span>
                  <h3 className="text-xl sm:text-2xl md:text-3xl font-bold uppercase tracking-tight text-white">
                    "Stop Lagging, Start Living"
                  </h3>
                </div>

                <div className="space-y-3 sm:space-y-4 text-xs sm:text-sm text-white/70">
                  <div className="p-3.5 sm:p-4 rounded-xl bg-white/5 border border-white/10 space-y-1">
                    <h4 className="font-mono text-xs font-bold text-white uppercase tracking-wider flex items-center gap-2">
                      <ShieldCheck size={14} className="text-[#FF6600]" /> The Business Hook (Why It Converts)
                    </h4>
                    <p className="leading-relaxed">
                      Engineered for high-stakes narrative tension that arrests thumb-scrolling within the critical first 1.8 seconds. Uses dramatic character pacing to trigger immediate viewer curiosity and viral retention.
                    </p>
                  </div>

                  <div className="p-3.5 sm:p-4 rounded-xl bg-white/5 border border-white/10 space-y-1">
                    <h4 className="font-mono text-xs font-bold text-white uppercase tracking-wider flex items-center gap-2">
                      <Sliders size={14} className="text-[#00C2D4]" /> Optical Science (How It Was Engineered)
                    </h4>
                    <p className="leading-relaxed">
                      Multi-plane DaVinci Resolve Fusion color grading with authentic 35mm photochemical grain overlay. Maintains strict actor facial fidelity across camera pans and lighting changes without digital drift.
                    </p>
                  </div>
                </div>

                <div className="pt-1 sm:pt-2 flex flex-wrap gap-1.5 sm:gap-2 text-[10px] sm:text-xs font-mono text-white/50">
                  <span className="px-2.5 sm:px-3 py-1 bg-[#111] rounded border border-white/10">Character Lock</span>
                  <span className="px-2.5 sm:px-3 py-1 bg-[#111] rounded border border-white/10">Planar Motion</span>
                  <span className="px-2.5 sm:px-3 py-1 bg-[#111] rounded border border-white/10">DCI-P3 Color</span>
                </div>
              </div>

            </div>
          </motion.div>

          
          {/* SECTION HEADER: VERTICAL VIRAL REELS & SOCIAL ARCHITECTURE */}
          <div className="pt-8 sm:pt-14 border-t border-white/10 flex flex-col md:flex-row md:items-end justify-between gap-4">
            <div>
              <span className="text-[10px] sm:text-xs font-mono uppercase tracking-widest text-[#00C2D4] font-bold block mb-1">
                OMNICHANNEL PIPELINE // 9:16 MOBILE ARCHITECTURE
              </span>
              <h3 className="text-xl sm:text-3xl font-bold uppercase tracking-tight text-white">
                Vertical Social Campaigns & Generative Systems
              </h3>
            </div>
            <p className="text-xs sm:text-sm text-white/60 max-w-md">
              High-velocity viral reels engineered for sub-2-second thumb arrest, 60 FPS mobile kinetic typography, and deterministic character consistency across TikTok, Reels, and YouTube Shorts.
            </p>
          </div>

          {/* ================= SPOT 13 (NEWEST): $100 VS $400M PURE PYTHON HEIST BREAKDOWN ================= */}
          <motion.div
            id="statlocked-ep01-heist-breakdown"
            initial={{ opacity: 0, y: 40 }}
            whileInView={{ opacity: 1, y: 0 }}
            viewport={{ once: true }}
            transition={{ duration: 0.7 }}
            className="bg-[#0A0A0A] border border-[#00E5CC]/45 rounded-2xl sm:rounded-3xl p-4 sm:p-6 md:p-10 shadow-2xl relative overflow-hidden"
          >
            <div className="flex flex-col lg:flex-row gap-6 sm:gap-10 items-start">

              {/* Vertical 9:16 On-Site HTML5 Player */}
              <div className="w-full lg:w-5/12 flex justify-center lg:sticky lg:top-24" onPointerDown={pauseForVideo}>
                <div className="relative w-full max-w-[320px] sm:max-w-[350px] rounded-2xl sm:rounded-3xl overflow-hidden border border-[#00E5CC]/55 bg-black shadow-[0_0_55px_rgba(0,229,204,0.22)]">
                  <div className="relative aspect-[9/16] w-full bg-[#050505]">
                    <StudioLocalPlayer
                      src="/goodbrains_statlocked_ep01_breakdown.mp4"
                      poster="/images/studio/goodbrains_statlocked_ep01_poster.jpg"
                      title="$100 vs $400M Heist — Built 100% in Pure Python + Blender 5.2"
                    />
                  </div>
                  <div className="px-3 sm:px-4 py-2 sm:py-2.5 bg-[#050505] border-t border-white/10 flex items-center justify-between text-[10px] sm:text-xs font-mono text-white/55">
                    <span className="flex items-center gap-1.5 text-[#00E5CC]">
                      <Smartphone size={13} /> 9:16 // BLENDER 5.2 · FFT DSP
                    </span>
                    <span>28.0S // 30 FPS</span>
                  </div>
                </div>
              </div>

              {/* Technical Breakdown & Studio Actions */}
              <div className="w-full lg:w-7/12 space-y-4 sm:space-y-5">
                <div>
                  <div className="flex flex-wrap items-center gap-2 mb-1.5">
                    <span className="px-2 py-0.5 rounded bg-[#00E5CC]/15 border border-[#00E5CC]/45 text-[#00E5CC] text-[10px] font-mono font-bold uppercase tracking-wider">
                      New · Latest Studio Build
                    </span>
                    <span className="text-[10px] sm:text-xs font-mono uppercase tracking-widest text-[#FFB400] font-bold">
                      Vertical Spot 13 // GoodBrains × StatLocked Ep. 01
                    </span>
                  </div>
                  <h3 className="text-xl sm:text-2xl md:text-3xl font-bold uppercase tracking-tight text-white">
                    &ldquo;$100 vs $400M Heist — 100% Code, Zero AI Video&rdquo;
                  </h3>
                  <p className="mt-2 text-xs sm:text-sm text-white/65 leading-relaxed">
                    A 28-second vertical teardown of <strong className="text-white">StatLocked Episode 01 (Chapter 1)</strong> — an animated heist sequence built deterministically in <strong className="text-white">Blender 5.2 Python (BPY)</strong>, voiced with a dramatic micro-story overlay so your ears follow the plot while your eyes inspect the craft. Zero AI video generators, zero prop clipping, and studio-mastered <strong className="text-white">Ocean&apos;s Eleven-style</strong> jazz audio.
                  </p>
                </div>

                <div className="grid grid-cols-1 gap-3 text-xs sm:text-sm text-white/75">
                  <div className="p-3.5 sm:p-4 rounded-xl bg-white/5 border border-[#00E5CC]/25 space-y-1.5">
                    <h4 className="font-mono text-xs font-bold text-[#00E5CC] uppercase tracking-wider flex items-center gap-2">
                      <MonitorPlay size={14} /> Live 3D CCTV Control Room &amp; 100+ Cast
                    </h4>
                    <p className="leading-relaxed">
                      Over 100 procedurally dressed 3D casino guests, custom 3-band cel + ink shaders, a 5-star Art-Deco cocktail bar, and an isolated full-3D security room running a <code className="text-white/90">36-frame</code> live moving surveillance feed with sapphire dome cameras.
                    </p>
                  </div>

                  <div className="p-3.5 sm:p-4 rounded-xl bg-white/5 border border-[#FFB400]/25 space-y-1.5">
                    <h4 className="font-mono text-xs font-bold text-[#FFB400] uppercase tracking-wider flex items-center gap-2">
                      <Cpu size={14} /> &plusmn;0.35mm Contact Lock &amp; 4-Frame V-Fold
                    </h4>
                    <p className="leading-relaxed">
                      Hand-to-rail contact locked flush onto the ink line (<code className="text-white/90">z_min = 0.8560 ± 0.00035m</code>), an intentional lens-cheated <code className="text-white/90">A♦</code> second-deal cuff tell, and a monotonic 4-frame <code className="text-white/90">$100</code> bill snap with zero fluttering or mesh pass-through.
                    </p>
                  </div>

                  <div className="p-3.5 sm:p-4 rounded-xl bg-white/5 border border-[#38BDF8]/25 space-y-1.5">
                    <h4 className="font-mono text-xs font-bold text-[#38BDF8] uppercase tracking-wider flex items-center gap-2">
                      <Sliders size={14} /> Zero-Phase FFT Audio Gate (46.4% &rarr; 3.0% Sub Mud)
                    </h4>
                    <p className="leading-relaxed">
                      Re-engineered music prompts plus a custom zero-phase NumPy FFT crossover cut low-end &ldquo;helicopter&rdquo; mud from <code className="text-white/90">46.4%</code> down to <code className="text-white/90">3.0%</code> under 80 Hz — paired with RMS-normalized, peak-aligned foley SFX and mid-band ducked heist narration.
                    </p>
                  </div>
                </div>

                {/* Unified Studio Signature Actions */}
                <StudioActionBar
                  commissionLabel="Commission 3D Episode"
                  youtubeUrl="https://youtube.com/shorts/WRQIn2y8bos"
                  downloadHref="/goodbrains_statlocked_ep01_breakdown.mp4"
                  downloadName="GoodBrains_StatLocked_Ep01_Breakdown_1080p.mp4"
                  extra={
                    <button
                      type="button"
                      onClick={() => setShowEp01HeistBreakdown((v) => !v)}
                      aria-expanded={showEp01HeistBreakdown}
                      className="inline-flex items-center gap-2 px-3.5 py-2 rounded-lg bg-white/8 border border-white/25 text-white font-mono text-xs font-bold uppercase tracking-wider hover:border-[#00E5CC]/60 hover:text-[#00E5CC] transition-all cursor-pointer"
                    >
                      <Terminal size={13} />
                      {showEp01HeistBreakdown ? "Hide Build Specs" : "Full Build Breakdown"}
                      {showEp01HeistBreakdown ? <ChevronUp size={13} /> : <ChevronDown size={13} />}
                    </button>
                  }
                />

                <div className="flex flex-wrap gap-2 text-[10px] sm:text-xs font-mono text-white/60">
                  <span className="px-2.5 sm:px-3 py-1 bg-[#111] rounded border border-white/10">Blender 5.2 · BPY</span>
                  <span className="px-2.5 sm:px-3 py-1 bg-[#111] rounded border border-white/10">Live 3D CCTV</span>
                  <span className="px-2.5 sm:px-3 py-1 bg-[#111] rounded border border-white/10">&plusmn;0.35mm Contact</span>
                  <span className="px-2.5 sm:px-3 py-1 bg-[#111] rounded border border-white/10">NumPy FFT Audio</span>
                  <span className="px-2.5 sm:px-3 py-1 bg-[#111] rounded border border-white/10">Zero AI Video</span>
                </div>

                {/* Expandable Engineering Teardown (For Studios, Directors & Technical Buyers) */}
                <AnimatePresence initial={false}>
                  {showEp01HeistBreakdown && (
                    <motion.div
                      initial={{ opacity: 0, height: 0 }}
                      animate={{ opacity: 1, height: "auto" }}
                      exit={{ opacity: 0, height: 0 }}
                      transition={{ duration: 0.28 }}
                      className="overflow-hidden"
                    >
                      <div className="mt-3 rounded-2xl bg-[#05080D] border border-[#00E5CC]/30 p-4 sm:p-5 space-y-3">
                        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-2 pb-3 border-b border-white/10">
                          <div className="flex items-center gap-2 text-[11px] font-mono text-[#00E5CC] font-bold uppercase tracking-wider">
                            <Terminal size={13} /> Production Architecture // Ep. 01 Ch. 1 V2
                          </div>
                          <span className="text-[10px] font-mono text-white/50">
                            74.17s Master · 2,225 Frames · 4K UHD &amp; 1080p HD
                          </span>
                        </div>
                        <div className="grid grid-cols-1 sm:grid-cols-2 gap-3 text-[11px] sm:text-xs font-mono">
                          <div className="p-3 rounded-xl bg-black/70 border border-white/10 space-y-1">
                            <div className="text-[#00E5CC] font-bold uppercase tracking-wider">01 // Geometry &amp; Set Reuse</div>
                            <p className="text-white/70 font-sans leading-relaxed">
                              Reusable Grand Hall base template with 43 sculpted cocktail bottles (necks, caps, labels, backface-culled ink hulls), mezzanine brass frame, and 100+ cast characters ready across Chapters 2&ndash;10.
                            </p>
                          </div>
                          <div className="p-3 rounded-xl bg-black/70 border border-white/10 space-y-1">
                            <div className="text-[#FFB400] font-bold uppercase tracking-wider">02 // Mechanical QA &amp; Contact</div>
                            <p className="text-white/70 font-sans leading-relaxed">
                              Per-frame location keyframes eliminated IK solver overrides. Monotonic shape-key curves locked the 4-frame bill fold and removed micro-flutter before final FFmpeg assembly.
                            </p>
                          </div>
                          <div className="p-3 rounded-xl bg-black/70 border border-white/10 space-y-1">
                            <div className="text-[#38BDF8] font-bold uppercase tracking-wider">03 // FFT Spectral Mastering</div>
                            <p className="text-white/70 font-sans leading-relaxed">
                              Automated FFT gate rejects sub-heavy tracks before muxing (<code className="text-white/90">&lt;80 Hz &le; 25%</code>, <code className="text-white/90">200&ndash;6k &ge; 45%</code>). Peak-offset aligned SFX (<code className="text-white/90">bill slap 577ms</code>, <code className="text-white/90">watch beep 463ms</code>, <code className="text-white/90">servo 246ms</code>).
                            </p>
                          </div>
                          <div className="p-3 rounded-xl bg-black/70 border border-white/10 space-y-1">
                            <div className="text-[#00E5CC] font-bold uppercase tracking-wider">04 // Dual-Track Retention Design</div>
                            <p className="text-white/70 font-sans leading-relaxed">
                              Zero redundancy between audio and graphics: ElevenLabs v4 narration hooks the viewer with the heist stakes while on-screen HUD badges prove the engineering layer by layer.
                            </p>
                          </div>
                        </div>
                      </div>
                    </motion.div>
                  )}
                </AnimatePresence>
              </div>
            </div>
          </motion.div>

          {/* ================= SPOT 12: 2D -> 3D PIP IN PURE BLENDER PYTHON ================= */}
          <motion.div
            id="pip-2d-to-3d-blender"
            initial={{ opacity: 0, y: 40 }}
            whileInView={{ opacity: 1, y: 0 }}
            viewport={{ once: true }}
            transition={{ duration: 0.7 }}
            className="bg-[#0A0A0A] border border-[#FFB400]/45 rounded-2xl sm:rounded-3xl p-4 sm:p-6 md:p-10 shadow-2xl relative overflow-hidden"
          >
            <div className="flex flex-col lg:flex-row-reverse gap-6 sm:gap-10 items-start">

              {/* Vertical 9:16 On-Site HTML5 Player */}
              <div className="w-full lg:w-5/12 flex justify-center lg:sticky lg:top-24" onPointerDown={pauseForVideo}>
                <div className="relative w-full max-w-[320px] sm:max-w-[350px] rounded-2xl sm:rounded-3xl overflow-hidden border border-[#FFB400]/55 bg-black shadow-[0_0_55px_rgba(255,180,0,0.22)]">
                  <div className="relative aspect-[9/16] w-full bg-[#050505]">
                    <StudioLocalPlayer
                      src="/goodbrains_pip_2d_to_3d.mp4"
                      poster="/images/studio/goodbrains_pip_2d_to_3d_poster.jpg"
                      title="2D to 3D in Pure Blender Python — $0, No AI Video"
                    />
                  </div>
                  <div className="px-3 sm:px-4 py-2 sm:py-2.5 bg-[#050505] border-t border-white/10 flex items-center justify-between text-[10px] sm:text-xs font-mono text-white/55">
                    <span className="flex items-center gap-1.5 text-[#FFB400]">
                      <Smartphone size={13} /> 9:16 // BLENDER 5.2 · BPY
                    </span>
                    <span>11.2S // 2.1S / FR</span>
                  </div>
                </div>
              </div>

              {/* Technical Breakdown & Cross-Channel Actions */}
              <div className="w-full lg:w-7/12 space-y-4 sm:space-y-5">
                <div>
                  <div className="flex flex-wrap items-center gap-2 mb-1.5">
                    <span className="px-2 py-0.5 rounded bg-[#FFB400]/15 border border-[#FFB400]/45 text-[#FFB400] text-[10px] font-mono font-bold uppercase tracking-wider">
                      New · Viral Breakout
                    </span>
                    <span className="text-[10px] sm:text-xs font-mono uppercase tracking-widest text-[#00E5CC] font-bold">
                      Vertical Spot 12 // GoodBrains × StatLocked
                    </span>
                  </div>
                  <h3 className="text-xl sm:text-2xl md:text-3xl font-bold uppercase tracking-tight text-white">
                    &ldquo;2D &rarr; 3D in Pure Blender Python ($0, No AI Video)&rdquo;
                  </h3>
                  <p className="mt-2 text-xs sm:text-sm text-white/65 leading-relaxed">
                    When our 2D pilot stalled, we rebuilt <strong className="text-white">Pip</strong> completely in 3D via deterministic <strong className="text-white">Blender 5.2 Python (BPY)</strong> — zero AI video credits, zero render farms, rendered locally on a Quadro K2200 at <code className="text-white/90">~2.1s/frame</code>. Cross-launched on both channels: <strong className="text-white">1.1K views (160.6% APV)</strong> on GoodBrains and <strong className="text-white">935 views (202.1% APV)</strong> on StatLocked in the first 4 hours.
                  </p>
                </div>

                <div className="grid grid-cols-1 gap-3 text-xs sm:text-sm text-white/75">
                  <div className="p-3.5 sm:p-4 rounded-xl bg-white/5 border border-[#FFB400]/25 space-y-1.5">
                    <h4 className="font-mono text-xs font-bold text-[#FFB400] uppercase tracking-wider flex items-center gap-2">
                      <Cpu size={14} /> Symmetric 2-Bone Analytic IK (Zero Foot Slip)
                    </h4>
                    <p className="leading-relaxed">
                      Exact closed-form leg IK (<code className="text-white/90">THIGH/SHIN = 0.405m</code>, <code className="text-white/90">HIP_REST_Z = 0.867m</code>, <code className="text-white/90">STEP_LEN = 0.46m</code>) with mirror-locked stride offsets so both feet plant cleanly on every passing frame with zero limp or drift.
                    </p>
                  </div>

                  <div className="p-3.5 sm:p-4 rounded-xl bg-white/5 border border-[#00E5CC]/25 space-y-1.5">
                    <h4 className="font-mono text-xs font-bold text-[#00E5CC] uppercase tracking-wider flex items-center gap-2">
                      <Layers size={14} /> 3-Band Cel Shading + Solidify Ink Outlines
                    </h4>
                    <p className="leading-relaxed">
                      Crisp EEVEE Next toon palette, closed-manifold kangaroo pocket, independent 5-object face geometry (isolated blinks with zero brow/mouth deflection), and a glowing cyan padlock emblem — retaining authentic 2D charm inside full 3D camera orbits.
                    </p>
                  </div>

                  <div className="p-3.5 sm:p-4 rounded-xl bg-white/5 border border-[#38BDF8]/25 space-y-1.5">
                    <h4 className="font-mono text-xs font-bold text-[#38BDF8] uppercase tracking-wider flex items-center gap-2">
                      <Sliders size={14} /> Gold 2D &harr; 3D Wipe &amp; Dual-Channel Launch
                    </h4>
                    <p className="leading-relaxed">
                      Opens on an instant <code className="text-white/90">50/50</code> split hook, cuts cleanly across 4 native <code className="text-white/90">1080×1920</code> Blender camera angles, and closes with a beat-synced gold <code className="text-white/90">2D &harr; 3D</code> ping-pong wipe leading viewers from GoodBrains straight to StatLocked Ep. 01.
                    </p>
                  </div>
                </div>

                {/* Unified Studio Signature Actions */}
                <StudioActionBar
                  commissionLabel="Commission 3D Rig"
                  youtubeUrl="https://youtube.com/shorts/uzl092flyFY"
                  downloadHref="/goodbrains_pip_2d_to_3d.mp4"
                  downloadName="GoodBrains_Pip_2Dto3D_Blender_Python_1080p.mp4"
                />

                <div className="flex flex-wrap gap-2 text-[10px] sm:text-xs font-mono text-white/60">
                  <span className="px-2.5 sm:px-3 py-1 bg-[#111] rounded border border-white/10">Blender 5.2 · BPY</span>
                  <span className="px-2.5 sm:px-3 py-1 bg-[#111] rounded border border-white/10">2-Bone Analytic IK</span>
                  <span className="px-2.5 sm:px-3 py-1 bg-[#111] rounded border border-white/10">3-Band Cel + Ink</span>
                  <span className="px-2.5 sm:px-3 py-1 bg-[#111] rounded border border-white/10">2.1s / Frame Local</span>
                  <span className="px-2.5 sm:px-3 py-1 bg-[#111] rounded border border-white/10">$0 · No AI Video</span>
                </div>
              </div>
            </div>
          </motion.div>

          {/* ================= SPOT 11 (NEWEST): EINSTEIN LAB EP. 02 — BEGINNER CODE-VIDEO GUIDE ================= */}
          <motion.div
            id="einstein-lab-ep02-en"
            initial={{ opacity: 0, y: 40 }}
            whileInView={{ opacity: 1, y: 0 }}
            viewport={{ once: true }}
            transition={{ duration: 0.7 }}
            className="bg-[#0A0A0A] border border-[#00E5CC]/40 rounded-2xl sm:rounded-3xl p-4 sm:p-6 md:p-10 shadow-2xl relative overflow-hidden"
          >
            <div className="flex flex-col lg:flex-row gap-6 sm:gap-10 items-start">

              {/* Vertical 9:16 On-Site HTML5 Player */}
              <div className="w-full lg:w-5/12 flex justify-center lg:sticky lg:top-24" onPointerDown={pauseForVideo}>
                <div className="relative w-full max-w-[320px] sm:max-w-[350px] rounded-2xl sm:rounded-3xl overflow-hidden border border-[#00E5CC]/50 bg-black shadow-[0_0_55px_rgba(0,229,204,0.20)]">
                  <div className="relative aspect-[9/16] w-full bg-[#050505]">
                    <StudioLocalPlayer
                      src="/einstein_lab_ep02_en.mp4"
                      poster="/images/studio/einstein_lab_ep02_en_poster.jpg"
                      title="Make 4K Videos With Code — 3 Simple Steps (EN)"
                    />
                  </div>
                  <div className="px-3 sm:px-4 py-2 sm:py-2.5 bg-[#050505] border-t border-white/10 flex items-center justify-between text-[10px] sm:text-xs font-mono text-white/55">
                    <span className="flex items-center gap-1.5 text-[#00E5CC]">
                      <Smartphone size={13} /> 9:16 // ENGLISH · BILL
                    </span>
                    <span>65.2S // -14.3 LUFS</span>
                  </div>
                </div>
              </div>

              {/* Copy + Free PDFs + Skills Drawer */}
              <div className="w-full lg:w-7/12 space-y-4 sm:space-y-5">
                <div>
                  <div className="flex flex-wrap items-center gap-2 mb-1.5">
                    <span className="px-2 py-0.5 rounded bg-[#00E5CC]/15 border border-[#00E5CC]/40 text-[#00E5CC] text-[10px] font-mono font-bold uppercase tracking-wider">
                      New · Beginner Guide
                    </span>
                    <span className="text-[10px] sm:text-xs font-mono uppercase tracking-widest text-[#FFB400] font-bold">
                      Vertical Spot 11 // EinsteinLab Ep. 02
                    </span>
                  </div>
                  <h3 className="text-xl sm:text-2xl md:text-3xl font-bold uppercase tracking-tight text-white">
                    &ldquo;Make 4K Videos With Code — 3 Simple Steps&rdquo;
                  </h3>
                  <p className="mt-2 text-xs sm:text-sm text-white/65 leading-relaxed">
                    Zero AI video credits. Pairs real <strong className="text-white">StatLocked Pilot 01</strong> before/after bug crops (door clipping &amp; YouTube 58px&rarr;132px safe zone), a live <strong className="text-white">Claude Plugins &rarr; Card Flow</strong> breakdown, an unboxed full-bleed <strong className="text-white">10ms voice oscilloscope</strong>, and our <strong className="text-white">House Audio Engine v3</strong> master.
                  </p>
                </div>

                {/* 4-Stage Engineering Breakdown (Exact Spot 09 Layout!) */}
                <div className="grid grid-cols-1 gap-3 text-xs sm:text-sm text-white/75">
                  <div className="p-3.5 sm:p-4 rounded-xl bg-white/5 border border-[#00E5CC]/25 space-y-1.5">
                    <h4 className="font-mono text-xs font-bold text-[#00E5CC] uppercase tracking-wider flex items-center gap-2">
                      <Layers size={14} /> Stage 01 · Zoomed Before/After Bug Proof (Pip Pilot 01)
                    </h4>
                    <p className="leading-relaxed">
                      Side-by-side zoomed crops from our real <strong className="text-white">StatLocked Pilot 01</strong> render show a guard&apos;s sleeve clipping through a closed door (<code className="text-white/90">door &ge; 50%</code> fix) and YouTube&apos;s play bar crowding A/B buttons (<code className="text-white/90">58px &rarr; 132px</code> safe zone).
                    </p>
                  </div>

                  <div className="p-3.5 sm:p-4 rounded-xl bg-white/5 border border-[#38BDF8]/25 space-y-1.5">
                    <h4 className="font-mono text-xs font-bold text-[#38BDF8] uppercase tracking-wider flex items-center gap-2">
                      <Cpu size={14} /> Stage 02 · Claude Plugins &rarr; Card Flow &amp; Clean Voice
                    </h4>
                    <p className="leading-relaxed">
                      Shows beginners how <strong className="text-white">Playwright</strong>, <strong className="text-white">Context7</strong>, and <strong className="text-white">TS + FFmpeg QA</strong> plug straight into the <code className="text-white/90">Card &rarr; Plugins &rarr; Stills &rarr; 4K</code> loop alongside a clean uncut voice timeline.
                    </p>
                  </div>

                  <div className="p-3.5 sm:p-4 rounded-xl bg-white/5 border border-[#10B981]/25 space-y-1.5">
                    <h4 className="font-mono text-xs font-bold text-[#10B981] uppercase tracking-wider flex items-center gap-2">
                      <Film size={14} /> Stage 03 · 3-Step Tonight Starter Roadmap
                    </h4>
                    <p className="leading-relaxed">
                      Install Remotion with Claude Code (<code className="text-white/90">FREE</code>), pin cuts to a clean raw voice file (<code className="text-white/90">1 FILE</code>), and verify zoomed stills first (<code className="text-white/90">5 SEC</code> saves 6 hours of bad video) with word-locked step highlights.
                    </p>
                  </div>

                  <div className="p-3.5 sm:p-4 rounded-xl bg-white/5 border border-[#FFB400]/25 space-y-1.5">
                    <h4 className="font-mono text-xs font-bold text-[#FFB400] uppercase tracking-wider flex items-center gap-2">
                      <Volume2 size={14} /> Stage 04 · Full-Bleed Oscilloscope &amp; House Audio v3
                    </h4>
                    <p className="leading-relaxed">
                      Unboxed edge-to-edge <code className="text-white/90">10ms</code> voice oscilloscope, animated YouTube sonar play badge, Ep01-matched Einstein pose continuity (zero fake loupe pop-in), and <code className="text-white/90">-14.3 LUFS</code> broadcast mastering with zero synthetic ticks.
                    </p>
                  </div>
                </div>

                {/* Unified Studio Signature Actions (Exact Spot 09 Order!) */}
                <StudioActionBar
                  commissionLabel="Commission Similar Pipeline"
                  youtubeUrl="https://youtube.com/shorts/Elc04c9WG58"
                  downloadHref="/einstein_lab_ep02_en.mp4"
                  downloadName="Einstein_Lab_Ep02_DualStyle_EN_1080p.mp4"
                  extra={
                    <button
                      type="button"
                      onClick={() => setShowEp02Resources((prev) => !prev)}
                      className="inline-flex items-center gap-2 px-3.5 py-2 rounded-lg bg-white/8 border border-white/25 text-white font-mono text-xs font-bold uppercase tracking-wider hover:border-[#00E5CC]/60 hover:text-[#00E5CC] transition-all"
                    >
                      <Terminal size={13} />
                      {showEp02Resources ? "Hide Pipeline Skill" : "Load Pipeline Skill"}
                      {showEp02Resources ? <ChevronUp size={13} /> : <ChevronDown size={13} />}
                    </button>
                  }
                />

                {/* Tech Pill Tags Row (Exact Spot 09 Style!) */}
                <div className="flex flex-wrap gap-2 text-[10px] sm:text-xs font-mono text-white/60">
                  <span className="px-2.5 sm:px-3 py-1 bg-[#111] rounded border border-white/10">Remotion 4.0 + Three.js</span>
                  <span className="px-2.5 sm:px-3 py-1 bg-[#111] rounded border border-white/10">Claude Plugins QA</span>
                  <span className="px-2.5 sm:px-3 py-1 bg-[#111] rounded border border-white/10">Unboxed 10ms OSC</span>
                  <span className="px-2.5 sm:px-3 py-1 bg-[#111] rounded border border-white/10">House Audio v3</span>
                  <span className="px-2.5 sm:px-3 py-1 bg-[#111] rounded border border-white/10">-14.3 LUFS Master</span>
                </div>

                {/* Expandable Pipeline Skill, Starter Prompt & Free EN PDF Drawer */}
                <AnimatePresence initial={false}>
                  {showEp02Resources && (
                    <motion.div
                      initial={{ opacity: 0, height: 0 }}
                      animate={{ opacity: 1, height: "auto" }}
                      exit={{ opacity: 0, height: 0 }}
                      transition={{ duration: 0.28 }}
                      className="overflow-hidden"
                    >
                      <div className="mt-3 rounded-2xl bg-[#05080D] border border-[#00E5CC]/30 p-4 sm:p-5 space-y-4">
                        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 pb-3 border-b border-white/10">
                          <div>
                            <div className="flex items-center gap-2 text-[11px] font-mono text-[#00E5CC] font-bold uppercase tracking-wider">
                              <Terminal size={13} /> .agent/skills/einstein-lab-technical-breakdown/SKILL.md
                            </div>
                            <p className="text-[11px] font-mono text-white/50 mt-0.5">
                              Claude Code &middot; Remotion 4.0 &middot; Three.js GLSL &middot; House Audio Engine v3
                            </p>
                          </div>
                          <div className="flex flex-wrap items-center gap-2">
                            <button
                              type="button"
                              onClick={handleCopyStarterPrompt}
                              className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg bg-[#FFB400] text-black font-mono text-[11px] font-bold uppercase tracking-wider hover:bg-[#FFB400]/90 transition-all"
                            >
                              {copiedStarterPrompt ? <CheckCircle2 size={13} /> : <Copy size={13} />}
                              {copiedStarterPrompt ? "Copied Prompt" : "Copy Prompt"}
                            </button>
                            <a
                              href="/downloads/Code_Video_Starter_Guide_EN.pdf"
                              download="Code_Video_Starter_Guide_EN.pdf"
                              className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg bg-[#00E5CC]/15 border border-[#00E5CC]/45 text-[#00E5CC] font-mono text-[11px] font-bold uppercase tracking-wider hover:bg-[#00E5CC]/25 transition-all"
                            >
                              <Download size={13} /> Free PDF Guide
                            </a>
                            <a
                              href="/downloads/einstein-lab-technical-breakdown-SKILL.md"
                              download="einstein-lab-technical-breakdown-SKILL.md"
                              className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg bg-white/5 border border-white/15 text-white/85 font-mono text-[11px] font-medium uppercase tracking-wider hover:text-white hover:border-white/30 transition-all"
                            >
                              <Download size={13} /> Download SKILL.md
                            </a>
                          </div>
                        </div>
                        <pre className="rounded-xl bg-black/80 border border-white/10 p-3.5 text-[11px] font-mono text-[#E2E8F0] leading-relaxed whitespace-pre-wrap">
                          {BEGINNER_STARTER_PROMPT}
                        </pre>
                      </div>
                    </motion.div>
                  )}
                </AnimatePresence>
              </div>
            </div>
          </motion.div>

          {/* ================= SPOT 10 (FEATURED): GOOD BRAINS EVOLUTION BRIDGE — 6 WORLDS IN 15S ================= */}
          <motion.div
            id="evolution-bridge-6worlds"
            initial={{ opacity: 0, y: 40 }}
            whileInView={{ opacity: 1, y: 0 }}
            viewport={{ once: true }}
            transition={{ duration: 0.7 }}
            className="bg-[#0A0A0A] border border-[#FFB400]/35 rounded-2xl sm:rounded-3xl p-4 sm:p-6 md:p-10 shadow-2xl relative overflow-hidden"
          >
            <div className="flex flex-col lg:flex-row-reverse gap-6 sm:gap-10 items-start">

              {/* Vertical 9:16 YouTube Shorts Master Player */}
              <div className="w-full lg:w-5/12 flex justify-center lg:sticky lg:top-24" onPointerDown={pauseForVideo}>
                <div className="relative w-full max-w-[320px] sm:max-w-[350px] rounded-2xl sm:rounded-3xl overflow-hidden border border-[#FFB400]/45 bg-black shadow-[0_0_55px_rgba(255,180,0,0.22)]">
                  <div className="relative aspect-[9/16] w-full bg-[#050505]">
                    <StudioLocalPlayer
                      src="/gb_bridge_evolution_master.mp4"
                      poster="/images/studio/gb_bridge_evolution_poster.jpg"
                      title="From Windmills to the Moon in 15 Seconds | Good Brains"
                    />
                  </div>

                  <div className="px-3 sm:px-4 py-2 sm:py-2.5 bg-[#050505] border-t border-white/10 flex items-center justify-between text-[10px] sm:text-xs font-mono text-white/50">
                    <span className="flex items-center gap-1.5 sm:gap-2 text-[#FFB400]">
                      <Smartphone size={13} /> 9:16 // 4K STUDIO MASTER
                    </span>
                    <span>15.6S // -14.2 LUFS</span>
                  </div>
                </div>
              </div>

              {/* Complete 4-Stage Engineering Breakdown */}
              <div className="w-full lg:w-7/12 space-y-4 sm:space-y-5">
                <div>
                  <div className="flex flex-wrap items-center gap-2 mb-1.5">
                    <span className="px-2 py-0.5 rounded bg-[#FFB400]/15 border border-[#FFB400]/40 text-[#FFB400] text-[10px] font-mono font-bold uppercase tracking-wider">
                      Latest Studio Film
                    </span>
                    <span className="text-[10px] sm:text-xs font-mono uppercase tracking-widest text-[#00E5CC] font-bold">
                      Vertical Spot 10 // Brand Evolution Anthology
                    </span>
                  </div>
                  <h3 className="text-xl sm:text-2xl md:text-3xl font-bold uppercase tracking-tight text-white">
                    &ldquo;From Windmills to the Moon in 15 Seconds&rdquo;
                  </h3>
                  <p className="mt-2 text-xs sm:text-sm text-white/65 leading-relaxed">
                    Six distinct 3D worlds chained in 15.6 seconds — zero AI video generators. Built deterministically across Blender 5.2 Cycles, Three.js GLSL, Remotion, Python, and FFmpeg, anchored by a bespoke Good Brains embossed PBR medallion slam dead-on the 12.20s climax peak.
                  </p>
                </div>

                <div className="grid grid-cols-1 gap-3 text-xs sm:text-sm text-white/75">
                  <div className="p-3.5 sm:p-4 rounded-xl bg-white/5 border border-[#FFB400]/25 space-y-1.5">
                    <h4 className="font-mono text-xs font-bold text-[#FFB400] uppercase tracking-wider flex items-center gap-2">
                      <Layers size={14} /> Worlds 01–02 · Obsidian Windmill &amp; Storm Ocean Blueprint
                    </h4>
                    <p className="leading-relaxed">
                      Opens in high-contrast gold noir before cutting into a full-hull <strong className="text-white">Blender Ocean Modifier</strong> vessel framed across dynamic storm swells, matched on angle and screen scale into the next CAD world.
                    </p>
                  </div>

                  <div className="p-3.5 sm:p-4 rounded-xl bg-white/5 border border-[#00E5CC]/25 space-y-1.5">
                    <h4 className="font-mono text-xs font-bold text-[#00E5CC] uppercase tracking-wider flex items-center gap-2">
                      <Cpu size={14} /> World 03 · Bespoke Lamborghini Revuelto CAD Reveal Vault
                    </h4>
                    <p className="leading-relaxed">
                      Custom curved cyclorama cove with basalt mirror turntable, dual cyan/amber LED halo rings, 36 radial CAD ticks, and true-axis mid-rear V12 disassembly — zero horizon seam across a 46&deg; orbiting sweep.
                    </p>
                  </div>

                  <div className="p-3.5 sm:p-4 rounded-xl bg-white/5 border border-[#38BDF8]/25 space-y-1.5">
                    <h4 className="font-mono text-xs font-bold text-[#38BDF8] uppercase tracking-wider flex items-center gap-2">
                      <Film size={14} /> Worlds 04–05 · Exact-Nozzle F-22, Space Shuttle &amp; Mocap Moonwalk
                    </h4>
                    <p className="leading-relaxed">
                      Probed vertex-exact afterburners on F-22 <code className="text-white/90">Object_107</code> and all three Space Shuttle SSME bells, linked by a <code className="text-white/90">+28&deg;</code> Mach speed-line blur kiss straight into an open-palm <code className="text-white/90">Walk_Loop</code> lunar strobe against photoreal NASA Z2 armor.
                    </p>
                  </div>

                  <div className="p-3.5 sm:p-4 rounded-xl bg-white/5 border border-[#10B981]/25 space-y-1.5">
                    <h4 className="font-mono text-xs font-bold text-[#10B981] uppercase tracking-wider flex items-center gap-2">
                      <Volume2 size={14} /> Finale &amp; Soundstage · GLSL Vortex &amp; -14.2 LUFS Master
                    </h4>
                    <p className="leading-relaxed">
                      Ear-verified CF-18 vertical climb afterburner, exponential pitch-whip synced to the speed lines, authentic Space Shuttle ignition roar, pure dry voiceover, and native <code className="text-white/90">2160&times;3840</code> Remotion 4K rendering with matte-obsidian royal-gold 3D medallion slam.
                    </p>
                  </div>
                </div>

                {/* Unified Studio Signature Actions */}
                <StudioActionBar
                  commissionLabel="Commission Similar 3D Film"
                  youtubeUrl="https://youtube.com/shorts/NgFB_oY5odk"
                  downloadHref="/gb_bridge_evolution_master.mp4"
                  downloadName="GoodBrains_Evolution_Bridge_1080p.mp4"
                />
              </div>
            </div>
          </motion.div>

          {/* ================= SPOT 09 (FEATURED): 4 LIVING WORLDS — FULL TECHNICAL PIPELINE BREAKDOWN ================= */}
          <motion.div
            id="einstein-lab-4worlds"
            initial={{ opacity: 0, y: 40 }}
            whileInView={{ opacity: 1, y: 0 }}
            viewport={{ once: true }}
            transition={{ duration: 0.7 }}
            className="bg-[#0A0A0A] border border-[#00E5CC]/30 rounded-2xl sm:rounded-3xl p-4 sm:p-6 md:p-10 shadow-2xl relative overflow-hidden"
          >
            <div className="flex flex-col lg:flex-row gap-6 sm:gap-10 items-start">

              {/* Vertical 9:16 Video Player */}
              <div className="w-full lg:w-5/12 flex justify-center lg:sticky lg:top-24">
                <div className="relative w-full max-w-[320px] sm:max-w-[350px] rounded-2xl sm:rounded-3xl overflow-hidden border border-[#FFB400]/40 bg-black shadow-[0_0_55px_rgba(0,229,204,0.22)]">
                  <div className="relative aspect-[9/16] w-full bg-[#050505]">
                    <StudioLocalPlayer
                      src="/einstein_lab_4worlds_breakdown.mp4"
                      poster="/images/studio/einstein_lab_4worlds_poster.jpg"
                      title="4 Living Worlds — Full Technical Pipeline Breakdown"
                    />
                  </div>

                  <div className="px-3 sm:px-4 py-2 sm:py-2.5 bg-[#050505] border-t border-white/10 flex items-center justify-between text-[10px] sm:text-xs font-mono text-white/50">
                    <span className="flex items-center gap-1.5 sm:gap-2 text-[#FFB400]">
                      <Smartphone size={13} /> 9:16 // BLENDER + REMOTION
                    </span>
                    <span>57.6S // -14.7 LUFS</span>
                  </div>
                </div>
              </div>

              {/* Complete 4-Stage Pipeline Architecture Breakdown */}
              <div className="w-full lg:w-7/12 space-y-4 sm:space-y-5">
                <div>
                  <div className="flex flex-wrap items-center gap-2 mb-1.5">
                    <span className="px-2 py-0.5 rounded bg-[#FFB400]/15 border border-[#FFB400]/40 text-[#FFB400] text-[10px] font-mono font-bold uppercase tracking-wider">
                      Latest Pipeline Breakdown
                    </span>
                    <span className="text-[10px] sm:text-xs font-mono uppercase tracking-widest text-[#00E5CC] font-bold">
                      Vertical Spot 09 // Complete Blender-to-Remotion Architecture
                    </span>
                  </div>
                  <h3 className="text-xl sm:text-2xl md:text-3xl font-bold uppercase tracking-tight text-white">
                    “20× AI Video Melts → 4 Living Worlds in $0 Python”
                  </h3>
                  <p className="mt-2 text-xs sm:text-sm text-white/65 leading-relaxed">
                    Full architectural breakdown of how our 4-product candlelit magazine &amp; watch commercial was built deterministically in code—with zero generative video distortion or API credits.
                  </p>
                </div>

                <div className="grid grid-cols-1 gap-3 text-xs sm:text-sm text-white/75">
                  <div className="p-3.5 sm:p-4 rounded-xl bg-white/5 border border-[#00E5CC]/25 space-y-1.5">
                    <h4 className="font-mono text-xs font-bold text-[#00E5CC] uppercase tracking-wider flex items-center gap-2">
                      <Layers size={14} /> Stage 01 · Mathematical Page Curl &amp; PCHIP Spline
                    </h4>
                    <p className="leading-relaxed">
                      Driven by procedural Bezier curl deformation (<code className="text-white/90">curl_page(u, bend=0.42)</code>) and Fritsch-Carlson monotone <code className="text-white/90">PCHIP</code> camera curves locking focal length interpolation (<code className="text-white/90">56mm → 66mm</code>, <code className="text-white/90">f/3.0</code> DoF) with <strong className="text-white">0.00px overshoot</strong>.
                    </p>
                  </div>

                  <div className="p-3.5 sm:p-4 rounded-xl bg-white/5 border border-[#38BDF8]/25 space-y-1.5">
                    <h4 className="font-mono text-xs font-bold text-[#38BDF8] uppercase tracking-wider flex items-center gap-2">
                      <Cpu size={14} /> Stage 02 · Cycles IOR 1.77 Sapphire &amp; 10ms Audio Gears
                    </h4>
                    <p className="leading-relaxed">
                      CAD X-Ray wireframe opens via single-pass laser curtain onto true Cycles PBR copper Qi inductive coils and <code className="text-white/90">IOR = 1.77</code> sapphire optics, while escapement gears spin proportionally to <code className="text-white/90">10ms</code> SciPy bandpass RMS transients before snapping closed into CAD blueprint for Stage 03.
                    </p>
                  </div>

                  <div className="p-3.5 sm:p-4 rounded-xl bg-white/5 border border-[#10B981]/25 space-y-1.5">
                    <h4 className="font-mono text-xs font-bold text-[#10B981] uppercase tracking-wider flex items-center gap-2">
                      <Film size={14} /> Stage 03 · 460-Frame 3D Camera Rack &amp; Live 4-Portal Spread
                    </h4>
                    <p className="leading-relaxed">
                      A real Blender 5.2 <code className="text-white/90">EEVEE</code> motion-control cinema rig rides a continuous emerald PCHIP rail past 4 live product portals—<strong className="text-white">Streetwear Hoodie, Amber Oud, Titanium Watch, and 9-Bar Espresso</strong>—landing seamlessly on the open candlelit magazine spread synced word-for-word to voice cues.
                    </p>
                  </div>

                  <div className="p-3.5 sm:p-4 rounded-xl bg-white/5 border border-[#FFB400]/25 space-y-1.5">
                    <h4 className="font-mono text-xs font-bold text-[#FFB400] uppercase tracking-wider flex items-center gap-2">
                      <Volume2 size={14} /> Stage 04 · WebGL Relit Clay Performer &amp; -14.7 LUFS Soundstage
                    </h4>
                    <p className="leading-relaxed">
                      5 expressive clay Einstein poses run custom Three.js GLSL silhouette Fresnel rim shaders with eye-band blink UV masking, <code className="text-white/90">30fps</code> syllable-synced 3-state mouth visemes, an <code className="text-white/90">IOR 1.77</code> optical darkroom cauldron shader, tactile camera-whip foley, and <code className="text-white/90">-14.7 LUFS / -1.3 dBTP</code> look-ahead ducking.
                    </p>
                  </div>
                </div>

                {/* Unified Studio Signature Actions + Pipeline Skill Extra */}
                <StudioActionBar
                  commissionLabel="Commission Similar Pipeline"
                  youtubeUrl="https://youtube.com/shorts/c6iikkPvouE"
                  downloadHref="/einstein_lab_4worlds_breakdown.mp4"
                  downloadName="Einstein_Lab_Breakdown_4Worlds_1080p.mp4"
                  extra={
                    <button
                      type="button"
                      onClick={() => setShow4WorldsSkill((prev) => !prev)}
                      className="inline-flex items-center gap-2 px-3.5 py-2 rounded-lg bg-white/8 border border-white/25 text-white font-mono text-xs font-bold uppercase tracking-wider hover:border-[#00E5CC]/60 hover:text-[#00E5CC] transition-all"
                    >
                      <Terminal size={13} />
                      {show4WorldsSkill ? "Hide Pipeline Skill" : "Load Pipeline Skill"}
                      {show4WorldsSkill ? <ChevronUp size={13} /> : <ChevronDown size={13} />}
                    </button>
                  }
                />

                {/* Expandable 4-Living-Worlds Agent Skill Package */}
                <AnimatePresence initial={false}>
                  {show4WorldsSkill && (
                    <motion.div
                      initial={{ opacity: 0, height: 0 }}
                      animate={{ opacity: 1, height: "auto" }}
                      exit={{ opacity: 0, height: 0 }}
                      transition={{ duration: 0.28 }}
                      className="overflow-hidden"
                    >
                      <div className="mt-3 rounded-2xl bg-[#05080D] border border-[#00E5CC]/30 p-4 sm:p-5 space-y-4">
                        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 pb-3 border-b border-white/10">
                          <div>
                            <div className="flex items-center gap-2 text-[11px] font-mono text-[#00E5CC] font-bold uppercase tracking-wider">
                              <Terminal size={13} /> {FOUR_WORLDS_SKILL_META.targetPath}
                            </div>
                            <p className="text-[11px] font-mono text-white/50 mt-0.5">
                              {FOUR_WORLDS_SKILL_META.compatibility}
                            </p>
                          </div>
                          <div className="flex flex-wrap items-center gap-2">
                            <button
                              type="button"
                              onClick={handleCopy4WorldsSkill}
                              className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg bg-[#FFB400] text-black font-mono text-[11px] font-bold uppercase tracking-wider hover:bg-[#FFB400]/90 transition-all"
                            >
                              {copied4WorldsSkill ? <CheckCircle2 size={13} /> : <Copy size={13} />}
                              {copied4WorldsSkill ? "Copied SKILL.md" : "Copy SKILL.md"}
                            </button>
                            <a
                              href="/four-living-worlds-pipeline-SKILL.md"
                              download={FOUR_WORLDS_SKILL_META.fileName}
                              className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg bg-white/5 border border-white/15 text-white/85 font-mono text-[11px] font-medium uppercase tracking-wider hover:text-white hover:border-white/30 transition-all"
                            >
                              <Download size={13} /> Download SKILL.md
                            </a>
                          </div>
                        </div>

                        <div className="grid grid-cols-1 md:grid-cols-3 gap-2.5">
                          {FOUR_WORLDS_SKILL_STEPS.map((item) => (
                            <div
                              key={item.step}
                              className="rounded-xl bg-white/[0.03] border border-white/10 p-3 space-y-1.5"
                            >
                              <div className="text-[10px] font-mono text-[#FFB400] font-bold uppercase tracking-widest">
                                Step {item.step} // {item.title}
                              </div>
                              <p className="text-xs text-white/65 leading-relaxed">{item.body}</p>
                              <code className="block text-[10px] font-mono text-[#00E5CC] bg-black/60 border border-white/10 rounded px-2 py-1 overflow-x-auto whitespace-nowrap">
                                {item.snippet}
                              </code>
                            </div>
                          ))}
                        </div>

                        <pre className="max-h-72 overflow-auto rounded-xl bg-black/80 border border-white/10 p-3.5 text-[11px] font-mono text-white/80 leading-relaxed whitespace-pre-wrap">
                          {FOUR_WORLDS_SKILL_MARKDOWN_RAW}
                        </pre>
                      </div>
                    </motion.div>
                  )}
                </AnimatePresence>

                <div className="pt-1 sm:pt-2 flex flex-wrap gap-1.5 sm:gap-2 text-[10px] sm:text-xs font-mono text-white/50">
                  <span className="px-2.5 sm:px-3 py-1 bg-[#111] rounded border border-white/10">Blender 5.2 BPY + EEVEE</span>
                  <span className="px-2.5 sm:px-3 py-1 bg-[#111] rounded border border-white/10">Remotion 4.0 + Three.js</span>
                  <span className="px-2.5 sm:px-3 py-1 bg-[#111] rounded border border-white/10">PCHIP Zero-Overshoot</span>
                  <span className="px-2.5 sm:px-3 py-1 bg-[#111] rounded border border-white/10">SciPy 10ms DSP</span>
                  <span className="px-2.5 sm:px-3 py-1 bg-[#111] rounded border border-white/10">-14.7 LUFS Master</span>
                </div>
              </div>

            </div>
          </motion.div>

          {/* ================= SPOT 08: 5 FREE AI PLUGINS (4K 3D + CLAY VISEME EDITION) ================= */}
          <motion.div 
            id="ai-plugins-5"
            initial={{ opacity: 0, y: 40 }}
            whileInView={{ opacity: 1, y: 0 }}
            viewport={{ once: true }}
            transition={{ duration: 0.7 }}
            className="bg-[#0A0A0A] border border-white/10 rounded-2xl sm:rounded-3xl p-4 sm:p-6 md:p-10 shadow-2xl relative overflow-hidden"
          >
            <div className="flex flex-col lg:flex-row-reverse gap-6 sm:gap-10 items-center">
              
              {/* Vertical Mobile Player Container */}
              <div className="w-full lg:w-5/12 flex justify-center">
                <div className="relative w-full max-w-[320px] sm:max-w-[340px] rounded-2xl sm:rounded-3xl overflow-hidden border border-[#00E5CC]/35 bg-black shadow-[0_0_50px_rgba(0,229,204,0.25)]">
                  <div className="relative aspect-[9/16] w-full bg-[#050505]">
                    <StudioLocalPlayer
                      src="/waveb_plugins_en_4k.mp4"
                      poster="/images/studio/waveb_plugins_en_poster.jpg"
                      title="5 Free AI Plugins — 4K 3D + Clay Viseme Edition"
                    />
                  </div>
                  
                  <div className="px-3 sm:px-4 py-2 sm:py-2.5 bg-[#050505] border-t border-white/10 flex items-center justify-between text-[10px] sm:text-xs font-mono text-white/50">
                    <span className="flex items-center gap-1.5 sm:gap-2 text-[#00E5CC]">
                      <Smartphone size={13} /> 9:16 4K 3D ENGINE
                    </span>
                    <span>58.4S // 5 PLUGINS // 30 FPS</span>
                  </div>
                </div>
              </div>

              {/* Technical Engineering Breakdown */}
              <div className="w-full lg:w-7/12 space-y-4 sm:space-y-6">
                <div>
                  <span className="text-[10px] sm:text-xs font-mono uppercase tracking-widest text-[#00E5CC] font-bold block mb-1">
                    Vertical Spot 08 // Programmatic 3D Dev-Tools &amp; Viseme Acting
                  </span>
                  <h3 className="text-xl sm:text-2xl md:text-3xl font-bold uppercase tracking-tight text-white">
                    "Your AI Is Still Blind?! — 5 Free Plugins With Eyes & Hands"
                  </h3>
                </div>

                <div className="space-y-3 sm:space-y-4 text-xs sm:text-sm text-white/70">
                  <div className="p-3.5 sm:p-4 rounded-xl bg-white/5 border border-white/10 space-y-1">
                    <h4 className="font-mono text-xs font-bold text-white uppercase tracking-wider flex items-center gap-2">
                      <Cpu size={14} className="text-[#00E5CC]" /> Practical Claude Code & MCP Engineering Breakdown
                    </h4>
                    <p className="leading-relaxed">
                      Demonstrates 5 free plugins that upgrade AI coding workflows from blind guessing to verified execution: Agent Browser (live Playwright inspection), Claude Security (681 CVEs &amp; 80+ skills), Figma MCP (1:1 design tokens), Context7 MCP (real-time docs), and CLI-Anything (Blender/GIMP desktop automation).
                    </p>
                  </div>

                  <div className="p-3.5 sm:p-4 rounded-xl bg-white/5 border border-white/10 space-y-1">
                    <h4 className="font-mono text-xs font-bold text-white uppercase tracking-wider flex items-center gap-2">
                      <Sliders size={14} className="text-[#FFB400]" /> Pure-Code Motion & DSP Stack (Remotion, Three.js & GLSL)
                    </h4>
                    <p className="leading-relaxed">
                      Features Spider-Verse 3D Portal Pop-Out Einstein with RMS-locked 3-state mouth visemes &amp; eyelid blinks, 20–120 Hz kick-synced FaaFlow GLSL silk veins, flying 3D perspective camera cards, white-catch karaoke typography, and `-14.9 LUFS` ducked studio mastering rendered in true 4K (`2160×3840`).
                    </p>
                  </div>
                </div>

                {/* Unified Studio Signature Actions */}
                <StudioActionBar
                  commissionLabel="Commission Similar"
                  youtubeUrl="https://youtube.com/shorts/Wz2ZrGJ5AUg"
                  downloadHref="/waveb_plugins_en_4k.mp4"
                  downloadName="waveb_plugins_en_4k.mp4"
                  downloadLabel="Download 4K Master"
                />

                <div className="pt-1 sm:pt-2 flex flex-wrap gap-1.5 sm:gap-2 text-[10px] sm:text-xs font-mono text-white/50">
                  <span className="px-2.5 sm:px-3 py-1 bg-[#111] rounded border border-white/10">True 4K 2160×3840</span>
                  <span className="px-2.5 sm:px-3 py-1 bg-[#111] rounded border border-white/10">Remotion + Three.js</span>
                  <span className="px-2.5 sm:px-3 py-1 bg-[#111] rounded border border-white/10">GLSL Kick-Sync</span>
                  <span className="px-2.5 sm:px-3 py-1 bg-[#111] rounded border border-white/10">Phoneme Lip-Sync</span>
                  <span className="px-2.5 sm:px-3 py-1 bg-[#111] rounded border border-white/10">Zero AI Video</span>
                </div>
              </div>

            </div>
          </motion.div>

          {/* ================= SPOT 07: EPISODE 5 — OUT OF SCOPE (4K INVESTIGATIVE TEASER) ================= */}
          <motion.div 
            initial={{ opacity: 0, y: 40 }}
            whileInView={{ opacity: 1, y: 0 }}
            viewport={{ once: true }}
            transition={{ duration: 0.7 }}
            className="bg-[#0A0A0A] border border-white/10 rounded-2xl sm:rounded-3xl p-4 sm:p-6 md:p-10 shadow-2xl relative overflow-hidden"
          >
            <div className="flex flex-col lg:flex-row gap-6 sm:gap-10 items-center">
              
              {/* Vertical Mobile Player Container */}
              <div className="w-full lg:w-5/12 flex justify-center">
                <div className="relative w-full max-w-[320px] sm:max-w-[340px] rounded-2xl sm:rounded-3xl overflow-hidden border border-amber-500/30 bg-black shadow-[0_0_50px_rgba(245,158,11,0.25)]">
                  <div className="relative aspect-[9/16] w-full bg-[#050505]">
                    <StudioLocalPlayer
                      src="/ep5_teaser_en_master.mp4"
                      poster="/images/studio/ep5_teaser_en_poster.jpg"
                      title="Episode 5 — Out of Scope (4K Investigative Teaser)"
                    />
                  </div>
                  
                  <div className="px-3 sm:px-4 py-2 sm:py-2.5 bg-[#050505] border-t border-white/10 flex items-center justify-between text-[10px] sm:text-xs font-mono text-white/50">
                    <span className="flex items-center gap-1.5 sm:gap-2 text-[#F59E0B]">
                      <Smartphone size={13} /> 9:16 4K CINEMA MASTER
                    </span>
                    <span>35.0S // 3D + BLENDER // 30 FPS</span>
                  </div>
                </div>
              </div>

              {/* Documentary Engineering Breakdown */}
              <div className="w-full lg:w-7/12 space-y-4 sm:space-y-6">
                <div>
                  <span className="text-[10px] sm:text-xs font-mono uppercase tracking-widest text-[#F59E0B] font-bold block mb-1">
                    Vertical Spot 07 // 4K Programmatic 3D Investigative Documentary
                  </span>
                  <h3 className="text-xl sm:text-2xl md:text-3xl font-bold uppercase tracking-tight text-white">
                    "Out of Scope (Ep. 05) — Autonomous AI Investigative Teaser"
                  </h3>
                </div>

                <div className="space-y-3 sm:space-y-4 text-xs sm:text-sm text-white/70">
                  <div className="p-3.5 sm:p-4 rounded-xl bg-white/5 border border-white/10 space-y-1">
                    <h4 className="font-mono text-xs font-bold text-white uppercase tracking-wider flex items-center gap-2">
                      <ShieldCheck size={14} className="text-[#F59E0B]" /> Investigative Storytelling & Physical 3D Metaphors
                    </h4>
                    <p className="leading-relaxed">
                      Visualizes documented 2026 autonomous AI incidents — from a 5-plane 3D Canberra breach map with conic radar sweeps to a live Three.js combat arena portraying Specification Gaming, complete with weighted animated 3D Blender scrolls and hand-contact chip inertia physics.
                    </p>
                  </div>

                  <div className="p-3.5 sm:p-4 rounded-xl bg-white/5 border border-white/10 space-y-1">
                    <h4 className="font-mono text-xs font-bold text-white uppercase tracking-wider flex items-center gap-2">
                      <Sliders size={14} className="text-[#00C2D4]" /> Full-Stack Cinema Engineering (Blender 5.2, Three.js & SciPy DSP)
                    </h4>
                    <p className="leading-relaxed">
                      Built with 3-camera optical emulation (28mm/85mm/Dutch Choker), 2048px soft directional shadows, STFT spectral de-essing, 10ms SciPy RMS bandpass vocal-locked karaoke subtitles, and broadcast-compliant `-14 LUFS` mastering rendered in native 4K.
                    </p>
                  </div>
                </div>

                {/* Unified Studio Signature Actions */}
                <StudioActionBar
                  commissionLabel="Commission Similar"
                  downloadHref="/ep5_teaser_en_master.mp4"
                  downloadName="ep5_teaser_en_master.mp4"
                />

                <div className="pt-1 sm:pt-2 flex flex-wrap gap-1.5 sm:gap-2 text-[10px] sm:text-xs font-mono text-white/50">
                  <span className="px-2.5 sm:px-3 py-1 bg-[#111] rounded border border-white/10">True 4K Vertical</span>
                  <span className="px-2.5 sm:px-3 py-1 bg-[#111] rounded border border-white/10">Blender 5.2 + Three.js</span>
                  <span className="px-2.5 sm:px-3 py-1 bg-[#111] rounded border border-white/10">SciPy Vocal DSP</span>
                  <span className="px-2.5 sm:px-3 py-1 bg-[#111] rounded border border-white/10">3-Camera Grammar</span>
                  <span className="px-2.5 sm:px-3 py-1 bg-[#111] rounded border border-white/10">Harfen W Laken</span>
                </div>
              </div>

            </div>
          </motion.div>

          {/* ================= SPOT 06: 10-STYLE PROCEDURAL 3D WALK ENGINE ================= */}
          <motion.div
            id="video-walk10-styles"
            initial={{ opacity: 0, y: 40 }}
            whileInView={{ opacity: 1, y: 0 }}
            viewport={{ once: true }}
            transition={{ duration: 0.7 }}
            className="bg-[#0A0A0A] border border-white/10 rounded-2xl sm:rounded-3xl p-4 sm:p-6 md:p-10 shadow-2xl relative overflow-hidden"
          >
            <div className="flex flex-col lg:flex-row-reverse gap-6 sm:gap-10 items-center">
              
              {/* Vertical Mobile Player Container */}
              <div className="w-full lg:w-5/12 flex justify-center">
                <div className="relative w-full max-w-[320px] sm:max-w-[340px] rounded-2xl sm:rounded-3xl overflow-hidden border border-cyan-500/30 bg-black shadow-[0_0_50px_rgba(0,194,212,0.25)]">
                  <div className="relative aspect-[9/16] w-full bg-[#050505]">
                    <StudioLocalPlayer
                      src="/walk10_styles_en_master.mp4"
                      poster="/images/studio/walk10_styles_en_poster.jpg"
                      title="10-Style Procedural 3D Walk Engine"
                    />
                  </div>
                  
                  <div className="px-3 sm:px-4 py-2 sm:py-2.5 bg-[#050505] border-t border-white/10 flex items-center justify-between text-[10px] sm:text-xs font-mono text-white/50">
                    <span className="flex items-center gap-1.5 sm:gap-2 text-[#00C2D4]">
                      <Smartphone size={13} /> 9:16 PROCEDURAL 3D
                    </span>
                    <span>12.1S // 10 STYLES // 30 FPS</span>
                  </div>
                </div>
              </div>

              {/* Technical Pipeline Breakdown */}
              <div className="w-full lg:w-7/12 space-y-4 sm:space-y-6">
                <div>
                  <span className="text-[10px] sm:text-xs font-mono uppercase tracking-widest text-[#00C2D4] font-bold block mb-1">
                    Vertical Spot 06 // Procedural 3D Shaders & Real-Time GLSL
                  </span>
                  <h3 className="text-xl sm:text-2xl md:text-3xl font-bold uppercase tracking-tight text-white">
                    "10 Styles. 0 Manual Frames — Pure Code 3D Walk Engine"
                  </h3>
                </div>

                <div className="space-y-3 sm:space-y-4 text-xs sm:text-sm text-white/70">
                  <div className="p-3.5 sm:p-4 rounded-xl bg-white/5 border border-white/10 space-y-1">
                    <h4 className="font-mono text-xs font-bold text-white uppercase tracking-wider flex items-center gap-2">
                      <Cpu size={14} className="text-[#00C2D4]" /> The Programmatic Breakthrough (Zero Keyframing)
                    </h4>
                    <p className="leading-relaxed">
                      Demonstrates a single skinned 3D walk loop dynamically transforming across 10 distinct shader worlds — from Blueprint CAD, Terminal ASCII, and Spider-Verse 2.5D Halftone to Cyberpunk Neon, Pop-Art Comic, Voxel Grid, and Tactile Claymation — all driven deterministically in code with zero manual timeline keyframes.
                    </p>
                  </div>

                  <div className="p-3.5 sm:p-4 rounded-xl bg-white/5 border border-white/10 space-y-1">
                    <h4 className="font-mono text-xs font-bold text-white uppercase tracking-wider flex items-center gap-2">
                      <Sliders size={14} className="text-[#FF6600]" /> Shader & Audio Pipeline (Three.js, GLSL & Remotion)
                    </h4>
                    <p className="leading-relaxed">
                      Combines React Three Fiber real-time GLSL custom materials, one Uber post-processing ShaderPass, variable stop-motion character stepping (8–15fps over a smooth 30fps camera), and beat-locked 120 BPM audio transitions.
                    </p>
                  </div>
                </div>

                {/* Unified Studio Signature Actions */}
                <StudioActionBar
                  commissionLabel="Commission Similar"
                  youtubeUrl="https://youtube.com/shorts/DSky4XCgPy8"
                  downloadHref="/walk10_styles_en_master.mp4"
                  downloadName="walk10_styles_en_master.mp4"
                  extra={
                    <button
                      type="button"
                      onClick={() => setShowWalk10Resources((prev) => !prev)}
                      className="inline-flex items-center gap-2 px-3.5 py-2 rounded-lg bg-white/8 border border-white/25 text-white font-mono text-xs font-bold uppercase tracking-wider hover:border-[#00E5CC]/60 hover:text-[#00E5CC] transition-all"
                    >
                      <Terminal size={13} />
                      {showWalk10Resources ? "Hide Pipeline Skill" : "Load Pipeline Skill"}
                      {showWalk10Resources ? <ChevronUp size={13} /> : <ChevronDown size={13} />}
                    </button>
                  }
                />

                <div className="pt-1 sm:pt-2 flex flex-wrap gap-1.5 sm:gap-2 text-[10px] sm:text-xs font-mono text-white/50">
                  <span className="px-2.5 sm:px-3 py-1 bg-[#111] rounded border border-white/10">Three.js & GLSL</span>
                  <span className="px-2.5 sm:px-3 py-1 bg-[#111] rounded border border-white/10">10 Procedural Shaders</span>
                  <span className="px-2.5 sm:px-3 py-1 bg-[#111] rounded border border-white/10">Remotion Engine</span>
                  <span className="px-2.5 sm:px-3 py-1 bg-[#111] rounded border border-white/10">Zero Manual Keyframes</span>
                  <span className="px-2.5 sm:px-3 py-1 bg-[#111] rounded border border-white/10">Broadcast Audio DSP</span>
                </div>

                {/* Expandable Pipeline Skill & Starter Prompt Drawer (Matches Spot 11 Exact Format) */}
                <AnimatePresence initial={false}>
                  {showWalk10Resources && (
                    <motion.div
                      initial={{ opacity: 0, height: 0 }}
                      animate={{ opacity: 1, height: "auto" }}
                      exit={{ opacity: 0, height: 0 }}
                      transition={{ duration: 0.28 }}
                      className="overflow-hidden"
                    >
                      <div className="mt-3 rounded-2xl bg-[#05080D] border border-[#00E5CC]/30 p-4 sm:p-5 space-y-4">
                        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 pb-3 border-b border-white/10">
                          <div>
                            <div className="flex items-center gap-2 text-[11px] font-mono text-[#00E5CC] font-bold uppercase tracking-wider">
                              <Terminal size={13} /> .agent/skills/walk10-styles-engine/SKILL.md
                            </div>
                            <p className="text-[11px] font-mono text-white/50 mt-0.5">
                              Remotion 4.0 &middot; React Three Fiber &middot; Uber GLSL ShaderPass &middot; 10 Styles in 12s
                            </p>
                          </div>
                          <div className="flex flex-wrap items-center gap-2">
                            <button
                              type="button"
                              onClick={handleCopyWalk10Prompt}
                              className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg bg-[#FFB400] text-black font-mono text-[11px] font-bold uppercase tracking-wider hover:bg-[#FFB400]/90 transition-all"
                            >
                              {copiedWalk10Prompt ? <CheckCircle2 size={13} /> : <Copy size={13} />}
                              {copiedWalk10Prompt ? "Copied Prompt" : "Copy Prompt"}
                            </button>
                            <a
                              href="/downloads/walk10-styles-engine-SKILL.md"
                              download="walk10-styles-engine-SKILL.md"
                              className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg bg-[#00E5CC]/15 border border-[#00E5CC]/45 text-[#00E5CC] font-mono text-[11px] font-bold uppercase tracking-wider hover:bg-[#00E5CC]/25 transition-all"
                            >
                              <Download size={13} /> Download SKILL.md
                            </a>
                          </div>
                        </div>
                        <pre className="rounded-xl bg-black/80 border border-white/10 p-3.5 text-[11px] font-mono text-[#E2E8F0] leading-relaxed whitespace-pre-wrap">
                          {WALK10_STARTER_PROMPT}
                        </pre>
                      </div>
                    </motion.div>
                  )}
                </AnimatePresence>
              </div>

            </div>
          </motion.div>

          {/* ================= SPOT 05: CLAY COMMERCIAL SUITE (3D BROADCAST MASTERPIECE) ================= */}
          <motion.div 
            initial={{ opacity: 0, y: 40 }}
            whileInView={{ opacity: 1, y: 0 }}
            viewport={{ once: true }}
            transition={{ duration: 0.7 }}
            className="bg-[#0A0A0A] border border-white/10 rounded-2xl sm:rounded-3xl p-4 sm:p-6 md:p-10 shadow-2xl relative overflow-hidden"
          >
            <div className="flex flex-col lg:flex-row gap-6 sm:gap-10 items-center">
              
              {/* Vertical Mobile Player Container */}
              <div className="w-full lg:w-5/12 flex justify-center">
                <div className="relative w-full max-w-[320px] sm:max-w-[340px] rounded-2xl sm:rounded-3xl overflow-hidden border border-emerald-500/30 bg-black shadow-[0_0_50px_rgba(16,185,129,0.25)]">
                  <div className="relative aspect-[9/16] w-full bg-[#050505]">
                    <StudioLocalPlayer
                      src="/clay_flagship_33s_masterpiece.mp4"
                      fallbackSrc="/videos/clay_flagship_33s_masterpiece.mp4"
                      poster="/images/studio/clay_flagship_poster.jpg"
                      title="Clay Commercial Suite — 3D Broadcast Masterpiece"
                    />
                  </div>
                  
                  <div className="px-3 sm:px-4 py-2 sm:py-2.5 bg-[#050505] border-t border-white/10 flex items-center justify-between text-[10px] sm:text-xs font-mono text-white/50">
                    <span className="flex items-center gap-1.5 sm:gap-2 text-[#10B981]">
                      <Smartphone size={13} /> 9:16 BROADCAST MASTER
                    </span>
                    <span>34.0S // 7 BEATS // 30 FPS</span>
                  </div>
                </div>
              </div>

              {/* Client Business Breakdown */}
              <div className="w-full lg:w-7/12 space-y-4 sm:space-y-6">
                <div>
                  <span className="text-[10px] sm:text-xs font-mono uppercase tracking-widest text-[#10B981] font-bold block mb-1">
                    Vertical Spot 05 // 3D Claymation & Programmatic Motion Suite
                  </span>
                  <h3 className="text-xl sm:text-2xl md:text-3xl font-bold uppercase tracking-tight text-white">
                    "Clay Commercial Suite — Flagship Broadcast Masterpiece"
                  </h3>
                </div>

                <div className="space-y-3 sm:space-y-4 text-xs sm:text-sm text-white/70">
                  <div className="p-3.5 sm:p-4 rounded-xl bg-white/5 border border-white/10 space-y-1">
                    <h4 className="font-mono text-xs font-bold text-white uppercase tracking-wider flex items-center gap-2">
                      <ShieldCheck size={14} className="text-[#10B981]" /> The Enterprise B2B Hook (Attention Architecture)
                    </h4>
                    <p className="leading-relaxed">
                      Engineered for B2B SaaS lead enrichment platform Clay.com. Translates dense data waterfall ingestion (Apollo, Clearbit, LinkedIn) into tactile 3D porcelain and clay physics, commanding immediate human attention across a complete 7-beat retention arc.
                    </p>
                  </div>

                  <div className="p-3.5 sm:p-4 rounded-xl bg-white/5 border border-white/10 space-y-1">
                    <h4 className="font-mono text-xs font-bold text-white uppercase tracking-wider flex items-center gap-2">
                      <Sliders size={14} className="text-[#EE5D3B]" /> Directorial Craft & Optical Choreography (Three.js & Remotion)
                    </h4>
                    <p className="leading-relaxed">
                      Continuous 3D optical camera flight, stepped claymation stop-motion physics, and frame-accurate kinetic karaoke subtitles tied directly to acoustic voiceover energy envelopes with zero edge clipping.
                    </p>
                  </div>
                </div>

                {/* Unified Studio Signature Actions + Interactive Review Portal Extra */}
                <StudioActionBar
                  commissionLabel="Commission Similar"
                  downloadHref="/clay_flagship_33s_masterpiece.mp4"
                  downloadName="clay_flagship_33s_masterpiece.mp4"
                  extra={
                    <a
                      href="https://www.goodbrains.pro/clay-review/"
                      target="_blank"
                      rel="noopener noreferrer"
                      className="inline-flex items-center gap-2 px-3.5 py-2 rounded-lg bg-white/8 border border-white/25 text-white font-mono text-xs font-bold uppercase tracking-wider hover:border-[#00E5CC]/60 hover:text-[#00E5CC] transition-all"
                    >
                      <Sparkles size={13} /> Interactive Review Portal
                    </a>
                  }
                />

                <div className="pt-1 sm:pt-2 flex flex-wrap gap-1.5 sm:gap-2 text-[10px] sm:text-xs font-mono text-white/50">
                  <span className="px-2.5 sm:px-3 py-1 bg-[#111] rounded border border-white/10">3D Claymation</span>
                  <span className="px-2.5 sm:px-3 py-1 bg-[#111] rounded border border-white/10">Remotion & Three.js</span>
                  <span className="px-2.5 sm:px-3 py-1 bg-[#111] rounded border border-white/10">7-Beat Retention Arc</span>
                  <span className="px-2.5 sm:px-3 py-1 bg-[#111] rounded border border-white/10">Acoustic Karaoke Subtitles</span>
                  <span className="px-2.5 sm:px-3 py-1 bg-[#111] rounded border border-white/10">B2B SaaS Commercial</span>
                </div>
              </div>

            </div>
          </motion.div>

          {/* ================= SPOT 04: BELONG (CULTURAL INTELLIGENCE & NARRATIVE COMMERCIAL) ================= */}
          <motion.div 
            initial={{ opacity: 0, y: 40 }}
            whileInView={{ opacity: 1, y: 0 }}
            viewport={{ once: true }}
            transition={{ duration: 0.7 }}
            className="bg-[#0A0A0A] border border-white/10 rounded-2xl sm:rounded-3xl p-4 sm:p-6 md:p-10 shadow-2xl relative overflow-hidden"
          >
            <div className="flex flex-col lg:flex-row-reverse gap-6 sm:gap-10 items-center">
              
              {/* Vertical Mobile Player Container */}
              <div className="w-full lg:w-5/12 flex justify-center" onPointerDown={pauseForVideo}>
                <div className="relative w-full max-w-[320px] sm:max-w-[340px] rounded-2xl sm:rounded-3xl overflow-hidden border border-white/20 bg-black shadow-[0_0_50px_rgba(255,102,0,0.25)]">
                  <div className="relative aspect-[9/16] w-full bg-[#050505]">
                    <StudioLocalPlayer
                      src="/belong_commercial_master.mp4"
                      poster="/images/studio/belong_poster.jpg"
                      title="Belong — Stop Traveling Like a Tourist | Cultural Intelligence & Narrative Commercial"
                    />
                  </div>
                  
                  <div className="px-3 sm:px-4 py-2 sm:py-2.5 bg-[#050505] border-t border-white/10 flex items-center justify-between text-[10px] sm:text-xs font-mono text-white/50">
                    <span className="flex items-center gap-1.5 sm:gap-2 text-[#FF6600]">
                      <Smartphone size={13} /> 9:16 MOBILE MASTER
                    </span>
                    <span>YOUTUBE SHORTS // 4K 60FPS</span>
                  </div>
                </div>
              </div>

              {/* Client Business Breakdown */}
              <div className="w-full lg:w-7/12 space-y-4 sm:space-y-6">
                <div>
                  <span className="text-[10px] sm:text-xs font-mono uppercase tracking-widest text-[#FF6600] font-bold block mb-1">
                    Vertical Spot 04 // Cultural Intelligence & Dynamic Narrative Commercial
                  </span>
                  <h3 className="text-xl sm:text-2xl md:text-3xl font-bold uppercase tracking-tight text-white">
                    "Belong — Stop Traveling Like a Tourist"
                  </h3>
                </div>

                <div className="space-y-3 sm:space-y-4 text-xs sm:text-sm text-white/70">
                  <div className="p-3.5 sm:p-4 rounded-xl bg-white/5 border border-white/10 space-y-1">
                    <h4 className="font-mono text-xs font-bold text-white uppercase tracking-wider flex items-center gap-2">
                      <ShieldCheck size={14} className="text-[#FF6600]" /> The Psychological Hook (Overcoming Tourist Sensory Overload)
                    </h4>
                    <p className="leading-relaxed">
                      Modern travel media is saturated with generic, superficial reels. We engineered a high-velocity 58-second commercial narrative contrasting chaotic tourist burnout (crowded Shibuya crossings, airport luggage fatigue) with quiet, grounded cultural presence, built specifically to introduce the published book <em>"How to Travel Like You Belong There"</em>.
                    </p>
                  </div>

                  <div className="p-3.5 sm:p-4 rounded-xl bg-white/5 border border-white/10 space-y-1">
                    <h4 className="font-mono text-xs font-bold text-white uppercase tracking-wider flex items-center gap-2">
                      <Sliders size={14} className="text-[#00C2D4]" /> Directorial Craft & Pipeline Science (Multi-Stream Compositing)
                    </h4>
                    <p className="leading-relaxed">
                      Dynamic multi-panel split-screen architecture compositing 4K vertical footage with rounded-corner masks, high-contrast neon-to-amber color grading, and organic acoustic rhythm synchronized by ear across dialogue, music beds, and typography.
                    </p>
                  </div>
                </div>

                {/* Unified Studio Signature Actions */}
                <StudioActionBar
                  commissionLabel="Commission Similar"
                  youtubeUrl="https://youtube.com/shorts/ADtXSEZal-Q"
                  downloadHref="/belong_commercial_master.mp4"
                  downloadName="Belong_Commercial_Master.mp4"
                />

                <div className="pt-1 sm:pt-2 flex flex-wrap gap-1.5 sm:gap-2 text-[10px] sm:text-xs font-mono text-white/50">
                  <span className="px-2.5 sm:px-3 py-1 bg-[#111] rounded border border-white/10">9:16 Vertical Reel</span>
                  <span className="px-2.5 sm:px-3 py-1 bg-[#111] rounded border border-white/10">Dynamic Split-Screen</span>
                  <span className="px-2.5 sm:px-3 py-1 bg-[#111] rounded border border-white/10">DaVinci Color Science</span>
                  <span className="px-2.5 sm:px-3 py-1 bg-[#111] rounded border border-white/10">Acoustic Sync</span>
                  <span className="px-2.5 sm:px-3 py-1 bg-[#111] rounded border border-white/10">Cultural Intelligence</span>
                </div>
              </div>

            </div>
          </motion.div>

          {/* VERTICAL SPOT 03: AKKARI TILING COMMERCIAL & REVENUE ENGINE (9:16 MOBILE MASTER) */}
          <motion.div 
            initial={{ opacity: 0, y: 40 }}
            whileInView={{ opacity: 1, y: 0 }}
            viewport={{ once: true }}
            transition={{ duration: 0.7 }}
            className="bg-[#0A0A0A] border border-white/10 rounded-2xl sm:rounded-3xl p-4 sm:p-6 md:p-10 shadow-2xl relative overflow-hidden"
          >
            <div className="flex flex-col lg:flex-row gap-6 sm:gap-10 items-center">
              
              {/* Vertical Mobile Player Container */}
              <div className="w-full lg:w-5/12 flex justify-center" onPointerDown={pauseForVideo}>
                <div className="relative w-full max-w-[320px] sm:max-w-[340px] rounded-2xl sm:rounded-3xl overflow-hidden border border-white/20 bg-black shadow-[0_0_50px_rgba(0,194,212,0.25)]">
                  <div className="relative aspect-[9/16] w-full bg-[#050505]">
                    <StudioLocalPlayer
                      src="/akkari_master_cinema.mp4"
                      poster="/images/studio/akkari_poster.jpg"
                      title="Akkari Tiling — Transforming Luxury Architectural Surfaces | 4K Commercial Cinema Ad"
                    />
                  </div>
                  
                  <div className="px-3 sm:px-4 py-2 sm:py-2.5 bg-[#050505] border-t border-white/10 flex items-center justify-between text-[10px] sm:text-xs font-mono text-white/50">
                    <span className="flex items-center gap-1.5 sm:gap-2 text-[#00C2D4]">
                      <Smartphone size={13} /> 9:16 MOBILE MASTER
                    </span>
                    <span>YOUTUBE PREMIERE // 10:00 AM AEST</span>
                  </div>
                </div>
              </div>

              {/* Client Business Breakdown */}
              <div className="w-full lg:w-7/12 space-y-4 sm:space-y-6">
                <div>
                  <span className="text-[10px] sm:text-xs font-mono uppercase tracking-widest text-[#00C2D4] font-bold block mb-1">
                    Vertical Spot 03 // B2B Luxury Architecture Commercial
                  </span>
                  <h3 className="text-xl sm:text-2xl md:text-3xl font-bold uppercase tracking-tight text-white">
                    "Precision Meets Prestige — Commercial Surface Architecture"
                  </h3>
                </div>

                <div className="space-y-3 sm:space-y-4 text-xs sm:text-sm text-white/70">
                  <div className="p-3.5 sm:p-4 rounded-xl bg-white/5 border border-white/10 space-y-1">
                    <h4 className="font-mono text-xs font-bold text-white uppercase tracking-wider flex items-center gap-2">
                      <ShieldCheck size={14} className="text-[#00C2D4]" /> The Business Hook (Closing Enterprise Bids)
                    </h4>
                    <p className="leading-relaxed">
                      High-end commercial contractors can't close $250k+ tenders with plain PDF quotes. We delivered a dual-conversion asset: a 9:16 cinema-grade commercial film highlighting sub-millimeter laser craft, coupled with a dynamic interactive client proposal engine where project directors customize tiers and calculate ROI in real time.
                    </p>
                  </div>

                  <div className="p-3.5 sm:p-4 rounded-xl bg-white/5 border border-white/10 space-y-1">
                    <h4 className="font-mono text-xs font-bold text-white uppercase tracking-wider flex items-center gap-2">
                      <Sliders size={14} className="text-[#FF6600]" /> Optical & Pipeline Science (DaVinci Resolve 20)
                    </h4>
                    <p className="leading-relaxed">
                      Macro optical lens physics with DaVinci Resolve 20 surface tracking. Micro-bevel reflection passes simulate true porcelain glaze physics, and Fairlight 32-bit acoustic mastering highlights diamond wet-saw precision without harsh metallic clatter.
                    </p>
                  </div>
                </div>

                {/* Unified Studio Signature Actions + Interactive Portal & PDF Proposal Extras */}
                <StudioActionBar
                  commissionLabel="Commission Similar"
                  youtubeUrl="https://youtube.com/shorts/r2Sj6q4Mq_s"
                  downloadHref="/akkari_master_cinema.mp4"
                  downloadName="Akkari_Master_Cinema.mp4"
                  extra={
                    <>
                      <a
                        href="https://www.goodbrains.pro/akkari/"
                        target="_blank"
                        rel="noopener noreferrer"
                        className="inline-flex items-center gap-2 px-3.5 py-2 rounded-lg bg-white/8 border border-white/25 text-white font-mono text-xs font-bold uppercase tracking-wider hover:border-[#00E5CC]/60 hover:text-[#00E5CC] transition-all"
                      >
                        <Sparkles size={13} /> Interactive Portal
                      </a>
                      <a
                        href="https://www.goodbrains.pro/wp-content/uploads/2026/11/Akkari_Tiling_Proposal_EN.pdf"
                        target="_blank"
                        rel="noopener noreferrer"
                        className="inline-flex items-center gap-2 px-3.5 py-2 rounded-lg bg-white/5 border border-white/15 text-white/75 font-mono text-xs font-medium uppercase tracking-wider hover:text-white hover:border-white/35 transition-all"
                      >
                        <ExternalLink size={13} /> Proposal PDF
                      </a>
                    </>
                  }
                />

                <div className="pt-1 sm:pt-2 flex flex-wrap gap-1.5 sm:gap-2 text-[10px] sm:text-xs font-mono text-white/50">
                  <span className="px-2.5 sm:px-3 py-1 bg-[#111] rounded border border-white/10">9:16 Vertical Reel</span>
                  <span className="px-2.5 sm:px-3 py-1 bg-[#111] rounded border border-white/10">B2B Tender Engine</span>
                  <span className="px-2.5 sm:px-3 py-1 bg-[#111] rounded border border-white/10">DaVinci 20 Color</span>
                  <span className="px-2.5 sm:px-3 py-1 bg-[#111] rounded border border-white/10">Interactive ROI Matrix</span>
                </div>
              </div>

            </div>
          </motion.div>

          {/* VERTICAL SPOT 02: GENERATIVE CHARACTER CONSISTENCY */}
          <motion.div 
            initial={{ opacity: 0, y: 40 }}
            whileInView={{ opacity: 1, y: 0 }}
            viewport={{ once: true }}
            transition={{ duration: 0.7 }}
            className="bg-[#0A0A0A] border border-white/10 rounded-2xl sm:rounded-3xl p-4 sm:p-6 md:p-10 shadow-2xl relative overflow-hidden"
          >
            <div className="flex flex-col lg:flex-row-reverse gap-6 sm:gap-10 items-center">
              
              {/* Vertical Mobile Player Container */}
              <div className="w-full lg:w-5/12 flex justify-center" onPointerDown={pauseForVideo}>
                <div className="relative w-full max-w-[320px] sm:max-w-[340px] rounded-2xl sm:rounded-3xl overflow-hidden border border-white/20 bg-black shadow-[0_0_50px_rgba(255,184,0,0.25)]">
                  <div className="relative aspect-[9/16] w-full bg-[#050505]">
                    <StudioLocalPlayer
                      src="/char_consistency_master.mp4"
                      poster="/images/studio/char_consistency_poster.jpg"
                      title="Character Consistency in AI Video — 4-Pillar Modular Architecture"
                    />
                  </div>
                  
                  <div className="px-3 sm:px-4 py-2 sm:py-2.5 bg-[#050505] border-t border-white/10 flex items-center justify-between text-[10px] sm:text-xs font-mono text-white/50">
                    <span className="flex items-center gap-1.5 sm:gap-2 text-[#FFB800]">
                      <Smartphone size={13} /> 9:16 CODE-RENDERED MASTER
                    </span>
                    <span>REMOTION TS // 1080x1920</span>
                  </div>
                </div>
              </div>

              {/* Client Business Breakdown */}
              <div className="w-full lg:w-7/12 space-y-4 sm:space-y-6">
                <div>
                  <span className="text-[10px] sm:text-xs font-mono uppercase tracking-widest text-[#FFB800] font-bold block mb-1">
                    Vertical Spot 02 // Generative Character Consistency & Systems
                  </span>
                  <h3 className="text-xl sm:text-2xl md:text-3xl font-bold uppercase tracking-tight text-white">
                    "100% Character Consistency Architecture (No Chained Prompts)"
                  </h3>
                </div>

                <div className="space-y-3 sm:space-y-4 text-xs sm:text-sm text-white/70">
                  <div className="p-3.5 sm:p-4 rounded-xl bg-white/5 border border-white/10 space-y-1">
                    <h4 className="font-mono text-xs font-bold text-white uppercase tracking-wider flex items-center gap-2">
                      <ShieldCheck size={14} className="text-[#FFB800]" /> The Business Hook (Why It Converts)
                    </h4>
                    <p className="leading-relaxed">
                      Solves the #1 enterprise blocker in AI commercial filmmaking: character face drift across shots. Eliminates amateur 10-prompt daisy-chaining by proving deterministic identity anchoring across 5 completely different aesthetic styles (Pixar 3D, 35mm film, Anime, Unreal Engine 5).
                    </p>
                  </div>

                  <div className="p-3.5 sm:p-4 rounded-xl bg-white/5 border border-white/10 space-y-1">
                    <h4 className="font-mono text-xs font-bold text-white uppercase tracking-wider flex items-center gap-2">
                      <Sliders size={14} className="text-[#00C2D4]" /> Optical & Programmatic Engine (How It Was Engineered)
                    </h4>
                    <p className="leading-relaxed">
                      Programmatically compiled via Remotion (React/TypeScript). Features 120 BPM beat-synced audio visualizer transients, CRT scanline raster simulation, dynamic Ken Burns camera push-in, and snapping HUD facial topology reticles.
                    </p>
                  </div>
                </div>

                {/* Unified Studio Signature Actions */}
                <StudioActionBar
                  commissionLabel="Commission Similar"
                  youtubeUrl="https://youtube.com/shorts/Qu8r5Dmapmo"
                  downloadHref="/char_consistency_master.mp4"
                  downloadName="Character_Consistency_Master.mp4"
                />

                <div className="pt-1 sm:pt-2 flex flex-wrap gap-1.5 sm:gap-2 text-[10px] sm:text-xs font-mono text-white/50">
                  <span className="px-2.5 sm:px-3 py-1 bg-[#111] rounded border border-white/10">Remotion Engine</span>
                  <span className="px-2.5 sm:px-3 py-1 bg-[#111] rounded border border-white/10">3D Facial Topology</span>
                  <span className="px-2.5 sm:px-3 py-1 bg-[#111] rounded border border-white/10">120 BPM Audio Sync</span>
                  <span className="px-2.5 sm:px-3 py-1 bg-[#111] rounded border border-white/10">Multi-Style Latent Lock</span>
                </div>
              </div>

            </div>
          </motion.div>

          {/* VERTICAL SPOT 01: AUTONOMOUS AI WORKFLOWS */}
          <motion.div 
            initial={{ opacity: 0, y: 40 }}
            whileInView={{ opacity: 1, y: 0 }}
            viewport={{ once: true }}
            transition={{ duration: 0.7 }}
            className="bg-[#0A0A0A] border border-white/10 rounded-2xl sm:rounded-3xl p-4 sm:p-6 md:p-10 shadow-2xl relative overflow-hidden"
          >
            <div className="flex flex-col lg:flex-row gap-6 sm:gap-10 items-center">
              
              {/* Vertical Mobile Player Container */}
              <div className="w-full lg:w-5/12 flex justify-center" onPointerDown={pauseForVideo}>
                <div className="relative w-full max-w-[320px] sm:max-w-[340px] rounded-2xl sm:rounded-3xl overflow-hidden border border-white/20 bg-black shadow-[0_0_50px_rgba(0,194,212,0.25)]">
                  <div className="relative aspect-[9/16] w-full bg-[#050505]">
                    <StudioLocalPlayer
                      src="/autonomous_ai_master.mp4"
                      poster="/images/studio/autonomous_ai_poster.jpg"
                      title="Autonomous AI Workflows — The Assistant Era is Dead"
                    />
                  </div>
                  
                  <div className="px-3 sm:px-4 py-2 sm:py-2.5 bg-[#050505] border-t border-white/10 flex items-center justify-between text-[10px] sm:text-xs font-mono text-white/50">
                    <span className="flex items-center gap-1.5 sm:gap-2 text-[#00C2D4]">
                      <Smartphone size={13} /> 9:16 MOBILE MASTER
                    </span>
                    <span>1080x1920 60FPS</span>
                  </div>
                </div>
              </div>

              {/* Client Business Breakdown */}
              <div className="w-full lg:w-7/12 space-y-4 sm:space-y-6">
                <div>
                  <span className="text-[10px] sm:text-xs font-mono uppercase tracking-widest text-[#00C2D4] font-bold block mb-1">
                    Vertical Spot 01 // Agentic Automation & Viral Hook
                  </span>
                  <h3 className="text-xl sm:text-2xl md:text-3xl font-bold uppercase tracking-tight text-white">
                    "The Assistant Era is Dead — Autonomous AI Workflows Are Here"
                  </h3>
                </div>

                <div className="space-y-3 sm:space-y-4 text-xs sm:text-sm text-white/70">
                  <div className="p-3.5 sm:p-4 rounded-xl bg-white/5 border border-white/10 space-y-1">
                    <h4 className="font-mono text-xs font-bold text-white uppercase tracking-wider flex items-center gap-2">
                      <ShieldCheck size={14} className="text-[#00C2D4]" /> The Business Hook (Why It Converts)
                    </h4>
                    <p className="leading-relaxed">
                      Traditional AI tech demos suffer an 80% drop-off in the first 3 seconds. This vertical commercial deploys rapid dynamic camera reframing, high-contrast kinetic titles, and tension-building pacing to command 85%+ completion rates on TikTok, Instagram Reels, and YouTube Shorts.
                    </p>
                  </div>

                  <div className="p-3.5 sm:p-4 rounded-xl bg-white/5 border border-white/10 space-y-1">
                    <h4 className="font-mono text-xs font-bold text-white uppercase tracking-wider flex items-center gap-2">
                      <Sliders size={14} className="text-[#FF6600]" /> Optical & Acoustic Science (How It Was Engineered)
                    </h4>
                    <p className="leading-relaxed">
                      Reframed from anamorphic source footage with intelligent optical re-centering. Dialogue track mastered through Fairlight spectral de-essing and dynamic multiband compression to eliminate mobile phone speaker distortion and harsh sibilance.
                    </p>
                  </div>
                </div>

                {/* Unified Studio Signature Actions */}
                <StudioActionBar
                  commissionLabel="Commission Similar"
                  youtubeUrl="https://youtube.com/shorts/FYcQeFGnW3o"
                  downloadHref="/autonomous_ai_master.mp4"
                  downloadName="Autonomous_AI_Workflows_Master.mp4"
                />

                <div className="pt-1 sm:pt-2 flex flex-wrap gap-1.5 sm:gap-2 text-[10px] sm:text-xs font-mono text-white/50">
                  <span className="px-2.5 sm:px-3 py-1 bg-[#111] rounded border border-white/10">9:16 Social Reframe</span>
                  <span className="px-2.5 sm:px-3 py-1 bg-[#111] rounded border border-white/10">Autonomous Agents</span>
                  <span className="px-2.5 sm:px-3 py-1 bg-[#111] rounded border border-white/10">Mobile Fairlight EQ</span>
                  <span className="px-2.5 sm:px-3 py-1 bg-[#111] rounded border border-white/10">Sub-2s Hook</span>
                </div>
              </div>

            </div>
          </motion.div>

        </section>
      )}

      {/* ================= TAB 2: ADVANCED INTERACTIVE FUSION NODE GRAPH ================= */}
      {activeTab === "fusion" && (
        <section className="max-w-7xl mx-auto px-4 sm:px-6 py-8 sm:py-10 relative z-10">
          
          <div className="text-center max-w-3xl mx-auto mb-8 sm:mb-10">
            <span className="px-3 py-1 bg-[#00C2D4]/10 border border-[#00C2D4]/30 text-[#00C2D4] font-mono text-[10px] sm:text-xs uppercase tracking-widest font-bold rounded">
              DaVinci Resolve 20 // Fusion Engine Architecture
            </span>
            <h2 className="text-2xl sm:text-4xl md:text-5xl font-heading font-bold uppercase tracking-tight mt-3 sm:mt-4 mb-3 sm:mb-4">
              The Optical Node Canvas
            </h2>
            <p className="text-white/60 text-xs sm:text-sm md:text-base max-w-2xl mx-auto">
              Click any node or trigger the autonomous signal simulation. The camera viewport autonomously tracks photon flow all the way to ProRes Master output.
            </p>

            {/* Simulation Trigger Button */}
            <div className="mt-6 flex flex-wrap items-center justify-center gap-4">
              <button
                onClick={runSimulation}
                disabled={isSimulating}
                className="inline-flex items-center gap-2 px-7 py-3.5 rounded-xl bg-gradient-to-r from-[#00C2D4] to-[#FF6600] text-black font-mono font-bold text-xs uppercase tracking-wider shadow-[0_0_35px_rgba(0,194,212,0.55)] hover:brightness-110 active:scale-95 transition-all disabled:opacity-50"
              >
                {isSimulating ? (
                  <>
                    <RotateCw size={14} className="animate-spin" /> Autonomous Signal Tracking: {simProgress}%
                  </>
                ) : (
                  <>
                    <Zap size={14} /> Run Optical Signal Simulation (Autonomous Camera)
                  </>
                )}
              </button>
            </div>
          </div>

          <div className="grid grid-cols-1 lg:grid-cols-12 gap-8 items-start">
            
            {/* The Visual Node Flow Canvas with SVG Bezier Wiring */}
            <div className="lg:col-span-8 bg-[#080808] border border-white/15 rounded-3xl p-6 md:p-8 shadow-2xl relative overflow-hidden">
              
              {/* Header HUD */}
              <div className="flex items-center justify-between pb-4 mb-6 border-b border-white/10">
                <span className="font-mono text-xs font-bold text-white/60 tracking-wider flex items-center gap-2">
                  <Activity size={14} className="text-[#00C2D4]" /> DAVINCI 20 FUSION WORKSPACE // 10-STAGE GRAPH
                </span>
                <span className="text-[11px] font-mono text-[#00C2D4] bg-[#00C2D4]/10 px-2.5 py-1 rounded border border-[#00C2D4]/30">
                  ACTIVE: {activeNode.name}
                </span>
              </div>

              {/* Interactive SVG Wiring Diagram with Horizontal Auto-Scroll */}
              <div ref={canvasScrollRef} className="relative w-full overflow-x-auto pb-4 scroll-smooth">
                <div className="min-w-[1380px] h-[260px] relative bg-[#050505]/95 rounded-2xl border border-white/10 p-4">
                  
                  {/* SVG Bezier Cables with Animated Signal Pulse */}
                  <svg className="absolute inset-0 w-full h-full pointer-events-none z-0">
                    <defs>
                      <linearGradient id="cyanOrangeCable" x1="0%" y1="0%" x2="100%" y2="0%">
                        <stop offset="0%" stopColor="#00C2D4" stopOpacity="0.8" />
                        <stop offset="100%" stopColor="#FF6600" stopOpacity="0.8" />
                      </linearGradient>
                    </defs>

                    {NODE_EDGES.map((edge, idx) => {
                      const fromNode = FUSION_NODES.find(n => n.id === edge.from)!;
                      const toNode = FUSION_NODES.find(n => n.id === edge.to)!;
                      const x1 = fromNode.x + 85;
                      const y1 = fromNode.y + 25;
                      const x2 = toNode.x;
                      const y2 = toNode.y + 25;
                      const midX = (x1 + x2) / 2;
                      const isHot = activeNode.id === fromNode.id || activeNode.id === toNode.id;

                      return (
                        <g key={idx}>
                          {/* Base Cable */}
                          <path
                            d={`M ${x1} ${y1} C ${midX} ${y1}, ${midX} ${y2}, ${x2} ${y2}`}
                            fill="none"
                            stroke={isHot ? "#00C2D4" : "#ffffff"}
                            strokeOpacity={isHot ? 0.9 : 0.15}
                            strokeWidth={isHot ? 2.5 : 1.5}
                          />

                          {/* Animated Running Signal Pulse */}
                          <path
                            d={`M ${x1} ${y1} C ${midX} ${y1}, ${midX} ${y2}, ${x2} ${y2}`}
                            fill="none"
                            stroke={isHot ? "#00C2D4" : "url(#cyanOrangeCable)"}
                            strokeWidth={isHot ? 2.5 : 1.5}
                            strokeDasharray="6 8"
                            className="animate-[dash_1.5s_linear_infinite]"
                          />
                        </g>
                      );
                    })}
                  </svg>

                  {/* Node Blocks in Coordinate Space */}
                  {FUSION_NODES.map((node) => {
                    const isSelected = activeNode.id === node.id;
                    return (
                      <button
                        key={node.id}
                        onClick={() => handleSelectNode(node)}
                        style={{
                          left: `${node.x}px`,
                          top: `${node.y}px`,
                        }}
                        className={`absolute w-[150px] p-2.5 rounded-xl border text-left transition-all z-10 ${
                          isSelected
                            ? "bg-[#00C2D4]/25 border-[#00C2D4] shadow-[0_0_25px_rgba(0,194,212,0.7)] scale-105 ring-2 ring-[#00C2D4]/50"
                            : "bg-[#111]/95 border-white/15 hover:border-white/40 hover:bg-[#161616]"
                        }`}
                      >
                        <div className="flex items-center justify-between mb-1">
                          <span className={`text-[8px] font-mono font-bold uppercase px-1 py-0.2 rounded ${
                            node.category === "optical" ? "bg-[#FF6600]/20 text-[#FF6600]" :
                            node.category === "color" ? "bg-[#00C2D4]/20 text-[#00C2D4]" :
                            node.category === "output" ? "bg-green-500/20 text-green-400" :
                            "bg-white/10 text-white/70"
                          }`}>
                            {node.category}
                          </span>
                          <span className="text-[8px] font-mono text-white/40">{node.ireLevel}</span>
                        </div>
                        <h4 className="font-mono font-bold text-[11px] text-white truncate">
                          {node.name}
                        </h4>
                      </button>
                    );
                  })}

                </div>
              </div>

              {/* Node Graph Blocks Grid (Full List For Quick Selection) */}
              <div className="mt-6 pt-6 border-t border-white/10">
                <span className="text-[11px] font-mono uppercase tracking-widest text-white/50 block mb-3">
                  Quick Node Selector (Click to Jump Camera)
                </span>
                <div className="grid grid-cols-2 sm:grid-cols-5 gap-2">
                  {FUSION_NODES.map((node) => {
                    const isSelected = activeNode.id === node.id;
                    return (
                      <button
                        key={node.id}
                        onClick={() => handleSelectNode(node)}
                        className={`p-2 rounded-lg border text-left text-[11px] font-mono truncate transition-all ${
                          isSelected
                            ? "bg-[#00C2D4] text-black font-bold border-[#00C2D4] shadow-[0_0_15px_rgba(0,194,212,0.4)]"
                            : "bg-white/5 border-white/10 text-white/70 hover:bg-white/10"
                        }`}
                      >
                        {node.id}
                      </button>
                    );
                  })}
                </div>
              </div>

              {/* Signal Flow Legend */}
              <div className="mt-6 pt-4 border-t border-white/10 flex flex-wrap items-center justify-between gap-4 text-[11px] font-mono text-white/40">
                <span>PIPELINE: Diffusion ➔ Log Comp ➔ Luma Key ➔ 35mm Halation ➔ Planar Lock ➔ ProRes 4444</span>
                <span className="text-[#00C2D4]">DAVINCI RESOLVE STUDIO 20 CERTIFIED</span>
              </div>
            </div>

            {/* Right: Active Node Live Telemetry Inspector & Reactive Scope */}
            <div className="lg:col-span-4 space-y-6">
              
              {/* Active Node Details Panel */}
              <div className="bg-[#0D0D0D] border border-[#00C2D4]/30 rounded-3xl p-6 md:p-8 shadow-2xl relative">
                <div className="flex items-center justify-between mb-4">
                  <span className="px-2.5 py-1 rounded bg-[#00C2D4]/10 text-[#00C2D4] font-mono text-[10px] font-bold uppercase tracking-wider">
                    {activeNode.category} ENGINE
                  </span>
                  <span className="font-mono text-xs text-white/50">
                    {activeNode.status}
                  </span>
                </div>

                <h3 className="text-xl font-bold font-mono text-white mb-2">
                  {activeNode.name}
                </h3>

                <div className="space-y-4 text-xs font-sans mt-4">
                  <div className="p-3.5 rounded-xl bg-white/5 border border-white/10 space-y-1">
                    <h5 className="font-mono text-[10px] uppercase font-bold text-[#00C2D4] flex items-center gap-1.5">
                      <Cpu size={12} /> Optical Function
                    </h5>
                    <p className="text-white/80 leading-relaxed">
                      {activeNode.role}
                    </p>
                  </div>

                  <div className="p-3.5 rounded-xl bg-red-500/10 border border-red-500/20 space-y-1">
                    <h5 className="font-mono text-[10px] uppercase font-bold text-red-400 flex items-center gap-1.5">
                      <Eye size={12} /> The Flaw in Raw AI
                    </h5>
                    <p className="text-white/80 leading-relaxed">
                      {activeNode.whyAILacksThis}
                    </p>
                  </div>

                  <div className="p-3.5 rounded-xl bg-green-500/10 border border-green-500/20 space-y-1">
                    <h5 className="font-mono text-[10px] uppercase font-bold text-green-400 flex items-center gap-1.5">
                      <CheckCircle2 size={12} /> High-Ticket Client ROI
                    </h5>
                    <p className="text-white/80 leading-relaxed">
                      {activeNode.clientROI}
                    </p>
                  </div>
                </div>

                <div className="mt-6 pt-4 border-t border-white/10 flex items-center justify-between font-mono text-[11px] text-white/50">
                  <span>GAMUT: REC.709 / P3</span>
                  <span className="text-[#00C2D4]">PASS VERIFIED</span>
                </div>
              </div>

              {/* Reactive Optical Scope Widget */}
              <OpticalScopeInspector node={activeNode} />

            </div>

          </div>

        </section>
      )}

      {/* ================= TAB 3: FAIRLIGHT AUDIO CONSOLE ================= */}
      {activeTab === "fairlight" && (
        <FairlightAudioConsole />
      )}

      {/* ================= TAB 4: COMPETITIVE PRODUCTION ECONOMICS MATRIX ================= */}
      {activeTab === "matrix" && (
        <section className="max-w-5xl mx-auto px-4 sm:px-6 py-8 sm:py-10 relative z-10">
          <div className="text-center max-w-3xl mx-auto mb-8 sm:mb-12">
            <span className="px-3 py-1 bg-[#FF6600]/10 border border-[#FF6600]/30 text-[#FF6600] font-mono text-[10px] sm:text-xs uppercase tracking-widest font-bold rounded">
              Competitive Market Economics
            </span>
            <h2 className="text-2xl sm:text-4xl md:text-5xl font-heading font-bold uppercase tracking-tight mt-3 sm:mt-4 mb-3 sm:mb-4">
              Real-World Commercial ROI
            </h2>
            <p className="text-white/60 text-xs sm:text-sm md:text-base max-w-2xl mx-auto">
              Why high-converting brands choose Good Brains Studio over $35k traditional agencies and $50 amateur AI prompt slop.
            </p>
          </div>

          <div className="bg-[#0A0A0A] border border-white/15 rounded-2xl sm:rounded-3xl overflow-x-auto shadow-2xl -mx-2 sm:mx-0">
            <table className="w-full min-w-[620px] text-left border-collapse text-xs sm:text-sm">
              <thead>
                <tr className="border-b border-white/15 bg-white/5 font-mono text-white/70 uppercase">
                  <th className="p-3.5 sm:p-4 md:p-6">Deliverable / Parameter</th>
                  <th className="p-3.5 sm:p-4 md:p-6 text-white/40">Traditional Agency</th>
                  <th className="p-3.5 sm:p-4 md:p-6 text-white/40">Amateur AI Prompters ($50)</th>
                  <th className="p-3.5 sm:p-4 md:p-6 text-[#00C2D4] bg-[#00C2D4]/5">Good Brains Studio</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-white/10 font-sans">
                <tr>
                  <td className="p-3.5 sm:p-4 md:p-6 font-bold text-white">Investment per Commercial</td>
                  <td className="p-3.5 sm:p-4 md:p-6 text-white/50">$35,000 – $80,000+</td>
                  <td className="p-3.5 sm:p-4 md:p-6 text-white/50">&lt;$50 – $200 (Unusable for ads)</td>
                  <td className="p-3.5 sm:p-4 md:p-6 text-[#00C2D4] font-bold font-mono">
                    $650 – $1,850 <span className="text-[10px] text-white/50 font-normal block sm:inline">(Sprints from $450)</span>
                  </td>
                </tr>
                <tr>
                  <td className="p-3.5 sm:p-4 md:p-6 font-bold text-white">Production Velocity</td>
                  <td className="p-3.5 sm:p-4 md:p-6 text-white/50">6 to 10 Weeks</td>
                  <td className="p-3.5 sm:p-4 md:p-6 text-white/50">24 Hours (Random hallucinations)</td>
                  <td className="p-3.5 sm:p-4 md:p-6 text-[#00C2D4] font-bold font-mono">48 to 72 Hours (Broadcast Master)</td>
                </tr>
                <tr>
                  <td className="p-3.5 sm:p-4 md:p-6 font-bold text-white">Visual Texture & Glass</td>
                  <td className="p-3.5 sm:p-4 md:p-6 text-white/50">ARRI Alexa / Cooke Lenses ($45k)</td>
                  <td className="p-3.5 sm:p-4 md:p-6 text-red-400">Plastic AI Sheen, Flickering Hands</td>
                  <td className="p-3.5 sm:p-4 md:p-6 text-[#00C2D4] font-bold font-mono">Photochemical 35mm Halation</td>
                </tr>
                <tr>
                  <td className="p-3.5 sm:p-4 md:p-6 font-bold text-white">Color Science & Fidelity</td>
                  <td className="p-3.5 sm:p-4 md:p-6 text-white/50">Manual DaVinci Grade ($350/hr)</td>
                  <td className="p-3.5 sm:p-4 md:p-6 text-red-400">None (8-bit banding, clipped neon)</td>
                  <td className="p-3.5 sm:p-4 md:p-6 text-[#00C2D4] font-bold font-mono">DaVinci 20 Fusion Multi-Plane Curve</td>
                </tr>
                <tr>
                  <td className="p-3.5 sm:p-4 md:p-6 font-bold text-white">Audio Mastering & Dialogue</td>
                  <td className="p-3.5 sm:p-4 md:p-6 text-white/50">Full Audio Post Suite ($250/hr)</td>
                  <td className="p-3.5 sm:p-4 md:p-6 text-red-400">Robotic AI hiss, 420Hz mud, clipping</td>
                  <td className="p-3.5 sm:p-4 md:p-6 text-[#00C2D4] font-bold font-mono">Fairlight 6-Band EQ, 4-Band Dynamics & -14 LUFS Master</td>
                </tr>
                <tr>
                  <td className="p-3.5 sm:p-4 md:p-6 font-bold text-white">Character & Seed Consistency</td>
                  <td className="p-3.5 sm:p-4 md:p-6 text-white/50">Practical Live Cast</td>
                  <td className="p-3.5 sm:p-4 md:p-6 text-red-400">Zero (Faces morph every cut)</td>
                  <td className="p-3.5 sm:p-4 md:p-6 text-[#00C2D4] font-bold font-mono">Strict Seed Locks & Planar Tracking</td>
                </tr>
                <tr>
                  <td className="p-3.5 sm:p-4 md:p-6 font-bold text-white">Delivery Codec & Export</td>
                  <td className="p-3.5 sm:p-4 md:p-6 text-white/50">Apple ProRes 4444 XQ</td>
                  <td className="p-3.5 sm:p-4 md:p-6 text-red-400">Compressed 1080p MP4</td>
                  <td className="p-3.5 sm:p-4 md:p-6 text-[#00C2D4] font-bold font-mono">12-Bit ProRes 4444 + Social 9:16 Cuts</td>
                </tr>
              </tbody>
            </table>
          </div>
        </section>
      )}

      {/* ================= FINAL CALL TO ACTION (MATCHING AUTO-BATH CASE STUDY) ================= */}
      <motion.section 
        initial={{ opacity: 0, scale: 0.96 }}
        whileInView={{ opacity: 1, scale: 1 }}
        viewport={{ once: true }}
        transition={{ duration: 0.6 }}
        className="text-center py-20 sm:py-28 px-4 sm:px-6 border-t border-white/10 relative overflow-hidden bg-[#070707]"
      >
        {/* Glow ambient circle */}
        <div className="absolute top-1/2 left-1/2 -translate-x-1/2 -translate-y-1/2 w-[600px] h-[300px] bg-[#00C2D4]/10 rounded-full blur-[140px] pointer-events-none" />

        <div className="max-w-4xl mx-auto space-y-5 sm:space-y-6 relative z-10">
          
          <span className="inline-flex items-center gap-2 px-3.5 py-1.5 rounded-full bg-white/5 border border-white/15 text-[#00C2D4] font-mono text-[10px] sm:text-xs uppercase tracking-widest">
            <Sparkles size={13} /> Global Studio Retainers & Sprints
          </span>

          <h2 className="text-2xl sm:text-4xl md:text-5xl lg:text-6xl font-heading font-bold uppercase tracking-tight text-white leading-tight">
            Ready to <a href="https://www.goodbrains.pro/experience" target="_top" className="text-[#00C2D4] underline decoration-[#00C2D4]/50 hover:decoration-[#00C2D4] hover:text-white transition-all cursor-pointer" title="Launch Spatial 3D Experience">experience</a> the studio?
          </h2>

          <p className="text-white/60 text-xs sm:text-base md:text-lg max-w-2xl mx-auto font-sans leading-relaxed">
            Directly contract Sherif on Upwork, email{" "}
            <a
              href="mailto:sherif.seif@globevistahub.com"
              onClick={handleContactEmailClick}
              className="text-[#00C2D4] underline decoration-[#00C2D4]/40 hover:text-white transition-colors font-mono"
            >
              {copiedContactEmail ? "✓ Copied: sherif.seif@globevistahub.com" : "sherif.seif@globevistahub.com"}
            </a>{" "}
            for high-impact brand films, or explore the flagship Good Brains studio ecosystem.
          </p>

          {/* THE SIGNATURE BUTTONS */}
          <div className="pt-6 sm:pt-8 flex flex-col sm:flex-row sm:flex-wrap items-center justify-center gap-3.5 sm:gap-4">
            
            {/* PRIMARY BUTTON TO HTTPS://GOODBRAINS.PRO */}
            <a
              href="https://www.goodbrains.pro"
              target="_top"
              rel="noopener noreferrer"
              onTouchStart={() => {}}
              className="w-full sm:w-auto inline-flex items-center justify-center gap-2.5 sm:gap-3 bg-white text-[#050505] px-8 sm:px-10 py-3.5 sm:py-4.5 rounded-full font-bold uppercase tracking-widest text-xs sm:text-sm hover:bg-[#00C2D4] active:bg-[#00C2D4] hover:shadow-[0_0_50px_rgba(0,194,212,0.6)] active:shadow-[0_0_50px_rgba(0,194,212,0.7)] active:scale-95 transition-all duration-300 shadow-[0_0_30px_rgba(255,255,255,0.25)] whitespace-nowrap min-h-[48px]"
            >
              Visit GoodBrains.pro <ExternalLink size={15} />
            </a>

            {/* HIRE ON UPWORK BUTTON */}
            <a
              href="https://www.upwork.com/freelancers/~01c65e863ec5fb99c7"
              target="_blank"
              rel="noopener noreferrer"
              onTouchStart={() => {}}
              className="w-full sm:w-auto inline-flex items-center justify-center gap-2.5 sm:gap-3 bg-white/5 border border-white/20 text-white px-8 sm:px-9 py-3.5 sm:py-4.5 rounded-full font-bold uppercase tracking-widest text-xs sm:text-sm hover:bg-white/10 active:bg-white/15 hover:border-white/40 active:border-white/50 active:scale-95 active:shadow-[0_0_25px_rgba(255,255,255,0.4)] transition-all duration-300 whitespace-nowrap min-h-[48px]"
            >
              Hire Sherif on Upwork <ArrowRight size={15} />
            </a>

            {/* DIRECT EMAIL BUTTON (COPY + MAILTO FALLBACK) */}
            <a
              href="mailto:sherif.seif@globevistahub.com"
              onClick={handleContactEmailClick}
              onTouchStart={() => {}}
              className="w-full sm:w-auto inline-flex items-center justify-center gap-2.5 sm:gap-3 bg-[#00C2D4]/10 border border-[#00C2D4]/40 text-[#00C2D4] hover:bg-[#00C2D4] hover:text-black px-7 sm:px-8 py-3.5 sm:py-4.5 rounded-full font-bold tracking-wider text-xs sm:text-sm transition-all duration-300 whitespace-nowrap min-h-[48px] cursor-pointer"
            >
              {copiedContactEmail ? <CheckCircle2 size={15} /> : <Mail size={15} />}
              <span>{copiedContactEmail ? "Copied Email ✓" : "sherif.seif@globevistahub.com"}</span>
            </a>

            {/* HARFEN W LAKEN ARABIC VIRAL LAB & 2D+3D SKILLS PORTAL */}
            <Link
              href="/studio/harfen"
              onTouchStart={() => {}}
              className="w-full sm:w-auto inline-flex items-center justify-center gap-2 bg-[#FFB400]/15 hover:bg-[#FFB400]/25 active:bg-[#FFB400]/35 border border-[#FFB400]/45 text-[#FFB400] hover:text-white active:text-white px-7 sm:px-8 py-3.5 sm:py-4.5 rounded-full font-bold uppercase tracking-widest text-xs sm:text-sm hover:shadow-[0_0_35px_rgba(255,180,0,0.4)] active:scale-95 transition-all whitespace-nowrap min-h-[48px]"
            >
              <Sparkles size={15} className="text-[#FFB400]" />
              <span>Harfen Lab · Arabic Hub</span>
            </Link>

            {/* VIRAL HYBRID MOTION ENGINE SHOWCASE */}
            <a
              href="https://www.goodbrains.pro/hybrid-motion"
              target="_top"
              onTouchStart={() => {}}
              className="w-full sm:w-auto inline-flex items-center justify-center gap-2 bg-[#FF2E93]/15 hover:bg-[#FF2E93]/25 active:bg-[#FF2E93]/35 border border-[#FF2E93]/40 text-[#FF2E93] hover:text-white active:text-white px-7 sm:px-8 py-3.5 sm:py-4.5 rounded-full font-bold uppercase tracking-widest text-xs sm:text-sm hover:shadow-[0_0_35px_rgba(255,46,147,0.4)] active:shadow-[0_0_40px_rgba(255,46,147,0.6)] active:scale-95 transition-all whitespace-nowrap min-h-[48px]"
            >
              <Zap size={15} className="text-[#FF2E93]" />
              <span>Hybrid Motion Engine</span>
            </a>

            {/* VIEW SAAS ARCHITECTURE */}
            <Link
              href="/showcase"
              onTouchStart={() => {}}
              className="w-full sm:w-auto inline-flex items-center justify-center gap-2 text-white/50 hover:text-white active:text-white active:scale-95 px-5 sm:px-6 py-3 sm:py-4.5 font-mono text-xs uppercase tracking-wider transition-all whitespace-nowrap min-h-[48px]"
            >
              View SaaS Architecture
            </Link>

          </div>

          <p className="text-[11px] font-mono text-white/30 pt-10">
            © 2026 GOOD BRAINS STUDIO // GLOBE VISTA HUB // POWERED BY DAVINCI RESOLVE 20 & NEXT.JS 16
          </p>

        </div>
      </motion.section>


      {/* ================= FLOATING DSP AUDIO PILL (DESKTOP DOCK - HIDDEN ON MOBILE TO PREVENT TEXT OVERLAY) ================= */}
      <aside aria-label="DSP Audio Engine" className="hidden sm:flex fixed bottom-6 right-6 z-50 items-center gap-2">
        <button
          ref={pillButtonRef}
          onClick={togglePlay}
          onTouchStart={() => {}}
          className={`flex items-center gap-2 px-3.5 sm:px-4 py-2 sm:py-2.5 rounded-full border shadow-2xl backdrop-blur-md font-mono text-xs transition-all duration-300 active:scale-95 ${
            isPlaying
              ? 'bg-black/95 border-[#00C2D4] text-[#00C2D4] shadow-[0_0_25px_rgba(0,194,212,0.45)]'
              : isDucked
              ? 'bg-black/95 border-amber-500/50 text-amber-300 shadow-[0_0_20px_rgba(245,158,11,0.3)]'
              : 'bg-black/85 border-white/20 text-white/80 hover:text-white hover:border-white/40'
          }`}
          title={isPlaying ? 'Mute Studio Score' : isDucked ? 'Video Active (Click to force resume score)' : 'Play 48kHz Studio Score'}
        >
          {isPlaying ? (
            <Volume2 size={14} className="text-[#00C2D4] animate-pulse" />
          ) : isDucked ? (
            <VolumeX size={14} className="text-amber-400" />
          ) : (
            <VolumeX size={14} className="text-white/40" />
          )}
          <span className="font-bold tracking-wider text-[11px] sm:text-xs">
            {isPlaying ? '48kHz DSP LIVE' : isDucked ? 'AUTO-DUCKED • VIDEO ACTIVE' : 'STUDIO SCORE'}
          </span>
          {isPlaying && (
            <div className="flex items-end gap-[3px] h-3.5 ml-1">
              {[0, 1, 2, 3, 4].map((i) => (
                <div key={i} className="relative w-[2.5px] h-full flex items-end">
                  <div
                    ref={(el) => {
                      if (miniBarsRef.current) miniBarsRef.current[i] = el;
                    }}
                    className="w-full rounded-t-sm transition-[height] duration-75"
                    style={{
                      height: '4px',
                      background: 'linear-gradient(to top, #00C2D4 0%, #FFB800 80%, #FF2E93 100%)',
                    }}
                  />
                  <div
                    ref={(el) => {
                      if (miniPeakCapsRef.current) miniPeakCapsRef.current[i] = el;
                    }}
                    className="absolute left-0 w-full h-[1px] bg-white rounded-full transition-[bottom] duration-75 pointer-events-none opacity-60 shadow-[0_0_4px_#FFF]"
                    style={{
                      bottom: '4px'
                    }}
                  />
                </div>
              ))}
            </div>
          )}
        </button>
      </aside>

      {/* Zero-CPU GPU-Composited Equalizer CSS Animations */}
      <style jsx global>{`
        @keyframes dsp-bounce {
          0% { height: 4px; opacity: 0.5; }
          50% { height: 26px; opacity: 1; }
          100% { height: 7px; opacity: 0.75; }
        }
        .dsp-bar-active {
          animation-name: dsp-bounce;
          animation-iteration-count: infinite;
          animation-direction: alternate;
          animation-timing-function: cubic-bezier(0.4, 0, 0.2, 1);
        }
      `}</style>

    </main>
  );
}

export default StudioClient;
