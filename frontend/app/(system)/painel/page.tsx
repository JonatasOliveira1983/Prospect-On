"use client";

import React, { useEffect, useMemo, useState } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import {
  ArrowRight,
  ArrowUpRight,
  Building2,
  Calendar,
  CheckCircle2,
  ChevronLeft,
  ChevronRight,
  Clock,
  FileCheck2,
  History,
  MapPin,
  Mic,
  ShieldAlert,
  ShieldCheck,
  Sparkles,
  TrendingUp,
} from "lucide-react";
import {
  IconCofreLaura,
  IconDrLi,
  IconMercado,
  IconRadarPncp,
} from "../../../components/ProspectIcons";
import {
  PainelPromoCarousel,
  ReformaMcpSpotlightBanner,
} from "../../../components/DashboardBanners";
import MonitoredEcosystemBanner from "../../../components/MonitoredEcosystemBanner";
import ToolsBrandCarousel from "../../../components/ToolsBrandCarousel";
import BrazilRadarMap, {
  BrazilRegionFilter,
} from "../../../components/BrazilRadarMap";
import KanbanDonutChart, {
  DonutSegment,
} from "../../../components/KanbanDonutChart";
import { api } from "../../../lib/api";
import { swrGet, swrSet } from "../../../lib/swrCache";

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

const REGION_OPTIONS: Array<{ id: BrazilRegionFilter; label: string }> = [
  { id: "ALL", label: "Brasil" },
  { id: "SE", label: "Sudeste" },
  { id: "S", label: "Sul" },
  { id: "NE", label: "Nordeste" },
  { id: "NO_CO", label: "Norte / CO" },
];

const ORACLE_SUGGESTIONS = [
  "Marketing digital em SP",
  "Reformas e engenharia",
  "TI e licenças de software",
];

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

interface UserCompany {
  id?: string;
  company_name?: string;
  trade_name?: string;
  cnpj?: string;
  logo_data_url?: string;
  is_default?: boolean | number;
}

function parseSessionDate(
  raw?: string
): { year: number; month: number; day: number; time: string; ts: number } | null {
  if (!raw || typeof raw !== "string") return null;
  const br = raw.match(/(\d{2})\/(\d{2})\/(\d{4})(?:.*?(\d{2}:\d{2}))?/);
  if (br) {
    const day = parseInt(br[1], 10);
    const month = parseInt(br[2], 10) - 1;
    const year = parseInt(br[3], 10);
    return {
      day,
      month,
      year,
      time: br[4] || "",
      ts: new Date(year, month, day).getTime(),
    };
  }
  const iso = raw.match(/(\d{4})-(\d{2})-(\d{2})(?:[T ](\d{2}:\d{2}))?/);
  if (iso) {
    const year = parseInt(iso[1], 10);
    const month = parseInt(iso[2], 10) - 1;
    const day = parseInt(iso[3], 10);
    return {
      year,
      month,
      day,
      time: iso[4] || "",
      ts: new Date(year, month, day).getTime(),
    };
  }
  return null;
}

function normalizeStage(item: SavedOpp): string {
  const raw = (item.pipeline_stage || "PLANILHA").toUpperCase();
  const hasDossier = Boolean(
    item.dossier === true ||
      (item.dossier &&
        (typeof item.dossier === "string"
          ? item.dossier.trim().length > 2
          : typeof item.dossier === "object" &&
            Object.keys(item.dossier as Record<string, unknown>).length > 0))
  );
  if (hasDossier && (raw === "PLANILHA" || raw === "ANALISANDO")) {
    return "DOSSIE_GERADO";
  }
  return raw;
}

function formatBRLCompact(value: number): string {
  if (!value || value <= 0) return "R$ 0";
  if (value >= 1_000_000) {
    return `R$ ${(value / 1_000_000).toLocaleString("pt-BR", {
      minimumFractionDigits: 1,
      maximumFractionDigits: 2,
    })}M`;
  }
  if (value >= 1_000) {
    return `R$ ${(value / 1_000).toLocaleString("pt-BR", {
      minimumFractionDigits: 0,
      maximumFractionDigits: 1,
    })}k`;
  }
  return value.toLocaleString("pt-BR", {
    style: "currency",
    currency: "BRL",
    maximumFractionDigits: 0,
  });
}

