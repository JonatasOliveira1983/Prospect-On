"use client";

import React, { useEffect, useMemo, useState } from "react";
import Link from "next/link";
import {
  ArrowRight,
  Calendar,
  ChevronRight,
  History,
  Lock,
  MapPin,
} from "lucide-react";
import {
  IconBoletim,
  IconCofreLaura,
  IconDisputa,
  IconDrLi,
  IconKanban,
  IconMercado,
  IconRadarPncp,
} from "../../../components/ProspectIcons";
import {
  PainelNewsStrip,
  PainelPromoCarousel,
} from "../../../components/DashboardBanners";
import { api } from "../../../lib/api";

const TOOL_GROUPS = [
  {
    title: "Oportunidades de Negócio",
    highlight: false,
    items: [
      {
        label: "Captação PNCP",
        href: "/captacao-oportunidades?tab=search",
        Icon: IconRadarPncp,
        badge: "",
      },
      {
        label: "Boletim Diário",
        href: "/boletins",
        Icon: IconBoletim,
        badge: "Plano Pago",
      },
      {
        label: "Planilha e Kanban",
        href: "/captacao-oportunidades?tab=saved",
        Icon: IconKanban,
        badge: "",
      },
    ],
  },
  {
    title: "Inteligência Artificial · Dr. Li",
    highlight: true,
    items: [
      {
        label: "Dr. Li Jurídico",
        href: "/dr-li",
        Icon: IconDrLi,
        badge: "Ativo",
      },
      {
        label: "Dossiê A4 & Edital",
        href: "/captacao-oportunidades?tab=search",
        Icon: IconDrLi,
        badge: "",
      },
      {
        label: "Artigos & Guias",
        href: "/blog",
        Icon: IconDrLi,
        badge: "",
      },
    ],
  },
  {
    title: "Gestão & Habilitação",
    highlight: false,
    items: [
      {
        label: "Cofre da Laura",
        href: "/captacao-oportunidades?tab=vault",
        Icon: IconCofreLaura,
        badge: "",
      },
      {
        label: "Evolução & LGPD",
        href: "/minha-conta",
        Icon: IconCofreLaura,
        badge: "",
      },
      {
        label: "Planos e Upgrade",
        href: "/planos",
        Icon: IconKanban,
        badge: "",
      },
    ],
  },
  {
    title: "Automação & Inteligência (Pago)",
    highlight: false,
    items: [
      {
        label: "Sala Stop-Loss",
        href: "/sala-disputa",
        Icon: IconDisputa,
        badge: "Plano Pago",
      },
      {
        label: "Mercado CATMAT",
        href: "/mercado",
        Icon: IconMercado,
        badge: "Plano Pago",
      },
    ],
  },
];

const TOP_STATES = [
  { uf: "SP", label: "São Paulo" },
  { uf: "MG", label: "Minas Gerais" },
  { uf: "PR", label: "Paraná" },
  { uf: "RJ", label: "Rio de Janeiro" },
  { uf: "SC", label: "Santa Catarina" },
  { uf: "RS", label: "Rio Grande do Sul" },
];

