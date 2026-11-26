import React, {useMemo} from 'react';
import * as THREE from 'three';
import {useCurrentFrame} from 'remotion';
import {Stage, DriftCam, Tire, integrate, smooth, M} from './common.jsx';

const WMAX = 16;
const prof = (wins) => (t) => {
  let f = smooth(t / 1.0);
  for (const [s, d] of wins) {
    if (t >= s && t < s + d) f *= 1 - smooth((t - s) / d);
    else if (t >= s + d && t < s + d + 0.35) f *= 0;
    else if (t >= s + d + 0.35) f *= smooth((t - s - d - 0.35) / 0.9);
  }
  return WMAX * f;
};
const press = (wins, t) => {
  let p = 0;
  for (const [s, d] of wins) p = Math.max(p, smooth((t - s + 0.08) / 0.12) * (1 - smooth((t - s - d - 0.3) / 0.12)));
  return p;
};
const heat = (wins, t) => {
  let h = 0;
  for (const [s, d] of wins) {
    if (t >= s) h = Math.max(h, t < s + d ? (t - s) / d : Math.exp(-(t - s - d) / 0.9));
  }
  return Math.min(1, h);
};
export const DISC_WINS = [[2.2, 0.55], [6.0, 0.55]];
export const DRUM_WINS = [[2.2, 1.15], [6.0, 1.15]];

const Disc = () => {
  const frame = useCurrentFrame(); const t = frame / 30;
  const spin = integrate(prof(DISC_WINS), frame);
  const p = press(DISC_WINS, t), h = heat(DISC_WINS, t);
  const mats = useMemo(() => ({disc: M.steel(), hole: M.dark(), cal: M.paint('#e53935'), pad: M.dark(), hub: M.chrome()}), []);
  mats.disc.emissive = new THREE.Color('#ff3300'); mats.disc.emissiveIntensity = 2.2 * h * h; mats.disc.color = new THREE.Color('#b9bec4').lerp(new THREE.Color('#5a1000'), h);
  const holes = useMemo(() => {
    const a = [];
    for (let ring = 0; ring < 2; ring++) for (let k = 0; k < 18; k++) {
      const ang = (k / 18) * Math.PI * 2 + ring * 0.17, r = 0.55 + ring * 0.17;
      a.push([r * Math.cos(ang), r * Math.sin(ang)]);
    }
    return a;
  }, []);
  return (
    <group position={[0, -0.05, 0]}>
      <DriftCam base={[-4.4, 1.7, 4.4]} target={[0.1, 0, 0]} />
      <Tire spin={spin} position={[0.55, 0, 0]} />
      {/* axle */}
      <mesh rotation={[0, 0, Math.PI / 2]} position={[-0.6, 0, 0]} material={mats.hub}><cylinderGeometry args={[0.07, 0.07, 2.4, 24]} /></mesh>
      <group position={[-0.32, 0, 0]} rotation={[spin, 0, 0]}>
        <mesh rotation={[0, 0, Math.PI / 2]} material={mats.disc}><cylinderGeometry args={[0.92, 0.92, 0.09, 96]} /></mesh>
        <mesh rotation={[0, 0, Math.PI / 2]} position={[-0.08, 0, 0]} material={mats.hub}><cylinderGeometry args={[0.36, 0.36, 0.16, 48]} /></mesh>
        {[0, 1, 2, 3, 4].map((k) => (
          <mesh key={k} position={[-0.17, 0.22 * Math.cos(k * 1.2566), 0.22 * Math.sin(k * 1.2566)]} rotation={[0, 0, Math.PI / 2]} material={mats.hole}>
            <cylinderGeometry args={[0.035, 0.035, 0.12, 12]} />
          </mesh>
        ))}
        {holes.map(([y, z], i) => (
          <mesh key={i} position={[0, y, z]} rotation={[0, 0, Math.PI / 2]} material={mats.hole}>
            <cylinderGeometry args={[0.035, 0.035, 0.095, 12]} />
          </mesh>
        ))}
      </group>
      {/* caliper (static) on the top edge */}
      <group position={[-0.32, 0.78, 0.18]} rotation={[-0.2, 0, 0]}>
        <mesh position={[-0.17, 0, 0]} material={mats.cal}><boxGeometry args={[0.16, 0.42, 0.62]} /></mesh>
        <mesh position={[0.17, 0, 0]} material={mats.cal}><boxGeometry args={[0.16, 0.42, 0.62]} /></mesh>
        <mesh position={[0, 0.25, 0]} material={mats.cal}><boxGeometry args={[0.5, 0.1, 0.62]} /></mesh>
        <mesh position={[-0.085 + 0.03 * p, -0.03, 0]} material={mats.pad}><boxGeometry args={[0.05, 0.3, 0.52]} /></mesh>
        <mesh position={[0.085 - 0.03 * p, -0.03, 0]} material={mats.pad}><boxGeometry args={[0.05, 0.3, 0.52]} /></mesh>
      </group>
    </group>
  );
};

