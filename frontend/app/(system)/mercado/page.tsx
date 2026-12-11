"use client";

import React, { useEffect, useState } from "react";
import Link from "next/link";
import {
  ArrowRight,
  BarChart3,
  BookOpen,
  Check,
  Copy,
  Crown,
  MessageCircle,
  Printer,
  Search,
  Sparkles,
  TrendingUp,
} from "lucide-react";
import { api } from "../../../lib/api";
import DrLiCredibilitySeals from "../../../components/DrLiCredibilitySeals";

const UFS = [
  "BRASIL", "SP", "MG", "RJ", "PR", "RS", "SC", "BA", "CE", "PE", "DF", "GO", "ES",
  "MT", "MS", "PA", "AM", "MA", "PB", "RN", "AL", "SE", "PI", "RO", "TO", "AC", "AP", "RR",
];

const TRIAL_LIMIT = 3;
const STORAGE_KEY = "prospecton_trial_mercado_runs";

function brl(v: number): string {
  return (v || 0).toLocaleString("pt-BR", { style: "currency", currency: "BRL" });
}

export default function MercadoPage() {
  const [tab, setTab] = useState<"benchmark" | "catmat">("benchmark");
  const [keyword, setKeyword] = useState("pintura predial");
  const [uf, setUf] = useState("SP");
  const [estimatedValue, setEstimatedValue] = useState("");
  const [catalogType, setCatalogType] = useState("ALL");

  const [benchResult, setBenchResult] = useState<any>(null);
  const [compResult, setCompResult] = useState<any>(null);
  const [catResult, setCatResult] = useState<any>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [copiedCode, setCopiedCode] = useState("");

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
          if (def.niche) setKeyword(def.niche);
          if (def.uf && UFS.includes(String(def.uf).toUpperCase())) {
            setUf(String(def.uf).toUpperCase());
          }
        }
      })
      .catch(() => {});
  }, []);

  const remaining = Math.max(0, TRIAL_LIMIT - runsUsed);

  const consumeTrialRun = () => {
    if (isUnlimited) return true;
    if (remaining <= 0) {
      setError("Você atingiu o limite de 3 consultas gratuitas no Mercado Atlas durante o teste de 15 dias.");
      return false;
    }
    const next = runsUsed + 1;
    setRunsUsed(next);
    try {
      localStorage.setItem(STORAGE_KEY, String(next));
    } catch {}
    return true;
  };

  const handleRunBenchmark = async (e?: React.FormEvent) => {
    if (e) e.preventDefault();
    if (!keyword.trim()) return;
    if (!consumeTrialRun()) return;
    setLoading(true);
    setError("");
    try {
      const [bRes, cRes] = await Promise.all([
        api.biddingPriceBenchmark(keyword.trim(), uf, parseFloat(estimatedValue) || 0),
        api.biddingMarketCompetitors(keyword.trim(), uf, 90),
      ]);
      if (bRes.ok) setBenchResult(await bRes.json());
      if (cRes.ok) setCompResult(await cRes.json());
    } catch {
      setError("Não foi possível consultar o Benchmark de Preços agora.");
    } finally {
      setLoading(false);
    }
  };

  const handleSearchCatalog = async (e?: React.FormEvent) => {
    if (e) e.preventDefault();
    if (!keyword.trim()) return;
    if (!consumeTrialRun()) return;
    setLoading(true);
    setError("");
    try {
      const res = await api.biddingCatalogSearch(keyword.trim(), catalogType);
      if (res.ok) {
        setCatResult(await res.json());
      } else {
        setError("Não foi possível consultar o catálogo CATMAT/CATSER agora.");
      }
    } catch {
      setError("Falha de conexão com o catálogo oficial.");
    } finally {
      setLoading(false);
    }
  };

  const handlePrintBenchmarkA4 = () => {
    if (!benchResult) return;
    const w = window.open("", "_blank", "width=880,height=980");
    if (!w) return;
    const median = Number(benchResult.median || benchResult.median_price || 0);
    const minP = Number(benchResult.min_price || benchResult.min || 0);
    const maxP = Number(benchResult.max_price || benchResult.max || 0);
    const sample = Number(benchResult.sample_size || benchResult.count || 0);
    w.document.write(`<!doctype html><html lang="pt-BR"><head><meta charset="utf-8" /><title>Benchmark Mercado Atlas</title><style>@page{size:A4;margin:18mm}body{font-family:"Segoe UI",Arial,sans-serif;color:#0f172a;line-height:1.6;font-size:12px}.h{border-bottom:2px solid #E04400;padding-bottom:10px;margin-bottom:16px}</style></head><body>
      <div class="h"><strong>Mercado Atlas · Benchmark de Preços Homologados (Prospect-On)</strong><br/>Objeto: ${keyword} | UF: ${uf}</div>
      <p><strong>Amostra analisada:</strong> ${sample} registro(s) públicos</p>
      <p><strong>Mediana limpa (sem outliers):</strong> ${brl(median)}</p>
      <p><strong>Faixa praticada:</strong> ${brl(minP)} a ${brl(maxP)}</p>
      <p>${benchResult.summary || benchResult.insight || ""}</p>
    </body></html>`);
    w.document.close();
    w.focus();
    w.print();
  };

  const medianVal = Number(benchResult?.median || benchResult?.median_price || 0);
  const minVal = Number(benchResult?.min_price || benchResult?.min || 0);
  const maxVal = Number(benchResult?.max_price || benchResult?.max || 0);
  const sampleCount = Number(benchResult?.sample_size || benchResult?.count || 0);

  return (
    <div className="w-full max-w-[1440px] mx-auto px-4 sm:px-6 lg:px-8 py-5 space-y-5">
      {/* Cabeçalho Unificado com Logomarca Exclusiva */}
      <div className="rounded-2xl border border-brand/25 bg-elevated p-5 space-y-4">
        <div className="flex flex-col lg:flex-row lg:items-center justify-between gap-4">
          <div className="flex items-start sm:items-center gap-4">
            <img
              src="/tools/logo-mercado-atlas.webp"
              alt="Logomarca Mercado Atlas · Preços & CATMAT"
              className="w-16 h-16 rounded-2xl border border-amber-500/35 shadow-lg shadow-[#E04400]/15 shrink-0 object-cover"
            />
            <div className="space-y-1">
              <span className="inline-flex items-center gap-1 px-2.5 py-0.5 rounded-full bg-brand/15 text-brand-ink text-[10px] font-bold uppercase tracking-wider">
                Inteligência de Preços · Atlas
              </span>
              <h1 className="text-lg sm:text-xl font-bold text-ink tracking-tight">
                Mercado Atlas · Preços Homologados &amp; CATMAT
              </h1>
              <p className="text-xs text-ink-secondary max-w-2xl leading-relaxed">
                Consulte preços praticados em contratações públicas, calcule a <strong>mediana limpa sem outliers</strong>, mapeie concorrentes e pesquise códigos oficiais <strong>CATMAT / CATSER</strong> antes de montar sua proposta.
              </p>
            </div>
          </div>

          <div className="flex items-center gap-2.5 shrink-0">
            {isUnlimited ? (
              <span className="h-9 px-3 rounded-xl border border-emerald-500/30 bg-emerald-500/10 text-emerald-300 text-xs font-semibold inline-flex items-center gap-1.5">
                <Crown size={13} />
                <span>Acesso Ilimitado</span>
              </span>
            ) : (
              <div className="flex items-center gap-2 rounded-xl border border-amber-500/25 bg-[#0B101B] px-3 py-1.5 text-[11px]">
                <span className="text-slate-300 tabular-nums">
                  <strong className="text-white">{remaining}/{TRIAL_LIMIT}</strong> consultas no teste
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

        {/* Sub-abas */}
        <div className="flex items-center gap-2 pt-3 border-t border-hairline">
          <button
            type="button"
            onClick={() => setTab("benchmark")}
            className={`h-9 px-3.5 rounded-xl text-xs font-semibold inline-flex items-center gap-1.5 cursor-pointer ${
              tab === "benchmark"
                ? "bg-brand text-white"
                : "bg-surface border border-hairline text-ink-secondary hover:text-ink"
            }`}
          >
            <BarChart3 size={14} />
            <span>Benchmark de Preços &amp; Concorrentes</span>
          </button>
          <button
            type="button"
            onClick={() => setTab("catmat")}
            className={`h-9 px-3.5 rounded-xl text-xs font-semibold inline-flex items-center gap-1.5 cursor-pointer ${
              tab === "catmat"
                ? "bg-brand text-white"
                : "bg-surface border border-hairline text-ink-secondary hover:text-ink"
            }`}
          >
            <BookOpen size={14} />
            <span>Catálogo Oficial CATMAT / CATSER</span>
          </button>
        </div>
      </div>

      {error && (
        <div className="rounded-xl border border-rose-500/40 bg-rose-500/10 p-4 text-xs text-rose-300 flex flex-wrap items-center justify-between gap-2">
          <span>{error}</span>
          <Link href="/planos" className="font-semibold text-amber-300 hover:underline inline-flex items-center gap-1">
            <span>Conhecer Planos</span>
            <ArrowRight size={12} />
          </Link>
        </div>
      )}

      {/* ABA 1: BENCHMARK DE PREÇOS */}
      {tab === "benchmark" && (
        <div className="space-y-4">
          <form
            onSubmit={handleRunBenchmark}
            className="rounded-2xl border border-hairline bg-elevated p-5 grid grid-cols-1 sm:grid-cols-12 gap-3 items-end text-xs"
          >
            <label className="sm:col-span-5 space-y-1">
              <span className="text-[11px] font-medium text-ink-secondary">Serviço, material ou objeto</span>
              <input
                type="text"
                value={keyword}
                onChange={(e) => setKeyword(e.target.value)}
                placeholder="Ex.: pintura predial, ar condicionado, limpeza..."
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
              <span className="text-[11px] font-medium text-ink-secondary">Valor Edital (opcional)</span>
              <input
                type="number"
                value={estimatedValue}
                onChange={(e) => setEstimatedValue(e.target.value)}
                placeholder="R$"
                className="w-full h-10 px-3 rounded-xl border border-hairline-strong bg-surface text-ink font-mono"
              />
            </label>
            <div className="sm:col-span-3">
              <button
                type="submit"
                disabled={loading}
                className="w-full h-10 px-4 rounded-xl bg-brand hover:bg-brand-hover text-white text-xs font-semibold inline-flex items-center justify-center gap-2 cursor-pointer disabled:opacity-60"
              >
                <Search size={14} />
                <span>{loading ? "Analisando preços..." : "Pesquisar Mercado Atlas"}</span>
              </button>
            </div>
          </form>

          {benchResult && (
            <div className="rounded-2xl border border-hairline bg-elevated p-5 space-y-4">
              <div className="flex flex-wrap items-center justify-between gap-3">
                <div>
                  <h2 className="text-sm font-bold text-ink">
                    Benchmark · {keyword} ({uf})
                  </h2>
                  <p className="text-xs text-ink-muted">
                    Base pública analisada: {sampleCount} contratação(ões)
                  </p>
                </div>
                <div className="flex items-center gap-2">
                  <button
                    type="button"
                    onClick={handlePrintBenchmarkA4}
                    className="h-9 px-3.5 rounded-xl bg-[#E04400] hover:bg-[#c83b00] text-white text-xs font-semibold inline-flex items-center gap-1.5 cursor-pointer"
                  >
                    <Printer size={13} />
                    <span>Baixar A4</span>
                  </button>
                  <a
                    href={`https://wa.me/?text=${encodeURIComponent(
                      `*Mercado Atlas · Benchmark (${keyword} / ${uf})*\nMediana limpa: ${brl(medianVal)}\nFaixa: ${brl(minVal)} a ${brl(maxVal)}\nAmostra: ${sampleCount} contratos públicos`
                    )}`}
                    target="_blank"
                    rel="noopener noreferrer"
                    className="h-9 px-3.5 rounded-xl bg-emerald-600 hover:bg-emerald-500 text-white text-xs font-semibold inline-flex items-center gap-1.5"
                  >
                    <MessageCircle size={13} />
                    <span>WhatsApp</span>
                  </a>
                </div>
              </div>

              <div className="grid grid-cols-1 sm:grid-cols-3 gap-3">
                <div className="rounded-xl border border-brand/35 bg-brand/[0.06] p-4">
                  <p className="text-[11px] text-brand-ink font-semibold">Mediana Limpa (sem outliers)</p>
                  <p className="text-xl font-bold text-ink tabular-nums mt-1">{brl(medianVal)}</p>
                </div>
                <div className="rounded-xl border border-hairline bg-surface p-4">
                  <p className="text-[11px] text-ink-muted">Menor Valor Registrado</p>
                  <p className="text-xl font-bold text-emerald-400 tabular-nums mt-1">{brl(minVal)}</p>
                </div>
                <div className="rounded-xl border border-hairline bg-surface p-4">
                  <p className="text-[11px] text-ink-muted">Maior Valor Registrado</p>
                  <p className="text-xl font-bold text-ink tabular-nums mt-1">{brl(maxVal)}</p>
                </div>
              </div>

              {Array.isArray(compResult?.top_competitors) && compResult.top_competitors.length > 0 && (
                <div className="space-y-2 pt-2 border-t border-hairline">
                  <p className="text-xs font-bold text-ink flex items-center gap-1.5">
                    <TrendingUp size={14} className="text-amber-400" />
                    <span>Principais Vencedores / Concorrentes identificados</span>
                  </p>
                  <div className="grid grid-cols-1 md:grid-cols-2 gap-2 text-xs">
                    {compResult.top_competitors.slice(0, 6).map((c: any, i: number) => (
                      <div key={i} className="rounded-xl border border-hairline bg-surface p-3 flex items-center justify-between gap-2">
                        <span className="font-semibold text-ink truncate">{c.name || c.fornecedor || "Fornecedor"}</span>
                        <span className="text-[11px] text-amber-300 font-mono shrink-0">
                          {c.wins || c.count || 1} contrato(s)
                        </span>
                      </div>
                    ))}
                  </div>
                </div>
              )}
            </div>
          )}
        </div>
      )}

      {/* ABA 2: CATMAT / CATSER */}
      {tab === "catmat" && (
        <div className="space-y-4">
          <form
            onSubmit={handleSearchCatalog}
            className="rounded-2xl border border-hairline bg-elevated p-5 grid grid-cols-1 sm:grid-cols-12 gap-3 items-end text-xs"
          >
            <label className="sm:col-span-6 space-y-1">
              <span className="text-[11px] font-medium text-ink-secondary">Descrição ou código CATMAT / CATSER</span>
              <input
                type="text"
                value={keyword}
                onChange={(e) => setKeyword(e.target.value)}
                placeholder="Ex.: pintura, tinta acrílica, manutenção predial..."
                className="w-full h-10 px-3 rounded-xl border border-hairline-strong bg-surface text-ink focus:outline-none focus:border-brand"
              />
            </label>
            <label className="sm:col-span-3 space-y-1">
              <span className="text-[11px] font-medium text-ink-secondary">Tipo de Catálogo</span>
              <select
                value={catalogType}
                onChange={(e) => setCatalogType(e.target.value)}
                className="w-full h-10 px-2.5 rounded-xl border border-hairline-strong bg-surface text-ink"
              >
                <option value="ALL">Todos (CATMAT + CATSER)</option>
                <option value="CATMAT">Materiais (CATMAT)</option>
                <option value="CATSER">Serviços (CATSER)</option>
              </select>
            </label>
            <div className="sm:col-span-3">
              <button
                type="submit"
                disabled={loading}
                className="w-full h-10 px-4 rounded-xl bg-brand hover:bg-brand-hover text-white text-xs font-semibold inline-flex items-center justify-center gap-2 cursor-pointer disabled:opacity-60"
              >
                <Search size={14} />
                <span>{loading ? "Consultando..." : "Buscar no Catálogo"}</span>
              </button>
            </div>
          </form>

          {catResult && (
            <div className="rounded-2xl border border-hairline bg-elevated p-5 space-y-3">
              <p className="text-xs font-bold text-ink">
                Resultados CATMAT / CATSER ({(catResult.items || []).length})
              </p>
              <div className="space-y-2">
                {(catResult.items || []).slice(0, 20).map((it: any, i: number) => {
                  const code = String(it.code || it.codigo || i);
                  return (
                    <div
                      key={`${code}-${i}`}
                      className="rounded-xl border border-hairline bg-surface p-3 flex items-center justify-between gap-3 text-xs"
                    >
                      <div className="min-w-0">
                        <div className="flex items-center gap-2">
                          <span className="px-2 py-0.5 rounded bg-amber-500/15 text-amber-300 font-mono text-[10px] font-bold">
                            {it.type || "CAT"} {code}
                          </span>
                        </div>
                        <p className="font-semibold text-ink mt-1">{it.description || it.descricao || it.name}</p>
                      </div>
                      <button
                        type="button"
                        onClick={async () => {
                          try {
                            await navigator.clipboard.writeText(code);
                            setCopiedCode(code);
                            setTimeout(() => setCopiedCode(""), 2000);
                          } catch {}
                        }}
                        className="h-8 px-2.5 rounded-lg border border-hairline bg-elevated hover:bg-hover text-[11px] text-ink-secondary inline-flex items-center gap-1 cursor-pointer shrink-0"
                      >
                        {copiedCode === code ? <Check size={12} className="text-emerald-400" /> : <Copy size={12} />}
                        <span>{copiedCode === code ? "Copiado" : "Código"}</span>
                      </button>
                    </div>
                  );
                })}
              </div>
            </div>
          )}
        </div>
      )}

      <DrLiCredibilitySeals />
    </div>
  );
}
