import React, { useLayoutEffect, useMemo, useRef } from 'react';
import { ThreeCanvas } from '@remotion/three';
import { useThree } from '@react-three/fiber';
import { AbsoluteFill, Easing, interpolate, useCurrentFrame, useVideoConfig } from 'remotion';
import * as THREE from 'three';

/**
 * REUSABLE CENTER-OUTWARD LIQUID SMEAR-MORPH SHADER (FaaFlow.ai Kinetic-Chic Spec B)
 * ----------------------------------------------------------------------------------
 * Designed to live STRICTLY BEHIND crisp 2D hosts, PNG cutouts, or 3D cards (zIndex <= 10).
 * Never flashes over the foreground subject: instead, each audio-synced beat spawns a
 * viscous domain-warped fluid color pool that blooms outward from `origin` (default center),
 * organically displacing the previous background color along turbulent FBM liquid ridges.
 */

export interface AuraBeat {
  /** Frame when this color pool begins expanding outward from center (sync -1f ahead of audio peak) */
  frame: number;
  /** Primary background liquid color hex (e.g. '#09525E' or '#F2BFC4') */
  color: string;
  /** Luminous viscous wavefront rim accent hex (defaults to brighter tint of `color`) */
  accentColor?: string;
  /** Expansion duration in frames across full canvas (default: 18f) */
  durationFrames?: number;
  /** Domain-warp liquid tendril distortion strength 0.1..1.2 (default: 0.48) */
  smearIntensity?: number;
}

export const AURA_PALETTES = {
  FAAFLOW_PASTEL: {
    roseQuartz: '#F2BFC4',
    almondCream: '#F7EFE4',
    sageGreen: '#9BAA67',
    dustyLilac: '#CAA5AC',
    warmSlate: '#AAA09E',
    accentPearl: '#FFFFFF',
    accentMint: '#D4E2D4',
    accentApricot: '#FDE2D2',
  },
  HARFEN_DARK_CYBER: {
    obsidian: '#040A16',
    cyberCyan: '#09525E',
    cyberCyanRim: '#00E5CC',
    amberAudit: '#5C3408',
    amberRim: '#FFD700',
    crimsonAlert: '#5E0D24',
    crimsonRim: '#FF2A55',
    brandMagenta: '#4F0A38',
    magentaRim: '#FF007A',
  },
  ETHOS_ARCHIVAL: {
    darkEspresso: '#110B07',
    agedParchment: '#593B1F',
    ochre: '#7A5117',
    deepSlate: '#102030',
    amberRim: '#D9A05B',
  },
} as const;

export interface FaaFlowLiquidAuraProps {
  /** Ordered or unordered list of beat color transitions */
  beats: AuraBeat[];
  /** Normalized UV origin [x, y] (0..1, default [0.5, 0.52] directly behind centered card/host) */
  origin?: [number, number];
  /** Override Remotion frame (useful when driving from a parent localFrame) */
  frameOverride?: number;
  /** Ambient continuous liquid swirl speed (default: 0.45) */
  flowSpeed?: number;
  /** Subtle 4K anti-banding dither grain (default: 0.022) */
  grainIntensity?: number;
  /** Edge darkening vignette 0..1 (default: 0.35 for dark studio, 0.06 for bright pastel) */
  vignette?: number;
  /** Global smear multiplier across all beats (default: 1.0) */
  smearScale?: number;
  /** Layer stacking index (keep <= 10 so host/cards stay razor sharp in front) */
  zIndex?: number;
}

const VERTEX_SHADER = /* glsl */ `
varying vec2 vUv;
void main() {
  vUv = uv;
  gl_Position = vec4(position.xy, 0.0, 1.0);
}
`;

