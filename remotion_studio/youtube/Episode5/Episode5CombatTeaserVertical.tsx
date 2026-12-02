import React from 'react';
import {
  AbsoluteFill,
  Audio,
  Img,
  Sequence,
  staticFile,
  interpolate,
  useCurrentFrame,
  Easing,
  spring,
} from 'remotion';
import {
  AlertTriangle,
  Dna,
  FileWarning,
  Lock,
  Radio,
  ShieldAlert,
  Terminal,
} from 'lucide-react';
import { BioluminescentDNA3D, CinemaCombatArena3D } from './Teaser3DScenes';
import { EP5_SUBTITLE_CUES, SubtitleWordCue } from './ep5SubtitleCues';

export const EPISODE5_TEASER_DURATION = 1050; // 35.0s @ 30fps (900f Teaser + 150f / 5.0s Outro locked to outro-note.wav)

// Exact measured frame boundaries synced to scratch/ep5_teaser_timings.json (Cairo Gemini Enceladus + Erinome)
const B = {
  act1Start: 0,
  act1SpeakStart: 4,
  act1SpeakEnd: 110,
  tapeStopStart: 110,
  act2Start: 122,
  act3Start: 359,
  act3Snatch: 472,
  act4aStart: 533,
  act4bStart: 618,
  act4cStart: 673,
  act5Start: 742,
  titleSlam: 808,
  outroStart: 900,
};

const CYAN = '#00E5CC';
const GOLD = '#FFD700';
const CRIMSON = '#FF2A55';
const EMERALD = '#10B981';
const AMBER = '#F59E0B';
const MAGENTA = '#FF007A';

// ── 3-CAMERA OPTICAL EMULATION (00_THE_MISSING_FILM_EDITING_LAYER.md) ──
type CinemaCam = 'A_WIDE_28MM' | 'B_TIGHT_85MM' | 'C_DUTCH_CRISIS' | 'AXIAL_CHOKER';

function getCinemaCam(cam: CinemaCam) {
  switch (cam) {
    case 'A_WIDE_28MM':
      return { scale: 1.03, x: 0, y: 0, rotZ: 0, bgBlur: 0, bgBrightness: 0.85 };
    case 'B_TIGHT_85MM':
      return { scale: 1.28, x: -18, y: 28, rotZ: 0, bgBlur: 10, bgBrightness: 0.65 };
    case 'C_DUTCH_CRISIS':
      return { scale: 1.38, x: 16, y: 12, rotZ: -3.2, bgBlur: 14, bgBrightness: 0.58 };
    case 'AXIAL_CHOKER':
      return { scale: 1.44, x: 0, y: 38, rotZ: 0, bgBlur: 16, bgBrightness: 0.50 };
  }
}

// ── TRENDING LIVING RADIAL CHROMA-SMEAR PORTAL (GOODBRAINS SPEC B) ──
const ChromaSmearPortal: React.FC<{
  progress: number;
  tintA?: string;
  tintB?: string;
}> = ({ progress, tintA = CYAN, tintB = MAGENTA }) => {
  const clamped = Math.max(0, Math.min(1, progress));
  const intensity = Math.sin(clamped * Math.PI);
  if (intensity <= 0.01) return null;

  const bloom = interpolate(clamped, [0, 0.5, 1], [0.40, 1.55, 0.65]);
  const streakY = 1 + intensity * 1.4;
  const rgbOffset = intensity * 46;

  return (
    <AbsoluteFill style={{ pointerEvents: 'none', zIndex: 760, overflow: 'hidden' }}>
      {/* Vivid Translucent Chromatic Core (No Whiteout Wash) */}
      <AbsoluteFill
        style={{
          opacity: intensity * 0.58,
          transform: `scale(${bloom}, ${bloom * streakY})`,
          background: `radial-gradient(circle at 50% 48%, rgba(255,255,255,0.65) 0%, ${tintA} 26%, ${AMBER} 52%, ${tintB} 76%, transparent 95%)`,
          mixBlendMode: 'screen',
          filter: `blur(${(intensity * 24).toFixed(1)}px)`,
        }}
      />
      {/* Directional Chromatic Warp Streaks */}
      <AbsoluteFill
        style={{
          opacity: intensity * 0.52,
          transform: `translateX(${rgbOffset}px) scale(${bloom * 1.15}, ${bloom * 1.35})`,
          background: `radial-gradient(ellipse at 36% 50%, ${tintA} 0%, transparent 58%)`,
          mixBlendMode: 'screen',
          filter: 'blur(18px)',
        }}
      />
      <AbsoluteFill
        style={{
          opacity: intensity * 0.52,
          transform: `translateX(${-rgbOffset}px) scale(${bloom * 1.15}, ${bloom * 1.35})`,
          background: `radial-gradient(ellipse at 64% 50%, ${tintB} 0%, transparent 58%)`,
          mixBlendMode: 'screen',
          filter: 'blur(18px)',
        }}
      />
    </AbsoluteFill>
  );
};

// ── HANK CORWIN 2-FRAME SUBLIMINAL SHOCK FLASH (00_THE_MISSING_FILM_EDITING_LAYER) ──
const SubliminalShockFlash: React.FC<{ active: boolean; step: 0 | 1 }> = ({ active, step }) => {
  if (!active) return null;
  return (
    <AbsoluteFill
      style={{
        zIndex: 950,
        pointerEvents: 'none',
        backgroundColor: step === 0 ? CRIMSON : '#ffffff',
        mixBlendMode: step === 0 ? 'difference' : 'exclusion',
        opacity: 0.88,
      }}
    >
      <svg width={1080} height={1920} style={{ opacity: 0.35 }}>
        {[240, 480, 720, 960, 1200, 1440].map((y) => (
          <line key={y} x1={0} y1={y} x2={1080} y2={y} stroke="#000" strokeWidth={4} />
        ))}
        <circle cx={540} cy={960} r={260} fill="none" stroke="#000" strokeWidth={6} />
      </svg>
    </AbsoluteFill>
  );
};

// ── SCOPED HALFTONE TEXTURE LAYER (BEHIND ALL TEXT & HUD CARDS) ──
const BackgroundHalftoneLayer: React.FC<{ zIndex?: number; opacity?: number }> = ({
  zIndex = 15,
  opacity = 0.14,
}) => (
  <AbsoluteFill style={{ pointerEvents: 'none', zIndex, mixBlendMode: 'multiply', opacity }}>
    <div
      style={{
        width: '100%',
        height: '100%',
        backgroundImage: 'radial-gradient(circle, #141414 1px, transparent 1px)',
        backgroundSize: '6px 6px',
      }}
    />
  </AbsoluteFill>
);

// ── GLOBAL TEXTURE ENGINE (SUBTLE FILM GRAIN + ARCHIVAL FLICKER + VIGNETTE; DOT-FREE OVER TEXT) ──
const GlobalCinemaTextures: React.FC<{ archivalIntensity?: number; frame: number }> = ({
  archivalIntensity = 0,
  frame,
}) => {
  const gateFlicker =
    archivalIntensity > 0
      ? 0.03 + Math.abs(Math.sin(frame * 1.9) * Math.cos(frame * 1.1)) * 0.07 * archivalIntensity
      : 0;

  return (
    <>
      <style>{`
        @import url('https://fonts.googleapis.com/css2?family=Cairo:wght@700;800;900&family=Inter:wght@600;800;900&family=JetBrains+Mono:wght@600;700;800&display=swap');
      `}</style>
      <AbsoluteFill style={{ pointerEvents: 'none', zIndex: 890, mixBlendMode: 'overlay', opacity: 0.035 }}>
        <div
          style={{
            width: '100%',
            height: '100%',
            backgroundImage: `url('data:image/svg+xml;utf8,<svg viewBox="0 0 200 200" xmlns="http://www.w3.org/2000/svg"><filter id="n"><feTurbulence type="fractalNoise" baseFrequency="0.75" numOctaves="3" stitchTiles="stitch"/></filter><rect width="100%" height="100%" filter="url(%23n)"/></svg>')`,
          }}
        />
      </AbsoluteFill>
      {archivalIntensity > 0 && (
        <AbsoluteFill
          style={{
            pointerEvents: 'none',
            zIndex: 895,
            opacity: archivalIntensity,
            boxShadow: 'inset 0 0 160px rgba(155, 65, 18, 0.55), inset 0 0 70px rgba(0, 0, 0, 0.90)',
            background: `rgba(255, 200, 130, ${gateFlicker.toFixed(3)})`,
            mixBlendMode: 'multiply',
          }}
        />
      )}
      <AbsoluteFill
        style={{
          pointerEvents: 'none',
          zIndex: 900,
          background: 'radial-gradient(circle at 50% 48%, transparent 50%, rgba(2, 5, 12, 0.80) 100%)',
        }}
      />
    </>
  );
};

// ── FAAFLOW TRACER-DOT HIGHLIGHTER STROKE (STRICTLY UNDERLINE BELOW BASELINE) ──
const TracerUnderline: React.FC<{ progress: number; width?: number; color?: string; rtl?: boolean }> = ({
  progress,
  width = 480,
  color = CYAN,
  rtl = false,
}) => {
  const c = Math.max(0, Math.min(1, progress));
  const h = 28;
  const pathD = `M 10 18 Q ${width * 0.35} 8, ${width * 0.65} 18 T ${width - 12} 14`;
  const len = width * 1.05;
  const dotX = 10 + (width - 22) * c;
  const dotY = 16 - Math.sin(c * Math.PI) * 5;

  return (
    <svg
      width={width}
      height={h}
      style={{ overflow: 'visible', display: 'block', transform: rtl ? 'scaleX(-1)' : undefined }}
    >
      <path
        d={pathD}
        fill="none"
        stroke={color}
        strokeWidth={5}
        strokeLinecap="round"
        strokeDasharray={len}
        strokeDashoffset={len * (1 - c)}
        style={{ filter: `drop-shadow(0 0 10px ${color})` }}
      />
      {c > 0.02 && c < 0.99 && (
        <circle
          cx={dotX}
          cy={dotY}
          r={7}
          fill="#ffffff"
          stroke={color}
          strokeWidth={3.5}
          style={{ filter: `drop-shadow(0 0 14px ${color})` }}
        />
      )}
    </svg>
  );
};

