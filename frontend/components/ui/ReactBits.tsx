"use client";

import React, { useEffect, useRef, useState } from "react";
import { motion, useInView } from "framer-motion";

/**
 * Curated React Bits (reactbits.dev) primitives adapted for Prospect-On:
 * - SoftAurora: Subtle obsidian + crimson atmospheric hero backdrop
 * - BlurText: Cinematic soft-focus word-by-word reveal for headlines
 * - ShinyText: Subtle metallic shimmer sweep for badges & highlights
 * - SpotlightCard: Cursor-tracking radial spotlight + crisp 1px border glow
 * - CountUp: Smooth viewport-triggered numeric counter
 * - DecryptedText: Subtle telemetry decode for radar status lines
 */

export function SoftAurora({ className = "" }: { className?: string }) {
  return (
    <div
      aria-hidden="true"
      className={`pointer-events-none absolute inset-0 overflow-hidden ${className}`}
    >
      {/* Subtle architectural dot/grid texture with radial mask */}
      <div
        className="absolute inset-0 opacity-[0.16] dark:opacity-[0.22]"
        style={{
          backgroundImage:
            "radial-gradient(circle at 1px 1px, rgba(148,163,184,0.35) 1px, transparent 0)",
          backgroundSize: "28px 28px",
          maskImage:
            "radial-gradient(ellipse 75% 65% at 50% 25%, #000 35%, transparent 100%)",
          WebkitMaskImage:
            "radial-gradient(ellipse 75% 65% at 50% 25%, #000 35%, transparent 100%)",
        }}
      />

      {/* Primary crimson aurora orb */}
      <motion.div
        className="absolute -top-32 left-1/2 -translate-x-1/2 w-[780px] h-[420px] rounded-full blur-[120px] opacity-25 dark:opacity-30"
        style={{
          background:
            "radial-gradient(circle, rgba(220,38,38,0.65) 0%, rgba(153,27,27,0.28) 45%, transparent 75%)",
        }}
        animate={{
          x: ["-50%", "-46%", "-54%", "-50%"],
          scale: [1, 1.07, 0.96, 1],
        }}
        transition={{
          duration: 16,
          repeat: Infinity,
          ease: "easeInOut",
        }}
      />

      {/* Secondary slate/emerald telemetry glow */}
      <motion.div
        className="absolute top-12 right-[8%] w-[420px] h-[320px] rounded-full blur-[110px] opacity-15 dark:opacity-20"
        style={{
          background:
            "radial-gradient(circle, rgba(16,185,129,0.45) 0%, rgba(56,189,248,0.18) 50%, transparent 75%)",
        }}
        animate={{
          y: [0, 22, -14, 0],
          x: [0, -18, 12, 0],
        }}
        transition={{
          duration: 20,
          repeat: Infinity,
          ease: "easeInOut",
        }}
      />
    </div>
  );
}

export function BlurText({
  text,
  className = "",
  delay = 0.04,
}: {
  text: string;
  className?: string;
  delay?: number;
}) {
  const words = text.split(" ");
  return (
    <span className={className}>
      {words.map((word, idx) => (
        <motion.span
          key={`${word}-${idx}`}
          initial={{ opacity: 0, filter: "blur(8px)", y: 8 }}
          animate={{ opacity: 1, filter: "blur(0px)", y: 0 }}
          transition={{
            duration: 0.45,
            delay: idx * delay,
            ease: [0.22, 1, 0.36, 1],
          }}
          className="inline-block mr-[0.26em] last:mr-0"
        >
          {word}
        </motion.span>
      ))}
    </span>
  );
}

export function ShinyText({
  text,
  className = "",
}: {
  text: string;
  className?: string;
}) {
  return (
    <span
      className={`relative inline-block bg-clip-text text-transparent bg-[length:220%_100%] animate-[shiny-sweep_4.5s_linear_infinite] ${className}`}
      style={{
        backgroundImage:
          "linear-gradient(110deg, currentColor 35%, #ffffff 50%, currentColor 65%)",
        WebkitBackgroundClip: "text",
      }}
    >
      <style jsx>{`
        @keyframes shiny-sweep {
          0% {
            background-position: 120% 0;
          }
          100% {
            background-position: -120% 0;
          }
        }
      `}</style>
      <span className="text-ink/85 dark:text-zinc-200">{text}</span>
    </span>
  );
}

