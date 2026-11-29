import React, { useEffect, useLayoutEffect, useMemo, useState } from "react";
import {
  AbsoluteFill,
  cancelRender,
  continueRender,
  delayRender,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";
import { ThreeCanvas } from "@remotion/three";
import { useThree } from "@react-three/fiber";
import * as THREE from "three";
import { GLTFLoader } from "three/examples/jsm/loaders/GLTFLoader.js";
import { RoomEnvironment } from "three/examples/jsm/environments/RoomEnvironment.js";
import { STYLES_CATALOG } from "../styles_reel/StyleShaders";
import { StyleHUDOverlay } from "../styles_reel/StyleHUDOverlay";

export const WALK3D_TEST_DURATION = 120; // 4s = 3 full walk loops (40 frames each)

// ---- Tunables (adjust live in the studio) ----
const FACING = 1.0; // radians: 0 = toward camera, PI/2 = screen-right
const WALK_SPEED = 1.4; // m/s world scroll; tune until feet stop sliding
const LOOP_LEN = 36; // metres before the world repeats
const DIR = new THREE.Vector3(Math.sin(FACING), 0, Math.cos(FACING));
const SIDE = new THREE.Vector3(Math.cos(FACING), 0, -Math.sin(FACING));

function mulberry32(seed: number) {
  return () => {
    seed |= 0;
    seed = (seed + 0x6d2b79f5) | 0;
    let t = Math.imul(seed ^ (seed >>> 15), 1 | seed);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

/** Wrap an along-track coordinate into [-L/2, L/2). */
const wrap = (s: number, L: number) => ((((s % L) + L) % L) - L / 2);

const along = (a: number, off: number, y: number): [number, number, number] => [
  DIR.x * a + SIDE.x * off,
  y,
  DIR.z * a + SIDE.z * off,
];

// ---------- Mannequin (real skinned mocap walk) ----------
const Mannequin: React.FC<{ frame: number; fps: number }> = ({ frame, fps }) => {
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
            const isJoint = o.material?.name === "M_Joints";
            o.material = new THREE.MeshStandardMaterial({
              color: isJoint ? "#1b2330" : "#9fb4c9",
              metalness: isJoint ? 0.6 : 1,
              roughness: isJoint ? 0.45 : 0.26,
              envMapIntensity: 1.35,
            });
          }
        });
        setGltf(g);
        continueRender(handle);
      },
      undefined,
      (err) => cancelRender(err)
    );
  }, [handle]);

  const mixer = useMemo(() => {
    if (!gltf) return null;
    const m = new THREE.AnimationMixer(gltf.scene);
    const clip = THREE.AnimationClip.findByName(gltf.animations, "Walk_Loop");
    m.clipAction(clip).play();
    return m;
  }, [gltf]);

  useLayoutEffect(() => {
    if (!mixer || !gltf) return;
    mixer.setTime(frame / fps);
    gltf.scene.rotation.y = FACING;
  }, [mixer, gltf, frame, fps]);

  if (!gltf) return null;
  return <primitive object={gltf.scene} />;
};

// ---------- Environment / reflections ----------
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

// ---------- Camera: low tracking dolly with handheld drift ----------
const CameraRig: React.FC<{ frame: number; fps: number }> = ({ frame, fps }) => {
  const { camera } = useThree();
  useLayoutEffect(() => {
    const t = frame / fps;
    camera.position.set(
      0.35 + Math.sin(t * 0.7) * 0.28,
      0.78 + Math.sin(t * 1.3) * 0.035,
      5.0 - t * 0.16
    );
    camera.lookAt(0.05, 0.98, 0);
    camera.rotateZ(Math.sin(t * 1.9) * 0.012);
    camera.updateProjectionMatrix();
  }, [camera, frame, fps]);
  return null;
};

