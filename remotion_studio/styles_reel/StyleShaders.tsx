import React, { useRef, useEffect } from "react";
import { AdvancedWalkPose, Point2D, VolumetricLimb } from "./ProceduralWalkRig";

export type StyleId =
  | "blueprint"
  | "ascii"
  | "ps2"
  | "paper"
  | "neon"
  | "chalk"
  | "comic"
  | "voxel"
  | "clay"
  | "cinematic";

export interface StyleMeta {
  id: StyleId;
  indexStr: string;
  name: string;
  subtitle: string;
  promptSnippet: string;
  paletteColor: string;
}

export const STYLES_CATALOG: StyleMeta[] = [
  {
    id: "blueprint",
    indexStr: "01/10",
    name: "BLUEPRINT CAD",
    subtitle: "ISO-10303 PARAMETRIC VECTOR",
    promptSnippet: "cyan technical blueprint, vector cad schematics, isometric grid",
    paletteColor: "#00e5ff",
  },
  {
    id: "ascii",
    indexStr: "02/10",
    name: "TERMINAL ASCII",
    subtitle: "CRT MATRIX PHOSPHOR STREAM",
    promptSnippet: "green crt terminal, ascii character density stream, scanlines",
    paletteColor: "#39ff14",
  },
  {
    id: "ps2",
    indexStr: "03/10",
    name: "PS1 / PS2 RETRO",
    subtitle: "LOW-POLY AFFINE TEXTURE MESH",
    promptSnippet: "ps1 graphics, low poly 3d model, gouraud shading, 240p dither",
    paletteColor: "#ff9900",
  },
  {
    id: "paper",
    indexStr: "04/10",
    name: "SPIDER-VERSE 2.5D",
    subtitle: "STEPPED PAPER CUTOUT & HALFTONE",
    promptSnippet: "spider-verse paper cutout animation, cmyk halftone, 12fps stepped",
    paletteColor: "#ff2a5f",
  },
  {
    id: "neon",
    indexStr: "05/10",
    name: "CYBERPUNK NEON",
    subtitle: "EMISSIVE VOLUMETRIC WIREFRAME",
    promptSnippet: "cyberpunk neon glow, wireframe tube lights, synthwave grid",
    paletteColor: "#d946ef",
  },
  {
    id: "chalk",
    indexStr: "06/10",
    name: "CHALKBOARD SKETCH",
    subtitle: "ROUGH SLATE DUST PARTICLES",
    promptSnippet: "chalkboard drawing, rough chalk lines, blackboard slate dust",
    paletteColor: "#fef08a",
  },
  {
    id: "comic",
    indexStr: "07/10",
    name: "POP-ART COMIC",
    subtitle: "ROY LICHTENSTEIN BEN-DAY INK",
    promptSnippet: "vintage comic book art, heavy ink lines, ben-day dots, pop art",
    paletteColor: "#eab308",
  },
  {
    id: "voxel",
    indexStr: "08/10",
    name: "VOXEL / BRICK GRID",
    subtitle: "PROCEDURAL 3D CUBIC MATRIX",
    promptSnippet: "voxel art character, 3d lego isometric grid, blocky voxels",
    paletteColor: "#38bdf8",
  },
  {
    id: "clay",
    indexStr: "09/10",
    name: "TACTILE CLAYMATION",
    subtitle: "STEPPED STOP-MOTION PLASTICINE",
    promptSnippet: "stop motion clay animation, claymation fingerprints, aardman studio",
    paletteColor: "#fb923c",
  },
  {
    id: "cinematic",
    indexStr: "10/10",
    name: "CINEMATIC STUDIO 3D",
    subtitle: "TITANIUM METALLIC RIM LIGHTING",
    promptSnippet: "cinematic 3d character, titanium obsidian pbr, anamorphic rim light",
    paletteColor: "#38bdf8",
  },
];

interface StyleRendererProps {
  styleId: StyleId;
  pose: AdvancedWalkPose;
  frame: number;
  width: number;
  height: number;
}

export const StyleCanvasRenderer: React.FC<StyleRendererProps> = ({
  styleId,
  pose,
  frame,
  width,
  height,
}) => {
  const canvasRef = useRef<HTMLCanvasElement | null>(null);

  useEffect(() => {
    const canvas = canvasRef.current;
    if (!canvas) return;
    const ctx = canvas.getContext("2d");
    if (!ctx) return;

    ctx.clearRect(0, 0, width, height);

    switch (styleId) {
      case "blueprint":
        renderBlueprint(ctx, pose, frame, width, height);
        break;
      case "ascii":
        renderAscii(ctx, pose, frame, width, height);
        break;
      case "ps2":
        renderPS2(ctx, pose, frame, width, height);
        break;
      case "paper":
        renderPaperCutout(ctx, pose, frame, width, height);
        break;
      case "neon":
        renderCyberNeon(ctx, pose, frame, width, height);
        break;
      case "chalk":
        renderChalkboard(ctx, pose, frame, width, height);
        break;
      case "comic":
        renderComic(ctx, pose, frame, width, height);
        break;
      case "voxel":
        renderVoxel(ctx, pose, frame, width, height);
        break;
      case "clay":
        renderClay(ctx, pose, frame, width, height);
        break;
      case "cinematic":
        renderCinematic(ctx, pose, frame, width, height);
        break;
    }
  }, [styleId, pose, frame, width, height]);

  return (
    <canvas
      ref={canvasRef}
      width={width}
      height={height}
      style={{
        width: "100%",
        height: "100%",
        display: "block",
      }}
    />
  );
};

