"use client";

import React from "react";
import Link from "next/link";
import { ArrowRight, CheckCircle2, Lock } from "lucide-react";
import { IconMercado } from "../../../components/ProspectIcons";

export default function MercadoPage() {
  return (
    <div className="max-w-5xl mx-auto px-4 sm:px-6 py-10 space-y-8">
      <div className="rounded-2xl border border-hairline bg-elevated p-8 space-y-5 shadow-lg">
        <div className="flex flex-wrap items-center justify-between gap-3">
          <div className="flex items-center gap-3">
            <IconMercado size={42} />
            <div>
              <span className="inline-flex items-center gap-1 px-2.5 py-0.5 rounded-full bg-amber-500/15 text-amber-700 dark:text-amber-300 text-[11px] font-semibold">
                <Lock size={11} />
                Recurso de Plano Pago
              </span>
              <h1 className="text-2xl font-semibold text-ink mt-1">
                Mercado Atlas &amp; Benchmark CATMAT
              </h1>
            </div>
          </div>
          <Link
            href="/planos"
            className="h-10 px-5 rounded-lg bg-brand hover:bg-brand-hover text-white text-xs font-semibold inline-flex items-center gap-2"
          >
            <span>Conhecer Planos</span>
            <ArrowRight size={14} />
          </Link>
        </div>

        <p className="text-sm text-ink-secondary leading-relaxed">
          Consulte preços homologados no PNCP, calcule a mediana sem valores atípicos (outliers) e estime a faixa competitiva de lances antes da disputa.
        </p>

        <div className="grid grid-cols-1 md:grid-cols-3 gap-4 pt-2 text-xs">
          {[
            "Mediana e remoção automática de outliers",
            "Consulta por código CATMAT / CATSER",
            "Histórico comparativo por UF e órgão contratante",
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
