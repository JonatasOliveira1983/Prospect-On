"use client";

import React, { useEffect, useState } from "react";
import Link from "next/link";
import {
  AlertTriangle,
  ArrowRight,
  Bell,
  Building2,
  Check,
  Crown,
  ExternalLink,
  FileSpreadsheet,
  MessageCircle,
  RefreshCw,
  Sparkles,
} from "lucide-react";
import { api } from "../../../lib/api";
import DrLiCredibilitySeals from "../../../components/DrLiCredibilitySeals";

const UFS = [
  "BRASIL", "SP", "MG", "RJ", "PR", "RS", "SC", "BA", "CE", "PE", "DF", "GO", "ES",
  "MT", "MS", "PA", "AM", "MA", "PB", "RN", "AL", "SE", "PI", "RO", "TO", "AC", "AP", "RR",
];

const TRIAL_LIMIT = 3;
const STORAGE_KEY = "prospecton_trial_boletim_runs";

function brl(v: number): string {
  return (v || 0).toLocaleString("pt-BR", { style: "currency", currency: "BRL" });
}

export default function BoletinsPage() {
  const [niche, setNiche] = useState("");
  const [uf, setUf] = useState("BRASIL");
  const [days, setDays] = useState(7);
  const [activeCompanyName, setActiveCompanyName] = useState("");

  const [digest, setDigest] = useState<any>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [savedIds, setSavedIds] = useState<Record<string, boolean>>({});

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
        if (def) {
          setActiveCompanyName(def.nome_fantasia || def.razao_social || "");
          if (def.niche || def.cnae_principal) {
            setNiche(def.niche || String(def.cnae_principal).split(" - ").slice(1).join(" - ") || def.cnae_principal);
          }
          if (def.uf && UFS.includes(String(def.uf).toUpperCase())) {
            setUf(String(def.uf).toUpperCase());
          }
        }
      })
      .catch(() => {});
  }, []);

  const remaining = Math.max(0, TRIAL_LIMIT - runsUsed);

  const handleRunDigest = async () => {
    if (!isUnlimited && remaining <= 0) {
      setError("Você atingiu o limite de 3 execuções gratuitas do Boletim Argos no teste de 15 dias.");
      return;
    }
    setLoading(true);
    setError("");
    try {
      const res = await api.biddingDigestRun({ niche: niche.trim(), uf, days });
      const data = await res.json().catch(() => null);
      if (!res.ok) {
        setError(data?.detail || "Não foi possível gerar o boletim agora.");
        return;
      }
      setDigest(data);
      if (!isUnlimited) {
        const next = runsUsed + 1;
        setRunsUsed(next);
        try {
          localStorage.setItem(STORAGE_KEY, String(next));
        } catch {}
      }
    } catch {
      setError("Falha de conexão ao gerar o Boletim Argos.");
    } finally {
      setLoading(false);
    }
  };

  const handleSaveOpp = async (opp: any) => {
    const key = String(opp?.pncp_id || opp?.id || "");
    if (!key) return;
    try {
      const res = await api.biddingSave(opp);
      if (res.ok) {
        setSavedIds((prev) => ({ ...prev, [key]: true }));
      }
    } catch {}
  };

  return (
    <div className="w-full max-w-[1440px] mx-auto px-4 sm:px-6 lg:px-8 py-5 space-y-5">
      {/* Cabeçalho Unificado com Logomarca Exclusiva + Resumo + Cota */}
      <div className="rounded-2xl border border-brand/25 bg-elevated p-5 space-y-4">
        <div className="flex flex-col lg:flex-row lg:items-center justify-between gap-4">
          <div className="flex items-start sm:items-center gap-4">
            <img
              src="/tools/logo-boletim-argos.webp"
              alt="Logomarca Boletim Argos · Radar Diário"
              className="w-16 h-16 rounded-2xl border border-amber-500/35 shadow-lg shadow-[#E04400]/15 shrink-0 object-cover"
            />
            <div className="space-y-1">
              <div className="flex flex-wrap items-center gap-2">
                <span className="inline-flex items-center gap-1 px-2.5 py-0.5 rounded-full bg-brand/15 text-brand-ink text-[10px] font-bold uppercase tracking-wider">
                  Radar Automático · Argos
                </span>
                {activeCompanyName && (
                  <span className="inline-flex items-center gap-1 text-[11px] text-emerald-400 font-medium">
                    <Building2 size={12} />
                    Vinculado a {activeCompanyName}
                  </span>
                )}
              </div>
              <h1 className="text-lg sm:text-xl font-bold text-ink tracking-tight">
                Boletim Argos · Radar Diário por CNAE
              </h1>
              <p className="text-xs text-ink-secondary max-w-2xl leading-relaxed">
                Varre automaticamente os portais oficiais pelo <strong>CNAE e UF da sua empresa</strong>, destaca novas licitações abertas, avisa sobre certidões vencidas no Cofre da Laura e gera o resumo pronto para enviar no WhatsApp.
              </p>
            </div>
          </div>

          <div className="flex flex-wrap items-center gap-2.5 shrink-0">
            {isUnlimited ? (
              <span className="h-9 px-3 rounded-xl border border-emerald-500/30 bg-emerald-500/10 text-emerald-300 text-xs font-semibold inline-flex items-center gap-1.5">
                <Crown size={13} />
                <span>Acesso Ilimitado</span>
              </span>
            ) : (
              <div className="flex items-center gap-2 rounded-xl border border-amber-500/25 bg-[#0B101B] px-3 py-1.5 text-[11px]">
                <span className="text-slate-300 tabular-nums">
                  <strong className="text-white">{remaining}/{TRIAL_LIMIT}</strong> boletins no teste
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

        {/* Barra de Filtros do Boletim */}
        <div className="pt-3.5 border-t border-hairline grid grid-cols-1 sm:grid-cols-12 gap-2.5 items-end text-xs">
          <label className="sm:col-span-5 space-y-1">
            <span className="text-[11px] font-medium text-ink-secondary">Nicho / Objeto (puxado do CNAE)</span>
            <input
              type="text"
              value={niche}
              onChange={(e) => setNiche(e.target.value)}
              placeholder="Ex.: obras de alvenaria, pintura predial, limpeza..."
              className="w-full h-10 px-3 rounded-xl border border-hairline-strong bg-surface text-ink focus:outline-none focus:border-brand"
            />
          </label>
          <label className="sm:col-span-2 space-y-1">
            <span className="text-[11px] font-medium text-ink-secondary">UF</span>
            <select
              value={uf}
              onChange={(e) => setUf(e.target.value)}
              className="w-full h-10 px-2.5 rounded-xl border border-hairline-strong bg-surface text-ink"
            >
              {UFS.map((u) => (
                <option key={u} value={u}>{u}</option>
              ))}
            </select>
          </label>
          <label className="sm:col-span-2 space-y-1">
            <span className="text-[11px] font-medium text-ink-secondary">Janela</span>
            <select
              value={days}
              onChange={(e) => setDays(parseInt(e.target.value, 10))}
              className="w-full h-10 px-2.5 rounded-xl border border-hairline-strong bg-surface text-ink"
            >
              <option value={3}>Últimos 3 dias</option>
              <option value={7}>Últimos 7 dias</option>
              <option value={15}>Últimos 15 dias</option>
            </select>
          </label>
          <div className="sm:col-span-3">
            <button
              type="button"
              onClick={handleRunDigest}
              disabled={loading}
              className="w-full h-10 px-4 rounded-xl bg-brand hover:bg-brand-hover text-white text-xs font-semibold inline-flex items-center justify-center gap-2 cursor-pointer disabled:opacity-60"
            >
              <RefreshCw size={14} className={loading ? "animate-spin" : ""} />
              <span>{loading ? "Varrendo portais..." : "Gerar Boletim Agora"}</span>
            </button>
          </div>
        </div>
      </div>

      {error && (
        <div className="rounded-xl border border-rose-500/40 bg-rose-500/10 p-4 text-xs text-rose-300 flex flex-wrap items-center justify-between gap-2">
          <span>{error}</span>
          <Link href="/planos" className="font-semibold text-amber-300 hover:underline inline-flex items-center gap-1">
            <span>Liberar Boletim Ilimitado</span>
            <ArrowRight size={12} />
          </Link>
        </div>
      )}

      {/* Resultados do Boletim */}
      {digest ? (
        <div className="space-y-4">
          <div className="rounded-2xl border border-hairline bg-elevated p-5 space-y-4">
            <div className="flex flex-wrap items-center justify-between gap-3">
              <div>
                <p className="text-sm font-bold text-ink">
                  Boletim de {digest.generated_at} · {digest.new_opportunities_count} oportunidade(s)
                </p>
                <p className="text-xs text-ink-muted">
                  Filtro: {digest.filters?.niche} · UF {digest.filters?.uf} · Período {digest.filters?.period}
                </p>
              </div>
              {digest.whatsapp_text && (
                <a
                  href={`https://wa.me/?text=${encodeURIComponent(digest.whatsapp_text)}`}
                  target="_blank"
                  rel="noopener noreferrer"
                  className="h-9 px-4 rounded-xl bg-emerald-600 hover:bg-emerald-500 text-white text-xs font-semibold inline-flex items-center gap-1.5"
                >
                  <MessageCircle size={14} />
                  <span>Enviar Boletim no WhatsApp</span>
                </a>
              )}
            </div>

            {Array.isArray(digest.expiring_documents) && digest.expiring_documents.length > 0 && (
              <div className="rounded-xl border border-amber-500/35 bg-amber-500/10 p-3.5 text-xs text-amber-200 flex items-start gap-2">
                <AlertTriangle size={15} className="shrink-0 mt-0.5 text-amber-400" />
                <div>
                  <strong>Alerta do Cofre da Laura:</strong> {digest.expiring_documents.length} certidão(ões) vencida(s) ou próxima(s) do vencimento.{" "}
                  <Link href="/captacao-oportunidades?tab=vault" className="underline font-semibold">
                    Conferir no Cofre
                  </Link>
                </div>
              </div>
            )}

            {(!digest.opportunities || digest.opportunities.length === 0) ? (
              <div className="rounded-xl border border-hairline bg-surface p-8 text-center text-xs text-ink-muted">
                Nenhuma oportunidade aberta encontrada nesta janela para este nicho/UF. Experimente ampliar para 15 dias ou UF BRASIL.
              </div>
            ) : (
              <div className="space-y-2.5">
                {digest.opportunities.map((opp: any, idx: number) => {
                  const key = String(opp?.pncp_id || opp?.id || idx);
                  const isSaved = Boolean(savedIds[key]);
                  const val = Number(opp?.estimated_value || opp?.valor_estimado || 0);
                  return (
                    <div
                      key={key}
                      className="rounded-xl border border-hairline bg-surface p-4 flex flex-col md:flex-row md:items-center justify-between gap-3"
                    >
                      <div className="min-w-0 space-y-1">
                        <div className="flex flex-wrap items-center gap-2">
                          <span className="px-2 py-0.5 rounded-full bg-amber-500/15 border border-amber-500/35 text-amber-300 text-[10px] font-bold">
                            {opp?.source_portal || "PNCP Oficial"}
                          </span>
                          {opp?.uf && (
                            <span className="text-[10px] font-semibold px-1.5 py-0.5 rounded bg-elevated border border-hairline text-ink-secondary">
                              {opp.uf}
                            </span>
                          )}
                          {val > 0 && (
                            <span className="text-xs font-mono font-bold text-emerald-400">
                              {brl(val)}
                            </span>
                          )}
                          {opp?.session_date && (
                            <span className="text-[11px] text-ink-muted">Sessão: {opp.session_date}</span>
                          )}
                        </div>
                        <p className="text-xs sm:text-sm font-semibold text-ink leading-snug">
                          {opp?.objeto || "Objeto não informado"}
                        </p>
                        <p className="text-[11px] text-ink-muted">{opp?.orgao || "Órgão Público"}</p>
                      </div>

                      <div className="flex items-center gap-2 shrink-0">
                        <button
                          type="button"
                          onClick={() => handleSaveOpp(opp)}
                          disabled={isSaved}
                          className={`h-8 px-3 rounded-lg text-xs font-semibold inline-flex items-center gap-1.5 cursor-pointer ${
                            isSaved
                              ? "bg-emerald-500/15 border border-emerald-500/35 text-emerald-300"
                              : "bg-brand/15 hover:bg-brand/25 border border-brand/35 text-brand-ink"
                          }`}
                        >
                          {isSaved ? <Check size={13} /> : <FileSpreadsheet size={13} />}
                          <span>{isSaved ? "Na Planilha" : "Salvar na Planilha"}</span>
                        </button>
                        {opp?.pncp_url && (
                          <a
                            href={opp.pncp_url}
                            target="_blank"
                            rel="noopener noreferrer"
                            className="h-8 px-2.5 rounded-lg border border-hairline bg-elevated hover:bg-hover text-ink-secondary inline-flex items-center"
                            title="Abrir no portal oficial"
                          >
                            <ExternalLink size={12} />
                          </a>
                        )}
                      </div>
                    </div>
                  );
                })}
              </div>
            )}
          </div>
        </div>
      ) : (
        <div className="rounded-2xl border border-dashed border-hairline-strong bg-elevated/60 p-10 text-center space-y-2">
          <Bell size={26} className="mx-auto text-amber-400/80" />
          <p className="text-sm font-semibold text-ink">Pronto para gerar o Boletim Argos de hoje</p>
          <p className="text-xs text-ink-muted max-w-md mx-auto">
            Clique em <strong>Gerar Boletim Agora</strong> acima para varrer os portais oficiais com base no CNAE da sua empresa ativa e receber o resumo pronto para WhatsApp.
          </p>
        </div>
      )}

      <DrLiCredibilitySeals />
    </div>
  );
}