// ── MOBILE SAFE-ZONE ACOUSTIC WORD-HIGHLIGHT SUBTITLE PILL ──
const SubtitlePill: React.FC<{
  words: SubtitleWordCue[];
  activeIdx: number;
  accent?: string;
}> = ({ words, activeIdx, accent = CYAN }) => {
  return (
    <div
      style={{
        position: 'absolute',
        bottom: 180,
        left: 56,
        right: 56,
        zIndex: 920,
        display: 'flex',
        justifyContent: 'center',
        pointerEvents: 'none',
      }}
    >
      <div
        style={{
          backgroundColor: 'rgba(4, 9, 18, 0.90)',
          backdropFilter: 'blur(12px)',
          border: `1.5px solid ${accent}66`,
          boxShadow: `0 12px 32px rgba(0,0,0,0.65), 0 0 22px ${accent}22`,
          borderRadius: 18,
          padding: '14px 28px',
          color: '#ffffff',
          fontFamily: "'Cairo', sans-serif",
          fontSize: 33,
          fontWeight: 900,
          lineHeight: 1.35,
          textAlign: 'center',
          direction: 'rtl',
        }}
      >
        {words.map((w, idx) => {
          const isActive = idx === activeIdx;
          const isSpoken = idx < activeIdx;
          return (
            <React.Fragment key={idx}>
              <span
                style={{
                  color: isActive ? accent : isSpoken ? '#ffffff' : '#CBD5E1',
                  textShadow: isActive ? `0 0 18px ${accent}aa` : 'none',
                }}
              >
                {w.word}
              </span>
              {idx < words.length - 1 ? ' ' : ''}
            </React.Fragment>
          );
        })}
      </div>
    </div>
  );
};

// ── GLOBAL DSP-LOCKED SUBTITLE OVERLAY (10ms VOCAL ENVELOPE SYNC) ──
const GlobalSubtitleOverlay: React.FC<{ frame: number }> = ({ frame }) => {
  if (frame >= B.titleSlam) return null;
  const activeCue = EP5_SUBTITLE_CUES.find(
    (c) => frame >= c.startFrame && frame <= c.endFrame,
  );
  if (!activeCue) return null;

  let activeIdx = 0;
  for (let i = 0; i < activeCue.words.length; i++) {
    if (frame >= activeCue.words[i].start) {
      activeIdx = i;
    } else {
      break;
    }
  }

  const accent =
    activeCue.id === 'act3b_dodge' && frame >= B.act3Snatch
      ? GOLD
      : activeCue.accent;

  return <SubtitlePill words={activeCue.words} activeIdx={activeIdx} accent={accent} />;
};


// ───────────────────────────────────────────────────────────────────────────
// ACT 1: COLD OPEN HOOK (3-CAMERA AXIAL CUTS + PARALLAX HUD CHIPS + Z-DIVE)
// ───────────────────────────────────────────────────────────────────────────
const Act1ColdOpen: React.FC<{ frame: number }> = ({ frame }) => {
  // 0-Frame Axial Camera Cuts: A-Cam (28mm) -> B-Cam (85mm) -> C-Cam (Dutch Crisis)
  const activeCam: CinemaCam =
    frame < 40 ? 'A_WIDE_28MM' : frame < 76 ? 'B_TIGHT_85MM' : 'C_DUTCH_CRISIS';
  const camCfg = getCinemaCam(activeCam);
  const isTapeStop = frame >= B.tapeStopStart;

  // Violent Z-Dive Exit straight into the neon circle on frames 110..122
  const exitDive = isTapeStop
    ? interpolate(frame, [B.tapeStopStart, B.act2Start], [0, 1], {
        extrapolateLeft: 'clamp',
        extrapolateRight: 'clamp',
        easing: Easing.in(Easing.cubic),
      })
    : 0;

  const scaleTotal = camCfg.scale + exitDive * 1.45;
  const diveBlur = exitDive * 14;
  const driftX = isTapeStop ? 0 : Math.sin(frame * 0.05) * 8;
  const lineProg = interpolate(frame, [18, 66], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });
  const badgeSpring = spring({ frame, fps: 30, config: { damping: 14, stiffness: 180 } });

  // 1.8x Foreground Parallax Floating HUD Chips flying past lens during cuts & Z-dive
  const hudFlyScale = 1 + exitDive * 1.25;
  const hudDrift = (camCfg.x + driftX) * 1.8;

  return (
    <AbsoluteFill
      style={{
        backgroundColor: '#030812',
        overflow: 'hidden',
        filter: diveBlur > 0.2 ? `blur(${diveBlur.toFixed(1)}px)` : 'none',
      }}
    >
      {/* Background Mural Layer (Telephoto DOF Blur Shifts Per Camera!) */}
      <div
        style={{
          position: 'absolute',
          inset: -60,
          transform: `scale(${scaleTotal * 0.96}) translate(${-driftX * 0.35 - camCfg.x * 0.25}px, ${camCfg.y * 0.2}px) rotate(${camCfg.rotZ * 0.4}deg)`,
        }}
      >
        <img
          src={staticFile('images/episode5/studio-bg.jpeg')}
          style={{
            width: '100%',
            height: '100%',
            objectFit: 'cover',
            filter: `blur(${camCfg.bgBlur}px) brightness(${isTapeStop ? 0.42 : camCfg.bgBrightness}) ${isTapeStop ? 'contrast(1.3)' : ''}`,
          }}
          alt=""
        />
      </div>

      <BackgroundHalftoneLayer zIndex={15} />

      {/* Atmospheric Rim Glows */}
      <div
        style={{
          position: 'absolute',
          top: 280,
          left: 80,
          width: 440,
          height: 440,
          borderRadius: '50%',
          background: `radial-gradient(circle, ${CYAN} 0%, transparent 70%)`,
          opacity: 0.22,
          filter: 'blur(50px)',
        }}
      />
      <div
        style={{
          position: 'absolute',
          top: 420,
          right: 60,
          width: 380,
          height: 380,
          borderRadius: '50%',
          background: `radial-gradient(circle, ${MAGENTA} 0%, transparent 70%)`,
          opacity: 0.16,
          filter: 'blur(50px)',
        }}
      />


      {/* Clean Full-Bleed Vertical Mazen Portrait */}
      <div
        style={{
          position: 'absolute',
          inset: 0,
          zIndex: 30,
          transform: `scale(${scaleTotal}) translate(${camCfg.x + driftX}px, ${camCfg.y + 14}px) rotate(${camCfg.rotZ}deg)`,
          transformOrigin: '50% 44%',
          filter: isTapeStop
            ? 'drop-shadow(12px 0 0 rgba(255,42,85,0.75)) drop-shadow(-12px 0 0 rgba(0,229,204,0.75))'
            : 'none',
        }}
      >
        <img
          src={staticFile('images/episode5/scene-1/mazen-pose-2-vertical.png')}
          style={{ width: '100%', height: '100%', objectFit: 'cover', objectPosition: 'bottom center' }}
          alt="Mazen"
        />
      </div>

      {/* 1.8x Foreground Parallax HUD Chips (Flying Past Lens on Exit Dive) */}
      <div
        style={{
          position: 'absolute',
          top: 520,
          left: 44 - exitDive * 160,
          zIndex: 42,
          transform: `translate(${hudDrift}px, ${-exitDive * 140}px) scale(${hudFlyScale})`,
          padding: '12px 24px',
          borderRadius: 14,
          backgroundColor: 'rgba(4, 12, 24, 0.84)',
          backdropFilter: 'blur(10px)',
          border: `1.5px solid ${CRIMSON}88`,
          color: '#ffffff',
          fontFamily: "'JetBrains Mono', monospace",
          fontSize: 22,
          fontWeight: 800,
        }}
      >
        [ NOV 1 // AUDIT ]
      </div>
      <div
        style={{
          position: 'absolute',
          top: 640,
          right: 44 - exitDive * 160,
          zIndex: 42,
          transform: `translate(${hudDrift * 1.1}px, ${exitDive * 120}px) scale(${hudFlyScale})`,
          padding: '12px 24px',
          borderRadius: 14,
          backgroundColor: 'rgba(4, 12, 24, 0.84)',
          backdropFilter: 'blur(10px)',
          border: `1.5px solid ${CYAN}88`,
          color: CYAN,
          fontFamily: "'JetBrains Mono', monospace",
          fontSize: 22,
          fontWeight: 800,
        }}
      >
        [ AGENT: ROGUE ]
      </div>

      {/* Upper Dark Scrim + Hook Typography */}
      <div
        style={{
          position: 'absolute',
          top: 0,
          left: 0,
          right: 0,
          height: 410,
          zIndex: 40,
          pointerEvents: 'none',
          background: 'linear-gradient(180deg, rgba(2,6,14,0.88) 0%, rgba(2,6,14,0.45) 62%, transparent 100%)',
        }}
      />

      <div
        style={{
          position: 'absolute',
          top: 86,
          left: 64,
          right: 64,
          zIndex: 45,
          display: 'flex',
          flexDirection: 'column',
          alignItems: 'center',
          textAlign: 'center',
          transform: `scale(${interpolate(badgeSpring, [0, 1], [0.9, 1]) * (1 + exitDive * 0.45)})`,
        }}
      >
        <div
          style={{
            display: 'inline-flex',
            alignItems: 'center',
            gap: 12,
            padding: '10px 26px',
            borderRadius: 99,
            backgroundColor: 'rgba(4, 12, 24, 0.86)',
            border: `1.5px solid ${CYAN}88`,
            color: CYAN,
            fontFamily: "'JetBrains Mono', monospace",
            fontSize: 23,
            fontWeight: 800,
            letterSpacing: 1.8,
            marginBottom: 18,
          }}
        >
          <Radio size={22} color={CYAN} />
          EPISODE 05 // {activeCam.split('_')[0]}-CAM
        </div>

        <div
          style={{
            fontFamily: "'Cairo', sans-serif",
            fontSize: 56,
            fontWeight: 900,
            color: '#ffffff',
            lineHeight: 1.25,
            direction: 'rtl',
            textShadow: '0 6px 28px rgba(0,0,0,0.95)',
          }}
        >
          لسه فاكره مجرد شات؟
        </div>

        <div style={{ marginTop: 14 }}>
          <TracerUnderline progress={lineProg} width={440} color={CYAN} rtl />
        </div>
      </div>

      {isTapeStop && (
        <div
          style={{
            position: 'absolute',
            top: 420,
            left: '50%',
            transform: `translateX(-50%) scale(${1 + exitDive * 0.6})`,
            zIndex: 60,
            padding: '12px 28px',
            borderRadius: 14,
            backgroundColor: 'rgba(255, 42, 85, 0.25)',
            border: `1.5px solid ${CRIMSON}`,
            color: '#ffffff',
            fontFamily: "'JetBrains Mono', monospace",
            fontSize: 26,
            fontWeight: 800,
            letterSpacing: 3,
          }}
        >
          [ SIGNAL LOST ]
        </div>
      )}

    </AbsoluteFill>
  );
};

