"use client";

import React, { useEffect, useState } from "react";
import Link from "next/link";
import { AnimatePresence, motion } from "framer-motion";
import { ArrowRight } from "lucide-react";
import OceanParticlesCanvas, { OceanPreset } from "./OceanParticlesCanvas";

interface HeroPhrase {
  id: string;
  headlinePrefix: string;
  headlineHighlight: string;
  description: string;
  secondaryCta: string;
  secondaryHref: string;
  pillarIndex: number;
}

interface HeroPillar {
  id: string;
  metric: string;
  label: string;
  phraseIndex: number;
  ocean: OceanPreset;
}

const HERO_PHRASES: HeroPhrase[] = [
  {
    id: "vitoria",
    headlinePrefix: "Vitória ",
    headlineHighlight: "previsível",
    description:
      "Radar multi-portal em tempo real, auditoria no Cofre da Laura, dossiês A4 e trava Stop-Loss na Lei nº 14.133.",
    secondaryCta: "Explorar plataforma",
    secondaryHref: "#vitrine",
    pillarIndex: 2,
  },
  {
    id: "tempestades",
    headlinePrefix: "Navegue sem ",
    headlineHighlight: "tempestades",
    description:
      "Leitura automática de editais e anexos oficiais com citação exata da página e alertas de prazo de impugnação.",
    secondaryCta: "Conhecer o Dr. Li",
    secondaryHref: "#recursos",
    pillarIndex: 1,
  },
  {
    id: "oceano",
    headlinePrefix: "Domine esse ",
    headlineHighlight: "oceano",
    description:
      "Mais de 16 portais oficiais e 27 UFs monitorados em tempo real para você encontrar as melhores oportunidades primeiro.",
    secondaryCta: "Explorar Radar PNCP",
    secondaryHref: "#recursos",
    pillarIndex: 0,
  },
  {
    id: "habilitacao",
    headlinePrefix: "Habilitação ",
    headlineHighlight: "blindada",
    description:
      "Cofre Multi-Empresa da Laura audita CNPJ, certidões e atestados técnicos antes de você dar o primeiro lance.",
    secondaryCta: "Conhecer o Cofre",
    secondaryHref: "#recursos",
    pillarIndex: 1,
  },
  {
    id: "controle",
    headlinePrefix: "Disputa sob ",
    headlineHighlight: "controle",
    description:
      "Margem protegida em tempo real na Sala Sentinela com simulador CBS/IBS 2027 e trava automática Stop-Loss.",
    secondaryCta: "Ver Sala Sentinela",
    secondaryHref: "#vitrine",
    pillarIndex: 3,
  },
];

const PILLARS: HeroPillar[] = [
  {
    id: "pncp",
    metric: "27 UFs",
    label: "Radar PNCP",
    phraseIndex: 2,
    ocean: {
      amplitude: 0.95,
      chop: 0.65,
      speed: 1.05,
      steepness: 0.95,
      lightX: 0.28,
      horizonLift: -0.05,
    },
  },
  {
    id: "lei",
    metric: "944",
    label: "Artigos Lei 14.133",
    phraseIndex: 1,
    ocean: {
      amplitude: 0.78,
      chop: 1.28,
      speed: 1.32,
      steepness: 0.85,
      lightX: 0.42,
      horizonLift: -0.15,
    },
  },
  {
    id: "portais",
    metric: "16+",
    label: "Portais Oficiais",
    phraseIndex: 0,
    ocean: {
      amplitude: 1.28,
      chop: 0.92,
      speed: 1.18,
      steepness: 1.22,
      lightX: 0.36,
      horizonLift: 0.12,
    },
  },
  {
    id: "stoploss",
    metric: "100%",
    label: "Trava Stop-Loss",
    phraseIndex: 4,
    ocean: {
      amplitude: 1.82,
      chop: 1.15,
      speed: 1.42,
      steepness: 1.62,
      lightX: 0.32,
      horizonLift: 0.55,
    },
  },
];