const FRAGMENT_SHADER = /* glsl */ `
precision highp float;

varying vec2 vUv;

uniform vec2 uResolution;
uniform vec2 uOrigin;
uniform float uTime;
uniform float uProgress;
uniform float uSmear;
uniform float uGrain;
uniform float uVignette;
uniform vec3 uPrevColor;
uniform vec3 uCurrColor;
uniform vec3 uAccentColor;

// Fast deterministic 2D hash & smooth value noise
float hash21(vec2 p) {
  p = fract(p * vec2(123.34, 456.21));
  p += dot(p, p + 45.32);
  return fract(p.x * p.y);
}

float vnoise(vec2 p) {
  vec2 i = floor(p);
  vec2 f = fract(p);
  vec2 u = f * f * (3.0 - 2.0 * f);
  float a = hash21(i);
  float b = hash21(i + vec2(1.0, 0.0));
  float c = hash21(i + vec2(0.0, 1.0));
  float d = hash21(i + vec2(1.0, 1.0));
  return mix(mix(a, b, u.x), mix(c, d, u.x), u.y);
}

float fbm(vec2 p) {
  float v = 0.0;
  float amp = 0.5;
  mat2 rot = mat2(0.80, 0.60, -0.60, 0.80);
  for (int i = 0; i < 4; i++) {
    v += amp * vnoise(p);
    p = rot * p * 2.03 + vec2(1.7, 9.2);
    amp *= 0.5;
  }
  return v;
}

void main() {
  float aspect = uResolution.x / max(uResolution.y, 1.0);
  vec2 p = vUv - uOrigin;
  p.x *= aspect;

  // Center-outward radial coordinate + domain-warped FBM liquid flow
  float radialDist = length(p);
  vec2 angleDir = p / max(radialDist, 0.0001);

  vec2 q = vec2(
    fbm(p * 2.35 + vec2(uTime * 0.22, -uTime * 0.16)),
    fbm(p * 2.35 + vec2(-uTime * 0.18 + 5.2, uTime * 0.24 + 1.3))
  );
  vec2 r = vec2(
    fbm(p * 3.1 + 1.85 * q + vec2(uTime * 0.15, 2.8)),
    fbm(p * 3.1 + 1.85 * q + vec2(8.3, -uTime * 0.20))
  );
  float silkField = fbm(p * 2.1 + 1.55 * r);

  // Exact diagonal distance to farthest corner in aspect-corrected space + warp margin
  float maxCorner = length(vec2(max(uOrigin.x, 1.0 - uOrigin.x) * aspect, max(uOrigin.y, 1.0 - uOrigin.y))) + 0.18;

  // Outward smear warp pushes vivid organic liquid ink lobes ahead of the expanding wavefront
  float waveEnv = sin(clamp(uProgress, 0.0, 1.0) * 3.14159);
  float lobeWarp = (silkField - 0.5) * (uSmear * 0.62) * (0.35 + 0.65 * waveEnv);
  float directionalTendril = dot(angleDir, (r - 0.5)) * (uSmear * 0.34);
  float warpedDist = radialDist - lobeWarp - directionalTendril;

  float frontRadius = mix(-0.14, maxCorner, clamp(uProgress, 0.0, 1.0));
  float edgeWidth = mix(0.045, 0.11, clamp(uSmear * 0.55, 0.0, 1.0));
  float mask = 1.0 - smoothstep(frontRadius - edgeWidth, frontRadius + edgeWidth, warpedDist);

  // Living viscous silk swirl inside both previous & current pools
  float prevMarble = (q.x - 0.5) * 0.18;
  float currMarble = (r.y - 0.5) * 0.24;
  vec3 basePrev = clamp(uPrevColor * (1.0 + prevMarble) + uAccentColor * max(0.0, silkField - 0.62) * 0.10, 0.0, 1.0);
  vec3 baseCurr = clamp(uCurrColor * (1.0 + currMarble) + uAccentColor * max(0.0, silkField - 0.50) * 0.32, 0.0, 1.0);

  vec3 col = mix(basePrev, baseCurr, mask);

  // Luminous viscous smear-front glow riding along the expanding liquid boundary
  float frontier = exp(-pow((warpedDist - frontRadius) / (edgeWidth * 1.15), 2.0));
  col = mix(col, max(col, uAccentColor), frontier * waveEnv * 0.62);

  // Soft studio center lift & outer vignette
  float centerAura = exp(-radialDist * radialDist * 2.8) * 0.08;
  col += uAccentColor * centerAura;

  vec2 vigUv = (vUv - 0.5) * vec2(aspect, 1.0);
  float vig = smoothstep(0.35, 1.25, length(vigUv));
  col *= 1.0 - vig * uVignette;

  // Deterministic 4K anti-banding film dither
  float grain = (hash21(gl_FragCoord.xy + fract(uTime * 17.3) * 100.0) - 0.5) * uGrain;
  col = clamp(col + grain, 0.0, 1.0);

  gl_FragColor = vec4(col, 1.0);
}
`;

interface ResolvedBeatState {
  prevColor: string;
  currColor: string;
  accentColor: string;
  progress: number;
  smear: number;
}

