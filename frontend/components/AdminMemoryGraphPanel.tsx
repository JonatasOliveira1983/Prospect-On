"use client";

import React, { useMemo, useState } from "react";
import {
  Activity,
  Brain,
  Cpu,
  Database,
  Globe,
  Layers,
  RefreshCw,
  Search,
  Server,
  Sparkles,
  Zap,
} from "lucide-react";

export interface ArchNode {
  id: string;
  label: string;
  layer: "frontend" | "gateway" | "api" | "agents" | "database" | "external";
  path: string;
  summary: string;
  symbols: string[];
  files: number;
  lines: number;
}

export interface ArchEdge {
  from: string;
  to: string;
  type: string;
  label: string;
}

export interface ArchitectureMemoryPayload {
  graph: {
    generated_at: string;
    source: string;
    totals: {
      nodes: number;
      edges: number;
      api_routes: number;
      frontend_files: number;
      backend_files: number;
      rust_files: number;
      total_lines: number;
    };
    nodes: ArchNode[];
    edges: ArchEdge[];
    sample_routes?: Array<{ method: string; path: string }>;
  };
  operational_memory: {
    counts: {
      trial_memories: number;
      activity_logs: number;
      saved_opportunities: number;
      companies: number;
    };
    recent_memories: Array<{
      id: number;
      user_id: number;
      user_email: string;
      memory_type: string;
      title: string;
      summary: string;
      created_at: string;
    }>;
  };
  runtime: {
    turso_keep_alive_pool: boolean;
    turso_batch_pipeline: boolean;
    backend_ram_ttl_cache: boolean;
    rust_gateway_ready: boolean;
  };
}

const LAYER_META: Record<
  ArchNode["layer"],
  { label: string; color: string; bg: string; colX: number }
> = {
  frontend: { label: "Frontend Next.js", color: "#3B82F6", bg: "rgba(59,130,246,0.12)", colX: 95 },
  gateway: { label: "Rust Gateway", color: "#E04400", bg: "rgba(224,68,0,0.12)", colX: 265 },
  api: { label: "FastAPI Core", color: "#8B5CF6", bg: "rgba(139,92,246,0.12)", colX: 435 },
  agents: { label: "Agentes IA", color: "#F59E0B", bg: "rgba(245,158,11,0.12)", colX: 615 },
  database: { label: "Banco Turso", color: "#10B981", bg: "rgba(16,185,129,0.12)", colX: 795 },
  external: { label: "Portais & IA Ext.", color: "#64748B", bg: "rgba(100,116,139,0.14)", colX: 795 },
};

interface Props {
  data: ArchitectureMemoryPayload | null;
  loading: boolean;
  onRefresh: () => void;
}

