"use client";

import React, { useEffect, useState } from "react";
import Link from "next/link";
import {
  ArrowRight,
  ChevronLeft,
  ChevronRight,
  Radio,
  Scale,
  ShieldCheck,
  TrendingUp,
} from "lucide-react";
import {
  IconCofreLaura,
  IconDisputa,
  IconDrLi,
  IconRadarPncp,
} from "./ProspectIcons";

export interface EditorialCampaign {
  id: "stoploss" | "reequilibrio" | "radar";
  tabLabel: string;
  brandBadge: string;
  headline: string;
  subcopy: string;
  ctaPanel: string;
  ctaBlog: string;
  hrefPanel: string;
  hrefBlog: string;
  image: string;
  proofLabel: string;
  proofValue: string;
  proofSub: string;
}

const CAMPAIGNS: EditorialCampaign[] = [
  {
    id: "stoploss",
    tabLabel: "Stop-Loss 2026",
    brandBadge: "ATLAS FISCAL · STOP-LOSS 2026",
    headline: "A Reforma Tributária pode comer até 12% do seu lucro no próximo pregão.",
    subcopy:
      "Simule CBS e IBS por estado em 10 segundos com a metodologia oficial da Receita Federal e trave seu preço mínimo seguro antes de dar lance.",
    ctaPanel: "Calcular meu Stop-Loss",
    ctaBlog: "Simular meu Stop-Loss grátis",
    hrefPanel: "/dr-li?tab=calculadora",
    hrefBlog: "/boas-vindas",
    image: "/banners/banner-stoploss-2026.jpg",
    proofLabel: "Piso de Lance Protegido",
    proofValue: "R$ 263.530",
    proofSub: "CBS + IBS (LC 214/2025) já blindados no BDI",
  },
  {
    id: "reequilibrio",
    tabLabel: "Escudo de Contratos",
    brandBadge: "DR. LI · ESCUDO DE CONTRATOS",
    headline: "Já tem contrato público ativo? Não pague o imposto novo do próprio bolso.",
    subcopy:
      "Gere em 1 clique o Requerimento de Reequilíbrio (Arts. 124 e 134 da Lei 14.133) com Memória de Cálculo oficial em PDF A4 — ou consulte 944 artigos no Vade Mecum.",
    ctaPanel: "Gerar Requerimento A4",
    ctaBlog: "Testar Dr. Li por 15 dias grátis",
    hrefPanel: "/dr-li?tab=reequilibrio",
    hrefBlog: "/boas-vindas",
    image: "/banners/banner-reequilibrio-drli.jpg",
    proofLabel: "Reequilíbrio Art. 124",
    proofValue: "PDF A4 Pronto",
    proofSub: "Citação literal do Planalto + Memória CBS/IBS",
  },
  {
    id: "radar",
    tabLabel: "Radar Nacional",
    brandBadge: "ORÁCULO NACIONAL · 16+ FONTES & BOLSAS",
    headline: "Enquanto seus concorrentes só olham o PNCP, enxergue o Brasil inteiro antes deles.",
    subcopy:
      "Monitoramento unificado em PNCP, Compras.gov.br, Portal de Compras, BLL, Licitanet, BNC, Licitações-e, DOU Seção 3, Diários Municipais, Sistema S (SEBRAE, SENAI, SESI, SESC, SENAC) e Estatais — integrado via MCP.",
    ctaPanel: "Abrir Radar Nacional",
    ctaBlog: "Ativar Radar por 15 dias grátis",
    hrefPanel: "/captacao-oportunidades?tab=search",
    hrefBlog: "/boas-vindas",
    image: "/banners/banner-radar-nacional.jpg",
    proofLabel: "Ecossistema Monitorado",
    proofValue: "16+ Portais & Bases",
    proofSub: "União, 27 UFs, Municípios, Sistema S & Estatais",
  },
];

const NEWS_CARDS = [
  {
    title: "Radar 16+ Fontes",
    copy: "PNCP, Compras.gov, BLL, Licitanet, BNC, DOU, Sistema S e Estatais.",
    cta: "Explorar editais",
    href: "/captacao-oportunidades?tab=search",
    Icon: IconRadarPncp,
  },
  {
    title: "Dr. Li & Vade Mecum",
    copy: "944 artigos oficiais e Requerimento de Reequilíbrio Art. 124 em PDF A4.",
    cta: "Acessar Dr. Li",
    href: "/dr-li",
    Icon: IconDrLi,
  },
  {
    title: "Cofre da Laura",
    copy: "Valide certidões em PDF e acervos técnicos antes da disputa.",
    cta: "Abrir Cofre",
    href: "/captacao-oportunidades?tab=vault",
    Icon: IconCofreLaura,
  },
  {
    title: "Calculadora 2027 · Dr. Li",
    copy: "Simule CBS/IBS (LC 214/2025), proteja sua margem e gere o Check-up A4.",
    cta: "Abrir Calculadora",
    href: "/dr-li?tab=calculadora",
    Icon: IconDisputa,
  },
];

