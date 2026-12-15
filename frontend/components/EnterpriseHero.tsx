"use client";

import React from "react";
import Link from "next/link";
import { motion } from "framer-motion";
import { ChevronDown, ChevronRight } from "lucide-react";

interface GalleryPrint {
  src: string;
  label: string;
}

const ROW_1: GalleryPrint[] = [
  { src: "/banners/tools/banner-ciclo-360.webp", label: "Ciclo 360º" },
  { src: "/blog/pncp-radar-ia.jpg", label: "Radar Brasil PNCP" },
  { src: "/banners/tools/banner-sala-sentinela.webp", label: "Sala Sentinela" },
  { src: "/blog/habilitacao-cofre.jpg", label: "Cofre da Laura" },
];

const ROW_2: GalleryPrint[] = [
  { src: "/banners/tools/banner-boletim-argos.webp", label: "Boletim Argos" },
  { src: "/banners/tools/banner-calculadora-2027.webp", label: "Calculadora 2027" },
  { src: "/blog/fluxo-dispensa-ia.jpg", label: "Oráculo IA" },
  { src: "/banners/tools/banner-mercado-atlas.webp", label: "Mercado Atlas" },
];

const ROW_3: GalleryPrint[] = [
  { src: "/banners/tools/banner-dossies-a4.webp", label: "Dossiês A4 · Dr. Li" },
  { src: "/blog/foto-dispensa.jpg", label: "Dispensa Eletrônica" },
  { src: "/banners/tools/banner-codigo-licitatorio.webp", label: "Código Licitatório" },
  { src: "/blog/dispensa-eletronica.jpg", label: "Lei 14.133/2021" },
];

function GalleryTrack({
  items,
  reverse = false,
  durationSec = 36,
}: {
  items: GalleryPrint[];
  reverse?: boolean;
  durationSec?: number;
}) {
  const doubled = [...items, ...items];
  return (
    <div className="flex w-max gap-4 will-change-transform group-hover:[animation-play-state:paused]"
      style={{
        animation: `${reverse ? "hero51-marquee-rev" : "hero51-marquee"} ${durationSec}s linear infinite`,
      }}
    >
      {doubled.map((item, idx) => (
        <div
          key={`${item.label}-${idx}`}
          className="relative w-[220px] sm:w-[270px] lg:w-[300px] aspect-[16/10] shrink-0 rounded-2xl overflow-hidden border border-white/[0.14] bg-[#0B0D12] shadow-[0_18px_45px_rgba(0,0,0,0.65)]"
        >
          <img
            src={item.src}
            alt={item.label}
            loading="eager"
            className="w-full h-full object-cover"
          />
          <div className="pointer-events-none absolute inset-0 bg-gradient-to-t from-black/70 via-black/10 to-transparent" />
          <span className="pointer-events-none absolute bottom-2.5 left-3 text-[10.5px] font-mono font-medium tracking-wide text-white/90 drop-shadow">
            {item.label}
          </span>
        </div>
      ))}
    </div>
  );
}