function resolveBeatState(beats: AuraBeat[], frame: number, smearScale: number): ResolvedBeatState {
  if (!beats.length) {
    return {
      prevColor: AURA_PALETTES.HARFEN_DARK_CYBER.obsidian,
      currColor: AURA_PALETTES.HARFEN_DARK_CYBER.obsidian,
      accentColor: AURA_PALETTES.HARFEN_DARK_CYBER.cyberCyanRim,
      progress: 1,
      smear: 0.45 * smearScale,
    };
  }

  const sorted = [...beats].sort((a, b) => a.frame - b.frame);
  let activeIdx = 0;
  for (let i = 0; i < sorted.length; i++) {
    if (frame >= sorted[i].frame) {
      activeIdx = i;
    } else {
      break;
    }
  }

  const curr = sorted[activeIdx];
  const prev = activeIdx > 0 ? sorted[activeIdx - 1] : curr;
  const dur = Math.max(4, curr.durationFrames ?? 18);

  const rawProgress =
    activeIdx === 0 && frame <= curr.frame
      ? 1
      : interpolate(frame, [curr.frame, curr.frame + dur], [0, 1], {
          extrapolateLeft: 'clamp',
          extrapolateRight: 'clamp',
          easing: Easing.inOut(Easing.cubic),
        });

  return {
    prevColor: prev.color,
    currColor: curr.color,
    accentColor: curr.accentColor ?? curr.color,
    progress: rawProgress,
    smear: (curr.smearIntensity ?? 0.48) * smearScale,
  };
}

const AuraQuadMesh: React.FC<{
  width: number;
  height: number;
  origin: [number, number];
  time: number;
  state: ResolvedBeatState;
  grainIntensity: number;
  vignette: number;
}> = ({ width, height, origin, time, state, grainIntensity, vignette }) => {
  const { advance } = useThree();
  const matRef = useRef<THREE.ShaderMaterial>(null);

  const uniforms = useMemo(
    () => ({
      uResolution: { value: new THREE.Vector2(width, height) },
      uOrigin: { value: new THREE.Vector2(origin[0], 1 - origin[1]) },
      uTime: { value: time },
      uProgress: { value: state.progress },
      uSmear: { value: state.smear },
      uGrain: { value: grainIntensity },
      uVignette: { value: vignette },
      uPrevColor: { value: new THREE.Color(state.prevColor) },
      uCurrColor: { value: new THREE.Color(state.currColor) },
      uAccentColor: { value: new THREE.Color(state.accentColor) },
    }),
    [],
  );

  useLayoutEffect(() => {
    const m = matRef.current;
    if (!m) return;
    m.uniforms.uResolution.value.set(width, height);
    m.uniforms.uOrigin.value.set(origin[0], 1 - origin[1]);
    m.uniforms.uTime.value = time;
    m.uniforms.uProgress.value = state.progress;
    m.uniforms.uSmear.value = state.smear;
    m.uniforms.uGrain.value = grainIntensity;
    m.uniforms.uVignette.value = vignette;
    m.uniforms.uPrevColor.value.set(state.prevColor);
    m.uniforms.uCurrColor.value.set(state.currColor);
    m.uniforms.uAccentColor.value.set(state.accentColor);
    advance(performance.now());
  }, [width, height, origin, time, state, grainIntensity, vignette, advance]);

  return (
    <mesh frustumCulled={false}>
      <planeGeometry args={[2, 2]} />
      <shaderMaterial
        ref={matRef}
        vertexShader={VERTEX_SHADER}
        fragmentShader={FRAGMENT_SHADER}
        uniforms={uniforms}
        depthWrite={false}
        depthTest={false}
      />
    </mesh>
  );
};

export const FaaFlowLiquidAuraShader: React.FC<FaaFlowLiquidAuraProps> = ({
  beats,
  origin = [0.5, 0.52],
  frameOverride,
  flowSpeed = 0.45,
  grainIntensity = 0.022,
  vignette = 0.35,
  smearScale = 1.0,
  zIndex = 2,
}) => {
  const ctxFrame = useCurrentFrame();
  const { width, height, fps } = useVideoConfig();
  const frame = frameOverride ?? ctxFrame;
  const time = (frame / fps) * flowSpeed;
  const state = resolveBeatState(beats, frame, smearScale);

  return (
    <AbsoluteFill style={{ pointerEvents: 'none', zIndex }}>
      <ThreeCanvas
        width={width}
        height={height}
        gl={{ antialias: false, powerPreference: 'high-performance' }}
        camera={{ position: [0, 0, 1], fov: 45 }}
      >
        <AuraQuadMesh
          width={width}
          height={height}
          origin={origin}
          time={time}
          state={state}
          grainIntensity={grainIntensity}
          vignette={vignette}
        />
      </ThreeCanvas>
    </AbsoluteFill>
  );
};

// ───────────────────────────────────────────────────────────────────────────
// REUSABLE DEMO COMPOSITION (TESTS BOTH HARFEN CYBER & FAAFLOW PASTEL MODES)
// ───────────────────────────────────────────────────────────────────────────
export const FAAFLOW_AURA_PREVIEW_DURATION = 150;

