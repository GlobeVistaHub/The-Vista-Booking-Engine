import React from "react";

export interface Point2D {
  x: number;
  y: number;
}

export interface VolumetricLimb {
  polygon: Point2D[];
  jointA: Point2D;
  jointB: Point2D;
  center: Point2D;
  angle: number;
}

export interface AdvancedWalkPose {
  // Layer 1: Far Limbs (drawn behind torso)
  farArmUpper: VolumetricLimb;
  farArmLower: VolumetricLimb;
  farHand: Point2D[];
  farThigh: VolumetricLimb;
  farCalf: VolumetricLimb;
  farFoot: Point2D[];

  // Layer 2: Torso & Head
  torso: Point2D[];
  backpack: Point2D[];
  neck: Point2D[];
  head: Point2D[];
  hair: Point2D[];
  sunglasses: Point2D[];

  // Layer 3: Near Limbs (drawn in front of torso)
  nearThigh: VolumetricLimb;
  nearCalf: VolumetricLimb;
  nearFoot: Point2D[];
  nearArmUpper: VolumetricLimb;
  nearArmLower: VolumetricLimb;
  nearHand: Point2D[];

  // Biometrics & Contact
  hipCenter: Point2D;
  chestCenter: Point2D;
  headCenter: Point2D;
  nearContact: boolean;
  farContact: boolean;
  contactPointX: number;
}

/**
 * Creates a tapered capsule polygon between two points
 */
function createBoneCapsule(
  a: Point2D,
  b: Point2D,
  rA: number,
  rB: number
): VolumetricLimb {
  const angle = Math.atan2(b.y - a.y, b.x - a.x);
  const perp = angle + Math.PI / 2;

  const p1 = { x: a.x + Math.cos(perp) * rA, y: a.y + Math.sin(perp) * rA };
  const p2 = { x: a.x - Math.cos(perp) * rA, y: a.y - Math.sin(perp) * rA };
  const p3 = { x: b.x - Math.cos(perp) * rB, y: b.y - Math.sin(perp) * rB };
  const p4 = { x: b.x + Math.cos(perp) * rB, y: b.y + Math.sin(perp) * rB };

  return {
    polygon: [p1, p2, p3, p4],
    jointA: a,
    jointB: b,
    center: { x: (a.x + b.x) / 2, y: (a.y + b.y) / 2 },
    angle,
  };
}

/**
 * Computes physically accurate, forward-marching 3/4 side-view walk kinematics
 * Walking towards the RIGHT (+X). No moonwalking.
 */
