"use client";

import React, { useEffect, useState } from "react";
import Link from "next/link";
import {
  ArrowRight,
  ChevronLeft,
  ChevronRight,
  Pause,
  Play,
  ShieldCheck,
} from "lucide-react";

export interface BrandToolSlide {
  id: string;
  name: string;
  suite: string;
  tagline: string;
  description: string;
  proof: string;
  logo: string;
  panelHref: string;
  panelCta: string;
  accent: string;
  highlight?: boolean;
}

const BRAND_SLIDES: BrandToolSlide[] = [
  {
    id: "ciclo-360",
    name: "Ciclo 360º · Prospect-On",
    suite: "Orquestração Completa via Oráculo",
    tagline: "Da descoberta do edital ao relatório A4 pronto para disputar — em um único comando",
    description:
      "Cruza automaticamente a empresa ativa (Cofre da Laura), o edital do Kanban, preços do Mercado Atlas, impacto tributário 2027 (LC 214/2025) e trava Stop-Loss da Sala Sentinela, salvando o relatório A4 completo no Escritório do Dr. Li.",
    proof: "9 ferramentas conectadas · Relatório A4 + WhatsApp",
    logo: "/tools/logo-ciclo-360.webp",
    panelHref:
      "/captacao-oportunidades?tab=search&q=Execute%20uma%20an%C3%A1lise%20completa%20Ciclo%20360%C2%BA%20com%20minha%20empresa%20ativa",
    panelCta: "Acionar Ciclo 360º no Oráculo",
    accent: "from-[#E04400]/25 via-[#F59E0B]/10 to-transparent",
    highlight: true,
  },
  {
    id: "calculadora-2027",
    name: "Calculadora 2027 · Dr. Li",
    suite: "Escritório do Dr. Li",
    tagline: "Proteja sua margem antes da virada da Reforma Tributária",
    description:
      "Simula CBS, IBS, extinção do PIS/COFINS e Simples Nacional por dentro do DAS (Art. 41 da LC 214/2025), calculando o Piso Seguro de Lance (Stop-Loss) e o comparativo entre regimes com relatório A4 oficial.",
    proof: "Base LC 214/2025 · Metodologia Receita Federal (MIT)",
    logo: "/dr-li/logo-calculadora-2027.webp",
    panelHref: "/dr-li?tab=calculadora",
    panelCta: "Abrir Calculadora 2027",
    accent: "from-amber-500/20 via-[#E04400]/10 to-transparent",
  },
  {
    id: "codigo-licitatorio",
    name: "Código Licitatório · Dr. Li",
    suite: "Escritório do Dr. Li",
    tagline: "Segurança jurídica prática sem perder horas procurando artigos",
    description:
      "6 playbooks prontos para o dia a dia (impugnação, recurso, inexequibilidade, reequilíbrio, empate ficto e dispensa) respaldados nos 944 artigos oficiais do Planalto com geração de peça A4.",
    proof: "Lei 14.133/2021 · LC 123/2006 · LC 214/2025",
    logo: "/dr-li/logo-codigo-licitatorio.webp",
    panelHref: "/dr-li?tab=codigo",
    panelCta: "Abrir Código Licitatório",
    accent: "from-[#E04400]/20 via-amber-500/10 to-transparent",
  },
  {
    id: "dossies-a4",
    name: "Dossiês & Relatórios A4 · Dr. Li",
    suite: "Escritório do Dr. Li",
    tagline: "Toda a inteligência do seu edital organizada para decisão imediata",
    description:
      "Central executiva com parecer de aptidão real, cronograma de sessão, check-up fiscal 2027, peças jurídicas e Relatórios do Ciclo 360º — prontos para baixar em PDF A4 ou enviar pelo WhatsApp.",
    proof: "Zero dados inventados · Citação de página real",
    logo: "/dr-li/logo-dossies-a4.webp",
    panelHref: "/dr-li?tab=dossies",
    panelCta: "Abrir Central de Dossiês A4",
    accent: "from-amber-400/20 via-[#E04400]/10 to-transparent",
  },
  {
    id: "boletim-argos",
    name: "Boletim Argos · Radar Diário",
    suite: "Inteligência Contínua",
    tagline: "Novas oportunidades do seu CNAE chegam filtradas todos os dias",
    description:
      "Varre automaticamente PNCP, Compras.gov.br, Portal de Compras Públicas, DOU Seção 3 e Querido Diário cruzando com o CNAE e UF da sua empresa participante para envio por e-mail ou WhatsApp.",
    proof: "Multi-portal oficial · Filtro por CNAE e UF",
    logo: "/tools/logo-boletim-argos.webp",
    panelHref: "/boletins",
    panelCta: "Abrir Boletim Argos",
    accent: "from-[#E04400]/20 via-orange-500/10 to-transparent",
  },
  {
    id: "mercado-atlas",
    name: "Mercado Atlas · Preços & CATMAT",
    suite: "Inteligência de Mercado",
    tagline: "Saiba o preço real praticado antes de montar sua proposta",
    description:
      "Calcula média e mediana sem outliers em editais e atas reais do PNCP, mapeia órgãos compradores e contratos vencendo em 90 dias, e consulta códigos oficiais no catálogo CATMAT/CATSER.",
    proof: "Mediana sem outliers · CATMAT/CATSER oficial",
    logo: "/tools/logo-mercado-atlas.webp",
    panelHref: "/mercado",
    panelCta: "Abrir Mercado Atlas",
    accent: "from-amber-500/20 via-orange-500/10 to-transparent",
  },
  {
    id: "sala-sentinela",
    name: "Sala Sentinela · Disputa & Stop-Loss",
    suite: "Operação de Pregão",
    tagline: "Dispute lances sem nunca cair no prejuízo ou na inexequibilidade",
    description:
      "Simula sua escada tática de lances em tempo real travando o piso mínimo pela margem da empresa ativa e disparando alerta imediato abaixo de 75% do estimado (Art. 59 § 4º da Lei 14.133/2021).",
    proof: "Trava Stop-Loss · Alerta Art. 59 § 4º (75%)",
    logo: "/tools/logo-sala-sentinela.webp",
    panelHref: "/sala-disputa",
    panelCta: "Abrir Sala Sentinela",
    accent: "from-[#E04400]/25 via-amber-500/10 to-transparent",
  },
];

