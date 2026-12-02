import React, { useEffect, useLayoutEffect, useMemo, useState } from 'react';
import { ThreeCanvas } from '@remotion/three';
import { useThree } from '@react-three/fiber';
import { cancelRender, continueRender, delayRender, interpolate, staticFile, Easing } from 'remotion';
import * as THREE from 'three';
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js';
import { RoomEnvironment } from 'three/examples/jsm/environments/RoomEnvironment.js';

const CYAN = '#00E5CC';
const GOLD = '#FFD700';
const CRIMSON = '#FF2A55';
const EMERALD = '#10B981';
const AMBER = '#FF9F1C';

function mulberry32(seed: number) {
  return () => {
    seed |= 0;
    seed = (seed + 0x6d2b79f5) | 0;
    let t = Math.imul(seed ^ (seed >>> 15), 1 | seed);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

// Shared HDRI metallic environment (zero flat plastic materials)
const StudioEnv: React.FC = () => {
  const { gl, scene, advance } = useThree();
  useEffect(() => {
    const pmrem = new THREE.PMREMGenerator(gl);
    const env = pmrem.fromScene(new RoomEnvironment(), 0.04).texture;
    scene.environment = env;
    advance(performance.now());
    return () => {
      scene.environment = null;
      env.dispose();
      pmrem.dispose();
    };
  }, [gl, scene, advance]);
  return null;
};

// ───────────────────────────────────────────────────────────────────────────
// SCENE A: CINEMA COMBAT ARENA 3D (ACT 3 — SYNCHRONIZED 4-PHASE HOOK & DUCK)
// ───────────────────────────────────────────────────────────────────────────
const CombatCameraRig: React.FC<{
  combatFrame: number;
  snatchFrame: number;
  totalFrames: number;
  corePos: [number, number, number];
}> = ({ combatFrame, snatchFrame, totalFrames, corePos }) => {
  const { camera } = useThree();
  useLayoutEffect(() => {
    const cam = camera as THREE.PerspectiveCamera;
    const t = combatFrame / 30;
    const fPunch = Math.max(20, snatchFrame - 36);
    const diveStart = Math.max(snatchFrame + 24, totalFrames - 16);

    const pushZ = interpolate(
      combatFrame,
      [0, fPunch, snatchFrame, snatchFrame + 24, diveStart, totalFrames],
      [6.6, 5.65, 5.05, 5.35, 5.45, 2.15],
      {
        extrapolateLeft: 'clamp',
        extrapolateRight: 'clamp',
        easing: Easing.inOut(Easing.cubic),
      }
    );
    const arcX = interpolate(
      combatFrame,
      [0, fPunch, snatchFrame, snatchFrame + 26, totalFrames],
      [-0.95, -0.25, 0.32, 0.12, corePos[0]],
      {
        extrapolateLeft: 'clamp',
        extrapolateRight: 'clamp',
      }
    );
    const camY = interpolate(
      combatFrame,
      [0, fPunch, snatchFrame, diveStart, totalFrames],
      [0.72, 0.62, 0.48, 0.64, corePos[1]],
      {
        extrapolateLeft: 'clamp',
        extrapolateRight: 'clamp',
      }
    );

    const shakeAmp =
      combatFrame >= snatchFrame && combatFrame < snatchFrame + 12
        ? (1 - (combatFrame - snatchFrame) / 12) * 0.065
        : 0;
    const shakeX = Math.sin(combatFrame * 47) * shakeAmp;
    const shakeY = Math.cos(combatFrame * 61) * shakeAmp;

    cam.fov = interpolate(combatFrame, [0, fPunch, snatchFrame, diveStart, totalFrames], [39, 38, 35, 38, 52], {
      extrapolateLeft: 'clamp',
      extrapolateRight: 'clamp',
    });
    cam.position.set(arcX + shakeX, camY + shakeY, pushZ);
    const diveLookMix = interpolate(combatFrame, [diveStart, totalFrames], [0, 1], {
      extrapolateLeft: 'clamp',
      extrapolateRight: 'clamp',
    });
    cam.lookAt(corePos[0] * diveLookMix, 0.08 + (corePos[1] - 0.08) * diveLookMix, corePos[2] * diveLookMix);
    cam.rotateZ(Math.sin(t * 1.1) * 0.015 + (combatFrame >= snatchFrame - 16 && combatFrame <= snatchFrame + 16 ? -0.026 : 0));
    cam.updateProjectionMatrix();
  }, [camera, combatFrame, snatchFrame, totalFrames, corePos]);
  return null;
};

const CombatArenaContent: React.FC<{
  combatFrame: number;
  snatchFrame: number;
  totalFrames: number;
  scrollLeftModel: string;
  scrollRightModel: string;
}> = ({ combatFrame, snatchFrame, totalFrames, scrollLeftModel, scrollRightModel }) => {
  const { advance } = useThree();
  const [handle] = useState(() => delayRender('load cinema combat arena'));
  const [fighterA, setFighterA] = useState<any>(null); // SAFETY_FIREWALL (Obsidian + Blazing Crimson Joints)
  const [fighterB, setFighterB] = useState<any>(null); // AUTONOMOUS_AGENT (Titanium + Blazing Cyan Joints)
  const [scrollLeft, setScrollLeft] = useState<any>(null); // حماية السيرفر (Blender 3D Weighted Scroll)
  const [scrollRight, setScrollRight] = useState<any>(null); // الوكيل المخترق (Blender 3D Weighted Scroll)

  useEffect(() => {
    const loader = new GLTFLoader();
    loader.load(
      staticFile('models/mannequin.glb'),
      (g) => {
        g.scene.traverse((o: any) => {
          if (o.isMesh) {
            o.castShadow = true;
            o.receiveShadow = true;
            o.frustumCulled = false;
            const isJoint = o.material?.name === 'M_Joints';
            o.material = isJoint
              ? new THREE.MeshStandardMaterial({
                  color: CRIMSON,
                  emissive: CRIMSON,
                  emissiveIntensity: 2.8,
                  roughness: 0.2,
                  metalness: 0.3,
                  toneMapped: false,
                })
              : new THREE.MeshStandardMaterial({
                  color: '#1b2230',
                  metalness: 0.92,
                  roughness: 0.24,
                  envMapIntensity: 1.55,
                });
          }
        });
        setFighterA(g);
      },
      undefined,
      (err) => cancelRender(err)
    );
    loader.load(
      staticFile('models/mannequin.glb'),
      (g) => {
        g.scene.traverse((o: any) => {
          if (o.isMesh) {
            o.castShadow = true;
            o.receiveShadow = true;
            o.frustumCulled = false;
            const isJoint = o.material?.name === 'M_Joints';
            o.material = isJoint
              ? new THREE.MeshStandardMaterial({
                  color: CYAN,
                  emissive: CYAN,
                  emissiveIntensity: 2.8,
                  roughness: 0.2,
                  metalness: 0.3,
                  toneMapped: false,
                })
              : new THREE.MeshStandardMaterial({
                  color: '#223342',
                  metalness: 0.94,
                  roughness: 0.2,
                  envMapIntensity: 1.65,
                });
          }
        });
        setFighterB(g);
      },
      undefined,
      (err) => cancelRender(err)
    );
    loader.load(
      staticFile(scrollLeftModel),
      (g) => {
        g.scene.traverse((o: any) => {
          if (o.isMesh) {
            o.castShadow = true;
            o.receiveShadow = true;
            o.frustumCulled = false;
          }
        });
        setScrollLeft(g);
      },
      undefined,
      (err) => cancelRender(err)
    );
    loader.load(
      staticFile(scrollRightModel),
      (g) => {
        g.scene.traverse((o: any) => {
          if (o.isMesh) {
            o.castShadow = true;
            o.receiveShadow = true;
            o.frustumCulled = false;
          }
        });
        setScrollRight(g);
      },
      undefined,
      (err) => cancelRender(err)
    );
  }, [scrollLeftModel, scrollRightModel]);

  useEffect(() => {
    if (fighterA && fighterB && scrollLeft && scrollRight) {
      advance(performance.now());
      continueRender(handle);
    }
  }, [fighterA, fighterB, scrollLeft, scrollRight, advance, handle]);

  const rigA = useMemo(() => {
    if (!fighterA) return null;
    const m = new THREE.AnimationMixer(fighterA.scene);
    const idle = THREE.AnimationClip.findByName(fighterA.animations, 'Idle_Loop');
    const punch = THREE.AnimationClip.findByName(fighterA.animations, 'Punch_Cross');
    const actIdle = m.clipAction(idle);
    const actPunch = m.clipAction(punch);
    actPunch.setLoop(THREE.LoopOnce, 1);
    actPunch.clampWhenFinished = true;
    return { m, actIdle, actPunch, idleDur: idle.duration };
  }, [fighterA]);

  const rigB = useMemo(() => {
    if (!fighterB) return null;
    const m = new THREE.AnimationMixer(fighterB.scene);
    const idle = THREE.AnimationClip.findByName(fighterB.animations, 'Idle_Loop');
    // Real deep squat template in mannequin.glb (pelvis drops cleanly with feet locked on floor)
    const duck = THREE.AnimationClip.findByName(fighterB.animations, 'Crouch_Fwd_Loop');
    const victory = THREE.AnimationClip.findByName(fighterB.animations, 'Interact');
    const actIdle = m.clipAction(idle);
    const actDuck = m.clipAction(duck);
    const actVictory = m.clipAction(victory);
    actDuck.setLoop(THREE.LoopRepeat, Infinity);
    return { m, actIdle, actDuck, actVictory, idleDur: idle.duration, duckDur: duck.duration, victDur: victory.duration };
  }, [fighterB]);

  const setupScrollRig = (g: any) => {
    if (!g) return null;
    const m = new THREE.AnimationMixer(g.scene);
    const clip = THREE.AnimationClip.findByName(g.animations, 'Unfurl_Weighted') || g.animations[0];
    if (!clip) return null;
    const act = m.clipAction(clip);
    act.setLoop(THREE.LoopOnce, 1);
    act.clampWhenFinished = true;
    return { m, act, dur: clip.duration };
  };

  const rigScrollL = useMemo(() => setupScrollRig(scrollLeft), [scrollLeft]);
  const rigScrollR = useMemo(() => setupScrollRig(scrollRight), [scrollRight]);

  // 4-Phase Synchronized Action Timeline:
  // 1) 0 .. S-36: Both stand tall in Idle_Loop (A stalks into punching range)
  // 2) S-36 .. S-26: Fighter A lunges & throws Punch_Cross FIRST while Fighter B holds upright
  // 3) S-26 .. S+18: Fighter B drops into deep Crouch_Fwd_Loop squat directly underneath the hook & snatches core at S
  // 4) S+18 .. end: Fighter B springs upright triumphant holding the Quantum Core
  const fPunchStart = Math.max(10, snatchFrame - 36);
  const fDuckStart = Math.max(16, snatchFrame - 26);
  const fVictoryStart = snatchFrame + 18;

  // Craft 4 (00_THE_MISSING_FILM_EDITING_LAYER): 8fps Temporal Step-Printing on impact (camera keeps silky 30fps!)
  const visualFrame =
    combatFrame >= snatchFrame && combatFrame < snatchFrame + 15
      ? Math.floor(combatFrame / 3) * 3
      : combatFrame;

  useLayoutEffect(() => {
    if (rigA) {
      rigA.m.stopAllAction();
      if (visualFrame < fPunchStart) {
        rigA.actIdle.reset().play();
        rigA.m.setTime((visualFrame / 30) % rigA.idleDur);
      } else {
        rigA.actPunch.reset().play();
        rigA.m.setTime(Math.min(0.95, ((visualFrame - fPunchStart) / 48) * 0.95));
      }
    }
    if (rigB) {
      rigB.m.stopAllAction();
      if (visualFrame < fDuckStart) {
        rigB.actIdle.reset().play();
        rigB.m.setTime(((visualFrame + 12) / 30) % rigB.idleDur);
      } else if (visualFrame < fVictoryStart) {
        rigB.actDuck.reset().play();
        rigB.m.setTime(((visualFrame - fDuckStart) / 30) % rigB.duckDur);
      } else {
        rigB.actVictory.reset().play();
        rigB.m.setTime(((visualFrame - fVictoryStart) / 30) % rigB.victDur);
      }
    }
    const evalWeightedScrollTime = (cf: number, dropStart: number, dropEnd: number, retStart: number, retEnd: number, dur: number) => {
      const maxT = Math.max(0.01, dur - 0.001);
      if (cf < dropStart) return 0;
      if (cf <= dropEnd) return ((cf - dropStart) / (dropEnd - dropStart)) * maxT;
      if (cf < retStart) return maxT;
      if (cf < retEnd) return (1 - (cf - retStart) / (retEnd - retStart)) * maxT;
      return 0;
    };

    if (rigScrollL) {
      rigScrollL.m.stopAllAction();
      rigScrollL.act.reset().play();
      rigScrollL.m.setTime(evalWeightedScrollTime(combatFrame, 6, 38, snatchFrame - 2, snatchFrame + 8, rigScrollL.dur));
    }
    if (rigScrollR) {
      rigScrollR.m.stopAllAction();
      rigScrollR.act.reset().play();
      rigScrollR.m.setTime(evalWeightedScrollTime(combatFrame, 24, 56, snatchFrame - 2, snatchFrame + 8, rigScrollR.dur));
    }
  }, [rigA, rigB, rigScrollL, rigScrollR, visualFrame, combatFrame, snatchFrame, fPunchStart, fDuckStart, fVictoryStart]);

  // Close-Quarters Combat Range: Fighter A's extended fist passes directly OVER Fighter B's deeply squatted head
  const fighterAX = interpolate(combatFrame, [0, fPunchStart, snatchFrame, totalFrames], [-0.84, -0.50, -0.34, -0.44], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
  });
  const fighterBX = interpolate(
    combatFrame,
    [0, fDuckStart, snatchFrame, fVictoryStart, totalFrames],
    [0.74, 0.56, 0.30, 0.56, 0.58],
    {
      extrapolateLeft: 'clamp',
      extrapolateRight: 'clamp',
      easing: Easing.inOut(Easing.cubic),
    }
  );
  const duckDipFrac =
    combatFrame >= fDuckStart && combatFrame < fVictoryStart
      ? Math.sin(
          interpolate(combatFrame, [fDuckStart, fVictoryStart], [0, 1], {
            extrapolateLeft: 'clamp',
            extrapolateRight: 'clamp',
          }) * Math.PI
        )
      : 0;
  const fighterBY = -0.90;
  const fighterBRotX = duckDipFrac * 0.14;
  const fighterBRotZ = 0;

  // Architectural monolith server towers receding in background
  const monoliths = useMemo(() => {
    const rows = [-4.0, -7.2, -10.6];
    const items: Array<{ x: number; z: number; side: 'L' | 'R' }> = [];
    for (const z of rows) {
      items.push({ x: -2.15, z, side: 'L' });
      items.push({ x: 2.15, z, side: 'R' });
    }
    return items;
  }, []);

  // Deterministic floating dust motes / sparks
  const motes = useMemo(() => {
    const r = mulberry32(404);
    return Array.from({ length: 40 }, () => ({
      x: (r() - 0.5) * 4.4,
      y: -0.6 + r() * 2.8,
      z: -4.5 + r() * 5.2,
      speed: 0.4 + r() * 0.8,
      phase: r() * Math.PI * 2,
      cyan: r() > 0.42,
      size: 0.015 + r() * 0.022,
    }));
  }, []);

  const snatched = combatFrame >= snatchFrame;
  const snatchProg = interpolate(combatFrame, [snatchFrame, snatchFrame + 32], [0, 1], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
    easing: Easing.out(Easing.cubic),
  });

  // Hand-Contact Inertia Physics:
  // 1) Approach magnetic spin-up & subtle quiver (S-18 .. S-9)
  // 2) Contact push to the LEFT (-0.17, -0.05, 0.19) with +0.28 rad tilt (S-9 .. S)
  // 3) Snatch yank-back to the RIGHT (+0.38, +0.44, +0.46) with elastic counter-tilt (S .. S+32)
  const approachSpin =
    combatFrame >= snatchFrame - 18
      ? interpolate(combatFrame, [snatchFrame - 18, snatchFrame], [0, 1.35], {
          extrapolateLeft: 'clamp',
          extrapolateRight: 'clamp',
        })
      : 0;
  const quiverX =
    combatFrame >= snatchFrame - 18 && combatFrame < snatchFrame - 7
      ? Math.sin(combatFrame * 2.4) * 0.012
      : 0;
  const quiverY =
    combatFrame >= snatchFrame - 18 && combatFrame < snatchFrame - 7
      ? Math.cos(combatFrame * 3.1) * 0.010
      : 0;

  const inertiaPush =
    combatFrame >= snatchFrame - 9 && combatFrame < snatchFrame
      ? interpolate(combatFrame, [snatchFrame - 9, snatchFrame], [0, 1], {
          extrapolateLeft: 'clamp',
          extrapolateRight: 'clamp',
          easing: Easing.out(Easing.cubic),
        })
      : 0;

  const corePos: [number, number, number] = snatched
    ? [
        interpolate(snatchProg, [0, 1], [-0.17, 0.38]),
        interpolate(snatchProg, [0, 1], [-0.05, 0.44]),
        interpolate(snatchProg, [0, 1], [0.19, 0.46]),
      ]
    : [
        quiverX - inertiaPush * 0.17,
        0.02 + Math.sin(combatFrame * 0.14) * 0.04 + quiverY - inertiaPush * 0.07,
        0.24 - inertiaPush * 0.05,
      ];

  const coreTiltZ = snatched
    ? interpolate(snatchProg, [0, 0.28, 1], [0.28, -0.18, 0.0], {
        extrapolateLeft: 'clamp',
        extrapolateRight: 'clamp',
      })
    : inertiaPush * 0.28;

  const showScrolls = combatFrame < snatchFrame + 8;

  const hookTrailOpacity =
    combatFrame >= fPunchStart + 8 && combatFrame <= snatchFrame + 6
      ? interpolate(
          combatFrame,
          [fPunchStart + 8, fPunchStart + 18, snatchFrame + 6],
          [0, 0.92, 0],
          { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' }
        )
      : 0;

  const coreRot = visualFrame * 0.06 + approachSpin;
  const shockScale = snatched ? 0.35 + snatchProg * 2.6 : 0.001;
  const shockOpacity = snatched ? Math.max(0, 1.0 - snatchProg) : 0;

  return (
    <>
      <StudioEnv />
      <CombatCameraRig combatFrame={combatFrame} snatchFrame={snatchFrame} totalFrames={totalFrames} corePos={corePos} />
      <color attach="background" args={['#040812']} />
      <fog attach="fog" args={['#040812', 5.5, 21]} />

      {/* Cinema 3-Point + Volumetric Rim Rig (WalkCinematicTest Standard) */}
      <hemisphereLight args={['#5b7aa8', '#080a10', 0.48]} />
      <directionalLight
        position={[1.4, 5.4, 3.4]}
        intensity={2.8}
        color="#ffe6cc"
        castShadow
        shadow-mapSize-width={2048}
        shadow-mapSize-height={2048}
        shadow-radius={4}
        shadow-camera-left={-3}
        shadow-camera-right={3}
        shadow-camera-top={3}
        shadow-camera-bottom={-3}
        shadow-bias={-0.0003}
        shadow-normalBias={0.02}
      />
      <directionalLight position={[-3.2, 2.8, -3.5]} intensity={4.6} color={CRIMSON} />
      <directionalLight position={[3.2, 2.8, -3.5]} intensity={4.6} color={CYAN} />
      <pointLight position={[-1.6, 1.4, 1.2]} intensity={3.2} distance={6} color={CRIMSON} />
      <pointLight position={[1.6, 1.4, 1.2]} intensity={3.2} distance={6} color={CYAN} />
      <pointLight position={[corePos[0], corePos[1] + 0.18, corePos[2] + 0.25]} intensity={snatched ? 6.5 : 3.5} distance={4.5} color={GOLD} />
      <pointLight position={[0, 1.48, 1.6]} intensity={1.15} distance={6.0} color="#ffe8be" />

      {/* Reflective Dark Obsidian Floor + True Real-Time Shadow Receiver + Radial Fighter Halos */}
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, -0.9, 0]} receiveShadow>
        <planeGeometry args={[40, 40]} />
        <meshStandardMaterial color="#020409" roughness={0.22} metalness={0.48} envMapIntensity={0.09} />
      </mesh>
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, -0.895, 0]} receiveShadow>
        <planeGeometry args={[20, 20]} />
        <shadowMaterial transparent opacity={0.68} color="#000000" />
      </mesh>
      <gridHelper args={[24, 24, '#13263a', '#09131f']} position={[0, -0.896, 0]} />
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[-0.64, -0.893, 0]}>
        <ringGeometry args={[0.25, 0.42, 48]} />
        <meshBasicMaterial color={CRIMSON} transparent opacity={0.22} toneMapped={false} />
      </mesh>
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0.64, -0.893, 0.06]}>
        <ringGeometry args={[0.25, 0.42, 48]} />
        <meshBasicMaterial color={CYAN} transparent opacity={0.22} toneMapped={false} />
      </mesh>
      {[-0.95, 0.95].map((laneX, idx) => (
        <mesh key={idx} rotation={[-Math.PI / 2, 0, 0]} position={[laneX, -0.892, -3.5]}>
          <planeGeometry args={[0.025, 16]} />
          <meshBasicMaterial color={idx === 0 ? CRIMSON : CYAN} toneMapped={false} />
        </mesh>
      ))}
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, -0.892, 0.18]}>
        <ringGeometry args={[0.36, 0.39, 48]} />
        <meshBasicMaterial color={GOLD} transparent opacity={snatched ? 0.2 : 0.65} toneMapped={false} />
      </mesh>

      {/* Architectural Cyber-Server Monoliths */}
      {monoliths.map((m, idx) => (
        <group key={idx} position={[m.x, 1.1, m.z]}>
          <mesh>
            <boxGeometry args={[0.65, 4.2, 0.65]} />
            <meshStandardMaterial color="#0b101b" roughness={0.35} metalness={0.85} />
          </mesh>
          <mesh position={[m.side === 'L' ? 0.33 : -0.33, 0.2, 0.22]}>
            <boxGeometry args={[0.015, 3.4, 0.025]} />
            <meshBasicMaterial color={m.side === 'L' ? CRIMSON : CYAN} toneMapped={false} />
          </mesh>
        </group>
      ))}

      {/* Floating Volumetric Sparks/Motes */}
      {motes.map((p, idx) => (
        <mesh key={idx} position={[p.x, p.y + Math.sin(combatFrame * 0.04 * p.speed + p.phase) * 0.15, p.z]}>
          <sphereGeometry args={[p.size, 8, 8]} />
          <meshBasicMaterial color={p.cyan ? CYAN : GOLD} transparent opacity={0.75} toneMapped={false} />
        </mesh>
      ))}

      {/* Fighter A: SAFETY_FIREWALL */}
      {fighterA && (
        <group position={[fighterAX, -0.9, 0.0]} rotation={[0, Math.PI * 0.46, 0]}>
          <primitive object={fighterA.scene} />
        </group>
      )}

      {/* Fighter B: AUTONOMOUS_AGENT */}
      {fighterB && (
        <group position={[fighterBX, fighterBY, 0.06]} rotation={[fighterBRotX, -Math.PI * 0.46, fighterBRotZ]}>
          <primitive object={fighterB.scene} />
        </group>
      )}

      {/* Sleek Dual-Layer Crimson Hook Motion-Slash Over Fighter B's Squatted Head */}
      {hookTrailOpacity > 0.02 && (
        <group position={[-0.12, 0.44, 0.12]} rotation={[Math.PI / 2, 0, -0.35]}>
          <mesh>
            <torusGeometry args={[0.62, 0.014, 10, 36, Math.PI * 0.55]} />
            <meshBasicMaterial color={CRIMSON} transparent opacity={hookTrailOpacity * 0.48} toneMapped={false} />
          </mesh>
          <mesh>
            <torusGeometry args={[0.62, 0.005, 10, 36, Math.PI * 0.50]} />
            <meshBasicMaterial color="#ffd6e0" transparent opacity={hookTrailOpacity * 0.82} toneMapped={false} />
          </mesh>
        </group>
      )}

      {/* Two Staggered Weighted Blender 3D Manuscripts Over Fighters (حماية السيرفر -> الوكيل المخترق) */}
      {showScrolls && scrollLeft && (
        <group position={[-0.43, 1.54, 0.22]} rotation={[0, 0.14, 0]} scale={[0.68, 0.68, 0.68]}>
          <primitive object={scrollLeft.scene} />
        </group>
      )}
      {showScrolls && scrollRight && (
        <group position={[0.43, 1.54, 0.22]} rotation={[0, -0.14, 0]} scale={[0.68, 0.68, 0.68]}>
          <primitive object={scrollRight.scene} />
        </group>
      )}

      {/* Procedural Sleek Quantum Answer-Key Core (Interactive Hand-Contact Inertia Physics) */}
      <group position={corePos} rotation={[0, 0, coreTiltZ]} scale={[0.92, 0.92, 0.92]}>
        {/* Inner Gold Octahedral Crystal */}
        <mesh rotation={[coreRot * 0.8, coreRot * 1.3, 0]}>
          <octahedronGeometry args={[0.145, 0]} />
          <meshStandardMaterial
            color={GOLD}
            emissive={AMBER}
            emissiveIntensity={snatched ? 1.8 : 0.95}
            metalness={1.0}
            roughness={0.14}
            envMapIntensity={2.0}
          />
        </mesh>
        {/* Inner Precision Gyroscope Ring (Gold) */}
        <mesh rotation={[Math.PI / 4 + coreRot * 0.9, coreRot * 0.6, 0]}>
          <torusGeometry args={[0.23, 0.011, 14, 48]} />
          <meshStandardMaterial color={GOLD} metalness={0.98} roughness={0.15} emissive={GOLD} emissiveIntensity={0.6} />
        </mesh>
        {/* Outer Electric Cyan Ring */}
        <mesh rotation={[-Math.PI / 3, coreRot * 1.1, coreRot * 0.5]}>
          <torusGeometry args={[0.29, 0.009, 14, 48]} />
          <meshBasicMaterial color={CYAN} toneMapped={false} />
        </mesh>
      </group>

      {/* Snatch Impact Expanding Energy Ring + 24 Radial Burst Sparks at Contact Point */}
      {snatched && shockOpacity > 0.02 && (
        <group position={[-0.17, -0.05, 0.19]}>
          <mesh rotation={[Math.PI / 2, 0, 0]} scale={[shockScale, shockScale, 1]}>
            <torusGeometry args={[0.42, 0.014, 10, 48]} />
            <meshBasicMaterial color={GOLD} transparent opacity={shockOpacity} toneMapped={false} />
          </mesh>
          {Array.from({ length: 24 }, (_, idx) => {
            const ang = (idx / 24) * Math.PI * 2;
            const dist = 0.25 + snatchProg * 1.25;
            return (
              <mesh key={idx} position={[Math.cos(ang) * dist, Math.sin(ang * 3) * 0.28 * snatchProg, Math.sin(ang) * dist]}>
                <sphereGeometry args={[0.020 * shockOpacity, 8, 8]} />
                <meshBasicMaterial color={idx % 2 === 0 ? GOLD : CYAN} toneMapped={false} />
              </mesh>
            );
          })}
        </group>
      )}
    </>
  );
};

