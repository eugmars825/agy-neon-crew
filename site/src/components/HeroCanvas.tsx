import { useEffect, useRef, useState } from "react";
import * as THREE from "three";
import Ola from "ola";
import { PauseIcon, PlayIcon } from "./Icons";

interface HeroCanvasProps { theme: "dark" | "light"; mode: "starter" | "full" | "selective"; activeAgentIndex: number; }
const STARTER_INDICES = new Set([2, 4, 6]); // Kite, Fizz, Echo

export function HeroCanvas({ theme, mode, activeAgentIndex }: HeroCanvasProps) {
  const wrapRef = useRef<HTMLDivElement>(null);
  const canvasRef = useRef<HTMLCanvasElement>(null);
  const [paused, setPaused] = useState(() => typeof window !== "undefined" && window.matchMedia("(prefers-reduced-motion: reduce)").matches);
  const [failed, setFailed] = useState(false);
  const stateRef = useRef({ paused, theme, mode, activeAgentIndex });
  stateRef.current = { paused, theme, mode, activeAgentIndex };

  useEffect(() => {
    const wrap = wrapRef.current; const canvas = canvasRef.current;
    if (!wrap || !canvas) return;
    let renderer: THREE.WebGLRenderer;
    try { renderer = new THREE.WebGLRenderer({ canvas, antialias: true, alpha: true }); }
    catch { setFailed(true); return; }
    renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
    const w = wrap.clientWidth || 480; const h = wrap.clientHeight || 360;
    renderer.setSize(w, h, false);

    const scene = new THREE.Scene();
    const camera = new THREE.PerspectiveCamera(36, w / h, 0.1, 60);
    camera.position.set(0, 2.5, 8.6);
    camera.lookAt(0, 0, 0);

    const ambient = new THREE.AmbientLight(0xffffff, 0.7);
    const key = new THREE.DirectionalLight(0xa5f3fc, 1.4);
    key.position.set(5, 7, 6);
    const rim = new THREE.DirectionalLight(0x06b6d4, 0.9);
    rim.position.set(-5, -2, 3);
    scene.add(ambient, key, rim);

    const rig = new THREE.Group();
    scene.add(rig);

    const board = new THREE.Mesh(
      new THREE.CylinderGeometry(0.95, 0.95, 0.35, 6),
      new THREE.MeshStandardMaterial({ color: 0x0e7490, metalness: 0.5, roughness: 0.25, transparent: true, opacity: 0.75 })
    );
    board.name = "sharedBoard";
    rig.add(board);

    const ringPts: THREE.Vector3[] = [];
    for (let i = 0; i <= 48; i++) {
      const a = (i / 48) * Math.PI * 2;
      ringPts.push(new THREE.Vector3(Math.cos(a) * 2.55, 0, Math.sin(a) * 2.55));
    }
    rig.add(new THREE.Line(new THREE.BufferGeometry().setFromPoints(ringPts), new THREE.LineBasicMaterial({ color: 0x22d3ee, transparent: true, opacity: 0.35 })));

    const nodes: THREE.MeshStandardMaterial[] = [];
    const nodePositions: THREE.Vector3[] = [];
    for (let i = 0; i < 8; i++) {
      const a = (i / 8) * Math.PI * 2;
      const p = new THREE.Vector3(Math.cos(a) * 2.55, Math.sin(a * 2) * 0.28, Math.sin(a) * 2.55);
      nodePositions.push(p);
      const mat = new THREE.MeshStandardMaterial({ color: 0x22d3ee, metalness: 0.4, roughness: 0.28, transparent: true, opacity: 0.9 });
      nodes.push(mat);
      const m = new THREE.Mesh(new THREE.OctahedronGeometry(0.32, 0), mat);
      m.position.copy(p);
      rig.add(m);
    }

    // Hotfix bounce arc from Echo (6) back to Kite (2)
    const bounceCurve = new THREE.QuadraticBezierCurve3(
      nodePositions[6],
      new THREE.Vector3(0, 1.8, 0),
      nodePositions[2]
    );
    rig.add(new THREE.Line(new THREE.BufferGeometry().setFromPoints(bounceCurve.getPoints(28)), new THREE.LineBasicMaterial({ color: 0xf59e0b, transparent: true, opacity: 0.7 })));

    const spark = new THREE.Mesh(new THREE.SphereGeometry(0.14, 16, 16), new THREE.MeshStandardMaterial({ color: 0xfbbf24, roughness: 0.2 }));
    spark.name = "bounceSpark";
    rig.add(spark);

    const times: number[] = []; const vals: number[] = [];
    for (let i = 0; i <= 16; i++) { const u = i / 16; const p = bounceCurve.getPoint(u); times.push(u * 3.2); vals.push(p.x, p.y, p.z); }
    const bt = new THREE.VectorKeyframeTrack("bounceSpark.position", times, vals);
    bt.setInterpolation(THREE.InterpolateSmooth);
    const q0 = new THREE.Quaternion();
    const q1 = new THREE.Quaternion().setFromEuler(new THREE.Euler(0, Math.PI, 0));
    const q2 = new THREE.Quaternion().setFromEuler(new THREE.Euler(0, Math.PI * 2, 0));
    const qt = new THREE.QuaternionKeyframeTrack("sharedBoard.quaternion", [0, 3.2, 6.4], [q0.x, q0.y, q0.z, q0.w, q1.x, q1.y, q1.z, q1.w, q2.x, q2.y, q2.z, q2.w]);

    const mixer = new THREE.AnimationMixer(rig);
    mixer.clipAction(new THREE.AnimationClip("neon-crew-orbit", 6.4, [bt, qt])).play();
    mixer.update(0.8);

    const pointer = Ola({ x: 0, y: 0 }, 240);
    const onMove = (e: PointerEvent) => {
      const r = wrap.getBoundingClientRect();
      pointer.x = Math.max(-1, Math.min(1, ((e.clientX - r.left) / Math.max(r.width, 1)) * 2 - 1));
      pointer.y = Math.max(-1, Math.min(1, ((e.clientY - r.top) / Math.max(r.height, 1)) * 2 - 1));
    };
    window.addEventListener("pointermove", onMove, { passive: true });
    let inView = true;
    const io = new IntersectionObserver((es) => { inView = es[0]?.isIntersecting ?? true; }, { threshold: 0.05 });
    io.observe(wrap);

    const clock = new THREE.Clock();
    let spin = 0;
    const loop = () => {
      const dt = Math.min(clock.getDelta(), 0.05);
      const st = stateRef.current;
      ambient.intensity = st.theme === "dark" ? 0.65 : 1.05;
      nodes.forEach((mat, i) => {
        const isStarter = STARTER_INDICES.has(i);
        const lit = st.mode === "full" || (st.mode === "starter" ? isStarter : i === st.activeAgentIndex || isStarter);
        mat.color.setHex(i === st.activeAgentIndex ? 0xfbbf24 : lit ? (st.theme === "dark" ? 0x22d3ee : 0x0e7490) : 0x475569);
        mat.opacity = lit ? 0.95 : 0.25;
      });
      if (!st.paused && inView && !document.hidden) {
        mixer.update(dt);
        spin += dt * 0.14;
        rig.rotation.y = spin + pointer.x * 0.24;
        rig.rotation.x = pointer.y * -0.12;
      }
      renderer.render(scene, camera);
    };
    renderer.render(scene, camera);
    if (!document.hidden) renderer.setAnimationLoop(loop);
    const onVis = () => { if (document.hidden) renderer.setAnimationLoop(null); else { clock.getDelta(); renderer.setAnimationLoop(loop); } };
    document.addEventListener("visibilitychange", onVis);
    const fitCamera = (cw: number, ch: number) => {
      const aspect = cw / Math.max(ch, 1);
      camera.aspect = aspect;
      camera.position.z = aspect < 1.3 ? 8.6 * (1.3 / Math.max(aspect, 0.8)) : 8.6;
      camera.updateProjectionMatrix();
      renderer.setSize(cw, ch, false);
    };
    fitCamera(w, h);
    const ro = new ResizeObserver(() => {
      const nw = wrap.clientWidth || 480; const nh = wrap.clientHeight || 360;
      fitCamera(nw, nh); renderer.render(scene, camera);
    });
    ro.observe(wrap);
    return () => {
      renderer.setAnimationLoop(null); document.removeEventListener("visibilitychange", onVis);
      window.removeEventListener("pointermove", onMove); io.disconnect(); ro.disconnect(); mixer.stopAllAction(); renderer.dispose();
    };
  }, []);

  return (
    <div ref={wrapRef} className="scene-stage" aria-label="3D orbit of eight NeonCrew agents around the shared board with hotfix bounce arc back to Kite">
      {failed ? <div className="scene-fallback"><p>3D preview unavailable.</p></div> : <canvas ref={canvasRef} className="scene-canvas" />}
      <div className="scene-controls">
        <span className="scene-legend tabular-nums">{mode === "starter" ? "3-agent starter loop" : mode === "full" ? "8-agent full pipeline" : "Selective subset"}</span>
        <button type="button" className="scene-toggle-btn" data-scene-toggle aria-pressed={paused} onClick={() => setPaused((p) => !p)}>
          {paused ? <PlayIcon size={14} /> : <PauseIcon size={14} />}
          <span>{paused ? "Play 3D scene" : "Pause 3D scene"}</span>
        </button>
      </div>
    </div>
  );
}
