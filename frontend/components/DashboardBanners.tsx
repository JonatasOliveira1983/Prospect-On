"use client";

import React, { useEffect, useState } from "react";
import Link from "next/link";
import { ArrowRight, ChevronLeft, ChevronRight, ShieldCheck } from "lucide-react";
import {
  IconCofreLaura,
  IconDisputa,
  IconDrLi,
  IconRadarPncp,
} from "./ProspectIcons";

const HERO_BANNERS = [
  {
    badge: "NOVO · Reforma Tributária (LC 214/2025)",
    title: "Calcule CBS/IBS e trave seu Stop-Loss antes de dar lance",
    desc: "Simule a transição 2026–2033 por UF do órgão comprador e gere Requerimento de Reequilíbrio (Art. 124) em PDF A4.",
    cta: "Abrir Calculadora CBS/IBS",
    href: "/sala-disputa",
    gradient: "from-[#1A0D0A] via-[#2B1410] to-[#0F1B33]",
  },
  {
    badge: "Dr. Li · Base Legal Verificada (944 artigos)",
    title: "Vade Mecum Licitatório + Reequilíbrio Art. 124 em segundos",
    desc: "Pesquise Lei 14.133, LC 123 (ME/EPP) e LC 214 direto da fonte oficial ou gere petições sem alucinação jurídica.",
    cta: "Abrir Dr. Li Jurídico",
    href: "/dr-li?tab=vademecum",
    gradient: "from-[#0B1A33] via-[#122645] to-[#2B1216]",
  },
  {
    badge: "Integração MCP · Agentes Autônomos (Hermes)",
    title: "Conecte seus agentes via MCP para consultar leis e gerar PDFs A4",
    desc: "O servidor MCP do Prospect-On permite que agentes externos busquem editais, simulem CBS/IBS e emitam PDFs oficiais.",
    cta: "Ver Memória & MCP",
    href: "/dr-li?tab=reequilibrio",
    gradient: "from-[#0F172A] via-[#18223A] to-[#24122B]",
  },
  {
    badge: "Cofre Multi-Empresa · Laura",
    title: "Zero inabilitação por certidão vencida ou CNAE incompatível",
    desc: "Consulte CNPJs automaticamente e monitore CND Federal, FGTS e CNDT em um só painel.",
    cta: "Gerenciar Cofre",
    href: "/captacao-oportunidades?tab=vault",
    gradient: "from-[#0F172A] via-[#1E293B] to-[#0E3A2F]",
  },
];

const NEWS_CARDS = [
  {
    title: "Oráculo PNCP 2.0",
    copy: "Filtros desktop em 2 painéis com alerta automático do Art. 164.",
    cta: "Explorar editais",
    href: "/captacao-oportunidades?tab=search",
    Icon: IconRadarPncp,
  },
  {
    title: "Dr. Li Jurídico",
    copy: "Resuma o edital e faça perguntas com citação literal da página.",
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
    title: "Sala Stop-Loss",
    copy: "Trave sua margem mínima de lucro na disputa ao vivo.",
    cta: "Conhecer módulo",
    href: "/sala-disputa",
    Icon: IconDisputa,
  },
];