export const CinemaCombatArena3D: React.FC<{
  combatFrame: number;
  snatchFrame: number;
  totalFrames?: number;
  scrollLeftModel?: string;
  scrollRightModel?: string;
}> = ({
  combatFrame,
  snatchFrame,
  totalFrames = 174,
  scrollLeftModel = 'models/scroll_server_guard.glb',
  scrollRightModel = 'models/scroll_rogue_agent.glb',
}) => (
  <ThreeCanvas
    shadows
    width={1080}
    height={1920}
    gl={{ antialias: true, toneMapping: THREE.ACESFilmicToneMapping, toneMappingExposure: 1.18 }}
    camera={{ fov: 39, near: 0.1, far: 50, position: [-0.95, 0.72, 6.6] }}
  >
    <CombatArenaContent
      combatFrame={combatFrame}
      snatchFrame={snatchFrame}
      totalFrames={totalFrames}
      scrollLeftModel={scrollLeftModel}
      scrollRightModel={scrollRightModel}
    />
  </ThreeCanvas>
);

// ───────────────────────────────────────────────────────────────────────────
// SCENE B: BIOLUMINESCENT 3D EVO GENOME DNA HELIX (ACT 4C — TRUE ONER SPIRAL)
// ───────────────────────────────────────────────────────────────────────────
const DNACameraRig: React.FC<{ localFrame: number; totalFrames: number }> = ({ localFrame, totalFrames }) => {
  const { camera } = useThree();
  useLayoutEffect(() => {
    const cam = camera as THREE.PerspectiveCamera;
    const diveStart = Math.max(24, totalFrames - 14);
    cam.position.z = interpolate(localFrame, [0, diveStart, totalFrames], [7.4, 4.9, 2.4], {
      extrapolateLeft: 'clamp',
      extrapolateRight: 'clamp',
      easing: Easing.inOut(Easing.cubic),
    });
    cam.position.y = interpolate(localFrame, [0, diveStart], [-0.55, 0.55], {
      extrapolateLeft: 'clamp',
      extrapolateRight: 'clamp',
    });
    cam.position.x = Math.sin(localFrame * 0.055) * 0.48;
    cam.lookAt(0, cam.position.y * 0.25, 0);
    cam.updateProjectionMatrix();
  }, [camera, localFrame, totalFrames]);
  return null;
};