export default function AdminMemoryGraphPanel({ data, loading, onRefresh }: Props) {
  const [layerFilter, setLayerFilter] = useState<string>("ALL");
  const [search, setSearch] = useState("");
  const [selectedId, setSelectedId] = useState<string>("be-api");

  const nodes = data?.graph?.nodes || [];
  const edges = data?.graph?.edges || [];

  // Posicionamento determinístico limpo em camadas com altura elástica conforme total de módulos auto-descobertos
  const { positionedNodes, svgHeight } = useMemo(() => {
    const byLayer: Record<string, ArchNode[]> = {};
    for (const n of nodes) {
      if (!byLayer[n.layer]) byLayer[n.layer] = [];
      byLayer[n.layer].push(n);
    }

    const rightNodes = [...(byLayer.database || []), ...(byLayer.external || [])];
    const maxColCount = Math.max(
      1,
      (byLayer.frontend || []).length,
      (byLayer.gateway || []).length,
      (byLayer.api || []).length,
      (byLayer.agents || []).length,
      rightNodes.length
    );
    const dynamicH = Math.max(420, maxColCount * 58 + 50);
    const usableH = dynamicH - 60;

    const pos: Record<string, { x: number; y: number; node: ArchNode }> = {};
    const layerOrder: ArchNode["layer"][] = ["frontend", "gateway", "api", "agents"];
    for (const layer of layerOrder) {
      const list = byLayer[layer] || [];
      const x = LAYER_META[layer].colX;
      const stepY = usableH / Math.max(1, list.length);
      list.forEach((node, idx) => {
        pos[node.id] = { x, y: 30 + stepY * idx + stepY / 2, node };
      });
    }

    const stepRight = usableH / Math.max(1, rightNodes.length);
    rightNodes.forEach((node, idx) => {
      pos[node.id] = { x: 805, y: 30 + stepRight * idx + stepRight / 2, node };
    });

    return { positionedNodes: pos, svgHeight: dynamicH };
  }, [nodes]);

  const filteredNodeIds = useMemo(() => {
    const q = search.trim().toLowerCase();
    return new Set(
      nodes
        .filter((n) => {
          if (layerFilter !== "ALL" && n.layer !== layerFilter) return false;
          if (!q) return true;
          return (
            n.label.toLowerCase().includes(q) ||
            n.path.toLowerCase().includes(q) ||
            n.summary.toLowerCase().includes(q) ||
            n.symbols.some((s) => s.toLowerCase().includes(q))
          );
        })
        .map((n) => n.id)
    );
  }, [nodes, layerFilter, search]);

  const selectedNode = useMemo(
    () => nodes.find((n) => n.id === selectedId) || nodes[0] || null,
    [nodes, selectedId]
  );

  const inboundEdges = useMemo(
    () => (selectedNode ? edges.filter((e) => e.to === selectedNode.id) : []),
    [edges, selectedNode]
  );
  const outboundEdges = useMemo(
    () => (selectedNode ? edges.filter((e) => e.from === selectedNode.id) : []),
    [edges, selectedNode]
  );

  if (loading && !data) {
    return (
      <div className="rounded-2xl border border-hairline bg-elevated p-10 text-center text-sm text-ink-muted">
        Carregando grafo do Codebase Memory e memórias operacionais...
      </div>
    );
  }

  if (!data) {
    return (
      <div className="rounded-2xl border border-hairline bg-elevated p-8 text-center space-y-3">
        <p className="text-sm text-ink-muted">
          Não foi possível carregar os dados de Memória & Arquitetura.
        </p>
        <button
          type="button"
          onClick={onRefresh}
          className="px-4 py-2 rounded-xl bg-brand text-white text-xs font-semibold"
        >
          Tentar novamente
        </button>
      </div>
    );
  }

  const { totals } = data.graph;
  const { counts, recent_memories } = data.operational_memory;
  const { runtime } = data;

  return (
    <div className="space-y-5">
      {/* 1. Cabeçalho + Badges de Performance & Runtime */}
      <div className="rounded-2xl border border-hairline bg-elevated p-5 flex flex-col lg:flex-row lg:items-center justify-between gap-4">
        <div>
          <div className="inline-flex items-center gap-1.5 text-xs font-semibold text-brand-ink">
            <Brain size={14} />
            Codebase Memory Graph + Memória Operacional Viva
          </div>
          <h2 className="text-base font-semibold text-ink mt-0.5">
            Mapa Estrutural e Memória do Prospect-On
          </h2>
          <p className="text-xs text-ink-muted mt-0.5">
            Visualize todos os módulos, rotas FastAPI, agentes IA, gateway Rust e memórias reais gravadas no Turso.
          </p>
        </div>

        <div className="flex items-center gap-2 flex-wrap">
          <span className="inline-flex items-center gap-1 px-2.5 py-1 rounded-full text-[11px] font-semibold bg-emerald-500/12 text-emerald-600 dark:text-emerald-400">
            <Zap size={11} />
            Turso Keep-Alive {runtime.turso_keep_alive_pool ? "ON" : "OFF"}
          </span>
          <span className="inline-flex items-center gap-1 px-2.5 py-1 rounded-full text-[11px] font-semibold bg-emerald-500/12 text-emerald-600 dark:text-emerald-400">
            <Layers size={11} />
            Batch Pipeline {runtime.turso_batch_pipeline ? "ON" : "OFF"}
          </span>
          <span className="inline-flex items-center gap-1 px-2.5 py-1 rounded-full text-[11px] font-semibold bg-brand/12 text-brand-ink">
            <Cpu size={11} />
            Rust Gateway {runtime.rust_gateway_ready ? "Pronto (Docker)" : "Ausente"}
          </span>
          <button
            type="button"
            onClick={onRefresh}
            disabled={loading}
            className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-xl border border-hairline bg-surface hover:border-brand/40 text-xs font-medium text-ink transition-colors"
          >
            <RefreshCw size={13} className={loading ? "animate-spin" : ""} />
            Atualizar
          </button>
        </div>
      </div>

      {/* 2. Métricas estruturais do Codebase Memory */}
      <div className="grid grid-cols-2 md:grid-cols-3 xl:grid-cols-6 gap-3">
        <div className="rounded-xl border border-hairline bg-elevated p-3.5">
          <p className="text-[11px] text-ink-muted">Módulos / Nós</p>
          <p className="text-2xl font-bold text-ink tabular-nums mt-1">{totals.nodes}</p>
        </div>
        <div className="rounded-xl border border-hairline bg-elevated p-3.5">
          <p className="text-[11px] text-ink-muted">Conexões (Arestas)</p>
          <p className="text-2xl font-bold text-ink tabular-nums mt-1">{totals.edges}</p>
        </div>
        <div className="rounded-xl border border-hairline bg-elevated p-3.5">
          <p className="text-[11px] text-ink-muted">Rotas FastAPI</p>
          <p className="text-2xl font-bold text-brand-ink tabular-nums mt-1">{totals.api_routes}</p>
        </div>
        <div className="rounded-xl border border-hairline bg-elevated p-3.5">
          <p className="text-[11px] text-ink-muted">Arquivos Frontend</p>
          <p className="text-2xl font-bold text-ink tabular-nums mt-1">{totals.frontend_files}</p>
        </div>
        <div className="rounded-xl border border-hairline bg-elevated p-3.5">
          <p className="text-[11px] text-ink-muted">Backend Py + Rust</p>
          <p className="text-2xl font-bold text-ink tabular-nums mt-1">
            {totals.backend_files} + {totals.rust_files}
          </p>
        </div>
        <div className="rounded-xl border border-hairline bg-elevated p-3.5">
          <p className="text-[11px] text-ink-muted">Linhas Indexadas</p>
          <p className="text-2xl font-bold text-ink tabular-nums mt-1">
            {totals.total_lines.toLocaleString("pt-BR")}
          </p>
        </div>
      </div>

      {/* 3. Grafo Interativo + Inspetor Lateral */}
      <div className="grid grid-cols-1 xl:grid-cols-12 gap-4 items-stretch">
        {/* Grafo SVG (8 cols) */}
        <div className="xl:col-span-8 rounded-2xl border border-hairline bg-elevated p-4 flex flex-col gap-3">
          <div className="flex flex-wrap items-center justify-between gap-2">
            <div className="flex items-center gap-1 flex-wrap">
              {[
                { id: "ALL", label: "Todas camadas" },
                { id: "frontend", label: "Frontend" },
                { id: "gateway", label: "Rust" },
                { id: "api", label: "FastAPI" },
                { id: "agents", label: "Agentes IA" },
                { id: "database", label: "Turso" },
                { id: "external", label: "Externos" },
              ].map((f) => (
                <button
                  key={f.id}
                  type="button"
                  onClick={() => setLayerFilter(f.id)}
                  className={`px-2.5 py-1 rounded-lg text-[11px] font-medium transition-colors ${
                    layerFilter === f.id
                      ? "bg-brand text-white"
                      : "bg-surface border border-hairline text-ink-secondary hover:text-ink"
                  }`}
                >
                  {f.label}
                </button>
              ))}
            </div>

            <div className="relative">
              <Search
                size={13}
                className="absolute left-2.5 top-1/2 -translate-y-1/2 text-ink-muted"
              />
              <input
                type="text"
                value={search}
                onChange={(e) => setSearch(e.target.value)}
                placeholder="Buscar função, módulo..."
                className="h-8 pl-8 pr-3 rounded-lg border border-hairline bg-surface text-xs text-ink placeholder:text-ink-muted focus:outline-none focus:border-brand w-48"
              />
            </div>
          </div>

          <div className="w-full overflow-x-auto rounded-xl border border-hairline bg-surface/60 p-2">
            <svg
              viewBox={`0 0 920 ${svgHeight}`}
              className="w-full min-w-[680px] h-auto select-none"
              role="img"
              aria-label="Grafo arquitetural auto-descoberto do Prospect-On"
            >
              <defs>
                <marker
                  id="po-arrow"
                  viewBox="0 0 10 10"
                  refX="8"
                  refY="5"
                  markerWidth="6"
                  markerHeight="6"
                  orient="auto-start-reverse"
                >
                  <path d="M 0 1 L 10 5 L 0 9 z" fill="#94A3B8" />
                </marker>
                <marker
                  id="po-arrow-active"
                  viewBox="0 0 10 10"
                  refX="8"
                  refY="5"
                  markerWidth="6"
                  markerHeight="6"
                  orient="auto-start-reverse"
                >
                  <path d="M 0 1 L 10 5 L 0 9 z" fill="#E04400" />
                </marker>
              </defs>

              {/* Arestas */}
              {edges.map((edge, idx) => {
                const a = positionedNodes[edge.from];
                const b = positionedNodes[edge.to];
                if (!a || !b) return null;
                const isRelated =
                  selectedNode &&
                  (edge.from === selectedNode.id || edge.to === selectedNode.id);
                const dimmed =
                  !filteredNodeIds.has(edge.from) && !filteredNodeIds.has(edge.to);
                const x1 = a.x + 68;
                const y1 = a.y;
                const x2 = b.x - 68;
                const y2 = b.y;
                const midX = (x1 + x2) / 2;
                return (
                  <path
                    key={`${edge.from}-${edge.to}-${idx}`}
                    d={`M ${x1} ${y1} C ${midX} ${y1}, ${midX} ${y2}, ${x2} ${y2}`}
                    fill="none"
                    stroke={isRelated ? "#E04400" : "#94A3B8"}
                    strokeWidth={isRelated ? 2.2 : 1.2}
                    strokeOpacity={dimmed ? 0.15 : isRelated ? 0.95 : 0.45}
                    markerEnd={isRelated ? "url(#po-arrow-active)" : "url(#po-arrow)"}
                  />
                );
              })}

              {/* Nós */}
              {Object.values(positionedNodes).map(({ x, y, node }) => {
                const meta = LAYER_META[node.layer];
                const isSelected = selectedNode?.id === node.id;
                const matches = filteredNodeIds.has(node.id);
                return (
                  <g
                    key={node.id}
                    transform={`translate(${x - 68}, ${y - 24})`}
                    onClick={() => setSelectedId(node.id)}
                    className="cursor-pointer"
                    opacity={matches ? 1 : 0.25}
                  >
                    <rect
                      width="136"
                      height="48"
                      rx="10"
                      fill="var(--bg-elevated, #ffffff)"
                      stroke={isSelected ? "#E04400" : meta.color}
                      strokeWidth={isSelected ? 2.4 : 1.3}
                    />
                    <rect
                      x="0"
                      y="0"
                      width="5"
                      height="48"
                      rx="2.5"
                      fill={meta.color}
                    />
                    <text
                      x="13"
                      y="19"
                      fontSize="9.5"
                      fontWeight="700"
                      fill="var(--text-primary, #0f172a)"
                    >
                      {node.label.length > 20 ? node.label.slice(0, 19) + "…" : node.label}
                    </text>
                    <text
                      x="13"
                      y="34"
                      fontSize="8.5"
                      fill="var(--text-muted, #64748b)"
                    >
                      {meta.label}
                    </text>
                  </g>
                );
              })}
            </svg>
          </div>
        </div>

        {/* Inspetor do Nó Selecionado (4 cols) */}
        <div className="xl:col-span-4 rounded-2xl border border-hairline bg-elevated p-5 flex flex-col justify-between gap-4">
          {selectedNode ? (
            <>
              <div className="space-y-3">
                <div className="flex items-center justify-between gap-2">
                  <span
                    className="px-2.5 py-0.5 rounded-full text-[10px] font-semibold"
                    style={{
                      backgroundColor: LAYER_META[selectedNode.layer].bg,
                      color: LAYER_META[selectedNode.layer].color,
                    }}
                  >
                    {LAYER_META[selectedNode.layer].label}
                  </span>
                  {selectedNode.lines > 0 && (
                    <span className="text-[11px] font-mono text-ink-muted">
                      {selectedNode.lines.toLocaleString("pt-BR")} linhas
                    </span>
                  )}
                </div>

                <div>
                  <h3 className="text-sm font-bold text-ink">{selectedNode.label}</h3>
                  <p className="text-[11px] font-mono text-ink-muted break-all mt-0.5">
                    {selectedNode.path}
                  </p>
                </div>

                <p className="text-xs text-ink-secondary leading-relaxed">
                  {selectedNode.summary}
                </p>

                <div>
                  <p className="text-[10px] font-semibold uppercase tracking-wider text-ink-muted mb-1.5">
                    Símbolos / Funções-Chave
                  </p>
                  <div className="flex flex-wrap gap-1.5">
                    {selectedNode.symbols.map((sym) => (
                      <span
                        key={sym}
                        className="px-2 py-0.5 rounded-md bg-surface border border-hairline text-[11px] font-mono text-ink"
                      >
                        {sym}
                      </span>
                    ))}
                  </div>
                </div>
              </div>

              <div className="space-y-2.5 pt-3 border-t border-hairline text-xs">
                <div>
                  <p className="text-[10px] font-semibold uppercase tracking-wider text-ink-muted mb-1">
                    Quem chama ({inboundEdges.length})
                  </p>
                  {inboundEdges.length === 0 ? (
                    <p className="text-[11px] text-ink-muted">Ponto de entrada (UI / Cliente)</p>
                  ) : (
                    <div className="space-y-1">
                      {inboundEdges.map((e, i) => (
                        <button
                          key={i}
                          type="button"
                          onClick={() => setSelectedId(e.from)}
                          className="w-full text-left px-2.5 py-1.5 rounded-lg bg-surface hover:border-brand/40 border border-hairline flex items-center justify-between text-[11px]"
                        >
                          <span className="font-medium text-ink">
                            {positionedNodes[e.from]?.node.label || e.from}
                          </span>
                          <span className="text-ink-muted font-mono text-[10px]">{e.label}</span>
                        </button>
                      ))}
                    </div>
                  )}
                </div>

                <div>
                  <p className="text-[10px] font-semibold uppercase tracking-wider text-ink-muted mb-1">
                    O que chama ({outboundEdges.length})
                  </p>
                  {outboundEdges.length === 0 ? (
                    <p className="text-[11px] text-ink-muted">Camada terminal (Banco / API Ext.)</p>
                  ) : (
                    <div className="space-y-1">
                      {outboundEdges.map((e, i) => (
                        <button
                          key={i}
                          type="button"
                          onClick={() => setSelectedId(e.to)}
                          className="w-full text-left px-2.5 py-1.5 rounded-lg bg-surface hover:border-brand/40 border border-hairline flex items-center justify-between text-[11px]"
                        >
                          <span className="font-medium text-ink">
                            {positionedNodes[e.to]?.node.label || e.to}
                          </span>
                          <span className="text-ink-muted font-mono text-[10px]">{e.label}</span>
                        </button>
                      ))}
                    </div>
                  )}
                </div>
              </div>
            </>
          ) : null}
        </div>
      </div>

      {/* 4. Memória Operacional Viva (Turso) */}
      <div className="rounded-2xl border border-hairline bg-elevated p-5 space-y-4">
        <div className="flex flex-wrap items-center justify-between gap-3">
          <div className="flex items-center gap-2">
            <Database size={16} className="text-brand-ink" />
            <div>
              <h3 className="text-sm font-semibold text-ink">
                Memória Operacional Viva (Turso Cloud)
              </h3>
              <p className="text-[11px] text-ink-muted">
                Registros reais de memórias do Trial, oportunidades e decisões dos agentes.
              </p>
            </div>
          </div>

          <div className="flex items-center gap-2 text-xs">
            <span className="px-2.5 py-1 rounded-lg bg-surface border border-hairline tabular-nums">
              Memórias: <strong>{counts.trial_memories}</strong>
            </span>
            <span className="px-2.5 py-1 rounded-lg bg-surface border border-hairline tabular-nums">
              Logs: <strong>{counts.activity_logs}</strong>
            </span>
            <span className="px-2.5 py-1 rounded-lg bg-surface border border-hairline tabular-nums">
              Editais Salvos: <strong>{counts.saved_opportunities}</strong>
            </span>
            <span className="px-2.5 py-1 rounded-lg bg-surface border border-hairline tabular-nums">
              Empresas: <strong>{counts.companies}</strong>
            </span>
          </div>
        </div>

        {recent_memories.length === 0 ? (
          <p className="text-xs text-ink-muted py-4 text-center">
            Nenhuma memória operacional registrada recentemente.
          </p>
        ) : (
          <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-2.5">
            {recent_memories.slice(0, 9).map((m) => (
              <div
                key={m.id}
                className="rounded-xl border border-hairline bg-surface p-3 space-y-1"
              >
                <div className="flex items-center justify-between gap-2 text-[10px]">
                  <span className="px-1.5 py-0.5 rounded bg-brand/12 text-brand-ink font-semibold">
                    {m.memory_type}
                  </span>
                  <span className="font-mono text-ink-muted">
                    {(m.created_at || "").slice(0, 16).replace("T", " ")}
                  </span>
                </div>
                <p className="text-xs font-semibold text-ink line-clamp-1">{m.title}</p>
                {m.summary && (
                  <p className="text-[11px] text-ink-secondary line-clamp-2">{m.summary}</p>
                )}
                {m.user_email && (
                  <p className="text-[10px] text-ink-muted truncate">{m.user_email}</p>
                )}
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
