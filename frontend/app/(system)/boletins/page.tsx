"use client";

import React from "react";
import Link from "next/link";
import { ArrowRight, CheckCircle2, Lock } from "lucide-react";
import { IconBoletim } from "../../../components/ProspectIcons";

export default function BoletinsPage() {
  return (
    <div className="max-w-5xl mx-auto px-4 sm:px-6 py-10 space-y-8">
      <div className="rounded-2xl border border-hairline bg-elevated p-8 space-y-5 shadow-lg">
        <div className="flex flex-wrap items-center justify-between gap-3">
          <div className="flex items-center gap-3">
            <IconBoletim size={42} />
            <div>
              <span className="inline-flex items-center gap-1 px-2.5 py-0.5 rounded-full bg-amber-500/15 text-amber-700 dark:text-amber-300 text-[11px] font-semibold">
                <Lock size={11} />
                Recurso de Plano Pago
              </span>
              <h1 className="text-2xl font-semibold text-ink mt-1">
                Boletim Diário Automático por CNAE
              </h1>
            </div>
          </div>
          <Link
            href="/planos"
            className="h-10 px-5 rounded-lg bg-brand hover:bg-brand-hover text-white text-xs font-semibold inline-flex items-center gap-2"
          >
            <span>Liberar em Planos (a partir de R$ 147/mês)</span>
            <ArrowRight size={14} />
          </Link>
        </div>

        <p className="text-sm text-ink-secondary leading-relaxed">
          Receba diariamente as novas licitações do PNCP e do Portal de Compras Públicas filtradas exatamente pelo CNAE, faixa de valor e estados da sua empresa.
        </p>

        <div className="grid grid-cols-1 md:grid-cols-3 gap-4 pt-2 text-xs">
          {[
            "Filtros automáticos por CNAE e palavras-chave",
            "Alerta antecipado do prazo de impugnação (Art. 164)",
            "Calendário mensal de boletins lidos e pendentes",
          ].map((b) => (
            <div key={b} className="p-4 rounded-xl border border-hairline bg-surface flex items-start gap-2.5">
              <CheckCircle2 size={15} className="text-brand-ink shrink-0 mt-0.5" />
              <span className="text-ink-secondary">{b}</span>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}