export function PainelPromoCarousel() {
  const [idx, setIdx] = useState(0);

  useEffect(() => {
    const t = setInterval(() => setIdx((i) => (i + 1) % CAMPAIGNS.length), 7000);
    return () => clearInterval(t);
  }, []);

  const b = CAMPAIGNS[idx];

  return (
    <div className="rounded-2xl text-white p-5 flex flex-col justify-between min-h-[210px] w-full relative overflow-hidden shadow-lg border border-white/10 bg-[#0A0E17]">
      {/* Arte editorial 3D de fundo */}
      <img
        src={b.image}
        alt={b.brandBadge}
        className="absolute inset-0 w-full h-full object-cover object-right opacity-85 transition-opacity duration-500 pointer-events-none"
      />
      <div className="absolute inset-0 bg-gradient-to-r from-[#090D16]/95 via-[#090D16]/80 to-[#090D16]/25 pointer-events-none" />

      <div className="space-y-2 max-w-md relative z-10">
        <span className="inline-flex items-center gap-1.5 px-2.5 py-0.5 rounded-full bg-[#E04400]/20 border border-[#E04400]/40 text-[10px] font-bold tracking-wider text-amber-300">
          <ShieldCheck size={11} />
          {b.brandBadge}
        </span>
        <h3 className="text-base sm:text-lg font-bold leading-snug tracking-tight">
          {b.headline}
        </h3>
        <p className="text-[11px] text-slate-300 leading-relaxed line-clamp-2">
          {b.subcopy}
        </p>
      </div>

      <div className="pt-4 flex items-center justify-between gap-3 relative z-10">
        <Link
          href={b.hrefPanel}
          className="h-9 px-4 rounded-xl bg-[#E04400] hover:bg-[#c83b00] text-white text-xs font-semibold inline-flex items-center gap-1.5 shadow-md transition-colors"
        >
          <span>{b.ctaPanel}</span>
          <ArrowRight size={13} />
        </Link>

        <div className="flex items-center gap-1.5">
          <button
            type="button"
            onClick={() => setIdx((i) => (i - 1 + CAMPAIGNS.length) % CAMPAIGNS.length)}
            aria-label="Banner anterior"
            className="w-7 h-7 rounded-lg bg-white/10 hover:bg-white/20 backdrop-blur-sm inline-flex items-center justify-center cursor-pointer transition-colors"
          >
            <ChevronLeft size={14} />
          </button>
          <button
            type="button"
            onClick={() => setIdx((i) => (i + 1) % CAMPAIGNS.length)}
            aria-label="Próximo banner"
            className="w-7 h-7 rounded-lg bg-white/10 hover:bg-white/20 backdrop-blur-sm inline-flex items-center justify-center cursor-pointer transition-colors"
          >
            <ChevronRight size={14} />
          </button>
        </div>
      </div>
    </div>
  );
}

export function PainelNewsStrip() {
  return (
    <section className="space-y-3">
      <div className="flex items-center justify-between">
        <h2 className="text-sm font-semibold text-ink">Novidades e Atalhos Prospect-On</h2>
        <Link href="/blog" className="text-xs text-brand-ink hover:underline">
          Ver artigos do Dr. Li
        </Link>
      </div>
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        {NEWS_CARDS.map((card) => {
          const Icon = card.Icon;
          return (
            <div
              key={card.title}
              className="rounded-xl border border-hairline bg-elevated p-4 flex flex-col justify-between gap-4 hover:border-brand/40 transition-colors"
            >
              <div className="space-y-2.5">
                <Icon size={34} />
                <h3 className="text-sm font-semibold text-ink">{card.title}</h3>
                <p className="text-xs text-ink-secondary leading-relaxed">{card.copy}</p>
              </div>
              <Link
                href={card.href}
                className="h-8 px-3 rounded-lg bg-surface hover:bg-canvas border border-hairline-strong text-xs font-medium text-ink inline-flex items-center justify-center gap-1.5 transition-colors"
              >
                <span>{card.cta}</span>
                <ArrowRight size={12} />
              </Link>
            </div>
          );
        })}
      </div>
    </section>
  );
}