export function calculateAdvancedWalkPose(
  frame: number,
  fps: number = 30,
  rootX: number = 520,
  groundY: number = 1480,
  scale: number = 1.05
): AdvancedWalkPose {
  // 1 full double-step cycle = 30 frames (1.00s @ 30fps)
  const cycle = 30;
  const rawPhase = (frame % cycle) / cycle; // 0 to 1
  const phase = rawPhase * Math.PI * 2; // 0 to 2*PI

  // Hip vertical bob: rises on passing position, drops on heel strike (twice per cycle)
  const hipBob = -Math.abs(Math.sin(phase)) * 20 * scale;

  // Pelvis root in 3/4 profile (walking towards the right)
  const pelvisY = groundY - 425 * scale + hipBob;
  const pelvisX = rootX;
  const hipCenter = { x: pelvisX, y: pelvisY };

  // Torso forward lean into the walk
  const spineLean = 0.14; // ~8 degrees forward lean
  const torsoHeight = 215 * scale;
  const chestX = pelvisX + Math.sin(spineLean) * torsoHeight;
  const chestY = pelvisY - Math.cos(spineLean) * torsoHeight;
  const chestCenter = { x: chestX, y: chestY };

  // Head and neck
  const neckBase = { x: chestX + 18 * scale, y: chestY - 25 * scale };
  const headCenter = {
    x: neckBase.x + 28 * scale,
    y: neckBase.y - 68 * scale,
  };

  // ==========================================
  // FORWARD WALKING KINEMATICS (TOWARDS RIGHT +X)
  // Phase 0 -> PI: STANCE (foot on ground, pushes backward)
  // Phase PI -> 2PI: SWING (foot lifts in air, knee bends, swings forward)
  // ==========================================
  const thighLen = 195 * scale;
  const calfLen = 190 * scale;
  const strideAmp = 0.58; // ~33 degrees max hip swing

  // --- Near Leg (Right Side) ---
  // When phase is 0 to PI: Stance phase. Thigh moves from +stride (front) to -stride (back).
  // When phase is PI to 2PI: Swing phase. Thigh swings from -stride (back) to +stride (front).
  const nearThighAngle = Math.cos(phase) * strideAmp;

  // Knee flexion: In stance, knee is nearly straight. In swing, knee bends DEEPLY (up to 1.1 rad = 63 deg)
  const isNearSwing = phase >= Math.PI;
  const nearKneeFlex = isNearSwing
    ? Math.pow(Math.sin(phase - Math.PI), 1.2) * 1.15 + 0.12
    : 0.08 + Math.sin(phase) * 0.08;

  const nearKneeAngle = nearThighAngle - nearKneeFlex;

  const nearHip = { x: pelvisX + 12 * scale, y: pelvisY + 5 * scale };
  const nearKnee = {
    x: nearHip.x + Math.sin(nearThighAngle) * thighLen,
    y: nearHip.y + Math.cos(nearThighAngle) * thighLen,
  };
  const nearAnkle = {
    x: nearKnee.x + Math.sin(nearKneeAngle) * calfLen,
    y: nearKnee.y + Math.cos(nearKneeAngle) * calfLen,
  };

  // Foot roll & lift
  const nearFootAngle = nearKneeAngle * 0.4;
  const nearFootTip = {
    x: nearAnkle.x + Math.cos(nearFootAngle) * 62 * scale,
    y: nearAnkle.y + 15 * scale + Math.sin(nearFootAngle) * 12 * scale,
  };
  const nearHeel = {
    x: nearAnkle.x - 22 * scale,
    y: nearAnkle.y + 15 * scale,
  };

  // --- Far Leg (Left Side, PI Phase Offset) ---
  const farPhase = (phase + Math.PI) % (Math.PI * 2);
  const farThighAngle = Math.cos(farPhase) * strideAmp;

  const isFarSwing = farPhase >= Math.PI;
  const farKneeFlex = isFarSwing
    ? Math.pow(Math.sin(farPhase - Math.PI), 1.2) * 1.15 + 0.12
    : 0.08 + Math.sin(farPhase) * 0.08;

  const farKneeAngle = farThighAngle - farKneeFlex;

  const farHip = { x: pelvisX - 12 * scale, y: pelvisY - 5 * scale };
  const farKnee = {
    x: farHip.x + Math.sin(farThighAngle) * thighLen,
    y: farHip.y + Math.cos(farThighAngle) * thighLen,
  };
  const farAnkle = {
    x: farKnee.x + Math.sin(farKneeAngle) * calfLen,
    y: farKnee.y + Math.cos(farKneeAngle) * calfLen,
  };

  const farFootAngle = farKneeAngle * 0.4;
  const farFootTip = {
    x: farAnkle.x + Math.cos(farFootAngle) * 62 * scale,
    y: farAnkle.y + 15 * scale + Math.sin(farFootAngle) * 12 * scale,
  };
  const farHeel = {
    x: farAnkle.x - 22 * scale,
    y: farAnkle.y + 15 * scale,
  };

  // ==========================================
  // ARMS KINEMATICS (FORWARD/BACK PENDULUM)
  // Near Arm swings BACK when Near Leg is FRONT (phase 0)
  // Far Arm swings FRONT when Near Leg is FRONT (phase 0)
  // Arms NEVER cross each other or the body!
  // ==========================================
  const upperArmLen = 138 * scale;
  const forearmLen = 125 * scale;
  const armAmp = 0.52;

  // --- Near Arm (Swings on near side) ---
  const nearArmAngle = -Math.cos(phase) * armAmp;
  // Forearm bends slightly forward on the forward swing
  const nearElbowFlex = Math.max(0, -Math.cos(phase)) * 0.45 + 0.22;
  const nearForearmAngle = nearArmAngle + nearElbowFlex;

  const nearShoulder = { x: chestX + 28 * scale, y: chestY - 12 * scale };
  const nearElbow = {
    x: nearShoulder.x + Math.sin(nearArmAngle) * upperArmLen,
    y: nearShoulder.y + Math.cos(nearArmAngle) * upperArmLen,
  };
  const nearWrist = {
    x: nearElbow.x + Math.sin(nearForearmAngle) * forearmLen,
    y: nearElbow.y + Math.cos(nearForearmAngle) * forearmLen,
  };
  const nearHandTip = {
    x: nearWrist.x + Math.sin(nearForearmAngle) * 36 * scale,
    y: nearWrist.y + Math.cos(nearForearmAngle) * 36 * scale,
  };

  // --- Far Arm (Swings behind torso) ---
  const farArmAngle = Math.cos(phase) * armAmp;
  const farElbowFlex = Math.max(0, Math.cos(phase)) * 0.45 + 0.22;
  const farForearmAngle = farArmAngle + farElbowFlex;

  const farShoulder = { x: chestX - 18 * scale, y: chestY - 18 * scale };
  const farElbow = {
    x: farShoulder.x + Math.sin(farArmAngle) * upperArmLen,
    y: farShoulder.y + Math.cos(farArmAngle) * upperArmLen,
  };
  const farWrist = {
    x: farElbow.x + Math.sin(farForearmAngle) * forearmLen,
    y: farElbow.y + Math.cos(farForearmAngle) * forearmLen,
  };
  const farHandTip = {
    x: farWrist.x + Math.sin(farForearmAngle) * 36 * scale,
    y: farWrist.y + Math.cos(farForearmAngle) * 36 * scale,
  };

  // Volumetric Limb Capsules
  const nearThigh = createBoneCapsule(nearHip, nearKnee, 38 * scale, 29 * scale);
  const nearCalf = createBoneCapsule(nearKnee, nearAnkle, 29 * scale, 21 * scale);
  const farThigh = createBoneCapsule(farHip, farKnee, 36 * scale, 27 * scale);
  const farCalf = createBoneCapsule(farKnee, farAnkle, 27 * scale, 19 * scale);

  const nearArmUpper = createBoneCapsule(nearShoulder, nearElbow, 26 * scale, 21 * scale);
  const nearArmLower = createBoneCapsule(nearElbow, nearWrist, 21 * scale, 16 * scale);
  const farArmUpper = createBoneCapsule(farShoulder, farElbow, 24 * scale, 19 * scale);
  const farArmLower = createBoneCapsule(farElbow, farWrist, 19 * scale, 14 * scale);

  // Volumetric Sneaker / Boot Polygons
  const nearFoot = [
    nearHeel,
    { x: nearHeel.x + 12 * scale, y: nearHeel.y - 20 * scale },
    { x: nearFootTip.x - 14 * scale, y: nearFootTip.y - 14 * scale },
    nearFootTip,
    { x: nearFootTip.x + 4 * scale, y: nearFootTip.y + 10 * scale },
    { x: nearHeel.x - 4 * scale, y: nearHeel.y + 10 * scale },
  ];

  const farFoot = [
    farHeel,
    { x: farHeel.x + 12 * scale, y: farHeel.y - 20 * scale },
    { x: farFootTip.x - 14 * scale, y: farFootTip.y - 14 * scale },
    farFootTip,
    { x: farFootTip.x + 4 * scale, y: farFootTip.y + 10 * scale },
    { x: farHeel.x - 4 * scale, y: farHeel.y + 10 * scale },
  ];

  // Hand Polygons
  const nearHand = [
    { x: nearWrist.x - 10 * scale, y: nearWrist.y },
    { x: nearWrist.x + 10 * scale, y: nearWrist.y },
    { x: nearHandTip.x + 8 * scale, y: nearHandTip.y },
    { x: nearHandTip.x - 8 * scale, y: nearHandTip.y },
  ];

  const farHand = [
    { x: farWrist.x - 9 * scale, y: farWrist.y },
    { x: farWrist.x + 9 * scale, y: farWrist.y },
    { x: farHandTip.x + 7 * scale, y: farHandTip.y },
    { x: farHandTip.x - 7 * scale, y: farHandTip.y },
  ];

  // Modern Overcoat / Jacket Torso
  const torso = [
    { x: chestX - 52 * scale, y: chestY - 18 * scale }, // Back collar
    { x: chestX + 46 * scale, y: chestY - 18 * scale }, // Lapel front
    { x: pelvisX + 42 * scale, y: pelvisY + 25 * scale }, // Front coat bottom
    { x: pelvisX - 45 * scale, y: pelvisY + 25 * scale }, // Back coat bottom
  ];

  // Tactical Backpack
  const backpack = [
    { x: chestX - 48 * scale, y: chestY - 12 * scale },
    { x: chestX - 92 * scale, y: chestY - 6 * scale },
    { x: chestX - 95 * scale, y: chestY + 98 * scale },
    { x: chestX - 44 * scale, y: chestY + 88 * scale },
  ];

  // Head Silhouette with Sunglasses & Sharp Jawline
  const headR = 44 * scale;
  const head = [
    { x: headCenter.x - headR * 0.85, y: headCenter.y - headR * 0.95 },
    { x: headCenter.x + headR * 0.65, y: headCenter.y - headR * 0.95 },
    { x: headCenter.x + headR * 1.25, y: headCenter.y - headR * 0.1 }, // Sharp nose
    { x: headCenter.x + headR * 0.92, y: headCenter.y + headR * 0.35 },
    { x: headCenter.x + headR * 1.05, y: headCenter.y + headR * 0.68 }, // Chin
    { x: headCenter.x + headR * 0.25, y: headCenter.y + headR * 1.08 }, // Jaw
    { x: headCenter.x - headR * 0.75, y: headCenter.y + headR * 0.72 },
  ];

  // Stylish Wind-Swept Hair
  const hair = [
    { x: headCenter.x - headR * 0.98, y: headCenter.y + headR * 0.1 },
    { x: headCenter.x - headR * 1.25, y: headCenter.y - headR * 0.6 },
    { x: headCenter.x - headR * 0.8, y: headCenter.y - headR * 1.2 },
    { x: headCenter.x + headR * 0.7, y: headCenter.y - headR * 1.2 },
    { x: headCenter.x + headR * 1.15, y: headCenter.y - headR * 0.6 },
    { x: headCenter.x + headR * 0.55, y: headCenter.y - headR * 0.55 },
  ];

  // Aviator Sunglasses
  const sunglasses = [
    { x: headCenter.x + headR * 0.25, y: headCenter.y - headR * 0.35 },
    { x: headCenter.x + headR * 1.1, y: headCenter.y - headR * 0.35 },
    { x: headCenter.x + headR * 0.95, y: headCenter.y + headR * 0.05 },
    { x: headCenter.x + headR * 0.35, y: headCenter.y + headR * 0.05 },
  ];

  const neck = [
    { x: neckBase.x - 20 * scale, y: neckBase.y },
    { x: neckBase.x + 20 * scale, y: neckBase.y },
    { x: headCenter.x + 12 * scale, y: headCenter.y + 38 * scale },
    { x: headCenter.x - 26 * scale, y: headCenter.y + 38 * scale },
  ];

  const nearContact = !isNearSwing && Math.abs(nearAnkle.y - (groundY - 15 * scale)) < 22;
  const farContact = !isFarSwing && Math.abs(farAnkle.y - (groundY - 15 * scale)) < 22;
  const contactPointX = nearContact ? nearFootTip.x : farFootTip.x;

  return {
    farArmUpper,
    farArmLower,
    farHand,
    farThigh,
    farCalf,
    farFoot,
    torso,
    backpack,
    neck,
    head,
    hair,
    sunglasses,
    nearThigh,
    nearCalf,
    nearFoot,
    nearArmUpper,
    nearArmLower,
    nearHand,
    hipCenter,
    chestCenter,
    headCenter,
    nearContact,
    farContact,
    contactPointX,
  };
}