// ==========================================
// 01. BLUEPRINT CAD (Vibrant Dynamic Parallax)
// ==========================================
function renderBlueprint(
  ctx: CanvasRenderingContext2D,
  p: AdvancedWalkPose,
  frame: number,
  w: number,
  h: number
) {
  // Rich deep engineering blue gradient
  const skyGrad = ctx.createLinearGradient(0, 0, 0, h);
  skyGrad.addColorStop(0, "#03112c");
  skyGrad.addColorStop(0.7, "#062252");
  skyGrad.addColorStop(1, "#020d20");
  ctx.fillStyle = skyGrad;
  ctx.fillRect(0, 0, w, h);

  // Parallax Layer 1: Distant Technical Grid & CAD Buildings
  const scrollFar = (frame * 1.5) % 300;
  ctx.strokeStyle = "rgba(0, 229, 255, 0.12)";
  ctx.lineWidth = 1.5;
  for (let bx = -300; bx < w + 300; bx += 220) {
    const rx = bx - scrollFar;
    const bHeight = 420 + Math.sin(bx * 0.1) * 160;
    ctx.strokeRect(rx, 1480 - bHeight, 180, bHeight);
    // Building floor division lines
    for (let f = 1480 - bHeight + 40; f < 1480; f += 40) {
      ctx.beginPath();
      ctx.moveTo(rx, f);
      ctx.lineTo(rx + 180, f);
      ctx.stroke();
    }
  }

  // Moving Perspective Ground Grid
  const scrollGround = (frame * 8) % 80;
  ctx.strokeStyle = "rgba(0, 229, 255, 0.35)";
  ctx.lineWidth = 2;
  for (let gx = -100; gx < w + 200; gx += 80) {
    const rx = gx - scrollGround;
    ctx.beginPath();
    ctx.moveTo(rx, 1480);
    ctx.lineTo(rx - 80, h);
    ctx.stroke();
  }
  // Ground boundary line with glowing tick marks
  ctx.strokeStyle = "#00e5ff";
  ctx.lineWidth = 3;
  ctx.beginPath();
  ctx.moveTo(0, 1480);
  ctx.lineTo(w, 1480);
  ctx.stroke();

  // Draw Layer 1: Far Limbs (Drawn behind torso in cyan dashed lines)
  ctx.strokeStyle = "rgba(0, 229, 255, 0.65)";
  ctx.fillStyle = "rgba(0, 50, 120, 0.6)";
  ctx.lineWidth = 3;
  drawFilledPolygon(ctx, p.farThigh.polygon);
  drawFilledPolygon(ctx, p.farCalf.polygon);
  drawFilledPolygon(ctx, p.farFoot);
  drawFilledPolygon(ctx, p.farArmUpper.polygon);
  drawFilledPolygon(ctx, p.farArmLower.polygon);
  drawFilledPolygon(ctx, p.farHand);

  // Draw Layer 2: Torso, Coat, Backpack, Head
  ctx.strokeStyle = "#00e5ff";
  ctx.fillStyle = "rgba(0, 35, 90, 0.85)";
  ctx.lineWidth = 3.5;
  ctx.shadowColor = "#00e5ff";
  ctx.shadowBlur = 12;

  drawFilledPolygon(ctx, p.backpack);
  drawFilledPolygon(ctx, p.torso);
  drawFilledPolygon(ctx, p.neck);
  drawFilledPolygon(ctx, p.head);
  drawFilledPolygon(ctx, p.hair);

  // Draw Layer 3: Near Limbs (In front, high brightness)
  ctx.strokeStyle = "#ffffff";
  ctx.fillStyle = "rgba(0, 229, 255, 0.35)";
  ctx.lineWidth = 3.5;
  drawFilledPolygon(ctx, p.nearThigh.polygon);
  drawFilledPolygon(ctx, p.nearCalf.polygon);
  drawFilledPolygon(ctx, p.nearFoot);
  drawFilledPolygon(ctx, p.nearArmUpper.polygon);
  drawFilledPolygon(ctx, p.nearArmLower.polygon);
  drawFilledPolygon(ctx, p.nearHand);

  // Technical Dimension Callouts & Coordinate Ticks
  ctx.shadowBlur = 0;
  ctx.font = "bold 13px monospace";
  ctx.fillStyle = "#00e5ff";
  ctx.fillText("CAD MODEL // ISO-10303 BOUNDARY MATRIX", 80, 1540);
  ctx.fillText(`COORDINATES: X: ${Math.round(p.hipCenter.x)}  Y: ${Math.round(p.hipCenter.y)}`, 80, 1565);
  ctx.fillText(`GAIT DISPLACEMENT: ${(frame * 0.08).toFixed(2)}m/s`, 80, 1590);
}

// ==========================================
// 02. TERMINAL ASCII (Vibrant Matrix Cyber City)
// ==========================================
function renderAscii(
  ctx: CanvasRenderingContext2D,
  p: AdvancedWalkPose,
  frame: number,
  w: number,
  h: number
) {
  // Deep CRT matrix backdrop
  ctx.fillStyle = "#020d04";
  ctx.fillRect(0, 0, w, h);

  // Parallax Layer: Glowing Green Matrix Skyline
  const scrollBg = (frame * 2.2) % 240;
  ctx.fillStyle = "rgba(57, 255, 20, 0.12)";
  for (let bx = -200; bx < w + 200; bx += 180) {
    const rx = bx - scrollBg;
    const bh = 500 + Math.sin(bx * 0.2) * 200;
    ctx.fillRect(rx, 1480 - bh, 150, bh);
  }

  // Matrix Rain Stream Columns
  ctx.font = "16px monospace";
  ctx.fillStyle = "rgba(57, 255, 20, 0.4)";
  for (let col = 30; col < w; col += 45) {
    const streamY = (frame * 9 + col * 13) % 900 + 400;
    const charCode = String.fromCharCode(33 + ((col + frame) % 90));
    ctx.fillText(charCode, col, streamY);
  }

  // Scrolling Road Floor in ASCII symbols
  ctx.fillStyle = "#15803d";
  ctx.font = "bold 18px monospace";
  const groundScroll = (frame * 6) % 60;
  for (let gx = -60; gx < w + 60; gx += 40) {
    ctx.fillText("=======", gx - groundScroll, 1495);
  }

  // Render Volumetric Character in Dense Glowing Phosphor Glyphs
  ctx.fillStyle = "#39ff14";
  ctx.shadowColor = "#39ff14";
  ctx.shadowBlur = 14;
  ctx.font = "bold 18px monospace";

  // Far Limbs
  ctx.fillStyle = "rgba(34, 197, 94, 0.65)";
  drawPolygonWithAscii(ctx, p.farThigh.polygon, frame, 14);
  drawPolygonWithAscii(ctx, p.farCalf.polygon, frame, 14);
  drawPolygonWithAscii(ctx, p.farFoot, frame, 12);
  drawPolygonWithAscii(ctx, p.farArmUpper.polygon, frame, 14);
  drawPolygonWithAscii(ctx, p.farArmLower.polygon, frame, 14);

  // Torso, Coat, Backpack, Head
  ctx.fillStyle = "#39ff14";
  drawPolygonWithAscii(ctx, p.backpack, frame, 16);
  drawPolygonWithAscii(ctx, p.torso, frame, 18);
  drawPolygonWithAscii(ctx, p.head, frame, 16);

  // Near Limbs (Intense brightness)
  ctx.fillStyle = "#86efac";
  drawPolygonWithAscii(ctx, p.nearThigh.polygon, frame, 14);
  drawPolygonWithAscii(ctx, p.nearCalf.polygon, frame, 14);
  drawPolygonWithAscii(ctx, p.nearFoot, frame, 12);
  drawPolygonWithAscii(ctx, p.nearArmUpper.polygon, frame, 14);
  drawPolygonWithAscii(ctx, p.nearArmLower.polygon, frame, 14);
  drawPolygonWithAscii(ctx, p.nearHand, frame, 10);

  // CRT Scanlines
  ctx.shadowBlur = 0;
  ctx.fillStyle = "rgba(0, 0, 0, 0.35)";
  for (let y = 0; y < h; y += 4) {
    ctx.fillRect(0, y, w, 2);
  }
}

