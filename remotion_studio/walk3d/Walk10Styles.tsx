import React, { useEffect, useLayoutEffect, useMemo, useState } from "react";
import {
  AbsoluteFill,
  Audio,
  cancelRender,
  continueRender,
  delayRender,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";
import { ThreeCanvas } from "@remotion/three";
import { useFrame, useThree } from "@react-three/fiber";
import * as THREE from "three";
import { GLTFLoader } from "three/examples/jsm/loaders/GLTFLoader.js";
import { RoomEnvironment } from "three/examples/jsm/environments/RoomEnvironment.js";
import { EffectComposer } from "three/examples/jsm/postprocessing/EffectComposer.js";
import { RenderPass } from "three/examples/jsm/postprocessing/RenderPass.js";
import { ShaderPass } from "three/examples/jsm/postprocessing/ShaderPass.js";
import { STYLES_CATALOG } from "../styles_reel/StyleShaders";
import { StyleHUDOverlay } from "../styles_reel/StyleHUDOverlay";

export const WALK10_DURATION = 360; // 10 styles x 36 frames @ 30fps = 12s
const FRAMES_PER_STYLE = 36;

// ---------------- Tunables ----------------
const FACING = 1.0;
const WALK_SPEED = 1.4;
const LOOP_LEN = 36;
const DIR = new THREE.Vector3(Math.sin(FACING), 0, Math.cos(FACING));
const SIDE = new THREE.Vector3(Math.cos(FACING), 0, -Math.sin(FACING));

type CharKind = "metal" | "wire" | "toon" | "clay" | "flat" | "glow";

interface StyleCfg {
  sky: string[];
  fog: string;
  fogNear: number;
  fogFar: number;
  floor: { color: string; rough: number; metal: number };
  bld: { color: string; emissive: string; wire?: string };
  dash: [string, string];
  lamp: string;
  key: { color: string; i: number };
  rim: { color: string; i: number };
  hemi: { sky: string; ground: string; i: number };
  char: CharKind;
  c1: string;
  c2: string;
  mode: number;
  pixel: number;
  step: number | null;
  exposure: number;
}

// index order matches STYLES_CATALOG
const CFG: StyleCfg[] = [
  { // 0 BLUEPRINT
    sky: ["#020a1c", "#05285c", "#0b4f9e", "#12a5d6"], fog: "#04183a", fogNear: 12, fogFar: 45,
    floor: { color: "#061633", rough: 0.5, metal: 0.1 },
    bld: { color: "#04122b", emissive: "#00e5ff", wire: "#00e5ff" },
    dash: ["#00e5ff", "#7df9ff"], lamp: "#7df9ff",
    key: { color: "#5fd8ff", i: 1.8 }, rim: { color: "#00e5ff", i: 3 },
    hemi: { sky: "#2a6fd6", ground: "#031026", i: 0.6 },
    char: "wire", c1: "#00e5ff", c2: "#00e5ff", mode: 0, pixel: 1, step: null, exposure: 1.0,
  },
  { // 1 ASCII
    sky: ["#010a03", "#03160a", "#052b12", "#0a4a20"], fog: "#02100a", fogNear: 10, fogFar: 40,
    floor: { color: "#030f06", rough: 0.6, metal: 0.1 },
    bld: { color: "#04140a", emissive: "#39ff14" },
    dash: ["#39ff14", "#9dff7a"], lamp: "#7bff5a",
    key: { color: "#8dff6a", i: 2.4 }, rim: { color: "#39ff14", i: 3 },
    hemi: { sky: "#1f8a3a", ground: "#020a04", i: 0.6 },
    char: "metal", c1: "#b6ffc2", c2: "#4a7a55", mode: 1, pixel: 1, step: null, exposure: 1.2,
  },
  { // 2 PS1 / PS2
    sky: ["#2e1065", "#701a75", "#c2410c", "#f59e0b"], fog: "#5b1d6b", fogNear: 10, fogFar: 40,
    floor: { color: "#241a33", rough: 0.8, metal: 0.0 },
    bld: { color: "#3b1856", emissive: "#ffb347" },
    dash: ["#fbbf24", "#f472b6"], lamp: "#fbbf24",
    key: { color: "#ffc27a", i: 2.4 }, rim: { color: "#7c5cff", i: 2.5 },
    hemi: { sky: "#9a5cff", ground: "#2a1208", i: 0.7 },
    char: "flat", c1: "#4f8cff", c2: "#f5c542", mode: 2, pixel: 5, step: 15, exposure: 1.1,
  },
  { // 3 SPIDER-VERSE 2.5
    sky: ["#fff1b8", "#ffd2a0", "#ff7aa8", "#ff4f81"], fog: "#ffb3c7", fogNear: 15, fogFar: 60,
    floor: { color: "#e8dcc6", rough: 0.9, metal: 0.0 },
    bld: { color: "#3aa9ff", emissive: "#ffe14a" },
    dash: ["#ff2e63", "#2e86ff"], lamp: "#ffe14a",
    key: { color: "#ffffff", i: 2.8 }, rim: { color: "#3aa9ff", i: 3.8 },
    hemi: { sky: "#ffffff", ground: "#ffb3c7", i: 1.2 },
    char: "toon", c1: "#ff2e4d", c2: "#1b2cff", mode: 3, pixel: 1, step: 12, exposure: 1.05,
  },
  { // 4 CYBERPUNK NEON
    sky: ["#07010f", "#1a0440", "#7a1a8a", "#ff2d95"], fog: "#12031f", fogNear: 8, fogFar: 40,
    floor: { color: "#07040f", rough: 0.2, metal: 0.6 },
    bld: { color: "#0a0414", emissive: "#ff2bd6" },
    dash: ["#00f0ff", "#ff2bd6"], lamp: "#00f0ff",
    key: { color: "#b45cff", i: 1.2 }, rim: { color: "#00f0ff", i: 6 },
    hemi: { sky: "#5a1a9a", ground: "#07010f", i: 0.5 },
    char: "glow", c1: "#ff2bd6", c2: "#00f0ff", mode: 4, pixel: 1, step: null, exposure: 1.2,
  },
  { // 5 CHALKBOARD
    sky: ["#0d1612", "#14221b", "#1b2e24", "#23382d"], fog: "#14221b", fogNear: 12, fogFar: 50,
    floor: { color: "#101a15", rough: 0.9, metal: 0.0 },
    bld: { color: "#0f1a14", emissive: "#ffffff" },
    dash: ["#f1ecd0", "#f1ecd0"], lamp: "#f1ecd0",
    key: { color: "#fff6d6", i: 2.4 }, rim: { color: "#cfe8ff", i: 2 },
    hemi: { sky: "#9ab8a8", ground: "#101a15", i: 0.8 },
    char: "toon", c1: "#f4efd8", c2: "#c9c3a8", mode: 5, pixel: 1, step: 12, exposure: 1.0,
  },
  { // 6 POP-ART COMIC (Lichtenstein Blue & Yellow Ink)
    sky: ["#ffd23f", "#ffc21a", "#ff9f1a", "#ff6a13"], fog: "#ffb02e", fogNear: 15, fogFar: 60,
    floor: { color: "#f4f0e6", rough: 0.9, metal: 0.0 },
    bld: { color: "#1d4ed8", emissive: "#ffffff" },
    dash: ["#e11d2e", "#fbbf24"], lamp: "#ffffff",
    key: { color: "#ffffff", i: 2.6 }, rim: { color: "#fbbf24", i: 2.8 },
    hemi: { sky: "#ffffff", ground: "#ffcf5a", i: 1.1 },
    char: "toon", c1: "#2563eb", c2: "#fbbf24", mode: 6, pixel: 1, step: 12, exposure: 1.0,
  },
  { // 7 VOXEL
    sky: ["#0b132b", "#1c2541", "#3a506b", "#5bc0be"], fog: "#1c2541", fogNear: 12, fogFar: 50,
    floor: { color: "#14203d", rough: 0.7, metal: 0.0 },
    bld: { color: "#1c2f5e", emissive: "#ffd166" },
    dash: ["#06d6a0", "#ffd166"], lamp: "#ffd166",
    key: { color: "#ffffff", i: 2.2 }, rim: { color: "#38bdf8", i: 2.5 },
    hemi: { sky: "#5bc0be", ground: "#14203d", i: 0.8 },
    char: "flat", c1: "#38bdf8", c2: "#f59e0b", mode: 7, pixel: 14, step: null, exposure: 1.1,
  },
  { // 8 CLAYMATION
    sky: ["#2a1b12", "#4a3224", "#8a5a3a", "#d99a5b"], fog: "#4a3224", fogNear: 10, fogFar: 45,
    floor: { color: "#3b2a1e", rough: 0.95, metal: 0.0 },
    bld: { color: "#4a3326", emissive: "#ffcf99" },
    dash: ["#ff9d4d", "#ffd9a8"], lamp: "#ffcf99",
    key: { color: "#ffd7a8", i: 2.6 }, rim: { color: "#ff8a4c", i: 2 },
    hemi: { sky: "#d9a26a", ground: "#2a1b12", i: 0.8 },
    char: "clay", c1: "#e2753f", c2: "#8a4a2b", mode: 8, pixel: 1, step: 8, exposure: 1.1,
  },
  { // 9 CINEMATIC
    sky: ["#0a1230", "#1d3a66", "#c4552e", "#ff9a3c"], fog: "#16243f", fogNear: 14, fogFar: 60,
    floor: { color: "#0c1119", rough: 0.3, metal: 0.35 },
    bld: { color: "#0a0f1c", emissive: "#ffb347" },
    dash: ["#4fd1ff", "#ff9a3c"], lamp: "#ffd08a",
    key: { color: "#ffb36b", i: 2.6 }, rim: { color: "#3ad1ff", i: 4.2 },
    hemi: { sky: "#6f93c4", ground: "#1a1208", i: 0.55 },
    char: "metal", c1: "#9fb4c9", c2: "#1b2330", mode: 9, pixel: 1, step: null, exposure: 1.15,
  },
];

// camera presets, cycled by style index
const CAMS = [
  { p: [0.35, 0.78, 5.0], look: [0.05, 0.98, 0], fov: 38, dolly: -0.16, sway: 0.28 }, // low hero
  { p: [3.4, 1.05, 4.3], look: [0.0, 1.0, 0], fov: 36, dolly: -0.1, sway: 0.15 }, // side tracking
  { p: [-0.2, 0.32, 3.7], look: [0.0, 1.05, 0], fov: 50, dolly: -0.2, sway: 0.2 }, // worm's-eye wide
];

function mulberry32(seed: number) {
  return () => {
    seed |= 0;
    seed = (seed + 0x6d2b79f5) | 0;
    let t = Math.imul(seed ^ (seed >>> 15), 1 | seed);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}
const wrap = (s: number, L: number) => ((((s % L) + L) % L) - L / 2);
const along = (a: number, off: number, y: number): [number, number, number] => [
  DIR.x * a + SIDE.x * off,
  y,
  DIR.z * a + SIDE.z * off,
];

// ---------------- Uber post shader ----------------
const UBER = {
  uniforms: {
    tDiffuse: { value: null as any },
    uAtlas: { value: null as any },
    uRes: { value: new THREE.Vector2(1080, 1920) },
    uMode: { value: 9 },
    uTime: { value: 0 },
    uPixel: { value: 1 },
    uGlitch: { value: 0 },
    uExposure: { value: 1.1 },
  },
  vertexShader: `
    varying vec2 vUv;
    void main(){ vUv = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position,1.0); }
  `,
  fragmentShader: `
    uniform sampler2D tDiffuse;
    uniform sampler2D uAtlas;
    uniform vec2 uRes;
    uniform float uMode, uTime, uPixel, uGlitch, uExposure;
    varying vec2 vUv;

    float hash(vec2 p){ return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
    vec3 aces(vec3 x){
      x *= uExposure;
      return clamp((x*(2.51*x+0.03))/(x*(2.43*x+0.59)+0.14), 0.0, 1.0);
    }
    vec3 sampleD(vec2 uv){ return pow(aces(texture2D(tDiffuse, uv).rgb), vec3(1.0/2.2)); }
    float luma(vec3 c){ return dot(c, vec3(0.299, 0.587, 0.114)); }
    float sobel(vec2 uv, float w){
      vec2 px = w / uRes;
      float tl = luma(sampleD(uv + px*vec2(-1.0, 1.0)));
      float t  = luma(sampleD(uv + px*vec2( 0.0, 1.0)));
      float tr = luma(sampleD(uv + px*vec2( 1.0, 1.0)));
      float l  = luma(sampleD(uv + px*vec2(-1.0, 0.0)));
      float r  = luma(sampleD(uv + px*vec2( 1.0, 0.0)));
      float bl = luma(sampleD(uv + px*vec2(-1.0,-1.0)));
      float b  = luma(sampleD(uv + px*vec2( 0.0,-1.0)));
      float br = luma(sampleD(uv + px*vec2( 1.0,-1.0)));
      float gx = -tl - 2.0*l - bl + tr + 2.0*r + br;
      float gy = -tl - 2.0*t - tr + bl + 2.0*b + br;
      return sqrt(gx*gx + gy*gy);
    }
    bool isMode(float m){ return abs(uMode - m) < 0.5; }

    void main(){
      vec2 uv = vUv;

      // transition glitch: horizontal band slicing
      if (uGlitch > 0.0){
        float band = floor(uv.y * 28.0);
        float h = hash(vec2(band, floor(uTime * 30.0)));
        if (h > 0.72) uv.x += (h - 0.86) * 0.12 * uGlitch;
      }
      if (uPixel > 1.0){
        uv = (floor(uv * uRes / uPixel) + 0.5) * uPixel / uRes;
      }

      vec3 col = sampleD(uv);
      vec2 frag = vUv * uRes;
      float L = luma(col);

      if (isMode(0.0)) {                       // BLUEPRINT
        float e = sobel(uv, 1.5);
        vec3 ramp = mix(vec3(0.01, 0.06, 0.16), vec3(0.0, 0.85, 1.0), pow(L, 0.85));
        col = ramp + vec3(0.5, 1.0, 1.0) * smoothstep(0.1, 0.5, e);
        vec2 g = abs(fract(frag / 48.0) - 0.5);
        col += vec3(0.0, 0.35, 0.55) * 0.12 * step(0.47, max(g.x, g.y));
      }
      else if (isMode(1.0)) {                  // TERMINAL ASCII
        float cell = 14.0;
        vec2 cuv = floor(frag / cell);
        vec2 cc = (cuv + 0.5) * cell / uRes;
        float l = clamp(luma(sampleD(cc)) * 1.3, 0.0, 0.999);
        float idx = floor(l * 10.0);
        vec2 loc = fract(frag / cell);
        float gl = texture2D(uAtlas, vec2((idx + loc.x) / 10.0, loc.y)).r;
        vec3 green = vec3(0.22, 1.0, 0.12);
        col = green * gl * (0.45 + l * 0.9) + vec3(0.0, 0.03, 0.01);
        col *= 0.85 + 0.15 * step(0.5, fract(frag.y / 3.0));
      }
      else if (isMode(2.0)) {                  // PS1 / PS2
        float d = hash(floor(frag / max(uPixel, 1.0))) - 0.5;
        col = floor(col * 7.0 + 0.5 + d * 0.6) / 7.0;
        col = mix(vec3(luma(col)), col, 1.15);
      }
      if (isMode(3.0)) {                  // SPIDER-VERSE 2.5
        vec3 c2 = vec3(sampleD(uv + vec2(2.5, 0.0) / uRes).r, col.g, sampleD(uv - vec2(2.5, 0.0) / uRes).b);
        vec3 p = floor(c2 * 5.0 + 0.5) / 5.0;
        mat2 rot = mat2(0.7071, -0.7071, 0.7071, 0.7071);
        vec2 gc = fract((rot * frag) / 7.0) - 0.5;
        float rad = (1.0 - L) * 0.45;
        float dt = 1.0 - smoothstep(rad - 0.05, rad, length(gc));
        p *= 1.0 - 0.30 * dt * step(L, 0.5);
        p *= 0.94 + 0.08 * hash(floor(frag / 2.0));
        col = p;
      }
      else if (isMode(4.0)) {                  // CYBERPUNK NEON (glow)
        vec3 glow = vec3(0.0);
        for (int i = 0; i < 12; i++){
          float a = float(i) * 0.5236;
          vec2 d = vec2(cos(a), sin(a));
          vec3 s1 = sampleD(uv + d * 10.0 / uRes);
          vec3 s2 = sampleD(uv + d * 26.0 / uRes);
          glow += max(s1 - 0.45, 0.0) * 0.55 + max(s2 - 0.45, 0.0) * 0.45;
        }
        glow /= 12.0;
        col = pow(col * 0.9 + glow * 2.6, vec3(1.1));
      }
      else if (isMode(5.0)) {                  // CHALKBOARD
        float e = sobel(uv, 1.2);
        float n = hash(floor(frag / 2.0) + floor(uTime * 12.0));
        float v = clamp(L * 1.15 + e * 1.3 + (n - 0.5) * 0.4, 0.0, 1.0);
        float ch = smoothstep(0.42, 0.7, v);
        vec3 slate = vec3(0.07, 0.12, 0.10) + 0.03 * n;
        vec3 chalk = vec3(0.95, 0.92, 0.80);
        col = mix(slate, chalk, ch * (0.75 + 0.25 * n));
      }
      else if (isMode(6.0)) {                  // POP-ART COMIC (Roy Lichtenstein 4-Color Print)
        // Heavy 8px Black Ink Outline
        float e = sobel(uv, 3.2);
        float inkOutline = smoothstep(0.12, 0.32, e);
        
        // Roy Lichtenstein Primary Color Palette Quantization
        vec3 comicCol = col;
        float maxC = max(comicCol.r, max(comicCol.g, comicCol.b));
        if (comicCol.r > 0.45 && comicCol.r >= maxC * 0.9) {
          comicCol = vec3(0.92, 0.12, 0.18); // Bold Comic Red
        } else if (comicCol.b > 0.38 && comicCol.b >= maxC * 0.9) {
          comicCol = vec3(0.12, 0.32, 0.95); // Bold Cobalt Blue
        } else if (L > 0.65) {
          comicCol = vec3(1.0, 0.88, 0.15); // Bright Cadmium Yellow
        } else if (L < 0.22) {
          comicCol = vec3(0.04, 0.04, 0.06); // Deep Black Ink
        } else {
          comicCol = vec3(0.96, 0.94, 0.88); // Newsprint White
        }

        // Distinct Enlarged Ben-Day Dot Halftone Pattern (Rotated 45 degrees)
        mat2 rot = mat2(0.7071, -0.7071, 0.7071, 0.7071);
        vec2 dotCoord = fract((rot * frag) / 11.0) - 0.5;
        float dotRadius = (1.0 - L) * 0.52;
        float isDot = step(length(dotCoord), dotRadius);
        
        // Apply Ben-Day dots to midtones
        if (L > 0.25 && L < 0.75 && isDot > 0.5) {
          comicCol = mix(comicCol, vec3(0.85, 0.10, 0.15), 0.75);
        }

        // Slam with jet-black ink outlines
        col = mix(comicCol, vec3(0.02, 0.02, 0.04), inkOutline);
      }
      else if (isMode(7.0)) {                  // VOXEL BLOCKS
        col = floor(col * 7.0 + 0.5) / 7.0;
        vec2 lc = fract(vUv * uRes / uPixel);
        float tl = 1.0 - smoothstep(0.0, 0.1, min(lc.x, 1.0 - lc.y));
        float br = 1.0 - smoothstep(0.0, 0.1, min(1.0 - lc.x, lc.y));
        col *= 1.0 + 0.25 * tl - 0.30 * br;
      }
      else if (isMode(8.0)) {                  // CLAYMATION
        float f = 0.5 + 0.5 * sin(frag.x * 0.045 + sin(frag.y * 0.03) * 3.0);
        float n = hash(floor(frag / 3.0));
        col *= (0.94 + 0.10 * f) * (0.97 + 0.06 * n);
        col = mix(col, col * vec3(1.10, 0.95, 0.80), 0.6);
        col = mix(vec3(L), col, 1.05);
      }
      else {                                   // CINEMATIC
        vec2 c = uv - 0.5;
        float r = sampleD(uv + c * 0.006).r;
        float b = sampleD(uv - c * 0.006).b;
        col = vec3(r, col.g, b);
        vec3 bloom = vec3(0.0);
        for (int i = 0; i < 8; i++){
          float a = float(i) * 0.7854;
          bloom += max(sampleD(uv + vec2(cos(a), sin(a)) * 14.0 / uRes) - 0.7, 0.0);
        }
        col += bloom * 0.18;
        col *= mix(vec3(0.9, 1.0, 1.12), vec3(1.1, 1.0, 0.88), smoothstep(0.2, 0.8, L));
      }

      // Hollywood Anamorphic horizontal lens flare streak on specular highlights
      vec3 flare = vec3(0.0);
      for (int i = -8; i <= 8; i++) {
        if (i == 0) continue;
        float fi = float(i);
        vec2 off = vec2(fi * 22.0 / uRes.x, 0.0);
        vec3 s = sampleD(uv + off);
        float b = max(max(s.r, max(s.g, s.b)) - 0.74, 0.0);
        flare += s * b * exp(-abs(fi) * 0.30);
      }
      col += flare * 0.15 * vec3(0.35, 0.75, 1.25);

      gl_FragColor = vec4(clamp(col, 0.0, 1.0), 1.0);
    }
  `,
};

// ---------------- Post-processing pass ----------------
const Post: React.FC<{
  cfg: StyleCfg;
  frame: number;
  fps: number;
  glitch: number;
  atlas: THREE.Texture;
}> = ({ cfg, frame, fps, glitch, atlas }) => {
  const { gl, scene, camera, size } = useThree();

  const rig = useMemo(() => {
    const rt = new THREE.WebGLRenderTarget(size.width, size.height, {
      type: THREE.HalfFloatType,
      samples: 4,
    });
    const composer = new EffectComposer(gl, rt);
    composer.addPass(new RenderPass(scene, camera));
    const pass = new ShaderPass(UBER as any);
    pass.uniforms.uAtlas.value = atlas;
    composer.addPass(pass);
    return { composer, pass };
  }, [gl, scene, camera, size.width, size.height, atlas]);

  useEffect(() => () => rig.composer.dispose(), [rig]);

  useFrame(() => {
    const u = rig.pass.uniforms;
    const v = new THREE.Vector2();
    gl.getDrawingBufferSize(v);
    u.uRes.value.copy(v);
    u.uMode.value = cfg.mode;
    u.uTime.value = frame / fps;
    u.uPixel.value = cfg.pixel;
    u.uGlitch.value = glitch;
    u.uExposure.value = cfg.exposure;
    rig.composer.render();
  }, 1);

  return null;
};

// ---------------- Environment reflections ----------------
const Env: React.FC = () => {
  const { gl, scene } = useThree();
  useEffect(() => {
    const pmrem = new THREE.PMREMGenerator(gl);
    const env = pmrem.fromScene(new RoomEnvironment(), 0.04).texture;
    scene.environment = env;
    return () => {
      env.dispose();
      pmrem.dispose();
    };
  }, [gl, scene]);
  return null;
};

// ---------------- Camera ----------------
const CameraRig: React.FC<{ fr: number; fps: number; camIdx: number }> = ({ fr, fps, camIdx }) => {
  const { camera } = useThree();
  useLayoutEffect(() => {
    const c = CAMS[camIdx % CAMS.length];
    const t = fr / fps;
    const cam = camera as THREE.PerspectiveCamera;
    cam.fov = c.fov;
    // Silky smooth harmonic camera motion - zero sawtooth modulo jumps
    cam.position.set(
      c.p[0] + Math.sin(t * 0.7) * c.sway,
      c.p[1] + Math.sin(t * 1.3) * 0.035,
      c.p[2] + Math.sin(t * 1.4) * (c.dolly * 0.5)
    );
    cam.lookAt(c.look[0], c.look[1], c.look[2]);
    cam.rotateZ(Math.sin(t * 1.9) * 0.012);
    cam.updateProjectionMatrix();
  }, [camera, fr, fps, camIdx]);
  return null;
};

// ---------------- Mannequin (real skinned mocap walk) ----------------
const makeToonGradient = () => {
  const data = new Uint8Array([70, 150, 255]);
  const tex = new THREE.DataTexture(data, 3, 1, THREE.RedFormat);
  tex.minFilter = THREE.NearestFilter;
  tex.magFilter = THREE.NearestFilter;
  tex.needsUpdate = true;
  return tex;
};

function buildCharMats(cfg: StyleCfg, toon: THREE.Texture) {
  const mk = (color: string, isJoint: boolean): THREE.Material => {
    switch (cfg.char) {
      case "wire":
        return new THREE.MeshBasicMaterial({ color, wireframe: true });
      case "toon":
        return new THREE.MeshToonMaterial({ color, gradientMap: toon });
      case "clay":
        return new THREE.MeshStandardMaterial({ color, roughness: 0.95, metalness: 0 });
      case "flat":
        return new THREE.MeshLambertMaterial({ color, flatShading: true });
      case "glow":
        return new THREE.MeshStandardMaterial({
          color: "#05030a",
          emissive: color,
          emissiveIntensity: isJoint ? 1.2 : 2.2,
          roughness: 0.4,
          metalness: 0.4,
        });
      default:
        return new THREE.MeshStandardMaterial({
          color,
          metalness: isJoint ? 0.6 : 1,
          roughness: isJoint ? 0.45 : 0.26,
          envMapIntensity: 1.35,
        });
    }
  };
  return { main: mk(cfg.c1, false), joint: mk(cfg.c2, true) };
}

const Mannequin: React.FC<{ fr: number; fps: number; styleIdx: number }> = ({ fr, fps, styleIdx }) => {
  const [handle] = useState(() => delayRender("load mannequin.glb"));
  const [gltf, setGltf] = useState<any>(null);

  useEffect(() => {
    new GLTFLoader().load(
      staticFile("models/mannequin.glb"),
      (g) => {
        g.scene.traverse((o: any) => {
          if (o.isMesh) {
            o.castShadow = true;
            o.receiveShadow = true;
            o.frustumCulled = false;
            o.userData.joint = o.material?.name === "M_Joints";
          }
        });
        setGltf(g);
        continueRender(handle);
      },
      undefined,
      (err) => cancelRender(err)
    );
  }, [handle]);

  const toon = useMemo(() => makeToonGradient(), []);
  const mats = useMemo(() => CFG.map((c) => buildCharMats(c, toon)), [toon]);

  const mixer = useMemo(() => {
    if (!gltf) return null;
    const m = new THREE.AnimationMixer(gltf.scene);
    m.clipAction(THREE.AnimationClip.findByName(gltf.animations, "Walk_Loop")).play();
    return m;
  }, [gltf]);

  useLayoutEffect(() => {
    if (!mixer || !gltf) return;
    mixer.setTime(fr / fps);
    gltf.scene.rotation.y = FACING;
    gltf.scene.traverse((o: any) => {
      if (o.isMesh) o.material = o.userData.joint ? mats[styleIdx].joint : mats[styleIdx].main;
    });
  }, [mixer, gltf, fr, fps, styleIdx, mats]);

  if (!gltf) return null;
  return <primitive object={gltf.scene} />;
};

// ---------------- World ----------------
const gradTex = (stops: string[]) => {
  const c = document.createElement("canvas");
  c.width = 16;
  c.height = 512;
  const g = c.getContext("2d")!;
  const gr = g.createLinearGradient(0, 0, 0, 512);
  const pos = [0, 0.45, 0.78, 1];
  stops.forEach((s, i) => gr.addColorStop(pos[i], s));
  g.fillStyle = gr;
  g.fillRect(0, 0, 16, 512);
  const tex = new THREE.CanvasTexture(c);
  tex.colorSpace = THREE.SRGBColorSpace;
  return tex;
};

const World: React.FC<{ fr: number; fps: number; cfg: StyleCfg; skyTex: THREE.Texture; windowTex: THREE.Texture }> = ({
  fr,
  fps,
  cfg,
  skyTex,
  windowTex,
}) => {
  const dist = (fr / fps) * WALK_SPEED;
  const buildings = useMemo(() => {
    const r = mulberry32(21);
    return Array.from({ length: 9 }, (_, i) => ({
      s: (i / 9) * LOOP_LEN + r() * 2,
      off: 11 + r() * 9,
      w: 3.5 + r() * 3,
      h: 7 + r() * 14,
    }));
  }, []);

  return (
    <>
      <mesh position={[0, 16, -52]}>
        <planeGeometry args={[220, 90]} />
        <meshBasicMaterial map={skyTex} toneMapped={false} fog={false} />
      </mesh>

      <mesh rotation={[-Math.PI / 2, 0, 0]} receiveShadow>
        <planeGeometry args={[120, 120]} />
        <meshStandardMaterial
          color={cfg.floor.color}
          roughness={cfg.floor.rough}
          metalness={cfg.floor.metal}
          envMapIntensity={0.6}
        />
      </mesh>

      {/* Tight, Low-Opacity Foot Contact Shockwaves (Planted to shoe contact) */}
      {(() => {
        const CYCLE_SEC = 1.333333; // 40-frame mocap loop
        const t = fr / fps;
        // Two foot plants per cycle: Left foot (~0.40s), Right foot (~1.07s)
        const plants = [
          { phase: 0.40, off: -0.14 },
          { phase: 1.07, off: 0.14 },
        ];

        return plants.map((plant, idx) => {
          const elapsed = ((t - plant.phase) % CYCLE_SEC + CYCLE_SEC) % CYCLE_SEC;
          if (elapsed > 0.30) return null; // Tight short lifespan (0.30s)
          const p = elapsed / 0.30;
          const a = -elapsed * WALK_SPEED;
          const scale = 0.5 + p * 0.5; // Stays tight around shoe sole
          const opacity = (1.0 - p) * 0.22; // Low, subtle opacity

          return (
            <mesh
              key={`foot-impact-${idx}`}
              position={along(a, plant.off, 0.026)}
              rotation={[-Math.PI / 2, 0, -FACING]}
              scale={[scale * 0.7, scale * 1.1, 1]}
            >
              <ringGeometry args={[0.04, 0.14, 24]} />
              <meshBasicMaterial
                color={cfg.dash[0]}
                transparent
                opacity={opacity}
                depthWrite={false}
                toneMapped={false}
              />
            </mesh>
          );
        });
      })()}

      {/* For Voxel (Style 7 in screenshot): Continuous rails to prevent intermittent interchanging */}
      {cfg.mode === 7 ? (
        <>
          {[-0.55, 0.55].map((off, k) => (
            <mesh key={`solid-voxel-${k}`} position={[off, 0.025, 0]} rotation={[-Math.PI / 2, 0, 0]}>
              <planeGeometry args={[0.045, 120]} />
              <meshBasicMaterial color={cfg.dash[0]} toneMapped={false} depthWrite={false} />
            </mesh>
          ))}
          {Array.from({ length: 16 }, (_, i) => {
            const a = wrap(i * 2.25 - dist, LOOP_LEN);
            return (
              <mesh key={`voxel-cdash-${i}`} position={along(a, 0.0, 0.028)} rotation={[-Math.PI / 2, 0, -FACING]}>
                <planeGeometry args={[0.08, 1.2]} />
                <meshBasicMaterial color={cfg.dash[0]} toneMapped={false} depthWrite={false} />
              </mesh>
            );
          })}
        </>
      ) : (
        <>
          {/* Original Walkway Dashes for all other styles (elevated to eliminate Z-fighting) */}
          {Array.from({ length: 16 }, (_, i) => {
            const a = wrap(i * 2.25 - dist, LOOP_LEN);
            return (
              <mesh key={`cdash-${i}`} position={along(a, 0.0, 0.028)} rotation={[-Math.PI / 2, 0, -FACING]}>
                <planeGeometry args={[0.08, 1.2]} />
                <meshBasicMaterial color={cfg.dash[0]} toneMapped={false} depthWrite={false} />
              </mesh>
            );
          })}

          {/* Runway Border Strips framing his walking path (at ±0.55m) */}
          {Array.from({ length: 12 }, (_, i) => {
            const a = wrap(i * 3 - dist, LOOP_LEN);
            return [-0.55, 0.55].map((off, k) => (
              <mesh key={`inner-${i}-${k}`} position={along(a, off, 0.025)} rotation={[-Math.PI / 2, 0, -FACING]}>
                <planeGeometry args={[0.04, 1.6]} />
                <meshBasicMaterial color={cfg.dash[k]} toneMapped={false} depthWrite={false} />
              </mesh>
            ));
          })}

          {/* Outer Road Boundary Lines (at ±1.8m) */}
          {Array.from({ length: 8 }, (_, i) => {
            const a = wrap(i * 4.5 - dist, LOOP_LEN);
            return [-1.8, 1.8].map((off, k) => (
              <mesh key={`outer-${i}-${k}`} position={along(a, off, 0.022)} rotation={[-Math.PI / 2, 0, -FACING]}>
                <planeGeometry args={[0.06, 2.8]} />
                <meshBasicMaterial color={cfg.dash[1]} toneMapped={false} depthWrite={false} />
              </mesh>
            ));
          })}
        </>
      )}

      {Array.from({ length: 6 }, (_, i) => {
        const a = wrap(i * 6 - dist, LOOP_LEN);
        return (
          <React.Fragment key={`l${i}`}>
            <mesh position={along(a, -2.6, 2.1)} castShadow>
              <cylinderGeometry args={[0.05, 0.07, 4.2, 8]} />
              <meshStandardMaterial color="#10151f" roughness={0.6} metalness={0.5} />
            </mesh>
            <mesh position={along(a, -2.6, 4.25)}>
              <sphereGeometry args={[0.2, 16, 16]} />
              <meshBasicMaterial color={cfg.lamp} toneMapped={false} />
            </mesh>
            <pointLight position={along(a, -2.4, 4.0)} color={cfg.lamp} intensity={9} distance={9} decay={2} />
            <mesh position={along(wrap(i * 6 + 3 - dist, LOOP_LEN), 2.4, 1.6)}>
              <cylinderGeometry args={[0.04, 0.05, 3.2, 8]} />
              <meshStandardMaterial color="#05070b" roughness={0.9} />
            </mesh>
          </React.Fragment>
        );
      })}

      {buildings.map((b, i) => {
        const pos = along(wrap(b.s - dist, LOOP_LEN), b.off, b.h / 2);
        return cfg.bld.wire ? (
          <lineSegments key={`b${i}`} position={pos}>
            <edgesGeometry args={[new THREE.BoxGeometry(b.w, b.h, b.w)]} />
            <lineBasicMaterial color={cfg.bld.wire} />
          </lineSegments>
        ) : (
          <mesh key={`b${i}`} position={pos}>
            <boxGeometry args={[b.w, b.h, b.w]} />
            <meshStandardMaterial
              color={cfg.bld.color}
              emissive={cfg.bld.emissive}
              emissiveMap={windowTex}
              emissiveIntensity={1.1}
              roughness={0.8}
            />
          </mesh>
        );
      })}
    </>
  );
};

// ---------------- Composition ----------------
export const Walk10Styles: React.FC<{ audioSrc?: string; isArabic?: boolean }> = ({
  audioSrc = "audio/walk10_master_en.wav",
  isArabic = false,
}) => {
  const frame = useCurrentFrame();
  const { width, height, fps } = useVideoConfig();

  const styleIdx = Math.min(Math.floor(frame / FRAMES_PER_STYLE), CFG.length - 1);
  const frameInStyle = frame % FRAMES_PER_STYLE;
  const cfg = CFG[styleIdx];
  const meta = STYLES_CATALOG[styleIdx];

  // stop-motion styles step the character only
  const stepFrames = cfg.step ? fps / cfg.step : 1;
  const fr = cfg.step ? Math.floor(frame / stepFrames) * stepFrames : frame;

  const glitch = 0; // Pure clean transitions - zero screen tearing / jitter

  const skyTexes = useMemo(() => CFG.map((c) => gradTex(c.sky)), []);
  const windowTex = useMemo(() => {
    const c = document.createElement("canvas");
    c.width = 256;
    c.height = 512;
    const g = c.getContext("2d")!;
    g.fillStyle = "#000";
    g.fillRect(0, 0, 256, 512);
    const r = mulberry32(7);
    for (let y = 12; y < 500; y += 22) {
      for (let x = 10; x < 246; x += 20) {
        if (r() > 0.45) {
          const v = Math.floor(140 + r() * 115);
          g.fillStyle = `rgb(${v},${v},${v})`;
          g.fillRect(x, y, 10, 11);
        }
      }
    }
    const tex = new THREE.CanvasTexture(c);
    tex.colorSpace = THREE.SRGBColorSpace;
    return tex;
  }, []);

  const atlas = useMemo(() => {
    const c = document.createElement("canvas");
    c.width = 160;
    c.height = 16;
    const g = c.getContext("2d")!;
    g.fillStyle = "#000";
    g.fillRect(0, 0, 160, 16);
    g.fillStyle = "#fff";
    g.font = "bold 14px monospace";
    g.textAlign = "center";
    g.textBaseline = "middle";
    " .:-=+*#%@".split("").forEach((ch, i) => g.fillText(ch, i * 16 + 8, 9));
    const tex = new THREE.CanvasTexture(c);
    tex.minFilter = THREE.LinearFilter;
    tex.magFilter = THREE.LinearFilter;
    return tex;
  }, []);

  return (
    <AbsoluteFill style={{ backgroundColor: "#05070d" }}>
      <ThreeCanvas
        width={width}
        height={height}
        dpr={1}
        shadows
        gl={{ antialias: false }}
        camera={{ fov: 38, near: 0.1, far: 200, position: [0.35, 0.78, 5] }}
      >
        <color attach="background" args={[cfg.sky[0]]} />
        <fog attach="fog" args={[cfg.fog, cfg.fogNear, cfg.fogFar]} />
        <Env />
        <CameraRig fr={frame} fps={fps} camIdx={styleIdx} />
        <hemisphereLight args={[cfg.hemi.sky, cfg.hemi.ground, cfg.hemi.i]} />
        <directionalLight
          position={[-3.5, 5, 4]}
          color={cfg.key.color}
          intensity={cfg.key.i}
          castShadow
          shadow-mapSize-width={2048}
          shadow-mapSize-height={2048}
          shadow-camera-left={-4}
          shadow-camera-right={4}
          shadow-camera-top={4}
          shadow-camera-bottom={-4}
          shadow-bias={-0.0004}
        />
        <directionalLight position={[3, 3.5, -4]} color={cfg.rim.color} intensity={cfg.rim.i} />
        <Mannequin fr={fr} fps={fps} styleIdx={styleIdx} />
        <World fr={frame} fps={fps} cfg={cfg} skyTex={skyTexes[styleIdx]} windowTex={windowTex} />
        <Post cfg={cfg} frame={frame} fps={fps} glitch={glitch} atlas={atlas} />
      </ThreeCanvas>

      {/* style-slam flash */}
      {frameInStyle < 2 && (
        <AbsoluteFill
          style={{
            backgroundColor: meta.paletteColor,
            opacity: frameInStyle === 0 ? 0.45 : 0.18,
            mixBlendMode: "screen",
            pointerEvents: "none",
          }}
        />
      )}

      {/* vignette + animated film grain */}
      <AbsoluteFill
        style={{
          background: "radial-gradient(ellipse at 50% 48%, rgba(0,0,0,0) 50%, rgba(0,0,0,0.55) 100%)",
          pointerEvents: "none",
        }}
      />
      <svg
        width={width}
        height={height}
        style={{ position: "absolute", inset: 0, mixBlendMode: "overlay", opacity: 0.2, pointerEvents: "none" }}
      >
        <filter id="grain">
          <feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves="2" seed={frame % 24} />
          <feColorMatrix type="saturate" values="0" />
        </filter>
        <rect width="100%" height="100%" filter="url(#grain)" />
      </svg>

      <StyleHUDOverlay
        currentStyle={meta}
        styleIndex={styleIdx}
        totalStyles={CFG.length}
        frameInStyle={frameInStyle}
        framesPerStyle={FRAMES_PER_STYLE}
        isArabic={isArabic}
      />

      {audioSrc && <Audio src={staticFile(audioSrc)} />}
    </AbsoluteFill>
  );
};
