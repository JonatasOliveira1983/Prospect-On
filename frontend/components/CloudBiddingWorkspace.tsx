"use client";

import React, { useEffect, useState } from "react";
import Link from "next/link";
import { useRouter, useSearchParams } from "next/navigation";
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
  MessageSquare,
  ShieldCheck,
  Bell,
  Kanban,
  TrendingUp,
  Radio,
  BookOpen,
  ChevronRight,
} from "lucide-react";
import { api } from "../lib/api";
import CloudDossierA4Modal from "./CloudDossierA4Modal";
import EditalToolsModal from "./EditalToolsModal";
import DocumentVaultPanel from "./DocumentVaultPanel";
import MarketIntelligencePanel from "./MarketIntelligencePanel";
import DisputeRoomPanel from "./DisputeRoomPanel";
import OracleChatBar from "./OracleChatBar";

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

const KANBAN_STAGES = [
  { key: "ANALISANDO", label: "Analisando", dot: "bg-sky-500" },
  { key: "DOSSIE_GERADO", label: "Dossiê Gerado", dot: "bg-brand" },
  { key: "HABILITACAO_OK", label: "Habilitação OK", dot: "bg-indigo-500" },
  { key: "PROPOSTA_ENVIADA", label: "Proposta Enviada", dot: "bg-amber-500" },
  { key: "EM_DISPUTA", label: "Em Disputa", dot: "bg-purple-500" },
  { key: "GANHA", label: "Ganha", dot: "bg-emerald-500" },
  { key: "PERDIDA", label: "Perdida", dot: "bg-red-500" },
] as const;

function getEffectiveKanbanStage(it: any): string {
  const raw = String(it?.pipeline_stage || "").toUpperCase();
  if (["HABILITACAO_OK", "PROPOSTA_ENVIADA", "EM_DISPUTA", "GANHA", "PERDIDA"].includes(raw)) {
    return raw;
  }
  if (it?.dossier) {
    return "DOSSIE_GERADO";
  }
  return "ANALISANDO";
}

function getNextKanbanStage(stage: string): { key: string; label: string } | null {
  const order = ["ANALISANDO", "DOSSIE_GERADO", "HABILITACAO_OK", "PROPOSTA_ENVIADA", "EM_DISPUTA", "GANHA"];
  const idx = order.indexOf((stage || "").toUpperCase());
  if (idx < 0 || idx >= order.length - 1) return null;
  const nextKey = order[idx + 1];
  const found = KANBAN_STAGES.find((s) => s.key === nextKey);
  return found ? { key: found.key, label: found.label } : null;
}

