"use client";

import React, { useEffect, useState } from "react";
import Link from "next/link";
import {
  AlertTriangle,
  ArrowRight,
  Calculator,
  CheckCircle2,
  Crown,
  FolderKanban,
  Gavel,
  Radio,
  ShieldAlert,
  ShieldCheck,
  Sparkles,
} from "lucide-react";
import { api } from "../../../lib/api";
import DrLiCredibilitySeals from "../../../components/DrLiCredibilitySeals";

const TRIAL_LIMIT = 3;
const STORAGE_KEY = "prospecton_trial_disputa_runs";

function brl(v: number): string {
  return (v || 0).toLocaleString("pt-BR", { style: "currency", currency: "BRL" });
}

export default function SalaDisputaPage() {
  const [savedBiddings, setSavedBiddings] = useState<any[]>([]);
  const [selectedId, setSelectedId] = useState("");
  const [selectedTitle, setSelectedTitle] = useState("Simulação Avulsa de Pregão");

  const [estimatedValue, setEstimatedValue] = useState("250000");
  const [currentBestBid, setCurrentBestBid] = useState("");
  const [minMarginPct, setMinMarginPct] = useState("15");
  const [decrementPct, setDecrementPct] = useState("0.5");
  const [costFloor, setCostFloor] = useState("");
  const [mode, setMode] = useState("ASSISTIDO");

  const [plan, setPlan] = useState<any>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [savedNotice, setSavedNotice] = useState("");

  const [isUnlimited, setIsUnlimited] = useState(false);
  const [runsUsed, setRunsUsed] = useState(0);

  useEffect(() => {
    try {
      const u = JSON.parse(localStorage.getItem("currentUser") || "{}");
      const tier = String(u?.plan_tier || "").toUpperCase();
      const email = String(u?.email || "").toLowerCase();
      const paid =
        email === "jonatasprojetos2013@gmail.com" ||
        u?.role === "admin" ||
        ["STARTER", "PRO", "ENTERPRISE", "ELITE", "BUSINESS", "ADMIN", "VITALICIO"].includes(tier);
      setIsUnlimited(paid);
      setRunsUsed(parseInt(localStorage.getItem(STORAGE_KEY) || "0", 10) || 0);
    } catch {}

    api
      .getUserCompanies()
      .then((r) => (r.ok ? r.json() : null))
      .then((d) => {
        const list = Array.isArray(d?.items) ? d.items : [];
        const def = list.find((c: any) => c.is_default) || list[0];
        if (def?.min_margin) setMinMarginPct(String(def.min_margin));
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

  const remaining = Math.max(0, TRIAL_LIMIT - runsUsed);

  const handleSelectBidding = (bidId: string) => {
    setSelectedId(bidId);
    setSavedNotice("");
    const b = savedBiddings.find((it) => String(it.pncp_id || it.id) === bidId);
    if (!b) {
      setSelectedTitle("Simulação Avulsa de Pregão");
      return;
    }
    setSelectedTitle(String(b.objeto || b.orgao || bidId).slice(0, 80));
    const val = Number(b.estimated_value || b.valor_estimado || b.valor_total || 0);
    if (val > 0) setEstimatedValue(String(Math.round(val)));
  };

  const handleSimulate = async (e?: React.FormEvent) => {
    if (e) e.preventDefault();
    const est = parseFloat(estimatedValue) || 0;
    if (est <= 0) {
      setError("Informe o valor estimado do edital para calcular a trava de Stop-Loss.");
      return;
    }
    if (!isUnlimited && remaining <= 0) {
      setError("Você atingiu o limite de 3 simulações gratuitas da Sala Sentinela no teste de 15 dias.");
      return;
    }
    setLoading(true);
    setError("");
    setSavedNotice("");
    try {
      const res = await api.biddingDisputeSimulate({
        estimated_value: est,
        min_margin_pct: parseFloat(minMarginPct) || 15,
        current_best_bid: parseFloat(currentBestBid) || 0,
        decrement_pct: parseFloat(decrementPct) || 0.5,
        cost_floor: parseFloat(costFloor) || 0,
        mode,
      });
      const data = await res.json().catch(() => null);
      if (!res.ok) {
        setError(data?.detail || "Não foi possível simular a estratégia de lances.");
        return;
      }
      setPlan(data);
      if (!isUnlimited) {
        const next = runsUsed + 1;
        setRunsUsed(next);
        try {
          localStorage.setItem(STORAGE_KEY, String(next));
        } catch {}
      }
    } catch {
      setError("Falha de conexão com a Sala Sentinela.");
    } finally {
      setLoading(false);
    }
  };

  const handleRegisterBidInKanban = async () => {
    if (!selectedId || !plan) return;
    const recBid = Number(plan.recommended_next_bid || plan.stop_loss_floor || 0);
    try {
      const res = await api.biddingUpdateStage(selectedId, {
        pipeline_stage: "DISPUTA",
        bid_value: recBid,
        notes: `Piso Stop-Loss Sala Sentinela: ${brl(Number(plan.stop_loss_floor || 0))}`,
      });
      if (res.ok) {
        setSavedNotice(`Lance (${brl(recBid)}) registrado na etapa DISPUTA do Kanban!`);
      }
    } catch {}
  };

  const stopLoss = Number(plan?.stop_loss_floor || plan?.floor_price || 0);
  const nextBid = Number(plan?.recommended_next_bid || plan?.next_bid || 0);
  const estNum = parseFloat(estimatedValue) || 0;
  const inexequivelLimit = estNum * 0.75; // Referência Art. 59 §4º Lei 14.133 (obras/serviços engenharia < 75%)

  return (
    <div className="w-full max-w-[1440px] mx-auto px-4 sm:px-6 lg:px-8 py-5 space-y-5">
      {/* Cabeçalho Unificado com Logomarca Exclusiva */}
      <div className="rounded-2xl border border-brand/25 bg-elevated p-5 space-y-4">
        <div className="flex flex-col lg:flex-row lg:items-center justify-between gap-4">
          <div className="flex items-start sm:items-center gap-4">
            <img
              src="/tools/logo-sala-sentinela.webp"
              alt="Logomarca Sala Sentinela · Disputa & Stop-Loss"
              className="w-16 h-16 rounded-2xl border border-amber-500/35 shadow-lg shadow-[#E04400]/15 shrink-0 object-cover"
            />
            <div className="space-y-1">
              <span className="inline-flex items-center gap-1 px-2.5 py-0.5 rounded-full bg-brand/15 text-brand-ink text-[10px] font-bold uppercase tracking-wider">
                Operação de Pregão · Sentinela
              </span>
              <h1 className="text-lg sm:text-xl font-bold text-ink tracking-tight">
                Sala Sentinela · Disputa &amp; Trava de Stop-Loss
              </h1>
              <p className="text-xs text-ink-secondary max-w-2xl leading-relaxed">
                Simule sua escada de lances em tempo real com <strong>trava de margem mínima (Stop-Loss)</strong>, alerta de <strong>inexequibilidade (Art. 59)</strong> e registro direto do lance vencedor no seu Funil Kanban.
              </p>
            </div>
          </div>

          <div className="flex flex-wrap items-center gap-2 shrink-0">
            <Link
              href="/dr-li?tab=calculadora"
              className="h-9 px-3 rounded-xl border border-hairline-strong bg-surface hover:bg-hover text-xs font-semibold text-ink inline-flex items-center gap-1.5"
            >
              <Calculator size={13} className="text-amber-400" />
              <span>Calculadora 2027 · Dr. Li</span>
            </Link>

            {isUnlimited ? (
              <span className="h-9 px-3 rounded-xl border border-emerald-500/30 bg-emerald-500/10 text-emerald-300 text-xs font-semibold inline-flex items-center gap-1.5">
                <Crown size={13} />
                <span>Ilimitado</span>
              </span>
            ) : (
              <div className="flex items-center gap-2 rounded-xl border border-amber-500/25 bg-[#0B101B] px-3 py-1.5 text-[11px]">
                <span className="text-slate-300 tabular-nums">
                  <strong className="text-white">{remaining}/{TRIAL_LIMIT}</strong> simulações
                </span>
                <Link
                  href="/planos"
                  className="inline-flex items-center gap-1 px-2 py-1 rounded-lg bg-[#E04400]/25 hover:bg-[#E04400]/35 text-amber-200 font-semibold"
                >
                  <Sparkles size={11} />
                  <span>Planos</span>
                </Link>
              </div>
            )}
          </div>
        </div>

        {/* Vínculo com Licitação do Kanban */}
        {savedBiddings.length > 0 && (
          <div className="pt-3 border-t border-hairline flex flex-col sm:flex-row sm:items-center gap-2 text-xs min-w-0">
            <div className="inline-flex items-center gap-2 shrink-0">
              <FolderKanban size={14} className="text-amber-400 shrink-0" />
              <span className="text-ink-muted font-medium">Vincular licitação do Kanban:</span>
            </div>
            <select
              value={selectedId}
              onChange={(e) => handleSelectBidding(e.target.value)}
              className="h-9 sm:h-8 px-2.5 rounded-lg border border-hairline-strong bg-surface text-ink text-xs w-full min-w-0 max-w-full sm:w-auto sm:max-w-md truncate"
            >
              <option value="">Simulação avulsa...</option>
              {savedBiddings.slice(0, 30).map((b: any) => {
                const id = String(b.pncp_id || b.id);
                return (
                  <option key={id} value={id}>
                    {b.uf ? `[${b.uf}] ` : ""}{String(b.objeto || b.orgao || id).slice(0, 55)}
                  </option>
                );
              })}
            </select>
          </div>
        )}
      </div>

      {/* Grid Principal: Painel Tático de Lances | Resultado Stop-Loss */}
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-5 items-start">
        <form
          onSubmit={handleSimulate}
          className="lg:col-span-5 rounded-2xl border border-hairline bg-elevated p-5 space-y-4 text-xs"
        >
          <div className="flex flex-wrap items-center justify-between gap-2 min-w-0">
            <h2 className="text-sm font-bold text-ink flex items-center gap-2">
              <Gavel size={15} className="text-brand-ink shrink-0" />
              <span>Parâmetros da Disputa</span>
            </h2>
            <span className="text-[11px] text-ink-muted truncate max-w-full sm:max-w-[180px]">{selectedTitle}</span>
          </div>

          <div className="grid grid-cols-2 gap-3">
            <label className="col-span-2 space-y-1">
              <span className="text-[11px] text-ink-secondary font-medium">Valor Estimado do Edital (R$)</span>
              <input
                type="number"
                value={estimatedValue}
                onChange={(e) => setEstimatedValue(e.target.value)}
                className="w-full h-10 px-3 rounded-xl border border-hairline-strong bg-surface text-ink font-mono font-semibold"
              />
            </label>

            <label className="space-y-1">
              <span className="text-[11px] text-ink-secondary">Melhor Lance na Sala (R$)</span>
              <input
                type="number"
                value={currentBestBid}
                onChange={(e) => setCurrentBestBid(e.target.value)}
                placeholder="Opcional"
                className="w-full h-10 px-3 rounded-xl border border-hairline-strong bg-surface text-ink font-mono"
              />
            </label>

            <label className="space-y-1">
              <span className="text-[11px] text-ink-secondary">Custo Direto Base (R$)</span>
              <input
                type="number"
                value={costFloor}
                onChange={(e) => setCostFloor(e.target.value)}
                placeholder="Automático"
                className="w-full h-10 px-3 rounded-xl border border-hairline-strong bg-surface text-ink font-mono"
              />
            </label>

            <label className="space-y-1">
              <span className="text-[11px] text-ink-secondary">Margem Mínima (%)</span>
              <input
                type="number"
                step="0.5"
                value={minMarginPct}
                onChange={(e) => setMinMarginPct(e.target.value)}
                className="w-full h-10 px-3 rounded-xl border border-hairline-strong bg-surface text-ink font-mono"
              />
            </label>

            <label className="space-y-1">
              <span className="text-[11px] text-ink-secondary">Decremento por Lance (%)</span>
              <input
                type="number"
                step="0.1"
                value={decrementPct}
                onChange={(e) => setDecrementPct(e.target.value)}
                className="w-full h-10 px-3 rounded-xl border border-hairline-strong bg-surface text-ink font-mono"
              />
            </label>

            <label className="col-span-2 space-y-1">
              <span className="text-[11px] text-ink-secondary">Postura Tática</span>
              <select
                value={mode}
                onChange={(e) => setMode(e.target.value)}
                className="w-full h-10 px-3 rounded-xl border border-hairline-strong bg-surface text-ink"
              >
                <option value="ASSISTIDO">Assistido (Equilibrado)</option>
                <option value="CONSERVADOR">Conservador (Protege Margem)</option>
                <option value="AGRESSIVO">Agressivo (Busca 1º Lugar)</option>
              </select>
            </label>
          </div>

          {error && (
            <div className="rounded-xl border border-rose-500/40 bg-rose-500/10 p-3 text-rose-300 space-y-1">
              <p>{error}</p>
              <Link href="/planos" className="text-amber-300 font-semibold hover:underline inline-flex items-center gap-1">
                <span>Ver Planos</span>
                <ArrowRight size={11} />
              </Link>
            </div>
          )}

          <button
            type="submit"
            disabled={loading}
            className="w-full h-11 rounded-xl bg-brand hover:bg-brand-hover text-white text-xs font-bold inline-flex items-center justify-center gap-2 cursor-pointer disabled:opacity-60"
          >
            <Radio size={15} />
            <span>{loading ? "Calculando tática..." : "Calcular Trava Stop-Loss & Lances"}</span>
          </button>
        </form>

        {/* Direita: Painel de Trava de Lances */}
        <div className="lg:col-span-7 rounded-2xl border border-hairline bg-elevated p-5 space-y-4">
          {!plan ? (
            <div className="py-12 text-center space-y-2">
              <ShieldCheck size={28} className="mx-auto text-amber-400/80" />
              <p className="text-sm font-semibold text-ink">Sala Sentinela pronta para a disputa</p>
              <p className="text-xs text-ink-muted max-w-md mx-auto">
                Preencha os parâmetros à esquerda (ou selecione um edital do Kanban) e clique em <strong>Calcular Trava Stop-Loss</strong> para ver seu piso seguro e a escada de lances.
              </p>
            </div>
          ) : (
            <>
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
                <div className="rounded-xl border border-brand/40 bg-brand/[0.06] p-4">
                  <p className="text-[11px] font-semibold text-brand-ink">Trava Stop-Loss (Piso Mínimo Seguro)</p>
                  <p className="text-2xl font-bold text-ink font-mono tabular-nums mt-1">{brl(stopLoss)}</p>
                  <p className="text-[11px] text-ink-muted mt-0.5">Nunca dê lance abaixo deste valor</p>
                </div>

                <div className="rounded-xl border border-emerald-500/35 bg-emerald-500/[0.06] p-4">
                  <p className="text-[11px] font-semibold text-emerald-400">Próximo Lance Recomendado</p>
                  <p className="text-2xl font-bold text-ink font-mono tabular-nums mt-1">{brl(nextBid)}</p>
                  <p className="text-[11px] text-ink-muted mt-0.5">
                    Modo {mode} · Decremento {decrementPct}%
                  </p>
                </div>
              </div>

              {/* Alerta Art. 59 Inexequibilidade */}
              <div
                className={`rounded-xl border p-3.5 text-xs flex items-start gap-2.5 ${
                  nextBid > 0 && nextBid < inexequivelLimit
                    ? "border-amber-500/40 bg-amber-500/10 text-amber-200"
                    : "border-emerald-500/30 bg-emerald-500/10 text-emerald-200"
                }`}
              >
                {nextBid > 0 && nextBid < inexequivelLimit ? (
                  <ShieldAlert size={16} className="shrink-0 mt-0.5 text-amber-400" />
                ) : (
                  <CheckCircle2 size={16} className="shrink-0 mt-0.5 text-emerald-400" />
                )}
                <div>
                  <p className="font-semibold">
                    Parâmetro Art. 59, § 4º (Lei nº 14.133/2021): {brl(inexequivelLimit)} (75% do estimado)
                  </p>
                  <p className="mt-0.5 opacity-90">
                    {nextBid > 0 && nextBid < inexequivelLimit
                      ? "Atenção: este lance está abaixo de 75% do valor orçado — prepare planilha aberta de exequibilidade."
                      : "Lance dentro da faixa segura de exequibilidade prevista na Lei nº 14.133/2021."}
                  </p>
                </div>
              </div>

              {plan.recommendation && (
                <p className="text-xs text-ink-secondary bg-surface border border-hairline rounded-xl p-3.5 leading-relaxed">
                  {plan.recommendation}
                </p>
              )}

              {Array.isArray(plan.ladder) && plan.ladder.length > 0 && (
                <div className="space-y-2">
                  <p className="text-xs font-bold text-ink">Escada de Lances Sugerida</p>
                  <div className="grid grid-cols-2 sm:grid-cols-4 gap-2 text-xs">
                    {plan.ladder.slice(0, 8).map((step: any, i: number) => (
                      <div key={i} className="rounded-xl border border-hairline bg-surface p-2.5 text-center">
                        <p className="text-[10px] text-ink-muted">Rodada {step.step || i + 1}</p>
                        <p className="font-mono font-bold text-ink mt-0.5">
                          {brl(Number(step.bid_value || step.value || step))}
                        </p>
                      </div>
                    ))}
                  </div>
                </div>
              )}

              {selectedId && (
                <div className="pt-2 flex flex-wrap items-center justify-between gap-2 border-t border-hairline">
                  <button
                    type="button"
                    onClick={handleRegisterBidInKanban}
                    className="h-9 px-4 rounded-xl bg-emerald-600 hover:bg-emerald-500 text-white text-xs font-semibold inline-flex items-center gap-1.5 cursor-pointer"
                  >
                    <CheckCircle2 size={14} />
                    <span>Registrar Lance na Etapa DISPUTA (Kanban)</span>
                  </button>
                  {savedNotice && <span className="text-xs text-emerald-400 font-medium">{savedNotice}</span>}
                </div>
              )}
            </>
          )}
        </div>
      </div>

      <DrLiCredibilitySeals />
    </div>
  );
}