export function SpotlightCard({
  children,
  className = "",
  spotlightColor = "rgba(220, 38, 38, 0.14)",
}: {
  children: React.ReactNode;
  className?: string;
  spotlightColor?: string;
}) {
  const divRef = useRef<HTMLDivElement>(null);
  const [pos, setPos] = useState({ x: 0, y: 0 });
  const [opacity, setOpacity] = useState(0);

  const handleMouseMove = (e: React.MouseEvent<HTMLDivElement>) => {
    if (!divRef.current) return;
    const rect = divRef.current.getBoundingClientRect();
    setPos({ x: e.clientX - rect.left, y: e.clientY - rect.top });
  };

  return (
    <div
      ref={divRef}
      onMouseMove={handleMouseMove}
      onMouseEnter={() => setOpacity(1)}
      onMouseLeave={() => setOpacity(0)}
      className={`relative overflow-hidden transition-all duration-300 hover:-translate-y-0.5 hover:border-brand/45 ${className}`}
    >
      <div
        aria-hidden="true"
        className="pointer-events-none absolute -inset-px transition-opacity duration-300"
        style={{
          opacity,
          background: `radial-gradient(420px circle at ${pos.x}px ${pos.y}px, ${spotlightColor}, transparent 65%)`,
        }}
      />
      <div className="relative z-10 h-full">{children}</div>
    </div>
  );
}

export function CountUp({
  to,
  duration = 1.4,
  prefix = "",
  suffix = "",
  className = "",
}: {
  to: number;
  duration?: number;
  prefix?: string;
  suffix?: string;
  className?: string;
}) {
  const ref = useRef<HTMLSpanElement>(null);
  const isInView = useInView(ref, { once: true, margin: "-40px" });
  const [value, setValue] = useState(0);

  useEffect(() => {
    if (!isInView) return;
    let rafId = 0;
    const start = performance.now();
    const totalMs = Math.max(300, duration * 1000);

    const tick = (now: number) => {
      const t = Math.min(1, (now - start) / totalMs);
      const eased = 1 - Math.pow(1 - t, 3);
      setValue(Math.round(to * eased));
      if (t < 1) {
        rafId = requestAnimationFrame(tick);
      }
    };
    rafId = requestAnimationFrame(tick);
    return () => cancelAnimationFrame(rafId);
  }, [isInView, to, duration]);

  return (
    <span ref={ref} className={className}>
      {prefix}
      {value.toLocaleString("pt-BR")}
      {suffix}
    </span>
  );
}

export function DecryptedText({
  text,
  className = "",
}: {
  text: string;
  className?: string;
}) {
  const ref = useRef<HTMLSpanElement>(null);
  const isInView = useInView(ref, { once: true, margin: "-20px" });
  const [display, setDisplay] = useState(text);

  useEffect(() => {
    if (!isInView) return;
    const chars = "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789";
    let frame = 0;
    const totalFrames = 14;
    const interval = setInterval(() => {
      frame += 1;
      const revealCount = Math.floor((frame / totalFrames) * text.length);
      const next = text
        .split("")
        .map((ch, idx) => {
          if (ch === " " || ch === "·" || ch === "/" || idx < revealCount) {
            return ch;
          }
          return chars[(idx + frame * 3) % chars.length];
        })
        .join("");
      setDisplay(next);
      if (frame >= totalFrames) {
        setDisplay(text);
        clearInterval(interval);
      }
    }, 32);
    return () => clearInterval(interval);
  }, [isInView, text]);

  return (
    <span ref={ref} className={className}>
      {display}
    </span>
  );
}

