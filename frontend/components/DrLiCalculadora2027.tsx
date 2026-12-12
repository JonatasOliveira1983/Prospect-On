"use client";

import React, { useEffect, useState } from "react";
import Link from "next/link";
import {
  AlertTriangle,
  ArrowRight,
  Building2,
  Calculator,
  Check,
  CheckCircle2,
  ChevronDown,
  ChevronUp,
  Copy,
  ExternalLink,
  FileCheck2,
  FolderKanban,
  History,
  MessageCircle,
  Power,
  Printer,
  ShieldAlert,
  TrendingUp,
  X,
} from "lucide-react";
import { api } from "../lib/api";
import DrLiCredibilitySeals from "./DrLiCredibilitySeals";

const UFS = [
  "SP", "MG", "RJ", "PR", "RS", "SC", "BA", "CE", "PE", "DF", "GO", "ES",
  "MT", "MS", "PA", "AM", "MA", "PB", "RN", "AL", "SE", "PI", "RO", "TO",
  "AC", "AP", "RR",
];

function brl(v: number): string {
  return (v || 0).toLocaleString("pt-BR", {
    style: "currency",
    currency: "BRL",
  });
}

function inferClassFromText(text: string): string {
  const t = (text || "").toLowerCase();
  if (t.includes("cesta básica") || t.includes("cesta basica") || t.includes("medicamento sus")) {
    return "ALIQUOTA_ZERO";
  }
  if (
    t.includes("saúde") || t.includes("saude") || t.includes("hospital") ||
    t.includes("médic") || t.includes("educação") || t.includes("educacao") ||
    t.includes("escola") || t.includes("alimento") || t.includes("agro")
  ) {
    return "REDUCAO_60";
  }
  if (
    t.includes("engenharia") || t.includes("arquitetura") || t.includes("contabilidade") ||
    t.includes("auditoria") || t.includes("advocacia") || t.includes("consultoria")
  ) {
    return "REDUCAO_30";
  }
  return "PADRAO";
}

function extractBiddingValue(b: any): number {
  const candidates = [
    b?.valor_estimado,
    b?.valor_total,
    b?.valor_total_estimado,
    b?.bid_value,
    b?.estimated_value,
    b?.valor,
    b?.dossier?.valor_estimado,
  ];
  for (const c of candidates) {
    const num = Number(c);
    if (Number.isFinite(num) && num > 0) return num;
  }
  return 0;
}

export interface DrLiQuotaStatus {
  plan_tier: string;
  is_unlimited: boolean;
  sim_used: number;
  sim_limit: number | null;
  sim_remaining: number | null;
  report_used: number;
  report_limit: number | null;
  report_remaining: number | null;
  recent_reports?: Array<{
    id: string;
    title: string;
    summary: string;
    created_at: string;
    metadata?: Record<string, any>;
  }>;
}

interface DrLiCalculadora2027Props {
  quota: DrLiQuotaStatus | null;
  onQuotaUpdate?: (q: DrLiQuotaStatus) => void;
  defaultReportMode?: "CHECKUP_PRE_PREGAO" | "REEQUILIBRIO_ART124";
}

