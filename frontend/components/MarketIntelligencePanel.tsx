"use client";

import React, { useState } from "react";
import { TrendingUp, Users, CalendarClock, Tag, Search, Loader2 } from "lucide-react";
import { api } from "../lib/api";

export default function MarketIntelligencePanel({
  defaultKeyword = "",
  defaultUf = "BRASIL",
  onSelectCatalogKeyword,
}: {
  defaultKeyword?: string;
  defaultUf?: string;
  onSelectCatalogKeyword?: (kw: string) => void;
}) {
  const [keyword, setKeyword] = useState(defaultKeyword);
  const [uf, setUf] = useState(defaultUf);
  const [loading, setLoading] = useState(false);
  const [benchmark, setBenchmark] = useState<any>(null);
  const [market, setMarket] = useState<any>(null);

  const [catQuery, setCatQuery] = useState(defaultKeyword);
  const [catType, setCatType] = useState("ALL");
  const [catLoading, setCatLoading] = useState(false);
  const [catItems, setCatItems] = useState<any[]>([]);

  const handleAnalyze = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!keyword.trim()) return;
    setLoading(true);
    try {
      const [bRes, mRes] = await Promise.all([
        api.biddingPriceBenchmark(keyword.trim(), uf),
        api.biddingMarketCompetitors(keyword.trim(), uf, 90),
      ]);
      if (bRes.ok) setBenchmark(await bRes.json());
      if (mRes.ok) setMarket(await mRes.json());
    } finally {
      setLoading(false);
    }
  };

  const handleCatalogSearch = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!catQuery.trim()) return;
    setCatLoading(true);
    try {
      const res = await api.biddingCatalogSearch(catQuery.trim(), catType);
      if (res.ok) {
        const d = await res.json();
        setCatItems(d.items || []);
      }
    } finally {
      setCatLoading(false);
    }
  };

  return (
    <div className="space-y-5">
      {/* Predição de Preços & Concorrentes */}
      <div className="bg-elevated border border-hairline rounded-xl p-5 sm:p-6 space-y-4 shadow-sm">
        <div className="flex items-center gap-2 text-brand-ink text-xs font-semibold uppercase tracking-wider">
          <TrendingUp size={16} />
          <span>Atlas — Inteligência de Mercado PNCP (Preços, Concorrentes & Contratos)</span>
        </div>

        <form onSubmit={handleAnalyze} className="grid grid-cols-1 sm:grid-cols-4 gap-3">
          <input
            value={keyword}
            onChange={(e) => setKeyword(e.target.value)}
            placeholder="Objeto / Serviço (ex: pintura predial, fibra óptica)"
            className="sm:col-span-2 px-3.5 py-2.5 rounded-xl bg-surface border border-hairline-strong text-xs text-ink"
            required
          />
          <input
            value={uf}
            onChange={(e) => setUf(e.target.value.toUpperCase())}
            placeholder="UF ou BRASIL"
            className="px-3.5 py-2.5 rounded-xl bg-surface border border-hairline-strong text-xs text-ink"
          />
          <button
            type="submit"
            disabled={loading}
            className="px-4 py-2.5 rounded-xl bg-brand hover:bg-brand-hover text-white font-medium text-xs flex items-center justify-center gap-2 cursor-pointer"
          >
            {loading ? <Loader2 size={14} className="animate-spin" /> : <Search size={14} />}
            <span>Analisar Mercado</span>
          </button>
        </form>

        {benchmark && (
          <div className="space-y-3 pt-2">
            <div className="grid grid-cols-2 sm:grid-cols-4 gap-3">
              <div className="p-3 rounded-xl bg-surface border border-hairline">
                <p className="text-[10px] font-medium text-ink-muted uppercase">Amostras PNCP</p>
                <p className="text-base font-semibold text-ink">{benchmark.statistics?.sample_size || 0}</p>
              </div>
              <div className="p-3 rounded-xl bg-surface border border-hairline">
                <p className="text-[10px] font-medium text-ink-muted uppercase">Mediana</p>
                <p className="text-base font-semibold text-ink">
                  {Number(benchmark.statistics?.median || 0).toLocaleString("pt-BR", { style: "currency", currency: "BRL" })}
                </p>
              </div>
              <div className="p-3 rounded-xl bg-surface border border-hairline">
                <p className="text-[10px] font-medium text-ink-muted uppercase">Mínimo</p>
                <p className="text-base font-semibold text-emerald-700">
                  {Number(benchmark.statistics?.min || 0).toLocaleString("pt-BR", { style: "currency", currency: "BRL" })}
                </p>
              </div>
              <div className="p-3 rounded-xl bg-surface border border-hairline">
                <p className="text-[10px] font-medium text-ink-muted uppercase">Alvo Sugerido</p>
                <p className="text-base font-semibold text-brand-ink">
                  {Number(benchmark.statistics?.recommended_target || 0).toLocaleString("pt-BR", { style: "currency", currency: "BRL" })}
                </p>
              </div>
            </div>
            <p className="text-[11px] text-ink-muted">{benchmark.statistics?.note}</p>
          </div>
        )}

        {market && (
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-4 pt-2">
            <div className="bg-surface border border-hairline rounded-xl p-4 space-y-2">
              <div className="flex items-center gap-1.5 text-xs font-semibold text-ink">
                <Users size={14} className="text-brand-ink" />
                <span>Principais Concorrentes ({market.competitors?.length || 0})</span>
              </div>
              {market.competitors?.length === 0 ? (
                <p className="text-[11px] text-ink-muted">Nenhum contrato recente encontrado para este filtro.</p>
              ) : (
                <div className="space-y-1.5 max-h-56 overflow-y-auto">
                  {market.competitors.slice(0, 8).map((c: any, i: number) => (
                    <div key={i} className="bg-white border border-hairline rounded-lg p-2.5 flex items-center justify-between gap-2 text-[11px]">
                      <div>
                        <p className="font-medium text-ink">{c.fornecedor}</p>
                        <p className="text-ink-muted">{c.contratos_count} contrato(s) • {c.ufs?.join(", ")}</p>
                      </div>
                      <span className="font-medium text-emerald-700">
                        {Number(c.valor_total || 0).toLocaleString("pt-BR", { style: "currency", currency: "BRL" })}
                      </span>
                    </div>
                  ))}
                </div>
              )}
            </div>

            <div className="bg-surface border border-hairline rounded-xl p-4 space-y-2">
              <div className="flex items-center gap-1.5 text-xs font-semibold text-ink">
                <CalendarClock size={14} className="text-brand-ink" />
                <span>Contratos a Vencer (Próximos 90 dias)</span>
              </div>
              {market.expiring_contracts?.length === 0 ? (
                <p className="text-[11px] text-ink-muted">Nenhum contrato próximo do vencimento encontrado para este filtro.</p>
              ) : (
                <div className="space-y-1.5 max-h-56 overflow-y-auto">
                  {market.expiring_contracts.slice(0, 8).map((ec: any, i: number) => (
                    <div key={i} className="bg-white border border-hairline rounded-lg p-2.5 text-[11px] space-y-0.5">
                      <div className="flex items-center justify-between gap-2">
                        <span className="font-medium text-ink line-clamp-1">{ec.orgao}</span>
                        <span className="px-2 py-0.5 rounded bg-amber-100 text-amber-800 font-medium text-[10px]">
                          {ec.dias_restantes}d
                        </span>
                      </div>
                      <p className="text-ink-muted line-clamp-1">{ec.objeto}</p>
                    </div>
                  ))}
                </div>
              )}
            </div>
          </div>
        )}
      </div>

      {/* Consulta CATMAT / CATSER */}
      <div className="bg-elevated border border-hairline rounded-xl p-5 sm:p-6 space-y-4 shadow-sm">
        <div className="flex items-center gap-2 text-ink text-xs font-semibold uppercase tracking-wider">
          <Tag size={15} />
          <span>Consulta Oficial CATMAT / CATSER (Compras.gov)</span>
        </div>

        <form onSubmit={handleCatalogSearch} className="grid grid-cols-1 sm:grid-cols-4 gap-3">
          <input
            value={catQuery}
            onChange={(e) => setCatQuery(e.target.value)}
            placeholder="Descreva o material ou serviço (ex: tinta acrílica, pintura)"
            className="sm:col-span-2 px-3.5 py-2.5 rounded-xl bg-surface border border-hairline-strong text-xs text-ink"
          />
          <select
            value={catType}
            onChange={(e) => setCatType(e.target.value)}
            className="px-3.5 py-2.5 rounded-xl bg-surface border border-hairline-strong text-xs text-ink"
          >
            <option value="ALL">CATMAT + CATSER</option>
            <option value="CATMAT">Apenas Materiais (CATMAT)</option>
            <option value="CATSER">Apenas Serviços (CATSER)</option>
          </select>
          <button
            type="submit"
            disabled={catLoading}
            className="px-4 py-2.5 rounded-xl bg-surface border border-hairline-strong text-ink hover:bg-canvas font-medium text-xs flex items-center justify-center gap-2 cursor-pointer"
          >
            {catLoading ? <Loader2 size={14} className="animate-spin" /> : <Search size={14} />}
            <span>Buscar Códigos</span>
          </button>
        </form>

        {catItems.length > 0 && (
          <div className="space-y-2 max-h-56 overflow-y-auto">
            {catItems.map((it, idx) => (
              <div key={idx} className="p-2.5 rounded-xl bg-surface border border-hairline flex items-center justify-between gap-3 text-xs">
                <div>
                  <span className="px-2 py-0.5 rounded bg-white border border-hairline-strong text-[10px] font-medium mr-2">
                    {it.tipo} #{it.codigo}
                  </span>
                  <span className="text-ink font-medium">{it.descricao}</span>
                </div>
                {onSelectCatalogKeyword && (
                  <button
                    type="button"
                    onClick={() => onSelectCatalogKeyword(it.descricao.split(" ").slice(0, 3).join(" "))}
                    className="px-2.5 py-1 rounded-lg bg-brand text-white text-[10px] font-medium shrink-0 cursor-pointer"
                  >
                    Usar na Busca
                  </button>
                )}
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
