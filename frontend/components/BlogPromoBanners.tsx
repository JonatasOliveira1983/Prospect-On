"use client";

import React from "react";
import Link from "next/link";
import { ArrowRight, CheckCircle2, ShieldCheck, Sparkles } from "lucide-react";

export function BlogHorizontalBanner() {
  return (
    <section className="rounded-2xl border border-brand/30 bg-gradient-to-r from-[#0F172A] via-[#172033] to-[#271418] text-white p-6 sm:p-8 flex flex-col md:flex-row md:items-center justify-between gap-6 shadow-xl">
      <div className="space-y-2 max-w-2xl">
        <span className="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-full bg-white/10 text-[11px] font-semibold text-amber-300">
          <Sparkles size={12} />
          Prospect-On · Inteligência em Licitações
        </span>
        <h2 className="text-xl sm:text-2xl font-semibold tracking-tight">
          Pare de perder horas lendo editais manualmente no PNCP
        </h2>
        <p className="text-xs sm:text-sm text-slate-300 leading-relaxed">
          Teste grátis por <strong>15 dias</strong> sem cartão de crédito: Oráculo PNCP por voz, Cofre da Laura, Dossiê A4 (Dr. Li) e Kanban. Planos a partir de <strong>R$ 147/mês</strong> após o teste.
        </p>
      </div>
      <div className="flex flex-col sm:flex-row items-stretch sm:items-center gap-2.5 shrink-0">
        <Link
          href="/boas-vindas"
          className="h-11 px-6 rounded-lg bg-brand hover:bg-brand-hover text-white text-sm font-semibold inline-flex items-center justify-center gap-2 transition-colors"
        >
          <span>Testar 15 dias grátis</span>
          <ArrowRight size={16} />
        </Link>
      </div>
    </section>
  );
}

export function BlogVerticalBanner() {
  return (
    <aside className="rounded-2xl border border-hairline bg-elevated p-6 space-y-5 shadow-lg sticky top-24">
      <div className="space-y-2">
        <span className="inline-flex items-center gap-1.5 px-2.5 py-0.5 rounded-full bg-brand/10 text-brand-ink text-[11px] font-semibold">
          <ShieldCheck size={12} />
          15 dias grátis · Sem cartão
        </span>
        <h3 className="text-lg font-semibold text-ink leading-snug">
          Dispute licitações com IA do edital ao lance vencedor
        </h3>
        <p className="text-xs text-ink-secondary leading-relaxed">
          Experimente o Prospect-On na prática com os seus próprios editais e certidões.
        </p>
      </div>

      <ul className="space-y-2 text-xs text-ink-secondary">
        {[
          "Oráculo PNCP + Portal de Compras",
          "Cofre Multi-Empresa (Laura) com CNPJ",
          "Dossiê A4 & Pergunte ao Edital (Dr. Li)",
          "Planilha e Funil Kanban isolados",
        ].map((item) => (
          <li key={item} className="flex items-start gap-2">
            <CheckCircle2 size={14} className="text-brand-ink shrink-0 mt-0.5" />
            <span>{item}</span>
          </li>
        ))}
      </ul>

      <div className="pt-2 space-y-2">
        <Link
          href="/boas-vindas"
          className="w-full h-10 rounded-lg bg-brand hover:bg-brand-hover text-white text-xs font-semibold inline-flex items-center justify-center gap-2 transition-colors"
        >
          <span>Começar teste grátis</span>
          <ArrowRight size={14} />
        </Link>
        <p className="text-[11px] text-center text-ink-muted">
          Planos a partir de R$ 147/mês após o período gratuito.
        </p>
      </div>
    </aside>
  );
}
