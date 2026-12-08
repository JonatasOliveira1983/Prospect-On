"use client";

import React, { useState } from "react";
import {
  Check,
  ChevronRight,
  Compass,
  Database,
  Scale,
  ShieldCheck,
  Terminal,
} from "lucide-react";
import { SpiralLoader } from "./SpiralLoader";

export interface AgentToolCall {
  id: string;
  name: string;
  agent?: string;
  status: "running" | "completed" | "error";
  summary: string;
  output?: Record<string, any>;
}

function getToolIcon(name: string) {
  if (name.includes("pncp") || name.includes("search")) return Compass;
  if (name.includes("vault") || name.includes("laya")) return ShieldCheck;
  if (name.includes("viking") || name.includes("legal")) return Scale;
  if (name.includes("navigate")) return Terminal;
  return Database;
}

export function ToolCallRow({ tool }: { tool: AgentToolCall }) {
  const [open, setOpen] = useState(false);
  const Icon = getToolIcon(tool.name);
  const hasOutput = tool.output && Object.keys(tool.output).length > 0;

  return (
    <div className="rounded-lg border border-hairline bg-surface/60 text-xs">
      <button
        type="button"
        onClick={() => hasOutput && setOpen((v) => !v)}
        className={`w-full flex items-center justify-between gap-3 px-3 py-2 text-left ${
          hasOutput ? "cursor-pointer hover:bg-surface" : "cursor-default"
        }`}
      >
        <div className="flex items-center gap-2 min-w-0">
          {tool.status === "running" ? (
            <SpiralLoader size={14} />
          ) : (
            <Icon size={15} strokeWidth={1.5} className="text-ink-muted shrink-0" />
          )}
          <span className="font-medium text-ink shrink-0">
            {tool.agent || "Agente"}
          </span>
          <span className="text-ink-secondary truncate">{tool.summary}</span>
        </div>

        <div className="flex items-center gap-2 shrink-0">
          {tool.status === "completed" && (
            <Check size={14} strokeWidth={1.5} className="text-[var(--status-success)]" />
          )}
          {hasOutput && (
            <ChevronRight
              size={14}
              strokeWidth={1.5}
              className={`text-ink-muted transition-transform ${open ? "rotate-90" : ""}`}
            />
          )}
        </div>
      </button>

      {open && hasOutput && (
        <div className="px-3 py-2 border-t border-hairline font-mono text-[11px] text-ink-secondary space-y-1">
          {Object.entries(tool.output || {}).map(([k, v]) => (
            <div key={k} className="flex items-start justify-between gap-4">
              <span className="text-ink-muted">{k}</span>
              <span className="text-ink text-right break-all tabular-nums">
                {Array.isArray(v) ? v.join(", ") : String(v)}
              </span>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
