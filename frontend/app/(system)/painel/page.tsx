"use client";

import React, { useEffect, useMemo, useState } from "react";
import Link from "next/link";
import {
  ArrowRight,
  Calendar,
  ChevronLeft,
  ChevronRight,
  Clock,
  FileCheck2,
  Lock,
  MapPin,
  ShieldAlert,
  Sparkles,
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
import BrazilRadarMap from "../../../components/BrazilRadarMap";
import KanbanDonutChart, { DonutSegment } from "../../../components/KanbanDonutChart";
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
        href: "/captacao-oportunidades?tab=saved",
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
        label: "Empresas & Cofre",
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
    title: "Automação & Inteligência",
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

const UF_NAMES: Record<string, string> = {
  AC: "Acre",
  AL: "Alagoas",
  AP: "Amapá",
  AM: "Amazonas",
  BA: "Bahia",
  CE: "Ceará",
  DF: "Distrito Federal",
  ES: "Espírito Santo",
  GO: "Goiás",
  MA: "Maranhão",
  MT: "Mato Grosso",
  MS: "Mato Grosso do Sul",
  MG: "Minas Gerais",
  PA: "Pará",
  PB: "Paraíba",
  PR: "Paraná",
  PE: "Pernambuco",
  PI: "Piauí",
  RJ: "Rio de Janeiro",
  RN: "Rio Grande do Norte",
  RS: "Rio Grande do Sul",
  RO: "Rondônia",
  RR: "Roraima",
  SC: "Santa Catarina",
  SP: "São Paulo",
  SE: "Sergipe",
  TO: "Tocantins",
};

const DEFAULT_FEATURED_UFS = ["SP", "MG", "PR", "CE", "RJ", "RS"];

interface SavedOpp {
  pncp_id?: string;
  orgao?: string;
  objeto?: string;
  uf?: string;
  city?: string;
  edital_number?: string;
  session_date?: string;
  estimated_value?: number | null;
  orcamento_sigiloso?: boolean;
  pipeline_stage?: string;
  dossier?: unknown;
}

interface VaultDoc {
  id?: string | number;
  validity_status?: string;
  name?: string;
}

function parseSessionDate(raw?: string): { year: number; month: number; day: number; time: string } | null {
  if (!raw || typeof raw !== "string") return null;
  const br = raw.match(/(\d{2})\/(\d{2})\/(\d{4})(?:.*?(\d{2}:\d{2}))?/);
  if (br) {
    return {
      day: parseInt(br[1], 10),
      month: parseInt(br[2], 10) - 1,
      year: parseInt(br[3], 10),
      time: br[4] || "",
    };
  }
  const iso = raw.match(/(\d{4})-(\d{2})-(\d{2})(?:[T ](\d{2}:\d{2}))?/);
  if (iso) {
    return {
      year: parseInt(iso[1], 10),
      month: parseInt(iso[2], 10) - 1,
      day: parseInt(iso[3], 10),
      time: iso[4] || "",
    };
  }
  return null;
}

function normalizeStage(item: SavedOpp): string {
  const raw = (item.pipeline_stage || "PLANILHA").toUpperCase();
  const hasDossier = Boolean(
    item.dossier &&
      (typeof item.dossier === "string"
        ? item.dossier.trim().length > 2
        : Object.keys(item.dossier as Record<string, unknown>).length > 0)
  );
  if (hasDossier && (raw === "PLANILHA" || raw === "ANALISANDO")) {
    return "DOSSIE_GERADO";
  }
  return raw;
}

export default function PainelDesktopPage() {
  const [evo, setEvo] = useState<any>(null);
  const [savedItems, setSavedItems] = useState<SavedOpp[]>([]);
  const [docs, setDocs] = useState<VaultDoc[]>([]);
  const [hoveredUf, setHoveredUf] = useState<string | null>(null);

  const todayDate = useMemo(() => new Date(), []);
  const [calMonth, setCalMonth] = useState<Date>(
    () => new Date(todayDate.getFullYear(), todayDate.getMonth(), 1)
  );
  const [selectedDayKey, setSelectedDayKey] = useState<string>(() => {
    const y = todayDate.getFullYear();
    const m = String(todayDate.getMonth() + 1).padStart(2, "0");
    const d = String(todayDate.getDate()).padStart(2, "0");
    return `${y}-${m}-${d}`;
  });

  const [npsScore, setNpsScore] = useState<number | null>(null);

  useEffect(() => {
    try {
      const stored = localStorage.getItem("prospect_on_nps_score");
      if (stored !== null) {
        const parsed = parseInt(stored, 10);
        if (!Number.isNaN(parsed)) setNpsScore(parsed);
      }
    } catch {}

    Promise.allSettled([
      api.getTrialEvolution().then((r) => (r.ok ? r.json() : null)),
      api.biddingSaved().then((r) => (r.ok ? r.json() : null)),
      api.getUserDocuments().then((r) => (r.ok ? r.json() : null)),
    ]).then(([evoRes, savedRes, docsRes]) => {
      if (evoRes.status === "fulfilled" && evoRes.value) {
        setEvo(evoRes.value);
      }
      if (savedRes.status === "fulfilled" && savedRes.value) {
        const list = Array.isArray(savedRes.value)
          ? savedRes.value
          : Array.isArray(savedRes.value.items)
          ? savedRes.value.items
          : [];
        setSavedItems(list);
      }
      if (docsRes.status === "fulfilled" && docsRes.value) {
        const dList = Array.isArray(docsRes.value)
          ? docsRes.value
          : Array.isArray(docsRes.value.documents)
          ? docsRes.value.documents
          : Array.isArray(docsRes.value.items)
          ? docsRes.value.items
          : [];
        setDocs(dList);
      }
    });
  }, []);

  // Métricas reais derivadas de savedItems e docs
  const metrics = useMemo(() => {
    const countsByUf: Record<string, number> = {};
    let dossierCount = 0;
    let sigilosoCount = 0;
    let next7DaysCount = 0;
    let todaySessionsCount = 0;

    const sessionsByDate: Record<string, Array<{ item: SavedOpp; time: string }>> = {};

    const startOfToday = new Date(
      todayDate.getFullYear(),
      todayDate.getMonth(),
      todayDate.getDate()
    ).getTime();
    const endOf7Days = startOfToday + 7 * 24 * 60 * 60 * 1000;

    const stageBuckets = {
      analisando: 0,
      dossie: 0,
      disputa: 0,
      ganhas: 0,
    };

    for (const item of savedItems) {
      const uf = (item.uf || "").trim().toUpperCase();
      if (uf && UF_NAMES[uf]) {
        countsByUf[uf] = (countsByUf[uf] || 0) + 1;
      }

      const stage = normalizeStage(item);
      if (stage === "DOSSIE_GERADO" || stage === "HABILITACAO_OK") {
        dossierCount += 1;
        stageBuckets.dossie += 1;
      } else if (stage === "PROPOSTA_ENVIADA" || stage === "EM_DISPUTA") {
        stageBuckets.disputa += 1;
      } else if (stage === "GANHA") {
        stageBuckets.ganhas += 1;
      } else {
        stageBuckets.analisando += 1;
      }

      if (item.orcamento_sigiloso || item.estimated_value === 0) {
        sigilosoCount += 1;
      }

      const parsed = parseSessionDate(item.session_date);
      if (parsed) {
        const key = `${parsed.year}-${String(parsed.month + 1).padStart(2, "0")}-${String(
          parsed.day
        ).padStart(2, "0")}`;
        if (!sessionsByDate[key]) sessionsByDate[key] = [];
        sessionsByDate[key].push({ item, time: parsed.time });

        const ts = new Date(parsed.year, parsed.month, parsed.day).getTime();
        if (ts === startOfToday) todaySessionsCount += 1;
        if (ts >= startOfToday && ts <= endOf7Days) next7DaysCount += 1;
      }
    }

    const expiringDocsCount = docs.filter((d) => {
      const st = (d.validity_status || "").toUpperCase();
      return st === "VENCE_EM_BREVE" || st === "VENCIDO";
    }).length;

    const rankedUfs = Object.entries(countsByUf)
      .sort((a, b) => b[1] - a[1])
      .slice(0, 6)
      .map(([uf, count]) => ({ uf, label: UF_NAMES[uf] || uf, count }));

    const topUfs =
      rankedUfs.length >= 6
        ? rankedUfs
        : [
            ...rankedUfs,
            ...DEFAULT_FEATURED_UFS.filter((u) => !rankedUfs.some((r) => r.uf === u))
              .slice(0, 6 - rankedUfs.length)
              .map((uf) => ({ uf, label: UF_NAMES[uf] || uf, count: 0 })),
          ];

    const donutSegments: DonutSegment[] = [
      { key: "analisando", label: "Analisando", value: stageBuckets.analisando, color: "#3B82F6" },
      { key: "dossie", label: "Dossiê Pronto", value: stageBuckets.dossie, color: "#E04400" },
      { key: "disputa", label: "Em Disputa", value: stageBuckets.disputa, color: "#F59E0B" },
      { key: "ganhas", label: "Ganhas", value: stageBuckets.ganhas, color: "#10B981" },
    ];

    return {
      countsByUf,
      topUfs,
      dossierCount,
      sigilosoCount,
      next7DaysCount,
      todaySessionsCount,
      expiringDocsCount,
      sessionsByDate,
      donutSegments,
    };
  }, [savedItems, docs, todayDate]);

  // Matriz do calendário mensal (iniciando na Segunda-feira)
  const calendarGrid = useMemo(() => {
    const year = calMonth.getFullYear();
    const month = calMonth.getMonth();
    const firstDayOfWeek = new Date(year, month, 1).getDay(); // 0=Dom..6=Sab
    const mondayOffset = (firstDayOfWeek + 6) % 7; // 0=Seg..6=Dom
    const daysInMonth = new Date(year, month + 1, 0).getDate();
    const prevMonthDays = new Date(year, month, 0).getDate();

    const cells: Array<{
      day: number;
      inMonth: boolean;
      key: string;
    }> = [];

    for (let i = mondayOffset - 1; i >= 0; i--) {
      const d = prevMonthDays - i;
      const prevDate = new Date(year, month - 1, d);
      const key = `${prevDate.getFullYear()}-${String(prevDate.getMonth() + 1).padStart(
        2,
        "0"
      )}-${String(d).padStart(2, "0")}`;
      cells.push({ day: d, inMonth: false, key });
    }
    for (let d = 1; d <= daysInMonth; d++) {
      const key = `${year}-${String(month + 1).padStart(2, "0")}-${String(d).padStart(2, "0")}`;
      cells.push({ day: d, inMonth: true, key });
    }
    while (cells.length < 35) {
      const d = cells.length - (mondayOffset + daysInMonth) + 1;
      const nextDate = new Date(year, month + 1, d);
      const key = `${nextDate.getFullYear()}-${String(nextDate.getMonth() + 1).padStart(
        2,
        "0"
      )}-${String(d).padStart(2, "0")}`;
      cells.push({ day: d, inMonth: false, key });
    }

    return {
      label: calMonth.toLocaleDateString("pt-BR", { month: "long", year: "numeric" }),
      cells,
    };
  }, [calMonth]);

  const todayKey = useMemo(() => {
    return `${todayDate.getFullYear()}-${String(todayDate.getMonth() + 1).padStart(
      2,
      "0"
    )}-${String(todayDate.getDate()).padStart(2, "0")}`;
  }, [todayDate]);

  const selectedDayLabel = useMemo(() => {
    const [, m, d] = selectedDayKey.split("-");
    return `${d}/${m}`;
  }, [selectedDayKey]);

  const selectedDayEvents = metrics.sessionsByDate[selectedDayKey] || [];

  const handleSelectNps = (score: number) => {
    setNpsScore(score);
    try {
      localStorage.setItem("prospect_on_nps_score", String(score));
    } catch {}
  };

  return (
    <div className="w-full max-w-[1680px] mx-auto px-4 sm:px-6 lg:px-7 py-5 space-y-6">
      {/* 1. Nossas Ferramentas (Grade Desktop 2x2 compacta) */}
      <section className="space-y-3">
        <div className="flex items-center justify-between">
          <h1 className="text-base font-semibold text-ink tracking-tight">Nossas Ferramentas</h1>
          <Link href="/planos" className="text-xs font-medium text-brand-ink hover:underline">
            Ver planos a partir de R$ 147/mês
          </Link>
        </div>

        <div className="grid grid-cols-1 xl:grid-cols-2 gap-4">
          {TOOL_GROUPS.map((group) => (
            <div
              key={group.title}
              className={`rounded-2xl border p-4 space-y-3 ${
                group.highlight
                  ? "border-brand/25 bg-brand/[0.04]"
                  : "border-hairline bg-elevated"
              }`}
            >
              <div className="flex items-center justify-between">
                <p className="text-xs font-semibold text-ink">{group.title}</p>
                {group.highlight && (
                  <span className="inline-flex items-center gap-1 text-[10px] font-semibold text-brand-ink">
                    <Sparkles size={11} />
                    IA Integrada
                  </span>
                )}
              </div>
              <div className="grid grid-cols-2 sm:grid-cols-3 gap-2.5">
                {group.items.map((item) => {
                  const Icon = item.Icon;
                  return (
                    <Link
                      key={item.label}
                      href={item.href}
                      className="rounded-xl border border-hairline bg-surface hover:border-brand/45 hover:shadow-sm p-3 flex flex-col items-center text-center gap-2 transition-all relative"
                    >
                      {item.badge && (
                        <span
                          className={`absolute top-1.5 right-1.5 px-1.5 py-0.5 rounded text-[9px] font-semibold inline-flex items-center gap-0.5 ${
                            item.badge === "Ativo"
                              ? "bg-brand/15 text-brand-ink"
                              : "bg-amber-500/15 text-amber-700 dark:text-amber-300"
                          }`}
                        >
                          {item.badge !== "Ativo" && <Lock size={8} />}
                          {item.badge}
                        </span>
                      )}
                      <Icon size={30} />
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

      {/* 2. Dashboard Operacional + Banner Carrossel (50/50) */}
      <section className="space-y-3">
        <h2 className="text-sm font-semibold text-ink">Dashboard Operacional</h2>
        <div className="grid grid-cols-1 lg:grid-cols-12 gap-4 items-stretch">
          <div className="lg:col-span-6 grid grid-cols-2 gap-3.5">
            <Link
              href="/planos"
              className="rounded-xl border border-hairline bg-elevated p-4 flex flex-col justify-between hover:border-brand/40 transition-colors"
            >
              <span className="text-2xl font-bold text-ink tabular-nums">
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
              <span className="text-2xl font-bold text-ink tabular-nums">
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
              <span className="text-2xl font-bold text-ink tabular-nums">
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
              <span className="text-2xl font-bold text-ink tabular-nums">
                {savedItems.length || evo?.metrics?.saved_opportunities || 0}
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

      {/* 4. Radar de Oportunidades + Mapa Animado do Brasil (5 + 7 cols) */}
      <section className="space-y-3">
        <div className="flex items-center justify-between">
          <h2 className="text-sm font-semibold text-ink">Radar de Oportunidades</h2>
          <Link
            href="/captacao-oportunidades?tab=search"
            className="text-xs font-medium text-brand-ink hover:underline inline-flex items-center gap-1"
          >
            Explorar PNCP completo <ArrowRight size={12} />
          </Link>
        </div>

        <div className="grid grid-cols-1 lg:grid-cols-12 gap-4 items-stretch">
          {/* 4 KPIs reais à esquerda */}
          <div className="lg:col-span-5 grid grid-cols-2 gap-3.5">
            <Link
              href="/captacao-oportunidades?tab=saved"
              className="rounded-2xl border border-hairline bg-elevated p-5 flex flex-col justify-between hover:border-brand/40 transition-colors"
            >
              <span className="text-xs font-medium text-ink-muted">
                Oportunidades salvas
              </span>
              <div className="pt-4">
                <p className="text-3xl font-bold text-ink tabular-nums">
                  {savedItems.length}
                </p>
                <span className="text-xs font-medium text-brand-ink mt-1 inline-block">
                  Visualizar →
                </span>
              </div>
            </Link>

            <Link
              href="/captacao-oportunidades?tab=saved"
              className="rounded-2xl border border-hairline bg-elevated p-5 flex flex-col justify-between hover:border-brand/40 transition-colors"
            >
              <span className="text-xs font-medium text-ink-muted">
                Com Dossiê A4 gerado
              </span>
              <div className="pt-4">
                <p className="text-3xl font-bold text-ink tabular-nums">
                  {metrics.dossierCount}
                </p>
                <span className="text-xs font-medium text-brand-ink mt-1 inline-block">
                  Abrir dossiês →
                </span>
              </div>
            </Link>

            <Link
              href="/captacao-oportunidades?tab=saved"
              className="rounded-2xl border border-hairline bg-elevated p-5 flex flex-col justify-between hover:border-brand/40 transition-colors"
            >
              <span className="text-xs font-medium text-ink-muted">
                Orç. Sigiloso (Ref. Atlas)
              </span>
              <div className="pt-4">
                <p className="text-3xl font-bold text-ink tabular-nums">
                  {metrics.sigilosoCount}
                </p>
                <span className="text-xs font-medium text-brand-ink mt-1 inline-block">
                  Ver referência →
                </span>
              </div>
            </Link>

            <Link
              href="/captacao-oportunidades?tab=saved"
              className="rounded-2xl border border-hairline bg-elevated p-5 flex flex-col justify-between hover:border-brand/40 transition-colors"
            >
              <span className="text-xs font-medium text-ink-muted">
                Sessões nos próx. 7 dias
              </span>
              <div className="pt-4">
                <p className="text-3xl font-bold text-ink tabular-nums">
                  {metrics.next7DaysCount}
                </p>
                <span className="text-xs font-medium text-brand-ink mt-1 inline-block">
                  Ver agenda →
                </span>
              </div>
            </Link>
          </div>

          {/* Licitações por Estado + Mapa SVG Animado do Brasil */}
          <div className="lg:col-span-7 rounded-2xl border border-hairline bg-elevated p-5 grid grid-cols-1 md:grid-cols-12 gap-4 items-center">
            <div className="md:col-span-5 flex flex-col justify-between h-full space-y-3">
              <div>
                <div className="flex items-center gap-2 text-sm font-semibold text-ink">
                  <MapPin size={15} className="text-brand-ink" />
                  <span>Licitações por estado</span>
                </div>
                <p className="text-[11px] text-ink-muted mt-0.5">
                  Clique no estado para filtrar o PNCP ao vivo.
                </p>
              </div>

              <div className="divide-y divide-hairline text-xs">
                {metrics.topUfs.map((st) => {
                  const isActive = hoveredUf === st.uf;
                  return (
                    <Link
                      key={st.uf}
                      href={`/captacao-oportunidades?tab=search&uf=${st.uf}`}
                      onMouseEnter={() => setHoveredUf(st.uf)}
                      onMouseLeave={() => setHoveredUf(null)}
                      className={`py-2 flex items-center justify-between transition-colors ${
                        isActive ? "text-brand-ink font-semibold" : "text-ink hover:text-brand-ink"
                      }`}
                    >
                      <span className="truncate pr-2">{st.label}</span>
                      <span className="tabular-nums font-semibold text-ink-secondary">
                        {st.count > 0 ? st.count : st.uf}
                      </span>
                    </Link>
                  );
                })}
              </div>

              <Link
                href="/captacao-oportunidades?tab=search"
                className="text-xs font-medium text-brand-ink hover:underline inline-flex items-center gap-1 pt-1"
              >
                Ver todos os 27 estados <ChevronRight size={13} />
              </Link>
            </div>

            <div className="md:col-span-7 min-h-[260px] flex items-center justify-center">
              <BrazilRadarMap
                countsByUf={metrics.countsByUf}
                activeHighlightUf={hoveredUf}
                onHoverUf={setHoveredUf}
              />
            </div>
          </div>
        </div>
      </section>

      {/* 5. Licitações Gerenciadas: 3 Mini-KPIs + Donut Chart + Calendário & Agenda (2 + 4 + 6 cols) */}
      <section className="space-y-3">
        <h2 className="text-sm font-semibold text-ink">Licitações Gerenciadas</h2>

        <div className="grid grid-cols-1 lg:grid-cols-12 gap-4 items-stretch">
          {/* Coluna 1: 3 mini-cards empilhados */}
          <div className="lg:col-span-2 grid grid-cols-3 lg:grid-cols-1 gap-3">
            <Link
              href="/captacao-oportunidades?tab=saved"
              className="rounded-2xl border border-hairline bg-elevated p-4 flex flex-col justify-between hover:border-brand/40 transition-colors"
            >
              <div className="flex items-center justify-between">
                <span className="text-2xl font-bold text-ink tabular-nums">
                  {metrics.todaySessionsCount}
                </span>
                <Clock size={16} className="text-brand-ink" />
              </div>
              <div className="pt-2">
                <p className="text-[11px] text-ink-muted leading-tight">Sessões Hoje</p>
                <span className="text-[11px] font-medium text-brand-ink">Visualizar</span>
              </div>
            </Link>

            <Link
              href="/captacao-oportunidades?tab=saved"
              className="rounded-2xl border border-hairline bg-elevated p-4 flex flex-col justify-between hover:border-brand/40 transition-colors"
            >
              <div className="flex items-center justify-between">
                <span className="text-2xl font-bold text-ink tabular-nums">
                  {metrics.dossierCount}
                </span>
                <FileCheck2 size={16} className="text-emerald-500" />
              </div>
              <div className="pt-2">
                <p className="text-[11px] text-ink-muted leading-tight">Dossiês Prontos</p>
                <span className="text-[11px] font-medium text-brand-ink">Abrir</span>
              </div>
            </Link>

            <Link
              href="/captacao-oportunidades?tab=vault"
              className="rounded-2xl border border-hairline bg-elevated p-4 flex flex-col justify-between hover:border-brand/40 transition-colors"
            >
              <div className="flex items-center justify-between">
                <span className="text-2xl font-bold text-ink tabular-nums">
                  {metrics.expiringDocsCount}
                </span>
                <ShieldAlert
                  size={16}
                  className={metrics.expiringDocsCount > 0 ? "text-amber-500" : "text-ink-muted"}
                />
              </div>
              <div className="pt-2">
                <p className="text-[11px] text-ink-muted leading-tight">Certidões Vencendo</p>
                <span className="text-[11px] font-medium text-brand-ink">Cofre Laura</span>
              </div>
            </Link>
          </div>

          {/* Coluna 2: Gráfico Donut "Suas Licitações" */}
          <div className="lg:col-span-4 rounded-2xl border border-hairline bg-elevated p-5 flex flex-col justify-between">
            <div className="flex items-center justify-between mb-3">
              <span className="text-sm font-semibold text-ink">Suas licitações</span>
              <Link
                href="/captacao-oportunidades?tab=saved"
                className="text-xs font-medium text-brand-ink hover:underline"
              >
                Ver Kanban
              </Link>
            </div>
            <div className="flex-1 flex items-center justify-center">
              <KanbanDonutChart
                segments={metrics.donutSegments}
                totalLabel="No funil"
              />
            </div>
          </div>

          {/* Coluna 3: Calendário Interativo + Agenda do Dia lado a lado */}
          <div className="lg:col-span-6 rounded-2xl border border-hairline bg-elevated p-5 grid grid-cols-1 md:grid-cols-12 gap-5">
            {/* Calendário */}
            <div className="md:col-span-7 flex flex-col justify-between">
              <div className="flex items-center justify-between mb-3">
                <button
                  type="button"
                  onClick={() =>
                    setCalMonth((prev) => new Date(prev.getFullYear(), prev.getMonth() - 1, 1))
                  }
                  className="p-1.5 rounded-lg hover:bg-surface text-ink-muted hover:text-ink transition-colors"
                  aria-label="Mês anterior"
                >
                  <ChevronLeft size={15} />
                </button>
                <span className="text-xs font-semibold text-ink capitalize">
                  {calendarGrid.label}
                </span>
                <button
                  type="button"
                  onClick={() =>
                    setCalMonth((prev) => new Date(prev.getFullYear(), prev.getMonth() + 1, 1))
                  }
                  className="p-1.5 rounded-lg hover:bg-surface text-ink-muted hover:text-ink transition-colors"
                  aria-label="Próximo mês"
                >
                  <ChevronRight size={15} />
                </button>
              </div>

              <div className="grid grid-cols-7 gap-1 text-center text-[10px] font-semibold text-ink-muted mb-1.5">
                {["SEG", "TER", "QUA", "QUI", "SEX", "SÁB", "DOM"].map((d) => (
                  <span key={d} className="py-1">
                    {d}
                  </span>
                ))}
              </div>

              <div className="grid grid-cols-7 gap-1 text-center text-xs">
                {calendarGrid.cells.map((cell) => {
                  const hasEvents = (metrics.sessionsByDate[cell.key]?.length || 0) > 0;
                  const isToday = cell.key === todayKey;
                  const isSelected = cell.key === selectedDayKey;
                  return (
                    <button
                      key={cell.key}
                      type="button"
                      onClick={() => setSelectedDayKey(cell.key)}
                      className={`relative h-9 rounded-lg font-medium flex flex-col items-center justify-center transition-colors ${
                        isSelected
                          ? "bg-brand text-white shadow-sm"
                          : isToday
                          ? "bg-surface border border-brand/50 text-brand-ink font-semibold"
                          : cell.inMonth
                          ? "text-ink hover:bg-surface"
                          : "text-ink-muted/40 hover:bg-surface/50"
                      }`}
                    >
                      <span className="leading-none">{cell.day}</span>
                      {hasEvents && (
                        <span
                          className={`w-1.5 h-1.5 rounded-full mt-1 ${
                            isSelected ? "bg-white" : "bg-brand"
                          }`}
                        />
                      )}
                    </button>
                  );
                })}
              </div>

              <div className="flex items-center gap-4 pt-3 mt-2 border-t border-hairline text-[10px] text-ink-muted">
                <span className="inline-flex items-center gap-1.5">
                  <span className="w-2 h-2 rounded-full bg-brand" />
                  Sessão / Licitação
                </span>
                <span className="inline-flex items-center gap-1.5">
                  <span className="w-2 h-2 rounded-full border border-brand" />
                  Hoje
                </span>
              </div>
            </div>

            {/* Agenda do Dia */}
            <div className="md:col-span-5 md:border-l md:border-hairline md:pl-4 flex flex-col">
              <div className="flex items-center justify-between mb-3">
                <span className="text-xs font-semibold text-ink inline-flex items-center gap-1.5">
                  <Calendar size={13} className="text-brand-ink" />
                  Agenda do dia {selectedDayLabel}
                </span>
              </div>

              {selectedDayEvents.length === 0 ? (
                <div className="flex-1 flex flex-col items-center justify-center text-center py-6 px-2">
                  <p className="text-xs text-ink-muted">
                    Nenhuma sessão salva para esta data.
                  </p>
                  <Link
                    href="/captacao-oportunidades?tab=search"
                    className="mt-2 text-[11px] font-medium text-brand-ink hover:underline"
                  >
                    Captar no PNCP →
                  </Link>
                </div>
              ) : (
                <div className="space-y-2 overflow-y-auto max-h-[220px] pr-1">
                  {selectedDayEvents.map(({ item, time }, idx) => (
                    <Link
                      key={`${item.pncp_id || idx}`}
                      href="/captacao-oportunidades?tab=saved"
                      className="block rounded-xl border border-hairline bg-surface hover:border-brand/40 p-2.5 transition-colors"
                    >
                      <div className="flex items-center justify-between gap-2 text-[10px] text-ink-muted">
                        <span className="font-semibold text-brand-ink">
                          {time || "Horário no edital"}
                        </span>
                        <span className="font-mono">{item.uf || "BR"}</span>
                      </div>
                      <p className="text-xs font-semibold text-ink line-clamp-1 mt-0.5">
                        {item.orgao || "Órgão público"}
                      </p>
                      <p className="text-[11px] text-ink-secondary line-clamp-2 mt-0.5 leading-snug">
                        {item.objeto || "Sem descrição"}
                      </p>
                    </Link>
                  ))}
                </div>
              )}
            </div>
          </div>
        </div>
      </section>

      {/* 6. Rodapé NPS discreto */}
      <section className="rounded-2xl border border-hairline bg-elevated/70 px-5 py-4 flex flex-col sm:flex-row items-center justify-between gap-3">
        <div className="text-center sm:text-left">
          <p className="text-xs font-semibold text-ink">
            Qual a probabilidade de você indicar o Prospect-On para outro licitante?
          </p>
          <p className="text-[11px] text-ink-muted">
            {npsScore !== null
              ? `Obrigado pelo feedback! Nota registrada: ${npsScore}/10.`
              : "Sua avaliação ajuda nossa equipe a evoluir o painel e os agentes."}
          </p>
        </div>

        <div className="flex items-center gap-1 flex-wrap justify-center">
          <span className="text-[10px] text-ink-muted mr-1 hidden md:inline">
            Pouco provável
          </span>
          {Array.from({ length: 11 }, (_, n) => (
            <button
              key={n}
              type="button"
              onClick={() => handleSelectNps(n)}
              className={`w-7 h-7 rounded-full text-[11px] font-semibold border transition-colors ${
                npsScore === n
                  ? "bg-brand text-white border-brand"
                  : "bg-surface text-ink-secondary border-hairline hover:border-brand/50 hover:text-ink"
              }`}
            >
              {n}
            </button>
          ))}
          <span className="text-[10px] text-ink-muted ml-1 hidden md:inline">
            Muito provável
          </span>
        </div>
      </section>
    </div>
  );
}