const CYBER_BEATS: AuraBeat[] = [
  {
    frame: 0,
    color: AURA_PALETTES.HARFEN_DARK_CYBER.obsidian,
    accentColor: AURA_PALETTES.HARFEN_DARK_CYBER.cyberCyanRim,
    durationFrames: 16,
    smearIntensity: 0.45,
  },
  {
    frame: 16,
    color: AURA_PALETTES.HARFEN_DARK_CYBER.cyberCyan,
    accentColor: AURA_PALETTES.HARFEN_DARK_CYBER.cyberCyanRim,
    durationFrames: 22,
    smearIntensity: 0.58,
  },
  {
    frame: 44,
    color: AURA_PALETTES.HARFEN_DARK_CYBER.crimsonAlert,
    accentColor: AURA_PALETTES.HARFEN_DARK_CYBER.amberRim,
    durationFrames: 22,
    smearIntensity: 0.62,
  },
];

const PASTEL_BEATS: AuraBeat[] = [
  {
    frame: 75,
    color: AURA_PALETTES.FAAFLOW_PASTEL.roseQuartz,
    accentColor: AURA_PALETTES.FAAFLOW_PASTEL.almondCream,
    durationFrames: 16,
    smearIntensity: 0.45,
  },
  {
    frame: 92,
    color: AURA_PALETTES.FAAFLOW_PASTEL.sageGreen,
    accentColor: AURA_PALETTES.FAAFLOW_PASTEL.accentMint,
    durationFrames: 24,
    smearIntensity: 0.60,
  },
  {
    frame: 120,
    color: AURA_PALETTES.FAAFLOW_PASTEL.dustyLilac,
    accentColor: AURA_PALETTES.FAAFLOW_PASTEL.accentApricot,
    durationFrames: 22,
    smearIntensity: 0.55,
  },
];

export const FaaFlowAuraPreview: React.FC = () => {
  const frame = useCurrentFrame();
  const isPastel = frame >= 75;
  const cardHover = Math.sin(frame * 0.08) * 6;

  return (
    <AbsoluteFill style={{ backgroundColor: isPastel ? '#F7EFE4' : '#040A16', overflow: 'hidden' }}>
      <style>{`
        @import url('https://fonts.googleapis.com/css2?family=Cairo:wght@800;900&family=JetBrains+Mono:wght@700;800&display=swap');
      `}</style>

      {/* Center-Outward Liquid Smear Shader Strictly Behind Foreground Card */}
      <FaaFlowLiquidAuraShader
        beats={isPastel ? PASTEL_BEATS : CYBER_BEATS}
        origin={[0.5, 0.5]}
        vignette={isPastel ? 0.08 : 0.36}
        grainIntensity={0.022}
        zIndex={2}
      />

      {/* Razor-Sharp Foreground Card Floating Over Living Liquid Aura */}
      <AbsoluteFill
        style={{
          zIndex: 20,
          justifyContent: 'center',
          alignItems: 'center',
          padding: 72,
          pointerEvents: 'none',
        }}
      >
        <div
          style={{
            width: '100%',
            padding: '54px 44px',
            borderRadius: 32,
            transform: `translateY(${cardHover.toFixed(1)}px)`,
            backgroundColor: isPastel ? 'rgba(255, 255, 255, 0.90)' : 'rgba(6, 16, 28, 0.90)',
            border: isPastel ? '2.5px solid rgba(15, 23, 42, 0.14)' : '2.5px solid #00E5CC',
            boxShadow: isPastel
              ? '0 30px 70px rgba(0, 0, 0, 0.16)'
              : '0 30px 75px rgba(0, 0, 0, 0.72), 0 0 42px rgba(0, 229, 204, 0.25)',
            textAlign: 'center',
          }}
        >
          <div
            style={{
              fontFamily: "'JetBrains Mono', monospace",
              fontSize: 22,
              fontWeight: 800,
              color: isPastel ? '#334155' : '#00E5CC',
              letterSpacing: 2.5,
              marginBottom: 18,
            }}
          >
            {isPastel ? 'SPEC B // FAAFLOW_PASTEL_AURA' : 'HARFEN_CYBER // LIQUID_SMEAR_MORPH'}
          </div>
          <div
            style={{
              fontFamily: "'Cairo', sans-serif",
              fontSize: 58,
              fontWeight: 900,
              color: isPastel ? '#0f172a' : '#ffffff',
              direction: 'rtl',
              lineHeight: 1.35,
              letterSpacing: 0,
            }}
          >
            {isPastel ? 'خلفية سائلة بتنبض مع الصوت!' : 'تحوّل لوني ينبع من المركز'}
          </div>
          <div
            style={{
              fontFamily: "'Cairo', sans-serif",
              fontSize: 30,
              fontWeight: 800,
              color: isPastel ? '#475569' : '#CBD5E1',
              direction: 'rtl',
              marginTop: 14,
              letterSpacing: 0,
            }}
          >
            الكارت والعناصر الأمامية ثابتة وواضحة تماماً 4K
          </div>
        </div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};
