"use client";

import React, { useState } from "react";
import { X, MessageSquare, Scale, Send, Loader2, Copy, Check, FileText } from "lucide-react";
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

  return (
    <div className="fixed inset-0 z-50 bg-black/60 backdrop-blur-sm flex items-center justify-center p-4">
      <div className="bg-elevated border border-hairline rounded-2xl w-full max-w-3xl max-h-[90vh] flex flex-col shadow-2xl overflow-hidden">
        {/* Header */}
        <div className="px-5 py-4 bg-surface border-b border-hairline flex items-center justify-between gap-3">
          <div>
            <p className="text-xs font-semibold text-brand-ink uppercase tracking-wider">
              Oráculo PNCP • Dr. Li (Edital & Jurídico)
            </p>
            <h3 className="text-sm font-semibold text-ink line-clamp-1">
              {opportunity?.orgao} — Edital {opportunity?.edital_number}
            </h3>
          </div>
          <button
            onClick={onClose}
            className="p-2 rounded-xl bg-white border border-hairline text-ink-muted hover:text-ink cursor-pointer"
          >
            <X size={16} />
          </button>
        </div>

        {/* Sub-tabs */}
        <div className="px-5 pt-3 flex gap-2 border-b border-hairline bg-canvas">
          <button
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

        {/* Body */}
        <div className="p-5 overflow-y-auto flex-1 space-y-4">
          {tab === "ask" ? (
            <div className="space-y-4">
              <div className="flex flex-wrap gap-2">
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
                    className="px-3 py-1.5 rounded-xl bg-surface hover:bg-[#EFE9E0] border border-hairline text-[11px] font-semibold text-ink-secondary cursor-pointer"
                  >
                    {sug}
                  </button>
                ))}
              </div>

              <div className="space-y-3 max-h-[340px] overflow-y-auto pr-1">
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

              <form onSubmit={handleAsk} className="flex gap-2">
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
                      className="px-3 py-1.5 rounded-xl bg-white border border-hairline-strong text-xs font-medium text-ink flex items-center gap-1.5 cursor-pointer"
                    >
                      {copied ? <Check size={13} className="text-emerald-600" /> : <Copy size={13} />}
                      <span>{copied ? "Copiado!" : "Copiar Minuta"}</span>
                    </button>
                  </div>
                  <pre className="text-xs text-ink whitespace-pre-wrap font-sans bg-white p-4 rounded-xl border border-hairline max-h-[260px] overflow-y-auto">
                    {petitionResult.content}
                  </pre>
                </div>
              )}
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