// ==========================================
// 03. PS1 / PS2 RETRO (Vibrant Sunset 90s City)
// ==========================================
function renderPS2(
  ctx: CanvasRenderingContext2D,
  p: AdvancedWalkPose,
  frame: number,
  w: number,
  h: number
) {
  // 90s Sunset Retro Sky Gradient (Vibrant Purple to Warm Orange)
  const skyGrad = ctx.createLinearGradient(0, 0, 0, 1480);
  skyGrad.addColorStop(0, "#2e1065");
  skyGrad.addColorStop(0.5, "#701a75");
  skyGrad.addColorStop(0.8, "#c2410c");
  skyGrad.addColorStop(1, "#f59e0b");
  ctx.fillStyle = skyGrad;
  ctx.fillRect(0, 0, w, 1480);

  // Distant Low-Poly Sunset Mountains / Skyscrapers
  const mountScroll = (frame * 1.2) % 400;
  ctx.fillStyle = "#4a044e";
  for (let mx = -400; mx < w + 400; mx += 280) {
    const rx = mx - mountScroll;
    ctx.beginPath();
    ctx.moveTo(rx, 1480);
    ctx.lineTo(rx + 140, 920 + Math.sin(mx) * 150);
    ctx.lineTo(rx + 280, 1480);
    ctx.fill();
  }

  // Low-Poly Moving Road & Streetlamps
  ctx.fillStyle = "#1e1e28";
  ctx.fillRect(0, 1480, w, h - 1480);

  // Moving road dashed center lines
  const roadScroll = (frame * 12) % 120;
  ctx.fillStyle = "#fbbf24";
  for (let rx = -120; rx < w + 120; rx += 120) {
    ctx.fillRect(rx - roadScroll, 1560, 60, 12);
  }

  // Low-poly street lamp scrolling past
  const lampScroll = (frame * 6) % 650;
  const lampX = w - lampScroll;
  ctx.fillStyle = "#475569";
  ctx.fillRect(lampX, 850, 14, 630);
  ctx.fillStyle = "#fbbf24";
  ctx.beginPath();
  ctx.arc(lampX + 7, 850, 22, 0, Math.PI * 2);
  ctx.fill();

  // Character Volumetric Low-Poly Faceted Shading
  ctx.lineWidth = 2;

  // Far Limbs (Darker Blue/Navy Facets)
  drawFacetedLimb(ctx, p.farThigh, "#1e3a8a", "#0f172a");
  drawFacetedLimb(ctx, p.farCalf, "#1e3a8a", "#0f172a");
  drawFacetedPolygon(ctx, p.farFoot, "#020617", "#0f172a");
  drawFacetedLimb(ctx, p.farArmUpper, "#1e293b", "#0f172a");
  drawFacetedLimb(ctx, p.farArmLower, "#1e293b", "#0f172a");

  // Torso & Coat (Faceted Leather Jacket)
  drawFacetedPolygon(ctx, p.backpack, "#b91c1c", "#7f1d1d");
  drawFacetedPolygon(ctx, p.torso, "#475569", "#1e293b");
  drawFacetedPolygon(ctx, p.head, "#fde047", "#ca8a04");
  drawFacetedPolygon(ctx, p.hair, "#0f172a", "#1e293b");

  // Near Limbs (Vibrant Blue & Silver Facets)
  drawFacetedLimb(ctx, p.nearThigh, "#2563eb", "#1d4ed8");
  drawFacetedLimb(ctx, p.nearCalf, "#2563eb", "#1d4ed8");
  drawFacetedPolygon(ctx, p.nearFoot, "#1e293b", "#0f172a");
  drawFacetedLimb(ctx, p.nearArmUpper, "#cbd5e1", "#94a3b8");
  drawFacetedLimb(ctx, p.nearArmLower, "#cbd5e1", "#94a3b8");
  drawFacetedPolygon(ctx, p.nearHand, "#fde047", "#ca8a04");

  // Retro 90s Game HUD
  ctx.font = "bold 20px monospace";
  ctx.fillStyle = "#22c55e";
  ctx.fillText("HP [||||||||||||||] 100%", 70, 250);
  ctx.fillStyle = "#38bdf8";
  ctx.fillText("SP [||||||||||] 84%", 70, 280);
}