const arcShape = (a0, a1, r0, r1) => {
  const s = new THREE.Shape();
  s.absarc(0, 0, r1, a0, a1, false); s.absarc(0, 0, r0, a1, a0, true); s.closePath();
  return s;
};

const Drum = () => {
  const frame = useCurrentFrame(); const t = frame / 30;
  const spin = integrate(prof(DRUM_WINS), frame);
  const p = press(DRUM_WINS, t), h = heat(DRUM_WINS, t);
  const mats = useMemo(() => ({
    drum: new THREE.MeshStandardMaterial({color: '#a9aeb4', metalness: 0.9, roughness: 0.3, side: THREE.DoubleSide}),
    plate: M.steel(), s1: M.anod('#7e8cff'), s2: M.anod('#62d5a8'), lin: M.dark(), cyl: M.paint('#e53935'), spring: M.anod('#ffca28'), hub: M.chrome(),
  }), []);
  mats.drum.emissive = new THREE.Color('#ff3300'); mats.drum.emissiveIntensity = 1.6 * h * h; mats.drum.color = new THREE.Color('#a9aeb4').lerp(new THREE.Color('#5a1000'), h * 0.8);
  const shoe = useMemo(() => new THREE.ExtrudeGeometry(arcShape(0.3, Math.PI - 0.3, 0.6, 0.7), {depth: 0.26, bevelEnabled: false, curveSegments: 32}), []);
  const lining = useMemo(() => new THREE.ExtrudeGeometry(arcShape(0.4, Math.PI - 0.4, 0.7, 0.74), {depth: 0.24, bevelEnabled: false, curveSegments: 32}), []);
  const off = 0.035 * p;
  // drum cut-away: open cylinder with a missing slice facing camera so shoes are visible
  return (
    <group position={[0, -0.05, 0]}>
      <DriftCam base={[-4.4, 1.7, 4.4]} target={[0.1, 0, 0]} />
      <Tire spin={spin} position={[0.55, 0, 0]} />
      <mesh rotation={[0, 0, Math.PI / 2]} position={[-0.6, 0, 0]} material={mats.hub}><cylinderGeometry args={[0.07, 0.07, 2.4, 24]} /></mesh>
      {/* rotating drum (open toward camera) */}
      <group position={[-0.18, 0, 0]} rotation={[spin, 0, 0]}>
        <mesh rotation={[0, 0, Math.PI / 2]} material={mats.drum}><cylinderGeometry args={[0.8, 0.8, 0.42, 96, 1, true]} /></mesh>
        {[0,1,2,3,4,5,6,7].map((k) => (<mesh key={k} position={[-0.2, 0.8 * Math.cos(k * 0.785), 0.8 * Math.sin(k * 0.785)]} material={mats.lin}><sphereGeometry args={[0.045, 12, 8]} /></mesh>))}
        <mesh rotation={[0, 0, Math.PI / 2]} position={[0.21, 0, 0]} material={mats.drum}><cylinderGeometry args={[0.8, 0.8, 0.02, 96]} /></mesh>
      </group>
      {/* static shoes, expand on braking */}
      <group position={[-0.08, 0, 0]} rotation={[0, -Math.PI / 2, 0]}>
        <group position={[0, off, 0]}>
          <mesh geometry={shoe} material={mats.s1} />
          <mesh geometry={lining} material={mats.lin} position={[0, 0, 0.01]} />
        </group>
        <group position={[0, -off, 0]} rotation={[0, 0, Math.PI]}>
          <mesh geometry={shoe} material={mats.s2} />
          <mesh geometry={lining} material={mats.lin} position={[0, 0, 0.01]} />
        </group>
        {/* wheel cylinder (pushes shoes apart) */}
        <mesh position={[0.62, 0, 0.13]} material={mats.cyl}><boxGeometry args={[0.14, 0.22 + 2 * off, 0.16]} /></mesh>
        {/* return spring */}
        <mesh position={[-0.5, 0, 0.13]} material={mats.spring}><cylinderGeometry args={[0.03, 0.03, 0.9 + 2 * off, 12]} /></mesh>
        <mesh position={[0, 0, 0.13]} material={mats.plate}><cylinderGeometry args={[0.05, 0.05, 1.1, 12]} /></mesh>
      </group>
    </group>
  );
};

export const BrakesVideo = () => <Stage top={<Disc />} bottom={<Drum />} labels={['ڈسک بریک', 'ڈرم بریک']} />;
