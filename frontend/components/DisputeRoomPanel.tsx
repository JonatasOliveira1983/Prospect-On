"use client";

import React, { useEffect, useState } from "react";
import { Radio, Zap, BellRing, ShieldAlert, Send, RefreshCw } from "lucide-react";
import { api } from "../lib/api";

export default function DisputeRoomPanel({
  savedItems = [],
  preparedDispute = null,
}: {
  savedItems?: any[];
  preparedDispute?: any;
}) {
  const [selectedId, setSelectedId] = useState(
    preparedDispute?.pncp_id || savedItems[0]?.pncp_id || ""
  );
  const [portal, setPortal] = useState("Compras.gov");
  const [events, setEvents] = useState<any[]>([]);
  const [urgentCount, setUrgentCount] = useState(0);
  const [simMessage, setSimMessage] = useState("");

  // Estratégia de lances (preenchida com dados reais da oportunidade selecionada ou pelo Oráculo)
  const [estimatedValue, setEstimatedValue] = useState(
    preparedDispute?.estimated_value
      ? String(preparedDispute.estimated_value)
      : savedItems[0]?.estimated_value
      ? String(savedItems[0].estimated_value)
      : ""
  );
  const [currentBestBid, setCurrentBestBid] = useState("");
  const [decrementPct, setDecrementPct] = useState("0.5");
  const [costFloor, setCostFloor] = useState("");
  const [mode, setMode] = useState("ASSISTIDO");
  const [bidPlan, setBidPlan] = useState<any>(preparedDispute?.bid_plan || null);

  useEffect(() => {
    if (preparedDispute) {
      if (preparedDispute.pncp_id) setSelectedId(preparedDispute.pncp_id);
      if (preparedDispute.estimated_value) {
        setEstimatedValue(String(preparedDispute.estimated_value));
      }
      if (preparedDispute.bid_plan) {
        setBidPlan(preparedDispute.bid_plan);
      }
    }
  }, [preparedDispute]);

  const loadMonitor = async () => {
    const res = await api.biddingMonitorEvents();
    if (res.ok) {
      const d = await res.json();
      setEvents(d.events || []);
      setUrgentCount(d.urgent_count || 0);
    }
  };

  useEffect(() => {
    loadMonitor();
  }, []);

  const handleSelectSaved = (pncpId: string) => {
    setSelectedId(pncpId);
    const found = savedItems.find((s) => s.pncp_id === pncpId);
    if (found?.estimated_value) {
      setEstimatedValue(String(found.estimated_value));
    }
  };

  const handleStartMonitor = async () => {
    if (!selectedId.trim()) return;
    const found = savedItems.find((s) => s.pncp_id === selectedId);
    await api.biddingMonitorStart({
      pncp_id: selectedId.trim(),
      orgao: found?.orgao || "Pregão Selecionado",
      edital_number: found?.edital_number || "",
      portal,
    });
    await loadMonitor();
  };

  const handlePushEvent = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!simMessage.trim() || !selectedId.trim()) return;
    await api.biddingMonitorPushEvent({
      pncp_id: selectedId.trim(),
      sender: "Pregoeiro (Portal)",
      message: simMessage.trim(),
    });
    setSimMessage("");
    await loadMonitor();
  };

  const handleSimulateBid = async (e: React.FormEvent) => {
    e.preventDefault();
    const res = await api.biddingDisputeSimulate({
      estimated_value: parseFloat(estimatedValue) || 0,
      current_best_bid: parseFloat(currentBestBid) || 0,
      decrement_pct: parseFloat(decrementPct) || 0.5,
      cost_floor: parseFloat(costFloor) || 0,
      mode,
    });
    if (res.ok) setBidPlan(await res.json());
  };

  return (
    <div className="grid grid-cols-1 lg:grid-cols-2 gap-5">
      {/* Monitor de Chat do Pregão (Sentinela) */}
      <div className="bg-elevated border border-hairline rounded-xl p-5 space-y-4 shadow-sm">
        <div className="flex items-center justify-between gap-2">
          <div className="flex items-center gap-2 text-brand-ink text-xs font-semibold uppercase tracking-wider">
            <Radio size={15} />
            <span>Sentinela — Monitor de Chat do Pregão</span>
          </div>
          {urgentCount > 0 && (
            <span className="px-2.5 py-0.5 rounded-xl bg-red-100 text-red-700 text-[10px] font-medium flex items-center gap-1">
              <BellRing size={11} /> {urgentCount} alerta(s)
            </span>
          )}
        </div>

        {savedItems.length > 0 && (
          <select
            value={selectedId}
            onChange={(e) => handleSelectSaved(e.target.value)}
            className="w-full px-3 py-2 rounded-xl bg-surface border border-hairline-strong text-xs font-semibold text-ink"
          >
            <option value="">Selecione uma licitação da sua Planilha...</option>
            {savedItems.map((s) => (
              <option key={s.id} value={s.pncp_id}>
                {s.orgao} — Edital {s.edital_number} ({s.pncp_id})
              </option>
            ))}
          </select>
        )}

        <div className="grid grid-cols-1 sm:grid-cols-3 gap-2">
          <input
            value={selectedId}
            onChange={(e) => setSelectedId(e.target.value)}
            placeholder="ID PNCP / Pregão"
            className="px-3 py-2 rounded-xl bg-surface border border-hairline-strong text-xs"
          />
          <select
            value={portal}
            onChange={(e) => setPortal(e.target.value)}
            className="px-3 py-2 rounded-xl bg-surface border border-hairline-strong text-xs"
          >
            <option value="Compras.gov">Compras.gov</option>
            <option value="BLL">BLL Compras</option>
            <option value="BNC">BNC</option>
            <option value="Licitanet">Licitanet</option>
          </select>
          <button
            type="button"
            onClick={handleStartMonitor}
            className="px-3 py-2 rounded-xl bg-surface border border-hairline-strong text-ink text-xs font-medium cursor-pointer"
          >
            Iniciar Monitor
          </button>
        </div>

        <form onSubmit={handlePushEvent} className="flex gap-2">
          <input
            value={simMessage}
            onChange={(e) => setSimMessage(e.target.value)}
            placeholder="Registrar mensagem do portal (ou use o Conector Chrome)..."
            className="flex-1 px-3 py-2 rounded-xl bg-surface border border-hairline-strong text-xs"
          />
          <button
            type="submit"
            className="px-3 py-2 rounded-xl bg-brand text-white text-xs font-medium flex items-center gap-1 cursor-pointer"
          >
            <Send size={12} /> Enviar
          </button>
          <button
            type="button"
            onClick={loadMonitor}
            className="p-2 rounded-xl bg-surface border border-hairline-strong cursor-pointer"
            title="Atualizar"
          >
            <RefreshCw size={13} />
          </button>
        </form>

        <div className="space-y-2 max-h-64 overflow-y-auto">
          {events.length === 0 ? (
            <p className="text-xs text-ink-muted text-center py-6">
              Nenhum evento registrado. Selecione um pregão e conecte a extensão em `extension_pregao_connector/`.
            </p>
          ) : (
            events.map((ev) => (
              <div
                key={ev.id}
                className={`p-3 rounded-xl border text-xs ${
                  ev.is_urgent ? "bg-red-50 border-red-200" : "bg-surface border-hairline"
                }`}
              >
                <div className="flex items-center justify-between text-[10px] font-medium text-ink-muted mb-1">
                  <span>{ev.sender} • {ev.pncp_id}</span>
                  <span>{ev.timestamp}</span>
                </div>
                <p className="text-ink">{ev.message}</p>
              </div>
            ))
          )}
        </div>
      </div>

      {/* Sentinela — Estratégia & Robô Assistido com Stop-Loss */}
      <div className="bg-elevated border border-hairline rounded-xl p-5 space-y-4 shadow-sm">
        <div className="flex items-center gap-2 text-ink text-xs font-semibold uppercase tracking-wider">
          <Zap size={15} className="text-brand-ink" />
          <span>Sentinela — Estratégia & Trava Stop-Loss</span>
        </div>

        <form onSubmit={handleSimulateBid} className="grid grid-cols-2 gap-3">
          <div className="space-y-1">
            <label className="text-[11px] font-medium text-ink">Valor Estimado do Edital (R$)</label>
            <input
              type="number"
              value={estimatedValue}
              onChange={(e) => setEstimatedValue(e.target.value)}
              placeholder="Ex: 150000"
              className="w-full px-3 py-2 rounded-xl bg-surface border border-hairline-strong text-xs"
              required
            />
          </div>
          <div className="space-y-1">
            <label className="text-[11px] font-medium text-ink">Melhor Lance Atual (R$)</label>
            <input
              type="number"
              value={currentBestBid}
              onChange={(e) => setCurrentBestBid(e.target.value)}
              placeholder="Opcional (usa estimado se vazio)"
              className="w-full px-3 py-2 rounded-xl bg-surface border border-hairline-strong text-xs"
            />
          </div>
          <div className="space-y-1">
            <label className="text-[11px] font-medium text-ink">Seu Custo Direto Base (R$)</label>
            <input
              type="number"
              value={costFloor}
              onChange={(e) => setCostFloor(e.target.value)}
              placeholder="Custo real da obra/serviço"
              className="w-full px-3 py-2 rounded-xl bg-surface border border-hairline-strong text-xs"
            />
          </div>
          <div className="space-y-1">
            <label className="text-[11px] font-medium text-ink">Decremento (%)</label>
            <input
              type="number"
              step="0.1"
              value={decrementPct}
              onChange={(e) => setDecrementPct(e.target.value)}
              className="w-full px-3 py-2 rounded-xl bg-surface border border-hairline-strong text-xs"
            />
          </div>
          <div className="col-span-2 flex items-center gap-3">
            <select
              value={mode}
              onChange={(e) => setMode(e.target.value)}
              className="px-3 py-2.5 rounded-xl bg-surface border border-hairline-strong text-xs"
            >
              <option value="ASSISTIDO">Modo Assistido (Aprovação Manual)</option>
              <option value="AUTOMATICO_CONECTOR">Automático via Conector Chrome</option>
            </select>
            <button
              type="submit"
              className="flex-1 px-4 py-2.5 rounded-xl bg-brand hover:bg-brand-hover text-white font-medium text-xs cursor-pointer"
            >
              Calcular Próximo Lance
            </button>
          </div>
        </form>

        {bidPlan && (
          <div
            className={`p-4 rounded-xl border space-y-2 text-xs ${
              bidPlan.can_bid
                ? "bg-emerald-50 border-emerald-200 text-emerald-950"
                : "bg-red-50 border-red-200 text-red-900"
            }`}
          >
            <div className="flex items-center justify-between font-semibold">
              <span className="flex items-center gap-1.5">
                {!bidPlan.can_bid && <ShieldAlert size={14} />}
                {bidPlan.can_bid ? "PRÓXIMO LANCE RECOMENDADO" : "TRAVA STOP-LOSS ACIONADA"}
              </span>
              <span className="text-sm">
                {Number(bidPlan.next_bid || 0).toLocaleString("pt-BR", { style: "currency", currency: "BRL" })}
              </span>
            </div>
            <p>{bidPlan.reason}</p>
            <p className="text-[11px] opacity-80">
              Piso Stop-Loss: {Number(bidPlan.stop_loss_floor || 0).toLocaleString("pt-BR", { style: "currency", currency: "BRL" })}
            </p>
          </div>
        )}
      </div>
    </div>
  );
}