export default function CloudBiddingWorkspace() {
  const router = useRouter();
  const searchParams = useSearchParams();
  const urlTab = searchParams.get("tab") as "search" | "saved" | "vault" | "digest" | "market" | "dispute" | null;
  const [subTab, setSubTab] = useState<"search" | "saved" | "vault" | "digest" | "market" | "dispute">(
    urlTab && ["search", "saved", "vault", "digest", "market", "dispute"].includes(urlTab) ? urlTab : "search"
  );

  useEffect(() => {
    if (urlTab && ["search", "saved", "vault", "digest", "market", "dispute"].includes(urlTab)) {
      setSubTab(urlTab);
      if (urlTab === "saved") loadSaved();
      if (urlTab === "digest" && !digestData) handleRunDigest();
    }
  }, [urlTab]);

  const switchTab = (tab: "search" | "saved" | "vault" | "digest" | "market" | "dispute") => {
    setSubTab(tab);
    router.replace(`/captacao-oportunidades?tab=${tab}`, { scroll: false });
    if (tab === "saved") loadSaved();
    if (tab === "digest" && !digestData) handleRunDigest();
  };
  const [savedViewMode, setSavedViewMode] = useState<"list" | "kanban">("list");
  const [preparedDispute, setPreparedDispute] = useState<any>(null);
  const [toolsModal, setToolsModal] = useState<{ open: boolean; opp?: any; tab?: "ask" | "petition" }>({ open: false });
  const [digestData, setDigestData] = useState<any>(null);
  const [loadingDigest, setLoadingDigest] = useState(false);
  const [metrics, setMetrics] = useState<any>(null);
  const [showManualFilters, setShowManualFilters] = useState(false);
  const [savingBatch, setSavingBatch] = useState(false);
  const [batchMsg, setBatchMsg] = useState("");
  const [readingModal, setReadingModal] = useState<{ open: boolean; orgao: string; step: number }>({
    open: false,
    orgao: "",
    step: 0,
  });
  const [userName, setUserName] = useState("");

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

  const [selectedSearchIds, setSelectedSearchIds] = useState<string[]>([]);
  const [selectedSavedIds, setSelectedSavedIds] = useState<string[]>([]);
  const [deletingId, setDeletingId] = useState<string | null>(null);
  const [deletingBatch, setDeletingBatch] = useState(false);
  const [savedNotice, setSavedNotice] = useState("");

  const [generatingId, setGeneratingId] = useState<string | null>(null);
  const [savingId, setSavingId] = useState<string | null>(null);
  const [activeCompany, setActiveCompany] = useState<any>(null);

  const [a4Modal, setA4Modal] = useState<{
    open: boolean;
    mode: "dossier" | "spreadsheet";
    dossier?: any;
    opp?: any;
  }>({ open: false, mode: "dossier" });

  const loadActiveCompany = async () => {
    try {
      const res = await api.getUserCompanies();
      if (res.ok) {
        const d = await res.json();
        const list = d.items || [];
        const active = list.find((c: any) => c.is_default) || null;
        setActiveCompany(active);
      }
    } catch {}
  };

  useEffect(() => {
    try {
      const u = JSON.parse(localStorage.getItem("currentUser") || "{}");
      setUserName(u.name || u.email || "");
    } catch {}

    api.getPersonalization()
      .then((r) => (r.ok ? r.json() : null))
      .then((p) => {
        if (p?.niche) setKeyword(p.niche);
        if (p?.target_ufs && UFS_BRASIL.includes(p.target_ufs.split(",")[0].trim().toUpperCase())) {
          setUf(p.target_ufs.split(",")[0].trim().toUpperCase());
        }
      })
      .catch(() => {});

    loadActiveCompany();
    loadHistory();
    loadSaved();

    const onCompChange = () => loadActiveCompany();
    window.addEventListener("activecompanychange", onCompChange);
    return () => window.removeEventListener("activecompanychange", onCompChange);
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
      const [res, mRes] = await Promise.all([api.biddingSaved(), api.biddingMyHistory()]);
      if (res.ok) {
        const d = await res.json();
        setSavedItems(d.items || []);
      }
      if (mRes.ok) {
        setMetrics(await mRes.json());
      }
    } catch {
    } finally {
      setLoadingSaved(false);
    }
  };

  const handleRunDigest = async () => {
    setLoadingDigest(true);
    try {
      const res = await api.biddingDigestRun();
      if (res.ok) setDigestData(await res.json());
    } finally {
      setLoadingDigest(false);
    }
  };

  const handleStageChange = async (pncpId: string, stage: string) => {
    try {
      const res = await api.biddingUpdateStage(pncpId, { pipeline_stage: stage });
      if (!res.ok) {
        const err = await res.json().catch(() => ({}));
        setSavedNotice(err.detail || "Não foi possível atualizar a etapa no Kanban.");
        return;
      }
      await loadSaved();
    } catch {
      setSavedNotice("Erro de conexão ao atualizar etapa.");
    }
  };

  const getAtlasMedian = (opp: any): number =>
    Number(opp?.dossier?.atlas_market?.statistics?.median || 0);

  const formatPriceLabel = (opp: any) => {
    const val = Number(opp?.estimated_value || 0);
    if (val > 0) {
      return val.toLocaleString("pt-BR", { style: "currency", currency: "BRL" });
    }
    const atlasMed = getAtlasMedian(opp);
    if (atlasMed > 0) {
      return `Ref. Atlas: ${atlasMed.toLocaleString("pt-BR", { style: "currency", currency: "BRL" })}`;
    }
    if (opp?.orcamento_sigiloso || opp?.dossier?.identificacao?.orcamento_sigiloso) {
      return "Sigiloso (Art. 24)";
    }
    return "Não informado no edital";
  };

  const getPriceClass = (opp: any) => {
    if (Number(opp?.estimated_value || 0) > 0) {
      return "text-emerald-600 dark:text-emerald-400";
    }
    if (getAtlasMedian(opp) > 0) {
      return "text-indigo-600 dark:text-indigo-400";
    }
    return "text-ink-muted font-medium";
  };

  const toggleSearchSelect = (pncpId: string) => {
    setSelectedSearchIds((prev) =>
      prev.includes(pncpId) ? prev.filter((id) => id !== pncpId) : [...prev, pncpId]
    );
  };

  const toggleAllSearchSelect = () => {
    if (selectedSearchIds.length === results.length) {
      setSelectedSearchIds([]);
    } else {
      setSelectedSearchIds(results.map((r) => r.pncp_id));
    }
  };

  const toggleSavedSelect = (pncpId: string) => {
    setSelectedSavedIds((prev) =>
      prev.includes(pncpId) ? prev.filter((id) => id !== pncpId) : [...prev, pncpId]
    );
  };

  const toggleAllSavedSelect = () => {
    if (selectedSavedIds.length === savedItems.length) {
      setSelectedSavedIds([]);
    } else {
      setSelectedSavedIds(savedItems.map((s) => s.pncp_id));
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
      setSelectedSearchIds((data.items || []).map((x: any) => x.pncp_id));
      setTotalRegistros(data.total_registros || 0);
      loadHistory();
    } catch (err: any) {
      setSearchError(err.message || "Falha na busca PNCP.");
    } finally {
      setSearching(false);
    }
  };

  const handleGenerateDossier = async (opp: any, forceRegenerate = false) => {
    if (opp.dossier && !forceRegenerate) {
      setA4Modal({ open: true, mode: "dossier", dossier: opp.dossier, opp });
      return;
    }
    setGeneratingId(opp.pncp_id);
    setReadingModal({ open: true, orgao: opp.orgao || "Licitação PNCP", step: 1 });
    const t2 = setTimeout(() => setReadingModal((p) => (p.open ? { ...p, step: 2 } : p)), 1200);
    const t3 = setTimeout(() => setReadingModal((p) => (p.open ? { ...p, step: 3 } : p)), 2600);
    const t4 = setTimeout(() => setReadingModal((p) => (p.open ? { ...p, step: 4 } : p)), 4000);
    try {
      const res = await api.biddingDossier(opp, true);
      if (!res.ok) {
        const err = await res.json().catch(() => ({}));
        throw new Error(err.detail || "Erro ao gerar dossiê");
      }
      const data = await res.json();
      const ident = data.dossier?.identificacao || {};
      const updatedOpp = {
        ...opp,
        estimated_value: Number(ident.estimated_value || 0) > 0 ? Number(ident.estimated_value) : opp.estimated_value,
        orcamento_sigiloso: Boolean(ident.orcamento_sigiloso ?? opp.orcamento_sigiloso),
        session_date: ident.session_date || opp.session_date,
        dossier: data.dossier,
      };
      setResults((prev) =>
        prev.map((r) =>
          r.pncp_id === opp.pncp_id
            ? {
                ...r,
                estimated_value: Number(ident.estimated_value || 0) > 0 ? Number(ident.estimated_value) : r.estimated_value,
                orcamento_sigiloso: Boolean(ident.orcamento_sigiloso ?? r.orcamento_sigiloso),
                session_date: ident.session_date || r.session_date,
                dossier: data.dossier,
              }
            : r
        )
      );
      setReadingModal({ open: false, orgao: "", step: 0 });
      setA4Modal({ open: true, mode: "dossier", dossier: data.dossier, opp: updatedOpp });
      await loadSaved();
    } catch (err: any) {
      alert(err.message || "Erro ao gerar dossiê.");
    } finally {
      clearTimeout(t2);
      clearTimeout(t3);
      clearTimeout(t4);
      setReadingModal({ open: false, orgao: "", step: 0 });
      setGeneratingId(null);
    }
  };

  const handleCreateSpreadsheetFromList = async () => {
    const chosen =
      selectedSearchIds.length > 0
        ? results.filter((r) => selectedSearchIds.includes(r.pncp_id))
        : results;
    if (chosen.length === 0 || savingBatch) return;
    setSavingBatch(true);
    setBatchMsg("");
    try {
      const label = `Planilha ${keyword || "PNCP"} (${uf}) - ${new Date().toLocaleDateString("pt-BR")}`;
      const payload = chosen.map((c) => ({ ...c, pipeline_stage: c.pipeline_stage || "PLANILHA" }));
      const res = await api.biddingSaveBatch(payload, label);
      if (res.ok) {
        const d = await res.json();
        setBatchMsg(
          `${d.count} oportunidade(s) enviada(s) para a Planilha! Gere o Dossiê em uma linha para movê-la ao Kanban.`
        );
        await loadSaved();
        setTimeout(() => setBatchMsg(""), 6000);
      } else {
        setBatchMsg("Não foi possível salvar na planilha.");
      }
    } finally {
      setSavingBatch(false);
    }
  };

  const handleSaveOpportunity = async (opp: any) => {
    setSavingId(opp.pncp_id);
    try {
      const res = await api.biddingSave({ ...opp, pipeline_stage: opp.pipeline_stage || "PLANILHA" });
      if (res.ok) {
        await loadSaved();
      }
    } finally {
      setSavingId(null);
    }
  };

  const handleDeleteSaved = async (pncpId: string) => {
    if (!pncpId || deletingId === pncpId) return;
    setDeletingId(pncpId);
    setSavedNotice("");
    try {
      const res = await api.biddingDeleteSaved(pncpId);
      if (!res.ok) {
        const err = await res.json().catch(() => ({}));
        setSavedNotice(err.detail || "Falha ao remover oportunidade.");
        return;
      }
      setSavedItems((prev) => prev.filter((item) => item.pncp_id !== pncpId));
      setSelectedSavedIds((prev) => prev.filter((id) => id !== pncpId));
      setSavedNotice("Oportunidade removida da planilha.");
      setTimeout(() => setSavedNotice(""), 3000);
      await loadSaved();
    } catch {
      setSavedNotice("Erro de conexão ao remover oportunidade.");
    } finally {
      setDeletingId(null);
    }
  };

  const handleDeleteSelectedSaved = async () => {
    if (selectedSavedIds.length === 0 || deletingBatch) return;
    setDeletingBatch(true);
    setSavedNotice("");
    try {
      const res = await api.biddingDeleteSavedBatch(selectedSavedIds);
      if (!res.ok) {
        setSavedNotice("Falha ao excluir itens selecionados.");
        return;
      }
      const d = await res.json().catch(() => ({ deleted: selectedSavedIds.length }));
      setSavedItems((prev) => prev.filter((item) => !selectedSavedIds.includes(item.pncp_id)));
      setSelectedSavedIds([]);
      setSavedNotice(`${d.deleted ?? 0} oportunidade(s) excluída(s) da planilha.`);
      setTimeout(() => setSavedNotice(""), 3500);
      await loadSaved();
    } catch {
      setSavedNotice("Erro de conexão ao excluir itens.");
    } finally {
      setDeletingBatch(false);
    }
  };

  const isSaved = (pncpId: string) => savedItems.some((s) => s.pncp_id === pncpId);
  const findSaved = (pncpId: string) => savedItems.find((s) => s.pncp_id === pncpId);
  const kanbanDossierCount = savedItems.filter((x) => Boolean(x.dossier)).length;

  return (
    <div className="space-y-6 min-w-0 w-full max-w-full">
      {subTab === "search" ? (
        <div className="w-full">
          <OracleChatBar
            hasResults={results.length > 0}
            activeResults={results}
            onOpenFilters={() => setShowManualFilters((v) => !v)}
            onClearResults={() => {
              setResults([]);
              setSelectedSearchIds([]);
              setTotalRegistros(0);
            }}
            onNavigateTab={switchTab}
            onKanbanUpdated={() => loadSaved()}
            onDisputePrepared={(prep) => setPreparedDispute(prep)}
            onSearchExecuted={(sr, fa) => {
              const items = sr.items || [];
              setResults(items);
              setSelectedSearchIds(items.map((x: any) => x.pncp_id));
              setTotalRegistros(sr.total_registros || 0);
              if (fa?.keyword) setKeyword(fa.keyword);
              if (fa?.uf) setUf(fa.uf);
              if (fa?.city !== undefined) setCity(fa.city || "");
              if (fa?.date_from) setDateFrom(fa.date_from);
              if (fa?.date_to) setDateTo(fa.date_to);
              loadHistory();
            }}
            topSlot={
              <>
                {activeCompany && (
                  <div className="bg-elevated border border-hairline rounded-xl px-4 py-3 flex flex-wrap items-center justify-between gap-3 shadow-sm">
                    <div className="flex items-center gap-3 min-w-0">
                      <div className="w-10 h-10 rounded-lg bg-white border border-hairline flex items-center justify-center overflow-hidden shrink-0">
                        {activeCompany.logo_data ? (
                          <img
                            src={activeCompany.logo_data}
                            alt={activeCompany.nome_fantasia || activeCompany.razao_social}
                            className="w-full h-full object-contain p-0.5"
                          />
                        ) : (
                          <Building2 size={18} className="text-[#181715]" />
                        )}
                      </div>
                      <div className="min-w-0">
                        <div className="flex flex-wrap items-center gap-2">
                          <span className="text-[10px] font-bold uppercase tracking-wider text-[var(--status-success)]">
                            Empresa Ativa no Cruzamento
                          </span>
                          <span className="text-[10px] text-ink-muted font-mono tabular-nums">
                            CNPJ {activeCompany.cnpj || "N/I"}
                          </span>
                        </div>
                        <p className="text-sm font-black tracking-tight text-ink uppercase truncate">
                          {activeCompany.nome_fantasia || activeCompany.razao_social}
                        </p>
                        <p className="text-[11px] text-ink-muted truncate">
                          {activeCompany.city ? `${activeCompany.city}/${activeCompany.uf}` : activeCompany.uf || "BRASIL"} ·{" "}
                          {activeCompany.niche || "Multi-nicho"}
                        </p>
                      </div>
                    </div>
                    <button
                      type="button"
                      onClick={() => switchTab("vault")}
                      className="h-8 px-3 rounded-lg bg-surface hover:bg-canvas border border-hairline-strong text-xs font-medium text-ink cursor-pointer shrink-0"
                    >
                      Trocar / Desativar
                    </button>
                  </div>
                )}

                {batchMsg && (
                  <div className="p-3 rounded-xl bg-emerald-50 border border-emerald-200 text-emerald-800 text-xs font-medium flex items-center justify-between gap-2">
                    <span>{batchMsg}</span>
                    <button
                      type="button"
                      onClick={() => switchTab("saved")}
                      className="px-3 py-1 rounded-lg bg-emerald-700 text-white text-[11px] font-medium cursor-pointer"
                    >
                      Abrir Histórico / Planilha
                    </button>
                  </div>
                )}

                {/* Painel de Filtros Manuais (Recolhível) */}
                {showManualFilters && (
                  <form
                    onSubmit={handleSearch}
                    className="bg-elevated border border-hairline rounded-xl p-5 sm:p-6 space-y-4 shadow-sm"
                  >
                    <div className="flex items-center gap-2 text-brand-ink text-xs font-semibold uppercase tracking-wider">
                      <Filter size={15} />
                      <span>Filtros Avançados — Licitações & Dispensas (Brasil Todo)</span>
                    </div>

                    <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-6 gap-3">
                      <div className="lg:col-span-2 space-y-1">
                        <label className="text-[11px] font-medium text-ink">Nicho ou Palavra-Chave</label>
                        <div className="relative">
                          <Search size={15} className="absolute left-3.5 top-1/2 -translate-y-1/2 text-ink-muted" />
                          <input
                            type="text"
                            value={keyword}
                            onChange={(e) => setKeyword(e.target.value)}
                            placeholder="Ex: pintura, energia solar, limpeza, TI..."
                            className="w-full bg-canvas border border-hairline-strong rounded-xl pl-10 pr-3 py-2.5 text-sm text-ink placeholder:text-ink-muted focus:border-brand outline-none"
                          />
                        </div>
                      </div>

                      <div className="space-y-1">
                        <label className="text-[11px] font-medium text-ink">Estado / Abrangência</label>
                        <select
                          value={uf}
                          onChange={(e) => setUf(e.target.value)}
                          className="w-full bg-canvas border border-hairline-strong rounded-xl px-3 py-2.5 text-sm text-ink focus:border-brand outline-none"
                        >
                          {UFS_BRASIL.map((u) => (
                            <option key={u} value={u}>
                              {u === "BRASIL" ? "Brasil Todo" : u}
                            </option>
                          ))}
                        </select>
                      </div>

                      <div className="space-y-1">
                        <label className="text-[11px] font-medium text-ink">Cidade / Município</label>
                        <div className="relative">
                          <MapPin size={15} className="absolute left-3 top-1/2 -translate-y-1/2 text-ink-muted" />
                          <input
                            type="text"
                            value={city}
                            onChange={(e) => setCity(e.target.value)}
                            placeholder="Qualquer cidade"
                            className="w-full bg-canvas border border-hairline-strong rounded-xl pl-9 pr-3 py-2.5 text-sm text-ink placeholder:text-ink-muted focus:border-brand outline-none"
                          />
                        </div>
                      </div>

                      <div className="space-y-1">
                        <label className="text-[11px] font-medium text-ink">Data Inicial</label>
                        <div className="relative">
                          <Calendar size={14} className="absolute left-3 top-1/2 -translate-y-1/2 text-ink-muted" />
                          <input
                            type="date"
                            value={dateFrom}
                            onChange={(e) => setDateFrom(e.target.value)}
                            className="w-full bg-canvas border border-hairline-strong rounded-xl pl-9 pr-2 py-2.5 text-xs text-ink focus:border-brand outline-none"
                          />
                        </div>
                      </div>

                      <div className="space-y-1">
                        <label className="text-[11px] font-medium text-ink">Data Final</label>
                        <div className="relative">
                          <Calendar size={14} className="absolute left-3 top-1/2 -translate-y-1/2 text-ink-muted" />
                          <input
                            type="date"
                            value={dateTo}
                            onChange={(e) => setDateTo(e.target.value)}
                            className="w-full bg-canvas border border-hairline-strong rounded-xl pl-9 pr-2 py-2.5 text-xs text-ink focus:border-brand outline-none"
                          />
                        </div>
                      </div>
                    </div>

                    <div className="flex flex-col sm:flex-row sm:flex-wrap sm:items-center justify-between gap-3 pt-1">
                      <div className="flex items-center gap-2 w-full sm:w-auto min-w-0">
                        <label className="text-xs font-medium text-ink-muted shrink-0">Modalidade:</label>
                        <select
                          value={modality}
                          onChange={(e) => setModality(e.target.value)}
                          className="bg-canvas border border-hairline-strong rounded-xl px-3 py-2 text-xs text-ink w-full sm:w-auto min-w-0 max-w-full focus:border-brand outline-none"
                        >
                          {MODALIDADES.map((m) => (
                            <option key={m.value} value={m.value}>{m.label}</option>
                          ))}
                        </select>
                      </div>

                      <button
                        type="submit"
                        disabled={searching}
                        className="w-full sm:w-auto justify-center px-6 py-3 rounded-xl bg-brand hover:bg-brand-hover text-white font-medium text-xs flex items-center gap-2 transition-all cursor-pointer shadow-sm"
                      >
                        {searching ? <Loader2 size={16} className="animate-spin" /> : <Search size={16} />}
                        <span>{searching ? "Buscando no PNCP..." : "Buscar Oportunidades Reais"}</span>
                      </button>
                    </div>

                    {history.length > 0 && (
                      <div className="pt-3 border-t border-hairline flex flex-wrap items-center gap-2">
                        <span className="text-[11px] font-medium text-ink-muted flex items-center gap-1">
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
                            className="px-2.5 py-1 rounded-xl bg-surface hover:bg-elevated text-[11px] text-ink-secondary border border-hairline transition-all cursor-pointer"
                          >
                            {h.query || "Geral"} • {h.uf}{h.city ? `/${h.city}` : ""} ({h.total_found})
                          </button>
                        ))}
                      </div>
                    )}
                  </form>
                )}
              </>
            }
            resultsSlot={
              (searchError || results.length > 0) ? (
                <div className="space-y-3">
                  {searchError && (
                    <div className="p-4 rounded-xl bg-red-50 border border-red-200 text-red-700 text-xs font-medium">
                      {searchError}
                    </div>
                  )}

                  {results.length > 0 && (
                    <div className="space-y-3">
                      <div className="flex flex-wrap items-center justify-between gap-2 bg-elevated border border-hairline rounded-xl px-4 py-3 shadow-sm">
                        <div className="text-xs text-ink-muted flex flex-wrap items-center gap-2">
                          <span>
                            <strong className="text-brand-ink text-sm">{results.length}</strong> oportunidade(s) na planilha enxuta
                            {totalRegistros > results.length ? ` (de ${totalRegistros} no PNCP)` : ""}
                          </span>
                          <span className="text-ink-muted">·</span>
                          <span>
                            {selectedSearchIds.length} selecionada(s)
                          </span>
                        </div>
                        <button
                          type="button"
                          onClick={handleCreateSpreadsheetFromList}
                          disabled={savingBatch}
                          className="px-4 py-2 rounded-xl bg-emerald-600 hover:bg-emerald-700 text-white font-medium text-xs flex items-center gap-1.5 cursor-pointer shadow-sm disabled:opacity-60"
                        >
                          {savingBatch ? <Loader2 size={14} className="animate-spin" /> : <FileSpreadsheet size={14} />}
                          <span>
                            {savingBatch
                              ? "Salvando na Planilha..."
                              : `Gerar Planilha (${selectedSearchIds.length || results.length})`}
                          </span>
                        </button>
                      </div>

                      <div className="bg-elevated border border-hairline rounded-xl overflow-hidden shadow-sm">
                        <div className="hidden 2xl:block overflow-x-auto">
                          <table className="w-full text-left border-collapse text-xs">
                            <thead>
                              <tr className="border-b border-hairline bg-surface/80 text-[11px] font-semibold uppercase tracking-wider text-ink-muted">
                                <th className="py-3 pl-4 pr-2 w-10">
                                  <input
                                    type="checkbox"
                                    checked={results.length > 0 && selectedSearchIds.length === results.length}
                                    onChange={toggleAllSearchSelect}
                                    aria-label="Selecionar todas"
                                    className="rounded border-hairline-strong cursor-pointer"
                                  />
                                </th>
                                <th className="py-3 px-2 w-8">#</th>
                                <th className="py-3 px-3">Quem pede (Órgão) &amp; Objeto</th>
                                <th className="py-3 px-3 whitespace-nowrap">Sessão</th>
                                <th className="py-3 px-3 whitespace-nowrap text-right">Preço Estimado</th>
                                <th className="py-3 pl-3 pr-4 text-right whitespace-nowrap">Ações</th>
                              </tr>
                            </thead>
                            <tbody className="divide-y divide-hairline">
                              {results.map((opp, idx) => {
                                const savedMatch = findSaved(opp.pncp_id);
                                const hasDossier = Boolean(opp.dossier || savedMatch?.dossier);
                                const activeOpp = savedMatch?.dossier ? savedMatch : opp;
                                const alreadySaved = Boolean(savedMatch);
                                const checked = selectedSearchIds.includes(opp.pncp_id);
                                return (
                                  <tr
                                    key={opp.pncp_id}
                                    className="hover:bg-surface/60 transition-colors align-top"
                                  >
                                    <td className="py-3 pl-4 pr-2">
                                      <input
                                        type="checkbox"
                                        checked={checked}
                                        onChange={() => toggleSearchSelect(opp.pncp_id)}
                                        aria-label={`Selecionar oportunidade ${idx + 1}`}
                                        className="mt-0.5 rounded border-hairline-strong cursor-pointer"
                                      />
                                    </td>
                                    <td className="py-3 px-2 font-mono text-ink-muted tabular-nums">
                                      {idx + 1}
                                    </td>
                                    <td className="py-3 px-3 min-w-[260px] max-w-[460px]">
                                      <div className="flex flex-wrap items-center gap-1.5 text-[11px] text-ink-muted mb-0.5">
                                        <span className="font-medium text-brand-ink">{opp.modality}</span>
                                        <span>·</span>
                                        <span>{opp.city}/{opp.uf}</span>
                                        <span>·</span>
                                        <span>Edital {opp.edital_number}</span>
                                      </div>
                                      <p className="font-semibold text-ink leading-snug">{opp.orgao}</p>
                                      <p
                                        className="text-[11px] text-ink-secondary line-clamp-2 mt-0.5"
                                        title={opp.objeto}
                                      >
                                        {opp.objeto}
                                      </p>
                                    </td>
                                    <td className="py-3 px-3 font-mono tabular-nums text-[11px] text-ink whitespace-nowrap">
                                      {opp.session_date && !String(opp.session_date).includes("NÃO INFORMADO")
                                        ? opp.session_date
                                        : "Não informado na capa"}
                                    </td>
                                    <td className="py-3 px-3 text-right whitespace-nowrap">
                                      <span className={`font-semibold tabular-nums ${getPriceClass(activeOpp)}`}>
                                        {formatPriceLabel(activeOpp)}
                                      </span>
                                      {Number(activeOpp.estimated_value || 0) <= 0 && getAtlasMedian(activeOpp) > 0 ? (
                                        <span className="block text-[10px] text-ink-muted font-normal">
                                          Sigiloso · Pesquisa Atlas
                                        </span>
                                      ) : opp.price_source ? (
                                        <span className="block text-[10px] text-ink-muted font-normal">
                                          Fonte: {opp.price_source}
                                        </span>
                                      ) : null}
                                    </td>
                                    <td className="py-3 pl-3 pr-4 text-right whitespace-nowrap">
                                      <div className="inline-flex items-center justify-end gap-1.5">
                                        <a
                                          href={opp.pncp_url}
                                          target="_blank"
                                          rel="noopener noreferrer"
                                          className="h-8 px-2.5 rounded-lg bg-surface hover:bg-canvas border border-hairline text-[11px] font-medium text-ink inline-flex items-center gap-1"
                                          title={`Abrir em ${opp.source_portal || "Portal Oficial"}`}
                                        >
                                          {(() => {
                                            const sp = String(opp.source_portal || "");
                                            if (sp.includes("Compras.gov")) return "Compras.gov";
                                            if (sp.includes("Portal de Compras") || String(opp.pncp_id || "").startsWith("PCP-")) return "Compras Púb.";
                                            if (sp.includes("Querido") || sp.includes("Diário Oficial")) return "Diário Mun.";
                                            if (sp.includes("DOU") || sp.includes("Sistema S")) return "DOU Seção 3";
                                            if (sp.includes("Licitanet")) return "Licitanet";
                                            if (sp.includes("BNC")) return "BNC";
                                            if (sp.includes("BLL")) return "BLL";
                                            if (sp.includes("Estatal")) return "Estatal";
                                            return "PNCP";
                                          })()}{" "}
                                          <ExternalLink size={11} />
                                        </a>
                                        <button
                                          type="button"
                                          onClick={() => handleSaveOpportunity(opp)}
                                          disabled={savingId === opp.pncp_id || alreadySaved}
                                          className={`h-8 px-2.5 rounded-lg text-[11px] font-medium inline-flex items-center gap-1 cursor-pointer ${
                                            alreadySaved
                                              ? "bg-[var(--status-success-bg)] text-[var(--status-success)] border border-hairline"
                                              : "bg-surface hover:bg-canvas border border-hairline text-ink"
                                          }`}
                                          title="Salvar na Planilha"
                                        >
                                          {alreadySaved ? <CheckCircle2 size={12} /> : <Bookmark size={12} />}
                                          <span>{alreadySaved ? "Na Planilha" : "Salvar"}</span>
                                        </button>
                                        <button
                                          type="button"
                                          onClick={() => handleGenerateDossier(activeOpp)}
                                          disabled={generatingId === opp.pncp_id}
                                          className={`h-8 px-3 rounded-lg text-white font-medium text-[11px] inline-flex items-center gap-1.5 cursor-pointer disabled:opacity-60 ${
                                            hasDossier
                                              ? "bg-emerald-600 hover:bg-emerald-700"
                                              : "bg-brand hover:bg-brand-hover"
                                          }`}
                                        >
                                          <FileText size={13} />
                                          <span>
                                            {generatingId === opp.pncp_id
                                              ? "Lendo Edital..."
                                              : hasDossier
                                              ? "Ver Dossiê"
                                              : "Gerar Dossiê"}
                                          </span>
                                        </button>
                                      </div>
                                    </td>
                                  </tr>
                                );
                              })}
                            </tbody>
                          </table>
                        </div>

                        {/* Layout enxuto responsivo (desktop compacto, tablet e mobile sem corte de botões) */}
                        <div className="2xl:hidden divide-y divide-hairline">
                          <div className="px-4 py-2.5 bg-surface/80 border-b border-hairline flex items-center justify-between text-[11px] font-semibold text-ink-muted">
                            <label className="inline-flex items-center gap-2 cursor-pointer">
                              <input
                                type="checkbox"
                                checked={results.length > 0 && selectedSearchIds.length === results.length}
                                onChange={toggleAllSearchSelect}
                                className="rounded border-hairline-strong cursor-pointer"
                              />
                              <span>Selecionar todas ({results.length})</span>
                            </label>
                          </div>
                          {results.map((opp, idx) => {
                            const savedMatch = findSaved(opp.pncp_id);
                            const hasDossier = Boolean(opp.dossier || savedMatch?.dossier);
                            const activeOpp = savedMatch?.dossier ? savedMatch : opp;
                            const alreadySaved = Boolean(savedMatch);
                            const checked = selectedSearchIds.includes(opp.pncp_id);
                            return (
                              <div key={opp.pncp_id} className="p-4 space-y-3 hover:bg-surface/40 transition-colors">
                                <div className="flex flex-col sm:flex-row sm:items-start sm:justify-between gap-2.5">
                                  <div className="flex items-start gap-2.5 min-w-0 flex-1">
                                    <input
                                      type="checkbox"
                                      checked={checked}
                                      onChange={() => toggleSearchSelect(opp.pncp_id)}
                                      aria-label={`Selecionar oportunidade ${idx + 1}`}
                                      className="mt-1 rounded border-hairline-strong cursor-pointer shrink-0"
                                    />
                                    <div className="min-w-0 flex-1 space-y-1">
                                      <div className="flex flex-wrap items-center gap-1.5 text-[11px] text-ink-muted">
                                        <span className="font-mono">#{idx + 1}</span>
                                        <span>·</span>
                                        <span className="font-medium text-brand-ink">{opp.modality}</span>
                                        <span>·</span>
                                        <span>{opp.city}/{opp.uf}</span>
                                        <span>·</span>
                                        <span>Edital {opp.edital_number}</span>
                                      </div>
                                      <p className="font-semibold text-xs text-ink leading-snug">{opp.orgao}</p>
                                      <p className="text-[11px] text-ink-secondary line-clamp-2">{opp.objeto}</p>
                                    </div>
                                  </div>

                                  <div className="grid grid-cols-2 sm:flex sm:flex-col sm:items-end gap-2 sm:gap-1 pl-6 sm:pl-0 shrink-0 sm:text-right">
                                    <div>
                                      <span className="block sm:hidden text-[10px] uppercase text-ink-muted font-medium">Preço Estimado</span>
                                      <span className={`text-xs font-semibold tabular-nums ${getPriceClass(activeOpp)}`}>
                                        {formatPriceLabel(activeOpp)}
                                      </span>
                                      {Number(activeOpp.estimated_value || 0) <= 0 && getAtlasMedian(activeOpp) > 0 ? (
                                        <span className="block text-[10px] text-ink-muted font-normal">
                                          Sigiloso · Pesquisa Atlas
                                        </span>
                                      ) : opp.price_source ? (
                                        <span className="block text-[10px] text-ink-muted font-normal">
                                          Fonte: {opp.price_source}
                                        </span>
                                      ) : null}
                                    </div>
                                    <div className="text-right">
                                      <span className="block sm:hidden text-[10px] uppercase text-ink-muted font-medium">Sessão</span>
                                      <span className="font-mono tabular-nums text-[11px] text-ink-secondary">
                                        {opp.session_date && !String(opp.session_date).includes("NÃO INFORMADO")
                                          ? opp.session_date
                                          : "Não informado na capa"}
                                      </span>
                                    </div>
                                  </div>
                                </div>

                                <div className="flex flex-wrap items-center justify-end gap-1.5 pt-2 border-t border-hairline/70">
                                  <a
                                    href={opp.pncp_url}
                                    target="_blank"
                                    rel="noopener noreferrer"
                                    className="h-8 px-2.5 rounded-lg bg-surface hover:bg-canvas border border-hairline text-[11px] font-medium text-ink inline-flex items-center gap-1"
                                    title={
                                      String(opp.pncp_id || "").startsWith("PCP-") ||
                                      opp.source_portal === "Portal de Compras Públicas" ||
                                      String(opp.pncp_url || "").includes("portaldecompraspublicas")
                                        ? "Abrir no Portal de Compras Públicas"
                                        : "Abrir no Portal PNCP"
                                    }
                                  >
                                    {String(opp.pncp_id || "").startsWith("PCP-") ||
                                    opp.source_portal === "Portal de Compras Públicas" ||
                                    String(opp.pncp_url || "").includes("portaldecompraspublicas")
                                      ? "Portal"
                                      : "PNCP"}{" "}
                                    <ExternalLink size={11} />
                                  </a>
                                  <button
                                    type="button"
                                    onClick={() => handleSaveOpportunity(opp)}
                                    disabled={savingId === opp.pncp_id || alreadySaved}
                                    className={`h-8 px-2.5 rounded-lg text-[11px] font-medium inline-flex items-center gap-1 cursor-pointer ${
                                      alreadySaved
                                        ? "bg-[var(--status-success-bg)] text-[var(--status-success)] border border-hairline"
                                        : "bg-surface hover:bg-canvas border border-hairline text-ink"
                                    }`}
                                  >
                                    {alreadySaved ? <CheckCircle2 size={12} /> : <Bookmark size={12} />}
                                    <span>{alreadySaved ? "Na Planilha" : "Salvar"}</span>
                                  </button>
                                  <button
                                    type="button"
                                    onClick={() => handleGenerateDossier(activeOpp)}
                                    disabled={generatingId === opp.pncp_id}
                                    className={`h-8 px-3 rounded-lg text-white font-medium text-[11px] inline-flex items-center justify-center gap-1.5 cursor-pointer disabled:opacity-60 ${
                                      hasDossier ? "bg-emerald-600 hover:bg-emerald-700" : "bg-brand hover:bg-brand-hover"
                                    }`}
                                  >
                                    <FileText size={13} />
                                    <span>
                                      {generatingId === opp.pncp_id
                                        ? "Lendo Edital..."
                                        : hasDossier
                                        ? "Ver Dossiê"
                                        : "Gerar Dossiê"}
                                    </span>
                                  </button>
                                </div>
                              </div>
                            );
                          })}
                        </div>
                      </div>
                    </div>
                  )}
                </div>
              ) : undefined
            }
          />
        </div>
      ) : subTab === "vault" ? (
        <DocumentVaultPanel />
      ) : subTab === "market" ? (
        <MarketIntelligencePanel
          defaultKeyword={keyword}
          defaultUf={uf}
          onSelectCatalogKeyword={(kw) => {
            setKeyword(kw);
            setSubTab("search");
          }}
        />
      ) : subTab === "dispute" ? (
        <DisputeRoomPanel savedItems={savedItems} preparedDispute={preparedDispute} />
      ) : subTab === "digest" ? (
        <div className="bg-elevated border border-hairline rounded-xl p-5 sm:p-6 space-y-4 shadow-sm">
          <div className="flex flex-wrap items-center justify-between gap-3">
            <div>
              <h3 className="text-base font-semibold text-ink">Boletim Diário Automático (PNCP + Certidões)</h3>
              <p className="text-xs text-ink-muted">
                Varredura dos últimos 3 dias para o seu nicho e UF configurados em Minha Conta.
              </p>
            </div>
            <button
              onClick={handleRunDigest}
              disabled={loadingDigest}
              className="px-4 py-2.5 rounded-xl bg-brand hover:bg-brand-hover text-white font-medium text-xs flex items-center gap-2 cursor-pointer"
            >
              {loadingDigest ? <Loader2 size={14} className="animate-spin" /> : <Bell size={14} />}
              <span>Atualizar Boletim Agora</span>
            </button>
          </div>
          {loadingDigest ? (
            <div className="py-10 text-center text-xs text-ink-muted">Gerando boletim no PNCP...</div>
          ) : digestData ? (
            <div className="space-y-4">
              {digestData.expiring_documents?.length > 0 && (
                <div className="p-4 rounded-xl bg-amber-50 border border-amber-200 text-xs text-amber-900">
                  <strong>Alertas de Certidões:</strong> {digestData.expiring_documents.length} documento(s) vencido(s) ou a vencer em breve no Cofre.
                </div>
              )}
              <p className="text-xs font-medium text-ink">
                {digestData.new_opportunities_count} oportunidade(s) encontradas ({digestData.filters?.niche} • {digestData.filters?.uf})
              </p>
              <div className="space-y-2">
                {(digestData.opportunities || []).map((o: any) => (
                  <div key={o.pncp_id} className="p-3 rounded-xl bg-surface border border-hairline flex flex-wrap items-center justify-between gap-2">
                    <div className="space-y-0.5 flex-1">
                      <p className="text-xs font-medium text-ink">{o.orgao} ({o.city}/{o.uf})</p>
                      <p className="text-[11px] text-ink-secondary line-clamp-1">{o.objeto}</p>
                    </div>
                    <button
                      onClick={() => handleGenerateDossier(o)}
                      className="px-3 py-1.5 rounded-xl bg-brand text-white text-[11px] font-medium cursor-pointer"
                    >
                      Gerar Dossiê A4
                    </button>
                  </div>
                ))}
              </div>
            </div>
          ) : null}
        </div>
      ) : (
        <div className="bg-elevated border border-hairline rounded-xl p-4 sm:p-6 space-y-4 shadow-sm min-w-0 w-full max-w-full overflow-hidden">
          <div className="flex flex-wrap items-center justify-between gap-3">
            <div className="min-w-0">
              <h3 className="text-base font-semibold text-ink">Minha Planilha &amp; Funil Kanban</h3>
              <p className="text-xs text-ink-muted">
                Sem dossiê gerado ficam em <strong>Analisando</strong> (coluna 1); ao gerar o Dossiê A4, avançam para <strong>Dossiê Gerado</strong> (coluna 2) e liberam o chat com o <strong>Dr. Li</strong>.
              </p>
            </div>
            <div className="flex flex-wrap items-center gap-2 shrink-0">
              {selectedSavedIds.length > 0 && savedViewMode === "list" && (
                <button
                  type="button"
                  onClick={handleDeleteSelectedSaved}
                  disabled={deletingBatch}
                  className="px-3.5 py-2 rounded-xl bg-red-600 hover:bg-red-700 text-white font-medium text-xs flex items-center gap-1.5 cursor-pointer disabled:opacity-60"
                >
                  {deletingBatch ? <Loader2 size={14} className="animate-spin" /> : <Trash2 size={14} />}
                  <span>Excluir selecionadas ({selectedSavedIds.length})</span>
                </button>
              )}
              <div className="inline-flex rounded-xl bg-canvas border border-hairline p-1">
                <button
                  type="button"
                  onClick={() => setSavedViewMode("list")}
                  className={`px-3 py-1.5 rounded-lg text-xs font-medium cursor-pointer transition-colors ${
                    savedViewMode === "list" ? "bg-brand text-white" : "text-ink-secondary hover:text-ink"
                  }`}
                >
                  Planilha ({savedItems.length})
                </button>
                <button
                  type="button"
                  onClick={() => setSavedViewMode("kanban")}
                  className={`px-3 py-1.5 rounded-lg text-xs font-medium inline-flex items-center gap-1.5 cursor-pointer transition-colors ${
                    savedViewMode === "kanban" ? "bg-brand text-white" : "text-ink-secondary hover:text-ink"
                  }`}
                >
                  <Kanban size={13} />
                  <span>Kanban ({savedItems.length})</span>
                </button>
              </div>
              <button
                type="button"
                onClick={() => setA4Modal({ open: true, mode: "spreadsheet" })}
                className="px-4 py-2 rounded-xl bg-surface hover:bg-canvas border border-hairline-strong text-ink font-medium text-xs flex items-center gap-2 cursor-pointer"
              >
                <FileText size={15} className="text-brand-ink" />
                <span>Planilha A4</span>
              </button>
            </div>
          </div>

          {savedNotice && (
            <div className="p-3 rounded-xl bg-surface border border-hairline text-xs font-medium text-ink">
              {savedNotice}
            </div>
          )}

          {metrics && (
            <div className="grid grid-cols-2 sm:grid-cols-4 gap-3">
              <div className="p-3 rounded-xl bg-surface border border-hairline">
                <p className="text-[10px] font-medium text-ink-muted uppercase">Na Planilha</p>
                <p className="text-lg font-semibold text-ink tabular-nums">{savedItems.length}</p>
              </div>
              <div className="p-3 rounded-xl bg-surface border border-hairline">
                <p className="text-[10px] font-medium text-ink-muted uppercase">Com Dossiê</p>
                <p className="text-lg font-semibold text-brand-ink tabular-nums">{kanbanDossierCount}</p>
              </div>
              <div className="p-3 rounded-xl bg-surface border border-hairline">
                <p className="text-[10px] font-medium text-ink-muted uppercase">Em Disputa</p>
                <p className="text-lg font-semibold text-ink tabular-nums">{metrics.by_stage?.EM_DISPUTA || 0}</p>
              </div>
              <div className="p-3 rounded-xl bg-surface border border-hairline">
                <p className="text-[10px] font-medium text-ink-muted uppercase">Ganhas</p>
                <p className="text-lg font-semibold text-emerald-600 tabular-nums">{metrics.by_stage?.GANHA || 0}</p>
              </div>
            </div>
          )}

          {loadingSaved ? (
            <div className="py-10 text-center text-ink-muted text-xs">Carregando sua planilha...</div>
          ) : savedItems.length === 0 ? (
            <div className="py-10 text-center text-ink-muted text-xs">
              Sua Planilha está vazia. Faça uma busca no Oráculo e clique em &quot;Gerar Planilha&quot; ou &quot;Gerar Dossiê&quot;.
            </div>
          ) : savedViewMode === "kanban" ? (
            <div className="w-full max-w-full overflow-x-auto pb-3">
              <div className="flex gap-3 min-w-max snap-x">
                {KANBAN_STAGES.map((col) => {
                  const colItems = savedItems.filter((x) => getEffectiveKanbanStage(x) === col.key);
                  return (
                    <div
                      key={col.key}
                      className="w-[264px] sm:w-[276px] shrink-0 snap-start bg-surface border border-hairline rounded-xl p-3 flex flex-col gap-2.5"
                    >
                      <div className="flex items-center justify-between gap-2 pb-1.5 border-b border-hairline/70">
                        <div className="flex items-center gap-2 min-w-0">
                          <span className={`w-2 h-2 rounded-full shrink-0 ${col.dot}`} />
                          <span className="text-xs font-semibold text-ink truncate">{col.label}</span>
                        </div>
                        <span className="px-2 py-0.5 rounded-md bg-elevated border border-hairline text-[11px] font-mono tabular-nums text-ink-secondary shrink-0">
                          {colItems.length}
                        </span>
                      </div>

                      <div className="space-y-2.5">
                        {colItems.length === 0 ? (
                          <p className="text-[11px] text-ink-muted italic py-4 text-center">
                            Nenhuma oportunidade nesta etapa
                          </p>
                        ) : (
                          colItems.map((it) => {
                            const hasDossier = Boolean(it.dossier);
                            const effectiveStage = getEffectiveKanbanStage(it);
                            const nextStage = hasDossier ? getNextKanbanStage(effectiveStage) : null;
                            return (
                              <div
                                key={it.id}
                                className="bg-elevated border border-hairline rounded-lg p-3 space-y-2 shadow-sm"
                              >
                                <div className="flex items-center justify-between gap-1 text-[10px] text-ink-muted">
                                  <span className="truncate">
                                    {it.city}/{it.uf} · Edital {it.edital_number}
                                  </span>
                                </div>
                                <p className="text-xs font-semibold text-ink leading-snug line-clamp-2">
                                  {it.orgao}
                                </p>
                                <p className="text-[11px] text-ink-secondary line-clamp-2">{it.objeto}</p>
                                <div className="flex items-center justify-between gap-2 text-[11px] pt-0.5">
                                  <div className="min-w-0">
                                    <span className={`font-mono font-semibold tabular-nums ${getPriceClass(it)}`}>
                                      {formatPriceLabel(it)}
                                    </span>
                                    {Number(it.estimated_value || 0) <= 0 && getAtlasMedian(it) > 0 && (
                                      <span className="block text-[9.5px] text-ink-muted">
                                        Sigiloso · Pesquisa Atlas
                                      </span>
                                    )}
                                  </div>
                                  <span className="font-mono text-[10px] text-ink-muted tabular-nums truncate">
                                    {it.session_date && !String(it.session_date).includes("NÃO INFORMADO")
                                      ? it.session_date
                                      : "S/ data"}
                                  </span>
                                </div>

                                <select
                                  value={effectiveStage}
                                  onChange={(e) => handleStageChange(it.pncp_id, e.target.value)}
                                  className="w-full h-8 px-2 rounded-md bg-canvas border border-hairline-strong text-[11px] font-medium text-ink"
                                >
                                  {KANBAN_STAGES.map((st) => (
                                    <option key={st.key} value={st.key}>
                                      {st.label}
                                    </option>
                                  ))}
                                </select>

                                <div className="flex flex-wrap items-center gap-1.5 pt-0.5">
                                  <button
                                    type="button"
                                    onClick={() => handleGenerateDossier(it)}
                                    disabled={generatingId === it.pncp_id}
                                    className={`flex-1 h-8 px-2.5 rounded-md text-white text-[11px] font-medium inline-flex items-center justify-center gap-1 cursor-pointer disabled:opacity-60 ${
                                      hasDossier ? "bg-emerald-600 hover:bg-emerald-700" : "bg-brand hover:bg-brand-hover"
                                    }`}
                                  >
                                    <FileText size={12} />
                                    <span>
                                      {generatingId === it.pncp_id
                                        ? "Gerando..."
                                        : hasDossier
                                        ? "Ver Dossiê"
                                        : "Gerar Dossiê"}
                                    </span>
                                  </button>
                                  {hasDossier && (
                                    <button
                                      type="button"
                                      onClick={() => setToolsModal({ open: true, opp: it, tab: "ask" })}
                                      className="h-8 px-2 rounded-md bg-surface hover:bg-canvas border border-hairline text-ink text-[11px] font-medium inline-flex items-center gap-1 cursor-pointer shrink-0"
                                      title="Perguntar ao Dr. Li (com contexto completo do Dossiê e Edital)"
                                    >
                                      <MessageSquare size={12} />
                                      <span>Dr. Li</span>
                                    </button>
                                  )}
                                  {nextStage && (
                                    <button
                                      type="button"
                                      onClick={() => handleStageChange(it.pncp_id, nextStage.key)}
                                      className="h-8 px-2 rounded-md bg-surface hover:bg-canvas border border-hairline text-ink text-[11px] font-medium inline-flex items-center gap-0.5 cursor-pointer shrink-0"
                                      title={`Mover para ${nextStage.label}`}
                                    >
                                      <span>Avançar</span>
                                      <ChevronRight size={12} />
                                    </button>
                                  )}
                                  <button
                                    type="button"
                                    onClick={() => handleDeleteSaved(it.pncp_id)}
                                    disabled={deletingId === it.pncp_id}
                                    className="h-8 w-8 rounded-md bg-red-50 hover:bg-red-100 text-red-700 inline-flex items-center justify-center cursor-pointer disabled:opacity-50 shrink-0"
                                    title="Excluir oportunidade"
                                  >
                                    {deletingId === it.pncp_id ? (
                                      <Loader2 size={12} className="animate-spin" />
                                    ) : (
                                      <Trash2 size={12} />
                                    )}
                                  </button>
                                </div>
                              </div>
                            );
                          })
                        )}
                      </div>
                    </div>
                  );
                })}
              </div>
            </div>
          ) : (
            <div className="border border-hairline rounded-xl overflow-hidden bg-canvas">
              <div className="hidden 2xl:block overflow-x-auto">
                <table className="w-full text-left border-collapse text-xs">
                  <thead>
                    <tr className="border-b border-hairline bg-surface text-[11px] font-semibold uppercase tracking-wider text-ink-muted">
                      <th className="py-3 pl-4 pr-2 w-10">
                        <input
                          type="checkbox"
                          checked={savedItems.length > 0 && selectedSavedIds.length === savedItems.length}
                          onChange={toggleAllSavedSelect}
                          aria-label="Selecionar todas salvas"
                          className="rounded border-hairline-strong cursor-pointer"
                        />
                      </th>
                      <th className="py-3 px-3">Órgão &amp; Objeto</th>
                      <th className="py-3 px-3 whitespace-nowrap">Sessão</th>
                      <th className="py-3 px-3 whitespace-nowrap text-right">Preço</th>
                      <th className="py-3 px-3 whitespace-nowrap">Kanban / Status</th>
                      <th className="py-3 pl-3 pr-4 text-right whitespace-nowrap">Ações</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-hairline">
                    {savedItems.map((it) => {
                      const inKanban = (it.pipeline_stage || "PLANILHA") !== "PLANILHA";
                      const isDeleting = deletingId === it.pncp_id;
                      return (
                        <tr key={it.id} className="hover:bg-surface/60 transition-colors align-top">
                          <td className="py-3 pl-4 pr-2">
                            <input
                              type="checkbox"
                              checked={selectedSavedIds.includes(it.pncp_id)}
                              onChange={() => toggleSavedSelect(it.pncp_id)}
                              aria-label={`Selecionar ${it.orgao}`}
                              className="mt-0.5 rounded border-hairline-strong cursor-pointer"
                            />
                          </td>
                          <td className="py-3 px-3 min-w-[260px] max-w-[440px]">
                            <div className="flex flex-wrap items-center gap-1.5 text-[11px] text-ink-muted mb-0.5">
                              <span>{it.city}/{it.uf}</span>
                              <span>·</span>
                              <span>Edital {it.edital_number}</span>
                              {it.laya_status &&
                                Number(it.laya_score || 0) > 0 &&
                                it.dossier?.laya?.active !== false &&
                                it.dossier?.empresa_usuaria?.linked !== false && (
                                  <>
                                    <span>·</span>
                                    <span className="text-emerald-600 font-medium">
                                      Laura {it.laya_score}%
                                    </span>
                                  </>
                                )}
                            </div>
                            <p className="font-semibold text-ink leading-snug">{it.orgao}</p>
                            <p className="text-[11px] text-ink-secondary line-clamp-2 mt-0.5" title={it.objeto}>
                              {it.objeto}
                            </p>
                          </td>
                          <td className="py-3 px-3 font-mono tabular-nums text-[11px] text-ink whitespace-nowrap">
                            {it.session_date && !String(it.session_date).includes("NÃO INFORMADO")
                              ? it.session_date
                              : "Não informado na capa"}
                          </td>
                          <td className="py-3 px-3 text-right whitespace-nowrap">
                            <span className={`font-semibold tabular-nums ${getPriceClass(it)}`}>
                              {formatPriceLabel(it)}
                            </span>
                            {Number(it.estimated_value || 0) <= 0 && getAtlasMedian(it) > 0 && (
                              <span className="block text-[10px] text-ink-muted font-normal">
                                Sigiloso · Pesquisa Atlas
                              </span>
                            )}
                          </td>
                          <td className="py-3 px-3 whitespace-nowrap">
                            {inKanban ? (
                              <select
                                value={getEffectiveKanbanStage(it)}
                                onChange={(e) => handleStageChange(it.pncp_id, e.target.value)}
                                className="h-8 px-2 rounded-lg bg-surface border border-hairline-strong text-[11px] font-medium text-ink"
                              >
                                {KANBAN_STAGES.map((st) => (
                                  <option key={st.key} value={st.key}>
                                    Kanban: {st.label}
                                  </option>
                                ))}
                              </select>
                            ) : (
                              <span className="inline-flex items-center px-2.5 py-1 rounded-lg bg-surface border border-hairline text-[11px] text-ink-muted">
                                Somente Planilha
                              </span>
                            )}
                          </td>
                          <td className="py-3 pl-3 pr-4 text-right whitespace-nowrap">
                            <div className="inline-flex items-center justify-end gap-1.5">
                              {Boolean(it.dossier) && (
                                <button
                                  type="button"
                                  onClick={() => setToolsModal({ open: true, opp: it, tab: "ask" })}
                                  className="h-8 px-2.5 rounded-lg bg-surface hover:bg-elevated border border-hairline text-ink text-[11px] font-medium inline-flex items-center gap-1 cursor-pointer"
                                  title="Perguntar ao Dr. Li (com contexto completo do Dossiê e Edital)"
                                >
                                  <MessageSquare size={12} /> Dr. Li
                                </button>
                              )}
                              <a
                                href={it.pncp_url}
                                target="_blank"
                                rel="noopener noreferrer"
                                className="h-8 px-2.5 rounded-lg bg-surface hover:bg-elevated border border-hairline text-ink text-[11px] font-medium inline-flex items-center gap-1"
                                title={
                                  String(it.pncp_id || "").startsWith("PCP-") ||
                                  it.source_portal === "Portal de Compras Públicas" ||
                                  String(it.pncp_url || "").includes("portaldecompraspublicas")
                                    ? "Abrir no Portal de Compras Públicas"
                                    : "Abrir no Portal PNCP"
                                }
                              >
                                {String(it.pncp_id || "").startsWith("PCP-") ||
                                it.source_portal === "Portal de Compras Públicas" ||
                                String(it.pncp_url || "").includes("portaldecompraspublicas")
                                  ? "Portal"
                                  : "PNCP"}{" "}
                                <ExternalLink size={11} />
                              </a>
                              <button
                                type="button"
                                onClick={() => handleGenerateDossier(it)}
                                disabled={generatingId === it.pncp_id}
                                className={`h-8 px-3 rounded-lg text-white font-medium text-[11px] inline-flex items-center gap-1.5 cursor-pointer disabled:opacity-60 ${
                                  it.dossier
                                    ? "bg-emerald-600 hover:bg-emerald-700"
                                    : "bg-brand hover:bg-brand-hover"
                                }`}
                              >
                                <FileText size={13} />
                                <span>
                                  {generatingId === it.pncp_id
                                    ? "Gerando..."
                                    : it.dossier
                                    ? "Ver Dossiê"
                                    : "Gerar Dossiê"}
                                </span>
                              </button>
                              <button
                                type="button"
                                onClick={() => handleDeleteSaved(it.pncp_id)}
                                disabled={isDeleting}
                                className="h-8 w-8 rounded-lg bg-red-50 hover:bg-red-100 text-red-700 inline-flex items-center justify-center cursor-pointer disabled:opacity-50"
                                title="Remover da planilha"
                              >
                                {isDeleting ? <Loader2 size={14} className="animate-spin" /> : <Trash2 size={14} />}
                              </button>
                            </div>
                          </td>
                        </tr>
                      );
                    })}
                  </tbody>
                </table>
              </div>

              {/* Cards/linhas responsivos (desktop compacto, tablet e mobile — zero botões cortados) */}
              <div className="2xl:hidden divide-y divide-hairline">
                <div className="px-4 py-2.5 bg-surface border-b border-hairline flex items-center justify-between text-[11px] font-semibold text-ink-muted">
                  <label className="inline-flex items-center gap-2 cursor-pointer">
                    <input
                      type="checkbox"
                      checked={savedItems.length > 0 && selectedSavedIds.length === savedItems.length}
                      onChange={toggleAllSavedSelect}
                      className="rounded border-hairline-strong cursor-pointer"
                    />
                    <span>Selecionar todas ({savedItems.length})</span>
                  </label>
                </div>
                {savedItems.map((it) => {
                  const inKanban = (it.pipeline_stage || "PLANILHA") !== "PLANILHA";
                  const isDeleting = deletingId === it.pncp_id;
                  return (
                    <div key={it.id} className="p-4 space-y-3 hover:bg-surface/40 transition-colors">
                      <div className="flex flex-col sm:flex-row sm:items-start sm:justify-between gap-2.5">
                        <div className="flex items-start gap-2.5 min-w-0 flex-1">
                          <input
                            type="checkbox"
                            checked={selectedSavedIds.includes(it.pncp_id)}
                            onChange={() => toggleSavedSelect(it.pncp_id)}
                            aria-label={`Selecionar ${it.orgao}`}
                            className="mt-1 rounded border-hairline-strong cursor-pointer shrink-0"
                          />
                          <div className="min-w-0 flex-1 space-y-1">
                            <div className="flex flex-wrap items-center gap-1.5 text-[11px] text-ink-muted">
                              <span>{it.city}/{it.uf}</span>
                              <span>·</span>
                              <span>Edital {it.edital_number}</span>
                              {it.laya_status &&
                                Number(it.laya_score || 0) > 0 &&
                                it.dossier?.laya?.active !== false &&
                                it.dossier?.empresa_usuaria?.linked !== false && (
                                  <>
                                    <span>·</span>
                                    <span className="text-emerald-600 font-medium">Laura {it.laya_score}%</span>
                                  </>
                                )}
                            </div>
                            <p className="font-semibold text-xs text-ink leading-snug">{it.orgao}</p>
                            <p className="text-[11px] text-ink-secondary line-clamp-2">{it.objeto}</p>
                          </div>
                        </div>

                        <div className="grid grid-cols-2 sm:flex sm:flex-col sm:items-end gap-2 sm:gap-1 pl-6 sm:pl-0 shrink-0 sm:text-right">
                          <div>
                            <span className="block sm:hidden text-[10px] uppercase text-ink-muted font-medium">Preço</span>
                            <span className={`text-xs font-semibold tabular-nums ${getPriceClass(it)}`}>
                              {formatPriceLabel(it)}
                            </span>
                            {Number(it.estimated_value || 0) <= 0 && getAtlasMedian(it) > 0 && (
                              <span className="block text-[10px] text-ink-muted font-normal">
                                Sigiloso · Pesquisa Atlas
                              </span>
                            )}
                          </div>
                          <div className="text-right">
                            <span className="block sm:hidden text-[10px] uppercase text-ink-muted font-medium">Sessão</span>
                            <span className="font-mono tabular-nums text-[11px] text-ink-secondary">
                              {it.session_date && !String(it.session_date).includes("NÃO INFORMADO")
                                ? it.session_date
                                : "Não informado na capa"}
                            </span>
                          </div>
                        </div>
                      </div>

                      <div className="flex flex-wrap items-center justify-between gap-2 pt-2 border-t border-hairline/70">
                        <div className="flex items-center gap-2">
                          {inKanban ? (
                            <select
                              value={getEffectiveKanbanStage(it)}
                              onChange={(e) => handleStageChange(it.pncp_id, e.target.value)}
                              className="h-8 px-2.5 rounded-lg bg-surface border border-hairline-strong text-[11px] font-medium text-ink"
                            >
                              {KANBAN_STAGES.map((st) => (
                                <option key={st.key} value={st.key}>
                                  Kanban: {st.label}
                                </option>
                              ))}
                            </select>
                          ) : (
                            <span className="inline-flex items-center px-2.5 py-1 rounded-lg bg-surface border border-hairline text-[11px] text-ink-muted">
                              Somente Planilha
                            </span>
                          )}
                        </div>

                        <div className="flex flex-wrap items-center gap-1.5">
                          {Boolean(it.dossier) && (
                            <button
                              type="button"
                              onClick={() => setToolsModal({ open: true, opp: it, tab: "ask" })}
                              className="h-8 px-2.5 rounded-lg bg-surface hover:bg-elevated border border-hairline text-ink text-[11px] font-medium inline-flex items-center gap-1 cursor-pointer"
                              title="Perguntar ao Dr. Li (com contexto completo do Dossiê e Edital)"
                            >
                              <MessageSquare size={12} /> Dr. Li
                            </button>
                          )}
                          <a
                            href={it.pncp_url}
                            target="_blank"
                            rel="noopener noreferrer"
                            className="h-8 px-2.5 rounded-lg bg-surface hover:bg-elevated border border-hairline text-ink text-[11px] font-medium inline-flex items-center gap-1"
                            title={
                              String(it.pncp_id || "").startsWith("PCP-") ||
                              it.source_portal === "Portal de Compras Públicas" ||
                              String(it.pncp_url || "").includes("portaldecompraspublicas")
                                ? "Abrir no Portal de Compras Públicas"
                                : "Abrir no Portal PNCP"
                            }
                          >
                            {String(it.pncp_id || "").startsWith("PCP-") ||
                            it.source_portal === "Portal de Compras Públicas" ||
                            String(it.pncp_url || "").includes("portaldecompraspublicas")
                              ? "Portal"
                              : "PNCP"}{" "}
                            <ExternalLink size={11} />
                          </a>
                          <button
                            type="button"
                            onClick={() => handleGenerateDossier(it)}
                            disabled={generatingId === it.pncp_id}
                            className={`h-8 px-3 rounded-lg text-white font-medium text-[11px] inline-flex items-center justify-center gap-1.5 cursor-pointer disabled:opacity-60 ${
                              it.dossier ? "bg-emerald-600 hover:bg-emerald-700" : "bg-brand hover:bg-brand-hover"
                            }`}
                          >
                            <FileText size={13} />
                            <span>
                              {generatingId === it.pncp_id
                                ? "Gerando..."
                                : it.dossier
                                ? "Ver Dossiê"
                                : "Gerar Dossiê"}
                            </span>
                          </button>
                          <button
                            type="button"
                            onClick={() => handleDeleteSaved(it.pncp_id)}
                            disabled={isDeleting}
                            className="h-8 w-8 rounded-lg bg-red-50 hover:bg-red-100 text-red-700 inline-flex items-center justify-center cursor-pointer disabled:opacity-50"
                            title="Remover da planilha"
                          >
                            {isDeleting ? <Loader2 size={14} className="animate-spin" /> : <Trash2 size={14} />}
                          </button>
                        </div>
                      </div>
                    </div>
                  );
                })}
              </div>
            </div>
          )}
        </div>
      )}

      {readingModal.open && (
        <div className="fixed inset-0 z-50 bg-black/60 backdrop-blur-sm flex items-center justify-center p-4">
          <div className="bg-elevated border border-hairline rounded-2xl w-full max-w-md p-6 space-y-4 shadow-2xl">
            <div className="flex items-center gap-3">
              <div className="w-10 h-10 rounded-xl bg-brand/10 text-brand-ink flex items-center justify-center">
                <Loader2 size={22} className="animate-spin" />
              </div>
              <div>
                <p className="text-[11px] font-semibold uppercase tracking-wider text-brand-ink">
                  Oráculo em Ação
                </p>
                <h4 className="text-sm font-semibold text-ink line-clamp-1">
                  {readingModal.orgao}
                </h4>
              </div>
            </div>

            <div className="space-y-2.5 text-xs">
              {[
                "1. Baixando Edital oficial e todos os Anexos...",
                "2. Lendo folha por folha (escopo, materiais, datas e valor)...",
                "3. Laura auditando Certidões e Declarações no Cofre...",
                "4. Dr. Li gerando Dossiê Executivo A4...",
              ].map((label, idx) => {
                const stepNum = idx + 1;
                const done = readingModal.step > stepNum;
                const active = readingModal.step === stepNum;
                return (
                  <div
                    key={label}
                    className={`p-3 rounded-xl border flex items-center gap-2.5 transition-all ${
                      done
                        ? "bg-emerald-50 border-emerald-200 text-emerald-800 font-semibold"
                        : active
                        ? "bg-brand/10 border-[#FF4F00]/30 text-ink font-medium"
                        : "bg-surface border-hairline text-ink-muted"
                    }`}
                  >
                    {done ? (
                      <CheckCircle2 size={15} className="text-emerald-600 shrink-0" />
                    ) : active ? (
                      <Loader2 size={15} className="animate-spin text-brand-ink shrink-0" />
                    ) : (
                      <span className="w-3.5 h-3.5 rounded-full border border-hairline-strong shrink-0" />
                    )}
                    <span>{label}</span>
                  </div>
                );
              })}
            </div>
          </div>
        </div>
      )}

      {toolsModal.open && toolsModal.opp && (
        <EditalToolsModal
          opportunity={toolsModal.opp}
          initialTab={toolsModal.tab || "ask"}
          onClose={() => setToolsModal({ open: false })}
        />
      )}

      {a4Modal.open && (
        <CloudDossierA4Modal
          mode={a4Modal.mode}
          dossier={a4Modal.dossier}
          savedItems={savedItems}
          userName={userName}
          onRegenerate={
            a4Modal.mode === "dossier" && a4Modal.opp
              ? () => handleGenerateDossier(a4Modal.opp, true)
              : undefined
          }
          onClose={() => setA4Modal({ open: false, mode: "dossier" })}
        />
      )}
    </div>
  );
}