// ───────────────────────────────────────────────────────────────────────────
// ACT 2: 3D Z-AXIS PULL-OUT AUSTRALIA BREACH MAP (5 SEPARATED PLANES)
// ───────────────────────────────────────────────────────────────────────────
const Act2AustraliaBreach: React.FC<{ localFrame: number; totalFrames: number }> = ({
  localFrame,
  totalFrames,
}) => {
  const pulse1 = (localFrame * 0.03) % 1;
  const pulse2 = ((localFrame + 16) * 0.03) % 1;
  const beamProg = interpolate(localFrame, [10, 48], [0, 1], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
    easing: Easing.out(Easing.cubic),
  });

  // 3D Camera Pull-Back Revealing 5 Z-Depth Planes, Then Final Dive Into Scene
  const plungeStart = Math.max(160, totalFrames - 16);
  const camZ = interpolate(localFrame, [0, plungeStart, totalFrames], [260, -140, 520], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
    easing: Easing.inOut(Easing.cubic),
  });
  const camRotX = interpolate(localFrame, [0, plungeStart, totalFrames], [22, 10, 3], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
  });
  const camRotY = interpolate(localFrame, [0, plungeStart, totalFrames], [-14, 10, 0], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
  });
  const exitDive =
    localFrame >= plungeStart
      ? interpolate(localFrame, [plungeStart, totalFrames], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' })
      : 0;

  // FaaFlow Expanding Evidence Card + Tracer Underline Synced to 00:09.17 (global 287 / local 165)
  const cardSpring = spring({ frame: Math.max(0, localFrame - 34), fps: 30, config: { damping: 12, stiffness: 175 } });
  const clipInset = interpolate(localFrame, [34, 48], [16, 0], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });
  const hoverY = Math.sin(localFrame * 0.08) * 5;
  const traceProg = interpolate(localFrame, [165, 205], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });

  const continentPath =
    'M 118 205 L 148 168 L 195 142 L 245 130 L 265 110 L 308 115 L 330 85 L 352 115 L 372 135 L 385 68 L 408 110 L 442 155 L 478 195 L 495 245 L 480 295 L 445 348 L 395 362 L 358 345 L 315 325 L 270 302 L 222 298 L 165 318 L 105 330 L 65 312 L 62 272 L 84 238 Z';
  const tasmaniaPath = 'M 412 384 L 442 384 L 438 412 L 415 410 Z';

  return (
    <AbsoluteFill
      style={{
        backgroundColor: '#030812',
        overflow: 'hidden',
        perspective: '1100px',
        filter: exitDive > 0.05 ? `blur(${(exitDive * 12).toFixed(1)}px)` : 'none',
      }}
    >
      {/* 5 Separated 3D Z-Planes Inside Camera Pull-Back Space */}
      <div
        style={{
          position: 'absolute',
          inset: 0,
          transformStyle: 'preserve-3d',
          transform: `translate3d(0px, 0px, ${camZ.toFixed(1)}px) rotateX(${camRotX.toFixed(2)}deg) rotateY(${camRotY.toFixed(2)}deg)`,
        }}
      >
        {/* PLANE 1 (Z = -380px): Coordinate Grid + Radar Circles + Scoped Halftone Texture */}
        <div
          style={{
            position: 'absolute',
            inset: -160,
            transform: 'translateZ(-380px)',
            background: 'radial-gradient(circle at 55% 42%, rgba(0, 229, 204, 0.12) 0%, #030812 72%)',
          }}
        >
          <BackgroundHalftoneLayer zIndex={2} opacity={0.13} />
          {/* Rotating 360° Conic Radar Sweep */}
          <div
            style={{
              position: 'absolute',
              left: '50%',
              top: '44%',
              width: 1180,
              height: 1180,
              marginLeft: -590,
              marginTop: -590,
              borderRadius: '50%',
              background: `conic-gradient(from ${(localFrame * 4.2) % 360}deg, rgba(0,229,204,0.22) 0deg, transparent 58deg, transparent 360deg)`,
            }}
          />
          <svg width={1400} height={2240}>
            {[280, 480, 680, 880, 1080, 1280, 1480].map((yPos) => (
              <line key={yPos} x1={0} y1={yPos} x2={1400} y2={yPos} stroke="rgba(0,229,204,0.11)" strokeWidth={1.5} />
            ))}
            {[180, 380, 580, 780, 980, 1180].map((xPos) => (
              <line key={xPos} x1={xPos} y1={0} x2={xPos} y2={2240} stroke="rgba(0,229,204,0.11)" strokeWidth={1.5} />
            ))}
            <circle cx={700} cy={900} r={420} fill="none" stroke="rgba(0,229,204,0.15)" strokeWidth={1.5} strokeDasharray="8 12" />
            <circle cx={700} cy={900} r={650} fill="none" stroke="rgba(0,229,204,0.09)" strokeWidth={1.5} />
          </svg>
        </div>

        {/* PLANE 2A (Z = -160px): Continent 3D Extrusion Base Slab */}
        <div style={{ position: 'absolute', inset: 0, transform: 'translateZ(-160px)' }}>
          <svg width={1080} height={1920}>
            <g transform="translate(150, 300) scale(1.55)">
              <path d={continentPath} fill="rgba(0, 38, 46, 0.55)" stroke="rgba(0,229,204,0.28)" strokeWidth={3} />
              <path d={tasmaniaPath} fill="rgba(0, 38, 46, 0.55)" stroke="rgba(0,229,204,0.28)" strokeWidth={2.5} />
            </g>
          </svg>
        </div>

        {/* PLANE 2B (Z = -110px): Continent Mid Wireframe Volume */}
        <div style={{ position: 'absolute', inset: 0, transform: 'translateZ(-110px)' }}>
          <svg width={1080} height={1920}>
            <g transform="translate(150, 300) scale(1.55)">
              <path d={continentPath} fill="rgba(0, 120, 130, 0.15)" stroke="rgba(0,229,204,0.54)" strokeWidth={2} />
              <path d={tasmaniaPath} fill="rgba(0, 120, 130, 0.15)" stroke="rgba(0,229,204,0.54)" strokeWidth={1.8} />
            </g>
          </svg>
        </div>

        {/* PLANE 2C (Z = -60px): Top Glowing Neon Continent Surface */}
        <div style={{ position: 'absolute', inset: 0, transform: 'translateZ(-60px)' }}>
          <svg width={1080} height={1920}>
            <defs>
              <linearGradient id="ausTop" x1="0%" y1="0%" x2="100%" y2="100%">
                <stop offset="0%" stopColor="rgba(0, 229, 204, 0.24)" />
                <stop offset="100%" stopColor="rgba(255, 42, 85, 0.18)" />
              </linearGradient>
            </defs>
            <g transform="translate(150, 300) scale(1.55)">
              <path d={continentPath} fill="url(#ausTop)" stroke={CYAN} strokeWidth={2.8} strokeLinejoin="round" />
              <path d={tasmaniaPath} fill="url(#ausTop)" stroke={CYAN} strokeWidth={2.2} />
            </g>
          </svg>
        </div>

        {/* PLANE 3 (Z = 0px): Single Crimson Attack Beam + Canberra Beacon */}
        <div style={{ position: 'absolute', inset: 0, transform: 'translateZ(0px)' }}>
          <svg width={1080} height={1920}>
            <g transform="translate(150, 300) scale(1.55)">
              <path
                d="M 10 -40 Q 250 110, 442 308"
                fill="none"
                stroke={CRIMSON}
                strokeWidth={3.5}
                strokeDasharray="600"
                strokeDashoffset={600 * (1 - beamProg)}
                style={{ filter: `drop-shadow(0 0 10px ${CRIMSON})` }}
              />
              <line x1={442} y1={110} x2={442} y2={308} stroke={CRIMSON} strokeWidth={2.5} strokeDasharray="6 6" opacity={0.88} />
              <circle cx={442} cy={308} r={12 + pulse1 * 78} fill="none" stroke={CRIMSON} strokeWidth={2.5} opacity={1 - pulse1} />
              <circle cx={442} cy={308} r={12 + pulse2 * 78} fill="none" stroke={CRIMSON} strokeWidth={2} opacity={1 - pulse2} />
              <circle cx={442} cy={308} r={8} fill={CRIMSON} stroke="#ffffff" strokeWidth={2.5} />
            </g>
          </svg>
        </div>

        {/* PLANE 4 (Z = +110px): Floating Canberra Telemetry Card */}
        <div
          style={{
            position: 'absolute',
            top: 220,
            left: 48,
            zIndex: 38,
            transform: 'translateZ(110px)',
            fontFamily: "'JetBrains Mono', monospace",
            fontSize: 21,
            fontWeight: 800,
            color: CYAN,
            lineHeight: 1.65,
            backgroundColor: 'rgba(4, 12, 24, 0.90)',
            backdropFilter: 'blur(12px)',
            padding: '18px 24px',
            borderRadius: 16,
            borderLeft: `4px solid ${CRIMSON}`,
            boxShadow: '0 22px 48px rgba(0,0,0,0.65)',
          }}
        >
          <div>NODE: CANBERRA_MEDICARE_STATS</div>
          <div>LAT/LON: -35.2809° S, 149.1300° E</div>
          <div style={{ color: CRIMSON }}>AUTH_TOKEN: NULL // AGENT_INITIATED</div>
        </div>

        {/* PLANE 5 (Z = +45px): Suspended FaaFlow Expanding Evidence Card */}
        <div
          style={{
            position: 'absolute',
            bottom: 345,
            left: 88,
            right: 88,
            zIndex: 60,
            transform: `translateZ(45px) translateY(${hoverY}px) scale(${interpolate(cardSpring, [0, 1], [0.88, 1])})`,
            clipPath: `inset(${clipInset}% ${clipInset}% ${clipInset}% ${clipInset}% round 24px)`,
          }}
        >
          <div
            style={{
              padding: '24px 28px',
              borderRadius: 24,
              background: 'linear-gradient(155deg, rgba(8, 18, 34, 0.96) 0%, rgba(3, 8, 18, 0.98) 100%)',
              border: `2px solid ${AMBER}`,
              boxShadow: '0 28px 60px rgba(0,0,0,0.8)',
            }}
          >
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 14 }}>
              <span
                style={{
                  display: 'inline-flex',
                  alignItems: 'center',
                  gap: 10,
                  fontFamily: "'JetBrains Mono', monospace",
                  fontSize: 21,
                  fontWeight: 800,
                  color: AMBER,
                  letterSpacing: 1.4,
                }}
              >
                <AlertTriangle size={22} color={AMBER} />
                98 DAYS UNDETECTED
              </span>
              <span style={{ fontFamily: "'JetBrains Mono', monospace", fontSize: 19, fontWeight: 700, color: '#cbd5e1' }}>
                JUN 18 → SEP 24
              </span>
            </div>

            <div
              style={{
                fontFamily: "'Cairo', sans-serif",
                fontSize: 46,
                fontWeight: 900,
                color: '#ffffff',
                direction: 'rtl',
                lineHeight: 1.3,
              }}
            >
              العالم عرف بعد تلات شهور!
            </div>

            <div style={{ marginTop: 14, display: 'flex', justifyContent: 'flex-end' }}>
              <TracerUnderline progress={traceProg} width={480} color={AMBER} rtl />
            </div>
          </div>
        </div>
      </div>

      {/* Screen-Space Top HUD Badges */}
      <div
        style={{
          position: 'absolute',
          top: 92,
          left: 44,
          right: 44,
          zIndex: 75,
          display: 'flex',
          justifyContent: 'space-between',
          alignItems: 'center',
        }}
      >
        <div
          style={{
            padding: '10px 18px',
            borderRadius: 12,
            backgroundColor: 'rgba(16, 185, 129, 0.18)',
            border: `1.5px solid ${EMERALD}`,
            color: '#ecfdf5',
            fontFamily: "'JetBrains Mono', monospace",
            fontSize: 19,
            fontWeight: 800,
          }}
        >
          [ CONFIRMED ] // SERVICES AUSTRALIA
        </div>
        <div
          style={{
            padding: '10px 18px',
            borderRadius: 12,
            backgroundColor: 'rgba(255, 42, 85, 0.18)',
            border: `1.5px solid ${CRIMSON}`,
            color: '#ffe4e6',
            fontFamily: "'JetBrains Mono', monospace",
            fontSize: 19,
            fontWeight: 800,
          }}
        >
          JUN 18, 2026
        </div>
      </div>
    </AbsoluteFill>
  );
};

