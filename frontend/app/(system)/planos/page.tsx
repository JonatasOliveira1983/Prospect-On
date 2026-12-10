"use client";

import React, { useEffect, useState } from "react";
import Link from "next/link";
import {
  ArrowRight,
  CalendarClock,
  Check,
  History,
  Sparkles,
} from "lucide-react";
import { api } from "../../../lib/api";

const PLANS = [
  {
    id: "essencial",
    name: "Essencial",
    price: "R$ 147",
    yearlyPrice: "R$ 117",
    yearlyTotal: "R$ 1.404/ano",
    period: "/mês",
    subtitle: "Para ME e EPP que estão estruturando a participação no PNCP.",
    highlight: false,
    ctaLabel: "Assinar Essencial",
    features: [
      "1 empresa (CNPJ) cadastrada no Cofre da Laura",
      "Oráculo PNCP com busca por voz e filtros naturais",
      "Validação automática de prazo Art. 164 (Lei 14.133)",
      "Upload e leitura de CNDs, FGTS, CNDT e Contrato Social",
      "Planilha e Funil Kanban isolados da sua conta",
      "Até 20 Dossiês Executivos A4 completos por mês",
    ],
  },
  {
    id: "profissional",
    name: "Profissional",
    price: "R$ 297",
    yearlyPrice: "R$ 247",
    yearlyTotal: "R$ 2.964/ano",
    period: "/mês",
    subtitle: "Para empresas que disputam pregões e dispensas toda semana.",
    highlight: true,
    badge: "Mais escolhido",
    ctaLabel: "Assinar Profissional",
    features: [
      "Até 5 empresas (CNPJs) no Cofre Multi-Empresa da Laura",
      "Chat Agêntico com MCP movimentando Kanban e Sala de Disputa",
      "Dossiês Executivos A4 e Pergunte ao Edital ilimitados (Dr. Li)",
      "Geração de Esclarecimentos, Impugnações e Recursos (Lei 14.133)",
      "Mercado Atlas: histórico de preços PNCP sem outliers e CATMAT",
      "Sala de Disputa Sentinela com trava automática de Stop-Loss",
      "Boletim diário automático com aderência ao seu CNAE",
    ],
  },
  {
    id: "enterprise",
    name: "Enterprise",
    price: "R$ 597",
    yearlyPrice: "R$ 497",
    yearlyTotal: "R$ 5.964/ano",
    period: "/mês",
    subtitle: "Para assessorias de licitação, consórcios e grupos econômicos.",
    highlight: false,
    ctaLabel: "Assinar Enterprise",
    features: [
      "Empresas (CNPJs) ilimitadas no Cofre Documental",
      "Múltiplos usuários operando com auditoria administrativa",
      "Fluxo completo de Concorrência, Pregão e Dispensa Eletrônica",
      "Confronto simultâneo de acervo técnico e balanço patrimonial",
      "Exportação corporativa A4 em PDF e compartilhamento WhatsApp",
      "Monitoramento de chat ao vivo com Conector Chrome",
      "Onboarding assistido para equipe comercial e jurídica",
    ],
  },
];