export function RevealOnScroll({
  children,
  className = "",
  delay = 0,
}: {
  children: React.ReactNode;
  className?: string;
  delay?: number;
}) {
  return (
    <motion.div
      initial={{ opacity: 0, y: 18 }}
      whileInView={{ opacity: 1, y: 0 }}
      viewport={{ once: true, margin: "-60px" }}
      transition={{ duration: 0.5, delay, ease: [0.22, 1, 0.36, 1] }}
      className={className}
    >
      {children}
    </motion.div>
  );
}

/**
 * GradientText — Texto com gradiente metálico animado (estilo React Bits)
 */
export function GradientText({
  children,
  className = "",
}: {
  children: React.ReactNode;
  className?: string;
}) {
  return (
    <span
      className={`inline-block bg-clip-text text-transparent bg-[length:240%_100%] animate-[grad-flow_6s_ease_infinite] ${className}`}
      style={{
        backgroundImage:
          "linear-gradient(100deg, #ffffff 0%, #f87171 32%, #dc2626 52%, #fca5a5 74%, #ffffff 100%)",
        WebkitBackgroundClip: "text",
      }}
    >
      <style jsx>{`
        @keyframes grad-flow {
          0% {
            background-position: 0% 50%;
          }
          50% {
            background-position: 100% 50%;
          }
          100% {
            background-position: 0% 50%;
          }
        }
      `}</style>
      {children}
    </span>
  );
}

/**
 * GlimmerWavesCanvas — Fundo animado em Canvas 60fps inspirado no React Bits Pro
 * (Glimmer Wrap + Line Waves): ondas de luz fluidas + campo de partículas cintilantes
 * com reação suave ao mouse. Leve, sem WebGL pesado e compatível com mobile.
 */
