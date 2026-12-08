"use client";

import React from "react";
import { Check, X } from "lucide-react";

const MODALITY_LABELS: Record<string, string> = {
  "": "Todas as modalidades",
  "6": "Pregão eletrônico",
  "8": "Dispensa",
  "4": "Concorrência",
  "9": "Inexigibilidade",
};

function formatDateBr(iso?: string) {
  if (!iso) return "";
  const [y, m, d] = String(iso).split("-");
  if (!y || !m || !d) return iso;
  return `${d}/${m}/${y}`;
}

interface FilterApprovalBarProps {
  filters: {
    keyword?: string;
    uf?: string;
    prefer_uf?: string;
    fallback_national?: boolean;
    city?: string;
    date_from?: string;
    date_to?: string;
    modality?: string;
    modalities?: string[];
    limit?: number;
    open_only?: boolean;
  };
  disabled?: boolean;
  onConfirm: () => void;
  onCancel: () => void;
}

export function FilterApprovalBar({
  filters,
  disabled = false,
  onConfirm,
  onCancel,
}: FilterApprovalBarProps) {
  const loc =
    filters.prefer_uf && filters.fallback_national
      ? `Prioridade ${filters.prefer_uf} · Brasil`
      : filters.uf === "BRASIL"
      ? "Todo o Brasil"
      : filters.city
      ? `${filters.city}/${filters.uf}`
      : filters.uf || "Brasil";

  const period =
    filters.date_from && filters.date_to
      ? `${formatDateBr(filters.date_from)} a ${formatDateBr(filters.date_to)}`
      : "Últimos 30 dias";

  const modCodes =
    filters.modalities && filters.modalities.length > 0
      ? filters.modalities
      : filters.modality
      ? [filters.modality]
      : [];
  const modality =
    modCodes.length > 0
      ? modCodes.map((c) => MODALITY_LABELS[String(c)] || c).join(" + ")
      : "Todas as modalidades";

  return (
    <div className="border-t border-hairline bg-surface/70 px-4 py-3 flex flex-col sm:flex-row sm:items-center sm:justify-between gap-3">
      <div className="min-w-0 text-xs text-ink-secondary leading-relaxed">
        <span className="font-medium text-ink">{filters.keyword || "Nicho geral"}</span>
        <span className="mx-2 text-ink-muted">·</span>
        <span>{loc}</span>
        <span className="mx-2 text-ink-muted">·</span>
        <span className="font-mono tabular-nums">{period}</span>
        <span className="mx-2 text-ink-muted">·</span>
        <span>{modality}</span>
        {filters.open_only && (
          <>
            <span className="mx-2 text-ink-muted">·</span>
            <span>Propostas abertas</span>
          </>
        )}
        {filters.limit && filters.limit !== 15 && (
          <>
            <span className="mx-2 text-ink-muted">·</span>
            <span>Até {filters.limit}</span>
          </>
        )}
      </div>

      <div className="flex items-center gap-2 shrink-0">
        <button
          type="button"
          onClick={onCancel}
          disabled={disabled}
          className="h-8 px-3 rounded-lg border border-hairline bg-elevated hover:bg-surface text-xs font-medium text-ink-secondary hover:text-ink inline-flex items-center gap-1.5 cursor-pointer disabled:opacity-50"
        >
          <X size={14} strokeWidth={1.5} />
          <span>Cancelar</span>
        </button>
        <button
          type="button"
          onClick={onConfirm}
          disabled={disabled}
          className="h-8 px-3 rounded-lg bg-brand hover:bg-brand-hover text-white text-xs font-medium inline-flex items-center gap-1.5 cursor-pointer disabled:opacity-50"
        >
          <Check size={14} strokeWidth={1.5} />
          <span>Confirmar busca no PNCP</span>
        </button>
      </div>
    </div>
  );
}
