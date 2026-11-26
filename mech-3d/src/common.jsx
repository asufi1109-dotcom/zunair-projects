import React, {useMemo} from 'react';
import * as THREE from 'three';
import {useThree} from '@react-three/fiber';
import {RoomEnvironment} from 'three/examples/jsm/environments/RoomEnvironment.js';
import {AbsoluteFill, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import {ThreeCanvas} from '@remotion/three';

export const fontFace = `@font-face{font-family:Nast;src:url(${staticFile('NastaliqVar.ttf')});}`;

// Environment map for shiny metal reflections
export const Env = () => {
  const {gl, scene} = useThree();
  useMemo(() => {
    const pm = new THREE.PMREMGenerator(gl);
    const env = pm.fromScene(new RoomEnvironment(), 0.03).texture;
    scene.environment = env;
    gl.toneMapping = THREE.ACESFilmicToneMapping;
    gl.toneMappingExposure = 1.05;
  }, [gl, scene]);
  return null;
};

export const Lights = () => (
  <>
    <ambientLight intensity={0.35} />
    <directionalLight position={[-4, 6, 5]} intensity={2.2} />
    <directionalLight position={[5, 2, -3]} intensity={0.8} color="#cfe6ff" />
  </>
);

// Camera that drifts slowly (gentle orbit) like the reference
export const DriftCam = ({base = [-4.6, 1.9, 4.6], target = [0, 0, 0], amp = 0.12, fov = 32}) => {
  const frame = useCurrentFrame();
  const {camera} = useThree();
  const t = frame / 30;
  const a = Math.atan2(base[2], base[0]) + amp * Math.sin(t * 0.55);
  const r = Math.hypot(base[0], base[2]);
  camera.fov = fov;
  camera.position.set(r * Math.cos(a), base[1] + 0.15 * Math.sin(t * 0.4), r * Math.sin(a));
  camera.lookAt(...target);
  camera.updateProjectionMatrix();
  return null;
};

// Stack of two 3D rigs over a sky gradient with Urdu labels on the left
export const Stage = ({top, bottom, labels}) => {
  const {width, height} = useVideoConfig();
  const h = height / 2;
  const lab = (text, y) => (
    <div style={{position: 'absolute', left: 40, top: y, fontFamily: 'Nast', fontSize: 82, color: '#0b0b0b',
      direction: 'rtl', lineHeight: 1.6, textShadow: '0 2px 8px rgba(255,255,255,0.6)'}}>{text}</div>
  );
  return (
    <AbsoluteFill style={{background: 'linear-gradient(180deg,#d9ecfd 0%,#bcdcf8 45%,#7fb2e6 100%)'}}>
      <style>{fontFace}</style>
      <div style={{position: 'absolute', top: 0, left: 0, width, height: h}}>
        <ThreeCanvas width={width} height={h} gl={{antialias: true, alpha: true}} camera={{fov: 32, near: 0.1, far: 100}}>
          <Env /><Lights />{top}
        </ThreeCanvas>
      </div>
      <div style={{position: 'absolute', top: h, left: 0, width, height: h}}>
        <ThreeCanvas width={width} height={h} gl={{antialias: true, alpha: true}} camera={{fov: 32, near: 0.1, far: 100}}>
          <Env /><Lights />{bottom}
        </ThreeCanvas>
      </div>
      {lab(labels[0], h * 0.12)}
      {lab(labels[1], h + h * 0.12)}
    </AbsoluteFill>
  );
};

// Integrate an angular-speed profile w(t) (rad/s) up to the current frame, deterministic
export const integrate = (w, frame, fps = 30, sub = 4) => {
  let a = 0;
  for (let i = 0; i < frame * sub; i++) a += w((i + 0.5) / (fps * sub)) / (fps * sub);
  return a;
};
export const smooth = (x) => { const c = Math.min(1, Math.max(0, x)); return c * c * (3 - 2 * c); };

// --- materials
export const M = {
  chrome: () => new THREE.MeshStandardMaterial({color: '#e8ecf0', metalness: 1, roughness: 0.12}),
  steel: () => new THREE.MeshStandardMaterial({color: '#b9bec4', metalness: 0.95, roughness: 0.28}),
  dark: () => new THREE.MeshStandardMaterial({color: '#2b2f35', metalness: 0.7, roughness: 0.35}),
  rubber: () => new THREE.MeshStandardMaterial({color: '#1d1f22', metalness: 0.0, roughness: 0.55}),
  anod: (c) => new THREE.MeshStandardMaterial({color: c, metalness: 0.85, roughness: 0.22}),
  paint: (c) => new THREE.MeshStandardMaterial({color: c, metalness: 0.35, roughness: 0.3}),
};
export const RAINBOW = ['#f48fb1', '#ce93d8', '#9fa8ff', '#81d4fa', '#80e8c0', '#c5e1a5', '#ffe082', '#ffab91'];

// Tire with rim and spokes; axis along local X. spin = angle
export const Tire = ({spin = 0, position = [0, 0, 0], R = 1.15, w = 0.75}) => {
  const tireGeo = useMemo(() => {
    const pts = [];
    const ri = R * 0.66, ro = R, hw = w / 2;
    const n = 24;
    for (let i = 0; i <= n; i++) {
      const a = -Math.PI / 2 + (Math.PI * i) / n;
      const rr = ro - 0.14 * R + 0.14 * R * Math.cos(a);
      pts.push(new THREE.Vector2(rr, hw * Math.sin(a) * 0.98));
    }
    pts.push(new THREE.Vector2(ri, hw * 0.92));
    pts.unshift(new THREE.Vector2(ri, -hw * 0.92));
    return new THREE.LatheGeometry(pts, 96);
  }, [R, w]);
  const mats = useMemo(() => ({r: M.rubber(), rim: M.dark(), red: M.paint('#d32f2f'), ch: M.chrome()}), []);
  return (
    <group position={position} rotation={[spin, 0, 0]}>
      <group rotation={[0, 0, Math.PI / 2]}>
        <mesh geometry={tireGeo} material={mats.r} />
        {/* tread grooves */}
        {[-0.22, 0, 0.22].map((z) => (
          <mesh key={z} position={[0, z * w, 0]} rotation={[Math.PI / 2, 0, 0]} material={mats.rim}>
            <torusGeometry args={[R * 0.995, 0.018, 8, 96]} />
          </mesh>
        ))}
        {/* red marker stripe so rotation reads clearly */}
        <mesh position={[R * 0.99, 0, 0]} material={mats.red}><boxGeometry args={[0.05, w * 0.9, 0.18]} /></mesh>
        {/* rim */}
        <mesh material={mats.rim}><cylinderGeometry args={[R * 0.66, R * 0.66, w * 0.85, 64, 1, true]} /></mesh>
        <mesh position={[0, -w * 0.18, 0]} material={mats.rim}><cylinderGeometry args={[R * 0.2, R * 0.2, w * 0.3, 32]} /></mesh>
        {[0, 1, 2, 3, 4].map((k) => (
          <mesh key={k} position={[0, -w * 0.18, 0]} rotation={[0, (k * 2 * Math.PI) / 5, 0]} material={mats.ch}>
            <boxGeometry args={[R * 1.25, 0.08, 0.14]} />
          </mesh>
        ))}
      </group>
    </group>
  );
};

// Toothed gear outline (tips at angle 2*pi*k/N)
export const toothPath = (N, rTip, rRoot, path) => {
  const p = (2 * Math.PI) / N;
  const P = (r, a) => [r * Math.cos(a), r * Math.sin(a)];
  for (let k = 0; k < N; k++) {
    const a = k * p;
    const seq = [[rRoot, a - 0.5 * p], [rRoot, a - 0.3 * p], [rTip, a - 0.14 * p], [rTip, a + 0.14 * p], [rRoot, a + 0.3 * p]];
    seq.forEach(([r, ang], i) => {
      const [x, y] = P(r, ang);
      if (k === 0 && i === 0) path.moveTo(x, y); else path.lineTo(x, y);
    });
  }
  path.closePath();
  return path;
};
export const gearGeo = (N, m, depth, hole = 0.12) => {
  const r = (m * N) / 2;
  const s = toothPath(N, r + m, r - 1.25 * m, new THREE.Shape());
  const h = new THREE.Path(); h.absarc(0, 0, hole, 0, Math.PI * 2, true); s.holes.push(h);
  const g = new THREE.ExtrudeGeometry(s, {depth, bevelEnabled: true, bevelThickness: 0.015, bevelSize: 0.012, bevelSegments: 2, curveSegments: 24});
  g.translate(0, 0, -depth / 2);
  return g;
};
export const ringGeo = (N, m, depth, outer) => {
  const r = (m * N) / 2;
  const s = new THREE.Shape(); s.absarc(0, 0, outer, 0, Math.PI * 2, false);
  s.holes.push(toothPath(N, r - m, r + 1.25 * m, new THREE.Path()));
  const g = new THREE.ExtrudeGeometry(s, {depth, bevelEnabled: true, bevelThickness: 0.015, bevelSize: 0.012, bevelSegments: 2, curveSegments: 48});
  g.translate(0, 0, -depth / 2);
  return g;
};
// phase for gear B meshing externally with A (B center at direction phi from A)
export const meshExt = (thA, NA, NB, phi) => phi + Math.PI - Math.PI / NB + ((phi - thA) * NA) / NB;