export function GlimmerWavesCanvas({ className = "" }: { className?: string }) {
  const canvasRef = useRef<HTMLCanvasElement>(null);

  useEffect(() => {
    const canvas = canvasRef.current;
    if (!canvas) return;
    const ctx = canvas.getContext("2d");
    if (!ctx) return;

    const prefersReduced =
      typeof window !== "undefined" &&
      window.matchMedia &&
      window.matchMedia("(prefers-reduced-motion: reduce)").matches;

    let rafId = 0;
    let width = 0;
    let height = 0;
    const mouse = { x: 0.5, y: 0.4, active: false };

    const resize = () => {
      const parent = canvas.parentElement;
      if (!parent) return;
      const dpr = Math.min(window.devicePixelRatio || 1, 2);
      width = parent.clientWidth;
      height = parent.clientHeight;
      canvas.width = Math.max(1, Math.floor(width * dpr));
      canvas.height = Math.max(1, Math.floor(height * dpr));
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    };

    resize();
    window.addEventListener("resize", resize);

    const onMouseMove = (e: MouseEvent) => {
      const rect = canvas.getBoundingClientRect();
      if (rect.width > 0 && rect.height > 0) {
        mouse.x = (e.clientX - rect.left) / rect.width;
        mouse.y = (e.clientY - rect.top) / rect.height;
        mouse.active = true;
      }
    };
    window.addEventListener("mousemove", onMouseMove, { passive: true });

    const particleCount = 75;
    const particles = Array.from({ length: particleCount }, (_, i) => ({
      x: Math.random(),
      y: Math.random(),
      vx: (Math.random() - 0.5) * 0.00018,
      vy: -0.00008 - Math.random() * 0.00022,
      r: 0.8 + Math.random() * 1.6,
      phase: Math.random() * Math.PI * 2,
      speed: 0.015 + Math.random() * 0.025,
      tint: i % 5 === 0 ? "220, 38, 38" : i % 7 === 0 ? "16, 185, 129" : "226, 232, 240",
    }));

    const waves = [
      { amp: 44, freq: 0.0022, speed: 0.00065, yRatio: 0.32, color: "rgba(220, 38, 38, 0.24)", lw: 1.6 },
      { amp: 58, freq: 0.0017, speed: -0.00048, yRatio: 0.48, color: "rgba(244, 63, 94, 0.16)", lw: 1.2 },
      { amp: 36, freq: 0.0028, speed: 0.00082, yRatio: 0.62, color: "rgba(148, 163, 184, 0.14)", lw: 1.1 },
      { amp: 48, freq: 0.002, speed: -0.00055, yRatio: 0.74, color: "rgba(16, 185, 129, 0.13)", lw: 1.0 },
      { amp: 28, freq: 0.0033, speed: 0.00095, yRatio: 0.4, color: "rgba(255, 255, 255, 0.1)", lw: 0.9 },
    ];

    let t = 0;
    const draw = () => {
      if (!width || !height) {
        rafId = requestAnimationFrame(draw);
        return;
      }
      ctx.clearRect(0, 0, width, height);

      // 1. Ondas luminosas fluidas (Line Waves)
      const mxShift = mouse.active ? (mouse.x - 0.5) * 40 : 0;
      const myShift = mouse.active ? (mouse.y - 0.5) * 24 : 0;

      for (const w of waves) {
        ctx.beginPath();
        ctx.strokeStyle = w.color;
        ctx.lineWidth = w.lw;
        const baseY = height * w.yRatio + myShift * 0.45;
        for (let x = 0; x <= width; x += 14) {
          const y =
            baseY +
            Math.sin(x * w.freq + t * w.speed * 60 + mxShift * 0.015) * w.amp +
            Math.cos(x * w.freq * 0.55 - t * w.speed * 35) * (w.amp * 0.35);
          if (x === 0) ctx.moveTo(x, y);
          else ctx.lineTo(x, y);
        }
        ctx.stroke();
      }

      // 2. Campo de partículas cintilantes (Glimmer Wrap)
      for (const p of particles) {
        if (!prefersReduced) {
          p.x += p.vx;
          p.y += p.vy;
          p.phase += p.speed;
          if (p.y < -0.02) {
            p.y = 1.02;
            p.x = Math.random();
          }
          if (p.x < -0.02) p.x = 1.02;
          if (p.x > 1.02) p.x = -0.02;
        }
        const px = p.x * width;
        const py = p.y * height;
        const twinkle = 0.22 + 0.78 * Math.pow((Math.sin(p.phase) + 1) * 0.5, 2);

        // Brilho extra próximo ao cursor
        let boost = 0;
        if (mouse.active) {
          const dx = px - mouse.x * width;
          const dy = py - mouse.y * height;
          const dist = Math.sqrt(dx * dx + dy * dy);
          if (dist < 160) boost = (1 - dist / 160) * 0.55;
        }

        const alpha = Math.min(1, twinkle * 0.7 + boost);
        ctx.beginPath();
        ctx.fillStyle = `rgba(${p.tint}, ${alpha.toFixed(3)})`;
        ctx.arc(px, py, p.r + boost * 1.1, 0, Math.PI * 2);
        ctx.fill();
      }

      if (!prefersReduced) {
        t += 1;
        rafId = requestAnimationFrame(draw);
      }
    };

    rafId = requestAnimationFrame(draw);
    return () => {
      cancelAnimationFrame(rafId);
      window.removeEventListener("resize", resize);
      window.removeEventListener("mousemove", onMouseMove);
    };
  }, []);

  return (
    <canvas
      ref={canvasRef}
      aria-hidden="true"
      className={`pointer-events-none absolute inset-0 w-full h-full ${className}`}
    />
  );
}

/**
 * WaveLetteringCanvas — "Mar de Palavras" em perspectiva 3D (inspirado no React Bits Pro
 * Wave Lettering): linhas de texto com os portais e agentes reais do Prospect-On ondulando
 * em swells suaves com profundidade de foco, brilho nas cristas (prata + carmesim + esmeralda)
 * e reação sutil ao mouse.
 */
