"use client";

import React, { useRef, useState } from "react";
import {
  AlertTriangle,
  Award,
  Check,
  CheckCircle2,
  Copy,
  FileCheck2,
  MessageCircle,
  Printer,
  RefreshCw,
  ShieldCheck,
  TrendingUp,
  X,
} from "lucide-react";

interface CompanyReadinessA4ModalProps {
  data: any;
  logoData?: string;
  displayBrand: string;
  onClose: () => void;
  onRefresh?: () => void;
  refreshing?: boolean;
}

function statusPill(status: string) {
  const s = (status || "").toUpperCase();
  if (s === "OK" || s === "VALID") {
    return "bg-emerald-50 text-emerald-800 border-emerald-200";
  }
  if (s === "VENCENDO" || s === "EXPIRING_SOON") {
    return "bg-amber-50 text-amber-800 border-amber-200";
  }
  if (s === "VENCIDO" || s === "EXPIRED") {
    return "bg-rose-50 text-rose-800 border-rose-200";
  }
  return "bg-slate-100 text-slate-700 border-slate-200";
}

export default function CompanyReadinessA4Modal({
  data,
  logoData,
  displayBrand,
  onClose,
  onRefresh,
  refreshing = false,
}: CompanyReadinessA4ModalProps) {
  const printableRef = useRef<HTMLDivElement>(null);
  const [copied, setCopied] = useState(false);

  if (!data) return null;

  const comp = data.company || {};
  const facts = data.extracted_facts || {};
  const summary = data.summary || {};
  const checklist = Array.isArray(data.checklist) ? data.checklist : [];
  const inventory = Array.isArray(data.vault_inventory) ? data.vault_inventory : [];
  const atestados = Array.isArray(data.atestados) ? data.atestados : [];
  const taxProj = data.tax_projection || {};
  const actionPlan = Array.isArray(data.action_plan) ? data.action_plan : [];

  const handlePrintFormattedA4 = () => {
    const content = printableRef.current?.innerHTML;
    if (!content) return;
    const w = window.open("", "_blank", "width=960,height=1050");
    if (!w) return;
    const safeTitle = String(data.report_title || "Raio-X Completo A4").replace(/</g, "&lt;");
    w.document.write(`<!doctype html>
<html lang="pt-BR">
<head>
  <meta charset="utf-8" />
  <title>${safeTitle}</title>
  <script src="https://cdn.tailwindcss.com"></script>
  <style>
    @page { size: A4; margin: 10mm; }
    * { -webkit-print-color-adjust: exact !important; print-color-adjust: exact !important; }
    body { background: #ffffff; margin: 0; font-family: "Segoe UI", system-ui, sans-serif; }
    .page-break { page-break-before: always; break-before: page; }
    .avoid-break { page-break-inside: avoid; break-inside: avoid; }
  </style>
</head>
<body>
  <div class="max-w-[820px] mx-auto">${content}</div>
  <script>setTimeout(function(){ window.focus(); window.print(); }, 550);</script>
</body>
</html>`);
    w.document.close();
  };

  const handleCopySummary = async () => {
    try {
      await navigator.clipboard.writeText(data.report_text || "");
      setCopied(true);
      setTimeout(() => setCopied(false), 2500);
    } catch {}
  };

  const score = Number(summary.score || 0);
  const scoreColor =
    score >= 85 ? "bg-emerald-500" : score >= 50 ? "bg-amber-500" : "bg-rose-500";

  return (
    <div className="fixed inset-0 z-50 bg-black/80 backdrop-blur-sm flex items-center justify-center p-2 sm:p-5">
      <div className="w-full max-w-5xl rounded-2xl border border-white/15 bg-[#0D1322] shadow-2xl overflow-hidden flex flex-col max-h-[92vh]">
        {/* Barra Superior de Ações */}
        <div className="px-5 py-3.5 border-b border-white/10 flex flex-wrap items-center justify-between gap-3 bg-[#090E1A]">
          <div className="flex items-center gap-3 min-w-0">
            <div className="w-8 h-8 rounded-lg bg-[#E04400]/20 border border-[#E04400]/40 flex items-center justify-center shrink-0">
              <FileCheck2 size={16} className="text-amber-300" />
            </div>
            <div className="min-w-0">
              <p className="text-xs sm:text-sm font-bold text-white truncate">
                {data.report_title}
              </p>
              <p className="text-[10px] text-slate-400">
                Relatório Executivo A4 Diagramado · Base Oficial para Dr. Li &amp; Calculadora 2027
              </p>
            </div>
          </div>

          <div className="flex flex-wrap items-center gap-2">
            {onRefresh && (
              <button
                type="button"
                onClick={onRefresh}
                disabled={refreshing}
                className="h-9 px-3 rounded-xl border border-amber-500/35 bg-amber-500/10 hover:bg-amber-500/20 text-amber-200 text-xs font-semibold inline-flex items-center gap-1.5 cursor-pointer disabled:opacity-60"
                title="Recalcular e atualizar o Raio-X com os dados mais recentes"
              >
                <RefreshCw size={13} className={refreshing ? "animate-spin" : ""} />
                <span>{refreshing ? "Atualizando..." : "Refazer Raio-X"}</span>
              </button>
            )}
            <button
              type="button"
              onClick={handlePrintFormattedA4}
              className="h-9 px-4 rounded-xl bg-[#E04400] hover:bg-[#c83b00] text-white text-xs font-semibold inline-flex items-center gap-1.5 cursor-pointer shadow"
            >
              <Printer size={14} />
              <span>Baixar PDF A4</span>
            </button>
            <a
              href={`https://wa.me/?text=${encodeURIComponent(data.whatsapp_text || "")}`}
              target="_blank"
              rel="noopener noreferrer"
              className="h-9 px-3.5 rounded-xl bg-emerald-600 hover:bg-emerald-500 text-white text-xs font-semibold inline-flex items-center gap-1.5"
            >
              <MessageCircle size={14} />
              <span>WhatsApp</span>
            </a>
            <button
              type="button"
              onClick={handleCopySummary}
              className="h-9 px-3 rounded-xl border border-white/15 bg-white/5 hover:bg-white/10 text-xs text-slate-200 inline-flex items-center gap-1.5 cursor-pointer"
            >
              {copied ? <Check size={13} className="text-emerald-400" /> : <Copy size={13} />}
              <span>{copied ? "Copiado" : "Copiar"}</span>
            </button>
            <button
              type="button"
              onClick={onClose}
              className="w-9 h-9 rounded-xl hover:bg-white/10 flex items-center justify-center text-slate-400 hover:text-white cursor-pointer"
            >
              <X size={16} />
            </button>
          </div>
        </div>

        {/* Área de Visualização das Folhas A4 */}
        <div className="p-3 sm:p-6 overflow-y-auto flex-1 bg-slate-900/80">
          <div
            ref={printableRef}
            className="max-w-[820px] mx-auto bg-white text-slate-900 rounded-xl shadow-2xl overflow-hidden"
          >
            {/* ==================== PÁGINA 1: CAPA EXECUTIVA & PERFIL CADASTRAL ==================== */}
            <div className="bg-[#0B101B] text-white px-7 py-6 border-b-4 border-[#E04400]">
              <div className="flex flex-wrap items-center justify-between gap-4">
                <div className="flex items-center gap-4 min-w-0">
                  {logoData ? (
                    <img
                      src={logoData}
                      alt={displayBrand}
                      className="w-14 h-14 rounded-xl bg-white object-contain p-1.5 border border-white/20 shrink-0"
                    />
                  ) : (
                    <div className="w-14 h-14 rounded-xl bg-white/10 border border-white/20 flex items-center justify-center text-lg font-black text-amber-300 shrink-0">
                      {displayBrand.slice(0, 2).toUpperCase()}
                    </div>
                  )}
                  <div className="min-w-0">
                    <span className="inline-block text-[10px] font-bold uppercase tracking-[0.18em] text-amber-400">
                      RAIO-X EXECUTIVO DA EMPRESA PARTICIPANTE
                    </span>
                    <h1 className="text-xl font-black tracking-tight text-white truncate">
                      {displayBrand}
                    </h1>
                    <p className="text-[11px] text-slate-300 truncate">
                      {comp.razao_social || displayBrand} · CNPJ {comp.cnpj || "Não informado"}
                    </p>
                  </div>
                </div>

                <div className="text-right shrink-0">
                  <span className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full bg-[#E04400]/20 border border-[#E04400]/50 text-[10px] font-bold text-amber-300 uppercase">
                    Cofre da Laura &amp; Dr. Li
                  </span>
                  <p className="text-[10px] text-slate-400 mt-1">
                    Emitido em {data.generated_at || new Date().toLocaleDateString("pt-BR")} · Prospect-On
                  </p>
                </div>
              </div>

              {/* Barra de Prontidão */}
              <div className="mt-5 pt-4 border-t border-white/10 space-y-1.5">
                <div className="flex items-center justify-between text-xs">
                  <span className="font-semibold text-slate-200">
                    Índice de Prontidão para Licitações
                  </span>
                  <span className="font-extrabold text-amber-300 tabular-nums">{score}%</span>
                </div>
                <div className="w-full h-2.5 rounded-full bg-white/10 overflow-hidden">
                  <div className={`h-full rounded-full ${scoreColor}`} style={{ width: `${score}%` }} />
                </div>
                <p className="text-[11px] text-slate-300 pt-0.5">{summary.verdict}</p>
              </div>
            </div>

            <div className="p-7 space-y-7">
              {/* 4 KPI Cards Executivos */}
              <div className="grid grid-cols-2 sm:grid-cols-4 gap-3 avoid-break">
                <div className="rounded-xl border border-slate-200 bg-slate-50 p-3.5">
                  <p className="text-[10px] font-bold uppercase tracking-wider text-slate-500">
                    Regime Tributário
                  </p>
                  <p className="text-xs font-extrabold text-slate-900 mt-1">
                    {summary.regime_label}
                  </p>
                  <p className="text-[10px] text-slate-500 mt-0.5 truncate">
                    {summary.regime_source || "Confirmar no cadastro"}
                  </p>
                </div>

                <div className="rounded-xl border border-slate-200 bg-slate-50 p-3.5">
                  <p className="text-[10px] font-bold uppercase tracking-wider text-slate-500">
                    Porte &amp; LC 123
                  </p>
                  <p className="text-xs font-extrabold text-slate-900 mt-1">
                    {comp.porte || "Não informado"}
                  </p>
                  <p className="text-[10px] text-emerald-700 font-semibold mt-0.5">
                    {summary.is_me_epp ? "Direito a Empate Ficto" : "Regra geral"}
                  </p>
                </div>

                <div className="rounded-xl border border-slate-200 bg-slate-50 p-3.5">
                  <p className="text-[10px] font-bold uppercase tracking-wider text-slate-500">
                    Habilitação Base
                  </p>
                  <p className="text-xs font-extrabold text-slate-900 mt-1 tabular-nums">
                    {summary.core_ok ?? 0} de {summary.core_total ?? 7} itens OK
                  </p>
                  <p className="text-[10px] text-slate-500 mt-0.5">
                    {summary.docs_total ?? 0} arquivo(s) no Cofre
                  </p>
                </div>

                <div className="rounded-xl border border-orange-200 bg-orange-50/70 p-3.5">
                  <p className="text-[10px] font-bold uppercase tracking-wider text-orange-800">
                    Projeção 2027
                  </p>
                  <p className="text-xs font-extrabold text-slate-900 mt-1 tabular-nums">
                    {(summary.delta_2027_pp ?? 0) >= 0 ? "+" : ""}
                    {Number(summary.delta_2027_pp ?? 0).toFixed(2)} p.p.
                  </p>
                  <p className="text-[10px] text-orange-700 mt-0.5">
                    LC 214/2025 · CBS + IBS
                  </p>
                </div>
              </div>

              {/* Bloco 1 — Ficha Cadastral Estruturada */}
              <div className="space-y-2.5 avoid-break">
                <div className="flex items-center gap-2 border-b border-slate-200 pb-1.5">
                  <span className="w-5 h-5 rounded-md bg-[#E04400] text-white text-[11px] font-bold flex items-center justify-center">
                    1
                  </span>
                  <h2 className="text-sm font-extrabold text-slate-900 uppercase tracking-wide">
                    Ficha Cadastral &amp; Enquadramento Legal
                  </h2>
                </div>
                <div className="grid grid-cols-1 sm:grid-cols-2 gap-x-6 gap-y-2 text-xs bg-slate-50 rounded-xl border border-slate-200 p-4">
                  <div>
                    <span className="text-[10px] font-bold uppercase text-slate-500 block">Razão Social</span>
                    <span className="font-semibold text-slate-900">{comp.razao_social || "—"}</span>
                  </div>
                  <div>
                    <span className="text-[10px] font-bold uppercase text-slate-500 block">CNPJ</span>
                    <span className="font-mono font-semibold text-slate-900">{comp.cnpj || "—"}</span>
                  </div>
                  <div>
                    <span className="text-[10px] font-bold uppercase text-slate-500 block">Sede / UF</span>
                    <span className="font-semibold text-slate-900">
                      {comp.city || "Não informada"} / {comp.uf || "BRASIL"}
                    </span>
                  </div>
                  <div>
                    <span className="text-[10px] font-bold uppercase text-slate-500 block">Margem Mínima Alvo</span>
                    <span className="font-semibold text-slate-900">
                      {Number(comp.min_margin || 15).toFixed(1)}%
                    </span>
                  </div>
                  <div className="sm:col-span-2">
                    <span className="text-[10px] font-bold uppercase text-slate-500 block">CNAE Principal</span>
                    <span className="font-semibold text-slate-900">{comp.cnae_principal || "Não informado"}</span>
                  </div>
                  {facts.inscricao_estadual && (
                    <div>
                      <span className="text-[10px] font-bold uppercase text-slate-500 block">Inscrição Estadual (CADESP)</span>
                      <span className="font-mono font-semibold text-slate-900">{facts.inscricao_estadual}</span>
                    </div>
                  )}
                  {facts.inscricao_municipal && (
                    <div>
                      <span className="text-[10px] font-bold uppercase text-slate-500 block">Inscrição Municipal (CCM)</span>
                      <span className="font-mono font-semibold text-slate-900">{facts.inscricao_municipal}</span>
                    </div>
                  )}
                  {facts.capital_social && (
                    <div>
                      <span className="text-[10px] font-bold uppercase text-slate-500 block">Capital Social (Aferido)</span>
                      <span className="font-semibold text-slate-900">{facts.capital_social}</span>
                    </div>
                  )}
                  {facts.indices_solvencia && (
                    <div>
                      <span className="text-[10px] font-bold uppercase text-slate-500 block">Índices de Solvência</span>
                      <span className="font-semibold text-emerald-700">{facts.indices_solvencia}</span>
                    </div>
                  )}
                  {facts.nire && (
                    <div>
                      <span className="text-[10px] font-bold uppercase text-slate-500 block">NIRE</span>
                      <span className="font-mono font-semibold text-slate-900">{facts.nire}</span>
                    </div>
                  )}
                  {facts.administrador && (
                    <div>
                      <span className="text-[10px] font-bold uppercase text-slate-500 block">Administrador Responsável</span>
                      <span className="font-semibold text-slate-900">{facts.administrador}</span>
                    </div>
                  )}
                  {facts.endereco_completo && (
                    <div className="sm:col-span-2">
                      <span className="text-[10px] font-bold uppercase text-slate-500 block">Endereço da Sede</span>
                      <span className="font-semibold text-slate-900">{facts.endereco_completo}</span>
                    </div>
                  )}
                  {comp.cnaes_secundarios && (
                    <div className="sm:col-span-2">
                      <span className="text-[10px] font-bold uppercase text-slate-500 block">CNAEs Secundários</span>
                      <span className="text-slate-700">{comp.cnaes_secundarios}</span>
                    </div>
                  )}
                </div>
              </div>

              {/* ==================== PÁGINA 2: MATRIZ DE HABILITAÇÃO & ACERVO ==================== */}
              <div className="space-y-3 avoid-break">
                <div className="flex items-center gap-2 border-b border-slate-200 pb-1.5">
                  <span className="w-5 h-5 rounded-md bg-[#E04400] text-white text-[11px] font-bold flex items-center justify-center">
                    2
                  </span>
                  <h2 className="text-sm font-extrabold text-slate-900 uppercase tracking-wide">
                    Matriz de Habilitação (Arts. 62 a 70 · Lei nº 14.133/2021)
                  </h2>
                </div>

                <div className="overflow-x-auto rounded-xl border border-slate-200">
                  <table className="w-full text-left border-collapse text-xs">
                    <thead>
                      <tr className="bg-slate-100 text-[10px] uppercase tracking-wider text-slate-600">
                        <th className="py-2.5 px-3 font-bold">Exigência Legal</th>
                        <th className="py-2.5 px-3 font-bold">Status</th>
                        <th className="py-2.5 px-3 font-bold">Validade (Aferida)</th>
                        <th className="py-2.5 px-3 font-bold">Documento no Cofre</th>
                      </tr>
                    </thead>
                    <tbody className="divide-y divide-slate-200">
                      {checklist.map((item: any) => (
                        <tr key={item.code} className="bg-white">
                          <td className="py-2.5 px-3">
                            <p className="font-semibold text-slate-900">{item.label}</p>
                            <p className="text-[10px] text-slate-500">{item.legal_ref}</p>
                          </td>
                          <td className="py-2.5 px-3">
                            <span
                              className={`inline-block text-[10px] font-bold px-2 py-0.5 rounded-full border ${statusPill(item.status)}`}
                            >
                              {item.status}
                            </span>
                          </td>
                          <td className="py-2.5 px-3 text-[11px] text-slate-700">
                            {item.validity_display}
                          </td>
                          <td className="py-2.5 px-3 text-[11px] text-slate-600 max-w-[200px] truncate">
                            {item.matched_doc_title}
                          </td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </div>

              {/* Bloco 3 — Acervo Técnico & Documentos Lidos pela Laura */}
              <div className="space-y-3 avoid-break">
                <div className="flex items-center gap-2 border-b border-slate-200 pb-1.5">
                  <span className="w-5 h-5 rounded-md bg-[#E04400] text-white text-[11px] font-bold flex items-center justify-center">
                    3
                  </span>
                  <h2 className="text-sm font-extrabold text-slate-900 uppercase tracking-wide">
                    Acervo Técnico &amp; Inventário Auditado pela Laura ({inventory.length})
                  </h2>
                </div>

                {atestados.length > 0 && (
                  <div className="rounded-xl border border-emerald-200 bg-emerald-50/70 p-4 space-y-1.5">
                    <p className="text-xs font-bold text-emerald-900 flex items-center gap-1.5">
                      <Award size={14} className="text-emerald-700" />
                      <span>Atestados de Capacidade Técnica / CAT localizados ({atestados.length})</span>
                    </p>
                    {atestados.map((at: any) => (
                      <div key={at.id} className="text-[11px] text-emerald-900/90">
                        <strong>{at.title}</strong>
                        {at.excerpt ? ` — "${at.excerpt.slice(0, 180)}..."` : ""}
                      </div>
                    ))}
                  </div>
                )}

                <div className="grid grid-cols-1 sm:grid-cols-2 gap-2.5 text-[11px]">
                  {inventory.map((doc: any) => (
                    <div
                      key={doc.id}
                      className="rounded-lg border border-slate-200 bg-slate-50 p-3 space-y-1"
                    >
                      <div className="flex items-center justify-between gap-2">
                        <p className="font-bold text-slate-900 truncate">{doc.title}</p>
                        <span className="text-[9px] font-bold uppercase px-1.5 py-0.5 rounded bg-slate-200 text-slate-700 shrink-0">
                          {doc.effective_type}
                        </span>
                      </div>
                      <p className="text-[10px] text-slate-600">{doc.expiry_display}</p>
                      {doc.has_extracted_text && (
                        <p className="text-[10px] text-emerald-700 font-medium">
                          ✓ Conteúdo textual lido e indexado pela Laura
                        </p>
                      )}
                    </div>
                  ))}
                </div>
              </div>

              {/* ==================== PÁGINA 3: PROJEÇÃO 2027 & PLANO DE AÇÃO ==================== */}
              <div className="space-y-3 avoid-break">
                <div className="flex items-center gap-2 border-b border-slate-200 pb-1.5">
                  <span className="w-5 h-5 rounded-md bg-[#E04400] text-white text-[11px] font-bold flex items-center justify-center">
                    4
                  </span>
                  <h2 className="text-sm font-extrabold text-slate-900 uppercase tracking-wide flex items-center gap-1.5">
                    <span>Projeção Reforma Tributária 2026–2033 (LC nº 214/2025)</span>
                  </h2>
                </div>

                {taxProj.classification && (
                  <p className="text-xs text-slate-600">
                    Classificação sugerida para o CNAE da empresa:{" "}
                    <strong className="text-slate-900">
                      CST {taxProj.classification.cst} · cClassTrib {taxProj.classification.cClassTrib} —{" "}
                      {taxProj.classification.label}
                    </strong>{" "}
                    (UF {taxProj.uf}).
                  </p>
                )}

                <div className="grid grid-cols-1 sm:grid-cols-3 gap-3 text-xs">
                  {(taxProj.years || []).map((y: any) => (
                    <div
                      key={y.year}
                      className={`rounded-xl border p-3.5 ${
                        y.year === 2027
                          ? "border-orange-300 bg-orange-50/70"
                          : "border-slate-200 bg-slate-50"
                      }`}
                    >
                      <p className="text-[10px] font-bold uppercase text-slate-500">
                        Exercício {y.year}
                      </p>
                      <p className="text-lg font-extrabold text-slate-900 tabular-nums mt-0.5">
                        {Number(y.rate_pct).toFixed(2)}%
                      </p>
                      <p className="text-[11px] font-semibold text-orange-700 tabular-nums">
                        {y.delta_pp >= 0 ? "+" : ""}
                        {Number(y.delta_pp).toFixed(2)} p.p. vs. atual ({Number(taxProj.legacy_rate_pct || 0).toFixed(2)}%)
                      </p>
                      <p className="text-[10px] text-slate-600 mt-1">{y.phase}</p>
                    </div>
                  ))}
                </div>

                {/* Comparativo entre Regimes em 2027 */}
                {Array.isArray(taxProj.regime_comparison) && taxProj.regime_comparison.length > 0 && (
                  <div className="overflow-x-auto rounded-xl border border-slate-200">
                    <table className="w-full text-left border-collapse text-xs">
                      <thead>
                        <tr className="bg-slate-100 text-[10px] uppercase tracking-wider text-slate-600">
                          <th className="py-2 px-3 font-bold">Regime Tributário</th>
                          <th className="py-2 px-3 font-bold">Carga Atual</th>
                          <th className="py-2 px-3 font-bold">Carga 2027</th>
                          <th className="py-2 px-3 font-bold">Variação</th>
                        </tr>
                      </thead>
                      <tbody className="divide-y divide-slate-200">
                        {taxProj.regime_comparison.map((r: any) => (
                          <tr
                            key={r.regime}
                            className={r.is_selected ? "bg-orange-50/60 font-semibold" : "bg-white"}
                          >
                            <td className="py-2 px-3 text-slate-900">
                              {r.label} {r.is_selected ? "(Regime Atual)" : ""}
                            </td>
                            <td className="py-2 px-3 tabular-nums text-slate-700">
                              {Number(r.legacy_rate_pct).toFixed(2)}%
                            </td>
                            <td className="py-2 px-3 tabular-nums text-slate-900">
                              {Number(r.rtc_rate_pct).toFixed(2)}%
                            </td>
                            <td className="py-2 px-3 tabular-nums text-orange-700">
                              {r.delta_pp >= 0 ? "+" : ""}
                              {Number(r.delta_pp).toFixed(2)} p.p.
                            </td>
                          </tr>
                        ))}
                      </tbody>
                    </table>
                  </div>
                )}
              </div>

              {/* Bloco 5 — Plano de Ação Imediato */}
              <div className="space-y-2.5 avoid-break">
                <div className="flex items-center gap-2 border-b border-slate-200 pb-1.5">
                  <span className="w-5 h-5 rounded-md bg-[#E04400] text-white text-[11px] font-bold flex items-center justify-center">
                    5
                  </span>
                  <h2 className="text-sm font-extrabold text-slate-900 uppercase tracking-wide">
                    Plano de Ação Imediato Antes do Próximo Pregão
                  </h2>
                </div>
                <div className="rounded-xl border border-slate-200 bg-slate-50 p-4 space-y-2 text-xs text-slate-800">
                  {actionPlan.map((step: string, idx: number) => (
                    <div key={idx} className="flex items-start gap-2.5">
                      <span className="w-5 h-5 rounded-full bg-orange-100 text-orange-800 font-bold text-[10px] flex items-center justify-center shrink-0 mt-0.5">
                        {idx + 1}
                      </span>
                      <p className="leading-relaxed">{step}</p>
                    </div>
                  ))}
                </div>
              </div>

              {/* Rodapé Institucional com Selos */}
              <div className="pt-4 border-t border-slate-200 flex flex-wrap items-center justify-between gap-2 text-[10px] text-slate-500">
                <span className="inline-flex items-center gap-1.5 font-semibold text-slate-700">
                  <ShieldCheck size={13} className="text-[#E04400]" />
                  Prospect-On · Cofre da Laura &amp; Escritório do Dr. Li
                </span>
                <span>
                  Baseado em LC nº 214/2025, Lei nº 14.133/2021 (Planalto) e Metodologia Receita Federal (MIT)
                </span>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