export function PainelPromoCarousel() {
  const [idx, setIdx] = useState(0);

  useEffect(() => {
    const t = setInterval(() => setIdx((i) => (i + 1) % HERO_BANNERS.length), 6000);
    return () => clearInterval(t);
  }, []);

  const b = HERO_BANNERS[idx];

  return (
    <div
      className={`rounded-2xl bg-gradient-to-r ${b.gradient} text-white p-6 flex flex-col justify-between min-h-[168px] relative overflow-hidden shadow-lg`}
    >
      <div className="space-y-2 max-w-xl relative z-10">
        <span className="inline-flex items-center gap-1.5 px-2.5 py-0.5 rounded-full bg-white/10 text-[11px] font-semibold text-amber-300">
          <ShieldCheck size={12} />
          {b.badge}
        </span>
        <h3 className="text-lg sm:text-xl font-semibold leading-snug">{b.title}</h3>
        <p className="text-xs text-slate-200 leading-relaxed">{b.desc}</p>
      </div>

      <div className="pt-4 flex items-center justify-between relative z-10">
        <Link
          href={b.href}
          className="h-9 px-4 rounded-lg bg-[#E8450E] hover:bg-[#d13b09] text-white text-xs font-semibold inline-flex items-center gap-1.5 transition-colors"
        >
          <span>{b.cta}</span>
          <ArrowRight size={13} />
        </Link>

        <div className="flex items-center gap-1.5">
          <button
            type="button"
            onClick={() => setIdx((i) => (i - 1 + HERO_BANNERS.length) % HERO_BANNERS.length)}
            aria-label="Banner anterior"
            className="w-7 h-7 rounded-md bg-white/10 hover:bg-white/20 inline-flex items-center justify-center cursor-pointer"
          >
            <ChevronLeft size={14} />
          </button>
          <button
            type="button"
            onClick={() => setIdx((i) => (i + 1) % HERO_BANNERS.length)}
            aria-label="Próximo banner"
            className="w-7 h-7 rounded-md bg-white/10 hover:bg-white/20 inline-flex items-center justify-center cursor-pointer"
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
}: {
  variant?: "panel" | "blog";
}) {
  const isBlog = variant === "blog";
  return (
    <div className="rounded-2xl border border-brand/25 bg-gradient-to-r from-[#121622] via-[#1C1418] to-[#0F1B2E] text-white p-5 sm:p-6 shadow-md relative overflow-hidden">
      <div
        className="pointer-events-none absolute -top-12 -right-12 w-56 h-56 rounded-full opacity-25 blur-3xl"
        style={{ background: "radial-gradient(circle, #E04400 0%, transparent 70%)" }}
      />
      <div className="relative z-10 flex flex-col lg:flex-row lg:items-center justify-between gap-4">
        <div className="space-y-1.5 max-w-2xl">
          <div className="inline-flex items-center gap-1.5 px-2.5 py-0.5 rounded-full bg-white/10 text-[10px] font-semibold text-amber-300 uppercase tracking-wider">
            <ShieldCheck size={12} />
            <span>Novidade 2026 · LC nº 214/2025 + Base Legal Oficial + MCP</span>
          </div>
          <h3 className="text-base sm:text-lg font-semibold leading-snug">
            {isBlog
              ? "Não dê lance no escuro na Reforma Tributária: simule CBS/IBS e gere Reequilíbrio Art. 124 em PDF A4"
              : "Suite 2026 liberada: Calculadora CBS/IBS, Vade Mecum (944 arts.), Reequilíbrio Art. 124 & MCP"}
          </h3>
          <p className="text-xs text-slate-300 leading-relaxed">
            Metodologia oficial da Receita Federal (LC 214/2025), 944 artigos verificados do Planalto (Lei 14.133, LC 123, LC 214) e servidor MCP pronto para agentes autônomos (Hermes) gerarem PDFs A4.
          </p>
        </div>

        <div className="flex flex-wrap items-center gap-2 shrink-0">
          <Link
            href={isBlog ? "/boas-vindas" : "/sala-disputa"}
            className="h-9 px-3.5 rounded-xl bg-[#E04400] hover:bg-[#c83b00] text-white text-xs font-semibold inline-flex items-center gap-1.5 transition-colors"
          >
            <span>{isBlog ? "Testar 15 dias grátis" : "Calculadora CBS/IBS"}</span>
            <ArrowRight size={13} />
          </Link>
          <Link
            href="/dr-li?tab=vademecum"
            className="h-9 px-3.5 rounded-xl bg-white/10 hover:bg-white/15 border border-white/15 text-white text-xs font-medium inline-flex items-center gap-1.5 transition-colors"
          >
            <span>Vade Mecum (944 arts.)</span>
          </Link>
          <Link
            href="/dr-li?tab=reequilibrio"
            className="h-9 px-3.5 rounded-xl bg-white/10 hover:bg-white/15 border border-white/15 text-white text-xs font-medium inline-flex items-center gap-1.5 transition-colors"
          >
            <span>Reequilíbrio PDF A4</span>
          </Link>
        </div>
      </div>
    </div>
  );
}