export function ReformaMcpSpotlightBanner({
  variant = "panel",
  defaultSlide = 0,
}: {
  variant?: "panel" | "blog";
  defaultSlide?: number;
}) {
  const isBlog = variant === "blog";
  const [activeIdx, setActiveIdx] = useState(defaultSlide % CAMPAIGNS.length);
  const [paused, setPaused] = useState(false);

  useEffect(() => {
    if (paused) return;
    const t = setInterval(() => setActiveIdx((i) => (i + 1) % CAMPAIGNS.length), 8000);
    return () => clearInterval(t);
  }, [paused]);

  const c = CAMPAIGNS[activeIdx];
  const ProofIcon =
    c.id === "stoploss" ? TrendingUp : c.id === "reequilibrio" ? Scale : Radio;

  return (
    <div
      onMouseEnter={() => setPaused(true)}
      onMouseLeave={() => setPaused(false)}
      className="rounded-2xl border border-white/10 bg-[#090D16] text-white relative overflow-hidden shadow-xl"
    >
      {/* Imagem de fundo editorial exclusiva em alta definição */}
      <img
        src={c.image}
        alt={c.brandBadge}
        className="absolute inset-0 w-full h-full object-cover object-right opacity-90 transition-all duration-700 pointer-events-none"
      />
      {/* Overlay cinematográfico para contraste impecável do texto à esquerda */}
      <div className="absolute inset-0 bg-gradient-to-r from-[#080B12]/95 via-[#080B12]/80 to-[#080B12]/25 pointer-events-none" />

      <div className="relative z-10 p-6 sm:p-8 grid grid-cols-1 lg:grid-cols-12 gap-6 items-center">
        {/* Esquerda: Copy persuasiva focada em dor + 1 CTA único */}
        <div className="lg:col-span-8 space-y-3.5">
          <span className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full bg-[#E04400]/20 border border-[#E04400]/45 text-[10px] font-bold tracking-widest text-amber-300 uppercase">
            <ShieldCheck size={12} />
            {c.brandBadge}
          </span>

          <h3 className="text-xl sm:text-2xl font-bold leading-tight tracking-tight text-white max-w-2xl">
            {c.headline}
          </h3>

          <p className="text-xs sm:text-sm text-slate-300 leading-relaxed max-w-xl">
            {c.subcopy}
          </p>

          <div className="pt-1 flex flex-wrap items-center gap-3">
            <Link
              href={isBlog ? c.hrefBlog : c.hrefPanel}
              className="h-11 px-5 rounded-xl bg-[#E04400] hover:bg-[#c83b00] text-white text-xs sm:text-sm font-semibold inline-flex items-center gap-2 shadow-lg shadow-[#E04400]/25 transition-all"
            >
              <span>{isBlog ? c.ctaBlog : c.ctaPanel}</span>
              <ArrowRight size={15} />
            </Link>
            {isBlog && (
              <span className="text-[11px] text-slate-400">
                15 dias grátis · Sem cartão de crédito
              </span>
            )}
          </div>
        </div>

        {/* Direita: Cartão flutuante de prova visual (efeito glassmorphism) */}
        <div className="lg:col-span-4 flex lg:justify-end">
          <div className="w-full max-w-[260px] rounded-2xl border border-white/15 bg-[#0D1322]/75 backdrop-blur-md p-4 space-y-2 shadow-2xl">
            <div className="flex items-center justify-between text-[11px] text-amber-300 font-semibold">
              <span>{c.proofLabel}</span>
              <ProofIcon size={15} />
            </div>
            <p className="text-2xl font-bold text-white tracking-tight tabular-nums">
              {c.proofValue}
            </p>
            <p className="text-[11px] text-slate-300 leading-snug">
              {c.proofSub}
            </p>
          </div>
        </div>
      </div>

      {/* Barra discreta de seleção das 3 campanhas no rodapé do banner */}
      <div className="relative z-10 px-6 sm:px-8 py-3 border-t border-white/10 bg-black/25 backdrop-blur-sm flex items-center justify-between gap-2 flex-wrap">
        <div className="flex items-center gap-1.5 flex-wrap">
          {CAMPAIGNS.map((item, idx) => (
            <button
              key={item.id}
              type="button"
              onClick={() => setActiveIdx(idx)}
              className={`px-3 py-1 rounded-full text-[11px] font-medium transition-all cursor-pointer ${
                activeIdx === idx
                  ? "bg-white text-[#090D16] font-semibold"
                  : "text-slate-300 hover:text-white hover:bg-white/10"
              }`}
            >
              {item.tabLabel}
            </button>
          ))}
        </div>
        <span className="text-[10px] text-slate-400 hidden sm:inline">
          Prospect-On · Inteligência em Licitações
        </span>
      </div>
    </div>
  );
}
