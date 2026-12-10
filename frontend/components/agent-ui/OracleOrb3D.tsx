"use client";

import React, { useEffect, useRef, useState } from "react";
import { api } from "../../lib/api";
import { swrGet, swrSet } from "../../lib/swrCache";

export type ThinkingOrbMode = "orbits" | "constellation" | "globe" | "dna" | "pulse";

const ORB_MODES: { id: ThinkingOrbMode; label: string }[] = [
  { id: "orbits", label: "Órbitas" },
  { id: "constellation", label: "Constelação" },
  { id: "globe", label: "Globo" },
  { id: "dna", label: "DNA" },
  { id: "pulse", label: "Pulso" },
];

export function OracleOrb3D() {
  const canvasRef = useRef<HTMLCanvasElement>(null);
  const modeRef = useRef<ThinkingOrbMode>("orbits");
  const [mode, setMode] = useState<ThinkingOrbMode>("orbits");
  const [openCount, setOpenCount] = useState<number>(0);

  useEffect(() => {
    const cached = swrGet<{ total_open_brazil: number }>("pncp_national_heatmap", 1800_000);
    if (cached?.total_open_brazil) setOpenCount(cached.total_open_brazil);
    api
      .biddingNationalHeatmap()
      .then((r) => (r.ok ? r.json() : null))
      .then((hm) => {
        if (hm?.total_open_brazil) {
          setOpenCount(hm.total_open_brazil);
          swrSet("pncp_national_heatmap", hm);
        }
      })
      .catch(() => {});
  }, []);

  useEffect(() => {
    modeRef.current = mode;
  }, [mode]);

  useEffect(() => {
    const canvas = canvasRef.current;
    if (!canvas) return;
    const ctx = canvas.getContext("2d");
    if (!ctx) return;

    const prefersReducedMotion =
      typeof window !== "undefined" &&
      window.matchMedia?.("(prefers-reduced-motion: reduce)").matches;

    const resize = () => {
      const rect = canvas.getBoundingClientRect();
      const dpr = window.devicePixelRatio || 1;
      const w = rect.width || 208;
      const h = rect.height || 208;
      canvas.width = Math.round(w * dpr);
      canvas.height = Math.round(h * dpr);
      ctx.setTransform(1, 0, 0, 1, 0, 0);
      ctx.scale(dpr, dpr);
    };
    resize();
    window.addEventListener("resize", resize);

    let yaw = 0;
    let tilt = 0.28;
    let targetYaw = 0;
    let targetTilt = 0.28;
    let isDragging = false;
    let lastMouseX = 0;
    let lastMouseY = 0;
    let time = 0;
    let animId: number | null = null;

    const onMouseDown = (e: MouseEvent) => {
      isDragging = true;
      lastMouseX = e.clientX;
      lastMouseY = e.clientY;
    };

    const onMouseMove = (e: MouseEvent) => {
      if (!isDragging) {
        const rect = canvas.getBoundingClientRect();
        const cx = rect.left + rect.width / 2;
        const cy = rect.top + rect.height / 2;
        targetYaw += (e.clientX - cx) * 0.000025;
        targetTilt = Math.max(-0.85, Math.min(0.85, (e.clientY - cy) * 0.001));
        return;
      }
      const dx = e.clientX - lastMouseX;
      const dy = e.clientY - lastMouseY;
      targetYaw += dx * 0.012;
      targetTilt = Math.max(-1.2, Math.min(1.2, targetTilt + dy * 0.012));
      lastMouseX = e.clientX;
      lastMouseY = e.clientY;
    };

    const onMouseUp = () => {
      isDragging = false;
    };

    canvas.addEventListener("mousedown", onMouseDown);
    window.addEventListener("mousemove", onMouseMove);
    window.addEventListener("mouseup", onMouseUp);

    function project(x: number, y: number, z: number, cx: number, cy: number, scale: number) {
      const sy = Math.sin(yaw);
      const cyw = Math.cos(yaw);
      const x1 = x * cyw + z * sy;
      const z1 = -x * sy + z * cyw;

      const st = Math.sin(tilt);
      const ct = Math.cos(tilt);
      const y1 = y * ct - z1 * st;
      const z2 = y * st + z1 * ct;

      return { px: cx + x1 * scale, py: cy - y1 * scale, z: z2 };
    }

    // Gradiente de cor fiel à paleta ígnea Prospect-On (#D00000 fundo -> #FF5A1F meio -> #FFBE88 frente)
    function dotColorForDepth(z: number, alpha: number): string {
      const t = Math.max(0, Math.min(1, (z + 1) * 0.5));
      let r: number;
      let g: number;
      let b: number;
      if (t < 0.55) {
        const k = t / 0.55;
        r = Math.round(208 + (255 - 208) * k);
        g = Math.round(0 + 90 * k);
        b = Math.round(0 + 31 * k);
      } else {
        const k = (t - 0.55) / 0.45;
        r = 255;
        g = Math.round(90 + (190 - 90) * k);
        b = Math.round(31 + (136 - 31) * k);
      }
      return `rgba(${r}, ${g}, ${b}, ${Math.min(1, Math.max(0.08, alpha))})`;
    }

    function drawFrame() {
      if (!canvas || !ctx) return;
      if (!prefersReducedMotion) {
        time += 0.016;
        yaw += 0.008;
        yaw += (targetYaw - yaw) * 0.05;
        tilt += (targetTilt - tilt) * 0.05;
      }

      const rect = canvas.getBoundingClientRect();
      const w = rect.width || 208;
      const h = rect.height || 208;
      const cx = w / 2;
      const cy = h / 2;
      const radius = Math.min(w, h) * 0.39;

      ctx.clearRect(0, 0, w, h);

      // Núcleo luminoso sutil (Marcondes Orbs + atmosfera Prospect-On)
      const coreGlow = ctx.createRadialGradient(cx, cy, 2, cx, cy, radius * 0.85);
      coreGlow.addColorStop(0, "rgba(255, 190, 136, 0.34)");
      coreGlow.addColorStop(0.45, "rgba(255, 90, 31, 0.16)");
      coreGlow.addColorStop(1, "rgba(208, 0, 0, 0)");
      ctx.fillStyle = coreGlow;
      ctx.beginPath();
      ctx.arc(cx, cy, radius * 0.85, 0, Math.PI * 2);
      ctx.fill();

      const dots: Array<{ x: number; y: number; z: number; r: number; a: number }> = [];
      const lines: Array<{ x1: number; y1: number; x2: number; y2: number; z: number; a: number }> = [];
      const activeMode = modeRef.current;

      if (activeMode === "orbits") {
        const numRings = 4;
        const particlesPerRing = 20;
        for (let r = 0; r < numRings; r++) {
          const angleOffset = (r * Math.PI) / numRings;
          const ringSpeed = (r % 2 === 0 ? 1 : -1) * (1 + r * 0.22);
          for (let i = 0; i < particlesPerRing; i++) {
            const theta = (i / particlesPerRing) * Math.PI * 2 + time * ringSpeed;
            const ringR = radius * (0.56 + r * 0.14);
            const rawX = ringR * Math.cos(theta);
            const rawY = ringR * Math.sin(theta) * Math.cos(angleOffset);
            const rawZ = ringR * Math.sin(theta) * Math.sin(angleOffset);
            const p = project(rawX / radius, rawY / radius, rawZ / radius, cx, cy, radius);
            dots.push({
              x: p.px,
              y: p.py,
              z: p.z,
              r: Math.max(1.1, (p.z + 1.4) * 1.9),
              a: Math.max(0.18, Math.min(1, (p.z + 1.25) * 0.56)),
            });
          }
        }
        const coreP = project(0, 0, 0, cx, cy, radius);
        dots.push({ x: coreP.px, y: coreP.py, z: 0.4, r: 4.5 + Math.sin(time * 3) * 1.2, a: 0.95 });
      } else if (activeMode === "constellation") {
        const nodes = 38;
        const pts: Array<{ px: number; py: number; z: number }> = [];
        for (let i = 0; i < nodes; i++) {
          const phi = Math.acos(-1 + (2 * i) / nodes);
          const theta = Math.sqrt(nodes * Math.PI) * phi + time * 0.22;
          const p = project(
            Math.cos(theta) * Math.sin(phi),
            Math.sin(theta) * Math.sin(phi),
            Math.cos(phi),
            cx,
            cy,
            radius * 0.9
          );
          pts.push(p);
          dots.push({
            x: p.px,
            y: p.py,
            z: p.z,
            r: Math.max(1.1, (p.z + 1.2) * 1.8),
            a: Math.max(0.2, (p.z + 1.25) * 0.52),
          });
        }
        for (let i = 0; i < pts.length; i++) {
          for (let j = i + 1; j < pts.length; j++) {
            const dx = pts[i].px - pts[j].px;
            const dy = pts[i].py - pts[j].py;
            const dist = Math.sqrt(dx * dx + dy * dy);
            if (dist < 42) {
              const zAvg = (pts[i].z + pts[j].z) * 0.5;
              const alpha = (1 - dist / 42) * 0.42 * Math.max(0.1, (zAvg + 1.2) * 0.45);
              lines.push({ x1: pts[i].px, y1: pts[i].py, x2: pts[j].px, y2: pts[j].py, z: zAvg, a: alpha });
            }
          }
        }
      } else if (activeMode === "globe") {
        const lats = 10;
        const lons = 20;
        for (let i = 1; i < lats; i++) {
          const lat = (i / lats) * Math.PI - Math.PI / 2;
          const rLat = Math.cos(lat);
          const y = Math.sin(lat);
          for (let j = 0; j < lons; j++) {
            const lon = (j / lons) * Math.PI * 2;
            const p = project(rLat * Math.cos(lon), y, rLat * Math.sin(lon), cx, cy, radius * 0.95);
            dots.push({
              x: p.px,
              y: p.py,
              z: p.z,
              r: Math.max(0.9, (p.z + 1.25) * 1.45),
              a: Math.max(0.14, (p.z + 1.2) * 0.48),
            });
          }
        }
      } else if (activeMode === "dna") {
        const steps = 30;
        for (let i = 0; i < steps; i++) {
          const tNorm = i / steps;
          const yNorm = (tNorm - 0.5) * 1.85;
          const angle = tNorm * Math.PI * 4 + time * 1.5;
          const rDna = 0.54;
          const p1 = project(Math.cos(angle) * rDna, yNorm, Math.sin(angle) * rDna, cx, cy, radius);
          const p2 = project(Math.cos(angle + Math.PI) * rDna, yNorm, Math.sin(angle + Math.PI) * rDna, cx, cy, radius);
          dots.push({ x: p1.px, y: p1.py, z: p1.z, r: Math.max(1.1, (p1.z + 1.2) * 1.8), a: Math.max(0.22, (p1.z + 1.2) * 0.52) });
          dots.push({ x: p2.px, y: p2.py, z: p2.z, r: Math.max(1.1, (p2.z + 1.2) * 1.8), a: Math.max(0.22, (p2.z + 1.2) * 0.52) });
          if (i % 2 === 0) {
            lines.push({
              x1: p1.px,
              y1: p1.py,
              x2: p2.px,
              y2: p2.py,
              z: (p1.z + p2.z) * 0.5,
              a: Math.max(0.12, (p1.z + p2.z + 2) * 0.22),
            });
          }
        }
      } else {
        const count = 48;
        const breath = Math.sin(time * 2.2) * 0.18 + 0.84;
        for (let i = 0; i < count; i++) {
          const phi = Math.acos(-1 + (2 * i) / count);
          const theta = Math.sqrt(count * Math.PI) * phi;
          const p = project(
            Math.cos(theta) * Math.sin(phi) * breath,
            Math.sin(theta) * Math.sin(phi) * breath,
            Math.cos(phi) * breath,
            cx,
            cy,
            radius
          );
          dots.push({
            x: p.px,
            y: p.py,
            z: p.z,
            r: Math.max(1.2, (p.z + 1.2) * 2.0 * breath),
            a: Math.max(0.18, (p.z + 1.2) * 0.55),
          });
        }
      }

      for (const line of lines) {
        ctx.beginPath();
        ctx.strokeStyle = dotColorForDepth(line.z, line.a);
        ctx.lineWidth = 1;
        ctx.moveTo(line.x1, line.y1);
        ctx.lineTo(line.x2, line.y2);
        ctx.stroke();
      }

      dots.sort((a, b) => a.z - b.z);
      for (const dot of dots) {
        ctx.beginPath();
        ctx.fillStyle = dotColorForDepth(dot.z, dot.a);
        ctx.arc(dot.x, dot.y, Math.max(0.6, dot.r), 0, Math.PI * 2);
        ctx.fill();
      }

      if (!prefersReducedMotion) {
        animId = requestAnimationFrame(drawFrame);
      }
    }

    drawFrame();

    return () => {
      if (animId !== null) cancelAnimationFrame(animId);
      window.removeEventListener("resize", resize);
      canvas.removeEventListener("mousedown", onMouseDown);
      window.removeEventListener("mousemove", onMouseMove);
      window.removeEventListener("mouseup", onMouseUp);
    };
  }, []);

  return (
    <div
      className="flex flex-col items-center justify-center select-none py-4"
      aria-label="Oráculo pronto para conversar"
    >
      <div className="relative flex items-center justify-center w-44 h-44 sm:w-52 sm:h-52">
        <div
          className="absolute inset-4 rounded-full pointer-events-none blur-2xl opacity-35 dark:opacity-45"
          style={{
            background:
              "radial-gradient(circle, rgba(255,90,31,0.5) 0%, rgba(208,0,0,0.22) 52%, rgba(208,0,0,0) 76%)",
          }}
        />
        <canvas
          ref={canvasRef}
          className="relative w-full h-full cursor-grab active:cursor-grabbing"
          title="Arraste para girar o orbe 3D"
        />
      </div>

      <div className="mt-1 text-center space-y-2 max-w-md px-3">
        <div className="space-y-1">
          <p className="text-sm font-bold uppercase tracking-[0.22em] text-ink">
            Oráculo
          </p>
          <p className="inline-flex items-center justify-center gap-1.5 text-xs font-semibold text-brand-ink">
            <span className="w-1.5 h-1.5 rounded-full bg-emerald-500 animate-pulse" />
            <span>
              {openCount > 0
                ? `${openCount.toLocaleString("pt-BR")} licitações abertas agora nos 27 estados`
                : "Mais de 36.000 licitações abertas agora nos 27 estados"}
            </span>
          </p>
          <p className="text-xs text-ink-muted">
            Fale no microfone ou digite abaixo para conversar com o Oráculo em 16+ portais e Diários Oficiais
          </p>
        </div>

        <div className="inline-flex flex-wrap items-center justify-center gap-1 pt-1">
          {ORB_MODES.map((m) => (
            <button
              key={m.id}
              type="button"
              onClick={() => setMode(m.id)}
              className={`px-2 py-0.5 rounded-full text-[10px] font-medium transition-colors cursor-pointer ${
                mode === m.id
                  ? "bg-brand/15 text-brand-ink border border-brand/40"
                  : "text-ink-muted hover:text-ink border border-transparent"
              }`}
            >
              {m.label}
            </button>
          ))}
        </div>
      </div>
    </div>
  );
}
