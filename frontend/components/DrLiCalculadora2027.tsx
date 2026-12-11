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
  Crown,
  ExternalLink,
  FileCheck2,
  FolderKanban,
  MessageCircle,
  Power,
  Printer,
  ShieldAlert,
  Sparkles,
  TrendingUp,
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

  // Origem vinculada (Avulso | Kanban | Empresa)
  const [origemTipo, setOrigemTipo] = useState<"AVULSO" | "KANBAN" | "DOSSIE">("AVULSO");
  const [savedBiddings, setSavedBiddings] = useState<any[]>([]);
  const [companies, setCompanies] = useState<any[]>([]);
  const [selectedBiddingId, setSelectedBiddingId] = useState("");
  const [selectedCompanyId, setSelectedCompanyId] = useState("");
  const [origemLabel, setOrigemLabel] = useState("Simulação Avulsa");

  // Parâmetros da calculadora
  const [valorOperacao, setValorOperacao] = useState("250000");
  const [custoDireto, setCustoDireto] = useState("");
  const [ufDestino, setUfDestino] = useState("SP");
  const [ano, setAno] = useState(2027);
  const [regimeAtual, setRegimeAtual] = useState("LUCRO_PRESUMIDO");
  const [tipoOperacao, setTipoOperacao] = useState("SERVICO");
  const [classificacaoRtc, setClassificacaoRtc] = useState("PADRAO");
  const [creditosPct, setCreditosPct] = useState("15");
  const [margemPct, setMargemPct] = useState("15");
  const [showAdvanced, setShowAdvanced] = useState(false);

  // Dados complementares para o Check-up / Reequilíbrio A4
  const [reportMode, setReportMode] = useState<"CHECKUP_PRE_PREGAO" | "REEQUILIBRIO_ART124">(defaultReportMode);
  const [orgaoContratante, setOrgaoContratante] = useState("");
  const [numeroContrato, setNumeroContrato] = useState("");
  const [objetoContrato, setObjetoContrato] = useState("");
  const [empresaNome, setEmpresaNome] = useState("");
  const [empresaCnpj, setEmpresaCnpj] = useState("");
  const [observacoes, setObservacoes] = useState("");

  // Resultados
  const [simResult, setSimResult] = useState<any>(null);
  const [loadingSim, setLoadingSim] = useState(false);
  const [simError, setSimError] = useState("");

  const [reportResult, setReportResult] = useState<any>(null);
  const [loadingReport, setLoadingReport] = useState(false);
  const [reportError, setReportError] = useState("");
  const [copiedReport, setCopiedReport] = useState(false);

  // Carrega empresas do Cofre e licitações do Kanban para vínculo rápido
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

  const runSimulation = async (countQuota: boolean) => {
    setLoadingSim(true);
    setSimError("");
    try {
      const res = await api.simulateRtcTax({
        valor_operacao: parseFloat(valorOperacao) || 0,
        custo_direto: parseFloat(custoDireto) || 0,
        uf_destino: ufDestino,
        ano,
        regime_atual: regimeAtual,
        tipo_operacao: tipoOperacao,
        classificacao_rtc: classificacaoRtc,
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

  // Pré-cálculo inicial silencioso (não consome cota do usuário até ele clicar em Calcular)
  useEffect(() => {
    runSimulation(false);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  const handleSelectCompany = (cid: string) => {
    setSelectedCompanyId(cid);
    const comp = companies.find((c) => String(c.id) === cid);
    if (!comp) return;
    setEmpresaNome(comp.razao_social || comp.nome_fantasia || "");
    setEmpresaCnpj(comp.cnpj || "");
    if (comp.uf && UFS.includes(String(comp.uf).toUpperCase())) {
      setUfDestino(String(comp.uf).toUpperCase());
    }
    const inferred = inferClassFromText(`${comp.cnae_principal || ""} ${comp.atividade_principal || ""}`);
    setClassificacaoRtc(inferred);
  };

  const handleSelectBidding = (bidId: string) => {
    setSelectedBiddingId(bidId);
    const b = savedBiddings.find((item) => String(item.pncp_id || item.id) === bidId);
    if (!b) return;
    setOrigemTipo("KANBAN");
    const title = b.objeto || b.title || b.orgao || "Licitação do Kanban";
    setOrigemLabel(String(title).slice(0, 70));
    setOrgaoContratante(b.orgao || b.orgao_nome || "");
    setNumeroContrato(b.numero_edital || b.pncp_id || "");
    setObjetoContrato(b.objeto || b.title || "");
    const val = Number(b.valor_estimado || b.valor_total || b.bid_value || 0);
    if (val > 0) setValorOperacao(String(Math.round(val)));
    const uf = String(b.uf || b.estado || "").toUpperCase();
    if (uf && UFS.includes(uf)) setUfDestino(uf);
    const objLower = String(b.objeto || b.title || "").toLowerCase();
    setTipoOperacao(
      objLower.includes("aquisição") || objLower.includes("aquisicao") || objLower.includes("fornecimento") || objLower.includes("material")
        ? "MERCADORIA"
        : "SERVICO"
    );
    setClassificacaoRtc(inferClassFromText(objLower));
  };

  const handleGenerateReport = async () => {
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
        valor_operacao: parseFloat(valorOperacao) || 0,
        custo_direto: parseFloat(custoDireto) || 0,
        uf_destino: ufDestino,
        ano,
        regime_atual: regimeAtual,
        tipo_operacao: tipoOperacao,
        classificacao_rtc: classificacaoRtc,
        creditos_insumos_pct: parseFloat(creditosPct) || 0,
        margem_desejada_pct: parseFloat(margemPct) || 15,
        observacoes: observacoes.trim(),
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
      setReportResult(data);
      if (data?.simulation) setSimResult(data.simulation);
      if (data?.quota && onQuotaUpdate) onQuotaUpdate(data.quota);
    } catch {
      setReportError("Falha de conexão ao gerar o Relatório A4 do Dr. Li.");
    } finally {
      setLoadingReport(false);
    }
  };

  const handlePrintA4 = () => {
    if (!reportResult?.report_text) return;
    const w = window.open("", "_blank", "width=880,height=980");
    if (!w) return;
    const safeTitle = String(reportResult.report_title || "Relatório A4 · Dr. Li").replace(/</g, "&lt;");
    const safeBody = String(reportResult.report_text || "").replace(/</g, "&lt;");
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

  const handleCopyReport = async () => {
    if (!reportResult?.report_text) return;
    try {
      await navigator.clipboard.writeText(reportResult.report_text);
      setCopiedReport(true);
      setTimeout(() => setCopiedReport(false), 2500);
    } catch {}
  };

  const handleSendWhatsApp = () => {
    const text =
      reportResult?.whatsapp_text ||
      `*Dr. Li · Calculadora 2027 (Prospect-On)*\nValor: ${brl(parseFloat(valorOperacao) || 0)} (${ufDestino})\nPiso Seguro 2027: ${brl(simResult?.stop_loss?.preco_minimo_rtc || 0)}`;
    window.open(`https://wa.me/?text=${encodeURIComponent(text)}`, "_blank", "noopener,noreferrer");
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

  return (
    <div className="space-y-5">
      {/* Caixa de Apresentação da Ferramenta com Logomarca + Resumo + Cota do Trial */}
      <div className="rounded-2xl border border-hairline bg-elevated p-5 space-y-4">
        <div className="flex flex-col lg:flex-row lg:items-center justify-between gap-4">
          <div className="flex items-start gap-4">
            <img
              src="/dr-li/logo-calculadora-2027.webp"
              alt="Logomarca Calculadora 2027 · Dr. Li"
              className="w-16 h-16 rounded-2xl border border-amber-500/30 shadow-lg shadow-[#E04400]/15 shrink-0 object-cover"
            />
            <div className="space-y-1">
              <div className="flex flex-wrap items-center gap-2">
                <span className="inline-flex items-center gap-1 px-2.5 py-0.5 rounded-full bg-[#E04400]/15 border border-[#E04400]/35 text-[10px] font-bold uppercase tracking-wider text-amber-300">
                  Ferramenta Oficial · Dr. Li
                </span>
                <span className="text-[11px] text-ink-muted">
                  Motor LC nº 214/2025 · Receita Federal (MIT)
                </span>
              </div>
              <h2 className="text-lg sm:text-xl font-bold text-ink tracking-tight">
                Calculadora 2027 · Dr. Li
              </h2>
              <p className="text-xs text-ink-secondary max-w-2xl leading-relaxed">
                Ligue ou desligue o <strong>Modo 2027</strong> para comparar em segundos o fim do PIS/COFINS e a entrada da CBS + IBS nas suas licitações. Descubra seu <strong>piso seguro de lance (Stop-Loss)</strong> vinculado à empresa ou ao edital e gere o <strong>Check-up completo em PDF A4</strong> pronto para baixar ou enviar no WhatsApp.
              </p>
            </div>
          </div>

          {/* Barra de Cota do Teste de 15 dias + Link para Planos */}
          <div className="rounded-xl border border-amber-500/25 bg-[#0B101B] p-3.5 min-w-[270px] space-y-2.5 shrink-0">
            {quota?.is_unlimited ? (
              <div className="flex items-center justify-between gap-2 text-xs">
                <span className="inline-flex items-center gap-1.5 font-semibold text-emerald-400">
                  <Crown size={14} />
                  Acesso Ilimitado Ativo
                </span>
                <span className="text-[10px] uppercase tracking-wider px-2 py-0.5 rounded-full bg-emerald-500/15 text-emerald-300 font-semibold">
                  {quota.plan_tier}
                </span>
              </div>
            ) : (
              <>
                <div className="flex items-center justify-between text-[11px]">
                  <span className="font-semibold text-amber-300">Teste Grátis (15 dias)</span>
                  <Link
                    href="/planos"
                    className="inline-flex items-center gap-1 font-semibold text-[#ff7033] hover:text-amber-300 transition-colors"
                  >
                    <span>Ver Planos</span>
                    <ArrowRight size={11} />
                  </Link>
                </div>
                <div className="grid grid-cols-2 gap-2 text-[11px]">
                  <div className="rounded-lg bg-white/[0.04] border border-white/10 px-2.5 py-1.5">
                    <p className="text-slate-400 text-[10px]">Simulações</p>
                    <p className="font-bold text-white tabular-nums">
                      {quota?.sim_remaining ?? 10} <span className="text-slate-400 font-normal">/ {quota?.sim_limit ?? 10}</span>
                    </p>
                  </div>
                  <div className="rounded-lg bg-white/[0.04] border border-white/10 px-2.5 py-1.5">
                    <p className="text-slate-400 text-[10px]">Relatórios A4</p>
                    <p className="font-bold text-white tabular-nums">
                      {quota?.report_remaining ?? 3} <span className="text-slate-400 font-normal">/ {quota?.report_limit ?? 3}</span>
                    </p>
                  </div>
                </div>
              </>
            )}
            <Link
              href="/planos"
              className="w-full h-8 px-3 rounded-lg bg-[#E04400]/20 hover:bg-[#E04400]/30 border border-[#E04400]/40 text-amber-200 text-[11px] font-semibold inline-flex items-center justify-center gap-1.5 transition-colors"
            >
              <Sparkles size={12} />
              <span>Liberar simulações e PDFs A4 ilimitados</span>
            </Link>
          </div>
        </div>

        {/* Conector de Origem: Avulso | Kanban | Empresa do Cofre */}
        <div className="pt-3 border-t border-hairline flex flex-wrap items-center gap-2.5 text-xs">
          <span className="text-[11px] font-semibold text-ink-muted uppercase tracking-wider">
            Origem do Cálculo:
          </span>

          <button
            type="button"
            onClick={() => {
              setOrigemTipo("AVULSO");
              setSelectedBiddingId("");
              setOrigemLabel("Simulação Avulsa");
            }}
            className={`h-8 px-3 rounded-lg border text-xs font-medium inline-flex items-center gap-1.5 transition-colors cursor-pointer ${
              origemTipo === "AVULSO"
                ? "border-brand bg-brand/15 text-brand-ink"
                : "border-hairline bg-surface text-ink-secondary hover:text-ink"
            }`}
          >
            <Calculator size={13} />
            Cálculo Avulso
          </button>

          {savedBiddings.length > 0 && (
            <div className="inline-flex items-center gap-1.5">
              <FolderKanban size={13} className="text-amber-400" />
              <select
                value={selectedBiddingId}
                onChange={(e) => handleSelectBidding(e.target.value)}
                className="h-8 px-2.5 rounded-lg border border-hairline-strong bg-surface text-ink text-xs max-w-[260px] focus:outline-none focus:border-brand"
              >
                <option value="">Puxar licitação do Kanban ({savedBiddings.length})...</option>
                {savedBiddings.slice(0, 30).map((b: any) => {
                  const id = String(b.pncp_id || b.id);
                  const lbl = `${b.uf ? `[${b.uf}] ` : ""}${String(b.objeto || b.orgao || id).slice(0, 48)}`;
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
            <div className="inline-flex items-center gap-1.5 ml-auto">
              <Building2 size={13} className="text-emerald-400" />
              <select
                value={selectedCompanyId}
                onChange={(e) => handleSelectCompany(e.target.value)}
                className="h-8 px-2.5 rounded-lg border border-hairline-strong bg-surface text-ink text-xs max-w-[240px] focus:outline-none focus:border-brand"
              >
                <option value="">Vincular empresa do Cofre...</option>
                {companies.map((c: any) => (
                  <option key={String(c.id)} value={String(c.id)}>
                    {c.nome_fantasia || c.razao_social} {c.uf ? `(${c.uf})` : ""}
                  </option>
                ))}
              </select>
            </div>
          )}
        </div>
      </div>

      {/* Grid Principal: Esquerda = Calculadora Executiva Tecnológica | Direita = Insights + Check-up A4 */}
      <div className="grid grid-cols-1 xl:grid-cols-12 gap-5 items-start">
        {/* ESQUERDA: A CALCULADORA EXECUTIVA TECNOLÓGICA */}
        <div className="xl:col-span-5 rounded-3xl border border-white/15 bg-gradient-to-b from-[#0D1322] via-[#090E1A] to-[#070B14] p-5 shadow-2xl space-y-4 text-white">
          {/* Topo da Calculadora: Nome + Botão LIGA / DESLIGA 2027 */}
          <div className="flex items-center justify-between gap-3">
            <div>
              <p className="text-[10px] font-bold uppercase tracking-[0.2em] text-amber-400/90">
                DR. LI · RTC ENGINE 2027
              </p>
              <p className="text-xs text-slate-400 truncate max-w-[190px]" title={origemLabel}>
                {origemLabel}
              </p>
            </div>

            {/* Interruptor Tátil Liga/Desliga Reforma 2027 */}
            <button
              type="button"
              onClick={() => setModo2027Ativo((v) => !v)}
              className={`h-10 px-3.5 rounded-2xl border font-semibold text-xs inline-flex items-center gap-2 transition-all cursor-pointer ${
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

          {/* VISOR DIGITAL PRINCIPAL */}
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

            <div className="mt-2 flex items-baseline justify-between gap-2">
              <p className="text-3xl sm:text-4xl font-bold font-mono tracking-tight tabular-nums text-white">
                {brl(displayedStopLoss)}
              </p>
            </div>

            <div className="mt-3 pt-3 border-t border-white/10 grid grid-cols-2 gap-2 text-xs">
              <div>
                <p className="text-[10px] text-slate-400">Carga Tributária Efetiva</p>
                <p className="font-mono font-bold text-base tabular-nums text-amber-300">
                  {displayedRate.toFixed(2)}%{" "}
                  <span className="text-[11px] font-normal text-slate-400">({brl(displayedTax)})</span>
                </p>
              </div>
              <div className="text-right">
                <p className="text-[10px] text-slate-400">Impacto da Reforma</p>
                <p
                  className={`font-mono font-bold text-base tabular-nums ${
                    (comp?.delta_rate_pp || 0) > 0 ? "text-rose-400" : "text-emerald-400"
                  }`}
                >
                  {(comp?.delta_rate_pp || 0) >= 0 ? "+" : ""}
                  {(comp?.delta_rate_pp || 0).toFixed(2)} p.p.
                </p>
              </div>
            </div>
          </div>

          {/* Entrada do Valor + Teclas Rápidas */}
          <div className="space-y-2">
            <label className="block space-y-1">
              <span className="text-[11px] font-medium text-slate-300">
                Valor do Edital, Lance ou Contrato (R$)
              </span>
              <input
                type="number"
                min="0"
                step="1000"
                value={valorOperacao}
                onChange={(e) => setValorOperacao(e.target.value)}
                className="w-full h-11 px-3.5 rounded-xl border border-white/15 bg-white/[0.05] text-white font-mono text-base font-semibold focus:outline-none focus:border-amber-400"
              />
            </label>

            <div className="grid grid-cols-4 gap-1.5">
              {[
                { label: "R$ 100k", val: "100000" },
                { label: "R$ 250k", val: "250000" },
                { label: "R$ 500k", val: "500000" },
                { label: "R$ 1M", val: "1000000" },
              ].map((k) => (
                <button
                  key={k.label}
                  type="button"
                  onClick={() => setValorOperacao(k.val)}
                  className={`h-8 rounded-xl border text-[11px] font-mono font-semibold transition-colors cursor-pointer ${
                    valorOperacao === k.val
                      ? "border-amber-400/60 bg-amber-500/20 text-amber-200"
                      : "border-white/10 bg-white/[0.04] hover:bg-white/[0.08] text-slate-300"
                  }`}
                >
                  {k.label}
                </button>
              ))}
            </div>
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

          {/* Ajustes Fiscais Avançados (recolhível para manter simplicidade) */}
          <div className="rounded-xl border border-white/10 bg-white/[0.02]">
            <button
              type="button"
              onClick={() => setShowAdvanced((v) => !v)}
              className="w-full px-3.5 py-2.5 flex items-center justify-between text-[11px] font-medium text-slate-300 hover:text-white cursor-pointer"
            >
              <span>Ajustes Avançados (Ano {ano}, Redução LC 214, Créditos {creditosPct}%)</span>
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
                  <span className="text-[11px] text-slate-400">Classificação Tributária (cClassTrib · LC 214)</span>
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
                  <span className="text-[11px] text-slate-400">Custo Direto da Obra/Serviço (opcional · R$)</span>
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
            <div className="rounded-xl border border-rose-500/40 bg-rose-500/15 p-3 text-xs text-rose-200 space-y-2">
              <p>{simError}</p>
              <Link
                href="/planos"
                className="inline-flex items-center gap-1.5 font-semibold text-amber-300 hover:underline"
              >
                <span>Ver planos para continuar simulando</span>
                <ArrowRight size={12} />
              </Link>
            </div>
          )}

          {/* Botão Principal de Cálculo (consome 1 simulação da cota no trial) */}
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

        {/* DIREITA: O QUE MUDA EM 2027 + INSIGHTS + CHECK-UP A4 DO DR. LI */}
        <div className="xl:col-span-7 space-y-4">
          {/* Card 1: O que SAI, o que ENTRA e o que PERMANECE em 2027 */}
          {simResult && comp && brk && sl && (
            <div className="rounded-2xl border border-hairline bg-elevated p-5 space-y-4">
              {/* Alerta de Risco */}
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

              {/* 3 Colunas: SAI / ENTRA / FICA */}
              {changes && (
                <div className="grid grid-cols-1 md:grid-cols-3 gap-3 text-xs">
                  <div className="rounded-xl border border-rose-500/25 bg-rose-500/[0.06] p-3.5 space-y-1">
                    <span className="text-[10px] font-bold uppercase tracking-wider text-rose-400">
                      Sai em {ano}
                    </span>
                    <p className="font-semibold text-ink">
                      {changes.sai?.[0]?.tributo} ({changes.sai?.[0]?.status})
                    </p>
                    <p className="text-[11px] text-ink-muted leading-relaxed">
                      {changes.sai?.[0]?.detalhe}
                    </p>
                  </div>

                  <div className="rounded-xl border border-amber-500/30 bg-amber-500/[0.06] p-3.5 space-y-1">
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

                  <div className="rounded-xl border border-sky-500/25 bg-sky-500/[0.06] p-3.5 space-y-1">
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

              {/* Insights Estratégicos do Dr. Li */}
              {Array.isArray(simResult.insights) && simResult.insights.length > 0 && (
                <div className="rounded-xl border border-hairline bg-surface p-4 space-y-2">
                  <div className="flex items-center gap-1.5 text-xs font-semibold text-ink">
                    <TrendingUp size={14} className="text-amber-400" />
                    <span>Insights Estratégicos do Dr. Li para Licitação &amp; Empresa</span>
                  </div>
                  <ul className="space-y-1.5 text-xs text-ink-secondary">
                    {simResult.insights.map((ins: string, i: number) => (
                      <li key={i} className="flex items-start gap-2">
                        <CheckCircle2 size={13} className="text-amber-400 shrink-0 mt-0.5" />
                        <span>{ins}</span>
                      </li>
                    ))}
                  </ul>
                </div>
              )}
            </div>
          )}

          {/* Card 2: CHECK-UP COMPLETO A4 DO DR. LI (PRÉ-PREGÃO OU REEQUILÍBRIO ART. 124) */}
          <div className="rounded-2xl border border-brand/30 bg-elevated p-5 space-y-4">
            <div className="flex flex-wrap items-center justify-between gap-2">
              <div>
                <h3 className="text-sm sm:text-base font-bold text-ink flex items-center gap-2">
                  <FileCheck2 size={16} className="text-[#E04400]" />
                  <span>Check-up Completo &amp; Relatório A4 · Dr. Li</span>
                </h3>
                <p className="text-xs text-ink-muted mt-0.5">
                  O Dr. Li cruza este cálculo com os artigos literais do Código Licitatório e monta o arquivo A4 pronto para baixar ou enviar no WhatsApp.
                </p>
              </div>
            </div>

            {/* Escolha do Modo do Documento A4 */}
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
                  Piso Stop-Loss 2027 + comparativo de regimes + parecer técnico A4.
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

            {/* Campos de identificação para o A4 */}
            <div className="grid grid-cols-1 sm:grid-cols-3 gap-2.5 text-xs">
              <input
                type="text"
                value={orgaoContratante}
                onChange={(e) => setOrgaoContratante(e.target.value)}
                placeholder="Órgão contratante (ex.: Prefeitura de SP)"
                className="h-9 px-3 rounded-xl border border-hairline-strong bg-surface text-ink focus:outline-none focus:border-brand"
              />
              <input
                type="text"
                value={numeroContrato}
                onChange={(e) => setNumeroContrato(e.target.value)}
                placeholder="Nº do Edital ou Contrato"
                className="h-9 px-3 rounded-xl border border-hairline-strong bg-surface text-ink focus:outline-none focus:border-brand"
              />
              <input
                type="text"
                value={objetoContrato}
                onChange={(e) => setObjetoContrato(e.target.value)}
                placeholder="Objeto resumido"
                className="h-9 px-3 rounded-xl border border-hairline-strong bg-surface text-ink focus:outline-none focus:border-brand"
              />
            </div>

            {reportError && (
              <div className="rounded-xl border border-rose-500/40 bg-rose-500/10 p-3 text-xs text-rose-300 flex flex-wrap items-center justify-between gap-2">
                <span>{reportError}</span>
                <Link
                  href="/planos"
                  className="inline-flex items-center gap-1 font-semibold text-amber-300 hover:underline"
                >
                  <span>Conhecer Planos</span>
                  <ArrowRight size={12} />
                </Link>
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
                    ? "Dr. Li elaborando documento A4..."
                    : reportMode === "REEQUILIBRIO_ART124"
                    ? "Gerar Requerimento A4 + Memória de Cálculo"
                    : "Gerar Check-up Completo A4 · Dr. Li"}
                </span>
              </button>

              {!quota?.is_unlimited && (
                <span className="text-[11px] text-ink-muted">
                  Restam <strong className="text-ink">{quota?.report_remaining ?? 3}</strong> de{" "}
                  {quota?.report_limit ?? 3} relatórios A4 no teste ·{" "}
                  <Link href="/planos" className="text-brand-ink font-semibold hover:underline">
                    Fazer upgrade
                  </Link>
                </span>
              )}
            </div>

            {/* Prévia do Documento A4 Gerado + Botões Baixar PDF A4 e Enviar WhatsApp */}
            {reportResult && (
              <div className="pt-4 border-t border-hairline space-y-3">
                <div className="flex flex-wrap items-center justify-between gap-2">
                  <div>
                    <p className="text-xs font-bold text-ink">{reportResult.report_title}</p>
                    <p className="text-[11px] text-ink-muted">
                      Salvo automaticamente em <strong>Dossiês &amp; Relatórios A4 · Dr. Li</strong>
                    </p>
                  </div>
                  <div className="flex flex-wrap items-center gap-2">
                    <button
                      type="button"
                      onClick={handlePrintA4}
                      className="h-9 px-3.5 rounded-xl bg-[#E04400] hover:bg-[#c83b00] text-white text-xs font-semibold inline-flex items-center gap-1.5 cursor-pointer"
                    >
                      <Printer size={13} />
                      <span>Baixar PDF A4</span>
                    </button>
                    <button
                      type="button"
                      onClick={handleSendWhatsApp}
                      className="h-9 px-3.5 rounded-xl bg-emerald-600 hover:bg-emerald-500 text-white text-xs font-semibold inline-flex items-center gap-1.5 cursor-pointer"
                    >
                      <MessageCircle size={13} />
                      <span>Enviar no WhatsApp</span>
                    </button>
                    <button
                      type="button"
                      onClick={handleCopyReport}
                      className="h-9 px-3 rounded-xl border border-hairline bg-surface hover:bg-hover text-xs text-ink-secondary inline-flex items-center gap-1.5 cursor-pointer"
                    >
                      {copiedReport ? <Check size={13} className="text-emerald-400" /> : <Copy size={13} />}
                      <span>{copiedReport ? "Copiado" : "Copiar"}</span>
                    </button>
                  </div>
                </div>

                <pre className="rounded-xl border border-hairline bg-surface p-4 text-[11px] text-ink-secondary whitespace-pre-wrap font-sans leading-relaxed max-h-[340px] overflow-y-auto">
                  {reportResult.report_text}
                </pre>

                {Array.isArray(reportResult.cited_articles) && reportResult.cited_articles.length > 0 && (
                  <div className="flex flex-wrap items-center gap-2 pt-1">
                    <span className="text-[11px] font-semibold text-ink-muted">
                      Embasamento legal citado automaticamente:
                    </span>
                    {reportResult.cited_articles.map((a: any) => (
                      <a
                        key={`${a.norm_short}-${a.article}`}
                        href={a.source_url}
                        target="_blank"
                        rel="noopener noreferrer"
                        className="inline-flex items-center gap-1 px-2.5 py-1 rounded-full bg-brand/10 border border-brand/25 text-brand-ink text-[11px] font-medium hover:underline"
                      >
                        <span>{a.label}</span>
                        <ExternalLink size={10} />
                      </a>
                    ))}
                  </div>
                )}
              </div>
            )}
          </div>
        </div>
      </div>

      {/* Selos de Credibilidade Verificada */}
      <DrLiCredibilitySeals />
    </div>
  );
}
