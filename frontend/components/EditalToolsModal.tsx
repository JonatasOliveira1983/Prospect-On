"use client";

import React, { useState } from "react";
import { X, MessageSquare, Scale, Send, Loader2, Copy, Check, FileText, ExternalLink, Calendar, MapPin, DollarSign } from "lucide-react";
import { api } from "../lib/api";

interface EditalToolsModalProps {
  opportunity: any;
  initialTab?: "ask" | "petition";
  onClose: () => void;
}

export default function EditalToolsModal({
  opportunity,
  initialTab = "ask",
  onClose,
}: EditalToolsModalProps) {
  const [tab, setTab] = useState<"ask" | "petition">(initialTab);

  // Pergunte ao Edital
  const [question, setQuestion] = useState("");
  const [asking, setAsking] = useState(false);
  const [askHistory, setAskHistory] = useState<Array<{ q: string; a: string; citations?: any[]; motor?: string }>>([]);

  // Hermes Jurídico
  const [petitionType, setPetitionType] = useState<"esclarecimento" | "impugnacao" | "recurso">("esclarecimento");
  const [contestedPoint, setContestedPoint] = useState("");
  const [legalBasis, setLegalBasis] = useState("");
  const [generatingPetition, setGeneratingPetition] = useState(false);
  const [petitionResult, setPetitionResult] = useState<any>(null);
  const [copied, setCopied] = useState(false);

  const handleAsk = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!question.trim() || asking) return;
    const q = question.trim();
    setAsking(true);
    setQuestion("");
    try {
      const res = await api.biddingAskEdital(opportunity, q);
      const data = await res.json();
      setAskHistory((prev) => [
        ...prev,
        { q, a: data.answer || "Sem resposta.", citations: data.citations || [], motor: data.motor },
      ]);
    } catch {
      setAskHistory((prev) => [...prev, { q, a: "Erro ao consultar o edital." }]);
    } finally {
      setAsking(false);
    }
  };

  const handleGeneratePetition = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!contestedPoint.trim() || generatingPetition) return;
    setGeneratingPetition(true);
    try {
      const res = await api.biddingPetitions(opportunity, petitionType, contestedPoint.trim(), legalBasis.trim());
      const data = await res.json();
      setPetitionResult(data);
    } finally {
      setGeneratingPetition(false);
    }
  };

  const handleCopy = () => {
    if (!petitionResult?.content) return;
    navigator.clipboard.writeText(petitionResult.content);
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  };

  const dossierIdent = opportunity?.dossier?.identificacao || {};
  const dossierHermes = opportunity?.dossier?.hermes || {};
  const atlasMedian = Number(opportunity?.dossier?.atlas_market?.statistics?.median || 0);
  const estVal = Number(opportunity?.estimated_value || dossierIdent.estimated_value || 0);
  const isSigiloso = Boolean(opportunity?.orcamento_sigiloso || dossierIdent.orcamento_sigiloso);
  const priceDisplay =
    estVal > 0
      ? estVal.toLocaleString("pt-BR", { style: "currency", currency: "BRL" })
      : atlasMedian > 0
      ? `Ref. Atlas: ${atlasMedian.toLocaleString("pt-BR", { style: "currency", currency: "BRL" })}`
      : isSigiloso
      ? "Sigiloso (Art. 24)"
      : "Não informado no edital";
  const requisitos: string[] = Array.isArray(dossierHermes.requisitos_habilitacao)
    ? dossierHermes.requisitos_habilitacao
    : [];

  return (
    <div className="fixed inset-0 z-50 bg-black/60 backdrop-blur-sm flex justify-end">
      <div className="bg-elevated border-l border-hairline w-full max-w-6xl h-full flex flex-col shadow-2xl overflow-hidden">
        {/* Header */}
        <div className="px-5 py-4 bg-surface border-b border-hairline flex items-center justify-between gap-3 shrink-0">
          <div className="min-w-0">
            <p className="text-xs font-semibold text-brand-ink uppercase tracking-wider">
              Oráculo PNCP • Dr. Li (Gaveta 50/50 · Edital &amp; Jurídico)
            </p>
            <h3 className="text-sm font-semibold text-ink truncate">
              {opportunity?.orgao} — Edital {opportunity?.edital_number || "PNCP"}
            </h3>
          </div>
          <div className="flex items-center gap-2 shrink-0">
            {opportunity?.pncp_url && (
              <a
                href={opportunity.pncp_url}
                target="_blank"
                rel="noopener noreferrer"
                className="h-9 px-3 rounded-xl bg-canvas border border-hairline text-xs font-medium text-ink hover:bg-surface inline-flex items-center gap-1.5"
              >
                <span>PNCP</span>
                <ExternalLink size={13} />
              </a>
            )}
            <button
              type="button"
              onClick={onClose}
              aria-label="Fechar gaveta"
              className="p-2 rounded-xl bg-canvas border border-hairline text-ink-muted hover:text-ink cursor-pointer"
            >
              <X size={16} />
            </button>
          </div>
        </div>

        {/* Body 50/50 Desktop Split */}
        <div className="flex-1 min-h-0 grid grid-cols-1 lg:grid-cols-12 overflow-y-auto lg:overflow-hidden">
          {/* Esquerda (50% Desktop): Resumo Estruturado do Edital */}
          <div className="lg:col-span-6 p-5 lg:overflow-y-auto lg:border-r lg:border-hairline bg-canvas/50 space-y-4">
            <div className="flex items-center justify-between gap-2">
              <h4 className="text-xs font-bold uppercase tracking-wider text-ink">
                Resumo Estruturado do Edital
              </h4>
              <span className="text-[11px] font-medium text-ink-muted">
                {opportunity?.modality || dossierIdent.modality || "Licitação"}
              </span>
            </div>

            <div className="grid grid-cols-1 sm:grid-cols-3 gap-2.5">
              <div className="p-3 rounded-xl bg-surface border border-hairline space-y-0.5">
                <p className="text-[10px] font-semibold uppercase text-ink-muted flex items-center gap-1">
                  <DollarSign size={11} /> Valor
                </p>
                <p
                  className={`text-xs font-bold tabular-nums ${
                    estVal > 0
                      ? "text-emerald-600 dark:text-emerald-400"
                      : atlasMedian > 0
                      ? "text-indigo-600 dark:text-indigo-400"
                      : "text-ink"
                  }`}
                >
                  {priceDisplay}
                </p>
              </div>
              <div className="p-3 rounded-xl bg-surface border border-hairline space-y-0.5">
                <p className="text-[10px] font-semibold uppercase text-ink-muted flex items-center gap-1">
                  <Calendar size={11} /> Sessão
                </p>
                <p className="text-xs font-bold text-ink tabular-nums">
                  {opportunity?.session_date && !String(opportunity.session_date).includes("NÃO INFORMADO")
                    ? opportunity.session_date
                    : dossierIdent.session_date || "Não informado"}
                </p>
              </div>
              <div className="p-3 rounded-xl bg-surface border border-hairline space-y-0.5">
                <p className="text-[10px] font-semibold uppercase text-ink-muted flex items-center gap-1">
                  <MapPin size={11} /> Localidade
                </p>
                <p className="text-xs font-bold text-ink">
                  {opportunity?.city || dossierIdent.city || "N/D"}/{opportunity?.uf || dossierIdent.uf || "N/D"}
                </p>
              </div>
            </div>

            <div className="p-4 rounded-xl bg-surface border border-hairline space-y-1.5">
              <p className="text-[10px] font-bold uppercase tracking-wider text-ink-muted">
                Objeto Oficial
              </p>
              <p className="text-xs text-ink leading-relaxed">
                {opportunity?.objeto || "Não informado no documento oficial."}
              </p>
            </div>

            {dossierHermes.resumo_executivo && (
              <div className="p-4 rounded-xl bg-surface border border-hairline space-y-1.5">
                <p className="text-[10px] font-bold uppercase tracking-wider text-brand-ink">
                  Resumo Executivo (Dr. Li)
                </p>
                <p className="text-xs text-ink-secondary leading-relaxed">
                  {dossierHermes.resumo_executivo}
                </p>
              </div>
            )}

            {requisitos.length > 0 && (
              <div className="p-4 rounded-xl bg-surface border border-hairline space-y-2">
                <p className="text-[10px] font-bold uppercase tracking-wider text-ink-muted">
                  Requisitos de Habilitação Extraídos ({requisitos.length})
                </p>
                <ul className="list-disc pl-4 space-y-1 text-xs text-ink-secondary leading-snug">
                  {requisitos.slice(0, 8).map((req, idx) => (
                    <li key={idx}>{req}</li>
                  ))}
                </ul>
              </div>
            )}
          </div>

          {/* Direita (50% Desktop): Chat Dr. Li + Petições */}
          <div className="lg:col-span-6 flex flex-col min-h-0">
            {/* Sub-tabs */}
            <div className="px-5 pt-2 flex gap-2 border-b border-hairline bg-canvas shrink-0">
              <button
                type="button"
                onClick={() => setTab("ask")}
                className={`px-4 py-2.5 text-xs font-medium border-b-2 flex items-center gap-2 cursor-pointer ${
                  tab === "ask"
                    ? "border-[#FF4F00] text-brand-ink"
                    : "border-transparent text-ink-muted hover:text-ink"
                }`}
              >
                <MessageSquare size={14} />
                <span>Pergunte ao Edital</span>
              </button>
              <button
                type="button"
                onClick={() => setTab("petition")}
                className={`px-4 py-2.5 text-xs font-medium border-b-2 flex items-center gap-2 cursor-pointer ${
                  tab === "petition"
                    ? "border-[#FF4F00] text-brand-ink"
                    : "border-transparent text-ink-muted hover:text-ink"
                }`}
              >
                <Scale size={14} />
                <span>Dr. Li Jurídico (Petições)</span>
              </button>
            </div>

            <div className="p-5 flex-1 min-h-0 flex flex-col overflow-y-auto space-y-4">
              {tab === "ask" ? (
                <div className="flex-1 flex flex-col min-h-0 space-y-4">
                  <div className="flex flex-wrap gap-2 shrink-0">
                    {[
                      "Exige visita técnica obrigatória?",
                      "Qual o prazo de entrega ou execução?",
                      "Exige balanço patrimonial ou índices contábeis?",
                      "Quais atestados técnicos são exigidos?",
                    ].map((sug) => (
                      <button
                        key={sug}
                        type="button"
                        onClick={() => setQuestion(sug)}
                        className="px-3 py-1.5 rounded-xl bg-surface hover:bg-canvas border border-hairline text-[11px] font-semibold text-ink-secondary cursor-pointer"
                      >
                        {sug}
                      </button>
                    ))}
                  </div>

                  <div className="space-y-3 flex-1 overflow-y-auto pr-1 min-h-[180px]">
                    {askHistory.length === 0 ? (
                      <div className="p-6 text-center rounded-xl bg-surface border border-dashed border-hairline-strong text-xs text-ink-muted">
                        Faça qualquer pergunta sobre este edital. O Dr. Li lê o PDF oficial em memória e cita a página exata.
                      </div>
                    ) : (
                      askHistory.map((item, idx) => (
                        <div key={idx} className="space-y-2">
                          <div className="bg-surface border border-hairline-strong text-ink text-xs font-semibold px-4 py-2.5 rounded-xl ml-8">
                            {item.q}
                          </div>
                          <div className="bg-surface border border-hairline text-ink text-xs p-4 rounded-xl mr-4 space-y-2 whitespace-pre-wrap">
                            <p>{item.a}</p>
                            {item.motor && (
                              <p className="text-[10px] font-medium text-ink-muted">Motor: {item.motor}</p>
                            )}
                          </div>
                        </div>
                      ))
                    )}
                  </div>

                  <form onSubmit={handleAsk} className="flex gap-2 pt-2 border-t border-hairline shrink-0">
                    <input
                      value={question}
                      onChange={(e) => setQuestion(e.target.value)}
                      placeholder="Digite sua pergunta sobre o edital..."
                      className="flex-1 px-4 py-2.5 rounded-xl bg-surface border border-hairline-strong text-xs text-ink focus:outline-none focus:border-brand"
                    />
                    <button
                      type="submit"
                      disabled={asking}
                      className="px-4 py-2.5 rounded-xl bg-brand hover:bg-brand-hover text-white font-medium text-xs flex items-center gap-1.5 cursor-pointer disabled:opacity-60"
                    >
                      {asking ? <Loader2 size={14} className="animate-spin" /> : <Send size={14} />}
                      <span>Perguntar</span>
                    </button>
                  </form>
                </div>
              ) : (
                <div className="space-y-4">
                  <form onSubmit={handleGeneratePetition} className="space-y-3">
                    <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
                      <div className="space-y-1">
                        <label className="text-[11px] font-medium text-ink">Tipo de Peça Jurídica</label>
                        <select
                          value={petitionType}
                          onChange={(e) => setPetitionType(e.target.value as any)}
                          className="w-full px-3 py-2.5 rounded-xl bg-surface border border-hairline-strong text-xs text-ink"
                        >
                          <option value="esclarecimento">Pedido de Esclarecimento (Art. 164)</option>
                          <option value="impugnacao">Impugnação ao Edital (Art. 164)</option>
                          <option value="recurso">Recurso Administrativo (Art. 165)</option>
                        </select>
                      </div>
                      <div className="space-y-1">
                        <label className="text-[11px] font-medium text-ink">Base Legal (Opcional)</label>
                        <input
                          value={legalBasis}
                          onChange={(e) => setLegalBasis(e.target.value)}
                          placeholder="Ex: Art. 9º, I e Art. 67 da Lei 14.133/2021"
                          className="w-full px-3 py-2.5 rounded-xl bg-surface border border-hairline-strong text-xs text-ink"
                        />
                      </div>
                    </div>

                    <div className="space-y-1">
                      <label className="text-[11px] font-medium text-ink">Ponto Questionado / Fato</label>
                      <textarea
                        rows={3}
                        value={contestedPoint}
                        onChange={(e) => setContestedPoint(e.target.value)}
                        placeholder="Descreva a cláusula restritiva, dúvida técnica ou motivo do recurso..."
                        className="w-full px-3 py-2.5 rounded-xl bg-surface border border-hairline-strong text-xs text-ink"
                      />
                    </div>

                    <button
                      type="submit"
                      disabled={generatingPetition}
                      className="px-4 py-2.5 rounded-xl bg-brand hover:bg-brand-hover text-white font-medium text-xs flex items-center gap-2 cursor-pointer disabled:opacity-60"
                    >
                      {generatingPetition ? <Loader2 size={14} className="animate-spin" /> : <FileText size={14} />}
                      <span>Gerar Minuta (Lei 14.133/2021)</span>
                    </button>
                  </form>

                  {petitionResult && (
                    <div className="bg-surface border border-hairline rounded-xl p-4 space-y-3">
                      <div className="flex items-center justify-between gap-2">
                        <div>
                          <p className="text-xs font-semibold text-ink">{petitionResult.title}</p>
                          <p className="text-[10px] text-ink-muted">{petitionResult.motor}</p>
                        </div>
                        <button
                          type="button"
                          onClick={handleCopy}
                          className="px-3 py-1.5 rounded-xl bg-canvas border border-hairline-strong text-xs font-medium text-ink flex items-center gap-1.5 cursor-pointer"
                        >
                          {copied ? <Check size={13} className="text-emerald-600" /> : <Copy size={13} />}
                          <span>{copied ? "Copiado!" : "Copiar Minuta"}</span>
                        </button>
                      </div>
                      <pre className="text-xs text-ink whitespace-pre-wrap font-sans bg-canvas p-4 rounded-xl border border-hairline max-h-[260px] overflow-y-auto">
                        {petitionResult.content}
                      </pre>
                    </div>
                  )}
                </div>
              )}
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
