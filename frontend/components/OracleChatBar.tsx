"use client";

import React, { useEffect, useRef, useState } from "react";
import {
  ArrowUp,
  Check,
  ChevronDown,
  ExternalLink,
  FileSpreadsheet,
  Mic,
  MicOff,
  RotateCcw,
  SlidersHorizontal,
  Square,
} from "lucide-react";
import { api } from "../lib/api";
import { AgentMarkdown } from "./agent-ui/AgentMarkdown";
import { FilterApprovalBar } from "./agent-ui/FilterApprovalBar";
import { SpiralLoader, TextShimmer } from "./agent-ui/SpiralLoader";
import { AgentToolCall, ToolCallRow } from "./agent-ui/ToolCallRow";
import { OracleOrb3D } from "./agent-ui/OracleOrb3D";

export type OracleMode = "auto" | "search" | "vault" | "legal";

interface ChatMessage {
  id: string;
  role: "user" | "assistant";
  text: string;
  thinking?: string;
  toolCalls?: AgentToolCall[];
  proposedFilters?: any;
  searchItems?: any[];
  motor?: string;
}

interface OracleChatBarProps {
  onSearchExecuted: (searchResult: any, filtersApplied: any) => void;
  onNavigateTab?: (
    tab: "search" | "saved" | "vault" | "digest" | "market" | "dispute"
  ) => void;
  onOpenFilters?: () => void;
  onClearResults?: () => void;
  hasResults?: boolean;
  activeResults?: any[];
  onKanbanUpdated?: () => void;
  onDisputePrepared?: (dispute: any) => void;
  topSlot?: React.ReactNode;
  resultsSlot?: React.ReactNode;
}

const MODE_OPTIONS: { id: OracleMode; label: string }[] = [
  { id: "auto", label: "Automático" },
  { id: "search", label: "Argos · Busca" },
  { id: "vault", label: "Laura · Cofre" },
  { id: "legal", label: "Dr. Li · Normas" },
];

