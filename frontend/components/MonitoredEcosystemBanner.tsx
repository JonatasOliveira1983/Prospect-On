"use client";

import React from "react";
import Link from "next/link";
import { ArrowRight, Globe2 } from "lucide-react";

interface VectorBrandItem {
  id: string;
  name: string;
  category: string;
  accent: string;
  renderMark: (accent: string) => React.ReactNode;
}

const ECOSYSTEM_BRANDS: VectorBrandItem[] = [
  {
    id: "pncp",
    name: "PNCP",
    category: "Barramento Nacional",
    accent: "#1351B4",
    renderMark: (c) => (
      <svg viewBox="0 0 36 36" className="w-7 h-7 shrink-0">
        <rect x="2" y="4" width="32" height="28" rx="7" fill={c} fillOpacity="0.14" stroke={c} strokeWidth="1.8" />
        <path d="M9 22L15 15L20 19L27 11" fill="none" stroke={c} strokeWidth="2.2" strokeLinecap="round" strokeLinejoin="round" />
        <circle cx="27" cy="11" r="2.3" fill="#16A34A" />
      </svg>
    ),
  },
  {
    id: "comprasgov",
    name: "Compras.gov.br",
    category: "Governo Federal & UASGs",
    accent: "#168821",
    renderMark: (c) => (
      <svg viewBox="0 0 36 36" className="w-7 h-7 shrink-0">
        <circle cx="18" cy="18" r="14" fill={c} fillOpacity="0.14" stroke={c} strokeWidth="1.8" />
        <path d="M11 18.5L15.8 23L25 13.5" fill="none" stroke={c} strokeWidth="2.4" strokeLinecap="round" strokeLinejoin="round" />
      </svg>
    ),
  },
  {
    id: "pcp",
    name: "Portal de Compras",
    category: "Prefeituras & Câmaras",
    accent: "#0284C7",
    renderMark: (c) => (
      <svg viewBox="0 0 36 36" className="w-7 h-7 shrink-0">
        <rect x="3" y="5" width="30" height="26" rx="8" fill={c} fillOpacity="0.14" stroke={c} strokeWidth="1.8" />
        <circle cx="18" cy="18" r="6.5" fill="none" stroke={c} strokeWidth="2" />
        <circle cx="18" cy="18" r="2.2" fill={c} />
      </svg>
    ),
  },
  {
    id: "dou",
    name: "DOU · Seção 3",
    category: "Imprensa Nacional",
    accent: "#CA8A04",
    renderMark: (c) => (
      <svg viewBox="0 0 36 36" className="w-7 h-7 shrink-0">
        <rect x="5" y="4" width="26" height="28" rx="5" fill={c} fillOpacity="0.14" stroke={c} strokeWidth="1.8" />
        <line x1="10" y1="11" x2="26" y2="11" stroke={c} strokeWidth="2" strokeLinecap="round" />
        <line x1="10" y1="17" x2="26" y2="17" stroke={c} strokeWidth="1.8" strokeLinecap="round" />
        <line x1="10" y1="23" x2="20" y2="23" stroke={c} strokeWidth="1.8" strokeLinecap="round" />
      </svg>
    ),
  },
  {
    id: "qd",
    name: "Querido Diário",
    category: "Diários Municipais",
    accent: "#7C3AED",
    renderMark: (c) => (
      <svg viewBox="0 0 36 36" className="w-7 h-7 shrink-0">
        <path d="M7 8H22C25.5 8 29 10.5 29 15V28H12C8.8 28 7 26 7 23V8Z" fill={c} fillOpacity="0.14" stroke={c} strokeWidth="1.8" />
        <circle cx="18" cy="18" r="4.2" fill="none" stroke={c} strokeWidth="2" />
        <line x1="21.2" y1="21.2" x2="24.5" y2="24.5" stroke={c} strokeWidth="2" strokeLinecap="round" />
      </svg>
    ),
  },
  {
    id: "bll",
    name: "BLL Compras",
    category: "Bolsa Eletrônica",
    accent: "#0F766E",
    renderMark: (c) => (
      <svg viewBox="0 0 36 36" className="w-7 h-7 shrink-0">
        <polygon points="18,4 31,11.5 31,24.5 18,32 5,24.5 5,11.5" fill={c} fillOpacity="0.14" stroke={c} strokeWidth="1.8" />
        <text x="18" y="21" textAnchor="middle" fontSize="9.5" fontWeight="800" fill={c}>BLL</text>
      </svg>
    ),
  },
  {
    id: "licitanet",
    name: "Licitanet",
    category: "Pregão & Dispensa",
    accent: "#EA580C",
    renderMark: (c) => (
      <svg viewBox="0 0 36 36" className="w-7 h-7 shrink-0">
        <rect x="4" y="4" width="28" height="28" rx="9" fill={c} fillOpacity="0.14" stroke={c} strokeWidth="1.8" />
        <path d="M13 11V24H24" fill="none" stroke={c} strokeWidth="2.4" strokeLinecap="round" strokeLinejoin="round" />
      </svg>
    ),
  },
  {
    id: "bnc",
    name: "BNC Compras",
    category: "Bolsa Nacional",
    accent: "#2563EB",
    renderMark: (c) => (
      <svg viewBox="0 0 36 36" className="w-7 h-7 shrink-0">
        <circle cx="18" cy="18" r="14" fill={c} fillOpacity="0.14" stroke={c} strokeWidth="1.8" />
        <text x="18" y="21" textAnchor="middle" fontSize="9" fontWeight="800" fill={c}>BNC</text>
      </svg>
    ),
  },
  {
    id: "licitacoese",
    name: "Licitações-e",
    category: "Banco do Brasil",
    accent: "#EAB308",
    renderMark: (c) => (
      <svg viewBox="0 0 36 36" className="w-7 h-7 shrink-0">
        <rect x="4" y="4" width="28" height="28" rx="7" fill={c} fillOpacity="0.16" stroke={c} strokeWidth="1.8" />
        <path d="M11 14L18 10L25 14L18 18L11 14ZM11 22L18 18L25 22L18 26L11 22Z" fill={c} />
      </svg>
    ),
  },
  {
    id: "sebrae",
    name: "SEBRAE",
    category: "Sistema S · Editais",
    accent: "#005EB8",
    renderMark: (c) => (
      <svg viewBox="0 0 36 36" className="w-7 h-7 shrink-0">
        <rect x="3" y="6" width="30" height="24" rx="6" fill={c} fillOpacity="0.14" stroke={c} strokeWidth="1.8" />
        <text x="18" y="21.5" textAnchor="middle" fontSize="10" fontWeight="900" fill={c}>S</text>
        <line x1="9" y1="25" x2="27" y2="25" stroke={c} strokeWidth="1.8" strokeLinecap="round" />
      </svg>
    ),
  },
  {
    id: "senai_sesi",
    name: "SENAI · SESI",
    category: "Sistema Indústria",
    accent: "#DC2626",
    renderMark: (c) => (
      <svg viewBox="0 0 36 36" className="w-7 h-7 shrink-0">
        <rect x="3" y="7" width="30" height="22" rx="5" fill={c} fillOpacity="0.14" stroke={c} strokeWidth="1.8" />
        <line x1="8" y1="13" x2="28" y2="13" stroke={c} strokeWidth="2.2" />
        <text x="18" y="23.5" textAnchor="middle" fontSize="8" fontWeight="800" fill={c}>CNI</text>
      </svg>
    ),
  },
  {
    id: "sesc_senac",
    name: "SESC · SENAC",
    category: "Sistema Comércio",
    accent: "#D97706",
    renderMark: (c) => (
      <svg viewBox="0 0 36 36" className="w-7 h-7 shrink-0">
        <circle cx="18" cy="18" r="13.5" fill={c} fillOpacity="0.14" stroke={c} strokeWidth="1.8" />
        <path d="M11 21C13 15 17 13 25 14C22 19 18 22 11 21Z" fill={c} />
      </svg>
    ),
  },
  {
    id: "estatais",
    name: "Estatais 13.303",
    category: "Caixa · Correios · Petrobras",
    accent: "#059669",
    renderMark: (c) => (
      <svg viewBox="0 0 36 36" className="w-7 h-7 shrink-0">
        <rect x="4" y="6" width="28" height="24" rx="6" fill={c} fillOpacity="0.14" stroke={c} strokeWidth="1.8" />
        <rect x="10" y="13" width="4" height="11" rx="1" fill={c} />
        <rect x="16" y="10" width="4" height="14" rx="1" fill={c} />
        <rect x="22" y="15" width="4" height="9" rx="1" fill={c} />
      </svg>
    ),
  },
  {
    id: "rfb",
    name: "Receita · LC 214",
    category: "Motor CBS / IBS",
    accent: "#1E3A8A",
    renderMark: (c) => (
      <svg viewBox="0 0 36 36" className="w-7 h-7 shrink-0">
        <polygon points="18,4 32,18 18,32 4,18" fill={c} fillOpacity="0.14" stroke={c} strokeWidth="1.8" />
        <circle cx="18" cy="18" r="4.5" fill={c} />
      </svg>
    ),
  },
];

