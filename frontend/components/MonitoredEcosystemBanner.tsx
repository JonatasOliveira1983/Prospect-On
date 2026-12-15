"use client";

import React from "react";
import Link from "next/link";
import { ArrowRight, Globe2 } from "lucide-react";
import { SpotlightCard } from "./ui/ReactBits";

interface OfficialBrandLogo {
  id: string;
  name: string;
  category: string;
  src: string;
  imgClass?: string;
}

const OFFICIAL_LOGOS: OfficialBrandLogo[] = [
  {
    id: "pncp",
    name: "PNCP Oficial",
    category: "Portal Nacional · Lei 14.133",
    src: "/logos-fontes/pncp.svg",
    imgClass: "h-7 max-w-[118px]",
  },
  {
    id: "comprasgov",
    name: "Compras.gov.br",
    category: "Governo Federal & UASGs",
    src: "/logos-fontes/govbr.svg",
    imgClass: "h-6 max-w-[96px]",
  },
  {
    id: "pcp",
    name: "Portal de Compras Públicas",
    category: "Prefeituras & Câmaras",
    src: "/logos-fontes/pcp.png",
    imgClass: "h-7 max-w-[122px]",
  },
  {
    id: "bll",
    name: "BLL Compras",
    category: "Bolsa de Licitações",
    src: "/logos-fontes/bll.png",
    imgClass: "h-7 max-w-[112px]",
  },
  {
    id: "licitanet",
    name: "Licitanet",
    category: "Licitações Eletrônicas",
    src: "/logos-fontes/licitanet.png",
    imgClass: "h-8 w-8 rounded-lg",
  },
  {
    id: "bnc",
    name: "BNC Compras",
    category: "Bolsa Nacional de Compras",
    src: "/logos-fontes/bnc.png",
    imgClass: "h-7 max-w-[104px]",
  },
  {
    id: "bb",
    name: "Licitações-e (BB)",
    category: "Banco do Brasil",
    src: "/logos-fontes/bb.svg",
    imgClass: "h-7 max-w-[96px]",
  },
  {
    id: "dou",
    name: "Imprensa Nacional · DOU",
    category: "Diário Oficial · Seção 3",
    src: "/logos-fontes/dou.svg",
    imgClass: "h-7 w-7",
  },
  {
    id: "qd",
    name: "Querido Diário",
    category: "Diários Oficiais Municipais",
    src: "/logos-fontes/qd.svg",
    imgClass: "h-7 max-w-[116px]",
  },
  {
    id: "sebrae",
    name: "SEBRAE",
    category: "Sistema S · Editais",
    src: "/logos-fontes/sebrae.svg",
    imgClass: "h-6 max-w-[96px]",
  },
  {
    id: "senai",
    name: "SENAI",
    category: "Sistema Indústria",
    src: "/logos-fontes/senai.png",
    imgClass: "h-5 max-w-[104px]",
  },
  {
    id: "sesi",
    name: "SESI",
    category: "Sistema Indústria",
    src: "/logos-fontes/sesi.png",
    imgClass: "h-5 max-w-[96px]",
  },
  {
    id: "sesc",
    name: "SESC",
    category: "Sistema Comércio",
    src: "/logos-fontes/sesc.png",
    imgClass: "h-8 w-8 rounded-md",
  },
  {
    id: "senac",
    name: "SENAC",
    category: "Sistema Comércio",
    src: "/logos-fontes/senac.svg",
    imgClass: "h-7 max-w-[96px]",
  },
  {
    id: "caixa",
    name: "CAIXA",
    category: "Estatal · Lei 13.303",
    src: "/logos-fontes/caixa.svg",
    imgClass: "h-5 max-w-[96px]",
  },
  {
    id: "petrobras",
    name: "Petrobras",
    category: "Estatal · Lei 13.303",
    src: "/logos-fontes/petrobras.svg",
    imgClass: "h-6 max-w-[112px]",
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
            <span>Abrangência Nacional · 16+ Portais, Bolsas, Diários Oficiais, Sistema S &amp; Estatais</span>
          </div>
          <h2 className={`${compact ? "text-base sm:text-lg" : "text-xl sm:text-2xl"} font-bold text-ink tracking-tight`}>
            Um único radar. Todas as esferas onde o dinheiro público é licitado.
          </h2>
          <p className="text-xs sm:text-sm text-ink-secondary leading-relaxed">
            Do pregão federal multimilionário às dispensas municipais, bolsas eletrônicas (BLL, Licitanet, BNC), Sistema S e Estatais — o Prospect-On cruza e deduplica tudo em segundos.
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

      {/* Grade de Logotipos Oficiais Reais com integração dark-mode elegante */}
      <div className="grid grid-cols-2 sm:grid-cols-3 md:grid-cols-4 xl:grid-cols-8 gap-3">
        {OFFICIAL_LOGOS.map((b) => (
          <SpotlightCard
            key={b.id}
            spotlightColor="rgba(220, 38, 38, 0.12)"
            className="group rounded-xl border border-hairline bg-surface p-2.5 flex flex-col justify-between gap-2"
          >
            <div className="h-12 w-full rounded-lg bg-slate-50/95 dark:bg-zinc-900/90 border border-slate-200/70 dark:border-white/[0.08] flex items-center justify-center px-2.5 overflow-hidden transition-colors group-hover:dark:bg-zinc-800/90">
              <img
                src={b.src}
                alt={b.name}
                loading="lazy"
                className={`object-contain transition-all duration-300 dark:opacity-85 dark:group-hover:opacity-100 group-hover:scale-105 ${b.imgClass || "h-7 max-w-[110px]"}`}
              />
            </div>
            <div className="min-w-0 px-0.5">
              <p className="text-[11px] font-bold text-ink truncate leading-tight">
                {b.name}
              </p>
              <p className="text-[9.5px] text-ink-muted truncate leading-tight mt-0.5">
                {b.category}
              </p>
            </div>
          </SpotlightCard>
        ))}
      </div>

      <div className="flex flex-wrap items-center justify-between gap-2 pt-1 border-t border-hairline text-[10px] text-ink-muted">
        <span>
          As marcas acima pertencem às suas respectivas instituições e identificam as bases públicas, bolsas e Diários Oficiais monitorados de forma independente pelo Radar Prospect-On.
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