const PROSPECT_SEA_TERMS = [
  "PROSPECT-ON",
  "PNCP OFICIAL",
  "COMPRAS.GOV.BR",
  "PORTAL DE COMPRAS PÚBLICAS",
  "ORÁCULO NACIONAL",
  "BLL COMPRAS",
  "LICITANET",
  "BNC COMPRAS",
  "LICITAÇÕES-E BB",
  "DOU SEÇÃO 3",
  "QUERIDO DIÁRIO",
  "COFRE DA LAURA",
  "DR. LI · LEI 14.133",
  "MERCADO ATLAS",
  "SALA SENTINELA",
  "STOP-LOSS",
  "REFORMA 2027",
  "SEBRAE",
  "SENAI",
  "PETROBRAS",
  "CAIXA",
  "OBSCURA JS",
  "DISPENSA ELETRÔNICA",
  "PREGÃO ELETRÔNICO",
];

const HIGHLIGHT_CRIMSON = new Set([
  "PROSPECT-ON",
  "PNCP OFICIAL",
  "ORÁCULO NACIONAL",
  "STOP-LOSS",
]);

const HIGHLIGHT_EMERALD = new Set([
  "COFRE DA LAURA",
  "DR. LI · LEI 14.133",
  "OBSCURA JS",
  "REFORMA 2027",
]);

