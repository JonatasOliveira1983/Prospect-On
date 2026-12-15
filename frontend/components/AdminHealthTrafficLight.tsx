"use client";

import React, { useEffect, useState } from "react";
import {
  AlertTriangle,
  CheckCircle2,
  ChevronDown,
  ChevronUp,
  RefreshCw,
  ShieldAlert,
  ShieldCheck,
} from "lucide-react";
import { api } from "../lib/api";
import { swrGet, swrSet } from "../lib/swrCache";

interface HealthCheckItem {
  id: string;
  name: string;
  category: string;
  status: "ok" | "warn" | "error";
  latency_ms?: number | null;
  summary: string;
  detail: string;
  action_hint: string;
}

interface SystemHealthPayload {
  overall_status: "ok" | "warn" | "error";
  checked_at: string;
  counts: { ok: number; warn: number; error: number; total: number };
  checks: HealthCheckItem[];
}

export default function AdminHealthTrafficLight() {
  const [health, setHealth] = useState<SystemHealthPayload | null>(null);
  const [loading, setLoading] = useState(true);
  const [canaryLoading, setCanaryLoading] = useState(false);
  const [expanded, setExpanded] = useState(false);
  const [fetchError, setFetchError] = useState("");

  const runCanary = async () => {
    setCanaryLoading(true);
    setFetchError("");
    try {
      const res = await api.adminSearchCanary(true);
      if (!res.ok) throw new Error(`HTTP ${res.status}`);
      await runCheck(true);
      setExpanded(true);
    } catch (e: any) {
      setFetchError(e?.message || "Falha ao executar Canário de Busca.");
      setExpanded(true);
    } finally {
      setCanaryLoading(false);
    }
  };

  const runCheck = async (force: boolean = false) => {
    if (!force) {
      const cached = swrGet<SystemHealthPayload>("admin_system_health", 45_000);
      if (cached) {
        setHealth(cached);
        setLoading(false);
      }
    }
    setLoading(true);
    setFetchError("");
    try {
      const res = await api.adminSystemHealth(force);
      if (!res.ok) throw new Error(`HTTP ${res.status}`);
      const json: SystemHealthPayload = await res.json();
      setHealth(json);
      swrSet("admin_system_health", json);
      if (json.overall_status === "error") setExpanded(true);
    } catch (e: any) {
      setFetchError(e?.message || "Falha ao conectar no servidor de saúde.");
      setExpanded(true);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    runCheck(false);
  }, []);

  const overall = fetchError ? "error" : health?.overall_status || "ok";
  const isError = overall === "error";
  const isWarn = overall === "warn";

  return (
    <div
      className={`rounded-xl border overflow-hidden transition-colors ${
        isError
          ? "border-red-500/50 bg-red-500/[0.06]"
          : isWarn
          ? "border-amber-500/40 bg-amber-500/[0.05]"
          : "border-emerald-500/35 bg-elevated"
      }`}
    >
      {/* Barra compacta de status (bateu o olho, já sabe se está tudo 100%) */}
      <div className="px-4 py-3.5 flex flex-wrap items-center justify-between gap-3">
        <div className="flex items-center gap-3 min-w-0">
          {loading && !health ? (
            <span className="w-3 h-3 rounded-full bg-amber-400 animate-pulse shrink-0" />
          ) : isError ? (
            <ShieldAlert size={20} className="text-red-500 shrink-0" />
          ) : isWarn ? (
            <AlertTriangle size={20} className="text-amber-400 shrink-0" />
          ) : (
            <ShieldCheck size={20} className="text-emerald-500 shrink-0" />
          )}

          <div className="min-w-0">
            <div className="flex flex-wrap items-center gap-2">
              <span className="text-sm font-bold text-ink">
                {loading && !health
                  ? "Verificando saúde do sistema e segurança..."
                  : fetchError
                  ? "Alerta crítico: falha ao consultar o backend"
                  : isError
                  ? `Atenção: ${health?.counts.error} falha(s) detectada(s) no sistema`
                  : isWarn
                  ? `Sistema operacional · ${health?.counts.ok}/${health?.counts.total} OK (${health?.counts.warn} ponto de atenção)`
                  : `Sistema 100% Saudável & Seguro · ${health?.counts.ok}/${health?.counts.total} verificações OK`}
              </span>
              {health?.checked_at && (
                <span className="text-[11px] text-ink-muted font-mono">
                  {health.checked_at}
                </span>
              )}
            </div>

            {/* Pontinhos compactos de cada subsistema */}
            {health && (
              <div className="flex flex-wrap items-center gap-x-3.5 gap-y-1 mt-1 text-xs text-ink-secondary">
                {health.checks.map((c) => (
                  <button
                    key={c.id}
                    type="button"
                    onClick={() => setExpanded(true)}
                    className="inline-flex items-center gap-1.5 hover:text-ink transition-colors cursor-pointer"
                  >
                    <span
                      className={`w-2 h-2 rounded-full ${
                        c.status === "ok"
                          ? "bg-emerald-500"
                          : c.status === "warn"
                          ? "bg-amber-400"
                          : "bg-red-500 animate-pulse"
                      }`}
                    />
                    <span>{c.name.split(" (")[0]}</span>
                  </button>
                ))}
              </div>
            )}
          </div>
        </div>

        <div className="flex items-center gap-2 shrink-0">
          <button
            type="button"
            onClick={runCanary}
            disabled={canaryLoading || loading}
            className="h-8 px-3 rounded-lg border border-brand/40 bg-brand/10 hover:bg-brand/20 text-xs font-semibold text-brand inline-flex items-center gap-1.5 cursor-pointer disabled:opacity-60"
            title="Executa 3 buscas reais abertas no PNCP (publicidade, pintura SP e construção civil SP)"
          >
            <RefreshCw size={13} className={canaryLoading ? "animate-spin" : ""} />
            <span>{canaryLoading ? "Testando busca..." : "Rodar Canário"}</span>
          </button>

          <button
            type="button"
            onClick={() => runCheck(true)}
            disabled={loading}
            className="h-8 px-3 rounded-lg border border-hairline bg-surface hover:bg-elevated text-xs font-semibold text-ink inline-flex items-center gap-1.5 cursor-pointer disabled:opacity-60"
          >
            <RefreshCw size={13} className={loading ? "animate-spin" : ""} />
            <span>Reverificar</span>
          </button>

          <button
            type="button"
            onClick={() => setExpanded((v) => !v)}
            className={`h-8 px-3 rounded-lg text-xs font-semibold inline-flex items-center gap-1.5 cursor-pointer transition-colors ${
              isError
                ? "bg-red-600 hover:bg-red-700 text-white"
                : isWarn
                ? "bg-amber-500/20 hover:bg-amber-500/30 border border-amber-500/40 text-amber-300"
                : "border border-hairline bg-surface hover:bg-elevated text-ink-secondary"
            }`}
          >
            <span>
              {isError
                ? "Ver o que falhou"
                : isWarn
                ? "Ver atenção"
                : expanded
                ? "Ocultar detalhes"
                : "Detalhes"}
            </span>
            {expanded ? <ChevronUp size={13} /> : <ChevronDown size={13} />}
          </button>
        </div>
      </div>

      {/* Painel expansível com diagnóstico real e "Como corrigir" */}
      {expanded && (
        <div className="border-t border-hairline bg-canvas/50 divide-y divide-hairline">
          {fetchError && (
            <div className="px-4 py-3 text-xs text-red-400">
              <strong>Erro de comunicação:</strong> {fetchError} — verifique se o serviço no Render está online.
            </div>
          )}
          {(health?.checks || []).map((c) => (
            <div
              key={c.id}
              className="px-4 py-3 flex flex-col sm:flex-row sm:items-center justify-between gap-2 text-xs"
            >
              <div className="space-y-0.5 min-w-0">
                <div className="flex flex-wrap items-center gap-2">
                  {c.status === "ok" ? (
                    <CheckCircle2 size={14} className="text-emerald-500 shrink-0" />
                  ) : c.status === "warn" ? (
                    <AlertTriangle size={14} className="text-amber-400 shrink-0" />
                  ) : (
                    <ShieldAlert size={14} className="text-red-500 shrink-0" />
                  )}
                  <span className="font-semibold text-ink">{c.name}</span>
                  <span className="px-2 py-0.5 rounded bg-surface border border-hairline text-[10px] text-ink-muted">
                    {c.category}
                  </span>
                  {c.latency_ms != null && (
                    <span className="text-[11px] font-mono text-ink-muted">
                      {c.latency_ms}ms
                    </span>
                  )}
                </div>
                <p className="text-ink-secondary pl-5">{c.summary}</p>
                {c.detail && (
                  <p className="text-[11px] text-ink-muted pl-5">{c.detail}</p>
                )}
                {c.action_hint && (
                  <p className="text-amber-400 pl-5">
                    <strong>Como resolver:</strong> {c.action_hint}
                  </p>
                )}
              </div>

              <span
                className={`text-[11px] font-bold uppercase shrink-0 ${
                  c.status === "ok"
                    ? "text-emerald-500"
                    : c.status === "warn"
                    ? "text-amber-400"
                    : "text-red-500"
                }`}
              >
                {c.status === "ok" ? "OK" : c.status === "warn" ? "Atenção" : "Falha"}
              </span>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