export default function PainelDesktopPage() {
  const [evo, setEvo] = useState<any>(null);

  useEffect(() => {
    api
      .getTrialEvolution()
      .then((r) => (r.ok ? r.json() : null))
      .then((d) => {
        if (d) setEvo(d);
      })
      .catch(() => {});
  }, []);

  const currentMonthDays = useMemo(() => {
    const now = new Date();
    const year = now.getFullYear();
    const month = now.getMonth();
    const total = new Date(year, month + 1, 0).getDate();
    const today = now.getDate();
    return {
      monthLabel: now.toLocaleDateString("pt-BR", { month: "long", year: "numeric" }),
      today,
      days: Array.from({ length: total }, (_, i) => i + 1),
    };
  }, []);

  return (
    <div className="max-w-[1600px] w-full mx-auto px-4 sm:px-6 lg:px-8 py-6 space-y-8">
      {/* 1. Nossas Ferramentas (Grade Desktop 2x2) */}
      <section className="space-y-3">
        <div className="flex items-center justify-between">
          <h1 className="text-base font-semibold text-ink">Nossas Ferramentas</h1>
          <Link href="/planos" className="text-xs text-brand-ink hover:underline">
            Ver planos a partir de R$ 147/mês
          </Link>
        </div>

        <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
          {TOOL_GROUPS.map((group) => (
            <div
              key={group.title}
              className={`rounded-2xl border p-4 sm:p-5 space-y-3.5 ${
                group.highlight
                  ? "border-emerald-500/30 bg-emerald-500/5"
                  : "border-hairline bg-elevated"
              }`}
            >
              <p className="text-xs font-semibold text-ink">{group.title}</p>
              <div className="grid grid-cols-2 sm:grid-cols-3 gap-2.5">
                {group.items.map((item) => {
                  const Icon = item.Icon;
                  return (
                    <Link
                      key={item.label}
                      href={item.href}
                      className="rounded-xl border border-hairline bg-surface hover:border-brand/40 p-3 flex flex-col items-center text-center gap-2 transition-colors relative"
                    >
                      {item.badge && (
                        <span
                          className={`absolute top-1.5 right-1.5 px-1.5 py-0.5 rounded text-[9px] font-semibold inline-flex items-center gap-0.5 ${
                            item.badge === "Ativo"
                              ? "bg-emerald-500/15 text-emerald-600 dark:text-emerald-300"
                              : "bg-amber-500/15 text-amber-700 dark:text-amber-300"
                          }`}
                        >
                          {item.badge !== "Ativo" && <Lock size={8} />}
                          {item.badge}
                        </span>
                      )}
                      <Icon size={32} />
                      <span className="text-xs font-medium text-ink leading-tight">
                        {item.label}
                      </span>
                    </Link>
                  );
                })}
              </div>
            </div>
          ))}
        </div>
      </section>

      {/* 2. Dashboard (KPIs à esquerda + Banner Carrossel à direita) */}
      <section className="space-y-3">
        <h2 className="text-sm font-semibold text-ink">Dashboard Operacional</h2>
        <div className="grid grid-cols-1 lg:grid-cols-12 gap-5 items-stretch">
          <div className="lg:col-span-6 grid grid-cols-2 gap-3.5">
            <Link
              href="/planos"
              className="rounded-xl border border-hairline bg-elevated p-4 flex flex-col justify-between hover:border-brand/40 transition-colors"
            >
              <span className="text-2xl font-semibold text-ink tabular-nums">
                {evo?.days_remaining ?? 15}d
              </span>
              <div className="flex items-center justify-between text-xs pt-2">
                <span className="text-ink-muted">Restantes no Trial</span>
                <span className="text-brand-ink font-medium">Planos</span>
              </div>
            </Link>

            <Link
              href="/captacao-oportunidades?tab=search"
              className="rounded-xl border border-hairline bg-elevated p-4 flex flex-col justify-between hover:border-brand/40 transition-colors"
            >
              <span className="text-2xl font-semibold text-ink tabular-nums">
                {evo?.metrics?.searches_count ?? 0}
              </span>
              <div className="flex items-center justify-between text-xs pt-2">
                <span className="text-ink-muted">Buscas PNCP</span>
                <span className="text-brand-ink font-medium">Buscar</span>
              </div>
            </Link>

            <Link
              href="/captacao-oportunidades?tab=vault"
              className="rounded-xl border border-hairline bg-elevated p-4 flex flex-col justify-between hover:border-brand/40 transition-colors"
            >
              <span className="text-2xl font-semibold text-ink tabular-nums">
                {evo?.metrics?.companies_count ?? 0}
              </span>
              <div className="flex items-center justify-between text-xs pt-2">
                <span className="text-ink-muted">Empresas no Cofre</span>
                <span className="text-brand-ink font-medium">Gerenciar</span>
              </div>
            </Link>

            <Link
              href="/captacao-oportunidades?tab=saved"
              className="rounded-xl border border-hairline bg-elevated p-4 flex flex-col justify-between hover:border-brand/40 transition-colors"
            >
              <span className="text-2xl font-semibold text-ink tabular-nums">
                {evo?.metrics?.saved_opportunities ?? 0}
              </span>
              <div className="flex items-center justify-between text-xs pt-2">
                <span className="text-ink-muted">Salvas / Kanban</span>
                <span className="text-brand-ink font-medium">Visualizar</span>
              </div>
            </Link>
          </div>

          <div className="lg:col-span-6">
            <PainelPromoCarousel />
          </div>
        </div>
      </section>

      {/* 3. Novidades e Atalhos Prospect-On */}
      <PainelNewsStrip />

      {/* 4. Oportunidades por Estado + Agenda/Calendário + Evolução Retroativa */}
      <section className="grid grid-cols-1 lg:grid-cols-12 gap-5 items-start">
        {/* Oportunidades por UF */}
        <div className="lg:col-span-4 rounded-2xl border border-hairline bg-elevated p-5 space-y-4">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-2 text-sm font-semibold text-ink">
              <MapPin size={15} className="text-brand-ink" />
              <span>Explorar PNCP por Estado</span>
            </div>
            <Link
              href="/captacao-oportunidades?tab=search"
              className="text-xs text-brand-ink hover:underline"
            >
              Ver todos
            </Link>
          </div>
          <div className="divide-y divide-hairline text-xs">
            {TOP_STATES.map((st) => (
              <Link
                key={st.uf}
                href={`/captacao-oportunidades?tab=search&uf=${st.uf}`}
                className="py-2.5 flex items-center justify-between hover:text-brand-ink transition-colors"
              >
                <span className="font-medium text-ink">
                  {st.label} ({st.uf})
                </span>
                <ChevronRight size={14} className="text-ink-muted" />
              </Link>
            ))}
          </div>
        </div>

        {/* Calendário Mensal de Sessões */}
        <div className="lg:col-span-4 rounded-2xl border border-hairline bg-elevated p-5 space-y-4">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-2 text-sm font-semibold text-ink capitalize">
              <Calendar size={15} className="text-brand-ink" />
              <span>{currentMonthDays.monthLabel}</span>
            </div>
            <Link
              href="/captacao-oportunidades?tab=saved"
              className="text-xs text-brand-ink hover:underline"
            >
              Abrir Kanban
            </Link>
          </div>
          <div className="grid grid-cols-7 gap-1.5 text-center text-[11px]">
            {["D", "S", "T", "Q", "Q", "S", "S"].map((d, i) => (
              <span key={i} className="text-ink-muted font-semibold py-1">
                {d}
              </span>
            ))}
            {currentMonthDays.days.map((day) => {
              const isToday = day === currentMonthDays.today;
              return (
                <div
                  key={day}
                  className={`py-1.5 rounded-lg font-medium ${
                    isToday
                      ? "bg-brand text-white"
                      : "bg-surface text-ink-secondary"
                  }`}
                >
                  {day}
                </div>
              );
            })}
          </div>
        </div>

        {/* Memórias e Dias Retroativos (Turso) */}
        <div className="lg:col-span-4 rounded-2xl border border-hairline bg-elevated p-5 space-y-4">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-2 text-sm font-semibold text-ink">
              <History size={15} className="text-brand-ink" />
              <span>Sua Evolução (Dias Retroativos)</span>
            </div>
            <Link href="/minha-conta" className="text-xs text-brand-ink hover:underline inline-flex items-center gap-1">
              Histórico <ArrowRight size={12} />
            </Link>
          </div>

          <div className="space-y-2.5 text-xs">
            {(evo?.retroactive_days || []).slice(0, 4).map((day: any) => (
              <div
                key={day.date}
                className="p-3 rounded-xl border border-hairline bg-surface space-y-1"
              >
                <div className="flex items-center justify-between">
                  <span className="font-semibold text-ink">
                    Dia {day.day_number} · {day.relative_label}
                  </span>
                  <span className="text-[10px] font-mono text-ink-muted">{day.date}</span>
                </div>
                <p className="text-[11px] text-ink-secondary truncate">
                  {day.events.length > 0
                    ? day.events[0].title
                    : "Nenhuma atividade registrada neste dia."}
                </p>
              </div>
            ))}
            {(!evo?.retroactive_days || evo.retroactive_days.length === 0) && (
              <p className="text-xs text-ink-muted">
                Suas buscas, empresas no cofre e oportunidades salvas aparecerão aqui dia a dia.
              </p>
            )}
          </div>
        </div>
      </section>
    </div>
  );
}