export default function PainelDesktopPage() {
  const router = useRouter();
  const [evo, setEvo] = useState<any>(null);
  const [savedItems, setSavedItems] = useState<SavedOpp[]>([]);
  const [docs, setDocs] = useState<VaultDoc[]>([]);
  const [companies, setCompanies] = useState<UserCompany[]>([]);
  const [userName, setUserName] = useState<string>("");

  const [oraclePrompt, setOraclePrompt] = useState("");
  const [regionFilter, setRegionFilter] = useState<BrazilRegionFilter>("ALL");
  const [mapMode, setMapMode] = useState<"nacional" | "funil">("nacional");
  const [nationalHeatmap, setNationalHeatmap] = useState<{
    total_open_brazil: number;
    counts_by_uf: Record<string, number>;
  } | null>(null);
  const [hoveredUf, setHoveredUf] = useState<string | null>(null);
  const [rightCardTab, setRightCardTab] = useState<"evolucao" | "novidades">("evolucao");

  const todayDate = useMemo(() => new Date(), []);
  const [calMonth, setCalMonth] = useState<Date>(
    () => new Date(todayDate.getFullYear(), todayDate.getMonth(), 1)
  );
  const [selectedDayKey, setSelectedDayKey] = useState<string | null>(null);

  useEffect(() => {
    try {
      const raw = localStorage.getItem("prospect_user");
      if (raw) {
        const u = JSON.parse(raw);
        if (u?.name) setUserName(String(u.name).split(" ")[0]);
      }
    } catch {}

    // 1. Hidratação instantânea em 0ms via localStorage SWR cache
    const cached = swrGet<{
      evo: any;
      savedItems: SavedOpp[];
      docs: VaultDoc[];
      companies: UserCompany[];
    }>("painel_bundle", 900_000);
    if (cached) {
      if (cached.evo) setEvo(cached.evo);
      if (cached.savedItems) setSavedItems(cached.savedItems);
      if (cached.docs) setDocs(cached.docs);
      if (cached.companies) setCompanies(cached.companies);
    }

    const cachedHeatmap = swrGet<{
      total_open_brazil: number;
      counts_by_uf: Record<string, number>;
    }>("pncp_national_heatmap", 1800_000);
    if (cachedHeatmap) setNationalHeatmap(cachedHeatmap);

    // 2. Heatmap Nacional Ao Vivo (~200ms)
    api
      .biddingNationalHeatmap()
      .then((r) => (r.ok ? r.json() : null))
      .then((hm) => {
        if (hm && hm.counts_by_uf) {
          setNationalHeatmap(hm);
          swrSet("pncp_national_heatmap", hm);
        }
      })
      .catch(() => {});

    // 3. ÚNICA chamada ultraleve em batch (/api/user/painel-summary ~250ms) para KPIs, Donut, Agenda e Empresa
    api
      .getPainelSummary()
      .then((r) => (r.ok ? r.json() : null))
      .then((sum) => {
        if (!sum) return;
        const nextSaved = Array.isArray(sum.saved_items) ? sum.saved_items : [];
        const nextDocs = Array.isArray(sum.documents) ? sum.documents : [];
        const nextCompanies = Array.isArray(sum.companies) ? sum.companies : [];
        const quickEvo = {
          ...(cached?.evo || {}),
          days_remaining: sum.days_remaining ?? cached?.evo?.days_remaining ?? 0,
          metrics: {
            ...(cached?.evo?.metrics || {}),
            searches_count: sum.searches_count ?? 0,
            companies_count: nextCompanies.length,
            saved_opportunities: nextSaved.length,
          },
        };
        setSavedItems(nextSaved);
        setDocs(nextDocs);
        setCompanies(nextCompanies);
        setEvo(quickEvo);
        swrSet("painel_bundle", {
          evo: quickEvo,
          savedItems: nextSaved,
          docs: nextDocs,
          companies: nextCompanies,
        });
      })
      .catch(() => {});

    // 4. Evolução retroativa carregada em background sem nunca bloquear os KPIs
    api
      .getTrialEvolution()
      .then((r) => (r.ok ? r.json() : null))
      .then((evoFull) => {
        if (evoFull) {
          setEvo(evoFull);
          const cur = swrGet<any>("painel_bundle", 900_000) || {};
          swrSet("painel_bundle", { ...cur, evo: evoFull });
        }
      })
      .catch(() => {});
  }, []);

  const activeCompany = useMemo(() => {
    return companies.find((c) => Boolean(c.is_default)) || null;
  }, [companies]);

  const metrics = useMemo(() => {
    const countsByUf: Record<string, number> = {};
    let dossierCount = 0;
    let sigilosoCount = 0;
    let totalPipelineValue = 0;
    let next7DaysCount = 0;

    const sessionsByDate: Record<string, Array<{ item: SavedOpp; time: string; key: string }>> = {};
    const upcomingSessions: Array<{
      item: SavedOpp;
      time: string;
      dateLabel: string;
      ts: number;
    }> = [];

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

      const val = Number(item.estimated_value || 0);
      if (val > 0) {
        totalPipelineValue += val;
      } else if (item.orcamento_sigiloso || item.estimated_value === 0) {
        sigilosoCount += 1;
      }

      const parsed = parseSessionDate(item.session_date);
      if (parsed) {
        const key = `${parsed.year}-${String(parsed.month + 1).padStart(2, "0")}-${String(
          parsed.day
        ).padStart(2, "0")}`;
        if (!sessionsByDate[key]) sessionsByDate[key] = [];
        sessionsByDate[key].push({ item, time: parsed.time, key });

        if (parsed.ts >= startOfToday && parsed.ts <= endOf7Days) {
          next7DaysCount += 1;
        }
        if (parsed.ts >= startOfToday) {
          upcomingSessions.push({
            item,
            time: parsed.time,
            dateLabel: `${String(parsed.day).padStart(2, "0")}/${String(
              parsed.month + 1
            ).padStart(2, "0")}`,
            ts: parsed.ts,
          });
        }
      }
    }

    upcomingSessions.sort((a, b) => a.ts - b.ts);

    const expiringDocsCount = docs.filter((d) => {
      const st = (d.validity_status || "").toUpperCase();
      return st === "VENCE_EM_BREVE" || st === "VENCIDO";
    }).length;

    const validDocsCount = Math.max(0, docs.length - expiringDocsCount);

    const topUfs = Object.entries(countsByUf)
      .sort((a, b) => b[1] - a[1])
      .slice(0, 6)
      .map(([uf, count]) => ({ uf, label: UF_NAMES[uf] || uf, count }));

    const donutSegments: DonutSegment[] = [
      { key: "analisando", label: "Analisando", value: stageBuckets.analisando, color: "#3B82F6" },
      { key: "dossie", label: "Dossiê A4", value: stageBuckets.dossie, color: "#E04400" },
      { key: "disputa", label: "Em Disputa", value: stageBuckets.disputa, color: "#F59E0B" },
      { key: "ganhas", label: "Ganhas", value: stageBuckets.ganhas, color: "#10B981" },
    ];

    const readinessPct =
      savedItems.length > 0 ? Math.round((dossierCount / savedItems.length) * 100) : 0;

    return {
      countsByUf,
      topUfs,
      dossierCount,
      sigilosoCount,
      totalPipelineValue,
      next7DaysCount,
      expiringDocsCount,
      validDocsCount,
      sessionsByDate,
      upcomingSessions,
      donutSegments,
      readinessPct,
    };
  }, [savedItems, docs, todayDate]);

  const calendarGrid = useMemo(() => {
    const year = calMonth.getFullYear();
    const month = calMonth.getMonth();
    const firstDayOfWeek = new Date(year, month, 1).getDay();
    const mondayOffset = (firstDayOfWeek + 6) % 7;
    const daysInMonth = new Date(year, month + 1, 0).getDate();
    const prevMonthDays = new Date(year, month, 0).getDate();

    const cells: Array<{ day: number; inMonth: boolean; key: string }> = [];
    for (let i = mondayOffset - 1; i >= 0; i--) {
      const d = prevMonthDays - i;
      const prevDate = new Date(year, month - 1, d);
      cells.push({
        day: d,
        inMonth: false,
        key: `${prevDate.getFullYear()}-${String(prevDate.getMonth() + 1).padStart(
          2,
          "0"
        )}-${String(d).padStart(2, "0")}`,
      });
    }
    for (let d = 1; d <= daysInMonth; d++) {
      cells.push({
        day: d,
        inMonth: true,
        key: `${year}-${String(month + 1).padStart(2, "0")}-${String(d).padStart(2, "0")}`,
      });
    }
    while (cells.length < 35) {
      const d = cells.length - (mondayOffset + daysInMonth) + 1;
      const nextDate = new Date(year, month + 1, d);
      cells.push({
        day: d,
        inMonth: false,
        key: `${nextDate.getFullYear()}-${String(nextDate.getMonth() + 1).padStart(
          2,
          "0"
        )}-${String(d).padStart(2, "0")}`,
      });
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

  const handleOracleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    const q = oraclePrompt.trim();
    router.push(
      q
        ? `/captacao-oportunidades?tab=search&q=${encodeURIComponent(q)}`
        : "/captacao-oportunidades?tab=search"
    );
  };

  const selectedDayEvents = selectedDayKey ? metrics.sessionsByDate[selectedDayKey] || [] : [];
  const selectedDayLabel = selectedDayKey
    ? `${selectedDayKey.split("-")[2]}/${selectedDayKey.split("-")[1]}`
    : "";

  const nextSession = metrics.upcomingSessions[0] || null;

  return (
    <div className="w-full max-w-[1680px] mx-auto px-4 sm:px-6 lg:px-7 py-5 space-y-5">
      {/* 1. HERO DE COMANDO AUTORAL: Identidade + Empresa Ativa + Oráculo PNCP */}
      <section className="grid grid-cols-1 xl:grid-cols-12 gap-4 items-stretch">
        {/* Esquerda: Saudação + Empresa Participante Ativa */}
        <div className="xl:col-span-5 rounded-2xl border border-hairline bg-elevated p-5 flex flex-col justify-between gap-4">
          <div className="flex items-start justify-between gap-3">
            <div>
              <div className="inline-flex items-center gap-1.5 text-[11px] font-semibold text-brand-ink">
                <span className="w-1.5 h-1.5 rounded-full bg-brand animate-pulse" />
                Centro de Comando Prospect-On
              </div>
              <h1 className="text-lg font-semibold text-ink tracking-tight mt-0.5">
                {userName ? `Olá, ${userName}` : "Visão Executiva"}
              </h1>
              <p className="text-xs text-ink-muted mt-0.5">
                Monitoramento nacional em 16+ fontes, auditoria de habilitação e prazos em tempo real.
              </p>
            </div>
            <Link
              href="/planos"
              className="shrink-0 px-2.5 py-1 rounded-full border border-hairline bg-surface text-[11px] font-medium text-ink-secondary hover:border-brand/40 hover:text-brand-ink transition-colors tabular-nums"
            >
              Trial: {evo?.days_remaining ?? 0}d
            </Link>
          </div>

          {/* Faixa da Empresa Participante Fixada */}
          <div className="rounded-xl border border-hairline bg-surface p-3 flex items-center justify-between gap-3">
            {activeCompany ? (
              <>
                <div className="flex items-center gap-3 min-w-0">
                  {activeCompany.logo_data_url ? (
                    <img
                      src={activeCompany.logo_data_url}
                      alt={activeCompany.trade_name || activeCompany.company_name || "Empresa"}
                      className="w-10 h-10 rounded-lg object-contain bg-white border border-hairline p-1 shrink-0"
                    />
                  ) : (
                    <div className="w-10 h-10 rounded-lg bg-brand/10 text-brand-ink flex items-center justify-center shrink-0">
                      <Building2 size={18} />
                    </div>
                  )}
                  <div className="min-w-0">
                    <div className="flex items-center gap-1.5">
                      <span className="text-xs font-bold text-ink truncate">
                        {activeCompany.trade_name || activeCompany.company_name}
                      </span>
                      <span className="px-1.5 py-0.5 rounded bg-emerald-500/12 text-emerald-600 dark:text-emerald-400 text-[9px] font-semibold">
                        Vinculada
                      </span>
                    </div>
                    <p className="text-[11px] text-ink-muted font-mono truncate">
                      {activeCompany.cnpj || "CNPJ cadastrado no Cofre Laura"}
                    </p>
                  </div>
                </div>
                <Link
                  href="/captacao-oportunidades?tab=vault"
                  className="shrink-0 text-xs font-medium text-brand-ink hover:underline"
                >
                  Trocar
                </Link>
              </>
            ) : (
              <>
                <div className="flex items-center gap-2.5 min-w-0">
                  <div className="w-9 h-9 rounded-lg bg-brand/10 text-brand-ink flex items-center justify-center shrink-0">
                    <Building2 size={16} />
                  </div>
                  <div className="min-w-0">
                    <p className="text-xs font-semibold text-ink">
                      Nenhuma empresa vinculada aos dossiês
                    </p>
                    <p className="text-[11px] text-ink-muted truncate">
                      Fixe sua empresa para ativar a auditoria automática da Laura.
                    </p>
                  </div>
                </div>
                <Link
                  href="/captacao-oportunidades?tab=vault"
                  className="shrink-0 px-3 py-1.5 rounded-lg bg-brand hover:bg-brand-hover text-white text-xs font-medium transition-colors"
                >
                  Vincular
                </Link>
              </>
            )}
          </div>
        </div>

        {/* Direita: Banner Cinematográfico do Oráculo Vivo (Estilo Jarvis — centraliza 100% das buscas na Captação Nacional) */}
        <div className="xl:col-span-7 rounded-2xl border border-white/10 bg-[#070B14] text-white p-5 sm:p-6 flex flex-col justify-between gap-4 relative overflow-hidden shadow-lg">
          <img
            src="/banners/banner-oraculo-jarvis.webp"
            alt="Oráculo · Inteligência Neural Prospect-On"
            decoding="async"
            className="absolute inset-0 w-full h-full object-cover object-right opacity-90 pointer-events-none"
          />
          <div className="absolute inset-0 bg-gradient-to-r from-[#070B14]/95 via-[#070B14]/80 to-[#070B14]/20 pointer-events-none" />

          <div className="relative z-10 flex items-center justify-between gap-3">
            <span className="inline-flex items-center gap-1.5 px-2.5 py-0.5 rounded-full bg-[#E04400]/20 border border-[#E04400]/45 text-[10px] font-bold tracking-widest text-amber-300 uppercase">
              <span className="w-1.5 h-1.5 rounded-full bg-emerald-400 animate-pulse" />
              Oráculo · Voz &amp; Chat Ao Vivo
            </span>
            <Link
              href="/dr-li"
              className="hidden sm:inline-flex items-center gap-1.5 px-2.5 py-1 rounded-lg border border-white/15 bg-white/10 hover:bg-white/15 text-[11px] font-medium text-white transition-colors"
            >
              <Sparkles size={12} className="text-amber-300" />
              Dr. Li Jurídico
            </Link>
          </div>

          <div className="relative z-10 max-w-md space-y-1.5">
            <h2 className="text-lg sm:text-xl font-bold tracking-tight leading-snug text-white">
              Fale ou digite. O Oráculo varre o Brasil por você.
            </h2>
            <p className="text-xs text-slate-300 leading-relaxed">
              <strong className="text-white tabular-nums">
                {nationalHeatmap?.total_open_brazil
                  ? `${nationalHeatmap.total_open_brazil.toLocaleString("pt-BR")} licitações abertas agora`
                  : "Mais de 36.000 licitações abertas agora"}
              </strong>{" "}
              em 16+ portais, bolsas e Diários Oficiais — do comando de voz à Planilha, Dossiê A4 e Kanban.
            </p>
          </div>

          <div className="relative z-10 flex flex-wrap items-center justify-between gap-3 pt-1">
            <div className="flex flex-wrap items-center gap-2">
              <Link
                href="/captacao-oportunidades?tab=search"
                className="h-10 px-4 rounded-xl bg-[#E04400] hover:bg-[#c83b00] text-white text-xs font-semibold inline-flex items-center gap-2 shadow-lg shadow-[#E04400]/25 transition-colors"
              >
                <Mic size={14} />
                <span>Conversar com o Oráculo</span>
                <ArrowRight size={13} />
              </Link>
              <div className="hidden md:flex items-center gap-1.5">
                {ORACLE_SUGGESTIONS.slice(0, 2).map((s) => (
                  <button
                    key={s}
                    type="button"
                    onClick={() =>
                      router.push(`/captacao-oportunidades?tab=search&q=${encodeURIComponent(s)}`)
                    }
                    className="px-2.5 py-1.5 rounded-lg border border-white/15 bg-white/10 hover:bg-white/15 text-[11px] text-slate-200 hover:text-white transition-colors cursor-pointer"
                  >
                    {s}
                  </button>
                ))}
              </div>
            </div>
            <Link
              href="/captacao-oportunidades?tab=saved"
              className="text-[11px] font-semibold text-amber-300 hover:underline inline-flex items-center gap-1"
            >
              Planilha &amp; Kanban <ArrowUpRight size={12} />
            </Link>
          </div>
        </div>
      </section>

      {/* 1.5 VITRINE INTERATIVA DAS 7 MARCAS & CICLO 360º */}
      <ToolsBrandCarousel variant="panel" />

      {/* 2. FAIXA ÚNICA DE 4 KPIs EXECUTIVOS (Financeiro + Operacional) */}
      <section className="grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-4 gap-3.5">
        {/* KPI 1: Volume Financeiro em Pipeline */}
        <Link
          href="/captacao-oportunidades?tab=saved"
          className="rounded-2xl border border-hairline bg-elevated hover:border-brand/40 p-4 flex flex-col justify-between transition-colors"
        >
          <div className="flex items-center justify-between text-xs text-ink-muted">
            <span>Volume em Pipeline</span>
            <TrendingUp size={15} className="text-brand-ink" />
          </div>
          <div className="pt-3">
            <p className="text-2xl font-bold text-ink tabular-nums tracking-tight">
              {formatBRLCompact(metrics.totalPipelineValue)}
            </p>
            <p className="text-[11px] text-ink-muted mt-1">
              {savedItems.length} salvas
              {metrics.sigilosoCount > 0
                ? ` · +${metrics.sigilosoCount} sigiloso(s) c/ Atlas`
                : ""}
            </p>
          </div>
        </Link>

        {/* KPI 2: Prontidão de Dossiês A4 */}
        <Link
          href="/captacao-oportunidades?tab=saved"
          className="rounded-2xl border border-hairline bg-elevated hover:border-brand/40 p-4 flex flex-col justify-between transition-colors"
        >
          <div className="flex items-center justify-between text-xs text-ink-muted">
            <span>Prontidão de Dossiês A4</span>
            <FileCheck2 size={15} className="text-brand-ink" />
          </div>
          <div className="pt-3">
            <div className="flex items-baseline justify-between">
              <p className="text-2xl font-bold text-ink tabular-nums">
                {metrics.dossierCount}
                <span className="text-sm font-normal text-ink-muted">
                  /{savedItems.length}
                </span>
              </p>
              <span className="text-xs font-semibold text-brand-ink tabular-nums">
                {metrics.readinessPct}%
              </span>
            </div>
            <div className="w-full h-1.5 rounded-full bg-surface overflow-hidden mt-2">
              <div
                className="h-full rounded-full bg-brand transition-all duration-500"
                style={{ width: `${metrics.readinessPct}%` }}
              />
            </div>
          </div>
        </Link>

        {/* KPI 3: Sessões Próximos 7 Dias */}
        <Link
          href="/captacao-oportunidades?tab=saved"
          className="rounded-2xl border border-hairline bg-elevated hover:border-brand/40 p-4 flex flex-col justify-between transition-colors"
        >
          <div className="flex items-center justify-between text-xs text-ink-muted">
            <span>Sessões (Próx. 7 dias)</span>
            <Clock size={15} className="text-brand-ink" />
          </div>
          <div className="pt-3">
            <p className="text-2xl font-bold text-ink tabular-nums">
              {metrics.next7DaysCount}
            </p>
            <p className="text-[11px] text-ink-muted mt-1 truncate">
              {nextSession
                ? `Próxima: ${nextSession.dateLabel}${
                    nextSession.time ? ` às ${nextSession.time}` : ""
                  } · ${nextSession.item.uf || "BR"}`
                : "Nenhuma sessão agendada"}
            </p>
          </div>
        </Link>

        {/* KPI 4: Saúde Documental (Cofre Laura) */}
        <Link
          href="/captacao-oportunidades?tab=vault"
          className="rounded-2xl border border-hairline bg-elevated hover:border-brand/40 p-4 flex flex-col justify-between transition-colors"
        >
          <div className="flex items-center justify-between text-xs text-ink-muted">
            <span>Saúde Documental (Laura)</span>
            {metrics.expiringDocsCount > 0 ? (
              <ShieldAlert size={15} className="text-amber-500" />
            ) : (
              <ShieldCheck size={15} className="text-emerald-500" />
            )}
          </div>
          <div className="pt-3">
            <p className="text-2xl font-bold text-ink tabular-nums">
              {metrics.expiringDocsCount > 0
                ? `${metrics.expiringDocsCount} alerta(s)`
                : `${metrics.validDocsCount} OK`}
            </p>
            <p className="text-[11px] text-ink-muted mt-1">
              {companies.length || evo?.metrics?.companies_count || 0} empresa(s) no Cofre ·{" "}
              {docs.length} certidão(ões)
            </p>
          </div>
        </Link>
      </section>

      {/* 3. DOBRA PRINCIPAL ASSIMÉTRICA: Mapa IBGE Protagonista (7 cols) + Agenda & Timeline (5 cols) */}
      <section className="grid grid-cols-1 lg:grid-cols-12 gap-4 items-stretch">
        {/* Esquerda (7 cols): Radar Geográfico Nacional */}
        <div className="lg:col-span-7 rounded-2xl border border-hairline bg-elevated p-5 flex flex-col justify-between gap-4">
          {/* Bloco Herói Editorial: Destaque limpo e imponente para a escala nacional ao vivo */}
          <div className="flex flex-wrap items-start justify-between gap-4 pb-3.5 border-b border-hairline">
            <div className="space-y-1">
              <div className="flex items-center gap-2 text-xs font-semibold text-ink-secondary">
                <MapPin size={14} className="text-brand-ink" />
                <span>Radar Nacional de Licitações</span>
                <span className="inline-flex items-center gap-1 px-2 py-0.5 rounded-full bg-emerald-500/12 text-emerald-600 dark:text-emerald-400 text-[10px] font-bold uppercase tracking-wider">
                  <span className="w-1.5 h-1.5 rounded-full bg-emerald-500 animate-pulse" />
                  Ao Vivo
                </span>
              </div>

              {mapMode === "nacional" ? (
                <div className="flex flex-wrap items-baseline gap-x-2.5 gap-y-0.5 pt-0.5">
                  <span className="text-3xl sm:text-[32px] font-extrabold text-ink tracking-tight tabular-nums leading-none">
                    {nationalHeatmap?.total_open_brazil
                      ? nationalHeatmap.total_open_brazil.toLocaleString("pt-BR")
                      : "—"}
                  </span>
                  <span className="text-xs font-medium text-ink-secondary">
                    editais recebendo propostas agora nos 27 estados · 16+ fontes monitoradas
                  </span>
                </div>
              ) : (
                <div className="flex flex-wrap items-baseline gap-x-2.5 gap-y-0.5 pt-0.5">
                  <span className="text-3xl sm:text-[32px] font-extrabold text-ink tracking-tight tabular-nums leading-none">
                    {savedItems.length}
                  </span>
                  <span className="text-xs font-medium text-ink-secondary">
                    oportunidades salvas no seu funil operacional
                  </span>
                </div>
              )}
            </div>

            {/* Alternador Panorama Nacional Ao Vivo vs Meu Funil */}
            <div className="inline-flex items-center gap-1 p-1 rounded-xl bg-surface border border-hairline text-[11px] shrink-0">
              <button
                type="button"
                onClick={() => setMapMode("nacional")}
                className={`px-3 py-1.5 rounded-lg font-semibold transition-colors ${
                  mapMode === "nacional"
                    ? "bg-brand text-white shadow-sm"
                    : "text-ink-secondary hover:text-ink"
                }`}
              >
                Panorama Nacional
              </button>
              <button
                type="button"
                onClick={() => setMapMode("funil")}
                className={`px-3 py-1.5 rounded-lg font-semibold transition-colors ${
                  mapMode === "funil"
                    ? "bg-brand text-white shadow-sm"
                    : "text-ink-secondary hover:text-ink"
                }`}
              >
                Meu Funil ({savedItems.length})
              </button>
            </div>
          </div>

          {/* Filtros rápidos de Região */}
          <div className="flex items-center justify-between gap-2 flex-wrap">
            <div className="inline-flex items-center gap-1 p-1 rounded-xl bg-surface border border-hairline">
              {REGION_OPTIONS.map((reg) => (
                <button
                  key={reg.id}
                  type="button"
                  onClick={() => setRegionFilter(reg.id)}
                  className={`px-2.5 py-1 rounded-lg text-[11px] font-medium transition-colors ${
                    regionFilter === reg.id
                      ? "bg-brand text-white shadow-sm"
                      : "text-ink-secondary hover:text-ink"
                  }`}
                >
                  {reg.label}
                </button>
              ))}
            </div>
          </div>

          <div className="flex-1 flex items-center justify-center min-h-[300px]">
            <BrazilRadarMap
              countsByUf={
                mapMode === "nacional" && nationalHeatmap?.counts_by_uf
                  ? nationalHeatmap.counts_by_uf
                  : metrics.countsByUf
              }
              activeHighlightUf={hoveredUf}
              regionFilter={regionFilter}
              onHoverUf={setHoveredUf}
            />
          </div>

          {/* Ranking horizontal compacto dos estados em destaque */}
          <div className="pt-3 border-t border-hairline flex items-center justify-between gap-2 flex-wrap">
            <div className="flex items-center gap-1.5 flex-wrap">
              {(mapMode === "nacional" && nationalHeatmap?.counts_by_uf
                ? Object.entries(nationalHeatmap.counts_by_uf)
                    .sort((a, b) => b[1] - a[1])
                    .slice(0, 6)
                    .map(([uf, count]) => ({ uf, label: UF_NAMES[uf] || uf, count }))
                : metrics.topUfs.length > 0
                ? metrics.topUfs
                : [
                    { uf: "SP", label: "São Paulo", count: 0 },
                    { uf: "MG", label: "Minas Gerais", count: 0 },
                    { uf: "PR", label: "Paraná", count: 0 },
                    { uf: "RJ", label: "Rio de Janeiro", count: 0 },
                  ]
              ).map((st) => (
                <Link
                  key={st.uf}
                  href={`/captacao-oportunidades?tab=search&uf=${st.uf}`}
                  onMouseEnter={() => setHoveredUf(st.uf)}
                  onMouseLeave={() => setHoveredUf(null)}
                  className={`inline-flex items-center gap-1.5 px-2.5 py-1 rounded-lg border text-xs transition-colors ${
                    hoveredUf === st.uf
                      ? "border-brand bg-brand/10 text-brand-ink font-semibold"
                      : "border-hairline bg-surface text-ink-secondary hover:border-brand/40 hover:text-ink"
                  }`}
                >
                  <span>{st.uf}</span>
                  {st.count > 0 && (
                    <span className="px-1.5 py-0.2 rounded bg-brand/15 text-brand-ink text-[10px] font-bold tabular-nums">
                      {st.count}
                    </span>
                  )}
                </Link>
              ))}
            </div>
            <Link
              href="/captacao-oportunidades?tab=search"
              className="text-xs font-medium text-brand-ink hover:underline inline-flex items-center gap-1"
            >
              Explorar 27 UFs <ArrowRight size={12} />
            </Link>
          </div>
        </div>

        {/* Direita (5 cols): Calendário Compacto + Timeline de Próximas Sessões */}
        <div className="lg:col-span-5 rounded-2xl border border-hairline bg-elevated p-5 flex flex-col justify-between gap-4">
          {/* Calendário Compacto */}
          <div>
            <div className="flex items-center justify-between mb-3">
              <div className="flex items-center gap-2 text-sm font-semibold text-ink">
                <Calendar size={15} className="text-brand-ink" />
                <span className="capitalize">{calendarGrid.label}</span>
              </div>
              <div className="flex items-center gap-1">
                {selectedDayKey && (
                  <button
                    type="button"
                    onClick={() => setSelectedDayKey(null)}
                    className="px-2 py-1 rounded-lg text-[10px] font-medium text-brand-ink hover:bg-brand/10 transition-colors"
                  >
                    Ver próximas
                  </button>
                )}
                <button
                  type="button"
                  onClick={() =>
                    setCalMonth((prev) => new Date(prev.getFullYear(), prev.getMonth() - 1, 1))
                  }
                  className="p-1.5 rounded-lg hover:bg-surface text-ink-muted hover:text-ink transition-colors"
                  aria-label="Mês anterior"
                >
                  <ChevronLeft size={14} />
                </button>
                <button
                  type="button"
                  onClick={() =>
                    setCalMonth((prev) => new Date(prev.getFullYear(), prev.getMonth() + 1, 1))
                  }
                  className="p-1.5 rounded-lg hover:bg-surface text-ink-muted hover:text-ink transition-colors"
                  aria-label="Próximo mês"
                >
                  <ChevronRight size={14} />
                </button>
              </div>
            </div>

            <div className="grid grid-cols-7 gap-1 text-center text-[10px] font-semibold text-ink-muted mb-1">
              {["S", "T", "Q", "Q", "S", "S", "D"].map((d, idx) => (
                <span key={idx} className="py-0.5">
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
                    onClick={() =>
                      setSelectedDayKey((prev) => (prev === cell.key ? null : cell.key))
                    }
                    className={`relative h-8 rounded-lg font-medium flex flex-col items-center justify-center transition-colors ${
                      isSelected
                        ? "bg-brand text-white shadow-sm"
                        : isToday
                        ? "bg-surface border border-brand/50 text-brand-ink font-semibold"
                        : cell.inMonth
                        ? "text-ink hover:bg-surface"
                        : "text-ink-muted/35 hover:bg-surface/40"
                    }`}
                  >
                    <span className="leading-none text-[11px]">{cell.day}</span>
                    {hasEvents && (
                      <span
                        className={`w-1.5 h-1.5 rounded-full mt-0.5 ${
                          isSelected ? "bg-white" : "bg-brand"
                        }`}
                      />
                    )}
                  </button>
                );
              })}
            </div>
          </div>

          {/* Timeline inteligente (dia clicado OU próximas sessões reais) */}
          <div className="pt-3 border-t border-hairline flex-1 flex flex-col">
            <div className="flex items-center justify-between mb-2.5">
              <span className="text-xs font-semibold text-ink">
                {selectedDayKey
                  ? `Sessões em ${selectedDayLabel}`
                  : "Próximas sessões no funil"}
              </span>
              <Link
                href="/captacao-oportunidades?tab=saved"
                className="text-[11px] font-medium text-brand-ink hover:underline"
              >
                Abrir Kanban
              </Link>
            </div>

            {selectedDayKey ? (
              selectedDayEvents.length > 0 ? (
                <div className="space-y-2 overflow-y-auto max-h-[195px] pr-1">
                  {selectedDayEvents.map(({ item, time }, idx) => (
                    <Link
                      key={`${item.pncp_id || idx}`}
                      href="/captacao-oportunidades?tab=saved"
                      className="block rounded-xl border border-hairline bg-surface hover:border-brand/40 p-2.5 transition-colors"
                    >
                      <div className="flex items-center justify-between text-[10px]">
                        <span className="font-semibold text-brand-ink">
                          {time || "Horário no edital"}
                        </span>
                        <span className="font-mono text-ink-muted">{item.uf || "BR"}</span>
                      </div>
                      <p className="text-xs font-semibold text-ink line-clamp-1 mt-0.5">
                        {item.orgao || "Órgão público"}
                      </p>
                      <p className="text-[11px] text-ink-secondary line-clamp-1 mt-0.5">
                        {item.objeto || "Sem descrição"}
                      </p>
                    </Link>
                  ))}
                </div>
              ) : (
                <p className="text-xs text-ink-muted py-4 text-center">
                  Nenhuma sessão salva em {selectedDayLabel}.
                </p>
              )
            ) : metrics.upcomingSessions.length > 0 ? (
              <div className="space-y-2 overflow-y-auto max-h-[195px] pr-1">
                {metrics.upcomingSessions.slice(0, 4).map((ev, idx) => (
                  <Link
                    key={`${ev.item.pncp_id || idx}`}
                    href="/captacao-oportunidades?tab=saved"
                    className="flex items-center gap-3 rounded-xl border border-hairline bg-surface hover:border-brand/40 p-2.5 transition-colors"
                  >
                    <div className="shrink-0 w-12 text-center py-1 rounded-lg bg-brand/10 border border-brand/20">
                      <p className="text-[11px] font-bold text-brand-ink leading-none tabular-nums">
                        {ev.dateLabel}
                      </p>
                      <p className="text-[9px] text-ink-muted mt-0.5 tabular-nums">
                        {ev.time || "Dia"}
                      </p>
                    </div>
                    <div className="min-w-0 flex-1">
                      <div className="flex items-center justify-between gap-2">
                        <p className="text-xs font-semibold text-ink truncate">
                          {ev.item.orgao || "Órgão público"}
                        </p>
                        <span className="text-[10px] font-mono text-ink-muted shrink-0">
                          {ev.item.uf || "BR"}
                        </span>
                      </div>
                      <p className="text-[11px] text-ink-secondary truncate mt-0.5">
                        {ev.item.objeto || "Sem descrição"}
                      </p>
                    </div>
                  </Link>
                ))}
              </div>
            ) : (
              <p className="text-xs text-ink-muted py-4 text-center">
                Salve oportunidades no PNCP para acompanhar os prazos aqui.
              </p>
            )}
          </div>
        </div>
      </section>

      {/* 4. SEGUNDA DOBRA: Funil Donut (4c) + Esquadrão de Agentes IA (4c) + Evolução / Destaques (4c) */}
      <section className="grid grid-cols-1 lg:grid-cols-12 gap-4 items-stretch">
        {/* Coluna 1: Funil de Oportunidades (Donut minimalista) */}
        <div className="lg:col-span-4 rounded-2xl border border-hairline bg-elevated p-5 flex flex-col justify-between">
          <div className="flex items-center justify-between mb-3">
            <div>
              <h2 className="text-sm font-semibold text-ink">Funil de Oportunidades</h2>
              <p className="text-[11px] text-ink-muted">Distribuição por etapa do Kanban</p>
            </div>
            <Link
              href="/captacao-oportunidades?tab=saved"
              className="text-xs font-medium text-brand-ink hover:underline"
            >
              Ver Kanban
            </Link>
          </div>
          <div className="flex-1 flex items-center justify-center">
            <KanbanDonutChart segments={metrics.donutSegments} totalLabel="No funil" />
          </div>
        </div>

        {/* Coluna 2: Esquadrão de Agentes Prospect-On (Exclusivo nosso) */}
        <div className="lg:col-span-4 rounded-2xl border border-hairline bg-elevated p-5 flex flex-col justify-between gap-3">
          <div className="flex items-center justify-between">
            <div>
              <h2 className="text-sm font-semibold text-ink">Esquadrão de Agentes IA</h2>
              <p className="text-[11px] text-ink-muted">Atividade real dos seus especialistas</p>
            </div>
            <span className="inline-flex items-center gap-1 px-2 py-0.5 rounded-full bg-emerald-500/12 text-emerald-600 dark:text-emerald-400 text-[10px] font-semibold">
              <CheckCircle2 size={10} /> Online
            </span>
          </div>

          <div className="space-y-2.5 flex-1 flex flex-col justify-center">
            <Link
              href="/captacao-oportunidades?tab=search"
              className="flex items-center justify-between gap-3 p-3 rounded-xl border border-hairline bg-surface hover:border-brand/40 transition-colors"
            >
              <div className="flex items-center gap-2.5 min-w-0">
                <IconRadarPncp size={28} />
                <div className="min-w-0">
                  <p className="text-xs font-semibold text-ink">Argos · Radar Nacional</p>
                  <p className="text-[11px] text-ink-muted truncate">
                    {evo?.metrics?.searches_count ?? 0} buscas em 16+ portais e Diários
                  </p>
                </div>
              </div>
              <ArrowUpRight size={14} className="text-ink-muted shrink-0" />
            </Link>

            <Link
              href="/dr-li"
              className="flex items-center justify-between gap-3 p-3 rounded-xl border border-hairline bg-surface hover:border-brand/40 transition-colors"
            >
              <div className="flex items-center gap-2.5 min-w-0">
                <IconDrLi size={28} />
                <div className="min-w-0">
                  <p className="text-xs font-semibold text-ink">Dr. Li · Jurídico & Edital</p>
                  <p className="text-[11px] text-ink-muted truncate">
                    {metrics.dossierCount} dossiê(s) A4 com leitura de PDFs
                  </p>
                </div>
              </div>
              <ArrowUpRight size={14} className="text-ink-muted shrink-0" />
            </Link>

            <Link
              href="/captacao-oportunidades?tab=vault"
              className="flex items-center justify-between gap-3 p-3 rounded-xl border border-hairline bg-surface hover:border-brand/40 transition-colors"
            >
              <div className="flex items-center gap-2.5 min-w-0">
                <IconCofreLaura size={28} />
                <div className="min-w-0">
                  <p className="text-xs font-semibold text-ink">Laura · Cofre & Certidões</p>
                  <p className="text-[11px] text-ink-muted truncate">
                    {companies.length || evo?.metrics?.companies_count || 0} empresa(s) ·{" "}
                    {metrics.expiringDocsCount} alerta(s)
                  </p>
                </div>
              </div>
              <ArrowUpRight size={14} className="text-ink-muted shrink-0" />
            </Link>

            <Link
              href="/mercado"
              className="flex items-center justify-between gap-3 p-3 rounded-xl border border-hairline bg-surface hover:border-brand/40 transition-colors"
            >
              <div className="flex items-center gap-2.5 min-w-0">
                <IconMercado size={28} />
                <div className="min-w-0">
                  <p className="text-xs font-semibold text-ink">Atlas · Inteligência de Preços</p>
                  <p className="text-[11px] text-ink-muted truncate">
                    {metrics.sigilosoCount} orçamento(s) sigiloso(s) precificados
                  </p>
                </div>
              </div>
              <ArrowUpRight size={14} className="text-ink-muted shrink-0" />
            </Link>
          </div>
        </div>

        {/* Coluna 3: Evolução Retroativa (Turso) / Destaques Prospect-On */}
        <div className="lg:col-span-4 rounded-2xl border border-hairline bg-elevated p-5 flex flex-col justify-between gap-3">
          <div className="flex items-center justify-between gap-2">
            <div className="flex items-center gap-1.5 text-sm font-semibold text-ink">
              <History size={15} className="text-brand-ink" />
              <span>{rightCardTab === "evolucao" ? "Sua Evolução" : "Destaques"}</span>
            </div>

            <div className="inline-flex items-center gap-1 p-0.5 rounded-lg bg-surface border border-hairline text-[11px]">
              <button
                type="button"
                onClick={() => setRightCardTab("evolucao")}
                className={`px-2 py-0.5 rounded-md font-medium transition-colors ${
                  rightCardTab === "evolucao"
                    ? "bg-brand text-white"
                    : "text-ink-secondary hover:text-ink"
                }`}
              >
                Evolução
              </button>
              <button
                type="button"
                onClick={() => setRightCardTab("novidades")}
                className={`px-2 py-0.5 rounded-md font-medium transition-colors ${
                  rightCardTab === "novidades"
                    ? "bg-brand text-white"
                    : "text-ink-secondary hover:text-ink"
                }`}
              >
                Destaques
              </button>
            </div>
          </div>

          {rightCardTab === "evolucao" ? (
            <div className="flex-1 flex flex-col justify-between gap-2.5">
              <div className="space-y-2">
                {(evo?.retroactive_days || []).slice(0, 4).map((day: any) => (
                  <div
                    key={day.date}
                    className="p-2.5 rounded-xl border border-hairline bg-surface space-y-0.5"
                  >
                    <div className="flex items-center justify-between text-[11px]">
                      <span className="font-semibold text-ink">
                        Dia {day.day_number} · {day.relative_label}
                      </span>
                      <span className="text-[10px] font-mono text-ink-muted">{day.date}</span>
                    </div>
                    <p className="text-[11px] text-ink-secondary truncate">
                      {day.events && day.events.length > 0
                        ? day.events[0].title
                        : "Nenhuma atividade registrada neste dia."}
                    </p>
                  </div>
                ))}
                {(!evo?.retroactive_days || evo.retroactive_days.length === 0) && (
                  <p className="text-xs text-ink-muted py-6 text-center">
                    Suas buscas, empresas no cofre e dossiês aparecerão aqui dia a dia.
                  </p>
                )}
              </div>

              <Link
                href="/minha-conta"
                className="text-xs font-medium text-brand-ink hover:underline inline-flex items-center justify-end gap-1 pt-1"
              >
                Ver histórico completo & LGPD <ArrowRight size={12} />
              </Link>
            </div>
          ) : (
            <div className="flex-1 flex items-center">
              <PainelPromoCarousel />
            </div>
          )}
        </div>
      </section>

      {/* 5. BANNER INFORMATIVO SUITE 2026 + VITRINE VETORIAL DO ECOSSISTEMA MONITORADO */}
      <ReformaMcpSpotlightBanner variant="panel" />
      <MonitoredEcosystemBanner compact />
    </div>
  );
}