// ==========================================
// 04. SPIDER-VERSE 2.5D (Vibrant Comic City)
// ==========================================
function renderPaperCutout(
  ctx: CanvasRenderingContext2D,
  p: AdvancedWalkPose,
  frame: number,
  w: number,
  h: number
) {
  // Vibrant Warm Paper Sky
  ctx.fillStyle = "#fef3c7";
  ctx.fillRect(0, 0, w, h);

  // Parallax Layer: Layered Paper Cutout Skyscrapers
  const cityScroll = (frame * 2.5) % 360;
  // Far Pink Buildings
  ctx.fillStyle = "#f472b6";
  for (let bx = -360; bx < w + 360; bx += 240) {
    const rx = bx - cityScroll * 0.5;
    ctx.fillRect(rx, 650, 160, 830);
  }
  // Mid Cyan Buildings with cutout windows
  ctx.fillStyle = "#38bdf8";
  for (let bx = -360; bx < w + 360; bx += 280) {
    const rx = bx - cityScroll;
    ctx.fillRect(rx, 800, 180, 680);
    // Cutout yellow windows
    ctx.fillStyle = "#fde047";
    for (let wy = 840; wy < 1400; wy += 60) {
      ctx.fillRect(rx + 30, wy, 40, 30);
      ctx.fillRect(rx + 100, wy, 40, 30);
    }
    ctx.fillStyle = "#38bdf8";
  }

  // Paper Pavement Floor
  ctx.fillStyle = "#e2e8f0";
  ctx.fillRect(0, 1480, w, h - 1480);
  ctx.fillStyle = "#94a3b8";
  const roadScroll = (frame * 8) % 100;
  for (let gx = -100; gx < w + 100; gx += 80) {
    ctx.fillRect(gx - roadScroll, 1530, 45, 8);
  }

  // Multi-layered Paper Drop Shadow
  ctx.shadowColor = "rgba(0, 0, 0, 0.35)";
  ctx.shadowBlur = 16;
  ctx.shadowOffsetX = 10;
  ctx.shadowOffsetY = 12;

  // Far Limbs (Dark Indigo Paper)
  drawPaperPolygon(ctx, p.farThigh.polygon, "#1e3a8a");
  drawPaperPolygon(ctx, p.farCalf.polygon, "#1e3a8a");
  drawPaperPolygon(ctx, p.farFoot, "#0f172a");
  drawPaperPolygon(ctx, p.farArmUpper.polygon, "#b91c1c");
  drawPaperPolygon(ctx, p.farArmLower.polygon, "#fecdd3");

  // Torso / Coat (Vibrant Crimson Red Cardstock)
  drawPaperPolygon(ctx, p.backpack, "#f59e0b");
  drawPaperPolygon(ctx, p.torso, "#ef4444");
  drawPaperPolygon(ctx, p.neck, "#fde047");
  drawPaperPolygon(ctx, p.head, "#fef08a");
  drawPaperPolygon(ctx, p.hair, "#0f172a");

  // Near Limbs (Vibrant Royal Blue Paper)
  drawPaperPolygon(ctx, p.nearThigh.polygon, "#2563eb");
  drawPaperPolygon(ctx, p.nearCalf.polygon, "#2563eb");
  drawPaperPolygon(ctx, p.nearFoot, "#1e293b");
  drawPaperPolygon(ctx, p.nearArmUpper.polygon, "#dc2626");
  drawPaperPolygon(ctx, p.nearArmLower.polygon, "#fee2e2");
  drawPaperPolygon(ctx, p.nearHand, "#fef08a");

  // Footstep comic impact stars
  ctx.shadowBlur = 0;
  ctx.shadowOffsetX = 0;
  ctx.shadowOffsetY = 0;
  if (p.nearContact || p.farContact) {
    drawComicBurst(ctx, p.contactPointX, 1495, 45, "#ef4444", "#fbbf24");
  }
}

// ==========================================
// 05. CYBERPUNK NEON (Synthwave Neon Highway)
// ==========================================
function renderCyberNeon(
  ctx: CanvasRenderingContext2D,
  p: AdvancedWalkPose,
  frame: number,
  w: number,
  h: number
) {
  // Midnight Void
  ctx.fillStyle = "#090314";
  ctx.fillRect(0, 0, w, h);

  // Massive Glowing Synthwave Sun on the horizon
  const sunGrad = ctx.createLinearGradient(0, 900, 0, 1380);
  sunGrad.addColorStop(0, "#fbbf24");
  sunGrad.addColorStop(0.6, "#f43f5e");
  sunGrad.addColorStop(1, "#8b5cf6");
  ctx.fillStyle = sunGrad;
  ctx.beginPath();
  ctx.arc(w / 2, 1380, 220, Math.PI, 0);
  ctx.fill();

  // Neon Horizon City Skyline
  const neonScroll = (frame * 1.8) % 300;
  ctx.fillStyle = "#1e1035";
  for (let bx = -300; bx < w + 300; bx += 200) {
    const rx = bx - neonScroll;
    const bh = 380 + Math.sin(bx * 0.15) * 150;
    ctx.fillRect(rx, 1480 - bh, 160, bh);
    // Neon edge highlights
    ctx.strokeStyle = "#d946ef";
    ctx.lineWidth = 2;
    ctx.strokeRect(rx, 1480 - bh, 160, bh);
  }

  // Fast-Scrolling Perspective Neon Floor Grid
  ctx.strokeStyle = "rgba(0, 255, 255, 0.4)";
  ctx.lineWidth = 2;
  const horizonY = 1420;
  for (let x = -300; x <= w + 300; x += 100) {
    ctx.beginPath();
    ctx.moveTo(w / 2, horizonY);
    ctx.lineTo(x, h);
    ctx.stroke();
  }
  // Fast horizontal lines
  const gridSpeed = (frame * 14) % 60;
  for (let d = 0; d < 12; d++) {
    const y = horizonY + Math.pow((d * 60 + gridSpeed) / 720, 2.5) * (h - horizonY);
    if (y < h) {
      ctx.beginPath();
      ctx.moveTo(0, y);
      ctx.lineTo(w, y);
      ctx.stroke();
    }
  }

  // Multi-Pass Emissive Bloom Silhouette
  ctx.lineCap = "round";

  // Pass 1: Magenta Atmospheric Glow
  ctx.strokeStyle = "#d946ef";
  ctx.lineWidth = 14;
  ctx.shadowColor = "#d946ef";
  ctx.shadowBlur = 35;
  drawFullCharacterOutline(ctx, p);

  // Pass 2: Cyan Sharp Core
  ctx.strokeStyle = "#00ffff";
  ctx.lineWidth = 4;
  ctx.shadowColor = "#00ffff";
  ctx.shadowBlur = 12;
  drawFullCharacterOutline(ctx, p);

  // Pass 3: White High-Energy Core
  ctx.strokeStyle = "#ffffff";
  ctx.lineWidth = 1.5;
  ctx.shadowBlur = 4;
  drawFullCharacterOutline(ctx, p);

  // Floating Cyber Embers
  ctx.fillStyle = "#00ffff";
  for (let s = 0; s < 18; s++) {
    const ex = p.hipCenter.x + Math.sin(frame * 0.15 + s * 1.8) * 160;
    const ey = p.hipCenter.y + ((frame * 5 + s * 70) % 600) - 300;
    ctx.beginPath();
    ctx.arc(ex, ey, 3, 0, Math.PI * 2);
    ctx.fill();
  }
}