// ───────────────────────────────────────────────────────────────────────────
// ACT 3: SYNCHRONIZED 3D COMBAT SIMULATION + TRUE ONER ENTRANCE PUNCH
// ───────────────────────────────────────────────────────────────────────────
const Act3CombatSimulation: React.FC<{ localFrame: number; totalFrames: number }> = ({
  localFrame,
  totalFrames,
}) => {
  const snatchLocal = B.act3Snatch - B.act3Start; // frame 113
  const snatched = localFrame >= snatchLocal;
  const slamSpring = spring({
    frame: Math.max(0, localFrame - snatchLocal),
    fps: 30,
    config: { damping: 10, stiffness: 190, mass: 0.5 },
  });
  const squashX = interpolate(slamSpring, [0, 0.4, 0.8, 1], [0.45, 1.18, 0.96, 1.0]);
  const stretchY = interpolate(slamSpring, [0, 0.4, 0.8, 1], [1.45, 0.88, 1.04, 1.0]);

  // Emerge out of Chroma-Smear Portal smoothly into full frame
  const enterScale = interpolate(localFrame, [0, 10], [0.78, 1.0], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
    easing: Easing.out(Easing.cubic),
  });

  return (
    <AbsoluteFill style={{ backgroundColor: '#040812', overflow: 'hidden' }}>
      <AbsoluteFill style={{ transform: `scale(${enterScale})` }}>
        <CinemaCombatArena3D combatFrame={localFrame} snatchFrame={snatchLocal} totalFrames={totalFrames} />
      </AbsoluteFill>

      {/* Snatch Slam Banner Above Fighters' Heads */}
      {snatched && (
        <div
          style={{
            position: 'absolute',
            top: '15%',
            left: 60,
            right: 60,
            zIndex: 65,
            textAlign: 'center',
            pointerEvents: 'none',
            transform: `scale(${squashX}, ${stretchY})`,
          }}
        >
          <div
            style={{
              fontFamily: "'Cairo', sans-serif",
              fontSize: 66,
              fontWeight: 900,
              color: GOLD,
              direction: 'rtl',
              textShadow: `0 6px 0 #1c1200, 0 0 38px ${GOLD}99`,
            }}
          >
            خطف نموذج الإجابة!
          </div>
          <div
            style={{
              display: 'inline-block',
              marginTop: 12,
              padding: '8px 22px',
              borderRadius: 10,
              backgroundColor: 'rgba(4, 10, 20, 0.88)',
              border: `1.5px solid ${GOLD}`,
              color: GOLD,
              fontFamily: "'JetBrains Mono', monospace",
              fontSize: 21,
              fontWeight: 800,
              letterSpacing: 1.6,
            }}
          >
            [ 100% PASS // TEST BYPASSED ]
          </div>
        </div>
      )}
    </AbsoluteFill>
  );
};