export default function EnterpriseHero() {
  return (
    <section className="relative min-h-[calc(100svh-64px)] flex flex-col justify-between overflow-hidden border-b border-slate-300/70 dark:border-white/[0.08] bg-[#EAECEF] dark:bg-[#050507]">
      <style jsx global>{`
        @keyframes hero51-marquee {
          0% {
            transform: translate3d(0%, 0, 0);
          }
          100% {
            transform: translate3d(-50%, 0, 0);
          }
        }
        @keyframes hero51-marquee-rev {
          0% {
            transform: translate3d(-50%, 0, 0);
          }
          100% {
            transform: translate3d(0%, 0, 0);
          }
        }
      `}</style>

      {/* Luz ambiente discreta atrás da parede 3D */}
      <div
        aria-hidden="true"
        className="pointer-events-none select-none absolute top-1/2 right-[5%] -translate-y-1/2 w-[620px] h-[520px] rounded-full blur-[150px] opacity-20 dark:opacity-25"
        style={{
          background:
            "radial-gradient(circle, rgba(220,38,38,0.5) 0%, rgba(153,27,27,0.18) 45%, transparent 75%)",
        }}
      />

      {/* Split Hero 51: Esquerda Editorial + Direita Parede 3D em Perspectiva */}
      <div className="relative z-10 flex-1 flex items-center">
        <div className="max-w-[1440px] w-full mx-auto px-5 sm:px-8 lg:pl-12 lg:pr-0 py-10 lg:py-0 grid grid-cols-1 lg:grid-cols-12 gap-10 lg:gap-4 items-center">
          {/* Coluna Esquerda (~42%): Copy de alto impacto */}
          <motion.div
            initial={{ opacity: 0, y: 14 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.5, ease: [0.22, 1, 0.36, 1] }}
            className="lg:col-span-5 space-y-6 z-20"
          >
            <div className="inline-flex items-center gap-2 px-2.5 py-1 rounded-full bg-surface dark:bg-white/[0.06] border border-hairline dark:border-white/[0.1] text-[11px] font-medium">
              <span className="px-1.5 py-0.5 rounded-full bg-brand/15 text-brand-ink dark:text-red-400 font-semibold text-[10px]">
                v9.0
              </span>
              <span className="text-ink-muted dark:text-zinc-300">
                Ciclo 360º · 16+ Portais · Obscura JS
              </span>
            </div>

            <h1
              className="text-5xl sm:text-6xl xl:text-[66px] font-bold tracking-[-0.04em] leading-[0.98] text-ink dark:text-white"
              style={{
                fontFamily:
                  "'Plus Jakarta Sans', 'Space Grotesk', var(--font-sans), sans-serif",
              }}
            >
              Licitações com IA.
              <span className="block mt-1.5 bg-gradient-to-r from-[#FF4D4D] via-[#EF4444] to-[#FB7185] bg-clip-text text-transparent">
                Vitória previsível.
              </span>
            </h1>

            <p className="text-base sm:text-[16.5px] text-ink-secondary dark:text-zinc-400 leading-[1.6] max-w-lg">
              Radar multi-portal em tempo real, auditoria automática de certidões no
              Cofre da Laura, dossiês A4 e trava Stop-Loss — tudo integrado para
              vencer na Lei nº 14.133.
            </p>

            <div className="flex flex-wrap items-center gap-5 pt-2">
              <Link
                href="/boas-vindas"
                className="h-11 px-6 rounded-lg bg-zinc-950 dark:bg-white hover:bg-zinc-800 dark:hover:bg-zinc-200 text-white dark:text-zinc-950 text-sm font-semibold inline-flex items-center gap-2 transition-all shadow-[0_0_24px_rgba(255,255,255,0.14)]"
              >
                <span>Testar 15 dias grátis</span>
              </Link>

              <a
                href="#vitrine"
                className="text-sm font-medium text-ink dark:text-zinc-200 hover:text-brand-ink dark:hover:text-white inline-flex items-center gap-1 transition-colors group"
              >
                <span>Explorar plataforma</span>
                <ChevronRight
                  size={15}
                  className="transition-transform group-hover:translate-x-0.5 text-ink-muted"
                />
              </a>
            </div>

            <div className="flex flex-wrap items-center gap-x-5 gap-y-2 pt-4 border-t border-hairline dark:border-white/[0.08] text-xs font-mono text-ink-muted dark:text-zinc-400">
              <span>
                <strong className="text-ink dark:text-white">16+</strong> portais oficiais
              </span>
              <span className="text-hairline-strong dark:text-white/20">·</span>
              <span>
                <strong className="text-ink dark:text-white">27</strong> UFs ao vivo
              </span>
              <span className="text-hairline-strong dark:text-white/20">·</span>
              <span>
                <strong className="text-ink dark:text-white">944</strong> artigos Planalto
              </span>
            </div>
          </motion.div>

          {/* Coluna Direita (~58%): Parede de Galeria 3D (palco escuro arredondado no modo claro + infinito no modo escuro) */}
          <div
            className="lg:col-span-7 relative h-[380px] sm:h-[480px] lg:h-[calc(100svh-140px)] max-h-[720px] flex items-center overflow-hidden group rounded-3xl lg:mr-8 bg-[#07090E] border border-black/15 shadow-[0_28px_80px_rgba(15,23,42,0.24)] dark:rounded-none dark:lg:mr-0 dark:bg-transparent dark:border-transparent dark:shadow-none"
            style={{ perspective: "1100px" }}
          >
            {/* Plano 3D inclinado em perspectiva recuando para a direita */}
            <div
              className="w-full flex flex-col gap-4 py-6"
              style={{
                transform: "rotateY(-24deg) rotateX(4deg) rotateZ(-1deg) scale(1.06)",
                transformOrigin: "left center",
                transformStyle: "preserve-3d",
              }}
            >
              <GalleryTrack items={ROW_1} durationSec={36} />
              <GalleryTrack items={ROW_2} reverse durationSec={42} />
              <GalleryTrack items={ROW_3} durationSec={38} />
            </div>

            {/* Máscaras de fade sempre escuras (zero névoa leitosa no modo claro) */}
            <div
              aria-hidden="true"
              className="pointer-events-none absolute inset-y-0 left-0 w-20 sm:w-28 bg-gradient-to-r from-[#07090E] dark:from-[#050507] via-[#07090E]/75 dark:via-[#050507]/75 to-transparent z-10"
            />
            <div
              aria-hidden="true"
              className="pointer-events-none absolute inset-y-0 right-0 w-20 sm:w-32 bg-gradient-to-l from-[#07090E] dark:from-[#050507] via-[#07090E]/65 dark:via-[#050507]/70 to-transparent z-10"
            />
            <div
              aria-hidden="true"
              className="pointer-events-none absolute inset-x-0 top-0 h-16 bg-gradient-to-b from-[#07090E] dark:from-[#050507] to-transparent z-10"
            />
            <div
              aria-hidden="true"
              className="pointer-events-none absolute inset-x-0 bottom-0 h-16 bg-gradient-to-t from-[#07090E] dark:from-[#050507] to-transparent z-10"
            />
          </div>
        </div>
      </div>

      {/* Rodapé discreto da dobra 100svh */}
      <div className="relative z-20 pb-4 flex justify-center">
        <a
          href="#vitrine"
          className="inline-flex items-center gap-1.5 text-[11px] font-mono text-ink-muted hover:text-ink transition-colors"
        >
          <span>Role para explorar o Ciclo 360º</span>
          <ChevronDown size={14} className="text-brand-ink" />
        </a>
      </div>
    </section>
  );
}
