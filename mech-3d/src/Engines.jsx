import React, {useMemo} from 'react';
import * as THREE from 'three';
import {useCurrentFrame} from 'remotion';
import {Stage, DriftCam, integrate, smooth, M, RAINBOW} from './common.jsx';

const R = 0.26, L = 0.85;
// engine speed: idle, two throttle blips, then full rev
export const engW = (t) => 7 + 6 * Math.exp(-((t - 2.2) ** 2) / 0.18) + 8 * Math.exp(-((t - 4.4) ** 2) / 0.18) + 20 * smooth((t - 5.8) / 3.2);

const Engine = ({gammas, xs, phases, offs, cam, target}) => {
  const frame = useCurrentFrame();
  const th = integrate(engW, frame);
  const mats = useMemo(() => ({
    glass: new THREE.MeshStandardMaterial({color: '#dff1ff', metalness: 0.1, roughness: 0.05, transparent: true, opacity: 0.22, depthWrite: false}),
    rod: M.steel(), crank: M.chrome(), dark: M.dark(),
    pist: RAINBOW.slice(0, 4).map((c) => M.anod(c)),
    fire: [0, 1, 2, 3].map(() => new THREE.MeshBasicMaterial({color: '#ffb02e', transparent: true, opacity: 0})),
    fly: M.steel(), red: M.paint('#e53935'),
  }), []);
  return (
    <group>
      <DriftCam base={cam} target={target} amp={0.1} />
      {/* rotating crankshaft */}
      <group rotation={[th, 0, 0]}>
        <mesh rotation={[0, 0, Math.PI / 2]} material={mats.crank}><cylinderGeometry args={[0.085, 0.085, 2.9, 24]} /></mesh>
        {xs.map((x, i) => (
          <group key={i}>
            {[-0.1, 0.1].map((dx) => (
              <mesh key={dx} position={[x + dx, (R / 2) * Math.cos(phases[i]), (R / 2) * Math.sin(phases[i])]} rotation={[phases[i], 0, 0]} material={mats.crank}>
                <boxGeometry args={[0.06, R + 0.26, 0.26]} />
              </mesh>
            ))}
            <mesh position={[x, R * Math.cos(phases[i]), R * Math.sin(phases[i])]} rotation={[0, 0, Math.PI / 2]} material={mats.crank}>
              <cylinderGeometry args={[0.07, 0.07, 0.22, 20]} />
            </mesh>
          </group>
        ))}
        {/* flywheel with marker */}
        <mesh position={[1.45, 0, 0]} rotation={[0, 0, Math.PI / 2]} material={mats.fly}><cylinderGeometry args={[0.62, 0.62, 0.1, 64]} /></mesh>
        <mesh position={[1.52, 0.5, 0]} material={mats.red}><boxGeometry args={[0.04, 0.2, 0.1]} /></mesh>
      </group>
      {xs.map((x, i) => {
        const g = gammas[i];
        const a = th + phases[i];
        const pin = [R * Math.cos(a), R * Math.sin(a)];
        const rel = a - g;
        const s = R * Math.cos(rel) + Math.sqrt(L * L - R * R * Math.sin(rel) ** 2);
        const d = [Math.cos(g), Math.sin(g)];
        const pp = [s * d[0], s * d[1]];
        const dy = pp[0] - pin[0], dz = pp[1] - pin[1];
        const psi = Math.atan2(dz, dy);
        const mid = [(pp[0] + pin[0]) / 2, (pp[1] + pin[1]) / 2];
        const cyc = (((a + offs[i]) % (4 * Math.PI)) + 4 * Math.PI) % (4 * Math.PI);
        const fl = Math.exp(-cyc / 0.9) * (cyc < 3 ? 1 : 0);
        mats.fire[i].opacity = 0.95 * fl;
        mats.pist[i].emissive = new THREE.Color('#ff7a00'); mats.pist[i].emissiveIntensity = 0.9 * fl;
        const sl0 = L - R - 0.05, sl1 = L + R + 0.3, slc = (sl0 + sl1) / 2;
        return (
          <group key={i}>
            <mesh position={[x, mid[0], mid[1]]} rotation={[psi, 0, 0]} material={mats.rod}><boxGeometry args={[0.07, L, 0.11]} /></mesh>
            <group position={[x, pp[0], pp[1]]} rotation={[g, 0, 0]}>
              <mesh position={[0, 0.06, 0]} material={mats.pist[i]}><cylinderGeometry args={[0.2, 0.2, 0.26, 40]} /></mesh>
              <mesh position={[0, 0.215, 0]} material={mats.fire[i]}><cylinderGeometry args={[0.19, 0.19, 0.04 + 0.12 * fl, 32]} /></mesh>
            </group>
            <group position={[x, 0, 0]} rotation={[g, 0, 0]}>
              <mesh position={[0, slc + 0.08, 0]} material={mats.glass}><cylinderGeometry args={[0.225, 0.225, sl1 - sl0 + 0.1, 40, 1, true]} /></mesh>
              <mesh position={[0, sl1 + 0.16, 0]} material={mats.dark}><cylinderGeometry args={[0.25, 0.25, 0.08, 40]} /></mesh>
              <mesh position={[0, sl1 + 0.26, 0]} material={mats.crank}><cylinderGeometry args={[0.035, 0.05, 0.14, 12]} /></mesh>
            </group>
          </group>
        );
      })}
    </group>
  );
};

const XS = [-0.84, -0.28, 0.28, 0.84];
const PH = [0, Math.PI, Math.PI, 0];
const OFF = [0, 0, 2 * Math.PI, 2 * Math.PI];

export const EnginesVideo = () => (
  <Stage
    top={<Engine gammas={[0, 0, 0, 0]} xs={XS} phases={PH} offs={OFF} cam={[-3.5, 2.2, 3.9]} target={[0.2, 0.8, 0]} />}
    bottom={<Engine gammas={[Math.PI / 2, -Math.PI / 2, Math.PI / 2, -Math.PI / 2]} xs={XS} phases={PH} offs={OFF} cam={[-3.3, 3.5, 3.9]} target={[0.2, 0, 0]} />}
    labels={['اِن لائن انجن', 'باکسر انجن']}
  />
);