// ==========================================
// 06. CHALKBOARD SKETCH (Rich Slate Astronomy)
// ==========================================
function renderChalkboard(
  ctx: CanvasRenderingContext2D,
  p: AdvancedWalkPose,
  frame: number,
  w: number,
  h: number
) {
  // Rich dark slate blackboard
  ctx.fillStyle = "#16221c";
  ctx.fillRect(0, 0, w, h);

  // Background Chalk Constellations & Equations
  ctx.font = "italic 24px 'Times New Roman', serif";
  ctx.fillStyle = "rgba(255, 255, 255, 0.25)";
  ctx.fillText("∇ × E = -∂B/∂t", 100, 480);
  ctx.fillText("ψ(r, t) = A e^(i(k·r - ωt))", 100, 520);
  ctx.fillText("G_μν + Λg_μν = 8πG/c⁴ T_μν", 100, 560);

  // Chalkboard City Skyline (Scrolling slowly)
  const chalkScroll = (frame * 1.5) % 300;
  ctx.strokeStyle = "rgba(254, 240, 138, 0.2)";
  ctx.lineWidth = 2;
  for (let bx = -300; bx < w + 300; bx += 200) {
    const rx = bx - chalkScroll;
    ctx.strokeRect(rx, 1100, 160, 380);
  }

  // Rough Chalk Road
  ctx.strokeStyle = "#fef08a";
  ctx.lineWidth = 3;
  ctx.beginPath();
  ctx.moveTo(0, 1480);
  ctx.lineTo(w, 1480);
  ctx.stroke();

  // Character Hand-Drawn Chalk Hatching
  ctx.strokeStyle = "#fef08a";
  ctx.fillStyle = "rgba(254, 240, 138, 0.15)";
  ctx.lineWidth = 3.5;
  ctx.shadowColor = "#fef08a";
  ctx.shadowBlur = 10;

  drawChalkPolygon(ctx, p.farThigh.polygon);
  drawChalkPolygon(ctx, p.farCalf.polygon);
  drawChalkPolygon(ctx, p.farFoot);
  drawChalkPolygon(ctx, p.farArmUpper.polygon);
  drawChalkPolygon(ctx, p.farArmLower.polygon);

  drawChalkPolygon(ctx, p.backpack);
  drawChalkPolygon(ctx, p.torso);
  drawChalkPolygon(ctx, p.neck);
  drawChalkPolygon(ctx, p.head);
  drawChalkPolygon(ctx, p.hair);

  ctx.strokeStyle = "#ffffff";
  ctx.fillStyle = "rgba(255, 255, 255, 0.25)";
  drawChalkPolygon(ctx, p.nearThigh.polygon);
  drawChalkPolygon(ctx, p.nearCalf.polygon);
  drawChalkPolygon(ctx, p.nearFoot);
  drawChalkPolygon(ctx, p.nearArmUpper.polygon);
  drawChalkPolygon(ctx, p.nearArmLower.polygon);
  drawChalkPolygon(ctx, p.nearHand);
}

// ==========================================
// 07. POP-ART COMIC (Explosive Comic Street)
// ==========================================
function renderComic(
  ctx: CanvasRenderingContext2D,
  p: AdvancedWalkPose,
  frame: number,
  w: number,
  h: number
) {
  // Vibrant Pop-Art Cadmium Yellow Sky
  ctx.fillStyle = "#facc15";
  ctx.fillRect(0, 0, w, h);

  // Red Ben-Day Halftone Dot Screen
  ctx.fillStyle = "rgba(220, 38, 38, 0.22)";
  for (let x = 0; x < w; x += 32) {
    for (let y = 0; y < h; y += 32) {
      ctx.beginPath();
      ctx.arc(x, y, 5, 0, Math.PI * 2);
      ctx.fill();
    }
  }

  // Scrolling Bold Comic Buildings
  const comicScroll = (frame * 3) % 320;
  ctx.fillStyle = "#3b82f6";
  ctx.strokeStyle = "#000000";
  ctx.lineWidth = 6;
  for (let bx = -320; bx < w + 320; bx += 260) {
    const rx = bx - comicScroll;
    ctx.fillRect(rx, 750, 180, 730);
    ctx.strokeRect(rx, 750, 180, 730);
  }

  // Bold Comic Road
  ctx.fillStyle = "#ffffff";
  ctx.fillRect(0, 1480, w, h - 1480);
  ctx.strokeStyle = "#000000";
  ctx.lineWidth = 8;
  ctx.strokeRect(0, 1480, w, h - 1480);

  // Heavy Ink Contours (8px) with Primary Fills
  ctx.strokeStyle = "#000000";
  ctx.lineWidth = 7;
  ctx.lineJoin = "round";

  // Far Limbs (Cobalt Blue)
  ctx.fillStyle = "#1d4ed8";
  drawClosedFilledPath(ctx, p.farThigh.polygon);
  drawClosedFilledPath(ctx, p.farCalf.polygon);
  drawClosedFilledPath(ctx, p.farFoot);
  drawClosedFilledPath(ctx, p.farArmUpper.polygon);
  drawClosedFilledPath(ctx, p.farArmLower.polygon);

  // Torso / Jacket (Crimson Red)
  ctx.fillStyle = "#dc2626";
  ctx.fillStyle = "#f97316";
  drawClosedFilledPath(ctx, p.backpack);
  ctx.fillStyle = "#ef4444";
  drawClosedFilledPath(ctx, p.torso);
  ctx.fillStyle = "#ffffff";
  drawClosedFilledPath(ctx, p.head);
  ctx.fillStyle = "#000000";
  drawClosedFilledPath(ctx, p.hair);

  // Near Limbs (Vibrant Cyan & White)
  ctx.fillStyle = "#2563eb";
  drawClosedFilledPath(ctx, p.nearThigh.polygon);
  drawClosedFilledPath(ctx, p.nearCalf.polygon);
  ctx.fillStyle = "#000000";
  drawClosedFilledPath(ctx, p.nearFoot);
  ctx.fillStyle = "#ffffff";
  drawClosedFilledPath(ctx, p.nearArmUpper.polygon);
  drawClosedFilledPath(ctx, p.nearArmLower.polygon);
  drawClosedFilledPath(ctx, p.nearHand);

  // Comic Action Text Bubble on Footstep
  if (p.nearContact || p.farContact) {
    const contactX = p.contactPointX;
    ctx.fillStyle = "#ffffff";
    ctx.strokeStyle = "#000000";
    ctx.lineWidth = 5;
    ctx.strokeRect(contactX + 30, 1430, 130, 50);
    ctx.fillRect(contactX + 30, 1430, 130, 50);
    ctx.font = "bold 26px 'Impact', sans-serif";
    ctx.fillStyle = "#dc2626";
    ctx.fillText("STEP!", contactX + 60, 1466);
  }
}