export default function PlanosInternosPage() {
  const [billingCycle, setBillingCycle] = useState<"MONTHLY" | "YEARLY">("MONTHLY");
  const [evo, setEvo] = useState<any>(null);
  const [loadingEvo, setLoadingEvo] = useState(true);

  useEffect(() => {
    api
      .getTrialEvolution()
      .then((r) => (r.ok ? r.json() : null))
      .then((d) => {
        if (d) setEvo(d);
      })
      .catch(() => {})
      .finally(() => setLoadingEvo(false));
  }, []);

  const isTrial =
    evo?.plan_tier === "TRIAL_15D" || evo?.plan_tier === "TRIAL_VOUCHER";

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 py-8 space-y-10">
      {/* Banner de Status do Trial & Evolução */}
      {isTrial && (
        <div className="rounded-2xl border border-brand/30 bg-brand/5 p-5 sm:p-6 flex flex-col md:flex-row md:items-center justify-between gap-4">
          <div className="space-y-1">
            <div className="inline-flex items-center gap-2 text-xs font-semibold text-brand-ink">
              <CalendarClock size={15} />
              <span>
                Teste Gratuito Ativo · Dia {evo.days_elapsed} de {evo.days_total || 15}
              </span>
            </div>
            <h2 className="text-lg font-semibold text-ink">
              {evo.is_expired
                ? "Seu período gratuito expirou — escolha um plano para continuar"
                : `Restam ${evo.days_remaining} dia(s) gratuitos na sua conta`}
            </h2>
            <p className="text-xs text-ink-secondary">
              Todas as suas empresas, certidões, buscas e memórias registradas no Turso são preservadas ao ativar qualquer plano.
            </p>
          </div>
          <div className="flex flex-wrap gap-2 text-xs">
            <div className="px-3 py-2 rounded-lg bg-surface border border-hairline">
              <span className="text-ink-muted block">Buscas PNCP</span>
              <strong className="text-ink text-sm">{evo?.metrics?.searches_count ?? 0}</strong>
            </div>
            <div className="px-3 py-2 rounded-lg bg-surface border border-hairline">
              <span className="text-ink-muted block">Empresas</span>
              <strong className="text-ink text-sm">{evo?.metrics?.companies_count ?? 0}</strong>
            </div>
            <div className="px-3 py-2 rounded-lg bg-surface border border-hairline">
              <span className="text-ink-muted block">Salvas/Kanban</span>
              <strong className="text-ink text-sm">{evo?.metrics?.saved_opportunities ?? 0}</strong>
            </div>
          </div>
        </div>
      )}

      {/* Cabeçalho e Alternador */}
      <div className="text-center max-w-2xl mx-auto space-y-4">
        <div className="space-y-2">
          <p className="text-xs font-medium text-brand-ink inline-flex items-center gap-1.5">
            <Sparkles size={13} />
            Planos e Upgrade
          </p>
          <h1 className="text-3xl font-semibold text-ink tracking-tight">
            Escolha seu plano para liberar todos os módulos
          </h1>
          <p className="text-sm text-ink-secondary">
            Ativação imediata via Pix, Cartão ou Boleto (Asaas), liberando Sala de Disputa, Boletim Diário e Mercado CATMAT.
          </p>
        </div>

        <div className="inline-flex items-center p-1 rounded-xl bg-elevated border border-hairline shadow-sm">
          <button
            type="button"
            onClick={() => setBillingCycle("MONTHLY")}
            className={`h-8 px-4 rounded-lg text-xs font-medium transition-colors cursor-pointer ${
              billingCycle === "MONTHLY"
                ? "bg-brand text-white shadow-sm"
                : "text-ink-secondary hover:text-ink"
            }`}
          >
            Mensal
          </button>
          <button
            type="button"
            onClick={() => setBillingCycle("YEARLY")}
            className={`h-8 px-4 rounded-lg text-xs font-medium inline-flex items-center gap-1.5 transition-colors cursor-pointer ${
              billingCycle === "YEARLY"
                ? "bg-brand text-white shadow-sm"
                : "text-ink-secondary hover:text-ink"
            }`}
          >
            <span>Anual</span>
            <span
              className={`px-1.5 py-0.5 rounded text-[10px] font-semibold ${
                billingCycle === "YEARLY"
                  ? "bg-white/20 text-white"
                  : "bg-emerald-500/15 text-emerald-500"
              }`}
            >
              até 20% OFF
            </span>
          </button>
        </div>
      </div>

      {/* Grid dos 3 Planos */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6 items-stretch">
        {PLANS.map((plan) => (
          <div
            key={plan.id}
            className={`rounded-xl p-6 sm:p-8 flex flex-col justify-between ${
              plan.highlight
                ? "bg-elevated border-2 border-brand shadow-xl"
                : "bg-elevated border border-hairline"
            }`}
          >
            <div className="space-y-5">
              <div className="flex items-start justify-between gap-2">
                <div>
                  <h3 className="text-lg font-semibold text-ink">{plan.name}</h3>
                  <p className="text-xs text-ink-muted mt-1">{plan.subtitle}</p>
                </div>
                {plan.badge && (
                  <span className="px-2.5 py-1 rounded-md bg-brand-subtle text-brand-ink text-[11px] font-medium shrink-0">
                    {plan.badge}
                  </span>
                )}
              </div>

              <div className="pb-4 border-b border-hairline space-y-1">
                <div className="flex items-baseline gap-1">
                  <span className="text-3xl font-semibold text-ink tabular-nums">
                    {billingCycle === "YEARLY" ? plan.yearlyPrice : plan.price}
                  </span>
                  <span className="text-xs text-ink-muted">{plan.period}</span>
                </div>
                {billingCycle === "YEARLY" && (
                  <p className="text-[11px] text-emerald-500 font-medium">
                    Cobrança anual de {plan.yearlyTotal}
                  </p>
                )}
              </div>

              <ul className="space-y-2.5 text-xs text-ink-secondary">
                {plan.features.map((feat) => (
                  <li key={feat} className="flex items-start gap-2.5">
                    <Check
                      size={15}
                      strokeWidth={1.5}
                      className="text-[var(--status-success)] shrink-0 mt-0.5"
                    />
                    <span>{feat}</span>
                  </li>
                ))}
              </ul>
            </div>

            <div className="pt-6 mt-6 border-t border-hairline">
              <Link
                href={`/checkout?plano=${plan.id}&ciclo=${billingCycle}`}
                className={`w-full h-10 rounded-lg text-xs font-medium inline-flex items-center justify-center gap-2 transition-colors ${
                  plan.highlight
                    ? "bg-brand hover:bg-brand-hover text-white"
                    : "bg-surface hover:bg-canvas border border-hairline-strong text-ink"
                }`}
              >
                <span>{plan.ctaLabel}</span>
                <ArrowRight size={14} strokeWidth={1.5} />
              </Link>
            </div>
          </div>
        ))}
      </div>

      {/* Evolução Retroativa e Memórias do Cliente */}
      {!loadingEvo && evo?.retroactive_days && (
        <div className="rounded-2xl border border-hairline bg-elevated p-6 space-y-4">
          <div className="flex items-center justify-between gap-2">
            <div className="flex items-center gap-2">
              <History size={18} className="text-brand-ink" />
              <h3 className="text-base font-semibold text-ink">
                Memórias e Evolução Diária (Dias Retroativos)
              </h3>
            </div>
            <Link
              href="/minha-conta"
              className="text-xs text-brand-ink hover:underline"
            >
              Ver histórico completo
            </Link>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-3">
            {evo.retroactive_days.slice(0, 6).map((day: any) => (
              <div
                key={day.date}
                className="p-3.5 rounded-xl border border-hairline bg-surface space-y-2 text-xs"
              >
                <div className="flex items-center justify-between">
                  <span className="font-semibold text-ink">
                    Dia {day.day_number} · {day.relative_label}
                  </span>
                  <span className="text-[11px] text-ink-muted font-mono">
                    {day.date}
                  </span>
                </div>
                {day.events.length === 0 ? (
                  <p className="text-[11px] text-ink-muted">
                    Sem atividades registradas neste dia.
                  </p>
                ) : (
                  <ul className="space-y-1 text-[11px] text-ink-secondary">
                    {day.events.slice(0, 3).map((ev: any, idx: number) => (
                      <li key={idx} className="truncate">
                        • <strong className="text-ink">{ev.title}</strong>
                        {ev.summary ? ` — ${ev.summary}` : ""}
                      </li>
                    ))}
                  </ul>
                )}
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}
