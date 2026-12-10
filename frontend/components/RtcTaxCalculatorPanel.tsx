"use client";

import React, { useEffect, useState } from "react";
import Link from "next/link";
import {
  AlertTriangle,
  ArrowRight,
  Calculator,
  CheckCircle2,
  ShieldAlert,
  TrendingUp,
} from "lucide-react";
import { api } from "../lib/api";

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

export default function RtcTaxCalculatorPanel() {
  const [valorOperacao, setValorOperacao] = useState("250000");
  const [custoDireto, setCustoDireto] = useState("");
  const [ufDestino, setUfDestino] = useState("SP");
  const [ano, setAno] = useState(2027);
  const [regimeAtual, setRegimeAtual] = useState("LUCRO_PRESUMIDO");
  const [tipoOperacao, setTipoOperacao] = useState("SERVICO");
  const [classificacaoRtc, setClassificacaoRtc] = useState("PADRAO");
  const [creditosPct, setCreditosPct] = useState("15");
  const [margemPct, setMargemPct] = useState("15");

  const [result, setResult] = useState<any>(null);
  const [loading, setLoading] = useState(false);

  const runSimulation = async () => {
    setLoading(true);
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
      });
      if (res.ok) {
        setResult(await res.json());
      }
    } catch {
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    runSimulation();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [ufDestino, ano, regimeAtual, tipoOperacao, classificacaoRtc]);

  const comp = result?.comparison;
  const brk = result?.breakdown;
  const sl = result?.stop_loss;
  const risk = result?.risk_level;

  return (
    <div className="rounded-2xl border border-hairline bg-elevated p-6 space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <div className="inline-flex items-center gap-1.5 text-xs font-semibold text-brand-ink">
            <Calculator size={14} />
            Calculadora Reforma Tributária (LC nº 214/2025 · Metodologia Receita Federal)
          </div>
          <h2 className="text-lg font-semibold text-ink mt-0.5">
            Simulador CBS / IBS &amp; Trava de Stop-Loss para Lances
          </h2>
          <p className="text-xs text-ink-muted mt-0.5">
            Compare a carga atual com a transição 2026–2033 e descubra o preço mínimo seguro para não operar no prejuízo.
          </p>
        </div>
        <Link
          href="/dr-li?tab=reequilibrio"
          className="h-9 px-3.5 rounded-xl border border-brand/30 bg-brand/10 hover:bg-brand/15 text-brand-ink text-xs font-semibold inline-flex items-center gap-1.5 transition-colors"
        >
          <span>Gerar Reequilíbrio (Art. 124)</span>
          <ArrowRight size={13} />
        </Link>
      </div>

      {/* Formulário de entrada */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-3.5 text-xs">
        <label className="space-y-1">
          <span className="font-medium text-ink-secondary">Valor do Edital / Contrato (R$)</span>
          <input
            type="number"
            min="0"
            step="1000"
            value={valorOperacao}
            onChange={(e) => setValorOperacao(e.target.value)}
            onBlur={runSimulation}
            className="w-full h-10 px-3 rounded-xl border border-hairline-strong bg-surface text-ink font-mono focus:outline-none focus:border-brand"
          />
        </label>

        <label className="space-y-1">
          <span className="font-medium text-ink-secondary">Custo Direto (opcional · R$)</span>
          <input
            type="number"
            min="0"
            step="1000"
            placeholder="Automático pela margem"
            value={custoDireto}
            onChange={(e) => setCustoDireto(e.target.value)}
            onBlur={runSimulation}
            className="w-full h-10 px-3 rounded-xl border border-hairline-strong bg-surface text-ink font-mono focus:outline-none focus:border-brand"
          />
        </label>

        <label className="space-y-1">
          <span className="font-medium text-ink-secondary">Ano de Execução (Transição)</span>
          <select
            value={ano}
            onChange={(e) => setAno(parseInt(e.target.value, 10))}
            className="w-full h-10 px-3 rounded-xl border border-hairline-strong bg-surface text-ink focus:outline-none focus:border-brand"
          >
            {[2026, 2027, 2028, 2029, 2030, 2031, 2032, 2033].map((y) => (
              <option key={y} value={y}>
                {y} {y === 2026 ? "(Teste 1%)" : y === 2027 ? "(CBS Plena)" : y === 2033 ? "(IVA Pleno)" : "(Transição)"}
              </option>
            ))}
          </select>
        </label>

        <label className="space-y-1">
          <span className="font-medium text-ink-secondary">UF do Órgão Comprador</span>
          <select
            value={ufDestino}
            onChange={(e) => setUfDestino(e.target.value)}
            className="w-full h-10 px-3 rounded-xl border border-hairline-strong bg-surface text-ink focus:outline-none focus:border-brand"
          >
            {UFS.map((u) => (
              <option key={u} value={u}>{u}</option>
            ))}
          </select>
        </label>

        <label className="space-y-1">
          <span className="font-medium text-ink-secondary">Regime Tributário Atual</span>
          <select
            value={regimeAtual}
            onChange={(e) => setRegimeAtual(e.target.value)}
            className="w-full h-10 px-3 rounded-xl border border-hairline-strong bg-surface text-ink focus:outline-none focus:border-brand"
          >
            <option value="LUCRO_PRESUMIDO">Lucro Presumido</option>
            <option value="LUCRO_REAL">Lucro Real</option>
            <option value="SIMPLES_NACIONAL">Simples Nacional</option>
          </select>
        </label>

        <label className="space-y-1">
          <span className="font-medium text-ink-secondary">Tipo de Objeto</span>
          <select
            value={tipoOperacao}
            onChange={(e) => setTipoOperacao(e.target.value)}
            className="w-full h-10 px-3 rounded-xl border border-hairline-strong bg-surface text-ink focus:outline-none focus:border-brand"
          >
            <option value="SERVICO">Prestação de Serviços (ISS → IBS)</option>
            <option value="MERCADORIA">Fornecimento / Mercadoria (ICMS → IBS)</option>
          </select>
        </label>

        <label className="space-y-1">
          <span className="font-medium text-ink-secondary">Classificação LC 214 (cClassTrib)</span>
          <select
            value={classificacaoRtc}
            onChange={(e) => setClassificacaoRtc(e.target.value)}
            className="w-full h-10 px-3 rounded-xl border border-hairline-strong bg-surface text-ink focus:outline-none focus:border-brand"
          >
            <option value="PADRAO">Integral Padrão (0% redução)</option>
            <option value="REDUCAO_30">Redução 30% (Engenharia / Prof. Reg.)</option>
            <option value="REDUCAO_60">Redução 60% (Saúde / Educação / Agro)</option>
            <option value="ALIQUOTA_ZERO">Alíquota Zero (Cesta Básica / SUS)</option>
          </select>
        </label>

        <div className="grid grid-cols-2 gap-2">
          <label className="space-y-1">
            <span className="font-medium text-ink-secondary">Créditos (%)</span>
            <input
              type="number"
              min="0"
              max="80"
              value={creditosPct}
              onChange={(e) => setCreditosPct(e.target.value)}
              onBlur={runSimulation}
              className="w-full h-10 px-2.5 rounded-xl border border-hairline-strong bg-surface text-ink font-mono focus:outline-none focus:border-brand"
            />
          </label>
          <label className="space-y-1">
            <span className="font-medium text-ink-secondary">Margem (%)</span>
            <input
              type="number"
              min="0"
              max="60"
              value={margemPct}
              onChange={(e) => setMargemPct(e.target.value)}
              onBlur={runSimulation}
              className="w-full h-10 px-2.5 rounded-xl border border-hairline-strong bg-surface text-ink font-mono focus:outline-none focus:border-brand"
            />
          </label>
        </div>
      </div>

      <div className="flex justify-end">
        <button
          type="button"
          onClick={runSimulation}
          disabled={loading}
          className="h-9 px-4 rounded-xl bg-brand hover:bg-brand-hover text-white text-xs font-semibold transition-colors"
        >
          {loading ? "Calculando..." : "Recalcular Stop-Loss Tributário"}
        </button>
      </div>

      {/* Resultados */}
      {result && comp && brk && sl && (
        <div className="space-y-4 pt-2 border-t border-hairline">
          {/* Alerta principal */}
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
              <p className="font-semibold">{result.transition_phase?.phase}</p>
              <p className="mt-0.5">{result.alert_message}</p>
            </div>
          </div>

          {/* 4 Cards principais */}
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-3">
            <div className="rounded-xl border border-hairline bg-surface p-4">
              <p className="text-[11px] text-ink-muted">Carga Efetiva Atual</p>
              <p className="text-xl font-bold text-ink tabular-nums mt-1">
                {comp.legacy_effective_rate_pct.toFixed(2)}%
              </p>
              <p className="text-[11px] text-ink-muted mt-0.5 tabular-nums">
                {brl(comp.legacy_tax_value)}
              </p>
            </div>

            <div className="rounded-xl border border-hairline bg-surface p-4">
              <p className="text-[11px] text-ink-muted">Carga Pós-Reforma ({ano})</p>
              <p className="text-xl font-bold text-brand-ink tabular-nums mt-1">
                {comp.rtc_effective_rate_pct.toFixed(2)}%
              </p>
              <p className="text-[11px] text-ink-muted mt-0.5 tabular-nums">
                {brl(comp.rtc_tax_value)} ({comp.delta_rate_pp >= 0 ? "+" : ""}
                {comp.delta_rate_pp.toFixed(2)} p.p.)
              </p>
            </div>

            <div className="rounded-xl border border-hairline bg-surface p-4">
              <p className="text-[11px] text-ink-muted">Stop-Loss Atual (Piso)</p>
              <p className="text-xl font-bold text-ink tabular-nums mt-1">
                {brl(sl.preco_minimo_atual)}
              </p>
              <p className="text-[11px] text-ink-muted mt-0.5">
                Margem alvo: {result.inputs.margem_desejada_pct}%
              </p>
            </div>

            <div className="rounded-xl border border-brand/35 bg-brand/[0.06] p-4">
              <div className="flex items-center justify-between text-[11px] text-brand-ink font-semibold">
                <span>Stop-Loss Protegido ({ano})</span>
                <TrendingUp size={13} />
              </div>
              <p className="text-xl font-bold text-ink tabular-nums mt-1">
                {brl(sl.preco_minimo_rtc)}
              </p>
              <p className="text-[11px] text-ink-muted mt-0.5 tabular-nums">
                Ajuste BDI: {sl.reequilibrio_necessario_pct >= 0 ? "+" : ""}
                {sl.reequilibrio_necessario_pct.toFixed(2)}%
              </p>
            </div>
          </div>

          {/* Detalhamento CBS / IBS / Créditos */}
          <div className="rounded-xl border border-hairline bg-surface p-3.5 flex flex-wrap items-center justify-between gap-3 text-[11px] text-ink-secondary">
            <span>
              <strong>CBS:</strong> {brk.cbs_rate_pct}% ({brl(brk.cbs_value)})
            </span>
            <span>
              <strong>IBS UF ({ufDestino}):</strong> {brk.ibs_uf_rate_pct}% ({brl(brk.ibs_uf_value)})
            </span>
            <span>
              <strong>IBS Mun.:</strong> {brk.ibs_mun_rate_pct}% ({brl(brk.ibs_mun_value)})
            </span>
            <span>
              <strong>Créditos Insumos:</strong> -{brl(brk.creditos_iva_value)}
            </span>
            <span className="text-ink-muted">
              CST {result.inputs.classificacao_rtc.cst} · cClassTrib {result.inputs.classificacao_rtc.cClassTrib}
            </span>
          </div>
        </div>
      )}
    </div>
  );
}