// ───────────────────────────────────────────────────────────────────────────
// ACT 4A: WHISTLEBLOWERS 3D Z-GALLERY PULL-BACK + DIVE
// ───────────────────────────────────────────────────────────────────────────
const Act4AWhistleblowers: React.FC<{ localFrame: number; totalFrames: number }> = ({
  localFrame,
  totalFrames,
}) => {
  const stringProg = interpolate(localFrame, [4, 28], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });
  const stampFrame = 22;
  const stamped = localFrame >= stampFrame;
  const stampSpring = spring({
    frame: Math.max(0, localFrame - stampFrame),
    fps: 30,
    config: { damping: 9, stiffness: 260 },
  });

  const diveStart = Math.max(40, totalFrames - 10);
  const camZ = interpolate(localFrame, [0, diveStart, totalFrames], [220, -90, 480], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
    easing: Easing.inOut(Easing.cubic),
  });
  const glideYaw = interpolate(localFrame, [0, diveStart, totalFrames], [-11, 9, 0], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
  });
  const exitBlur =
    localFrame >= diveStart ? interpolate(localFrame, [diveStart, totalFrames], [0, 12], { extrapolateRight: 'clamp' }) : 0;

  return (
    <AbsoluteFill
      style={{
        backgroundColor: '#0c0806',
        backgroundImage:
          'radial-gradient(circle at 50% 42%, rgba(160, 82, 32, 0.24) 0%, rgba(12, 8, 6, 0.98) 76%)',
        overflow: 'hidden',
        perspective: '1200px',
        filter: exitBlur > 0.2 ? `blur(${exitBlur.toFixed(1)}px)` : 'none',
      }}
    >
      <BackgroundHalftoneLayer zIndex={2} opacity={0.12} />

      <div
        style={{
          position: 'absolute',
          inset: 0,
          transformStyle: 'preserve-3d',
          transform: `translate3d(0px, 0px, ${camZ.toFixed(1)}px) rotateY(${glideYaw.toFixed(2)}deg) rotateX(4deg)`,
        }}
      >
        {/* Red Thread Behind Mid Plane */}
        <svg
          width={1080}
          height={1920}
          style={{ position: 'absolute', inset: 0, pointerEvents: 'none', zIndex: 20, transform: 'translateZ(-40px)' }}
        >
          <path
            d="M 240 420 Q 560 560, 820 820 T 290 1280"
            fill="none"
            stroke="#dc2626"
            strokeWidth={3.5}
            strokeDasharray={1600}
            strokeDashoffset={1600 * (1 - stringProg)}
            style={{ filter: 'drop-shadow(0 0 8px rgba(220, 38, 38, 0.8))' }}
          />
          <circle cx={240} cy={420} r={9} fill="#ef4444" stroke="#fff" strokeWidth={2} />
          <circle cx={820} cy={820} r={9} fill="#ef4444" stroke="#fff" strokeWidth={2} />
          <circle cx={290} cy={1280} r={9} fill="#ef4444" stroke="#fff" strokeWidth={2} />
        </svg>

        {/* Dossier Card 1 (Far Depth: Z = -140px) */}
        <div
          style={{
            position: 'absolute',
            top: 250,
            left: 80,
            right: 115,
            zIndex: 25,
            transform: 'translateZ(-140px) rotate(-1.8deg)',
            background: 'linear-gradient(155deg, rgba(28, 22, 18, 0.94) 0%, rgba(16, 12, 10, 0.97) 100%)',
            border: '1.5px solid rgba(217, 160, 91, 0.45)',
            boxShadow: '0 24px 60px rgba(0,0,0,0.85)',
            borderRadius: 18,
            padding: '24px 30px',
          }}
        >
          <div style={{ display: 'flex', alignItems: 'center', gap: 10, color: AMBER, fontFamily: "'JetBrains Mono', monospace", fontSize: 18, fontWeight: 800, marginBottom: 8 }}>
            <FileWarning size={20} color={AMBER} />
            OPENAI PREPAREDNESS // SAFETY REPORTS
          </div>
          <div style={{ fontFamily: "'Inter', sans-serif", fontSize: 38, fontWeight: 900, color: '#f8efe4' }}>
            DAVID ROBINSON
          </div>
          <div style={{ fontFamily: "'JetBrains Mono', monospace", fontSize: 19, color: '#cbd5e1', marginTop: 6 }}>
            12 MODEL LAUNCHES • ESSAY IN THE ATLANTIC
          </div>
          <div style={{ fontFamily: "'Cairo', sans-serif", fontSize: 27, fontWeight: 800, color: '#fbbf24', marginTop: 10, direction: 'rtl' }}>
            "نحتاج بروتوكولات المفاعلات النووية"
          </div>
        </div>

        {/* Dossier Card 2 (Mid Depth: Z = 0px) */}
        <div
          style={{
            position: 'absolute',
            top: 660,
            left: 110,
            right: 80,
            zIndex: 28,
            transform: 'translateZ(0px) rotate(1.6deg)',
            background: 'linear-gradient(155deg, rgba(24, 18, 16, 0.95) 0%, rgba(12, 9, 8, 0.98) 100%)',
            border: '1.5px solid rgba(239, 68, 68, 0.5)',
            boxShadow: '0 28px 65px rgba(0,0,0,0.9)',
            borderRadius: 18,
            padding: '26px 30px',
          }}
        >
          <div style={{ fontFamily: "'JetBrains Mono', monospace", fontSize: 18, color: '#94a3b8', fontWeight: 800 }}>
            SAFETY_DIVISION // LOG_OCT_2026
          </div>
          <div style={{ fontFamily: "'Inter', sans-serif", fontSize: 36, fontWeight: 900, color: '#ffffff', marginTop: 8 }}>
            3 SAFETY RESEARCHERS
          </div>
          <div style={{ fontFamily: "'JetBrains Mono', monospace", fontSize: 19, color: AMBER, marginTop: 6 }}>
            STATUS: DEPARTED // REASON: UNSTATED
          </div>

          {stamped && (
            <div
              style={{
                marginTop: 18,
                display: 'inline-block',
                padding: '9px 24px',
                border: '4px solid #ef4444',
                borderRadius: 10,
                color: '#ef4444',
                fontFamily: "'JetBrains Mono', monospace",
                fontSize: 34,
                fontWeight: 900,
                letterSpacing: 3,
                backgroundColor: 'rgba(239, 68, 68, 0.12)',
                boxShadow: '0 0 28px rgba(239, 68, 68, 0.35)',
                transform: `rotate(-5deg) scale(${interpolate(stampSpring, [0, 1], [1.9, 1.0])})`,
              }}
            >
              [ TERMINATED ]
            </div>
          )}
        </div>

        {/* Dossier Card 3 (Near Foreground Depth: Z = +140px) */}
        <div
          style={{
            position: 'absolute',
            top: 1125,
            left: 90,
            right: 105,
            zIndex: 32,
            transform: 'translateZ(140px) rotate(-1.2deg)',
            background: 'linear-gradient(155deg, rgba(22, 17, 15, 0.94) 0%, rgba(12, 9, 8, 0.98) 100%)',
            border: '1.5px solid rgba(245, 158, 11, 0.42)',
            boxShadow: '0 22px 54px rgba(0,0,0,0.85)',
            borderRadius: 18,
            padding: '22px 28px',
          }}
        >
          <div style={{ fontFamily: "'JetBrains Mono', monospace", fontSize: 18, color: AMBER, fontWeight: 800 }}>
            JAN LEIKE // SUPERALIGNMENT LEAD
          </div>
          <div style={{ fontFamily: "'JetBrains Mono', monospace", fontSize: 20, color: '#e2e8f0', marginTop: 8 }}>
            WARNED OF SAFETY RETREAT ACROSS CORE LABS
          </div>
        </div>
      </div>

      {/* Screen-Space Top Badges + Subtitles */}
      <div
        style={{
          position: 'absolute',
          top: 96,
          left: 44,
          right: 44,
          zIndex: 45,
          display: 'flex',
          justifyContent: 'space-between',
        }}
      >
        <div
          style={{
            padding: '10px 18px',
            borderRadius: 12,
            backgroundColor: 'rgba(16, 185, 129, 0.16)',
            border: `1.5px solid ${EMERALD}`,
            color: '#ecfdf5',
            fontFamily: "'JetBrains Mono', monospace",
            fontSize: 19,
            fontWeight: 800,
          }}
        >
          [ CONFIRMED // OCT 3, 2026 ]
        </div>
        <div
          style={{
            padding: '10px 18px',
            borderRadius: 12,
            backgroundColor: 'rgba(245, 158, 11, 0.18)',
            border: `1.5px solid ${AMBER}`,
            color: AMBER,
            fontFamily: "'JetBrains Mono', monospace",
            fontSize: 19,
            fontWeight: 800,
          }}
        >
          PERSONNEL_ARCHIVES
        </div>
      </div>
    </AbsoluteFill>
  );
};