interface ToolsBrandCarouselProps {
  variant: "panel" | "landing";
}

export default function ToolsBrandCarousel({ variant }: ToolsBrandCarouselProps) {
  const [activeIdx, setActiveIdx] = useState(0);
  const [paused, setPaused] = useState(false);

  useEffect(() => {
    if (paused) return;
    const timer = setInterval(() => {
      setActiveIdx((prev) => (prev + 1) % BRAND_SLIDES.length);
    }, 5500);
    return () => clearInterval(timer);
  }, [paused]);

  const current = BRAND_SLIDES[activeIdx];
  const goPrev = () =>
    setActiveIdx((prev) => (prev - 1 + BRAND_SLIDES.length) % BRAND_SLIDES.length);
  const goNext = () => setActiveIdx((prev) => (prev + 1) % BRAND_SLIDES.length);

  return (
    <section
      aria-label="Vitrine de Ferramentas e Marcas Prospect-On"
      onMouseEnter={() => setPaused(true)}
      onMouseLeave={() => setPaused(false)}
      className="relative overflow-hidden rounded-2xl border border-hairline bg-[#0B101B] text-white shadow-xl"
    >
      {/* Subtle radial accent matching the active tool */}
      <div
        className={`pointer-events-none absolute inset-0 bg-gradient-to-br ${current.accent} transition-all duration-500`}
      />

      <div className="relative z-10 p-5 sm:p-6 lg:p-7 space-y-5">
        {/* Top bar */}
        <div className="flex flex-wrap items-center justify-between gap-3">
          <div className="flex items-center gap-2.5">
            <span className="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-full bg-[#E04400]/20 border border-[#E04400]/40 text-[11px] font-semibold uppercase tracking-wider text-amber-300">
              Ecossistema Prospect-On · 7 Marcas Próprias
            </span>
            <span className="hidden sm:inline text-xs text-slate-400">
              {activeIdx + 1} de {BRAND_SLIDES.length}
            </span>
          </div>

          <div className="flex items-center gap-1.5">
            <button
              type="button"
              onClick={() => setPaused((p) => !p)}
              title={paused ? "Retomar rotação automática" : "Pausar rotação"}
              className="w-8 h-8 rounded-lg border border-white/15 bg-white/5 hover:bg-white/10 text-slate-200 flex items-center justify-center transition-colors cursor-pointer"
            >
              {paused ? <Play size={13} /> : <Pause size={13} />}
            </button>
            <button
              type="button"
              onClick={goPrev}
              aria-label="Ferramenta anterior"
              className="w-8 h-8 rounded-lg border border-white/15 bg-white/5 hover:bg-white/10 text-slate-200 flex items-center justify-center transition-colors cursor-pointer"
            >
              <ChevronLeft size={15} />
            </button>
            <button
              type="button"
              onClick={goNext}
              aria-label="Próxima ferramenta"
              className="w-8 h-8 rounded-lg border border-white/15 bg-white/5 hover:bg-white/10 text-slate-200 flex items-center justify-center transition-colors cursor-pointer"
            >
              <ChevronRight size={15} />
            </button>
          </div>
        </div>

        {/* Main Slide Content */}
        <div className="grid grid-cols-1 md:grid-cols-12 gap-5 sm:gap-6 items-center">
          {/* Emblem */}
          <div className="md:col-span-4 lg:col-span-3 flex justify-center md:justify-start">
            <div className="relative group">
              <div className="absolute -inset-1.5 rounded-3xl bg-gradient-to-br from-[#E04400]/45 via-[#F59E0B]/25 to-transparent blur-md opacity-80" />
              <div className="relative w-32 h-32 sm:w-40 sm:h-40 rounded-2xl border border-white/15 bg-[#0F1624] p-2 shadow-2xl overflow-hidden flex items-center justify-center">
                <img
                  src={current.logo}
                  alt={current.name}
                  width={160}
                  height={160}
                  className="w-full h-full object-cover rounded-xl"
                />
              </div>
            </div>
          </div>

          {/* Copy + CTA */}
          <div className="md:col-span-8 lg:col-span-9 space-y-3.5 text-center md:text-left">
            <div className="space-y-1">
              <p className="text-xs font-semibold uppercase tracking-wider text-amber-400">
                {current.suite}
              </p>
              <h3 className="text-2xl sm:text-[26px] font-bold tracking-tight text-white">
                {current.name}
              </h3>
              <p className="text-[15px] font-medium text-slate-200">
                {current.tagline}
              </p>
            </div>

            <p className="text-[14px] sm:text-[15px] text-slate-300 leading-relaxed max-w-3xl">
              {current.description}
            </p>

            <div className="flex flex-wrap items-center justify-center md:justify-start gap-3 pt-1">
              {variant === "panel" ? (
                <Link
                  href={current.panelHref}
                  className="h-10 px-4 rounded-xl bg-[#E04400] hover:bg-[#c83b00] text-white text-sm font-semibold inline-flex items-center gap-2 shadow-lg shadow-[#E04400]/25 transition-colors"
                >
                  <span>{current.panelCta}</span>
                  <ArrowRight size={15} />
                </Link>
              ) : (
                <>
                  <Link
                    href="/boas-vindas"
                    className="h-10 px-5 rounded-xl bg-[#E04400] hover:bg-[#c83b00] text-white text-sm font-semibold inline-flex items-center gap-2 shadow-lg shadow-[#E04400]/25 transition-colors"
                  >
                    <span>Testar grátis por 15 dias</span>
                    <ArrowRight size={15} />
                  </Link>
                  <Link
                    href="/planos"
                    className="h-10 px-4 rounded-xl border border-white/15 bg-white/5 hover:bg-white/10 text-slate-200 text-sm font-medium inline-flex items-center gap-1.5 transition-colors"
                  >
                    <span>Ver planos</span>
                  </Link>
                </>
              )}

              <span className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg border border-white/10 bg-white/5 text-xs text-slate-300">
                <ShieldCheck size={14} className="text-amber-400 shrink-0" />
                <span>{current.proof}</span>
              </span>
            </div>
          </div>
        </div>

        {/* Interactive Brand Selector Strip (all 7 emblems clickable) */}
        <div className="pt-3 border-t border-white/10">
          <div className="grid grid-cols-2 sm:grid-cols-4 lg:grid-cols-7 gap-2">
            {BRAND_SLIDES.map((slide, idx) => {
              const isActive = idx === activeIdx;
              const shortName = slide.name.split(" · ")[0];
              return (
                <button
                  key={slide.id}
                  type="button"
                  onClick={() => setActiveIdx(idx)}
                  className={`flex items-center gap-2 p-2 rounded-xl border text-left transition-all cursor-pointer ${
                    isActive
                      ? "border-[#E04400] bg-[#E04400]/15 text-white shadow-sm"
                      : "border-white/10 bg-white/[0.03] text-slate-400 hover:text-white hover:bg-white/[0.07]"
                  }`}
                >
                  <img
                    src={slide.logo}
                    alt={shortName}
                    width={28}
                    height={28}
                    className="w-7 h-7 rounded-lg object-cover shrink-0 border border-white/10"
                  />
                  <span className="text-[11px] font-semibold leading-tight line-clamp-2">
                    {shortName}
                  </span>
                </button>
              );
            })}
          </div>
        </div>
      </div>
    </section>
  );
}