export default function MonitoredEcosystemBanner({
  compact = false,
  ctaHref = "/boas-vindas",
  ctaLabel = "Ativar Radar Nacional (15 dias grátis)",
}: {
  compact?: boolean;
  ctaHref?: string;
  ctaLabel?: string;
}) {
  return (
    <section className="rounded-2xl border border-hairline bg-elevated p-5 sm:p-7 space-y-5">
      <div className="flex flex-col lg:flex-row lg:items-end justify-between gap-4">
        <div className="space-y-1.5 max-w-2xl">
          <div className="inline-flex items-center gap-1.5 text-[11px] font-bold uppercase tracking-wider text-brand-ink">
            <Globe2 size={13} />
            <span>Abrangência Nacional · 27 Estados + União + Municípios + Sistema S</span>
          </div>
          <h2 className={`${compact ? "text-base sm:text-lg" : "text-xl sm:text-2xl"} font-bold text-ink tracking-tight`}>
            Um único radar. Todas as esferas onde o dinheiro público é licitado.
          </h2>
          <p className="text-xs sm:text-sm text-ink-secondary leading-relaxed">
            Do pregão federal multimilionário às dispensas municipais, bolsas eletrônicas e avisos do Sistema S no Diário Oficial — o Prospect-On cruza e deduplica tudo em segundos.
          </p>
        </div>

        {!compact && (
          <Link
            href={ctaHref}
            className="h-10 px-4 rounded-xl bg-brand hover:bg-brand-hover text-white text-xs font-semibold inline-flex items-center gap-2 shrink-0 transition-colors self-start lg:self-auto"
          >
            <span>{ctaLabel}</span>
            <ArrowRight size={14} />
          </Link>
        )}
      </div>

      {/* Grade de Insígnias Vetoriais SVG Nítidas (Modo Claro & Escuro) */}
      <div className="grid grid-cols-2 sm:grid-cols-3 md:grid-cols-4 xl:grid-cols-7 gap-2.5">
        {ECOSYSTEM_BRANDS.map((b) => (
          <div
            key={b.id}
            className="group rounded-xl border border-hairline bg-surface hover:border-brand/45 p-2.5 flex items-center gap-2.5 transition-all"
          >
            <div className="transition-transform duration-200 group-hover:scale-105">
              {b.renderMark(b.accent)}
            </div>
            <div className="min-w-0">
              <p className="text-xs font-bold text-ink truncate leading-tight">
                {b.name}
              </p>
              <p className="text-[10px] text-ink-muted truncate leading-tight mt-0.5">
                {b.category}
              </p>
            </div>
          </div>
        ))}
      </div>

      <div className="flex flex-wrap items-center justify-between gap-2 pt-1 border-t border-hairline text-[10px] text-ink-muted">
        <span>
          Monitoramento independente de APIs governamentais abertas, Diários Oficiais (DOU Seção 3 / Querido Diário) e portais integrados ao barramento da Lei nº 14.133/2021 e Lei nº 13.303/2016.
        </span>
        {compact && (
          <Link
            href="/captacao-oportunidades?tab=search"
            className="text-xs font-semibold text-brand-ink hover:underline inline-flex items-center gap-1"
          >
            Pesquisar agora <ArrowRight size={12} />
          </Link>
        )}
      </div>
    </section>
  );
}
