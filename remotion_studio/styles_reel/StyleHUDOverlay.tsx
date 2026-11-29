import React from "react";
import { StyleMeta } from "./StyleShaders";

interface StyleHUDOverlayProps {
  currentStyle: StyleMeta;
  styleIndex: number;
  totalStyles: number;
  frameInStyle: number;
  framesPerStyle: number;
  isArabic?: boolean;
}

export const StyleHUDOverlay: React.FC<StyleHUDOverlayProps> = ({
  currentStyle,
  styleIndex,
  totalStyles,
  frameInStyle,
  framesPerStyle,
  isArabic = false,
}) => {
  const progressRatio = frameInStyle / framesPerStyle;

  return (
    <div
      style={{
        position: "absolute",
        top: 0,
        left: 0,
        width: "100%",
        height: "100%",
        pointerEvents: "none",
        display: "flex",
        flexDirection: "column",
        justifyContent: "space-between",
        padding: "64px 44px",
        boxSizing: "border-box",
        fontFamily:
          "'Consolas', 'Segoe UI', system-ui, -apple-system, monospace",
      }}
    >
      {/* ==========================================
          TOP HEADER: 100% SOLID, STABLE, ZERO JITTER
          ========================================== */}
      <div>
        {/* Top 10-Segment Progress Rail (8px height, smooth fill) */}
        <div
          style={{
            display: "grid",
            gridTemplateColumns: `repeat(${totalStyles}, 1fr)`,
            gap: "8px",
            marginBottom: "32px",
          }}
        >
          {Array.from({ length: totalStyles }).map((_, idx) => {
            const isPassed = idx < styleIndex;
            const isCurrent = idx === styleIndex;
            return (
              <div
                key={idx}
                style={{
                  height: "8px",
                  borderRadius: "4px",
                  background: isPassed
                    ? currentStyle.paletteColor
                    : isCurrent
                    ? `linear-gradient(90deg, ${currentStyle.paletteColor} ${progressRatio * 100}%, rgba(255,255,255,0.2) 0%)`
                    : "rgba(255, 255, 255, 0.16)",
                  boxShadow:
                    isPassed || isCurrent
                      ? `0 0 14px ${currentStyle.paletteColor}aa`
                      : "none",
                }}
              />
            );
          })}
        </div>

        {/* Studio Badge & Clean Static Index Counter */}
        <div
          style={{
            display: "flex",
            justifyContent: "space-between",
            alignItems: "center",
            marginBottom: "14px",
          }}
        >
          <div
            style={{
              display: "flex",
              alignItems: "center",
              gap: isArabic ? "14px" : "12px",
              fontSize: isArabic ? "27px" : "19px",
              fontWeight: 900,
              letterSpacing: isArabic ? "0.05em" : "0.24em",
              color: "#ffffff",
              textTransform: "uppercase",
              background: "rgba(6, 10, 18, 0.90)",
              backdropFilter: "blur(20px)",
              padding: isArabic ? "14px 26px" : "10px 20px",
              borderRadius: "10px",
              border: "1.5px solid rgba(255, 255, 255, 0.18)",
              boxShadow: "0 6px 24px rgba(0, 0, 0, 0.9), 0 0 25px rgba(0, 0, 0, 0.7)",
              textShadow: "0 2px 8px rgba(0, 0, 0, 0.95), 0 0 4px rgba(0, 0, 0, 1)",
            }}
          >
            <span
              style={{
                display: "inline-block",
                width: isArabic ? "14px" : "11px",
                height: isArabic ? "14px" : "11px",
                borderRadius: "50%",
                background: currentStyle.paletteColor,
                boxShadow: `0 0 12px ${currentStyle.paletteColor}, 0 0 4px #ffffff`,
              }}
            />
            {isArabic ? (
              <span
                style={{
                  fontFamily: "'Tajawal', 'Segoe UI', system-ui, sans-serif",
                  fontWeight: 900,
                  fontSize: "27px",
                  letterSpacing: "0.04em",
                  direction: "rtl",
                }}
              >
                استوديو حرفين و لكن // حركة إجرائية
              </span>
            ) : (
              <span>GOODBRAINS STUDIO // PROCEDURAL MOTION</span>
            )}
          </div>

          {/* Clean Rock-Solid Counter Badge */}
          <div
            style={{
              height: isArabic ? "58px" : "44px",
              display: "flex",
              alignItems: "center",
              fontSize: isArabic ? "25px" : "22px",
              fontWeight: 900,
              letterSpacing: "0.15em",
              color: currentStyle.paletteColor,
              background: "rgba(10, 15, 26, 0.88)",
              backdropFilter: "blur(20px)",
              padding: isArabic ? "0 22px" : "0 18px",
              borderRadius: "10px",
              border: `1.5px solid ${currentStyle.paletteColor}66`,
              boxShadow: `0 0 20px ${currentStyle.paletteColor}33`,
            }}
          >
            {currentStyle.indexStr}
          </div>
        </div>

        {/* Main Kinetic Headline Card (Rock-Solid, No Jitter, Boosted Sizes) */}
        <div
          style={{
            position: "relative",
            background: "rgba(8, 12, 22, 0.88)",
            backdropFilter: "blur(24px)",
            padding: "26px 32px",
            borderRadius: "12px",
            border: `1.5px solid rgba(255, 255, 255, 0.14)`,
            borderLeft: `6px solid ${currentStyle.paletteColor}`,
            boxShadow: `0 24px 60px rgba(0,0,0,0.7), 0 0 35px ${currentStyle.paletteColor}25`,
          }}
        >
          {/* Tech Corner Reticles */}
          <div
            style={{
              position: "absolute",
              top: "8px",
              right: "12px",
              fontSize: "14px",
              letterSpacing: "0.2em",
              color: `${currentStyle.paletteColor}cc`,
              fontWeight: 800,
            }}
          >
            ┌─┐
          </div>
          <div
            style={{
              position: "absolute",
              bottom: "8px",
              right: "12px",
              fontSize: "14px",
              letterSpacing: "0.2em",
              color: `${currentStyle.paletteColor}cc`,
              fontWeight: 800,
            }}
          >
            └─┘
          </div>

          <div
            style={{
              fontSize: "52px",
              fontWeight: 900,
              letterSpacing: "0.04em",
              color: "#ffffff",
              lineHeight: 1.08,
              textTransform: "uppercase",
              textShadow: `0 0 30px ${currentStyle.paletteColor}aa`,
            }}
          >
            {currentStyle.name}
          </div>
          <div
            style={{
              marginTop: "10px",
              fontSize: "22px",
              fontWeight: 800,
              letterSpacing: "0.2em",
              color: currentStyle.paletteColor,
              textTransform: "uppercase",
              display: "flex",
              alignItems: "center",
              gap: "10px",
            }}
          >
            <span style={{ opacity: 0.65 }}>▸</span>
            {currentStyle.subtitle}
          </div>
        </div>
      </div>

      {/* =========================================================================
          CENTER VIEWPORT IS 100% CLEAN - ZERO TEXT / ZERO RETICLES OVER CHARACTER
          ========================================================================= */}
      <div style={{ flex: 1 }} />

      {/* ==========================================
          BOTTOM TERMINAL: ROCK-SOLID PROMPT & TELEMETRY
          ========================================== */}
      <div
        style={{
          background: "rgba(8, 12, 22, 0.92)",
          backdropFilter: "blur(26px)",
          padding: "28px 32px",
          borderRadius: "14px",
          border: "1.5px solid rgba(255, 255, 255, 0.16)",
          borderBottom: `5px solid ${currentStyle.paletteColor}`,
          boxShadow: `0 -24px 70px rgba(0,0,0,0.75), 0 0 40px ${currentStyle.paletteColor}30`,
          position: "relative",
        }}
      >
        {/* Terminal Header Bar */}
        <div
          style={{
            display: "flex",
            justifyContent: "space-between",
            alignItems: "center",
            marginBottom: "16px",
          }}
        >
          <div style={{ display: "flex", alignItems: "center", gap: "12px" }}>
            <div
              style={{
                width: "11px",
                height: "11px",
                borderRadius: "50%",
                background: currentStyle.paletteColor,
                boxShadow: `0 0 12px ${currentStyle.paletteColor}`,
              }}
            />
            <div
              style={{
                fontSize: "19px",
                fontWeight: 900,
                letterSpacing: "0.24em",
                color: "#ffffff",
                textTransform: "uppercase",
              }}
            >
              PROMPT KEYWORD TO COPY
            </div>
          </div>

          <div
            style={{
              fontSize: "13px",
              fontWeight: 800,
              letterSpacing: "0.18em",
              color: currentStyle.paletteColor,
              background: "rgba(255, 255, 255, 0.08)",
              padding: "5px 12px",
              borderRadius: "5px",
              border: `1px solid ${currentStyle.paletteColor}44`,
            }}
          >
            ACTIVE_PRESET
          </div>
        </div>

        {/* Dynamic High-Legibility Prompt Snippet (27px, Bold, Anti-Aliased, Zero Scratch) */}
        <div
          style={{
            fontSize: "27px",
            fontWeight: 700,
            lineHeight: 1.45,
            letterSpacing: "0.01em",
            color: "#ffffff",
            background: "rgba(255, 255, 255, 0.08)",
            padding: "20px 24px",
            borderRadius: "10px",
            borderLeft: `5px solid ${currentStyle.paletteColor}`,
            fontFamily: "'Consolas', 'Segoe UI', system-ui, sans-serif",
            WebkitFontSmoothing: "antialiased",
            textShadow: "0 2px 6px rgba(0, 0, 0, 0.9)",
            wordBreak: "break-word",
            boxSizing: "border-box",
          }}
        >
          "{currentStyle.promptSnippet}"
        </div>

        {/* Technical Engine Metrics Footer */}
        <div
          style={{
            marginTop: "18px",
            display: "flex",
            justifyContent: "space-between",
            fontSize: "15px",
            fontWeight: 800,
            letterSpacing: "0.14em",
            color: "rgba(255, 255, 255, 0.6)",
            textTransform: "uppercase",
          }}
        >
          <div>ENGINE: THREE.JS + GLSL // REMOTION</div>
          <div>BPM: 120 // 0% DIFFUSION BLUR</div>
        </div>
      </div>
    </div>
  );
};
