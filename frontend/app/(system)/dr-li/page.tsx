"use client";

import React, { useEffect, useState } from "react";
import Link from "next/link";
import {
  ArrowRight,
  BookOpen,
  Calculator,
  Crown,
  FileText,
  Scale,
  Sparkles,
} from "lucide-react";
import DrLiCalculadora2027, { DrLiQuotaStatus } from "../../../components/DrLiCalculadora2027";
import DrLiCodigoLicitatorio from "../../../components/DrLiCodigoLicitatorio";
import DrLiDossiesHub from "../../../components/DrLiDossiesHub";
import DrLiCredibilitySeals from "../../../components/DrLiCredibilitySeals";
import { api } from "../../../lib/api";

type DrLiTab = "overview" | "calculadora" | "codigo" | "dossies";

const TOOL_CARDS: Array<{
  id: DrLiTab;
  title: string;
  badge: string;
  logo: string;
  summary: string;
  shortDesc: string;
  cta: string;
  highlight?: boolean;
}> = [
  {
    id: "calculadora",
    title: "Calculadora 2027 · Dr. Li",
    badge: "Reforma Tributária · LC 214/2025",
    logo: "/dr-li/logo-calculadora-2027.webp",
    summary:
      "Simule o fim do PIS/COFINS e a entrada da CBS + IBS em 2027 com um botão liga/desliga. Calcule seu piso seguro de lance (Stop-Loss), vincule à empresa ou edital e gere o Check-up ou Pedido de Reequilíbrio (Art. 124) em PDF A4 e WhatsApp.",
    shortDesc:
      "Ligue ou desligue o Modo 2027 para comparar PIS/COFINS vs. CBS + IBS no valor real do seu edital e gerar a folha A4 pronta.",
    cta: "Abrir Calculadora 2027",
    highlight: true,
  },
  {
    id: "codigo",
    title: "Código Licitatório · Dr. Li",
    badge: "944 artigos oficiais · Planalto",
    logo: "/dr-li/logo-codigo-licitatorio.webp",
    summary:
      "Escolha o que aconteceu no seu pregão (impugnação, recurso, lance inexequível, empate ficto ME/EPP, orçamento sigiloso) e gere a Peça Jurídica A4 pronta com citações literais do Planalto — sem precisar ler muros de texto.",
    shortDesc:
      "Cenários práticos de pregão com tradução executiva e gerador de Peças Jurídicas A4 embasadas no Planalto.",
    cta: "Abrir Código Licitatório",
  },
  {
    id: "dossies",
    title: "Dossiês & Relatórios A4 · Dr. Li",
    badge: "Central de Documentos A4 & WhatsApp",
    logo: "/dr-li/logo-dossies-a4.webp",
    summary:
      "Todos os seus Check-ups Tributários 2027, Requerimentos de Reequilíbrio (Art. 124), Peças Jurídicas e Editais do Kanban reunidos num só lugar — prontos para visualizar, baixar em PDF A4 ou enviar pelo WhatsApp.",
    shortDesc:
      "Todos os seus Check-ups 2027, Requerimentos Art. 124, Peças Jurídicas e Editais do Kanban prontos para PDF A4 e WhatsApp.",
    cta: "Abrir Dossiês & Relatórios A4",
  },
];