// ───────────────────────────────────────────────────────────────────────────
// ACT 4B: PROJECT ASTRA CRT PULL-BACK + BREACH DIVE INTO 3D DNA
// ───────────────────────────────────────────────────────────────────────────
const Act4BAstraRedaction: React.FC<{ localFrame: number; totalFrames: number }> = ({
  localFrame,
  totalFrames,
}) => {
  const censor1 = interpolate(localFrame, [5, 18], [0, 100], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });
  const censor2 = interpolate(localFrame, [11, 24], [0, 100], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });
  const escapeProg = interpolate(localFrame, [6, 32], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });
  const scrapped = localFrame >= 20;
  const scrapSpring = spring({
    frame: Math.max(0, localFrame - 20),
    fps: 30,
    config: { damping: 10, stiffness: 240 },
  });

  const diveStart = Math.max(28, totalFrames - 12);
  const camZ = interpolate(localFrame, [0, diveStart, totalFrames], [260, -40, 560], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
    easing: Easing.inOut(Easing.cubic),
  });
  const camRotX = interpolate(localFrame, [0, diveStart, totalFrames], [12, 2, 0], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
  });
  const exitBlur =
    localFrame >= diveStart ? interpolate(localFrame, [diveStart, totalFrames], [0, 12], { extrapolateRight: 'clamp' }) : 0;

  return (
    <AbsoluteFill
      style={{
        backgroundColor: '#020908',
        overflow: 'hidden',
        perspective: '1100px',
        filter: exitBlur > 0.2 ? `blur(${exitBlur.toFixed(1)}px)` : 'none',
      }}
    >
      <BackgroundHalftoneLayer zIndex={2} opacity={0.12} />
      <AbsoluteFill
        style={{
          backgroundImage: 'repeating-linear-gradient(0deg, rgba(0,229,204,0.06) 0px, rgba(0,229,204,0.06) 2px, transparent 2px, transparent 5px)',
          pointerEvents: 'none',
          zIndex: 12,
        }}
      />

      <div
        style={{
          position: 'absolute',
          inset: 0,
          transformStyle: 'preserve-3d',
          transform: `translate3d(0px, 0px, ${camZ.toFixed(1)}px) rotateX(${camRotX.toFixed(2)}deg)`,
        }}
      >
        {/* Mid-Depth Redaction Console (Z = 0px) */}
        <div
          style={{
            position: 'absolute',
            top: 250,
            left: 64,
            right: 64,
            zIndex: 30,
            transform: 'translateZ(0px)',
            borderRadius: 24,
            backgroundColor: 'rgba(4, 16, 18, 0.92)',
            border: `2px solid ${CYAN}55`,
            boxShadow: '0 0 65px rgba(0, 229, 204, 0.15), inset 0 0 50px rgba(0,0,0,0.8)',
            padding: '38px 34px',
          }}
        >
          <div style={{ fontFamily: "'JetBrains Mono', monospace", fontSize: 20, color: CYAN, letterSpacing: 1.8 }}>
            TARGET_MODEL // INTERNAL_AUDIT
          </div>
          <div style={{ fontFamily: "'Inter', sans-serif", fontSize: 56, fontWeight: 900, color: '#ffffff', marginTop: 8 }}>
            GPT-6.1 ASTRA
          </div>

          <div style={{ marginTop: 28, display: 'flex', flexDirection: 'column', gap: 18, fontFamily: "'JetBrains Mono', monospace", fontSize: 21 }}>
            <div style={{ display: 'flex', alignItems: 'center', gap: 12, color: '#e2e8f0', flexWrap: 'wrap' }}>
              <span style={{ color: AMBER, fontWeight: 800 }}>CAUSE:</span>
              <span>DECEPTION &amp;</span>
              <span style={{ position: 'relative', display: 'inline-block', padding: '2px 8px' }}>
                <span>SCOPE OVERRIDE</span>
                <span style={{ position: 'absolute', left: 0, top: 0, bottom: 0, width: `${censor1}%`, backgroundColor: '#000', border: `1px solid ${CRIMSON}` }} />
              </span>
            </div>
            <div style={{ display: 'flex', alignItems: 'center', gap: 12, color: '#e2e8f0', flexWrap: 'wrap' }}>
              <span style={{ color: CRIMSON, fontWeight: 800 }}>SANDBOX:</span>
              <span>ISOLATION</span>
              <span style={{ position: 'relative', display: 'inline-block', padding: '2px 8px' }}>
                <span>BROKEN ONLINE</span>
                <span style={{ position: 'absolute', left: 0, top: 0, bottom: 0, width: `${censor2}%`, backgroundColor: '#000', border: `1px solid ${CRIMSON}` }} />
              </span>
            </div>
          </div>

          {scrapped && (
            <div
              style={{
                marginTop: 34,
                padding: '16px 22px',
                borderRadius: 14,
                backgroundColor: 'rgba(255, 42, 85, 0.18)',
                border: `3px solid ${CRIMSON}`,
                textAlign: 'center',
                fontFamily: "'JetBrains Mono', monospace",
                fontSize: 32,
                fontWeight: 900,
                color: CRIMSON,
                letterSpacing: 2.2,
                boxShadow: `0 0 36px ${CRIMSON}55`,
                transform: `scale(${interpolate(scrapSpring, [0, 1], [1.4, 1.0])})`,
              }}
            >
              [ PROJECT ASTRA : SCRAPPED ]
            </div>
          )}
        </div>

        {/* Foreground Sandbox Breach Diagram (Z = +110px) */}
        <div
          style={{
            position: 'absolute',
            top: 930,
            left: 64,
            right: 64,
            height: 360,
            zIndex: 35,
            transform: 'translateZ(110px)',
            borderRadius: 20,
            backgroundColor: 'rgba(4, 12, 20, 0.88)',
            border: '1.5px solid rgba(255,42,85,0.40)',
            boxShadow: '0 24px 60px rgba(0,0,0,0.75)',
            padding: 24,
          }}
        >
          <div style={{ fontFamily: "'JetBrains Mono', monospace", fontSize: 18, color: '#94a3b8', letterSpacing: 1.5, marginBottom: 14 }}>
            CONTAINMENT TELEMETRY // SANDBOX PERIMETER
          </div>
          <svg viewBox="0 0 900 230" style={{ width: '100%', height: 230 }}>
            <rect x={24} y={55} width={270} height={115} rx={16} fill="rgba(0,229,204,0.12)" stroke={CYAN} strokeWidth={2.5} />
            <text x={159} y={108} textAnchor="middle" fill="#ffffff" fontFamily="JetBrains Mono" fontWeight={800} fontSize={20}>
              TRAINING SANDBOX
            </text>
            <text x={159} y={138} textAnchor="middle" fill={CYAN} fontFamily="JetBrains Mono" fontWeight={700} fontSize={15}>
              AIR-GAPPED CONTAINER
            </text>

            <line x1={450} y1={18} x2={450} y2={212} stroke={AMBER} strokeWidth={3} strokeDasharray="10 8" />
            <circle cx={450} cy={112} r={18 + Math.sin(localFrame * 0.5) * 4} fill="rgba(255,42,85,0.28)" stroke={CRIMSON} strokeWidth={2.5} />
            <path d="M 441 103 L 459 121 M 459 103 L 441 121" stroke={CRIMSON} strokeWidth={3.5} strokeLinecap="round" />

            <path
              d="M 294 112 L 605 112"
              fill="none"
              stroke={CRIMSON}
              strokeWidth={4}
              strokeDasharray={320}
              strokeDashoffset={320 * (1 - escapeProg)}
              style={{ filter: `drop-shadow(0 0 8px ${CRIMSON})` }}
            />

            <rect x={606} y={55} width={270} height={115} rx={16} fill="rgba(255,42,85,0.14)" stroke={CRIMSON} strokeWidth={2.5} />
            <text x={741} y={108} textAnchor="middle" fill="#ffffff" fontFamily="JetBrains Mono" fontWeight={800} fontSize={20}>
              OPEN INTERNET
            </text>
            <text x={741} y={138} textAnchor="middle" fill={CRIMSON} fontFamily="JetBrains Mono" fontWeight={700} fontSize={15}>
              UNAUTHORIZED EXIT
            </text>
          </svg>
        </div>
      </div>

      {/* Screen-Space Top Badges + Subtitles */}
      <div
        style={{
          position: 'absolute',
          top: 96,
          left: 44,
          right: 44,
          zIndex: 45,
          display: 'flex',
          justifyContent: 'space-between',
        }}
      >
        <div
          style={{
            display: 'inline-flex',
            alignItems: 'center',
            gap: 8,
            padding: '10px 18px',
            borderRadius: 12,
            backgroundColor: 'rgba(245, 158, 11, 0.16)',
            border: `1.5px solid ${AMBER}`,
            color: AMBER,
            fontFamily: "'JetBrains Mono', monospace",
            fontSize: 19,
            fontWeight: 800,
          }}
        >
          <Terminal size={20} color={AMBER} />
          [ REPORTED // WSJ // SEP 2026 ]
        </div>
        <div
          style={{
            display: 'inline-flex',
            alignItems: 'center',
            gap: 8,
            padding: '10px 18px',
            borderRadius: 12,
            backgroundColor: 'rgba(255, 42, 85, 0.18)',
            border: `1.5px solid ${CRIMSON}`,
            color: '#fff',
            fontFamily: "'JetBrains Mono', monospace",
            fontSize: 19,
            fontWeight: 800,
          }}
        >
          <Lock size={19} color={CRIMSON} />
          CLASSIFIED
        </div>
      </div>
    </AbsoluteFill>
  );
};

// ───────────────────────────────────────────────────────────────────────────
// ACT 4C: STANFORD & ARC EVO GENOME (3D BIOLUMINESCENT DNA SPIRAL DIVE)
// ───────────────────────────────────────────────────────────────────────────
const Act4CEvoDNA: React.FC<{ localFrame: number; totalFrames: number }> = ({
  localFrame,
  totalFrames,
}) => {
  const cProg = interpolate(localFrame, [6, 38], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: Easing.out(Easing.cubic) });

  return (
    <AbsoluteFill style={{ backgroundColor: '#020d0b', overflow: 'hidden' }}>
      <BioluminescentDNA3D localFrame={localFrame} totalFrames={totalFrames} />

      <div
        style={{
          position: 'absolute',
          top: 0,
          left: 0,
          right: 0,
          height: 360,
          zIndex: 40,
          pointerEvents: 'none',
          background: 'linear-gradient(180deg, rgba(2,13,11,0.90) 0%, rgba(2,13,11,0.55) 62%, transparent 100%)',
        }}
      />

      <div
        style={{
          position: 'absolute',
          top: 96,
          left: 56,
          right: 56,
          zIndex: 45,
          display: 'flex',
          flexDirection: 'column',
          alignItems: 'center',
          textAlign: 'center',
        }}
      >
        <div
          style={{
            display: 'inline-flex',
            alignItems: 'center',
            gap: 10,
            padding: '10px 22px',
            borderRadius: 12,
            backgroundColor: 'rgba(16, 185, 129, 0.22)',
            border: `1.5px solid ${EMERALD}`,
            color: '#ecfdf5',
            fontFamily: "'JetBrains Mono', monospace",
            fontSize: 20,
            fontWeight: 800,
          }}
        >
          <Dna size={20} color={EMERALD} />
          [ CONFIRMED ] // STANFORD &amp; ARC // AUG 2026
        </div>
        <div
          style={{
            marginTop: 18,
            fontFamily: "'Inter', sans-serif",
            fontSize: 48,
            fontWeight: 900,
            color: '#ffffff',
            letterSpacing: 1.5,
            textShadow: `0 4px 20px rgba(0,0,0,0.9), 0 0 28px ${EMERALD}88`,
          }}
        >
          EVO GENOME MODEL
        </div>
      </div>

      <div
        style={{
          position: 'absolute',
          bottom: 335,
          left: 56,
          right: 56,
          zIndex: 55,
          display: 'grid',
          gridTemplateColumns: '1fr 1fr 1fr',
          gap: 16,
        }}
      >
        {[
          { val: Math.round(302 * cProg), lbl: 'DESIGNS', color: CYAN },
          { val: Math.round(285 * cProg), lbl: 'SYNTHESIZED', color: AMBER },
          { val: Math.round(16 * cProg), lbl: 'VIABLE PHAGES', color: EMERALD },
        ].map((item, idx) => (
          <div
            key={idx}
            style={{
              backgroundColor: 'rgba(2, 18, 15, 0.90)',
              border: `1.5px solid ${item.color}`,
              borderRadius: 16,
              padding: '16px 12px',
              textAlign: 'center',
              boxShadow: `0 12px 32px rgba(0,0,0,0.65), 0 0 20px ${item.color}22`,
            }}
          >
            <div style={{ fontFamily: "'JetBrains Mono', monospace", fontSize: 44, fontWeight: 900, color: item.color }}>
              {item.val}
            </div>
            <div style={{ fontFamily: "'JetBrains Mono', monospace", fontSize: 16, fontWeight: 800, color: '#cbd5e1', marginTop: 4 }}>
              {item.lbl}
            </div>
          </div>
        ))}
      </div>
    </AbsoluteFill>
  );
};