export default function EnterpriseHero() {
  const [phraseIdx, setPhraseIdx] = useState<number>(0);
  const [activePillarIdx, setActivePillarIdx] = useState<number>(2);
  const [paused, setPaused] = useState<boolean>(false);

  // Calm, unhurried carousel rotating the 5 two-tone headlines every 6.5s
  useEffect(() => {
    if (paused) return;
    const timer = window.setInterval(() => {
      setPhraseIdx((prev) => {
        const next = (prev + 1) % HERO_PHRASES.length;
        setActivePillarIdx(HERO_PHRASES[next].pillarIndex);
        return next;
      });
    }, 6500);
    return () => window.clearInterval(timer);
  }, [paused]);

  const activePhrase = HERO_PHRASES[phraseIdx];
  const activePillar = PILLARS[activePillarIdx];

  const handleSelectPillar = (idx: number) => {
    setActivePillarIdx(idx);
    setPhraseIdx(PILLARS[idx].phraseIndex);
  };

  return (
    <section
      aria-label="Apresentação Prospect-On"
      onMouseEnter={() => setPaused(true)}
      onMouseLeave={() => setPaused(false)}
      className="relative min-h-[calc(100svh-64px)] w-full flex flex-col justify-between overflow-hidden bg-[#070709] text-white border-b border-white/[0.08]"
    >
      {/* Full-bleed WebGL glittering particle ocean */}
      <OceanParticlesCanvas
        preset={activePillar.ocean}
        className="absolute inset-0 z-0"
      />

      {/* Subtle top vignette only (leave foreground bottom-right wave glints unobstructed) */}
      <div
        aria-hidden="true"
        className="pointer-events-none absolute inset-x-0 top-0 h-28 z-[1] bg-gradient-to-b from-[#070709] via-[#070709]/45 to-transparent"
      />
      <div
        aria-hidden="true"
        className="pointer-events-none absolute inset-y-0 left-0 w-full sm:w-[46%] z-[1]"
        style={{
          background:
            "radial-gradient(ellipse 70% 45% at 16% 30%, rgba(7,7,9,0.52) 0%, rgba(7,7,9,0.16) 55%, transparent 100%)",
        }}
      />

      {/* Main Content Container */}
      <div className="relative z-10 flex-1 w-full max-w-[1440px] mx-auto px-6 sm:px-10 lg:px-14 flex flex-col justify-between">
        {/* Upper-left Editorial Headline Carousel + Subheadline + CTAs */}
        <div className="pt-16 sm:pt-24 lg:pt-28 max-w-3xl">
          <div className="min-h-[156px] sm:min-h-[178px] lg:min-h-[192px]">
            <AnimatePresence mode="wait">
              <motion.div
                key={activePhrase.id}
                initial={{ opacity: 0, filter: "blur(7px)", y: 8 }}
                animate={{ opacity: 1, filter: "blur(0px)", y: 0 }}
                exit={{ opacity: 0, filter: "blur(6px)", y: -6 }}
                transition={{ duration: 0.55, ease: [0.22, 1, 0.36, 1] }}
              >
                <h1
                  className="text-[40px] sm:text-[56px] lg:text-[66px] xl:text-[72px] font-bold tracking-[-0.04em] leading-[1.02] text-white"
                  style={{
                    fontFamily:
                      "'Plus Jakarta Sans', 'Space Grotesk', var(--font-sans), sans-serif",
                  }}
                >
                  {activePhrase.headlinePrefix}
                  <span className="text-[#E53935]">
                    {activePhrase.headlineHighlight}
                  </span>
                  <span className="text-white">.</span>
                </h1>

                <p
                  aria-live="polite"
                  className="mt-4 sm:mt-5 max-w-[420px] text-[14.5px] sm:text-[15.5px] leading-[1.6] text-zinc-400 font-normal"
                >
                  {activePhrase.description}
                </p>
              </motion.div>
            </AnimatePresence>
          </div>

          {/* Primary White Pill CTA + Secondary Text Link with Arrow */}
          <div className="mt-6 sm:mt-7 flex flex-wrap items-center gap-x-6 gap-y-3">
            <Link
              href="/boas-vindas"
              className="h-11 px-6 rounded-full bg-white hover:bg-zinc-200 text-zinc-950 text-sm font-semibold inline-flex items-center justify-center transition-colors shadow-[0_8px_30px_rgba(255,255,255,0.08)]"
            >
              Testar 15 dias grátis
            </Link>

            <a
              href={activePhrase.secondaryHref}
              className="text-sm font-medium text-white/90 hover:text-white inline-flex items-center gap-2 transition-colors group"
            >
              <span>{activePhrase.secondaryCta}</span>
              <ArrowRight
                size={15}
                className="transition-transform duration-200 group-hover:translate-x-1"
              />
            </a>
          </div>

          {/* Minimalist 5-phrase calm carousel indicator */}
          <div
            className="mt-6 flex items-center gap-1.5"
            role="tablist"
            aria-label="Frases em destaque"
          >
            {HERO_PHRASES.map((phrase, idx) => {
              const isCurrent = idx === phraseIdx;
              return (
                <button
                  key={phrase.id}
                  type="button"
                  role="tab"
                  aria-selected={isCurrent}
                  aria-label={`${phrase.headlinePrefix}${phrase.headlineHighlight}`}
                  onClick={() => {
                    setPhraseIdx(idx);
                    setActivePillarIdx(phrase.pillarIndex);
                  }}
                  className={`h-1 rounded-full transition-all duration-500 cursor-pointer ${
                    isCurrent
                      ? "w-7 bg-[#E53935]"
                      : "w-2 bg-white/20 hover:bg-white/40"
                  }`}
                />
              );
            })}
          </div>
        </div>

        {/* Bottom-left Borderless 4-Column Interactive Selector Bar */}
        <div className="pt-12 pb-10 sm:pb-12 lg:pb-14">
          <div
            role="radiogroup"
            aria-label="Pilares da plataforma Prospect-On"
            className="grid grid-cols-2 md:grid-cols-4 gap-x-6 sm:gap-x-10 gap-y-6 max-w-[840px]"
          >
            {PILLARS.map((pillar, idx) => {
              const isActive = idx === activePillarIdx;
              return (
                <button
                  key={pillar.id}
                  type="button"
                  role="radio"
                  aria-checked={isActive}
                  onClick={() => handleSelectPillar(idx)}
                  className="group text-left focus:outline-none focus-visible:ring-1 focus-visible:ring-[#E53935]/70 rounded-md py-1 transition-opacity cursor-pointer"
                >
                  <div
                    className={`text-[26px] sm:text-[30px] font-semibold tracking-[-0.03em] leading-none tabular-nums transition-colors duration-300 ${
                      isActive
                        ? "text-[#E53935]"
                        : "text-zinc-500 group-hover:text-zinc-300"
                    }`}
                    style={{
                      fontFamily:
                        "'Plus Jakarta Sans', 'Space Grotesk', var(--font-sans), sans-serif",
                    }}
                  >
                    {pillar.metric}
                  </div>
                  <div
                    className={`mt-2 text-xs sm:text-[13px] font-medium transition-colors duration-300 ${
                      isActive
                        ? "text-white"
                        : "text-zinc-500 group-hover:text-zinc-400"
                    }`}
                  >
                    {pillar.label}
                  </div>
                </button>
              );
            })}
          </div>
        </div>
      </div>
    </section>
  );
}
