"use client";

import React, { useEffect, useState } from "react";
import {
  Search,
  Globe,
  MapPin,
  Calendar,
  Filter,
  FileText,
  ExternalLink,
  Bookmark,
  Trash2,
  Sparkles,
  FileSpreadsheet,
  Loader2,
  Link2,
  History,
  CheckCircle2,
  Building2,
} from "lucide-react";
import { api } from "../lib/api";
import CloudDossierA4Modal from "./CloudDossierA4Modal";

const UFS_BRASIL = [
  "BRASIL",
  "AC", "AL", "AP", "AM", "BA", "CE", "DF", "ES", "GO", "MA",
  "MT", "MS", "MG", "PA", "PB", "PR", "PE", "PI", "RJ", "RN",
  "RS", "RO", "RR", "SC", "SP", "SE", "TO",
];

const MODALIDADES = [
  { value: "", label: "Todas (Pregão + Dispensa)" },
  { value: "6", label: "Pregão Eletrônico" },
  { value: "8", label: "Dispensa de Licitação" },
  { value: "4", label: "Concorrência Eletrônica" },
  { value: "9", label: "Inexigibilidade" },
];

export default function CloudBiddingWorkspace() {
  const [subTab, setSubTab] = useState<"search" | "saved">("search");
  const [userName, setUserName] = useState("");

  // Filtros de busca
  const [keyword, setKeyword] = useState("");
  const [uf, setUf] = useState("BRASIL");
  const [city, setCity] = useState("");
  const [dateFrom, setDateFrom] = useState(() => {
    const d = new Date();
    d.setDate(d.getDate() - 30);
    return d.toISOString().slice(0, 10);
  });
  const [dateTo, setDateTo] = useState(() => new Date().toISOString().slice(0, 10));
  const [modality, setModality] = useState("");

  const [searching, setSearching] = useState(false);
  const [searchError, setSearchError] = useState("");
  const [results, setResults] = useState<any[]>([]);
  const [totalRegistros, setTotalRegistros] = useState<number>(0);

  const [history, setHistory] = useState<any[]>([]);
  const [savedItems, setSavedItems] = useState<any[]>([]);
  const [loadingSaved, setLoadingSaved] = useState(false);

  const [generatingId, setGeneratingId] = useState<string | null>(null);
  const [savingId, setSavingId] = useState<string | null>(null);

  // Modal A4
  const [a4Modal, setA4Modal] = useState<{
    open: boolean;
    mode: "dossier" | "spreadsheet";
    dossier?: any;
  }>({ open: false, mode: "dossier" });

  useEffect(() => {
    try {
      const u = JSON.parse(localStorage.getItem("currentUser") || "{}");
      setUserName(u.name || u.email || "");
    } catch {}

    // Carregar personificação do usuário + histórico + planilha salva
    api.getPersonalization()
      .then((r) => (r.ok ? r.json() : null))
      .then((p) => {
        if (p?.niche) setKeyword(p.niche);
        if (p?.target_ufs && UFS_BRASIL.includes(p.target_ufs.split(",")[0].trim().toUpperCase())) {
          setUf(p.target_ufs.split(",")[0].trim().toUpperCase());
        }
      })
      .catch(() => {});

    loadHistory();
    loadSaved();
  }, []);

  const loadHistory = async () => {
    try {
      const res = await api.biddingHistory();
      if (res.ok) {
        const d = await res.json();
        setHistory(d.items || []);
      }
    } catch {}
  };

  const loadSaved = async () => {
    try {
      setLoadingSaved(true);
      const res = await api.biddingSaved();
      if (res.ok) {
        const d = await res.json();
        setSavedItems(d.items || []);
      }
    } catch {
    } finally {
      setLoadingSaved(false);
    }
  };

  const handleSearch = async (e?: React.FormEvent) => {
    if (e) e.preventDefault();
    setSearching(true);
    setSearchError("");
    try {
      const res = await api.biddingSearch({
        keyword: keyword.trim(),
        niche: keyword.trim(),
        uf,
        city: city.trim(),
        date_from: dateFrom,
        date_to: dateTo,
        modality,
        page: 1,
        page_size: 15,
      });
      if (!res.ok) {
        const err = await res.json().catch(() => ({}));
        throw new Error(err.detail || "Erro ao consultar PNCP");
      }
      const data = await res.json();
      setResults(data.items || []);
      setTotalRegistros(data.total_registros || 0);
      loadHistory();
    } catch (err: any) {
      setSearchError(err.message || "Falha na busca PNCP.");
    } finally {
      setSearching(false);
    }
  };

  const handleGenerateDossier = async (opp: any) => {
    if (opp.dossier) {
      setA4Modal({ open: true, mode: "dossier", dossier: opp.dossier });
      return;
    }
    setGeneratingId(opp.pncp_id);
    try {
      const res = await api.biddingDossier(opp, true);
      if (!res.ok) {
        const err = await res.json().catch(() => ({}));
        throw new Error(err.detail || "Erro ao gerar dossiê");
      }
      const data = await res.json();
      setA4Modal({ open: true, mode: "dossier", dossier: data.dossier });
      loadSaved();
    } catch (err: any) {
      alert(err.message || "Erro ao gerar dossiê.");
    } finally {
      setGeneratingId(null);
    }
  };

  const handleSaveOpportunity = async (opp: any) => {
    setSavingId(opp.pncp_id);
    try {
      const res = await api.biddingSave(opp);
      if (res.ok) {
        await loadSaved();
      }
    } finally {
      setSavingId(null);
    }
  };

  const handleDeleteSaved = async (pncpId: string) => {
    await api.biddingDeleteSaved(pncpId);
    await loadSaved();
  };

  const isSaved = (pncpId: string) => savedItems.some((s) => s.pncp_id === pncpId);

  return (
    <div className="space-y-6">
      {/* Sub-tabs: Busca Global vs Minha Planilha */}
      <div className="flex flex-wrap items-center justify-between gap-3 bg-slate-900/70 border border-white/10 rounded-2xl p-2">
        <div className="flex flex-wrap gap-2">
          <button
            onClick={() => setSubTab("search")}
            className={`px-4 py-2.5 rounded-xl text-xs font-black flex items-center gap-2 transition-all cursor-pointer ${
              subTab === "search"
                ? "bg-yellow-400 text-slate-950 shadow-lg"
                : "text-slate-300 hover:bg-white/5"
            }`}
          >
            <Globe size={15} />
            <span>Busca Global PNCP (Qualquer Nicho)</span>
          </button>

          <button
            onClick={() => { setSubTab("saved"); loadSaved(); }}
            className={`px-4 py-2.5 rounded-xl text-xs font-black flex items-center gap-2 transition-all cursor-pointer ${
              subTab === "saved"
                ? "bg-yellow-400 text-slate-950 shadow-lg"
                : "text-slate-300 hover:bg-white/5"
            }`}
          >
            <FileSpreadsheet size={15} />
            <span>Minha Planilha Salva ({savedItems.length})</span>
          </button>
        </div>

        {savedItems.length > 0 && (
          <button
            onClick={() => setA4Modal({ open: true, mode: "spreadsheet" })}
            className="px-4 py-2.5 rounded-xl bg-emerald-500/15 hover:bg-emerald-500/25 border border-emerald-500/30 text-emerald-300 font-black text-xs flex items-center gap-2 transition-all cursor-pointer"
          >
            <FileText size={15} />
            <span>Abrir Planilha em Folha A4 (PDF / WhatsApp)</span>
          </button>
        )}
      </div>

      {subTab === "search" ? (
        <>
          {/* Painel de Filtros Completo */}
          <form
            onSubmit={handleSearch}
            className="bg-slate-900/70 border border-white/10 rounded-3xl p-5 sm:p-6 space-y-4 shadow-xl"
          >
            <div className="flex items-center gap-2 text-yellow-400 text-xs font-black uppercase tracking-widest">
              <Filter size={15} />
              <span>Filtros Avançados — Licitações & Dispensas (Brasil Todo)</span>
            </div>

            <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-6 gap-3">
              <div className="lg:col-span-2 space-y-1">
                <label className="text-[10px] font-bold uppercase text-slate-400">Nicho ou Palavra-Chave</label>
                <div className="relative">
                  <Search size={15} className="absolute left-3.5 top-1/2 -translate-y-1/2 text-slate-500" />
                  <input
                    type="text"
                    value={keyword}
                    onChange={(e) => setKeyword(e.target.value)}
                    placeholder="Ex: pintura, energia solar, limpeza, TI..."
                    className="w-full bg-slate-950/80 border border-white/10 rounded-xl pl-10 pr-3 py-2.5 text-sm text-white placeholder-slate-500 focus:border-yellow-400 outline-none"
                  />
                </div>
              </div>

              <div className="space-y-1">
                <label className="text-[10px] font-bold uppercase text-slate-400">Estado / Abrangência</label>
                <select
                  value={uf}
                  onChange={(e) => setUf(e.target.value)}
                  className="w-full bg-slate-950/80 border border-white/10 rounded-xl px-3 py-2.5 text-sm text-white focus:border-yellow-400 outline-none"
                >
                  {UFS_BRASIL.map((u) => (
                    <option key={u} value={u}>
                      {u === "BRASIL" ? "🇧🇷 Brasil Todo" : u}
                    </option>
                  ))}
                </select>
              </div>

              <div className="space-y-1">
                <label className="text-[10px] font-bold uppercase text-slate-400">Cidade / Município</label>
                <div className="relative">
                  <MapPin size={15} className="absolute left-3 top-1/2 -translate-y-1/2 text-slate-500" />
                  <input
                    type="text"
                    value={city}
                    onChange={(e) => setCity(e.target.value)}
                    placeholder="Qualquer cidade"
                    className="w-full bg-slate-950/80 border border-white/10 rounded-xl pl-9 pr-3 py-2.5 text-sm text-white placeholder-slate-500 focus:border-yellow-400 outline-none"
                  />
                </div>
              </div>

              <div className="space-y-1">
                <label className="text-[10px] font-bold uppercase text-slate-400">Data Inicial</label>
                <div className="relative">
                  <Calendar size={14} className="absolute left-3 top-1/2 -translate-y-1/2 text-slate-500" />
                  <input
                    type="date"
                    value={dateFrom}
                    onChange={(e) => setDateFrom(e.target.value)}
                    className="w-full bg-slate-950/80 border border-white/10 rounded-xl pl-9 pr-2 py-2.5 text-xs text-white focus:border-yellow-400 outline-none"
                  />
                </div>
              </div>

              <div className="space-y-1">
                <label className="text-[10px] font-bold uppercase text-slate-400">Data Final</label>
                <div className="relative">
                  <Calendar size={14} className="absolute left-3 top-1/2 -translate-y-1/2 text-slate-500" />
                  <input
                    type="date"
                    value={dateTo}
                    onChange={(e) => setDateTo(e.target.value)}
                    className="w-full bg-slate-950/80 border border-white/10 rounded-xl pl-9 pr-2 py-2.5 text-xs text-white focus:border-yellow-400 outline-none"
                  />
                </div>
              </div>
            </div>

            <div className="flex flex-wrap items-center justify-between gap-3 pt-1">
              <div className="flex items-center gap-2">
                <label className="text-[10px] font-bold uppercase text-slate-400">Modalidade:</label>
                <select
                  value={modality}
                  onChange={(e) => setModality(e.target.value)}
                  className="bg-slate-950/80 border border-white/10 rounded-xl px-3 py-2 text-xs text-white focus:border-yellow-400 outline-none"
                >
                  {MODALIDADES.map((m) => (
                    <option key={m.value} value={m.value}>{m.label}</option>
                  ))}
                </select>
              </div>

              <button
                type="submit"
                disabled={searching}
                className="px-6 py-3 rounded-2xl bg-yellow-400 hover:bg-yellow-300 text-slate-950 font-black text-xs uppercase tracking-wider flex items-center gap-2 transition-all cursor-pointer shadow-lg shadow-yellow-500/20"
              >
                {searching ? <Loader2 size={16} className="animate-spin" /> : <Search size={16} />}
                <span>{searching ? "Buscando no PNCP..." : "Buscar Oportunidades Reais"}</span>
              </button>
            </div>

            {/* Histórico recente de buscas do usuário */}
            {history.length > 0 && (
              <div className="pt-2 border-t border-white/5 flex flex-wrap items-center gap-2">
                <span className="text-[10px] font-bold uppercase text-slate-500 flex items-center gap-1">
                  <History size={12} /> Suas buscas recentes:
                </span>
                {history.slice(0, 6).map((h) => (
                  <button
                    key={h.id}
                    type="button"
                    onClick={() => {
                      setKeyword(h.query || h.niche || "");
                      setUf(h.uf || "BRASIL");
                      setCity(h.city || "");
                    }}
                    className="px-2.5 py-1 rounded-lg bg-white/5 hover:bg-white/10 text-[11px] text-slate-300 border border-white/10 transition-all cursor-pointer"
                  >
                    {h.query || "Geral"} • {h.uf}{h.city ? `/${h.city}` : ""} ({h.total_found})
                  </button>
                ))}
              </div>
            )}
          </form>

          {searchError && (
            <div className="p-4 rounded-2xl bg-red-500/10 border border-red-500/30 text-red-300 text-xs font-bold">
              {searchError}
            </div>
          )}

          {/* Lista de Resultados */}
          {results.length > 0 && (
            <div className="space-y-3">
              <div className="flex items-center justify-between text-xs text-slate-400 px-1">
                <span>
                  Exibindo <strong className="text-white">{results.length}</strong> oportunidade(s) com links oficiais
                  {totalRegistros > results.length ? ` (de ${totalRegistros} no PNCP)` : ""}
                </span>
              </div>

              {results.map((opp) => {
                const anexos: any[] = opp.edital_links || [];
                const alreadySaved = isSaved(opp.pncp_id);
                return (
                  <div
                    key={opp.pncp_id}
                    className="bg-slate-900/75 border border-white/10 hover:border-yellow-400/30 rounded-2xl p-5 transition-all space-y-3"
                  >
                    <div className="flex flex-col lg:flex-row lg:items-start lg:justify-between gap-3">
                      <div className="space-y-1.5 flex-1">
                        <div className="flex flex-wrap items-center gap-2">
                          <span className="px-2.5 py-0.5 rounded-full bg-yellow-400/15 text-yellow-300 border border-yellow-400/30 text-[10px] font-black uppercase">
                            {opp.modality}
                          </span>
                          <span className="text-xs font-bold text-slate-400">
                            {opp.city}/{opp.uf} • Edital {opp.edital_number}
                          </span>
                          <span className="text-[11px] text-slate-500">Sessão: {opp.session_date}</span>
                        </div>
                        <h3 className="text-base font-black text-white flex items-center gap-2">
                          <Building2 size={16} className="text-yellow-400 shrink-0" />
                          <span>{opp.orgao}</span>
                        </h3>
                        <p className="text-xs text-slate-300 leading-relaxed">{opp.objeto}</p>
                      </div>

                      <div className="lg:text-right shrink-0 space-y-1">
                        <p className="text-[10px] uppercase font-bold text-slate-400">Valor Estimado</p>
                        <p className="text-lg font-black text-emerald-400">
                          {Number(opp.estimated_value || 0) > 0
                            ? Number(opp.estimated_value).toLocaleString("pt-BR", {
                                style: "currency",
                                currency: "BRL",
                              })
                            : "Sigiloso"}
                        </p>
                      </div>
                    </div>

                    {/* Links Oficiais do Edital e Anexos */}
                    <div className="bg-slate-950/70 border border-white/5 rounded-xl p-3 space-y-2">
                      <div className="flex flex-wrap items-center justify-between gap-2">
                        <span className="text-[10px] font-black uppercase tracking-wider text-slate-400 flex items-center gap-1.5">
                          <Link2 size={13} className="text-yellow-400" />
                          Fontes Oficiais (Edital & Anexos para Download):
                        </span>
                        <a
                          href={opp.pncp_url}
                          target="_blank"
                          rel="noopener noreferrer"
                          className="text-xs font-bold text-cyan-400 hover:text-cyan-300 inline-flex items-center gap-1"
                        >
                          Portal PNCP <ExternalLink size={12} />
                        </a>
                      </div>

                      {anexos.length > 0 ? (
                        <div className="flex flex-wrap gap-2">
                          {anexos.map((ax, i) => (
                            <a
                              key={i}
                              href={ax.url}
                              target="_blank"
                              rel="noopener noreferrer"
                              className="px-2.5 py-1.5 rounded-lg bg-white/5 hover:bg-white/10 border border-white/10 text-[11px] text-slate-200 inline-flex items-center gap-1.5 transition-all"
                              title={`${ax.tipo} • ${ax.data_publicacao}`}
                            >
                              <FileText size={12} className="text-yellow-400" />
                              <span className="max-w-[200px] truncate">{ax.titulo}</span>
                              <ExternalLink size={11} className="text-slate-400" />
                            </a>
                          ))}
                        </div>
                      ) : (
                        <p className="text-[11px] text-slate-500">
                          Consulte os anexos diretamente no link oficial do Portal PNCP acima.
                        </p>
                      )}
                    </div>

                    {/* Ações */}
                    <div className="flex flex-wrap items-center justify-end gap-2 pt-1">
                      <button
                        onClick={() => handleSaveOpportunity(opp)}
                        disabled={savingId === opp.pncp_id || alreadySaved}
                        className={`px-4 py-2 rounded-xl text-xs font-bold flex items-center gap-1.5 transition-all cursor-pointer ${
                          alreadySaved
                            ? "bg-emerald-500/15 text-emerald-300 border border-emerald-500/30"
                            : "bg-white/5 hover:bg-white/10 text-slate-200 border border-white/10"
                        }`}
                      >
                        {alreadySaved ? <CheckCircle2 size={14} /> : <Bookmark size={14} />}
                        <span>{alreadySaved ? "Salva na Planilha" : "Salvar na Planilha"}</span>
                      </button>

                      <button
                        onClick={() => handleGenerateDossier(opp)}
                        disabled={generatingId === opp.pncp_id}
                        className="px-4 py-2 rounded-xl bg-yellow-400 hover:bg-yellow-300 text-slate-950 font-black text-xs flex items-center gap-1.5 transition-all cursor-pointer"
                      >
                        {generatingId === opp.pncp_id ? (
                          <Loader2 size={14} className="animate-spin" />
                        ) : (
                          <Sparkles size={14} />
                        )}
                        <span>
                          {generatingId === opp.pncp_id
                            ? "Hermes & Laya analisando..."
                            : "Gerar Dossiê A4 (Hermes + Laya)"}
                        </span>
                      </button>
                    </div>
                  </div>
                );
              })}
            </div>
          )}
        </>
      ) : (
        /* TAB: MINHA PLANILHA SALVA */
        <div className="bg-slate-900/70 border border-white/10 rounded-3xl p-5 sm:p-6 space-y-4">
          <div className="flex flex-wrap items-center justify-between gap-3">
            <div>
              <h3 className="text-base font-black text-white">Minha Planilha de Oportunidades Salvas</h3>
              <p className="text-xs text-slate-400">
                Dados isolados da sua conta. Exporte em Folha A4 para imprimir ou enviar pelo WhatsApp.
              </p>
            </div>
            <button
              onClick={() => setA4Modal({ open: true, mode: "spreadsheet" })}
              className="px-4 py-2.5 rounded-xl bg-yellow-400 hover:bg-yellow-300 text-slate-950 font-black text-xs flex items-center gap-2 cursor-pointer"
            >
              <FileText size={15} />
              <span>Exportar Planilha A4 (PDF / WhatsApp)</span>
            </button>
          </div>

          {loadingSaved ? (
            <div className="py-10 text-center text-slate-400 text-xs">Carregando sua planilha...</div>
          ) : savedItems.length === 0 ? (
            <div className="py-10 text-center text-slate-400 text-xs">
              Você ainda não salvou oportunidades. Faça uma busca na aba ao lado e clique em "Salvar na Planilha" ou "Gerar Dossiê A4".
            </div>
          ) : (
            <div className="space-y-3">
              {savedItems.map((it) => (
                <div
                  key={it.id}
                  className="bg-slate-950/70 border border-white/10 rounded-2xl p-4 flex flex-col lg:flex-row lg:items-center justify-between gap-3"
                >
                  <div className="space-y-1 flex-1">
                    <div className="flex flex-wrap items-center gap-2">
                      <span className="text-xs font-black text-white">{it.orgao}</span>
                      <span className="text-[11px] text-slate-400">({it.city}/{it.uf})</span>
                      {it.laya_status && (
                        <span className="px-2 py-0.5 rounded-full bg-emerald-500/15 text-emerald-300 text-[10px] font-black">
                          Laya: {it.laya_status} ({it.laya_score})
                        </span>
                      )}
                    </div>
                    <p className="text-xs text-slate-300 line-clamp-2">{it.objeto}</p>
                    <div className="flex flex-wrap items-center gap-3 text-[11px] text-slate-400">
                      <span>Edital: <strong className="text-slate-200">{it.edital_number}</strong></span>
                      <span>Sessão: <strong className="text-slate-200">{it.session_date}</strong></span>
                      <span>
                        Valor:{" "}
                        <strong className="text-emerald-400">
                          {Number(it.estimated_value || 0) > 0
                            ? Number(it.estimated_value).toLocaleString("pt-BR", {
                                style: "currency",
                                currency: "BRL",
                              })
                            : "Sigiloso"}
                        </strong>
                      </span>
                    </div>
                  </div>

                  <div className="flex flex-wrap items-center gap-2 shrink-0">
                    <a
                      href={it.pncp_url}
                      target="_blank"
                      rel="noopener noreferrer"
                      className="px-3 py-2 rounded-xl bg-white/5 hover:bg-white/10 text-cyan-300 text-xs font-bold inline-flex items-center gap-1"
                    >
                      PNCP <ExternalLink size={12} />
                    </a>
                    <button
                      onClick={() => handleGenerateDossier(it)}
                      disabled={generatingId === it.pncp_id}
                      className="px-3.5 py-2 rounded-xl bg-yellow-400 hover:bg-yellow-300 text-slate-950 font-black text-xs flex items-center gap-1.5 cursor-pointer"
                    >
                      <FileText size={14} />
                      <span>{it.dossier ? "Ver Folha A4" : "Gerar Dossiê A4"}</span>
                    </button>
                    <button
                      onClick={() => handleDeleteSaved(it.pncp_id)}
                      className="p-2 rounded-xl bg-red-500/10 hover:bg-red-500/20 text-red-400 cursor-pointer"
                      title="Remover da planilha"
                    >
                      <Trash2 size={15} />
                    </button>
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>
      )}

      {a4Modal.open && (
        <CloudDossierA4Modal
          mode={a4Modal.mode}
          dossier={a4Modal.dossier}
          savedItems={savedItems}
          userName={userName}
          onClose={() => setA4Modal({ open: false, mode: "dossier" })}
        />
      )}
    </div>
  );
}