// ==========================================
// 08. VOXEL / BRICK GRID (Lego Voxel Metropolis)
// ==========================================
function renderVoxel(
  ctx: CanvasRenderingContext2D,
  p: AdvancedWalkPose,
  frame: number,
  w: number,
  h: number
) {
  // Clean Modern Slate Backdrop
  ctx.fillStyle = "#0b132b";
  ctx.fillRect(0, 0, w, h);

  // Scrolling Voxel City Towers
  const voxelScroll = (frame * 2.8) % 300;
  ctx.fillStyle = "#1c2541";
  for (let bx = -300; bx < w + 300; bx += 220) {
    const rx = bx - voxelScroll;
    const bh = 550 + Math.sin(bx * 0.2) * 200;
    ctx.fillRect(rx, 1480 - bh, 160, bh);
    // Voxel brick line divisions
    ctx.strokeStyle = "rgba(56, 189, 248, 0.2)";
    ctx.lineWidth = 1;
    for (let by = 1480 - bh; by < 1480; by += 35) {
      ctx.strokeRect(rx, by, 160, 35);
    }
  }

  // Checkered Voxel Road
  const tileSize = 60;
  const tileScroll = (frame * 8) % tileSize;
  for (let x = -tileSize; x < w + tileSize; x += tileSize) {
    for (let y = 1480; y < h; y += tileSize) {
      const isEven = ((x + y) / tileSize) % 2 === 0;
      ctx.fillStyle = isEven ? "#1e293b" : "#0f172a";
      ctx.fillRect(x - tileScroll, y, tileSize, tileSize);
    }
  }

  // Draw Character as Stacked 3D Cubic Voxels
  const cubeSize = 34;
  drawVoxelLimbCubes(ctx, p.farThigh.polygon, cubeSize, "#0284c7", "#0369a1");
  drawVoxelLimbCubes(ctx, p.farCalf.polygon, cubeSize, "#0284c7", "#0369a1");
  drawVoxelLimbCubes(ctx, p.farArmUpper.polygon, cubeSize, "#475569", "#334155");

  drawVoxelLimbCubes(ctx, p.backpack, cubeSize, "#f59e0b", "#d97706");
  drawVoxelLimbCubes(ctx, p.torso, cubeSize * 1.2, "#38bdf8", "#0284c7");
  drawVoxelLimbCubes(ctx, p.head, cubeSize * 1.3, "#fde047", "#eab308");

  drawVoxelLimbCubes(ctx, p.nearThigh.polygon, cubeSize, "#38bdf8", "#0284c7");
  drawVoxelLimbCubes(ctx, p.nearCalf.polygon, cubeSize, "#38bdf8", "#0284c7");
  drawVoxelLimbCubes(ctx, p.nearArmUpper.polygon, cubeSize, "#94a3b8", "#64748b");
  drawVoxelLimbCubes(ctx, p.nearArmLower.polygon, cubeSize, "#cbd5e1", "#94a3b8");
}

// ==========================================
// 09. TACTILE CLAYMATION (Studio Clay Cyclorama)
// ==========================================
function renderClay(
  ctx: CanvasRenderingContext2D,
  p: AdvancedWalkPose,
  frame: number,
  w: number,
  h: number
) {
  // Warm Studio Cyclorama Lighting
  const bgGrad = ctx.createRadialGradient(w / 2, h * 0.45, 100, w / 2, h * 0.45, 950);
  bgGrad.addColorStop(0, "#5a4537");
  bgGrad.addColorStop(0.7, "#291c14");
  bgGrad.addColorStop(1, "#120a06");
  ctx.fillStyle = bgGrad;
  ctx.fillRect(0, 0, w, h);

  // Sculpted Clay Buildings in the Background
  const clayScroll = (frame * 1.5) % 350;
  ctx.fillStyle = "#3e2e24";
  for (let bx = -350; bx < w + 350; bx += 260) {
    const rx = bx - clayScroll;
    ctx.beginPath();
    ctx.roundRect(rx, 850, 180, 630, 25);
    ctx.fill();
  }

  // Soft Studio Clay Contact Shadow
  ctx.fillStyle = "rgba(0, 0, 0, 0.55)";
  ctx.beginPath();
  ctx.ellipse(p.hipCenter.x, 1495, 160, 30, 0, 0, Math.PI * 2);
  ctx.fill();

  // Tactile Plasticine Terracotta & Cream Clay
  drawClayPolygon(ctx, p.farThigh.polygon, "#c2410c", "#7c2d12");
  drawClayPolygon(ctx, p.farCalf.polygon, "#c2410c", "#7c2d12");
  drawClayPolygon(ctx, p.farFoot, "#7c2d12", "#451a03");
  drawClayPolygon(ctx, p.farArmUpper.polygon, "#9a3412", "#7c2d12");
  drawClayPolygon(ctx, p.farArmLower.polygon, "#fed7aa", "#ea580c");

  drawClayPolygon(ctx, p.backpack, "#d97706", "#92400e");
  drawClayPolygon(ctx, p.torso, "#f97316", "#c2410c");
  drawClayPolygon(ctx, p.neck, "#fed7aa", "#fb923c");
  drawClayPolygon(ctx, p.head, "#fed7aa", "#fb923c");
  drawClayPolygon(ctx, p.hair, "#451a03", "#1f0c02");

  drawClayPolygon(ctx, p.nearThigh.polygon, "#ea580c", "#9a3412");
  drawClayPolygon(ctx, p.nearCalf.polygon, "#ea580c", "#9a3412");
  drawClayPolygon(ctx, p.nearFoot, "#7c2d12", "#451a03");
  drawClayPolygon(ctx, p.nearArmUpper.polygon, "#f97316", "#c2410c");
  drawClayPolygon(ctx, p.nearArmLower.polygon, "#fed7aa", "#ea580c");
  drawClayPolygon(ctx, p.nearHand, "#fed7aa", "#fb923c");
}

