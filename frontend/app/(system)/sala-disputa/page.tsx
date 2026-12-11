"use client";

import React from "react";
import Link from "next/link";
import { ArrowRight, Bell, CheckCircle2, Lock, Radio, ShieldCheck } from "lucide-react";
import { IconDisputa } from "../../../components/ProspectIcons";

export default function SalaDisputaPage() {
  return (
    <div className="w-full max-w-[1440px] mx-auto px-4 sm:px-6 lg:px-8 py-6 space-y-6">
      {/* Cabeçalho Focado em Disputa Ao Vivo */}
      <div className="rounded-2xl border border-hairline bg-elevated p-6 space-y-5">
        <div className="flex flex-wrap items-center justify-between gap-3">
          <div className="flex items-center gap-3">
            <IconDisputa size={44} />
            <div>
              <span className="inline-flex items-center gap-1 px-2.5 py-0.5 rounded-full bg-amber-500/15 border border-amber-500/30 text-amber-300 text-[11px] font-semibold">
                <Lock size={11} />
                Recurso de Plano Pago · Operação de Pregão
              </span>
              <h1 className="text-xl font-bold text-ink mt-1">
                Sala de Disputa &amp; Monitoramento de Pregão
              </h1>
            </div>
          </div>
          <Link
            href="/planos"
            className="h-9 px-4 rounded-xl bg-brand hover:bg-brand-hover text-white text-xs font-semibold inline-flex items-center gap-2 transition-colors"
          >
            <span>Liberar em Planos</span>
            <ArrowRight size={14} />
          </Link>
        </div>

        <p className="text-xs sm:text-sm text-ink-secondary leading-relaxed max-w-3xl">
          Ambiente dedicado exclusivamente ao momento da <strong>disputa ao vivo</strong>: acompanhe convocações no chat do pregoeiro, prazos de envio de anexos e monitore a sua trava de lance sem perder o foco do pregão.
        </p>

        <div className="grid grid-cols-1 md:grid-cols-3 gap-3 text-xs">
          {[
            {
              Icon: Radio,
              title: "Monitoramento do Chat do Pregoeiro",
              desc: "Alertas imediatos de convocação, negociação e prazo de habilitação durante a sessão.",
            },
            {
              Icon: ShieldCheck,
              title: "Trava de Lance Sincronizada",
              desc: "Lê automaticamente o piso seguro (Stop-Loss) definido previamente na Calculadora 2027 · Dr. Li.",
            },
            {
              Icon: Bell,
              title: "Integração com Funil Kanban",
              desc: "Atualize o resultado da disputa e o lance vencedor diretamente no histórico da licitação.",
            },
          ].map(({ Icon, title, desc }) => (
            <div key={title} className="p-4 rounded-xl border border-hairline bg-surface space-y-1.5">
              <div className="flex items-center gap-2 text-ink font-semibold">
                <Icon size={15} className="text-brand-ink shrink-0" />
                <span>{title}</span>
              </div>
              <p className="text-ink-muted leading-relaxed">{desc}</p>
            </div>
          ))}
        </div>
      </div>

      {/* Atalho Limpo para a Calculadora 2027 no Escritório do Dr. Li (sem duplicar a ferramenta aqui) */}
      <div className="rounded-2xl border border-brand/25 bg-elevated p-5 flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div className="flex items-center gap-4">
          <img
            src="/dr-li/logo-calculadora-2027.webp"
            alt="Logomarca Calculadora 2027 · Dr. Li"
            className="w-14 h-14 rounded-2xl border border-amber-500/30 shadow-md shrink-0 object-cover"
          />
          <div className="space-y-1">
            <span className="inline-flex items-center gap-1 text-[10px] font-bold uppercase tracking-wider text-amber-400">
              <CheckCircle2 size={11} />
              Centralizada no Escritório do Dr. Li
            </span>
            <h2 className="text-sm sm:text-base font-bold text-ink">
              Precisa calcular seu piso seguro de lance antes da disputa?
            </h2>
            <p className="text-xs text-ink-secondary">
              Acesse a <strong>Calculadora 2027 · Dr. Li</strong> para simular CBS/IBS (LC 214/2025) e gerar o Check-up A4 com embasamento legal.
            </p>
          </div>
        </div>

        <Link
          href="/dr-li?tab=calculadora"
          className="h-10 px-4 rounded-xl bg-brand hover:bg-brand-hover text-white text-xs font-semibold inline-flex items-center justify-center gap-2 shrink-0 transition-colors"
        >
          <span>Abrir Calculadora 2027 · Dr. Li</span>
          <ArrowRight size={14} />
        </Link>
      </div>
    </div>
  );
}