// ---------- World ----------
const World: React.FC<{ frame: number; fps: number }> = ({ frame, fps }) => {
  const dist = (frame / fps) * WALK_SPEED;

  const windowTex = useMemo(() => {
    const c = document.createElement("canvas");
    c.width = 256;
    c.height = 512;
    const g = c.getContext("2d")!;
    g.fillStyle = "#070b16";
    g.fillRect(0, 0, 256, 512);
    const r = mulberry32(7);
    for (let y = 12; y < 500; y += 22) {
      for (let x = 10; x < 246; x += 20) {
        if (r() > 0.45) {
          g.fillStyle = r() > 0.7 ? "#ffb347" : r() > 0.5 ? "#4fd1ff" : "#ffe9b0";
          g.globalAlpha = 0.55 + r() * 0.45;
          g.fillRect(x, y, 10, 11);
        }
      }
    }
    g.globalAlpha = 1;
    const tex = new THREE.CanvasTexture(c);
    tex.colorSpace = THREE.SRGBColorSpace;
    return tex;
  }, []);

  const skyTex = useMemo(() => {
    const c = document.createElement("canvas");
    c.width = 16;
    c.height = 512;
    const g = c.getContext("2d")!;
    const gr = g.createLinearGradient(0, 0, 0, 512);
    gr.addColorStop(0, "#0a1230");
    gr.addColorStop(0.45, "#1d3a66");
    gr.addColorStop(0.72, "#c4552e");
    gr.addColorStop(0.88, "#ff9a3c");
    gr.addColorStop(1, "#ffd08a");
    g.fillStyle = gr;
    g.fillRect(0, 0, 16, 512);
    const tex = new THREE.CanvasTexture(c);
    tex.colorSpace = THREE.SRGBColorSpace;
    return tex;
  }, []);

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
      {/* sunset sky wall */}
      <mesh position={[-DIR.x * 40 - SIDE.x * 0, 16, -52]} rotation={[0, 0, 0]}>
        <planeGeometry args={[220, 90]} />
        <meshBasicMaterial map={skyTex} toneMapped={false} fog={false} />
      </mesh>

      {/* wet asphalt */}
      <mesh rotation={[-Math.PI / 2, 0, 0]} receiveShadow>
        <planeGeometry args={[120, 120]} />
        <meshStandardMaterial color="#0c1119" roughness={0.3} metalness={0.35} envMapIntensity={0.6} />
      </mesh>

      {/* neon lane dashes */}
      {Array.from({ length: 12 }, (_, i) => {
        const a = wrap(i * 3 - dist, LOOP_LEN);
        return [1.7, -1.7].map((off, k) => (
          <mesh key={`d${i}-${k}`} position={along(a, off, 0.012)} rotation={[-Math.PI / 2, 0, -FACING]}>
            <planeGeometry args={[0.07, 1.3]} />
            <meshBasicMaterial color={k ? "#ff9a3c" : "#4fd1ff"} toneMapped={false} />
          </mesh>
        ));
      })}

      {/* lamp posts: far side + foreground silhouettes */}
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
              <meshBasicMaterial color="#ffd08a" toneMapped={false} />
            </mesh>
            <pointLight position={along(a, -2.4, 4.0)} color="#ffb36b" intensity={9} distance={9} decay={2} />
            <mesh position={along(wrap(i * 6 + 3 - dist, LOOP_LEN), 2.4, 1.6)}>
              <cylinderGeometry args={[0.04, 0.05, 3.2, 8]} />
              <meshStandardMaterial color="#05070b" roughness={0.9} />
            </mesh>
          </React.Fragment>
        );
      })}

      {/* skyline */}
      {buildings.map((b, i) => (
        <mesh key={`b${i}`} position={along(wrap(b.s - dist, LOOP_LEN), b.off, b.h / 2)}>
          <boxGeometry args={[b.w, b.h, b.w]} />
          <meshStandardMaterial
            color="#0a0f1c"
            emissive="#ffffff"
            emissiveMap={windowTex}
            emissiveIntensity={1.1}
            roughness={0.8}
          />
        </mesh>
      ))}
    </>
  );
};

// ---------- Composition ----------
export const WalkCinematicTest: React.FC = () => {
  const frame = useCurrentFrame();
  const { width, height, fps } = useVideoConfig();
  const style = STYLES_CATALOG[9];

  return (
    <AbsoluteFill style={{ backgroundColor: "#05070d" }}>
      <ThreeCanvas
        width={width}
        height={height}
        shadows
        gl={{ antialias: true, toneMapping: THREE.ACESFilmicToneMapping, toneMappingExposure: 1.15 }}
        camera={{ fov: 38, near: 0.1, far: 200, position: [0.35, 0.78, 5] }}
      >
        <color attach="background" args={["#0a1230"]} />
        <fog attach="fog" args={["#16243f", 14, 60]} />
        <Env />
        <CameraRig frame={frame} fps={fps} />
        <hemisphereLight args={["#6f93c4", "#1a1208", 0.55]} />
        {/* warm key */}
        <directionalLight
          position={[-3.5, 5, 4]}
          color="#ffb36b"
          intensity={2.6}
          castShadow
          shadow-mapSize-width={2048}
          shadow-mapSize-height={2048}
          shadow-camera-left={-4}
          shadow-camera-right={4}
          shadow-camera-top={4}
          shadow-camera-bottom={-4}
          shadow-bias={-0.0004}
        />
        {/* cyan rim from behind */}
        <directionalLight position={[3, 3.5, -4]} color="#3ad1ff" intensity={4.2} />
        <Mannequin frame={frame} fps={fps} />
        <World frame={frame} fps={fps} />
      </ThreeCanvas>

      {/* vignette + animated film grain */}
      <AbsoluteFill
        style={{
          background:
            "radial-gradient(ellipse at 50% 48%, rgba(0,0,0,0) 45%, rgba(0,0,0,0.65) 100%)",
          pointerEvents: "none",
        }}
      />
      <svg
        width={width}
        height={height}
        style={{ position: "absolute", inset: 0, mixBlendMode: "overlay", opacity: 0.22, pointerEvents: "none" }}
      >
        <filter id="grain">
          <feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves="2" seed={frame % 24} />
          <feColorMatrix type="saturate" values="0" />
        </filter>
        <rect width="100%" height="100%" filter="url(#grain)" />
      </svg>

      <StyleHUDOverlay
        currentStyle={style}
        styleIndex={9}
        totalStyles={STYLES_CATALOG.length}
        frameInStyle={frame % 36}
        framesPerStyle={36}
      />
    </AbsoluteFill>
  );
};