// ==========================================
// 10. CINEMATIC STUDIO 3D (Reflective Obsidian)
// ==========================================
function renderCinematic(
  ctx: CanvasRenderingContext2D,
  p: AdvancedWalkPose,
  frame: number,
  w: number,
  h: number
) {
  // Luxury Dark Gunmetal Stage
  const spotGrad = ctx.createRadialGradient(
    p.headCenter.x,
    p.headCenter.y,
    60,
    p.headCenter.x,
    p.headCenter.y,
    900
  );
  spotGrad.addColorStop(0, "#1e293b");
  spotGrad.addColorStop(0.5, "#0f172a");
  spotGrad.addColorStop(1, "#020617");
  ctx.fillStyle = spotGrad;
  ctx.fillRect(0, 0, w, h);

  // Wet Reflective Asphalt Floor
  ctx.fillStyle = "rgba(56, 189, 248, 0.12)";
  ctx.fillRect(0, 1480, w, h - 1480);

  // Parallax Layer: Drifting Anamorphic Bokeh Lights
  for (let b = 0; b < 10; b++) {
    const bx = ((frame * 2.5 + b * 140) % (w + 200)) - 100;
    const by = 800 + Math.sin(b * 1.5) * 350;
    const bGrad = ctx.createRadialGradient(bx, by, 2, bx, by, 60);
    bGrad.addColorStop(0, "rgba(56, 189, 248, 0.4)");
    bGrad.addColorStop(1, "rgba(56, 189, 248, 0)");
    ctx.fillStyle = bGrad;
    ctx.beginPath();
    ctx.arc(bx, by, 60, 0, Math.PI * 2);
    ctx.fill();
  }

  // Brushed Titanium & Obsidian Shaders with Anamorphic Rim Lighting
  ctx.shadowColor = "#38bdf8";
  ctx.shadowBlur = 24;

  drawMetallicPolygon(ctx, p.farThigh.polygon, "#334155", "#0f172a");
  drawMetallicPolygon(ctx, p.farCalf.polygon, "#334155", "#0f172a");
  drawMetallicPolygon(ctx, p.farArmUpper.polygon, "#1e293b", "#020617");

  drawMetallicPolygon(ctx, p.backpack, "#0284c7", "#0369a1");
  drawMetallicPolygon(ctx, p.torso, "#64748b", "#334155");
  drawMetallicPolygon(ctx, p.head, "#94a3b8", "#475569");
  drawMetallicPolygon(ctx, p.hair, "#020617", "#0f172a");

  ctx.shadowBlur = 32;
  drawMetallicPolygon(ctx, p.nearThigh.polygon, "#64748b", "#334155");
  drawMetallicPolygon(ctx, p.nearCalf.polygon, "#64748b", "#334155");
  drawMetallicPolygon(ctx, p.nearArmUpper.polygon, "#94a3b8", "#475569");
  drawMetallicPolygon(ctx, p.nearArmLower.polygon, "#cbd5e1", "#64748b");
  drawMetallicPolygon(ctx, p.nearHand, "#94a3b8", "#475569");

  // Anamorphic horizontal lens flare streak passing through chest
  ctx.shadowBlur = 0;
  const flareGrad = ctx.createLinearGradient(0, p.chestCenter.y, w, p.chestCenter.y);
  flareGrad.addColorStop(0, "rgba(56, 189, 248, 0)");
  flareGrad.addColorStop(0.5, "rgba(255, 255, 255, 0.85)");
  flareGrad.addColorStop(1, "rgba(56, 189, 248, 0)");
  ctx.fillStyle = flareGrad;
  ctx.fillRect(0, p.chestCenter.y - 2, w, 4);
}

// ==========================================
// HELPER DRAWING PRIMITIVES
// ==========================================
function drawFilledPolygon(ctx: CanvasRenderingContext2D, pts: Point2D[]) {
  if (pts.length === 0) return;
  ctx.beginPath();
  ctx.moveTo(pts[0].x, pts[0].y);
  for (let i = 1; i < pts.length; i++) {
    ctx.lineTo(pts[i].x, pts[i].y);
  }
  ctx.closePath();
  ctx.fill();
  ctx.stroke();
}

function drawPolygonWithAscii(
  ctx: CanvasRenderingContext2D,
  pts: Point2D[],
  frame: number,
  spacing: number
) {
  const chars = "@%#*+=-:. ";
  for (let i = 0; i < pts.length; i++) {
    const a = pts[i];
    const b = pts[(i + 1) % pts.length];
    const dist = Math.hypot(b.x - a.x, b.y - a.y);
    const steps = Math.max(1, Math.floor(dist / spacing));
    for (let s = 0; s < steps; s++) {
      const t = s / steps;
      const x = a.x + (b.x - a.x) * t;
      const y = a.y + (b.y - a.y) * t;
      const ch = chars[(s + i + frame) % chars.length];
      ctx.fillText(ch, x, y);
    }
  }
}

function drawFacetedLimb(
  ctx: CanvasRenderingContext2D,
  limb: VolumetricLimb,
  colorA: string,
  colorB: string
) {
  const pts = limb.polygon;
  ctx.fillStyle = colorA;
  ctx.beginPath();
  ctx.moveTo(pts[0].x, pts[0].y);
  ctx.lineTo(pts[1].x, pts[1].y);
  ctx.lineTo(pts[2].x, pts[2].y);
  ctx.closePath();
  ctx.fill();

  ctx.fillStyle = colorB;
  ctx.beginPath();
  ctx.moveTo(pts[0].x, pts[0].y);
  ctx.lineTo(pts[2].x, pts[2].y);
  ctx.lineTo(pts[3].x, pts[3].y);
  ctx.closePath();
  ctx.fill();
}