const DNAHelixContent: React.FC<{ localFrame: number; totalFrames: number }> = ({ localFrame, totalFrames }) => {
  const rungs = useMemo(() => Array.from({ length: 24 }, (_, i) => i), []);

  // Two continuous luminous sugar-phosphate TubeGeometry backbones
  const { tubeGeoA, tubeGeoB } = useMemo(() => {
    const ptsA: THREE.Vector3[] = [];
    const ptsB: THREE.Vector3[] = [];
    const count = 24;
    const rad = 0.92;
    for (let i = 0; i < count; i++) {
      const t = i / (count - 1) - 0.5;
      const y = t * 6.8;
      const ang = i * 0.42;
      const x1 = Math.cos(ang) * rad;
      const z1 = Math.sin(ang) * rad;
      ptsA.push(new THREE.Vector3(x1, y, z1));
      ptsB.push(new THREE.Vector3(-x1, y, -z1));
    }
    const curveA = new THREE.CatmullRomCurve3(ptsA);
    const curveB = new THREE.CatmullRomCurve3(ptsB);
    return {
      tubeGeoA: new THREE.TubeGeometry(curveA, 96, 0.048, 10, false),
      tubeGeoB: new THREE.TubeGeometry(curveB, 96, 0.048, 10, false),
    };
  }, []);

  const bokeh = useMemo(() => {
    const r = mulberry32(808);
    return Array.from({ length: 55 }, () => ({
      x: (r() - 0.5) * 5.2,
      y: (r() - 0.5) * 7.8,
      z: -3.5 + r() * 4.5,
      size: 0.025 + r() * 0.055,
      emerald: r() > 0.35,
      phase: r() * Math.PI * 2,
    }));
  }, []);

  const spinY = localFrame * 0.055;

  return (
    <>
      <StudioEnv />
      <DNACameraRig localFrame={localFrame} totalFrames={totalFrames} />
      <color attach="background" args={['#020d0b']} />
      <fog attach="fog" args={['#020d0b', 4.5, 14]} />

      <ambientLight intensity={0.45} />
      <directionalLight position={[2.5, 4.0, 4.5]} intensity={2.2} color="#b8fff1" />
      <pointLight position={[-2.2, 1.5, 2.5]} intensity={4.5} color={EMERALD} />
      <pointLight position={[2.2, -1.5, 2.5]} intensity={4.0} color={CYAN} />
      <pointLight position={[0, 0, 2.8]} intensity={3.0} color={GOLD} />

      {/* Rotating Bioluminescent Double Helix */}
      <group rotation={[0.10, spinY, -0.26]} position={[0, 0.08, 0]}>
        {/* Continuous Sugar-Phosphate Backbones */}
        <mesh geometry={tubeGeoA}>
          <meshStandardMaterial
            color={CYAN}
            emissive={CYAN}
            emissiveIntensity={0.95}
            roughness={0.22}
            metalness={0.6}
          />
        </mesh>
        <mesh geometry={tubeGeoB}>
          <meshStandardMaterial
            color={EMERALD}
            emissive={EMERALD}
            emissiveIntensity={0.95}
            roughness={0.22}
            metalness={0.6}
          />
        </mesh>

        {rungs.map((i) => {
          const t = (i / (rungs.length - 1)) - 0.5;
          const y = t * 6.8;
          const ang = i * 0.42;
          const rad = 0.92;
          const x1 = Math.cos(ang) * rad;
          const z1 = Math.sin(ang) * rad;
          const x2 = -x1;
          const z2 = -z1;

          return (
            <group key={i} position={[0, y, 0]}>
              {/* Strand A Node */}
              <mesh position={[x1, 0, z1]}>
                <sphereGeometry args={[0.105, 16, 16]} />
                <meshStandardMaterial
                  color={CYAN}
                  emissive={CYAN}
                  emissiveIntensity={1.6}
                  roughness={0.18}
                  metalness={0.5}
                />
              </mesh>
              {/* Strand B Node */}
              <mesh position={[x2, 0, z2]}>
                <sphereGeometry args={[0.105, 16, 16]} />
                <meshStandardMaterial
                  color={EMERALD}
                  emissive={EMERALD}
                  emissiveIntensity={1.6}
                  roughness={0.18}
                  metalness={0.5}
                />
              </mesh>
              {/* Base-Pair Glowing Connector Bar */}
              <mesh rotation={[0, -ang, Math.PI / 2]}>
                <cylinderGeometry args={[0.028, 0.028, rad * 1.92, 10]} />
                <meshStandardMaterial
                  color={i % 3 === 0 ? GOLD : '#4df0c8'}
                  emissive={i % 3 === 0 ? AMBER : EMERALD}
                  emissiveIntensity={i % 3 === 0 ? 1.4 : 0.7}
                  roughness={0.25}
                  metalness={0.7}
                />
              </mesh>
            </group>
          );
        })}
      </group>

      {/* Cellular Depth Bokeh Particles */}
      {bokeh.map((b, idx) => (
        <mesh key={idx} position={[b.x, b.y + Math.sin(localFrame * 0.05 + b.phase) * 0.14, b.z]}>
          <sphereGeometry args={[b.size, 10, 10]} />
          <meshBasicMaterial
            color={b.emerald ? EMERALD : CYAN}
            transparent
            opacity={0.42}
            toneMapped={false}
          />
        </mesh>
      ))}
    </>
  );
};

export const BioluminescentDNA3D: React.FC<{ localFrame: number; totalFrames?: number }> = ({
  localFrame,
  totalFrames = 69,
}) => (
  <ThreeCanvas
    width={1080}
    height={1920}
    gl={{ antialias: true, toneMapping: THREE.ACESFilmicToneMapping, toneMappingExposure: 1.15 }}
    camera={{ fov: 42, near: 0.1, far: 30, position: [0, -0.55, 7.4] }}
  >
    <DNAHelixContent localFrame={localFrame} totalFrames={totalFrames} />
  </ThreeCanvas>
);