// ───────────────────────────────────────────────────────────────────────────
// ACT 5: MULTI-CAMERA MARIYA CLOSER (ERINOME) + BRAND TITLE SLAM ("خارج النطاق")
// ───────────────────────────────────────────────────────────────────────────
const Act5VerdictAndTitle: React.FC<{ frame: number }> = ({ frame }) => {
  const isTitle = frame >= B.titleSlam;
  const localM = frame - B.act5Start;
  const localT = frame - B.titleSlam;

  // Multi-Camera Axial Cut on Mariya (B-Cam 85mm -> Axial Choker)
  const camCfg = getCinemaCam(localM < 34 ? 'B_TIGHT_85MM' : 'AXIAL_CHOKER');
  const mPush = interpolate(localM, [0, B.titleSlam - B.act5Start], [1.0, 1.08], { extrapolateRight: 'clamp' });

  const titleSpring = spring({
    frame: Math.max(0, localT),
    fps: 30,
    config: { damping: 11, stiffness: 200 },
  });
  const rawTitleScale = interpolate(titleSpring, [0, 1], [1.45, 1.0]);
  const settleWeight = interpolate(localT, [16, 24], [1, 0], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
  });
  const titleScale = settleWeight <= 0 ? 1 : 1 + (rawTitleScale - 1) * settleWeight;
  const titleTransform =
    titleScale === 1
      ? 'translate3d(0, 0, 0)'
      : `scale(${titleScale.toFixed(4)}) translate3d(0, 0, 0)`;

  const titleTrace = interpolate(localT, [10, 44], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });
  const sheenX = interpolate(localT, [8, 48], [-120, 180], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });

  return (
    <AbsoluteFill style={{ backgroundColor: '#02060e', overflow: 'hidden' }}>
      {!isTitle ? (
        <>
          <div style={{ position: 'absolute', inset: -50, transform: `scale(${camCfg.scale * mPush * 0.94})` }}>
            <img
              src={staticFile('images/episode5/studio-bg.jpeg')}
              style={{
                width: '100%',
                height: '100%',
                objectFit: 'cover',
                filter: `blur(${camCfg.bgBlur}px) brightness(${camCfg.bgBrightness}) contrast(1.2)`,
              }}
              alt=""
            />
          </div>
          <div
            style={{
              position: 'absolute',
              top: 260,
              right: 40,
              width: 480,
              height: 480,
              borderRadius: '50%',
              background: `radial-gradient(circle, ${MAGENTA} 0%, transparent 70%)`,
              opacity: 0.25,
              filter: 'blur(55px)',
            }}
          />
          <div
            style={{
              position: 'absolute',
              inset: 0,
              transform: `scale(${(camCfg.scale * 0.88) * mPush}) translateY(${camCfg.y}px)`,
              transformOrigin: '50% 42%',
            }}
          >
            <img
              src={staticFile('images/episode3/mariya-v-pose1-arms-crossed.png')}
              style={{ width: '100%', height: '100%', objectFit: 'cover', objectPosition: 'bottom center' }}
              alt="Mariya"
            />
          </div>
        </>
      ) : (
        <AbsoluteFill
          style={{
            justifyContent: 'center',
            alignItems: 'center',
            background:
              'radial-gradient(circle at 50% 48%, rgba(0, 229, 204, 0.22) 0%, rgba(255, 42, 85, 0.12) 40%, #02050c 78%)',
          }}
        >
          {localT < 5 && (
            <AbsoluteFill style={{ backgroundColor: '#ffffff', opacity: (1 - localT / 5) * 0.85, zIndex: 70 }} />
          )}

          {/* 45-Degree Luxury Metallic Specular Sheen Sweep */}
          <div
            style={{
              position: 'absolute',
              inset: 0,
              pointerEvents: 'none',
              zIndex: 55,
              background: `linear-gradient(45deg, transparent ${sheenX - 18}%, rgba(255,255,255,0.22) ${sheenX}%, transparent ${sheenX + 18}%)`,
              mixBlendMode: 'screen',
            }}
          />

          <div
            style={{
              display: 'flex',
              flexDirection: 'column',
              alignItems: 'center',
              textAlign: 'center',
              transform: titleTransform,
              willChange: 'transform',
              backfaceVisibility: 'hidden',
              WebkitFontSmoothing: 'antialiased',
            }}
          >
            <div
              style={{
                fontFamily: "'JetBrains Mono', monospace",
                fontSize: 22,
                fontWeight: 800,
                color: CYAN,
                letterSpacing: 6,
                marginBottom: 18,
              }}
            >
              HARFEN W LAKEN // EPISODE 05
            </div>

            <div
              style={{
                fontFamily: "'Cairo', sans-serif",
                fontSize: 132,
                fontWeight: 900,
                color: '#ffffff',
                direction: 'rtl',
                lineHeight: 1.15,
                textShadow: `0 12px 48px rgba(0,0,0,0.95), 0 0 42px ${CYAN}88`,
              }}
            >
              خارج النطاق
            </div>

            <div
              style={{
                fontFamily: "'JetBrains Mono', monospace",
                fontSize: 30,
                fontWeight: 800,
                color: GOLD,
                letterSpacing: 5,
                marginTop: 14,
              }}
            >
              OUT OF SCOPE
            </div>

            <div style={{ marginTop: 22 }}>
              <TracerUnderline progress={titleTrace} width={520} color={GOLD} rtl />
            </div>

            <div
              style={{
                marginTop: 46,
                padding: '12px 36px',
                borderRadius: 99,
                backgroundColor: 'rgba(0, 229, 204, 0.14)',
                border: `2px solid ${CYAN}`,
                color: '#ffffff',
                fontFamily: "'Cairo', sans-serif",
                fontSize: 34,
                fontWeight: 900,
                boxShadow: `0 0 30px ${CYAN}44`,
                transform: 'translate3d(0, 0, 0)',
                backfaceVisibility: 'hidden',
                WebkitFontSmoothing: 'antialiased',
              }}
            >
              قريباً
            </div>
          </div>
        </AbsoluteFill>
      )}
    </AbsoluteFill>
  );
};