export function WaveLetteringCanvas({ className = "" }: { className?: string }) {
  const canvasRef = useRef<HTMLCanvasElement>(null);

  useEffect(() => {
    const canvas = canvasRef.current;
    if (!canvas) return;
    const ctx = canvas.getContext("2d");
    if (!ctx) return;

    const prefersReduced =
      typeof window !== "undefined" &&
      window.matchMedia &&
      window.matchMedia("(prefers-reduced-motion: reduce)").matches;

    let rafId = 0;
    let width = 0;
    let height = 0;
    const mouse = { x: 0.5, y: 0.65, active: false };

    const resize = () => {
      const parent = canvas.parentElement;
      if (!parent) return;
      const dpr = Math.min(window.devicePixelRatio || 1, 2);
      width = parent.clientWidth;
      height = parent.clientHeight;
      canvas.width = Math.max(1, Math.floor(width * dpr));
      canvas.height = Math.max(1, Math.floor(height * dpr));
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    };

    resize();
    window.addEventListener("resize", resize);

    const onMouseMove = (e: MouseEvent) => {
      const rect = canvas.getBoundingClientRect();
      if (rect.width > 0 && rect.height > 0) {
        mouse.x = (e.clientX - rect.left) / rect.width;
        mouse.y = (e.clientY - rect.top) / rect.height;
        mouse.active = true;
      }
    };
    window.addEventListener("mousemove", onMouseMove, { passive: true });

    const NUM_ROWS = 20;
    const rows = Array.from({ length: NUM_ROWS }, (_, r) => {
      const depth = r / (NUM_ROWS - 1); // 0 = horizonte distante, 1 = primeiro plano
      const speed = (r % 2 === 0 ? 1 : -1) * (0.14 + depth * 0.24);
      const startOffset = (r * 7) % PROSPECT_SEA_TERMS.length;
      const tokens: string[] = [];
      for (let k = 0; k < 22; k++) {
        tokens.push(PROSPECT_SEA_TERMS[(startOffset + k) % PROSPECT_SEA_TERMS.length]);
      }
      return { depth, speed, tokens, phase: r * 0.42 };
    });

    let t = 0;

    const draw = () => {
      if (!width || !height) {
        rafId = requestAnimationFrame(draw);
        return;
      }
      ctx.clearRect(0, 0, width, height);

      const isDark =
        typeof document !== "undefined" &&
        document.documentElement.classList.contains("dark");

      const horizonY = height * 0.44;
      const seaHeight = height * 0.60;
      const mx = mouse.active ? (mouse.x - 0.5) * 2 : 0;
      const my = mouse.active ? (mouse.y - 0.5) * 2 : 0;

      ctx.textBaseline = "middle";
      ctx.textAlign = "center";

      for (const row of rows) {
        const d = row.depth;
        // Perspectiva exponencial: linhas mais próximas do horizonte ficam mais juntas
        const persp = Math.pow(d, 1.55);
        const baseY = horizonY + persp * seaHeight;
        const fontSize = Math.round(8.5 + persp * 7.5);
        const stepX = 118 + persp * 115;
        const ampY = (10 + persp * 30) * (1 + Math.abs(my) * 0.15);

        ctx.font = `600 ${fontSize}px "JetBrains Mono", "Space Grotesk", monospace`;

        // Curva de foco (depth of field): mais nítido na faixa intermediária-frontal (d ~ 0.45..0.82)
        const focusBell = Math.exp(-Math.pow((d - 0.64) / 0.34, 2));
        const horizonFade = Math.min(1, d * 3.2);
        const bottomFade = d > 0.9 ? Math.max(0.15, (1 - d) * 9) : 1;

        const scrollPx = (t * row.speed * 1.15) % (stepX * row.tokens.length);
        const colsNeeded = Math.ceil(width / stepX) + 3;

        for (let c = -1; c < colsNeeded; c++) {
          const x = c * stepX - (scrollPx % stepX);
          if (x < -140 || x > width + 140) continue;

          const normX = x / Math.max(1, width);
          // Onda composta suave (swell 3D)
          const wave1 = Math.sin(normX * 5.2 + t * 0.016 + row.phase + mx * 0.6);
          const wave2 = Math.cos(normX * 2.9 - t * 0.011 + d * 4.5);
          const swell = wave1 * 0.65 + wave2 * 0.35; // -1 .. +1
          const y = baseY + swell * ampY;

          // Iluminação maior na crista da onda (swell negativo = topo da onda)
          const crest = Math.max(0, (-swell + 1) * 0.5); // 0..1
          const edgeFade = Math.min(1, Math.min(x + 90, width - x + 90) / 160);

          const tokenIndex =
            ((c + Math.floor(scrollPx / stepX)) % row.tokens.length + row.tokens.length) %
            row.tokens.length;
          const word = row.tokens[tokenIndex];

          // Brilho extra próximo ao cursor
          let cursorBoost = 0;
          if (mouse.active) {
            const dx = x - mouse.x * width;
            const dy = y - mouse.y * height;
            const dist = Math.sqrt(dx * dx + dy * dy);
            if (dist < 170) cursorBoost = (1 - dist / 170) * 0.42;
          }

          const baseAlpha =
            (0.08 + focusBell * 0.28 + crest * focusBell * 0.42 + cursorBoost) *
            horizonFade *
            bottomFade *
            Math.max(0, edgeFade);

          const alpha = Math.min(isDark ? 0.88 : 0.55, Math.max(0.03, baseAlpha));

          if (HIGHLIGHT_CRIMSON.has(word) && (crest > 0.55 || cursorBoost > 0.15)) {
            ctx.fillStyle = `rgba(239, 68, 68, ${Math.min(0.95, alpha * 1.25).toFixed(3)})`;
          } else if (HIGHLIGHT_EMERALD.has(word) && (crest > 0.62 || cursorBoost > 0.18)) {
            ctx.fillStyle = `rgba(52, 211, 153, ${Math.min(0.9, alpha * 1.15).toFixed(3)})`;
          } else if (isDark) {
            const lum = Math.round(145 + crest * 105);
            ctx.fillStyle = `rgba(${lum}, ${lum + 4}, ${Math.min(255, lum + 12)}, ${alpha.toFixed(3)})`;
          } else {
            ctx.fillStyle = `rgba(30, 41, 59, ${(alpha * 0.7).toFixed(3)})`;
          }

          ctx.fillText(word, x, y);
        }
      }

      if (!prefersReduced) {
        t += 1;
        rafId = requestAnimationFrame(draw);
      }
    };

    rafId = requestAnimationFrame(draw);
    return () => {
      cancelAnimationFrame(rafId);
      window.removeEventListener("resize", resize);
      window.removeEventListener("mousemove", onMouseMove);
    };
  }, []);

  return (
    <canvas
      ref={canvasRef}
      aria-hidden="true"
      className={`pointer-events-none absolute inset-0 w-full h-full ${className}`}
    />
  );
}
