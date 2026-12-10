"use client";

import React from "react";
import Link from "next/link";
import { ArrowRight, CheckCircle2, Lock } from "lucide-react";
import { IconDisputa } from "../../../components/ProspectIcons";
import RtcTaxCalculatorPanel from "../../../components/RtcTaxCalculatorPanel";

export default function SalaDisputaPage() {
  return (
    <div className="w-full max-w-[1440px] mx-auto px-4 sm:px-6 lg:px-8 py-6 space-y-6">
      <div className="rounded-2xl border border-hairline bg-elevated p-6 space-y-4">
        <div className="flex flex-wrap items-center justify-between gap-3">
          <div className="flex items-center gap-3">
            <IconDisputa size={42} />
            <div>
              <span className="inline-flex items-center gap-1 px-2.5 py-0.5 rounded-full bg-brand/12 text-brand-ink text-[11px] font-semibold">
                <Lock size={11} />
                Stop-Loss Tributário Liberado · LC 214/2025
              </span>
              <h1 className="text-xl font-semibold text-ink mt-1">
                Sala Sentinela &amp; Trava de Stop-Loss
              </h1>
            </div>
          </div>
          <Link
            href="/planos"
            className="h-9 px-4 rounded-xl bg-brand hover:bg-brand-hover text-white text-xs font-semibold inline-flex items-center gap-2"
          >
            <span>Conhecer Planos</span>
            <ArrowRight size={14} />
          </Link>
        </div>

        <p className="text-xs sm:text-sm text-ink-secondary leading-relaxed">
          Defina seu piso seguro de lance já considerando a transição da Reforma Tributária (CBS/IBS) por UF do órgão comprador e acompanhe as convocações do pregoeiro.
        </p>

        <div className="grid grid-cols-1 md:grid-cols-3 gap-3 text-xs">
          {[
            "Trava de margem mínima (Stop-Loss) protegida contra CBS/IBS",
            "Alertas de convocação no chat do pregoeiro",
            "Integração direta com o Funil Kanban e Dr. Li",
          ].map((b) => (
            <div key={b} className="p-3.5 rounded-xl border border-hairline bg-surface flex items-start gap-2.5">
              <CheckCircle2 size={15} className="text-brand-ink shrink-0 mt-0.5" />
              <span className="text-ink-secondary">{b}</span>
            </div>
          ))}
        </div>
      </div>

      {/* Calculadora Oficial da Reforma Tributária + Stop-Loss */}
      <RtcTaxCalculatorPanel />
    </div>
  );
}