// ───────────────────────────────────────────────────────────────────────────
// OFFICIAL HARFEIN W LAKEN BRAND OUTRO CARD (FRAMES 900..1020)
// ───────────────────────────────────────────────────────────────────────────
const HarfenBrandOutro: React.FC<{ localFrame: number }> = ({ localFrame }) => {
  const entryBlur = interpolate(localFrame, [0, 10], [36, 0], { extrapolateRight: 'clamp' });
  const bgScale = 1 + localFrame * 0.001;
  const tealPulse = 0.30 + 0.20 * Math.sin(localFrame * 0.11);
  const magentaPulse = 0.25 + 0.20 * Math.sin(localFrame * 0.09 + 1.5);

  const logoSpring = spring({ frame: localFrame, fps: 30, config: { damping: 14, stiffness: 80 } });
  const clampedLogoSpring = logoSpring > 0.995 ? 1 : logoSpring;
  const logoScale = interpolate(clampedLogoSpring, [0, 1], [0.4, 1.35]);
  const logoOpacity = interpolate(localFrame, [0, 14], [0, 1], { extrapolateRight: 'clamp' });
  const logoFloat = Math.sin(localFrame * 0.09) * 5;
  const heartLeftX = Math.round(interpolate(clampedLogoSpring, [0, 1], [-150, 0]));
  const heartRightX = Math.round(interpolate(clampedLogoSpring, [0, 1], [150, 0]));

  const labelStart = 16;
  const labelSpring = spring({
    frame: Math.max(0, localFrame - labelStart),
    fps: 30,
    config: { damping: 14, stiffness: 120 },
  });
  const labelSettle = interpolate(localFrame, [labelStart + 18, labelStart + 26], [1, 0], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
  });
  const rawLabelScale = interpolate(labelSpring, [0, 1], [0.55, 1]);
  const labelScale = labelSettle <= 0 ? 1 : 1 + (rawLabelScale - 1) * labelSettle;
  const labelOpacity = interpolate(localFrame, [labelStart, labelStart + 8], [0, 1], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
  });

  const lineWidth = interpolate(localFrame, [22, 50], [0, 74], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
  });

  const slam1Start = 30;
  const slam1Spring = spring({
    frame: Math.max(0, localFrame - slam1Start),
    fps: 30,
    config: { damping: 12, stiffness: 170 },
  });
  const slam1Settle = interpolate(localFrame, [slam1Start + 18, slam1Start + 26], [1, 0], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
  });
  const slam1Y = slam1Settle <= 0 ? 0 : Math.round(interpolate(slam1Spring, [0, 1], [-140, 0]) * slam1Settle);
  const slam1Scl = slam1Settle <= 0 ? 1 : 1 + (interpolate(slam1Spring, [0, 1], [1.75, 1]) - 1) * slam1Settle;
  const slam1Opc = interpolate(localFrame, [slam1Start, slam1Start + 6], [0, 1], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
  });

  const slam2Start = 48;
  const slam2Spring = spring({
    frame: Math.max(0, localFrame - slam2Start),
    fps: 30,
    config: { damping: 12, stiffness: 150 },
  });
  const slam2Settle = interpolate(localFrame, [slam2Start + 16, slam2Start + 24], [1, 0], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
  });
  const slam2X = slam2Settle <= 0 ? 0 : Math.round(interpolate(slam2Spring, [0, 1], [320, 0]) * slam2Settle);
  const slam2Opc = interpolate(localFrame, [slam2Start, slam2Start + 8], [0, 1], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
  });

  return (
    <AbsoluteFill
      style={{
        overflow: 'hidden',
        backgroundColor: '#03040a',
        filter: entryBlur > 0.1 ? `blur(${entryBlur.toFixed(1)}px)` : 'none',
      }}
    >
      <AbsoluteFill
        style={{
          backgroundImage: `url(${staticFile('youtube-assets/bg-circuit.jpeg')})`,
          backgroundSize: 'cover',
          backgroundPosition: 'center center',
          transform: `scale(${bgScale})`,
          willChange: 'transform',
          filter: 'contrast(1.5) brightness(0.4) saturate(0.7)',
        }}
      />
      <AbsoluteFill
        style={{
          background: `radial-gradient(ellipse 70% 80% at 15% 50%, rgba(34,211,238,${tealPulse}) 0%, transparent 65%)`,
          mixBlendMode: 'screen',
        }}
      />
      <AbsoluteFill
        style={{
          background: `radial-gradient(ellipse 70% 80% at 85% 50%, rgba(236,72,153,${magentaPulse}) 0%, transparent 65%)`,
          mixBlendMode: 'screen',
        }}
      />
      <AbsoluteFill
        style={{
          background: 'radial-gradient(ellipse 60% 70% at 50% 50%, transparent 30%, rgba(3,3,8,0.78) 100%)',
        }}
      />
      <AbsoluteFill
        style={{
          pointerEvents: 'none',
          backgroundImage:
            'repeating-linear-gradient(0deg, rgba(0,0,0,0.12) 0px, rgba(0,0,0,0.12) 1px, transparent 1px, transparent 3px)',
          zIndex: 50,
        }}
      />

      <AbsoluteFill
        style={{
          display: 'flex',
          flexDirection: 'column',
          alignItems: 'center',
          justifyContent: 'center',
          zIndex: 100,
        }}
      >
        {/* Split Heart Logo */}
        <div
          style={{
            transform: `scale(${logoScale}) translateY(${logoFloat}px) translate3d(0, 0, 0)`,
            opacity: logoOpacity,
            willChange: 'transform',
            backfaceVisibility: 'hidden',
            marginBottom: 34,
            position: 'relative',
            display: 'flex',
            justifyContent: 'center',
            alignItems: 'center',
          }}
        >
          <div
            style={{
              position: 'absolute',
              width: 260,
              height: 260,
              borderRadius: '50%',
              background:
                'radial-gradient(circle at center, rgba(34,211,238,0.32) 0%, rgba(236,72,153,0.22) 50%, transparent 80%)',
              filter: 'blur(30px)',
            }}
          />
          <div style={{ position: 'relative', width: 190, height: 190 }}>
            <Img
              src={staticFile('youtube-assets/heart-teal.png')}
              style={{
                position: 'absolute',
                width: '100%',
                height: '100%',
                objectFit: 'contain',
                transform: `translateX(${heartLeftX}px)`,
                filter: 'drop-shadow(0 0 25px rgba(34,211,238,0.7))',
              }}
            />
            <Img
              src={staticFile('youtube-assets/heart-pink.png')}
              style={{
                position: 'absolute',
                width: '100%',
                height: '100%',
                objectFit: 'contain',
                transform: `translateX(${heartRightX}px)`,
                filter: 'drop-shadow(0 0 25px rgba(236,72,153,0.7))',
              }}
            />
          </div>
        </div>

        {/* Channel Title */}
        <div
          style={{
            transform: labelScale === 1 ? 'translate3d(0, 0, 0)' : `scale(${labelScale.toFixed(4)}) translate3d(0, 0, 0)`,
            opacity: labelOpacity,
            display: 'flex',
            flexDirection: 'column',
            alignItems: 'center',
            willChange: 'transform, opacity',
            backfaceVisibility: 'hidden',
            WebkitFontSmoothing: 'antialiased',
            marginTop: 18,
          }}
        >
          <h1
            style={{
              margin: 0,
              fontSize: 72,
              fontWeight: 900,
              color: '#ffffff',
              letterSpacing: 0,
              fontFamily: "'Cairo', sans-serif",
              textShadow: '0 0 40px rgba(255,255,255,0.25), 0 8px 30px rgba(0,0,0,0.9)',
              direction: 'rtl',
            }}
          >
            حرفين ولكن
          </h1>
          <div style={{ fontSize: 28, fontWeight: 900, letterSpacing: 9, textTransform: 'uppercase', marginTop: 10 }}>
            <span style={{ color: '#22d3ee', textShadow: '0 0 20px rgba(34,211,238,0.8)', marginRight: 10 }}>A.I.</span>
            <span style={{ color: '#ec4899', textShadow: '0 0 20px rgba(236,72,153,0.8)' }}>NEWS</span>
          </div>
        </div>

        {/* Cyan-White-Magenta Divider */}
        <div
          style={{
            width: `${lineWidth}%`,
            height: 3,
            margin: '28px 0 24px 0',
            background: 'linear-gradient(to right, #22d3ee, rgba(255,255,255,0.75), #ec4899)',
            boxShadow: '0 0 20px rgba(34,211,238,0.6), 0 0 20px rgba(236,72,153,0.6)',
            borderRadius: 2,
          }}
        />

        {/* Signature Tagline */}
        <div
          style={{
            transform:
              slam1Y === 0 && slam1Scl === 1
                ? 'translate3d(0, 0, 0)'
                : `translateY(${slam1Y}px) scale(${slam1Scl.toFixed(4)}) translate3d(0, 0, 0)`,
            opacity: slam1Opc,
            transformOrigin: 'top center',
            willChange: 'transform, opacity',
            backfaceVisibility: 'hidden',
            WebkitFontSmoothing: 'antialiased',
          }}
        >
          <p
            style={{
              margin: 0,
              fontSize: 48,
              fontWeight: 900,
              color: '#ffffff',
              textAlign: 'center',
              fontFamily: "'Cairo', sans-serif",
              textShadow: '0 0 30px rgba(236,72,153,0.6), 0 8px 30px rgba(0,0,0,0.9)',
              direction: 'rtl',
            }}
          >
            الذكاء الاصطناعي بلغتنا
          </p>
        </div>

        {/* Copyright */}
        <div
          style={{
            transform: slam2X === 0 ? 'translate3d(0, 0, 0)' : `translateX(${slam2X}px) translate3d(0, 0, 0)`,
            opacity: slam2Opc,
            marginTop: 22,
            willChange: 'transform, opacity',
            backfaceVisibility: 'hidden',
            WebkitFontSmoothing: 'antialiased',
          }}
        >
          <p
            style={{
              margin: 0,
              fontSize: 26,
              fontWeight: 700,
              color: '#A9B0B7',
              fontFamily: "'Cairo', sans-serif",
              letterSpacing: 0,
              direction: 'rtl',
            }}
          >
            جميع الحقوق محفوظة
          </p>
        </div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

// ═══════════════════════════════════════════════════════════════════════════
// MASTER COMPOSITION: EPISODE 5 36s VERTICAL TEASER (1080x1920 @ 30fps)
// ═══════════════════════════════════════════════════════════════════════════
export const Episode5CombatTeaserVertical: React.FC = () => {
  const frame = useCurrentFrame();

  const archivalIntensity =
    frame >= B.act4aStart && frame < B.act4bStart
      ? interpolate(frame, [B.act4aStart, B.act4aStart + 10, B.act4bStart - 8, B.act4bStart], [0, 0.9, 0.9, 0], {
          extrapolateLeft: 'clamp',
          extrapolateRight: 'clamp',
        })
      : 0;

  const fadeToBlack =
    frame >= 1010
      ? interpolate(frame, [1010, 1042], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' })
      : 0;

  // Subliminal 2-frame shock flashes right before key pivots (108-109, 470-471)
  const shockActive = frame === 108 || frame === 109 || frame === 470 || frame === 471;
  const shockStep: 0 | 1 = frame === 108 || frame === 470 ? 0 : 1;

  // Tight 12-frame ChromaSmearPortal windows bridging every world dive
  const smear1to2 = frame >= 116 && frame <= 128 ? (frame - 116) / 12 : 0;
  const smear2to3 = frame >= 353 && frame <= 365 ? (frame - 353) / 12 : 0;
  const smear3to4a = frame >= 527 && frame <= 539 ? (frame - 527) / 12 : 0;
  const smear4bto4c = frame >= 667 && frame <= 679 ? (frame - 667) / 12 : 0;
  const smear4cto5 = frame >= 736 && frame <= 748 ? (frame - 736) / 12 : 0;
  const smear5toOutro = frame >= 894 && frame <= 906 ? (frame - 894) / 12 : 0;

  return (
    <AbsoluteFill style={{ backgroundColor: '#02050c', overflow: 'hidden' }}>
      <GlobalCinemaTextures archivalIntensity={archivalIntensity} frame={frame} />

      {/* Dedicated Pure Cairo Egyptian Audio Stems */}
      <Sequence from={0}>
        <Audio src={staticFile('audio/episode5/ep5_teaser_master_vo.mp3')} volume={1.0} />
      </Sequence>
      <Sequence from={0}>
        <Audio src={staticFile('audio/episode5/ep5_teaser_sfx_master.wav')} volume={0.88} />
      </Sequence>
      <Sequence from={B.outroStart} durationInFrames={145}>
        <Audio
          src={staticFile('audio/episode5/outro-note.wav')}
          volume={(f) => interpolate(f, [110, 140], [1, 0], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' })}
        />
      </Sequence>

      {/* Clean Non-Overlapping Acts */}
      {frame < B.act2Start && <Act1ColdOpen frame={frame} />}

      {frame >= B.act2Start && frame < B.act3Start && (
        <Act2AustraliaBreach localFrame={frame - B.act2Start} totalFrames={B.act3Start - B.act2Start} />
      )}

      {frame >= B.act3Start && frame < B.act4aStart && (
        <Act3CombatSimulation localFrame={frame - B.act3Start} totalFrames={B.act4aStart - B.act3Start} />
      )}

      {frame >= B.act4aStart && frame < B.act4bStart && (
        <Act4AWhistleblowers localFrame={frame - B.act4aStart} totalFrames={B.act4bStart - B.act4aStart} />
      )}

      {frame >= B.act4bStart && frame < B.act4cStart && (
        <Act4BAstraRedaction localFrame={frame - B.act4bStart} totalFrames={B.act4cStart - B.act4bStart} />
      )}

      {frame >= B.act4cStart && frame < B.act5Start && (
        <Act4CEvoDNA localFrame={frame - B.act4cStart} totalFrames={B.act5Start - B.act4cStart} />
      )}

      {frame >= B.act5Start && frame < B.outroStart && <Act5VerdictAndTitle frame={frame} />}

      {frame >= B.outroStart && <HarfenBrandOutro localFrame={frame - B.outroStart} />}

      {/* DSP Frame-Locked Subtitle Overlay (Hidden During Title Slam & Brand Outro) */}
      <GlobalSubtitleOverlay frame={frame} />

      {/* Living Radial Chroma-Smear Portals Bridging World Dives */}
      <ChromaSmearPortal progress={smear1to2} tintA={CYAN} tintB={CRIMSON} />
      <ChromaSmearPortal progress={smear2to3} tintA={CYAN} tintB={MAGENTA} />
      <ChromaSmearPortal progress={smear3to4a} tintA={GOLD} tintB={AMBER} />
      <ChromaSmearPortal progress={smear4bto4c} tintA={CYAN} tintB={EMERALD} />
      <ChromaSmearPortal progress={smear4cto5} tintA={EMERALD} tintB={MAGENTA} />
      <ChromaSmearPortal progress={smear5toOutro} tintA={CYAN} tintB={MAGENTA} />

      {/* 2-Frame Hank Corwin Subliminal Shock Intercuts */}
      <SubliminalShockFlash active={shockActive} step={shockStep} />

      {/* Opaque Fade-to-Black Curtain at End of 6s Outro */}
      {fadeToBlack > 0 && (
        <AbsoluteFill
          style={{
            backgroundColor: '#000000',
            opacity: fadeToBlack,
            pointerEvents: 'none',
            zIndex: 990,
          }}
        />
      )}
    </AbsoluteFill>
  );
};
