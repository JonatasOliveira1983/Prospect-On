"use client";

import React from "react";
import { CheckCircle2, ExternalLink, Scale, ShieldCheck } from "lucide-react";

interface DrLiCredibilitySealsProps {
  compact?: boolean;
}

const SEALS = [
  {
    title: "Metodologia Receita Federal",
    subtitle: "Repositório aberto MIT · RTC 2027",
    href: "https://github.com/ReceitaFederal/calculadora-rtc-regime-regular",
    accent: "amber",
  },
  {
    title: "Reforma Tributária · LC 214/2025",
    subtitle: "Regras vigentes CBS, IBS & Transição",
    href: "https://www.planalto.gov.br/ccivil_03/leis/lcp/lcp214.htm",
    accent: "orange",
  },
  {
    title: "Base Legal · Lei 14.133/2021",
    subtitle: "944 artigos oficiais · Planalto",
    href: "https://www.planalto.gov.br/ccivil_03/_ato2019-2022/2021/lei/l14133.htm",
    accent: "emerald",
  },
];

export default function DrLiCredibilitySeals({ compact = false }: DrLiCredibilitySealsProps) {
  if (compact) {
    return (
      <div className="flex flex-wrap items-center gap-2">
        {SEALS.map((s) => (
          <a
            key={s.title}
            href={s.href}
            target="_blank"
            rel="noopener noreferrer"
            className="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-full border border-white/10 bg-white/[0.04] hover:bg-white/[0.08] text-[11px] text-slate-200 transition-colors"
            title={`${s.title} — ${s.subtitle}`}
          >
            <ShieldCheck size={12} className="text-amber-400 shrink-0" />
            <span className="font-medium">{s.title}</span>
            <ExternalLink size={10} className="text-slate-400" />
          </a>
        ))}
      </div>
    );
  }

  return (
    <div className="rounded-2xl border border-hairline bg-elevated/80 p-4 space-y-3">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <div className="inline-flex items-center gap-2 text-xs font-semibold text-ink">
          <Scale size={14} className="text-amber-400" />
          <span>Selos de Base Verificada · Fontes Públicas Oficiais (2027)</span>
        </div>
        <span className="text-[11px] text-ink-muted">
          Dados verídicos e atualizados · Ferramenta privada de apoio gerencial
        </span>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-3 gap-2.5">
        {SEALS.map((s) => (
          <a
            key={s.title}
            href={s.href}
            target="_blank"
            rel="noopener noreferrer"
            className="group rounded-xl border border-hairline bg-surface hover:border-amber-500/40 p-3 flex items-center gap-3 transition-colors"
          >
            <div className="w-9 h-9 rounded-xl bg-gradient-to-br from-[#E04400]/20 to-amber-500/15 border border-amber-500/30 flex items-center justify-center shrink-0">
              <CheckCircle2 size={17} className="text-amber-400" />
            </div>
            <div className="min-w-0 flex-1">
              <div className="flex items-center gap-1.5">
                <p className="text-xs font-semibold text-ink truncate">{s.title}</p>
                <ExternalLink
                  size={11}
                  className="text-ink-muted group-hover:text-amber-400 shrink-0 transition-colors"
                />
              </div>
              <p className="text-[11px] text-ink-muted truncate">{s.subtitle}</p>
            </div>
          </a>
        ))}
      </div>
    </div>
  );
}
