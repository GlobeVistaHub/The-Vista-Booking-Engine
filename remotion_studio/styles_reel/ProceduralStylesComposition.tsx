import React from "react";
import { useCurrentFrame, useVideoConfig, AbsoluteFill } from "remotion";
import { calculateAdvancedWalkPose } from "./ProceduralWalkRig";
import { STYLES_CATALOG, StyleCanvasRenderer } from "./StyleShaders";
import { StyleHUDOverlay } from "./StyleHUDOverlay";

export const PROCEDURAL_STYLES_DURATION = 360; // 10 styles * 36 frames = 12.0s @ 30fps

export const ProceduralStylesComposition: React.FC = () => {
  const frame = useCurrentFrame();
  const { width, height, fps } = useVideoConfig();

  const framesPerStyle = 36;
  const totalStyles = STYLES_CATALOG.length;

  const styleIndex = Math.min(
    Math.floor(frame / framesPerStyle),
    totalStyles - 1
  );
  const frameInStyle = frame % framesPerStyle;
  const currentStyle = STYLES_CATALOG[styleIndex];

  // For the Spider-Verse Paper style (#04) and Clay (#09), we apply stepped stop-motion cadence
  const isSteppedStyle = currentStyle.id === "paper" || currentStyle.id === "clay";
  const effectiveWalkFrame = isSteppedStyle
    ? Math.floor(frame / 2) * 2
    : frame;

  // Calculate advanced 3/4 side volumetric walk coordinates with true Z-depth limb pendulum
  const pose = calculateAdvancedWalkPose(effectiveWalkFrame, fps, width / 2 - 20, 1480, 1.08);

  // Style Slam Impact Flash (First 2 frames of every style transition)
  const isTransitionImpact = frameInStyle < 2;

  return (
    <AbsoluteFill
      style={{
        backgroundColor: "#000000",
        overflow: "hidden",
      }}
    >
      {/* 1. Procedural Style Canvas with Dynamic Parallax Worlds */}
      <StyleCanvasRenderer
        styleId={currentStyle.id}
        pose={pose}
        frame={effectiveWalkFrame}
        width={width}
        height={height}
      />

      {/* 2. Transition Shockwave / Flash */}
      {isTransitionImpact && (
        <AbsoluteFill
          style={{
            backgroundColor: currentStyle.paletteColor,
            opacity: frameInStyle === 0 ? 0.45 : 0.2,
            mixBlendMode: "screen",
            pointerEvents: "none",
          }}
        />
      )}

      {/* 3. Executive Technical HUD Overlay */}
      <StyleHUDOverlay
        currentStyle={currentStyle}
        styleIndex={styleIndex}
        totalStyles={totalStyles}
        frameInStyle={frameInStyle}
        framesPerStyle={framesPerStyle}
      />
    </AbsoluteFill>
  );
};