export default function DrLiCentralPage() {
  const [activeTab, setActiveTab] = useState<DrLiTab>("overview");
  const [calcDefaultMode, setCalcDefaultMode] = useState<"CHECKUP_PRE_PREGAO" | "REEQUILIBRIO_ART124">(
    "CHECKUP_PRE_PREGAO"
  );
  const [quota, setQuota] = useState<DrLiQuotaStatus | null>(null);
  const [normsInfo, setNormsInfo] = useState<any>(null);

  useEffect(() => {
    if (typeof window !== "undefined") {
      const sp = new URLSearchParams(window.location.search);
      const t = sp.get("tab");
      if (t === "calculadora") {
        setActiveTab("calculadora");
      } else if (t === "reequilibrio") {
        setCalcDefaultMode("REEQUILIBRIO_ART124");
        setActiveTab("calculadora");
      } else if (t === "vademecum" || t === "codigo") {
        setActiveTab("codigo");
      } else if (t === "dossies") {
        setActiveTab("dossies");
      } else if (t === "overview") {
        setActiveTab("overview");
      }
    }

    api
      .getLegalNorms()
      .then((r) => (r.ok ? r.json() : null))
      .then((d) => d && setNormsInfo(d))
      .catch(() => {});

    api
      .getDrLiQuota()
      .then((r) => (r.ok ? r.json() : null))
      .then((d) => d && setQuota(d))
      .catch(() => {});
  }, []);

  const activeTool = TOOL_CARDS.find((t) => t.id === activeTab);

  return (
    <div className="w-full max-w-[1440px] mx-auto px-4 sm:px-6 lg:px-8 py-5 space-y-5">
      {/* CABEÇALHO UNIFICADO DO ESCRITÓRIO DO DR. LI (com Avatar real + badge IA + ferramenta ativa + cota) */}
      <div className="rounded-2xl border border-brand/25 bg-elevated p-5 space-y-4">
        <div className="flex flex-col lg:flex-row lg:items-center justify-between gap-4">
          <div className="flex items-start sm:items-center gap-4 min-w-0">
            {/* Avatar real do Dr. Li (mesmo do blog) com selo pequenininho "IA" */}
            <div className="relative shrink-0">
              <img
                src="/blog/dr-li-avatar.jpg"
                alt="Dr. Li · Agente de Inteligência Jurídica e Fiscal"
                className="w-14 h-14 sm:w-16 sm:h-16 rounded-2xl object-cover border-2 border-amber-500/45 shadow-lg"
              />
              <span
                title="Avatar de Inteligência Artificial — Dr. Li"
                className="absolute -bottom-1.5 -right-1.5 px-1.5 py-0.5 rounded-md bg-gradient-to-r from-[#E04400] to-amber-500 text-[9px] font-extrabold tracking-wider text-white border border-[#0D1322] shadow"
              >
                IA
              </span>
            </div>

            <div className="min-w-0 space-y-1">
              <div className="flex flex-wrap items-center gap-2">
                {activeTool && (
                  <img
                    src={activeTool.logo}
                    alt={activeTool.title}
                    className="w-5 h-5 rounded-md object-cover border border-amber-500/30"
                  />
                )}
                <span className="inline-flex items-center gap-1.5 px-2.5 py-0.5 rounded-full bg-brand/12 text-brand-ink text-[10px] font-bold uppercase tracking-wider">
                  {activeTool
                    ? activeTool.badge
                    : `Escritório do Dr. Li · ${normsInfo?.total_articles || 944} artigos verificados`}
                </span>
              </div>

              <h1 className="text-lg sm:text-xl font-bold text-ink tracking-tight leading-snug">
                {activeTool ? activeTool.title : "Dr. Li · Inteligência Jurídica, Fiscal & Relatórios A4"}
              </h1>

              <p className="text-xs text-ink-secondary max-w-2xl leading-relaxed">
                {activeTool
                  ? activeTool.shortDesc
                  : "Seu escritório jurídico e tributário para licitações: Calculadora 2027, Código Licitatório prático e Central de Dossiês & Relatórios A4."}
              </p>
            </div>
          </div>

          {/* Direita: Status de Cota/Plano + Atalho PNCP */}
          <div className="flex flex-wrap items-center gap-2.5 shrink-0">
            {quota?.is_unlimited ? (
              <span className="h-9 px-3 rounded-xl border border-emerald-500/30 bg-emerald-500/10 text-emerald-300 text-xs font-semibold inline-flex items-center gap-1.5">
                <Crown size={13} />
                <span>Acesso Ilimitado</span>
              </span>
            ) : (
              <div className="flex items-center gap-2 rounded-xl border border-amber-500/25 bg-[#0B101B] px-3 py-1.5 text-[11px]">
                <span className="text-slate-300 tabular-nums">
                  <strong className="text-white">{quota?.sim_remaining ?? 10}/10</strong> sim ·{" "}
                  <strong className="text-white">{quota?.report_remaining ?? 3}/3</strong> A4
                </span>
                <Link
                  href="/planos"
                  className="inline-flex items-center gap-1 px-2 py-1 rounded-lg bg-[#E04400]/25 hover:bg-[#E04400]/35 text-amber-200 font-semibold transition-colors"
                >
                  <Sparkles size={11} />
                  <span>Planos</span>
                </Link>
              </div>
            )}

            <Link
              href="/captacao-oportunidades?tab=search"
              className="h-9 px-4 rounded-xl bg-brand hover:bg-brand-hover text-white text-xs font-semibold inline-flex items-center gap-2 transition-colors"
            >
              <span>Analisar Edital no PNCP</span>
              <ArrowRight size={14} />
            </Link>
          </div>
        </div>

        {/* Abas das 3 Ferramentas Oficiais do Dr. Li */}
        <div className="flex items-center gap-2 border-t border-hairline pt-3.5 overflow-x-auto">
          {[
            { id: "overview", label: "Escritório Dr. Li", Icon: Scale },
            { id: "calculadora", label: "Calculadora 2027 · Dr. Li", Icon: Calculator },
            { id: "codigo", label: "Código Licitatório · Dr. Li", Icon: BookOpen },
            { id: "dossies", label: "Dossiês & Relatórios A4 · Dr. Li", Icon: FileText },
          ].map((t) => {
            const Icon = t.Icon;
            return (
              <button
                key={t.id}
                type="button"
                onClick={() => setActiveTab(t.id as DrLiTab)}
                className={`h-9 px-3.5 rounded-xl text-xs font-semibold inline-flex items-center gap-1.5 transition-colors shrink-0 cursor-pointer ${
                  activeTab === t.id
                    ? "bg-brand text-white shadow-sm"
                    : "bg-surface border border-hairline text-ink-secondary hover:text-ink"
                }`}
              >
                <Icon size={14} />
                <span>{t.label}</span>
              </button>
            );
          })}
        </div>
      </div>

      {/* ABA 1: ESCRITÓRIO DR. LI (VITRINE DAS 3 FERRAMENTAS COM LOGOMARCA + RESUMO) */}
      {activeTab === "overview" && (
        <div className="space-y-5">
          <div className="grid grid-cols-1 lg:grid-cols-3 gap-4">
            {TOOL_CARDS.map((tool) => (
              <div
                key={tool.id}
                className={`rounded-2xl border p-5 flex flex-col justify-between gap-4 transition-all ${
                  tool.highlight
                    ? "border-brand/40 bg-gradient-to-b from-brand/[0.07] to-elevated shadow-lg"
                    : "border-hairline bg-elevated hover:border-hairline-strong"
                }`}
              >
                <div className="space-y-3.5">
                  <div className="flex items-center gap-3.5">
                    <img
                      src={tool.logo}
                      alt={`Logomarca ${tool.title}`}
                      className="w-14 h-14 rounded-2xl border border-amber-500/30 shadow-md shrink-0 object-cover"
                    />
                    <div className="min-w-0">
                      <span className="inline-block text-[10px] font-bold uppercase tracking-wider text-amber-400">
                        {tool.badge}
                      </span>
                      <h2 className="text-base font-bold text-ink leading-snug mt-0.5">
                        {tool.title}
                      </h2>
                    </div>
                  </div>

                  {/* Caixa com texto resumido da ferramenta */}
                  <div className="rounded-xl border border-hairline bg-surface/80 p-3.5">
                    <p className="text-xs text-ink-secondary leading-relaxed">{tool.summary}</p>
                  </div>
                </div>

                <div className="flex items-center justify-between gap-2 pt-1">
                  <button
                    type="button"
                    onClick={() => setActiveTab(tool.id)}
                    className={`h-9 px-4 rounded-xl text-xs font-semibold inline-flex items-center gap-1.5 transition-colors cursor-pointer ${
                      tool.highlight
                        ? "bg-brand hover:bg-brand-hover text-white"
                        : "bg-surface border border-hairline-strong hover:border-brand/50 text-ink"
                    }`}
                  >
                    <span>{tool.cta}</span>
                    <ArrowRight size={13} />
                  </button>

                  {tool.id === "calculadora" && !quota?.is_unlimited && (
                    <span className="text-[11px] text-ink-muted tabular-nums">
                      {quota?.sim_remaining ?? 10}/10 sim · {quota?.report_remaining ?? 3}/3 A4
                    </span>
                  )}
                </div>
              </div>
            ))}
          </div>

          <DrLiCredibilitySeals />
        </div>
      )}

      {/* ABA 2: CALCULADORA 2027 · DR. LI */}
      {activeTab === "calculadora" && (
        <DrLiCalculadora2027
          quota={quota}
          onQuotaUpdate={(q) => setQuota(q)}
          defaultReportMode={calcDefaultMode}
        />
      )}

      {/* ABA 3: CÓDIGO LICITATÓRIO · DR. LI */}
      {activeTab === "codigo" && (
        <DrLiCodigoLicitatorio
          quota={quota}
          onQuotaUpdate={(q) => setQuota(q)}
          onOpenCalculadoraReequilibrio={() => {
            setCalcDefaultMode("REEQUILIBRIO_ART124");
            setActiveTab("calculadora");
          }}
        />
      )}

      {/* ABA 4: DOSSIÊS & RELATÓRIOS A4 · DR. LI */}
      {activeTab === "dossies" && (
        <DrLiDossiesHub
          quota={quota}
          onOpenCalculadora={() => {
            setCalcDefaultMode("CHECKUP_PRE_PREGAO");
            setActiveTab("calculadora");
          }}
          onOpenCodigo={() => setActiveTab("codigo")}
        />
      )}
    </div>
  );
}