export default function OracleChatBar({
  onSearchExecuted,
  onNavigateTab,
  onOpenFilters,
  onClearResults,
  hasResults = false,
  activeResults = [],
  onKanbanUpdated,
  onDisputePrepared,
  topSlot,
  resultsSlot,
}: OracleChatBarProps) {
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [input, setInput] = useState("");
  const [mode, setMode] = useState<OracleMode>("auto");
  const [modeMenuOpen, setModeMenuOpen] = useState(false);
  const modeMenuRef = useRef<HTMLDivElement>(null);
  const activeModeOption =
    MODE_OPTIONS.find((opt) => opt.id === mode) || MODE_OPTIONS[0];
  const [sending, setSending] = useState(false);
  const [pendingFilters, setPendingFilters] = useState<any>(null);
  const [lastExecutedFilters, setLastExecutedFilters] = useState<any>(null);
  const [currentPage, setCurrentPage] = useState(1);
  const [savedCardIds, setSavedCardIds] = useState<Record<string, boolean>>({});
  const [savingBatchMsgId, setSavingBatchMsgId] = useState<string | null>(null);

  const handleSaveOneToSheet = async (item: any) => {
    const key = String(item?.pncp_id || item?.id || item?.objeto || "");
    if (!key) return;
    try {
      const res = await api.biddingSave(item);
      if (res.ok) {
        setSavedCardIds((prev) => ({ ...prev, [key]: true }));
        if (onKanbanUpdated) onKanbanUpdated();
      }
    } catch {}
  };

  const handleSaveAllToSheet = async (msgId: string, items: any[]) => {
    if (!items.length) return;
    setSavingBatchMsgId(msgId);
    try {
      const res = await api.biddingSaveBatch(items, "Busca Oráculo Multi-Portal");
      if (res.ok) {
        const next: Record<string, boolean> = {};
        items.forEach((it) => {
          const k = String(it?.pncp_id || it?.id || it?.objeto || "");
          if (k) next[k] = true;
        });
        setSavedCardIds((prev) => ({ ...prev, ...next }));
        if (onKanbanUpdated) onKanbanUpdated();
      }
    } catch {
    } finally {
      setSavingBatchMsgId(null);
    }
  };
  const [historyLoaded, setHistoryLoaded] = useState(false);

  const [listening, setListening] = useState(false);
  const [voiceSupported, setVoiceSupported] = useState(false);
  const recognitionRef = useRef<any>(null);
  const abortRef = useRef<AbortController | null>(null);
  const userAbortedRef = useRef<boolean>(false);
  const canStopAtRef = useRef<number>(0);
  const textareaRef = useRef<HTMLTextAreaElement>(null);
  const endRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    const el = textareaRef.current;
    if (!el) return;
    el.style.height = "auto";
    el.style.height = `${Math.min(el.scrollHeight, 192)}px`;
  }, [input]);

  useEffect(() => {
    if (!modeMenuOpen) return;
    const handleMouseDown = (e: MouseEvent) => {
      if (modeMenuRef.current && !modeMenuRef.current.contains(e.target as Node)) {
        setModeMenuOpen(false);
      }
    };
    const handleKeyDown = (e: KeyboardEvent) => {
      if (e.key === "Escape") setModeMenuOpen(false);
    };
    document.addEventListener("mousedown", handleMouseDown);
    document.addEventListener("keydown", handleKeyDown);
    return () => {
      document.removeEventListener("mousedown", handleMouseDown);
      document.removeEventListener("keydown", handleKeyDown);
    };
  }, [modeMenuOpen]);

  useEffect(() => {
    if (typeof window !== "undefined") {
      const SR =
        (window as any).SpeechRecognition ||
        (window as any).webkitSpeechRecognition;
      if (SR) setVoiceSupported(true);
    }

    api
      .biddingChatHistory()
      .then((r) => (r.ok ? r.json() : null))
      .then((d) => {
        if (d?.items && Array.isArray(d.items) && d.items.length > 0) {
          const loaded: ChatMessage[] = d.items.map((m: any) => ({
            id: m.id || `hist-${Math.random()}`,
            role: m.role === "user" ? "user" : "assistant",
            text: m.text || "",
            toolCalls: m.meta?.tool_calls || [],
            proposedFilters: m.meta?.proposed_filters || undefined,
            motor: m.meta?.motor || undefined,
          }));
          setMessages(loaded);
          const lastWithFilters = [...loaded]
            .reverse()
            .find((m) => m.role === "assistant" && m.proposedFilters);
          if (lastWithFilters?.proposedFilters) {
            setPendingFilters(lastWithFilters.proposedFilters);
          }
        }
      })
      .catch(() => {})
      .finally(() => setHistoryLoaded(true));
  }, []);

  useEffect(() => {
    if (messages.length > 0 || sending) {
      endRef.current?.scrollIntoView({ behavior: "smooth", block: "end" });
    }
  }, [messages, sending]);

  const toggleVoice = () => {
    if (typeof window === "undefined") return;
    const SR =
      (window as any).SpeechRecognition ||
      (window as any).webkitSpeechRecognition;
    if (!SR) return;

    if (listening && recognitionRef.current) {
      recognitionRef.current.stop();
      setListening(false);
      return;
    }

    const recognition = new SR();
    recognition.lang = "pt-BR";
    recognition.continuous = true;
    recognition.interimResults = true;
    const baseText = input ? input.trim() + " " : "";

    recognition.onresult = (event: any) => {
      let transcript = "";
      for (let i = 0; i < event.results.length; i++) {
        transcript += event.results[i][0].transcript;
      }
      setInput(baseText + transcript);
    };
    recognition.onerror = () => setListening(false);
    recognition.onend = () => setListening(false);

    recognitionRef.current = recognition;
    recognition.start();
    setListening(true);
  };

  const stopGeneration = () => {
    if (Date.now() < canStopAtRef.current) return;
    userAbortedRef.current = true;
    if (abortRef.current) {
      abortRef.current.abort();
      abortRef.current = null;
    }
    setSending(false);
  };

  const sendToOracle = async (textToSend: string, forceConfirm = false) => {
    const clean = textToSend.trim();
    if (!clean || sending) return;

    userAbortedRef.current = false;
    canStopAtRef.current = Date.now() + 700;

    if (listening && recognitionRef.current) {
      recognitionRef.current.stop();
      setListening(false);
    }

    const history = messages
      .slice(-8)
      .map((m) => ({ role: m.role, content: m.text }));
    const userMsgId = `u-${Date.now()}`;
    const assistantMsgId = `a-${Date.now() + 1}`;

    setMessages((prev) => [
      ...prev,
      { id: userMsgId, role: "user", text: clean },
      {
        id: assistantMsgId,
        role: "assistant",
        text: "",
        thinking: "Analisando sua mensagem e selecionando agentes",
        toolCalls: [],
      },
    ]);
    setInput("");
    setSending(true);

    const controller = new AbortController();
    abortRef.current = controller;

    const updateAssistant = (updater: (msg: ChatMessage) => ChatMessage) => {
      setMessages((prev) =>
        prev.map((m) => (m.id === assistantMsgId ? updater(m) : m))
      );
    };

    const payload = {
      message: clean,
      history,
      pending_filters: pendingFilters || (/(ver mais|proxima pagina|mais resultados|mais editais)/i.test(clean) ? lastExecutedFilters : null),
      confirmed: forceConfirm,
      mode,
      page: currentPage,
      active_results: activeResults.slice(0, 15),
    };

    try {
      const res = await api.biddingChatStream(payload, controller.signal);

      // Fallback automático para /api/bidding/chat caso /chat/stream não exista (404)
      if (res.status === 404 || !res.body) {
        const fb = await api.biddingChat(payload);
        if (!fb.ok) {
          const err = await fb.json().catch(() => ({}));
          throw new Error(
            err.detail || "Não foi possível comunicar com o Oráculo"
          );
        }
        const data = await fb.json();
        if (data.status === "awaiting_confirmation" && data.proposed_filters) {
          setPendingFilters(data.proposed_filters);
        } else if (data.status === "executed") {
          setPendingFilters(null);
          setLastExecutedFilters(data.filters_applied || null);
          if (data.search_result) {
            onSearchExecuted(data.search_result, data.filters_applied);
          }
        } else if (data.status === "cancelled") {
          setPendingFilters(null);
        }
        if (data.kanban_updated && onKanbanUpdated) {
          onKanbanUpdated();
        }
        if (data.dispute_prepared && onDisputePrepared) {
          onDisputePrepared(data.dispute_prepared);
        }
        if (data.navigate_tab && onNavigateTab) {
          onNavigateTab(data.navigate_tab);
        }
        updateAssistant((m) => ({
          ...m,
          thinking: "",
          text: data.reply || "Certo. Como posso ajudar?",
          toolCalls: data.tool_calls || [],
          motor: data.motor || "Oráculo",
        }));
        return;
      }

      if (!res.ok) {
        const err = await res.json().catch(() => ({}));
        throw new Error(
          err.detail || "Não foi possível comunicar com o Oráculo"
        );
      }

      const reader = res.body.getReader();
      const decoder = new TextDecoder("utf-8");
      let buffer = "";

      while (true) {
        const { done, value } = await reader.read();
        if (done) break;
        buffer += decoder.decode(value, { stream: true });

        const chunks = buffer.split("\n\n");
        buffer = chunks.pop() || "";

        for (const chunk of chunks) {
          const line = chunk.split("\n").find((l) => l.startsWith("data: "));
          if (!line) continue;

          let evt: any = null;
          try {
            evt = JSON.parse(line.slice(6));
          } catch {
            continue;
          }

          if (evt.type === "thinking") {
            updateAssistant((m) => ({ ...m, thinking: evt.text || "" }));
          } else if (evt.type === "tool_start" && evt.tool) {
            updateAssistant((m) => {
              const existing = m.toolCalls || [];
              const next = existing.some((t) => t.id === evt.tool.id)
                ? existing.map((t) => (t.id === evt.tool.id ? evt.tool : t))
                : [...existing, evt.tool];
              return { ...m, thinking: "", toolCalls: next };
            });
          } else if (evt.type === "tool_result" && evt.tool) {
            updateAssistant((m) => {
              const existing = m.toolCalls || [];
              const next = existing.some((t) => t.id === evt.tool.id)
                ? existing.map((t) => (t.id === evt.tool.id ? evt.tool : t))
                : [...existing, evt.tool];
              return { ...m, toolCalls: next };
            });
          } else if (evt.type === "question" && evt.proposed_filters) {
            setPendingFilters(evt.proposed_filters);
            updateAssistant((m) => ({
              ...m,
              proposedFilters: evt.proposed_filters,
            }));
          } else if (evt.type === "text_delta" && evt.delta) {
            updateAssistant((m) => ({
              ...m,
              thinking: "",
              text: (m.text || "") + evt.delta,
            }));
          } else if (evt.type === "search_result" && evt.search_result) {
            if (evt.page) setCurrentPage(evt.page);
            const items = Array.isArray(evt.search_result.items) ? evt.search_result.items : [];
            updateAssistant((m) => ({
              ...m,
              searchItems: items,
            }));
            onSearchExecuted(evt.search_result, evt.filters_applied);
          } else if (evt.type === "kanban_updated") {
            if (onKanbanUpdated) onKanbanUpdated();
          } else if (evt.type === "dispute_prepared" && evt.dispute) {
            if (onDisputePrepared) onDisputePrepared(evt.dispute);
          } else if (evt.type === "navigate" && evt.tab && onNavigateTab) {
            onNavigateTab(evt.tab);
          } else if (evt.type === "done" && evt.payload) {
            const p = evt.payload;
            if (p.status === "awaiting_confirmation" && p.proposed_filters) {
              setPendingFilters(p.proposed_filters);
            } else if (p.status === "executed") {
              setPendingFilters(null);
              setLastExecutedFilters(p.filters_applied || null);
            } else if (p.status === "cancelled") {
              setPendingFilters(null);
            }
            updateAssistant((m) => ({
              ...m,
              thinking: "",
              text: m.text || p.reply || "",
              motor: p.motor || m.motor,
            }));
          }
        }
      }
    } catch (err: any) {
      if (err?.name === "AbortError" && userAbortedRef.current) {
        updateAssistant((m) => ({
          ...m,
          thinking: "",
          text: m.text || "Execução interrompida pelo usuário.",
        }));
      } else if (err?.name === "AbortError") {
        // Fallback automático caso o stream SSE seja interrompido pela rede/mobile sem ação do usuário
        try {
          const fb = await api.biddingChat(payload);
          if (fb.ok) {
            const data = await fb.json();
            if (data.status === "awaiting_confirmation" && data.proposed_filters) {
              setPendingFilters(data.proposed_filters);
            } else if (data.status === "executed") {
              setPendingFilters(null);
              setLastExecutedFilters(data.filters_applied || null);
              if (data.search_result) {
                onSearchExecuted(data.search_result, data.filters_applied);
              }
            }
            updateAssistant((m) => ({
              ...m,
              thinking: "",
              text: data.reply || "Certo. Como posso ajudar?",
              toolCalls: data.tool_calls || [],
              motor: data.motor || "Oráculo",
            }));
            return;
          }
        } catch {}
        updateAssistant((m) => ({
          ...m,
          thinking: "",
          text:
            m.text ||
            "Conexão oscilou durante a resposta. Tente enviar novamente.",
        }));
      } else {
        updateAssistant((m) => ({
          ...m,
          thinking: "",
          text:
            err?.message ||
            "Erro de comunicação com o Oráculo. Verifique se o backend está ativo.",
        }));
      }
    } finally {
      abortRef.current = null;
      setSending(false);
    }
  };

  const handleConfirmClick = () => {
    if (!pendingFilters || sending) return;
    sendToOracle("Confirmar busca", true);
  };

  const handleCancelClick = () => {
    if (sending) return;
    setPendingFilters(null);
    setMessages((prev) => [
      ...prev,
      {
        id: `c-${Date.now()}`,
        role: "assistant",
        text: "Busca cancelada. Informe outro objeto, estado ou período quando quiser.",
      },
    ]);
  };

  const resetChat = async () => {
    if (sending) return;
    setMessages([]);
    setPendingFilters(null);
    setCurrentPage(1);
    setInput("");
    onClearResults?.();
    try {
      await api.biddingChatClear();
    } catch {}
  };

  return (
    <section
      aria-label="Oráculo"
      className="w-full flex-1 flex flex-col min-h-[calc(100vh-5rem)] lg:min-h-[calc(100vh-3rem)]"
    >
      {/* Cabeçalho fixo (sticky) sempre visível no topo da conversa */}
      <div className="sticky top-14 lg:top-0 z-30 bg-canvas/95 backdrop-blur-md pt-1 pb-3 mb-2 border-b border-hairline flex items-center justify-between gap-4 shrink-0">
        <div className="flex items-center gap-2.5 min-w-0">
          <span
            className={`w-2 h-2 rounded-full shrink-0 ${
              sending ? "bg-brand" : "bg-[var(--status-success)]"
            }`}
          />
          <h2 className="text-sm font-medium text-ink truncate">Oráculo</h2>
          <span className="hidden sm:inline text-xs text-ink-muted">
            Argos · Laura · Dr. Li
          </span>
        </div>

        <div className="flex items-center gap-2 shrink-0">
          {onOpenFilters && (
            <button
              type="button"
              onClick={onOpenFilters}
              className="h-8 px-2.5 rounded-lg text-xs font-medium text-ink-secondary hover:text-ink hover:bg-surface border border-hairline inline-flex items-center gap-1.5 cursor-pointer transition-colors"
            >
              <SlidersHorizontal size={15} strokeWidth={1.5} />
              <span className="hidden sm:inline">Filtros manuais</span>
            </button>
          )}
          {(messages.length > 0 || hasResults) && (
            <button
              type="button"
              onClick={resetChat}
              className="h-8 px-2.5 rounded-lg text-xs font-medium text-ink-secondary hover:text-ink hover:bg-surface border border-hairline inline-flex items-center gap-1.5 cursor-pointer transition-colors"
            >
              <RotateCcw size={15} strokeWidth={1.5} />
              <span className="hidden sm:inline">Nova conversa</span>
            </button>
          )}
        </div>
      </div>

      {/* Área fluida de conversa + resultados (ocupa todo o viewport disponível) */}
      <div className="flex-1 flex flex-col justify-between">
        <div className="flex-1 pb-6 space-y-6 flex flex-col">
          {topSlot}

          {!historyLoaded ? (
            <div className="py-16 flex items-center justify-center gap-2.5">
              <SpiralLoader size={16} />
              <TextShimmer>Restaurando histórico do Oráculo</TextShimmer>
            </div>
          ) : messages.length === 0 && !sending && !hasResults ? (
            <div className="flex-1 flex items-center justify-center py-6">
              <OracleOrb3D />
            </div>
          ) : (
            <div className="max-w-4xl mx-auto w-full space-y-5 pt-2">
              {messages.map((m) => (
                <div key={m.id} className="space-y-2">
                  {m.role === "user" ? (
                    <div className="flex justify-end">
                      <div className="max-w-[85%] rounded-2xl bg-surface border border-hairline px-4 py-2.5 text-[14px] leading-relaxed text-ink whitespace-pre-wrap">
                        {m.text}
                      </div>
                    </div>
                  ) : (
                    <div className="space-y-2.5">
                      {m.thinking && (
                        <div className="flex items-center gap-2 py-1">
                          <SpiralLoader size={14} />
                          <TextShimmer>{m.thinking}</TextShimmer>
                        </div>
                      )}

                      {m.toolCalls && m.toolCalls.length > 0 && (
                        <div className="space-y-1.5">
                          {m.toolCalls.map((tc) => (
                            <ToolCallRow key={tc.id} tool={tc} />
                          ))}
                        </div>
                      )}

                      {m.text && (
                        <div className="pl-0.5">
                          <AgentMarkdown text={m.text} />
                        </div>
                      )}

                      {m.searchItems && m.searchItems.length > 0 && (
                        <div className="rounded-2xl border border-hairline bg-elevated/90 p-3.5 space-y-3">
                          <div className="flex flex-wrap items-center justify-between gap-2 pb-2 border-b border-hairline">
                            <span className="text-xs font-bold text-ink">
                              Oportunidades encontradas ({m.searchItems.length})
                            </span>
                            <button
                              type="button"
                              disabled={savingBatchMsgId === m.id}
                              onClick={() => handleSaveAllToSheet(m.id, m.searchItems || [])}
                              className="h-8 px-3 rounded-lg bg-brand hover:bg-brand-hover text-white text-[11px] font-semibold inline-flex items-center gap-1.5 cursor-pointer disabled:opacity-60"
                            >
                              <FileSpreadsheet size={13} />
                              <span>
                                {savingBatchMsgId === m.id
                                  ? "Enviando..."
                                  : "Enviar todas para Planilha"}
                              </span>
                            </button>
                          </div>

                          <div className="space-y-2">
                            {m.searchItems.slice(0, 15).map((it: any, idx: number) => {
                              const k = String(it?.pncp_id || it?.id || it?.objeto || idx);
                              const isSaved = Boolean(savedCardIds[k]);
                              const valNum = Number(it?.valor_estimado || 0);
                              return (
                                <div
                                  key={k}
                                  className="rounded-xl border border-hairline bg-surface p-3 flex flex-col sm:flex-row sm:items-center justify-between gap-3"
                                >
                                  <div className="min-w-0 space-y-1">
                                    <div className="flex flex-wrap items-center gap-1.5">
                                      <span className="px-2 py-0.5 rounded-full bg-amber-500/15 border border-amber-500/35 text-amber-300 text-[10px] font-bold">
                                        {it?.source_portal || "PNCP Oficial"}
                                      </span>
                                      {it?.uf && (
                                        <span className="px-1.5 py-0.5 rounded bg-elevated border border-hairline text-[10px] font-semibold text-ink-secondary">
                                          {it.uf}
                                        </span>
                                      )}
                                      {valNum > 0 && (
                                        <span className="text-[11px] font-mono font-semibold text-emerald-400">
                                          {valNum.toLocaleString("pt-BR", {
                                            style: "currency",
                                            currency: "BRL",
                                          })}
                                        </span>
                                      )}
                                      {it?.session_date && (
                                        <span className="text-[10px] text-ink-muted">
                                          Sessão: {it.session_date}
                                        </span>
                                      )}
                                    </div>
                                    <p className="text-xs font-semibold text-ink leading-snug line-clamp-2">
                                      {it?.objeto || "Objeto não informado"}
                                    </p>
                                    <p className="text-[11px] text-ink-muted truncate">
                                      {it?.orgao || "Órgão Público"}
                                    </p>
                                  </div>

                                  <div className="flex items-center gap-1.5 shrink-0">
                                    <button
                                      type="button"
                                      onClick={() => handleSaveOneToSheet(it)}
                                      disabled={isSaved}
                                      className={`h-8 px-3 rounded-lg text-[11px] font-semibold inline-flex items-center gap-1.5 cursor-pointer transition-colors ${
                                        isSaved
                                          ? "bg-emerald-500/15 border border-emerald-500/35 text-emerald-300"
                                          : "bg-brand/15 hover:bg-brand/25 border border-brand/35 text-brand-ink"
                                      }`}
                                    >
                                      {isSaved ? <Check size={12} /> : <FileSpreadsheet size={12} />}
                                      <span>{isSaved ? "Na Planilha" : "Criar Planilha"}</span>
                                    </button>
                                    {it?.portal_url && (
                                      <a
                                        href={it.portal_url}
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
                        </div>
                      )}

                      {m.motor && !m.thinking && (
                        <p className="text-[11px] font-mono text-ink-muted">
                          {m.motor}
                        </p>
                      )}
                    </div>
                  )}
                </div>
              ))}
              <div ref={endRef} />
            </div>
          )}

          {resultsSlot && <div className="pt-2">{resultsSlot}</div>}
        </div>

        {/* Composer sempre ancorado na base da tela (padrão Antigravity / ChatGPT / Claude) */}
        <div className="sticky bottom-0 z-30 pt-2 pb-1 bg-canvas/95 backdrop-blur-md">
          <div className="max-w-4xl mx-auto w-full rounded-2xl bg-elevated border border-hairline-strong shadow-sm overflow-visible">
            {pendingFilters && (
              <div className="rounded-t-2xl overflow-hidden">
                <FilterApprovalBar
                  filters={pendingFilters}
                  disabled={sending}
                  onConfirm={handleConfirmClick}
                  onCancel={handleCancelClick}
                />
              </div>
            )}

            <div className="p-3 space-y-2.5">
              <form
                onSubmit={(e) => {
                  e.preventDefault();
                  sendToOracle(input, false);
                }}
                className="flex items-end gap-2"
              >
                {voiceSupported && (
                  <button
                    type="button"
                    onClick={toggleVoice}
                    title={
                      listening
                        ? "Parar ditado por voz"
                        : "Ditar comando por voz"
                    }
                    aria-label={
                      listening
                        ? "Parar ditado por voz"
                        : "Ditar comando por voz"
                    }
                    className={`w-10 h-10 rounded-xl border inline-flex items-center justify-center shrink-0 transition-colors cursor-pointer ${
                      listening
                        ? "bg-[var(--status-danger-bg)] text-[var(--status-danger)] border-[var(--status-danger)]"
                        : "bg-surface hover:bg-canvas text-ink-secondary hover:text-ink border-hairline"
                    }`}
                  >
                    {listening ? (
                      <MicOff size={16} strokeWidth={1.5} />
                    ) : (
                      <Mic size={16} strokeWidth={1.5} />
                    )}
                  </button>
                )}

                <textarea
                  ref={textareaRef}
                  rows={1}
                  value={input}
                  onChange={(e) => setInput(e.target.value)}
                  onKeyDown={(e) => {
                    if (e.key === "Enter" && !e.shiftKey && !e.nativeEvent.isComposing) {
                      e.preventDefault();
                      sendToOracle(input, false);
                    }
                  }}
                  disabled={sending}
                  placeholder={
                    listening
                      ? "Ouvindo comando de voz"
                      : "Converse com o Oráculo, consulte o Cofre ou peça uma busca"
                  }
                  className="flex-1 min-h-[40px] max-h-48 py-2.5 px-3 bg-transparent text-sm leading-relaxed text-ink placeholder:text-ink-muted focus:outline-none resize-none overflow-y-auto disabled:opacity-60"
                />

                {sending ? (
                  <button
                    key="stop-btn"
                    type="button"
                    onClick={stopGeneration}
                    title="Interromper resposta"
                    aria-label="Interromper resposta"
                    className="h-9 px-3 rounded-xl bg-surface hover:bg-canvas border border-hairline-strong text-ink text-xs font-medium inline-flex items-center gap-1.5 cursor-pointer shrink-0"
                  >
                    <Square size={14} strokeWidth={1.5} />
                    <span className="hidden sm:inline">Parar</span>
                  </button>
                ) : (
                  <button
                    key="send-btn"
                    type="submit"
                    disabled={!input.trim()}
                    title="Enviar mensagem"
                    aria-label="Enviar mensagem"
                    className={`h-9 w-9 sm:w-auto sm:px-3.5 rounded-xl text-xs font-semibold inline-flex items-center justify-center gap-1.5 shrink-0 transition-all ${
                      input.trim()
                        ? "bg-[#181715] hover:bg-[#2c2a27] text-white dark:bg-white dark:hover:bg-zinc-100 dark:text-[#181715] shadow-md cursor-pointer"
                        : "bg-zinc-200 text-zinc-500 dark:bg-zinc-800 dark:text-zinc-400 border border-hairline cursor-not-allowed"
                    }`}
                  >
                    <ArrowUp size={16} strokeWidth={1.5} />
                    <span className="hidden sm:inline">Enviar</span>
                  </button>
                )}
              </form>

              <div className="flex flex-wrap items-center justify-between gap-2 pt-1 border-t border-hairline">
                <div ref={modeMenuRef} className="relative">
                  <button
                    type="button"
                    aria-expanded={modeMenuOpen}
                    aria-haspopup="menu"
                    onClick={() => setModeMenuOpen((v) => !v)}
                    className="h-7 px-2.5 rounded-lg bg-surface hover:bg-canvas border border-hairline text-xs font-medium text-ink inline-flex items-center gap-1.5 transition-colors cursor-pointer"
                  >
                    <span>{activeModeOption.label}</span>
                    <ChevronDown
                      size={13}
                      strokeWidth={1.75}
                      className={`text-ink-muted transition-transform ${
                        modeMenuOpen ? "rotate-180" : ""
                      }`}
                    />
                  </button>

                  {modeMenuOpen && (
                    <div
                      role="menu"
                      className="absolute bottom-full left-0 mb-2 w-48 rounded-xl bg-elevated border border-hairline-strong shadow-lg py-1 z-50"
                    >
                      {MODE_OPTIONS.map((opt) => (
                        <button
                          key={opt.id}
                          type="button"
                          role="menuitem"
                          onClick={() => {
                            setMode(opt.id);
                            setModeMenuOpen(false);
                          }}
                          className={`w-full px-3 py-2 text-left text-xs font-medium flex items-center justify-between transition-colors cursor-pointer ${
                            mode === opt.id
                              ? "text-ink bg-surface"
                              : "text-ink-secondary hover:text-ink hover:bg-surface"
                          }`}
                        >
                          <span>{opt.label}</span>
                          {mode === opt.id && (
                            <Check size={13} strokeWidth={2} className="text-brand" />
                          )}
                        </button>
                      ))}
                    </div>
                  )}
                </div>
                <span className="hidden sm:inline text-[11px] text-ink-muted">
                  Nenhuma busca é executada sem sua confirmação
                </span>
              </div>
            </div>
          </div>
        </div>
      </div>
    </section>
  );
}