export default function DrLiCalculadora2027({
  quota,
  onQuotaUpdate,
  defaultReportMode = "CHECKUP_PRE_PREGAO",
}: DrLiCalculadora2027Props) {
  // Modo Reforma 2027 (botão Liga/Desliga na calculadora)
  const [modo2027Ativo, setModo2027Ativo] = useState(true);

  // Origem vinculada (Avulso | Kanban) + Empresa do Cofre
  const [origemTipo, setOrigemTipo] = useState<"AVULSO" | "KANBAN">("AVULSO");
  const [savedBiddings, setSavedBiddings] = useState<any[]>([]);
  const [companies, setCompanies] = useState<any[]>([]);
  const [selectedBiddingId, setSelectedBiddingId] = useState("");
  const [selectedCompanyId, setSelectedCompanyId] = useState("");
  const [origemLabel, setOrigemLabel] = useState("Cálculo Avulso");
  const [valueSourceStatus, setValueSourceStatus] = useState<"MANUAL" | "AFERIDO" | "SEM_VALOR">("MANUAL");

  // Parâmetros da calculadora
  const [valorOperacao, setValorOperacao] = useState("");
  const [custoDireto, setCustoDireto] = useState("");
  const [ufDestino, setUfDestino] = useState("SP");
  const [ano, setAno] = useState(2027);
  const [regimeAtual, setRegimeAtual] = useState("LUCRO_PRESUMIDO");
  const [tipoOperacao, setTipoOperacao] = useState("SERVICO");
  const [classificacaoRtc, setClassificacaoRtc] = useState("PADRAO");
  const [creditosPct, setCreditosPct] = useState("15");
  const [margemPct, setMargemPct] = useState("15");

  // Acordeões (tudo secundário expansível para manter a tela limpa)
  const [showAdvanced, setShowAdvanced] = useState(false);
  const [showDetails2027, setShowDetails2027] = useState(false);
  const [showEditReportMeta, setShowEditReportMeta] = useState(false);
  const [showHistory, setShowHistory] = useState(false);

  // Dados complementares para o Relatório A4
  const [reportMode, setReportMode] = useState<"CHECKUP_PRE_PREGAO" | "REEQUILIBRIO_ART124">(defaultReportMode);
  const [orgaoContratante, setOrgaoContratante] = useState("");
  const [numeroContrato, setNumeroContrato] = useState("");
  const [objetoContrato, setObjetoContrato] = useState("");
  const [empresaNome, setEmpresaNome] = useState("");
  const [empresaCnpj, setEmpresaCnpj] = useState("");

  // Resultados + Modal Folha A4
  const [simResult, setSimResult] = useState<any>(null);
  const [loadingSim, setLoadingSim] = useState(false);
  const [simError, setSimError] = useState("");

  const [loadingReport, setLoadingReport] = useState(false);
  const [reportError, setReportError] = useState("");
  const [copiedReport, setCopiedReport] = useState(false);
  const [a4ModalDoc, setA4ModalDoc] = useState<{
    title: string;
    text: string;
    whatsapp?: string;
    cited_articles?: any[];
  } | null>(null);

  // Carrega empresas do Cofre e licitações do Kanban
  useEffect(() => {
    api
      .getUserCompanies()
      .then((r) => (r.ok ? r.json() : null))
      .then((d) => {
        const list = Array.isArray(d?.items) ? d.items : [];
        setCompanies(list);
        const def = list.find((c: any) => c.is_default) || list[0];
        if (def) {
          setSelectedCompanyId(String(def.id || ""));
          setEmpresaNome(def.razao_social || def.nome_fantasia || "");
          setEmpresaCnpj(def.cnpj || "");
          if (def.uf && UFS.includes(String(def.uf).toUpperCase())) {
            setUfDestino(String(def.uf).toUpperCase());
          }
          if (def.tax_regime && ["SIMPLES_NACIONAL", "LUCRO_PRESUMIDO", "LUCRO_REAL"].includes(String(def.tax_regime).toUpperCase())) {
            setRegimeAtual(String(def.tax_regime).toUpperCase());
          }
          if (def.min_margin && Number(def.min_margin) > 0) {
            setMargemPct(String(Math.round(Number(def.min_margin))));
          }
          if (def.cnae_principal || def.atividade_principal) {
            setClassificacaoRtc(
              inferClassFromText(`${def.cnae_principal || ""} ${def.atividade_principal || ""}`)
            );
          }
        }
      })
      .catch(() => {});

    api
      .biddingSaved()
      .then((r) => (r.ok ? r.json() : null))
      .then((d) => {
        const list = Array.isArray(d?.items) ? d.items : Array.isArray(d) ? d : [];
        setSavedBiddings(list);
      })
      .catch(() => {});
  }, []);

  const runSimulation = async (countQuota: boolean, overrideValue?: number, overrideUf?: string, overrideTipo?: string, overrideCls?: string) => {
    const valToUse = overrideValue !== undefined ? overrideValue : parseFloat(valorOperacao) || 0;
    if (valToUse <= 0) {
      setSimResult(null);
      if (countQuota) {
        setSimError("Informe o valor do edital, dossiê ou proposta antes de calcular.");
      }
      return;
    }

    setLoadingSim(true);
    setSimError("");
    try {
      const res = await api.simulateRtcTax({
        valor_operacao: valToUse,
        custo_direto: parseFloat(custoDireto) || 0,
        uf_destino: overrideUf || ufDestino,
        ano,
        regime_atual: regimeAtual,
        tipo_operacao: overrideTipo || tipoOperacao,
        classificacao_rtc: overrideCls || classificacaoRtc,
        creditos_insumos_pct: parseFloat(creditosPct) || 0,
        margem_desejada_pct: parseFloat(margemPct) || 15,
        count_quota: countQuota,
        origem_label: origemLabel,
      });
      const data = await res.json().catch(() => null);
      if (!res.ok) {
        const msg =
          data?.detail?.message ||
          (typeof data?.detail === "string" ? data.detail : "Não foi possível calcular agora.");
        setSimError(msg);
        if (data?.detail?.quota && onQuotaUpdate) {
          onQuotaUpdate(data.detail.quota);
        }
        return;
      }
      setSimResult(data);
      if (data?.quota && onQuotaUpdate) {
        onQuotaUpdate(data.quota);
      }
    } catch {
      setSimError("Falha de conexão com o motor da Calculadora 2027.");
    } finally {
      setLoadingSim(false);
    }
  };

  const handleSelectCompany = (cid: string) => {
    setSelectedCompanyId(cid);
    const comp = companies.find((c) => String(c.id) === cid);
    if (!comp) return;
    setEmpresaNome(comp.razao_social || comp.nome_fantasia || "");
    setEmpresaCnpj(comp.cnpj || "");
    if (comp.uf && UFS.includes(String(comp.uf).toUpperCase())) {
      setUfDestino(String(comp.uf).toUpperCase());
    }
    if (comp.tax_regime && ["SIMPLES_NACIONAL", "LUCRO_PRESUMIDO", "LUCRO_REAL"].includes(String(comp.tax_regime).toUpperCase())) {
      setRegimeAtual(String(comp.tax_regime).toUpperCase());
    }
    if (comp.min_margin && Number(comp.min_margin) > 0) {
      setMargemPct(String(Math.round(Number(comp.min_margin))));
    }
    const inferred = inferClassFromText(`${comp.cnae_principal || ""} ${comp.atividade_principal || ""}`);
    setClassificacaoRtc(inferred);
  };

  const handleSelectBidding = (bidId: string) => {
    setSelectedBiddingId(bidId);
    if (!bidId) {
      setOrigemTipo("AVULSO");
      setOrigemLabel("Cálculo Avulso");
      setValueSourceStatus("MANUAL");
      return;
    }
    const b = savedBiddings.find((item) => String(item.pncp_id || item.id) === bidId);
    if (!b) return;
    setOrigemTipo("KANBAN");
    const title = b.objeto || b.title || b.orgao || "Licitação do Kanban";
    setOrigemLabel(String(title).slice(0, 70));
    setOrgaoContratante(b.orgao || b.orgao_nome || "");
    setNumeroContrato(b.numero_edital || b.pncp_id || "");
    setObjetoContrato(b.objeto || b.title || "");

    const uf = String(b.uf || b.estado || "").toUpperCase();
    const nextUf = uf && UFS.includes(uf) ? uf : ufDestino;
    setUfDestino(nextUf);

    const objLower = String(b.objeto || b.title || "").toLowerCase();
    const nextTipo =
      objLower.includes("aquisição") || objLower.includes("aquisicao") || objLower.includes("fornecimento") || objLower.includes("material")
        ? "MERCADORIA"
        : "SERVICO";
    setTipoOperacao(nextTipo);

    const nextCls = inferClassFromText(objLower);
    setClassificacaoRtc(nextCls);

    const val = extractBiddingValue(b);
    if (val > 0) {
      setValorOperacao(String(Math.round(val)));
      setValueSourceStatus("AFERIDO");
      setSimError("");
      runSimulation(false, val, nextUf, nextTipo, nextCls);
    } else {
      setValorOperacao("");
      setValueSourceStatus("SEM_VALOR");
      setSimResult(null);
      setSimError("");
    }
  };

  const handleGenerateReport = async () => {
    const val = parseFloat(valorOperacao) || 0;
    if (val <= 0) {
      setReportError("Informe o valor da operação na calculadora antes de gerar o Relatório A4.");
      return;
    }
    setLoadingReport(true);
    setReportError("");
    try {
      const res = await api.generateDrLiCheckupReport({
        report_mode: reportMode,
        origem_tipo: origemTipo,
        origem_label: origemLabel,
        orgao_contratante: orgaoContratante.trim(),
        numero_contrato: numeroContrato.trim(),
        objeto_contrato: objetoContrato.trim() || origemLabel,
        empresa_nome: empresaNome.trim(),
        empresa_cnpj: empresaCnpj.trim(),
        valor_operacao: val,
        custo_direto: parseFloat(custoDireto) || 0,
        uf_destino: ufDestino,
        ano,
        regime_atual: regimeAtual,
        tipo_operacao: tipoOperacao,
        classificacao_rtc: classificacaoRtc,
        creditos_insumos_pct: parseFloat(creditosPct) || 0,
        margem_desejada_pct: parseFloat(margemPct) || 15,
      });
      const data = await res.json().catch(() => null);
      if (!res.ok) {
        const msg =
          data?.detail?.message ||
          (typeof data?.detail === "string" ? data.detail : "Não foi possível gerar o Relatório A4.");
        setReportError(msg);
        if (data?.detail?.quota && onQuotaUpdate) {
          onQuotaUpdate(data.detail.quota);
        }
        return;
      }
      if (data?.simulation) setSimResult(data.simulation);
      if (data?.quota && onQuotaUpdate) onQuotaUpdate(data.quota);
      setA4ModalDoc({
        title: data.report_title,
        text: data.report_text,
        whatsapp: data.whatsapp_text,
        cited_articles: data.cited_articles || [],
      });
    } catch {
      setReportError("Falha de conexão ao gerar o Relatório A4 do Dr. Li.");
    } finally {
      setLoadingReport(false);
    }
  };

  const handlePrintA4 = (title: string, reportText: string) => {
    if (!reportText) return;
    const w = window.open("", "_blank", "width=880,height=980");
    if (!w) return;
    const safeTitle = String(title || "Relatório A4 · Dr. Li").replace(/</g, "&lt;");
    const safeBody = String(reportText).replace(/</g, "&lt;");
    w.document.write(`<!doctype html><html lang="pt-BR"><head><meta charset="utf-8" /><title>${safeTitle}</title>
      <style>
        @page { size: A4; margin: 18mm; }
        body { font-family: "Segoe UI", Arial, sans-serif; color: #0f172a; line-height: 1.55; font-size: 11.5px; }
        .header { display:flex; align-items:center; justify-content:space-between; border-bottom: 2px solid #E04400; padding-bottom: 10px; margin-bottom: 16px; }
        .brand { font-size: 15px; font-weight: 800; color: #0f172a; }
        .sub { font-size: 10px; color: #475569; margin-top: 2px; }
        .seal { font-size: 9.5px; font-weight: 700; color: #9a3412; background: #fff7ed; border: 1px solid #fdba74; padding: 4px 8px; border-radius: 999px; }
        pre { white-space: pre-wrap; font-family: "Segoe UI", Arial, sans-serif; margin: 0; }
        .footer { margin-top: 24px; padding-top: 10px; border-top: 1px solid #cbd5e1; font-size: 9.5px; color: #64748b; }
      </style></head><body>
      <div class="header">
        <div>
          <div class="brand">Dr. Li · Calculadora 2027 &amp; Inteligência Jurídica (Prospect-On)</div>
          <div class="sub">${safeTitle}</div>
        </div>
        <div class="seal">Base Verificada · LC 214/2025 &amp; Lei 14.133/2021</div>
      </div>
      <pre>${safeBody}</pre>
      <div class="footer">
        Documento gerado pelo Prospect-On (Escritório do Dr. Li) com base nas regras públicas da LC nº 214/2025, Lei nº 14.133/2021 (Planalto) e metodologia aberta ReceitaFederal/calculadora-rtc-regime-regular (MIT). Uso gerencial e de apoio à decisão.
      </div>
      </body></html>`);
    w.document.close();
    w.focus();
    w.print();
  };

  const handleCopyText = async (text: string) => {
    try {
      await navigator.clipboard.writeText(text);
      setCopiedReport(true);
      setTimeout(() => setCopiedReport(false), 2500);
    } catch {}
  };

  const comp = simResult?.comparison;
  const brk = simResult?.breakdown;
  const sl = simResult?.stop_loss;
  const changes = simResult?.changes_2027;
  const risk = simResult?.risk_level;

  const displayedRate = modo2027Ativo
    ? comp?.rtc_effective_rate_pct ?? 0
    : comp?.legacy_effective_rate_pct ?? 0;
  const displayedTax = modo2027Ativo
    ? comp?.rtc_tax_value ?? 0
    : comp?.legacy_tax_value ?? 0;
  const displayedStopLoss = modo2027Ativo
    ? sl?.preco_minimo_rtc ?? 0
    : sl?.preco_minimo_atual ?? 0;

  const calcReports = (quota?.recent_reports || []).filter((r) => {
    const m = String(r.metadata?.report_mode || "CHECKUP_PRE_PREGAO").toUpperCase();
    return m === "CHECKUP_PRE_PREGAO" || m === "REEQUILIBRIO_ART124";
  });

  return (
    <div className="space-y-4">
      {/* Barra Compacta de Origem do Cálculo (Empresa + Licitação do Kanban / Dossiê) */}
      <div className="rounded-2xl border border-hairline bg-elevated px-4 py-3 flex flex-wrap items-center gap-2.5 text-xs">
        <span className="text-[11px] font-semibold text-ink-muted uppercase tracking-wider">
          Origem:
        </span>

        <button
          type="button"
          onClick={() => {
            setOrigemTipo("AVULSO");
            setSelectedBiddingId("");
            setOrigemLabel("Cálculo Avulso");
            setValueSourceStatus("MANUAL");
          }}
          className={`h-8 px-3 rounded-lg border text-xs font-medium inline-flex items-center gap-1.5 transition-colors cursor-pointer ${
            origemTipo === "AVULSO"
              ? "border-brand bg-brand/15 text-brand-ink"
              : "border-hairline bg-surface text-ink-secondary hover:text-ink"
          }`}
        >
          <Calculator size={13} />
          Avulso
        </button>

        {savedBiddings.length > 0 && (
          <div className="flex items-center gap-1.5 w-full sm:w-auto min-w-0">
            <FolderKanban size={13} className="text-amber-400 shrink-0" />
            <select
              value={selectedBiddingId}
              onChange={(e) => handleSelectBidding(e.target.value)}
              className="h-9 sm:h-8 px-2.5 rounded-lg border border-hairline-strong bg-surface text-ink text-xs w-full min-w-0 max-w-full sm:max-w-[280px] focus:outline-none focus:border-brand"
            >
              <option value="">Selecionar licitação / dossiê do Kanban ({savedBiddings.length})...</option>
              {savedBiddings.slice(0, 30).map((b: any) => {
                const id = String(b.pncp_id || b.id);
                const val = extractBiddingValue(b);
                const lbl = `${b.uf ? `[${b.uf}] ` : ""}${String(b.objeto || b.orgao || id).slice(0, 44)}${val > 0 ? ` · ${brl(val)}` : ""}`;
                return (
                  <option key={id} value={id}>
                    {lbl}
                  </option>
                );
              })}
            </select>
          </div>
        )}

        {companies.length > 0 && (
          <div className="flex items-center gap-1.5 w-full sm:w-auto sm:ml-auto min-w-0">
            <Building2 size={13} className="text-emerald-400 shrink-0" />
            <select
              value={selectedCompanyId}
              onChange={(e) => handleSelectCompany(e.target.value)}
              className="h-9 sm:h-8 px-2.5 rounded-lg border border-hairline-strong bg-surface text-ink text-xs w-full min-w-0 max-w-full sm:max-w-[230px] focus:outline-none focus:border-brand"
            >
              <option value="">Empresa do Cofre...</option>
              {companies.map((c: any) => (
                <option key={String(c.id)} value={String(c.id)}>
                  {c.nome_fantasia || c.razao_social} {c.uf ? `(${c.uf})` : ""}
                </option>
              ))}
            </select>
          </div>
        )}
      </div>

      {/* Grid Principal: Esquerda = Calculadora Executiva | Direita = Resumo Limpo + Acordeão + Relatório A4 */}
      <div className="grid grid-cols-1 xl:grid-cols-12 gap-5 items-start">
        {/* ESQUERDA: CALCULADORA EXECUTIVA TECNOLÓGICA */}
        <div className="xl:col-span-5 rounded-3xl border border-white/15 bg-gradient-to-b from-[#0D1322] via-[#090E1A] to-[#070B14] p-5 shadow-2xl space-y-4 text-white">
          {/* Topo: Nome + Botão LIGA / DESLIGA 2027 */}
          <div className="flex items-center justify-between gap-3">
            <div className="min-w-0">
              <p className="text-[10px] font-bold uppercase tracking-[0.2em] text-amber-400/90">
                DR. LI · RTC ENGINE {ano}
              </p>
              <p className="text-xs text-slate-400 truncate" title={origemLabel}>
                {origemLabel}
              </p>
            </div>

            <button
              type="button"
              onClick={() => setModo2027Ativo((v) => !v)}
              className={`h-10 px-3.5 rounded-2xl border font-semibold text-xs inline-flex items-center gap-2 transition-all cursor-pointer shrink-0 ${
                modo2027Ativo
                  ? "bg-gradient-to-r from-[#E04400] to-amber-600 border-amber-400/60 text-white shadow-lg shadow-[#E04400]/30"
                  : "bg-white/[0.06] border-white/15 text-slate-300 hover:bg-white/[0.1]"
              }`}
              title="Ligue para simular a Reforma Tributária 2027 (CBS + IBS) ou desligue para ver o regime atual"
            >
              <Power size={14} className={modo2027Ativo ? "text-amber-100" : "text-slate-400"} />
              <span>{modo2027Ativo ? `MODO ${ano} ON` : "ATUAL (OFF)"}</span>
            </button>
          </div>

          {/* VISOR DIGITAL */}
          <div
            className={`rounded-2xl border p-4 transition-all ${
              modo2027Ativo
                ? "bg-gradient-to-br from-[#1A120D] via-[#121624] to-[#0B101B] border-amber-500/40 shadow-inner"
                : "bg-[#060A12] border-white/10"
            }`}
          >
            <div className="flex items-center justify-between text-[10px] uppercase tracking-wider">
              <span className={modo2027Ativo ? "text-amber-300 font-bold" : "text-slate-400 font-semibold"}>
                {modo2027Ativo ? `Piso Seguro Protegido (${ano})` : "Piso Atual (Antes da Reforma)"}
              </span>
              <span className="font-mono text-slate-400">
                UF {ufDestino} · Margem {margemPct}%
              </span>
            </div>

            <div className="mt-2">
              <p className="text-3xl sm:text-4xl font-bold font-mono tracking-tight tabular-nums text-white">
                {simResult ? brl(displayedStopLoss) : "R$ 0,00"}
              </p>
            </div>

            <div className="mt-3 pt-3 border-t border-white/10 grid grid-cols-2 gap-2 text-xs">
              <div>
                <p className="text-[10px] text-slate-400">Carga Tributária Efetiva</p>
                <p className="font-mono font-bold text-base tabular-nums text-amber-300">
                  {simResult ? `${displayedRate.toFixed(2)}%` : "—"}{" "}
                  {simResult && (
                    <span className="text-[11px] font-normal text-slate-400">({brl(displayedTax)})</span>
                  )}
                </p>
              </div>
              <div className="text-right">
                <p className="text-[10px] text-slate-400">Impacto da Reforma</p>
                <p
                  className={`font-mono font-bold text-base tabular-nums ${
                    !simResult
                      ? "text-slate-500"
                      : (comp?.delta_rate_pp || 0) > 0
                      ? "text-rose-400"
                      : "text-emerald-400"
                  }`}
                >
                  {simResult
                    ? `${(comp?.delta_rate_pp || 0) >= 0 ? "+" : ""}${(comp?.delta_rate_pp || 0).toFixed(2)} p.p.`
                    : "—"}
                </p>
              </div>
            </div>
          </div>

          {/* Entrada do Valor Real da Origem (sem chutes de 100k/250k) */}
          <div className="space-y-1.5">
            <div className="flex items-center justify-between gap-2">
              <span className="text-[11px] font-medium text-slate-300">
                Valor do Edital / Dossiê / Proposta (R$)
              </span>
              {valueSourceStatus === "AFERIDO" && (
                <span className="text-[10px] font-semibold px-2 py-0.5 rounded-full bg-emerald-500/15 text-emerald-300 border border-emerald-500/30">
                  Valor aferido do Dossiê
                </span>
              )}
              {valueSourceStatus === "SEM_VALOR" && (
                <span className="text-[10px] font-semibold px-2 py-0.5 rounded-full bg-amber-500/15 text-amber-300 border border-amber-500/30">
                  Informe o valor da proposta
                </span>
              )}
            </div>
            <input
              type="number"
              min="0"
              step="100"
              placeholder={
                origemTipo === "KANBAN"
                  ? "Sem valor aferido no edital — digite o valor da proposta"
                  : "Digite o valor do edital ou proposta (ex.: 185000)"
              }
              value={valorOperacao}
              onChange={(e) => {
                setValorOperacao(e.target.value);
                if (valueSourceStatus === "SEM_VALOR" && e.target.value) {
                  setValueSourceStatus("MANUAL");
                }
              }}
              className="w-full h-11 px-3.5 rounded-xl border border-white/15 bg-white/[0.05] text-white font-mono text-base font-semibold placeholder:text-slate-500 placeholder:font-sans placeholder:text-xs placeholder:font-normal focus:outline-none focus:border-amber-400"
            />
            {valueSourceStatus === "SEM_VALOR" && (
              <p className="text-[11px] text-amber-300/90 leading-snug">
                Esta licitação ainda não tem valor estimado aferido no Dossiê. Digite o valor da sua proposta acima ou{" "}
                <Link href="/captacao-oportunidades?tab=saved" className="underline font-semibold">
                  abra o Dossiê no Kanban
                </Link>
                .
              </p>
            )}
          </div>

          {/* Controles Essenciais */}
          <div className="grid grid-cols-2 gap-2.5 text-xs">
            <label className="space-y-1">
              <span className="text-[11px] text-slate-300">Regime da Empresa</span>
              <select
                value={regimeAtual}
                onChange={(e) => setRegimeAtual(e.target.value)}
                className="w-full h-9 px-2.5 rounded-xl border border-white/15 bg-[#101727] text-white focus:outline-none focus:border-amber-400"
              >
                <option value="LUCRO_PRESUMIDO">Lucro Presumido</option>
                <option value="LUCRO_REAL">Lucro Real</option>
                <option value="SIMPLES_NACIONAL">Simples Nacional</option>
              </select>
            </label>

            <label className="space-y-1">
              <span className="text-[11px] text-slate-300">Tipo de Objeto</span>
              <select
                value={tipoOperacao}
                onChange={(e) => setTipoOperacao(e.target.value)}
                className="w-full h-9 px-2.5 rounded-xl border border-white/15 bg-[#101727] text-white focus:outline-none focus:border-amber-400"
              >
                <option value="SERVICO">Serviços (ISS → IBS)</option>
                <option value="MERCADORIA">Mercadoria (ICMS → IBS)</option>
              </select>
            </label>

            <label className="space-y-1">
              <span className="text-[11px] text-slate-300">UF do Órgão</span>
              <select
                value={ufDestino}
                onChange={(e) => setUfDestino(e.target.value)}
                className="w-full h-9 px-2.5 rounded-xl border border-white/15 bg-[#101727] text-white focus:outline-none focus:border-amber-400"
              >
                {UFS.map((u) => (
                  <option key={u} value={u}>{u}</option>
                ))}
              </select>
            </label>

            <div className="space-y-1">
              <span className="text-[11px] text-slate-300 block">Margem Alvo (%)</span>
              <div className="grid grid-cols-4 gap-1">
                {["10", "15", "20", "25"].map((m) => (
                  <button
                    key={m}
                    type="button"
                    onClick={() => setMargemPct(m)}
                    className={`h-9 rounded-xl border text-[11px] font-mono font-semibold cursor-pointer transition-colors ${
                      margemPct === m
                        ? "border-amber-400/60 bg-amber-500/20 text-amber-200"
                        : "border-white/10 bg-white/[0.04] text-slate-300 hover:bg-white/[0.08]"
                    }`}
                  >
                    {m}%
                  </button>
                ))}
              </div>
            </div>
          </div>

          {/* Ajustes Fiscais Avançados (expansível) */}
          <div className="rounded-xl border border-white/10 bg-white/[0.02]">
            <button
              type="button"
              onClick={() => setShowAdvanced((v) => !v)}
              className="w-full px-3.5 py-2.5 flex items-center justify-between text-[11px] font-medium text-slate-300 hover:text-white cursor-pointer"
            >
              <span>Ajustes Fiscais (Ano {ano}, Redução LC 214, Créditos {creditosPct}%)</span>
              {showAdvanced ? <ChevronUp size={14} /> : <ChevronDown size={14} />}
            </button>

            {showAdvanced && (
              <div className="px-3.5 pb-3.5 pt-1 grid grid-cols-2 gap-2.5 text-xs border-t border-white/10">
                <label className="space-y-1">
                  <span className="text-[11px] text-slate-400">Ano de Transição</span>
                  <select
                    value={ano}
                    onChange={(e) => setAno(parseInt(e.target.value, 10))}
                    className="w-full h-9 px-2.5 rounded-xl border border-white/15 bg-[#101727] text-white"
                  >
                    {[2026, 2027, 2028, 2029, 2030, 2031, 2032, 2033].map((y) => (
                      <option key={y} value={y}>
                        {y} {y === 2027 ? "(CBS Plena)" : y === 2033 ? "(IVA Pleno)" : ""}
                      </option>
                    ))}
                  </select>
                </label>

                <label className="space-y-1">
                  <span className="text-[11px] text-slate-400">Créditos de Insumos (%)</span>
                  <input
                    type="number"
                    min="0"
                    max="80"
                    value={creditosPct}
                    onChange={(e) => setCreditosPct(e.target.value)}
                    className="w-full h-9 px-2.5 rounded-xl border border-white/15 bg-white/[0.05] text-white font-mono"
                  />
                </label>

                <label className="col-span-2 space-y-1">
                  <span className="text-[11px] text-slate-400">Classificação LC 214 (cClassTrib)</span>
                  <select
                    value={classificacaoRtc}
                    onChange={(e) => setClassificacaoRtc(e.target.value)}
                    className="w-full h-9 px-2.5 rounded-xl border border-white/15 bg-[#101727] text-white"
                  >
                    <option value="PADRAO">Integral Padrão (0% redução · CST 000)</option>
                    <option value="REDUCAO_30">Redução 30% — Engenharia / Prof. Reg. (CST 200)</option>
                    <option value="REDUCAO_60">Redução 60% — Saúde / Educação / Agro (CST 200)</option>
                    <option value="ALIQUOTA_ZERO">Alíquota Zero — Cesta Básica / SUS (CST 200)</option>
                  </select>
                </label>

                <label className="col-span-2 space-y-1">
                  <span className="text-[11px] text-slate-400">Custo Direto (opcional · R$)</span>
                  <input
                    type="number"
                    min="0"
                    step="1000"
                    placeholder="Se vazio, estima automaticamente pela margem"
                    value={custoDireto}
                    onChange={(e) => setCustoDireto(e.target.value)}
                    className="w-full h-9 px-2.5 rounded-xl border border-white/15 bg-white/[0.05] text-white font-mono"
                  />
                </label>
              </div>
            )}
          </div>

          {simError && (
            <div className="rounded-xl border border-rose-500/40 bg-rose-500/15 p-3 text-xs text-rose-200 space-y-1.5">
              <p>{simError}</p>
              {simError.toLowerCase().includes("limite") && (
                <Link
                  href="/planos"
                  className="inline-flex items-center gap-1.5 font-semibold text-amber-300 hover:underline"
                >
                  <span>Ver planos para simulações ilimitadas</span>
                  <ArrowRight size={12} />
                </Link>
              )}
            </div>
          )}

          <button
            type="button"
            onClick={() => runSimulation(true)}
            disabled={loadingSim}
            className="w-full h-12 rounded-2xl bg-gradient-to-r from-[#E04400] to-amber-600 hover:from-[#c83b00] hover:to-amber-500 text-white text-sm font-bold shadow-lg shadow-[#E04400]/25 inline-flex items-center justify-center gap-2 transition-all cursor-pointer disabled:opacity-60"
          >
            <Calculator size={16} />
            <span>{loadingSim ? "Calculando na base 2027..." : `Calcular Cenário ${ano}`}</span>
          </button>
        </div>

        {/* DIREITA: RESUMO LIMPO + DETALHAMENTO EXPANSÍVEL + GERADOR DE FOLHA A4 + HISTÓRICO EXPANSÍVEL */}
        <div className="xl:col-span-7 space-y-4">
          {/* Card 1: Resumo Executivo Limpo (apenas o essencial visível; detalhes no acordeão) */}
          <div className="rounded-2xl border border-hairline bg-elevated p-5 space-y-4">
            {!simResult ? (
              <div className="py-6 text-center space-y-1.5">
                <Calculator size={24} className="mx-auto text-amber-400/80" />
                <p className="text-sm font-semibold text-ink">
                  Selecione uma licitação do Kanban ou digite o valor na calculadora
                </p>
                <p className="text-xs text-ink-muted max-w-md mx-auto">
                  O Dr. Li compara na hora o regime atual com as regras oficiais de {ano} (LC nº 214/2025) e mostra o seu piso seguro de lance.
                </p>
              </div>
            ) : (
              <>
                {/* Veredito em 1 faixa */}
                <div
                  className={`p-3.5 rounded-xl border text-xs flex items-start gap-2.5 ${
                    risk === "ALTO"
                      ? "border-red-500/30 bg-red-500/10 text-red-700 dark:text-red-300"
                      : risk === "MODERADO"
                      ? "border-amber-500/30 bg-amber-500/10 text-amber-800 dark:text-amber-300"
                      : "border-emerald-500/30 bg-emerald-500/10 text-emerald-700 dark:text-emerald-300"
                  }`}
                >
                  {risk === "ALTO" ? (
                    <ShieldAlert size={16} className="shrink-0 mt-0.5" />
                  ) : risk === "MODERADO" ? (
                    <AlertTriangle size={16} className="shrink-0 mt-0.5" />
                  ) : (
                    <CheckCircle2 size={16} className="shrink-0 mt-0.5" />
                  )}
                  <div>
                    <p className="font-semibold">
                      {ano} · {simResult.transition_phase?.phase}
                    </p>
                    <p className="mt-0.5">{simResult.alert_message}</p>
                  </div>
                </div>

                {/* Comparativo Direto (2 números limpos) */}
                <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
                  <div className="rounded-xl border border-hairline bg-surface p-3.5">
                    <p className="text-[11px] text-ink-muted">Antes da Reforma (Hoje)</p>
                    <p className="text-lg font-bold text-ink tabular-nums mt-0.5">
                      {brl(sl.preco_minimo_atual)}
                    </p>
                    <p className="text-[11px] text-ink-muted tabular-nums">
                      Carga efetiva: {comp.legacy_effective_rate_pct.toFixed(2)}% ({brl(comp.legacy_tax_value)})
                    </p>
                  </div>
                  <div className="rounded-xl border border-brand/35 bg-brand/[0.05] p-3.5">
                    <p className="text-[11px] text-brand-ink font-semibold">
                      Piso Seguro Protegido ({ano})
                    </p>
                    <p className="text-lg font-bold text-ink tabular-nums mt-0.5">
                      {brl(sl.preco_minimo_rtc)}
                    </p>
                    <p className="text-[11px] text-ink-muted tabular-nums">
                      Carga {ano}: {comp.rtc_effective_rate_pct.toFixed(2)}% ({comp.delta_rate_pp >= 0 ? "+" : ""}
                      {comp.delta_rate_pp.toFixed(2)} p.p.)
                    </p>
                  </div>
                </div>

                {/* Acordeão Expansível: Detalhamento Técnico 2027 + Insights (fechado por padrão para não poluir) */}
                <div className="rounded-xl border border-hairline bg-surface overflow-hidden">
                  <button
                    type="button"
                    onClick={() => setShowDetails2027((v) => !v)}
                    className="w-full px-4 py-3 flex items-center justify-between text-xs font-semibold text-ink hover:bg-hover/60 transition-colors cursor-pointer"
                  >
                    <span className="inline-flex items-center gap-2">
                      <TrendingUp size={14} className="text-amber-400" />
                      <span>Ver detalhamento técnico {ano} (O que sai/entra + Insights do Dr. Li)</span>
                    </span>
                    {showDetails2027 ? <ChevronUp size={15} /> : <ChevronDown size={15} />}
                  </button>

                  {showDetails2027 && (
                    <div className="px-4 pb-4 pt-2 border-t border-hairline space-y-3">
                      {changes && (
                        <div className="grid grid-cols-1 md:grid-cols-3 gap-2.5 text-xs">
                          <div className="rounded-xl border border-rose-500/25 bg-rose-500/[0.06] p-3 space-y-1">
                            <span className="text-[10px] font-bold uppercase tracking-wider text-rose-400">
                              Sai em {ano}
                            </span>
                            <p className="font-semibold text-ink">{changes.sai?.[0]?.tributo}</p>
                            <p className="text-[11px] text-ink-muted leading-relaxed">
                              {changes.sai?.[0]?.detalhe}
                            </p>
                          </div>

                          <div className="rounded-xl border border-amber-500/30 bg-amber-500/[0.06] p-3 space-y-1">
                            <span className="text-[10px] font-bold uppercase tracking-wider text-amber-400">
                              Entra em {ano}
                            </span>
                            <p className="font-semibold text-ink">
                              CBS {brk.cbs_rate_pct}% + IBS {(brk.ibs_uf_rate_pct + brk.ibs_mun_rate_pct).toFixed(2)}%
                            </p>
                            <p className="text-[11px] text-ink-muted leading-relaxed">
                              CBS {brl(brk.cbs_value)} · IBS {brl(brk.ibs_uf_value + brk.ibs_mun_value)} · Créditos -{brl(brk.creditos_iva_value)}
                            </p>
                          </div>

                          <div className="rounded-xl border border-sky-500/25 bg-sky-500/[0.06] p-3 space-y-1">
                            <span className="text-[10px] font-bold uppercase tracking-wider text-sky-400">
                              Permanece em {ano}
                            </span>
                            <p className="font-semibold text-ink">
                              {changes.permanece?.[0]?.tributo} ({changes.permanece?.[0]?.peso_pct}%)
                            </p>
                            <p className="text-[11px] text-ink-muted leading-relaxed">
                              {changes.permanece?.[0]?.detalhe}
                            </p>
                          </div>
                        </div>
                      )}

                      {Array.isArray(simResult.insights) && simResult.insights.length > 0 && (
                        <ul className="space-y-1.5 text-xs text-ink-secondary pt-1">
                          {simResult.insights.map((ins: string, i: number) => (
                            <li key={i} className="flex items-start gap-2">
                              <CheckCircle2 size={13} className="text-amber-400 shrink-0 mt-0.5" />
                              <span>{ins}</span>
                            </li>
                          ))}
                        </ul>
                      )}
                    </div>
                  )}
                </div>
              </>
            )}
          </div>

          {/* Card 2: Gerador Limpo de Relatório A4 + Histórico Expansível */}
          <div className="rounded-2xl border border-brand/30 bg-elevated p-5 space-y-4">
            <div className="flex flex-wrap items-center justify-between gap-2">
              <div>
                <h3 className="text-sm sm:text-base font-bold text-ink flex items-center gap-2">
                  <FileCheck2 size={16} className="text-[#E04400]" />
                  <span>Relatório Completo A4 · Dr. Li</span>
                </h3>
                <p className="text-xs text-ink-muted mt-0.5">
                  Abre a folha A4 completa com memória de cálculo, comparativo de regimes e artigos literais — pronta para baixar ou enviar no WhatsApp.
                </p>
              </div>
            </div>

            {/* Seletor de Tipo (2 pílulas limpas) */}
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-2.5 text-xs">
              <button
                type="button"
                onClick={() => setReportMode("CHECKUP_PRE_PREGAO")}
                className={`p-3 rounded-xl border text-left transition-all cursor-pointer ${
                  reportMode === "CHECKUP_PRE_PREGAO"
                    ? "border-brand bg-brand/12 text-ink"
                    : "border-hairline bg-surface text-ink-secondary hover:border-hairline-strong"
                }`}
              >
                <p className="font-semibold">Check-up de Lance Seguro (Pré-Pregão)</p>
                <p className="text-[11px] text-ink-muted mt-0.5">
                  Piso Stop-Loss {ano} + detalhamento técnico completo em folha A4.
                </p>
              </button>

              <button
                type="button"
                onClick={() => setReportMode("REEQUILIBRIO_ART124")}
                className={`p-3 rounded-xl border text-left transition-all cursor-pointer ${
                  reportMode === "REEQUILIBRIO_ART124"
                    ? "border-brand bg-brand/12 text-ink"
                    : "border-hairline bg-surface text-ink-secondary hover:border-hairline-strong"
                }`}
              >
                <p className="font-semibold">Requerimento de Reequilíbrio (Art. 124)</p>
                <p className="text-[11px] text-ink-muted mt-0.5">
                  Minuta jurídica pronta para protocolo em contrato vigente + memória CBS/IBS.
                </p>
              </button>
            </div>

            {/* Campos de identificação recolhíveis (já vêm preenchidos pelo Kanban!) */}
            <div className="rounded-xl border border-hairline bg-surface overflow-hidden">
              <button
                type="button"
                onClick={() => setShowEditReportMeta((v) => !v)}
                className="w-full px-3.5 py-2.5 flex items-center justify-between text-[11px] font-medium text-ink-secondary hover:text-ink cursor-pointer"
              >
                <span className="truncate">
                  Identificação na folha A4:{" "}
                  <strong className="text-ink">
                    {orgaoContratante || "Órgão não informado"} · {numeroContrato || "Edital/Contrato"}
                  </strong>
                </span>
                {showEditReportMeta ? <ChevronUp size={14} /> : <ChevronDown size={14} />}
              </button>
              {showEditReportMeta && (
                <div className="px-3.5 pb-3.5 pt-2 border-t border-hairline grid grid-cols-1 sm:grid-cols-3 gap-2 text-xs">
                  <input
                    type="text"
                    value={orgaoContratante}
                    onChange={(e) => setOrgaoContratante(e.target.value)}
                    placeholder="Órgão contratante"
                    className="h-9 px-3 rounded-xl border border-hairline-strong bg-elevated text-ink focus:outline-none focus:border-brand"
                  />
                  <input
                    type="text"
                    value={numeroContrato}
                    onChange={(e) => setNumeroContrato(e.target.value)}
                    placeholder="Nº Edital / Contrato"
                    className="h-9 px-3 rounded-xl border border-hairline-strong bg-elevated text-ink focus:outline-none focus:border-brand"
                  />
                  <input
                    type="text"
                    value={objetoContrato}
                    onChange={(e) => setObjetoContrato(e.target.value)}
                    placeholder="Objeto resumido"
                    className="h-9 px-3 rounded-xl border border-hairline-strong bg-elevated text-ink focus:outline-none focus:border-brand"
                  />
                </div>
              )}
            </div>

            {reportError && (
              <div className="rounded-xl border border-rose-500/40 bg-rose-500/10 p-3 text-xs text-rose-300 flex flex-wrap items-center justify-between gap-2">
                <span>{reportError}</span>
                {reportError.toLowerCase().includes("limite") && (
                  <Link href="/planos" className="inline-flex items-center gap-1 font-semibold text-amber-300 hover:underline">
                    <span>Conhecer Planos</span>
                    <ArrowRight size={12} />
                  </Link>
                )}
              </div>
            )}

            <div className="flex flex-wrap items-center justify-between gap-3">
              <button
                type="button"
                onClick={handleGenerateReport}
                disabled={loadingReport}
                className="h-10 px-5 rounded-xl bg-brand hover:bg-brand-hover text-white text-xs font-semibold inline-flex items-center gap-2 transition-colors cursor-pointer disabled:opacity-60"
              >
                <FileCheck2 size={15} />
                <span>
                  {loadingReport
                    ? "Dr. Li montando folha A4..."
                    : reportMode === "REEQUILIBRIO_ART124"
                    ? "Gerar Folha A4 · Reequilíbrio Art. 124"
                    : "Gerar Folha A4 · Relatório Completo"}
                </span>
              </button>

              {!quota?.is_unlimited && (
                <span className="text-[11px] text-ink-muted">
                  Restam <strong className="text-ink">{quota?.report_remaining ?? 3}</strong> de{" "}
                  {quota?.report_limit ?? 3} relatórios A4 ·{" "}
                  <Link href="/planos" className="text-brand-ink font-semibold hover:underline">
                    Ver Planos
                  </Link>
                </span>
              )}
            </div>

            {/* Histórico Expansível de Relatórios Gerados */}
            <div className="rounded-xl border border-hairline bg-surface overflow-hidden">
              <button
                type="button"
                onClick={() => setShowHistory((v) => !v)}
                className="w-full px-3.5 py-2.5 flex items-center justify-between text-xs font-semibold text-ink-secondary hover:text-ink cursor-pointer"
              >
                <span className="inline-flex items-center gap-2">
                  <History size={14} className="text-amber-400" />
                  <span>Histórico de Relatórios A4 ({calcReports.length})</span>
                </span>
                {showHistory ? <ChevronUp size={14} /> : <ChevronDown size={14} />}
              </button>

              {showHistory && (
                <div className="px-3.5 pb-3.5 pt-2 border-t border-hairline space-y-2">
                  {calcReports.length === 0 ? (
                    <p className="text-xs text-ink-muted py-2">
                      Nenhum relatório gerado ainda. Clique no botão acima para abrir sua primeira folha A4.
                    </p>
                  ) : (
                    calcReports.slice(0, 8).map((rep) => (
                      <div
                        key={rep.id}
                        className="rounded-lg border border-hairline bg-elevated p-2.5 flex items-center justify-between gap-2 text-xs"
                      >
                        <div className="min-w-0">
                          <p className="font-semibold text-ink truncate">{rep.title}</p>
                          <p className="text-[10px] text-ink-muted truncate">{rep.summary}</p>
                        </div>
                        {rep.metadata?.report_text && (
                          <button
                            type="button"
                            onClick={() =>
                              setA4ModalDoc({
                                title: rep.title,
                                text: rep.metadata?.report_text,
                                whatsapp: rep.metadata?.whatsapp_text,
                              })
                            }
                            className="h-7 px-2.5 rounded-lg bg-brand/15 hover:bg-brand/25 text-brand-ink text-[11px] font-semibold shrink-0 cursor-pointer"
                          >
                            Abrir Folha A4
                          </button>
                        )}
                      </div>
                    ))
                  )}
                </div>
              )}
            </div>
          </div>
        </div>
      </div>

      {/* Selos Exclusivos em SVG */}
      <DrLiCredibilitySeals />

      {/* MODAL FOLHA A4 VISUAL (Baixar PDF A4 ou Enviar pelo WhatsApp) */}
      {a4ModalDoc && (
        <div className="fixed inset-0 z-50 bg-black/75 backdrop-blur-sm flex items-center justify-center p-3 sm:p-6">
          <div className="w-full max-w-4xl rounded-2xl border border-white/15 bg-[#0D1322] shadow-2xl overflow-hidden flex flex-col max-h-[90vh]">
            {/* Barra de ações do Modal A4 */}
            <div className="px-5 py-3.5 border-b border-white/10 flex flex-wrap items-center justify-between gap-3 bg-[#090E1A]">
              <div className="flex items-center gap-2.5 min-w-0">
                <img
                  src="/blog/dr-li-avatar.jpg"
                  alt="Dr. Li"
                  className="w-8 h-8 rounded-full object-cover border border-amber-500/40 shrink-0"
                />
                <div className="min-w-0">
                  <p className="text-xs font-bold text-white truncate">{a4ModalDoc.title}</p>
                  <p className="text-[10px] text-slate-400">
                    Folha A4 Oficial · Escritório do Dr. Li (salva no histórico)
                  </p>
                </div>
              </div>

              <div className="flex flex-wrap items-center gap-2">
                <button
                  type="button"
                  onClick={() => handlePrintA4(a4ModalDoc.title, a4ModalDoc.text)}
                  className="h-9 px-3.5 rounded-xl bg-[#E04400] hover:bg-[#c83b00] text-white text-xs font-semibold inline-flex items-center gap-1.5 cursor-pointer"
                >
                  <Printer size={13} />
                  <span>Baixar PDF A4</span>
                </button>
                {a4ModalDoc.whatsapp && (
                  <a
                    href={`https://wa.me/?text=${encodeURIComponent(a4ModalDoc.whatsapp)}`}
                    target="_blank"
                    rel="noopener noreferrer"
                    className="h-9 px-3.5 rounded-xl bg-emerald-600 hover:bg-emerald-500 text-white text-xs font-semibold inline-flex items-center gap-1.5"
                  >
                    <MessageCircle size={13} />
                    <span>Enviar no WhatsApp</span>
                  </a>
                )}
                <button
                  type="button"
                  onClick={() => handleCopyText(a4ModalDoc.text)}
                  className="h-9 px-3 rounded-xl border border-white/15 bg-white/5 hover:bg-white/10 text-xs text-slate-200 inline-flex items-center gap-1.5 cursor-pointer"
                >
                  {copiedReport ? <Check size={13} className="text-emerald-400" /> : <Copy size={13} />}
                  <span>{copiedReport ? "Copiado" : "Copiar"}</span>
                </button>
                <button
                  type="button"
                  onClick={() => setA4ModalDoc(null)}
                  className="w-9 h-9 rounded-xl hover:bg-white/10 flex items-center justify-center text-slate-400 hover:text-white cursor-pointer"
                >
                  <X size={16} />
                </button>
              </div>
            </div>

            {/* Folha A4 Branca Real */}
            <div className="p-4 sm:p-6 overflow-y-auto flex-1 bg-slate-900/70">
              <div className="max-w-[760px] mx-auto bg-white text-slate-900 rounded-md shadow-xl p-6 sm:p-10 space-y-5">
                <div className="flex flex-wrap items-center justify-between gap-3 border-b-2 border-[#E04400] pb-4">
                  <div>
                    <p className="text-sm font-extrabold text-slate-900">
                      Dr. Li · Escritório Jurídico &amp; Tributário (Prospect-On)
                    </p>
                    <p className="text-[11px] text-slate-500">{a4ModalDoc.title}</p>
                  </div>
                  <span className="text-[10px] font-bold px-2.5 py-1 rounded-full bg-orange-50 text-orange-800 border border-orange-200">
                    Base Verificada · LC 214/2025 &amp; Lei 14.133/2021
                  </span>
                </div>

                <pre className="text-[12px] text-slate-800 whitespace-pre-wrap font-sans leading-relaxed">
                  {a4ModalDoc.text}
                </pre>

                {Array.isArray(a4ModalDoc.cited_articles) && a4ModalDoc.cited_articles.length > 0 && (
                  <div className="pt-3 border-t border-slate-200 flex flex-wrap items-center gap-2">
                    <span className="text-[11px] font-semibold text-slate-500">Fontes oficiais citadas:</span>
                    {a4ModalDoc.cited_articles.map((a: any) => (
                      <a
                        key={`${a.norm_short}-${a.article}`}
                        href={a.source_url}
                        target="_blank"
                        rel="noopener noreferrer"
                        className="inline-flex items-center gap-1 px-2.5 py-0.5 rounded-full bg-orange-50 border border-orange-200 text-orange-800 text-[11px] font-medium hover:underline"
                      >
                        <span>{a.label}</span>
                        <ExternalLink size={10} />
                      </a>
                    ))}
                  </div>
                )}
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
