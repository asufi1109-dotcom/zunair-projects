import React, {useMemo} from 'react';
import {useCurrentFrame} from 'remotion';
import {Stage, DriftCam, integrate, smooth, M, gearGeo, ringGeo, meshExt} from './common.jsx';

// drive speed: spin up, pause+reverse at 5s, spin up again
export const gearW = (t) => {
  if (t < 4.6) return 3.2 * smooth(t / 1.2) * (1 + 0.6 * smooth((t - 2.3) / 1.0)) * (1 - smooth((t - 3.9) / 0.7));
  if (t < 5.0) return 0;
  return -5.5 * smooth((t - 5.0) / 1.0) * (1 + 0.5 * smooth((t - 7.2) / 1.2));
};

const Shaft = ({p, len = 0.9, mat}) => (
  <mesh position={[p[0], p[1], -len / 2 + 0.2]} rotation={[Math.PI / 2, 0, 0]} material={mat}><cylinderGeometry args={[0.06, 0.06, len, 20]} /></mesh>
);

const Spur = () => {
  const frame = useCurrentFrame();
  const m = 0.07, D = 0.24;
  const NA = 24, NB = 12, NC = 18;
  const rA = (m * NA) / 2, rB = (m * NB) / 2, rC = (m * NC) / 2;
  const geo = useMemo(() => ({A: gearGeo(NA, m, D), B: gearGeo(NB, m, D), C: gearGeo(NC, m, D)}), []);
  const mats = useMemo(() => ({A: M.anod('#f48fb1'), B: M.anod('#81d4fa'), C: M.anod('#80e8c0'), sh: M.chrome(), plate: M.dark()}), []);
  const phi1 = -0.35, phi2 = 0.75;
  const pA = [-0.75, 0.05], pB = [pA[0] + (rA + rB) * Math.cos(phi1), pA[1] + (rA + rB) * Math.sin(phi1)];
  const pC = [pB[0] + (rB + rC) * Math.cos(phi2), pB[1] + (rB + rC) * Math.sin(phi2)];
  const thA = integrate(gearW, frame);
  const thB = meshExt(thA, NA, NB, phi1);
  const thC = meshExt(thB, NB, NC, phi2);
  return (
    <group position={[0.35, -0.2, 0]}>
      <DriftCam base={[-2.6, 1.7, 6.0]} target={[0, 0, 0]} amp={0.1} />
      <mesh geometry={geo.A} position={[...pA, 0]} rotation={[0, 0, thA]} material={mats.A} />
      <mesh geometry={geo.B} position={[...pB, 0]} rotation={[0, 0, thB]} material={mats.B} />
      <mesh geometry={geo.C} position={[...pC, 0]} rotation={[0, 0, thC]} material={mats.C} />
      {[pA, pB, pC].map((p, i) => <Shaft key={i} p={p} mat={mats.sh} />)}
    </group>
  );
};

const Planetary = () => {
  const frame = useCurrentFrame();
  const m = 0.06, D = 0.24;
  const NS = 18, NP = 12, NR = 42;
  const rS = (m * NS) / 2, rP = (m * NP) / 2;
  const geo = useMemo(() => ({S: gearGeo(NS, m, D), P: gearGeo(NP, m, D), R: ringGeo(NR, m, D + 0.04, 1.55)}), []);
  const cols = ['#ce93d8', '#ffe082', '#9fa8ff'];
  const mats = useMemo(() => ({S: M.anod('#f48fb1'), P: cols.map((c) => M.anod(c)), R: M.chrome(), sh: M.chrome(), car: M.steel()}), []);
  const thS = integrate(gearW, frame) * 1.3;
  const phis = [Math.PI / 2, Math.PI / 2 + (2 * Math.PI) / 3, Math.PI / 2 + (4 * Math.PI) / 3];
  const thP = phis.map((ph) => meshExt(thS, NS, NP, ph));
  const uB = ((phis[0] - thP[0]) * NP) / (2 * Math.PI);
  const thR = phis[0] - ((2 * Math.PI) / NR) * (0.5 + uB);
  const d = rS + rP;
  return (
    <group position={[0.3, -0.1, 0]}>
      <DriftCam base={[-2.6, 1.7, 6.0]} target={[0, 0, 0]} amp={0.1} />
      {/* fixed carrier (star layout) */}
      <mesh position={[0, 0, -0.25]} rotation={[Math.PI / 2, 0, Math.PI / 6]} material={mats.car}><cylinderGeometry args={[d + 0.12, d + 0.12, 0.06, 3]} /></mesh>
      <mesh geometry={geo.S} rotation={[0, 0, thS]} material={mats.S} />
      <Shaft p={[0, 0]} mat={mats.sh} len={1.1} />
      {phis.map((ph, i) => (
        <group key={i}>
          <mesh geometry={geo.P} position={[d * Math.cos(ph), d * Math.sin(ph), 0]} rotation={[0, 0, thP[i]]} material={mats.P[i]} />
          <mesh position={[d * Math.cos(ph), d * Math.sin(ph), 0]} rotation={[Math.PI / 2, 0, 0]} material={mats.sh}><cylinderGeometry args={[0.05, 0.05, 0.55, 16]} /></mesh>
        </group>
      ))}
      <mesh geometry={geo.R} rotation={[0, 0, thR]} material={mats.R} />
    </group>
  );
};

export const GearsVideo = () => <Stage top={<Spur />} bottom={<Planetary />} labels={['سادہ گیئر', 'پلینیٹری گیئر']} />;