function drawFacetedPolygon(
  ctx: CanvasRenderingContext2D,
  pts: Point2D[],
  colorA: string,
  colorB: string
) {
  if (pts.length < 3) return;
  ctx.fillStyle = colorA;
  ctx.beginPath();
  ctx.moveTo(pts[0].x, pts[0].y);
  ctx.lineTo(pts[1].x, pts[1].y);
  ctx.lineTo(pts[2].x, pts[2].y);
  ctx.closePath();
  ctx.fill();

  if (pts.length > 3) {
    ctx.fillStyle = colorB;
    ctx.beginPath();
    ctx.moveTo(pts[0].x, pts[0].y);
    ctx.lineTo(pts[2].x, pts[2].y);
    ctx.lineTo(pts[3].x, pts[3].y);
    ctx.closePath();
    ctx.fill();
  }
}

function drawPaperPolygon(ctx: CanvasRenderingContext2D, pts: Point2D[], color: string) {
  ctx.fillStyle = color;
  ctx.beginPath();
  ctx.moveTo(pts[0].x, pts[0].y);
  for (let i = 1; i < pts.length; i++) {
    ctx.lineTo(pts[i].x, pts[i].y);
  }
  ctx.closePath();
  ctx.fill();
}

function drawFullCharacterOutline(ctx: CanvasRenderingContext2D, p: AdvancedWalkPose) {
  drawClosedPath(ctx, p.farThigh.polygon);
  drawClosedPath(ctx, p.farCalf.polygon);
  drawClosedPath(ctx, p.farArmUpper.polygon);
  drawClosedPath(ctx, p.backpack);
  drawClosedPath(ctx, p.torso);
  drawClosedPath(ctx, p.head);
  drawClosedPath(ctx, p.nearThigh.polygon);
  drawClosedPath(ctx, p.nearCalf.polygon);
  drawClosedPath(ctx, p.nearArmUpper.polygon);
  drawClosedPath(ctx, p.nearArmLower.polygon);
}

function drawClosedPath(ctx: CanvasRenderingContext2D, pts: Point2D[]) {
  if (pts.length === 0) return;
  ctx.beginPath();
  ctx.moveTo(pts[0].x, pts[0].y);
  for (let i = 1; i < pts.length; i++) {
    ctx.lineTo(pts[i].x, pts[i].y);
  }
  ctx.closePath();
  ctx.stroke();
}

function drawClosedFilledPath(ctx: CanvasRenderingContext2D, pts: Point2D[]) {
  if (pts.length === 0) return;
  ctx.beginPath();
  ctx.moveTo(pts[0].x, pts[0].y);
  for (let i = 1; i < pts.length; i++) {
    ctx.lineTo(pts[i].x, pts[i].y);
  }
  ctx.closePath();
  ctx.fill();
  ctx.stroke();
}

function drawChalkPolygon(ctx: CanvasRenderingContext2D, pts: Point2D[]) {
  if (pts.length === 0) return;
  ctx.beginPath();
  ctx.moveTo(pts[0].x, pts[0].y);
  for (let i = 1; i < pts.length; i++) {
    const rx = (Math.random() - 0.5) * 3;
    const ry = (Math.random() - 0.5) * 3;
    ctx.lineTo(pts[i].x + rx, pts[i].y + ry);
  }
  ctx.closePath();
  ctx.fill();
  ctx.stroke();
}

function drawVoxelLimbCubes(
  ctx: CanvasRenderingContext2D,
  pts: Point2D[],
  cubeSize: number,
  fillTop: string,
  fillSide: string
) {
  pts.forEach((pt) => {
    ctx.fillStyle = fillSide;
    ctx.fillRect(pt.x - cubeSize / 2, pt.y - cubeSize / 2, cubeSize, cubeSize);
    ctx.fillStyle = fillTop;
    ctx.fillRect(pt.x - cubeSize / 2, pt.y - cubeSize / 2, cubeSize, cubeSize * 0.4);
    ctx.strokeStyle = "rgba(0, 0, 0, 0.4)";
    ctx.lineWidth = 1.5;
    ctx.strokeRect(pt.x - cubeSize / 2, pt.y - cubeSize / 2, cubeSize, cubeSize);
  });
}

function drawClayPolygon(
  ctx: CanvasRenderingContext2D,
  pts: Point2D[],
  colorBase: string,
  colorDark: string
) {
  if (pts.length === 0) return;
  ctx.fillStyle = colorBase;
  ctx.strokeStyle = colorDark;
  ctx.lineWidth = 5;
  ctx.lineJoin = "round";
  ctx.beginPath();
  ctx.moveTo(pts[0].x, pts[0].y);
  for (let i = 1; i < pts.length; i++) {
    ctx.lineTo(pts[i].x, pts[i].y);
  }
  ctx.closePath();
  ctx.fill();
  ctx.stroke();
}

function drawMetallicPolygon(
  ctx: CanvasRenderingContext2D,
  pts: Point2D[],
  colorA: string,
  colorB: string
) {
  if (pts.length === 0) return;
  ctx.fillStyle = colorA;
  ctx.strokeStyle = "#38bdf8";
  ctx.lineWidth = 3;
  ctx.lineJoin = "round";
  ctx.beginPath();
  ctx.moveTo(pts[0].x, pts[0].y);
  for (let i = 1; i < pts.length; i++) {
    ctx.lineTo(pts[i].x, pts[i].y);
  }
  ctx.closePath();
  ctx.fill();
  ctx.stroke();
}

function drawComicBurst(
  ctx: CanvasRenderingContext2D,
  cx: number,
  cy: number,
  radius: number,
  fill: string,
  stroke: string
) {
  const spikes = 8;
  const step = Math.PI / spikes;
  ctx.beginPath();
  for (let i = 0; i < 2 * spikes; i++) {
    const r = i % 2 === 0 ? radius : radius * 0.45;
    const a = i * step;
    const x = cx + Math.cos(a) * r;
    const y = cy + Math.sin(a) * r;
    if (i === 0) ctx.moveTo(x, y);
    else ctx.lineTo(x, y);
  }
  ctx.closePath();
  ctx.fillStyle = fill;
  ctx.fill();
  ctx.strokeStyle = stroke;
  ctx.lineWidth = 4;
  ctx.stroke();
}
