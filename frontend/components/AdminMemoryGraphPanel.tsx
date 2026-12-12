"use client";

import React, { useEffect, useMemo, useRef, useState } from "react";
import {
  Brain,
  Cpu,
  Database,
  ExternalLink,
  Layers,
  Maximize2,
  Minimize2,
  RefreshCw,
  RotateCcw,
  Search,
  Zap,
  ZoomIn,
  ZoomOut,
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
  { label: string; color: string; glow: string; bg: string }
> = {
  api: {
    label: "FastAPI Core",
    color: "#A855F7",
    glow: "rgba(168,85,247,0.65)",
    bg: "rgba(168,85,247,0.14)",
  },
  gateway: {
    label: "Rust Gateway",
    color: "#F97316",
    glow: "rgba(249,115,22,0.7)",
    bg: "rgba(249,115,22,0.14)",
  },
  agents: {
    label: "Agentes & Motores",
    color: "#F59E0B",
    glow: "rgba(245,158,11,0.55)",
    bg: "rgba(245,158,11,0.14)",
  },
  frontend: {
    label: "Frontend UI",
    color: "#38BDF8",
    glow: "rgba(56,189,248,0.6)",
    bg: "rgba(56,189,248,0.14)",
  },
  database: {
    label: "Turso Cloud",
    color: "#10B981",
    glow: "rgba(16,185,129,0.65)",
    bg: "rgba(16,185,129,0.14)",
  },
  external: {
    label: "Portais & IA Ext.",
    color: "#EC4899",
    glow: "rgba(236,72,153,0.55)",
    bg: "rgba(236,72,153,0.14)",
  },
};

// Estrelas sutis de fundo determinísticas para o ambiente Galáxia
const BG_STARS = Array.from({ length: 58 }, (_, i) => ({
  x: ((i * 173 + 37) % 940) + 10,
  y: ((i * 97 + 53) % 520) + 10,
  r: (i % 3) * 0.45 + 0.55,
  op: 0.14 + (i % 5) * 0.08,
}));

interface Props {
  data: ArchitectureMemoryPayload | null;
  loading: boolean;
  onRefresh: () => void;
}

export default function AdminMemoryGraphPanel({ data, loading, onRefresh }: Props) {
  const [layerFilter, setLayerFilter] = useState<string>("ALL");
  const [search, setSearch] = useState("");
  const [selectedId, setSelectedId] = useState<string>("be-api");
  const [hoveredId, setHoveredId] = useState<string | null>(null);
  const [fullscreen, setFullscreen] = useState(false);

  // Controles de câmera (Zoom & Pan)
  const [zoom, setZoom] = useState<number>(1);
  const [pan, setPan] = useState<{ x: number; y: number }>({ x: 0, y: 0 });
  const dragRef = useRef<{ active: boolean; sx: number; sy: number; px: number; py: number }>({
    active: false,
    sx: 0,
    sy: 0,
    px: 0,
    py: 0,
  });

  const nodes = data?.graph?.nodes || [];
  const edges = data?.graph?.edges || [];

  // Layout Galáxia Orbital: núcleo central + anéis concêntricos que escalam para 100+ nós sem esticar verticalmente
  const positionedNodes = useMemo(() => {
    const cx = 480;
    const cy = 270;
    const byLayer: Record<string, ArchNode[]> = {};
    for (const n of nodes) {
      if (!byLayer[n.layer]) byLayer[n.layer] = [];
      byLayer[n.layer].push(n);
    }

    const pos: Record<string, { x: number; y: number; r: number; node: ArchNode }> = {};

    // 1. Núcleo central: FastAPI Core + Rust Gateway
    const coreNodes = [...(byLayer.api || []), ...(byLayer.gateway || [])];
    coreNodes.forEach((node, idx) => {
      const offset = coreNodes.length === 1 ? 0 : idx === 0 ? -42 : 42;
      pos[node.id] = { x: cx + offset, y: cy, r: node.layer === "api" ? 18 : 14, node };
    });

    // 2. Anel orbital interno/médio: Agentes & Motores (distribuídos em 2 órbitas elípticas se > 12)
    const agents = byLayer.agents || [];
    const innerRingCount = Math.min(12, agents.length);
    agents.forEach((node, idx) => {
      const isInner = idx < innerRingCount;
      const ringIdx = isInner ? idx : idx - innerRingCount;
      const ringTotal = isInner ? innerRingCount : Math.max(1, agents.length - innerRingCount);
      const rx = isInner ? 168 : 255;
      const ry = isInner ? 115 : 178;
      const angle = (ringIdx / ringTotal) * Math.PI * 2 - Math.PI / 2 + (isInner ? 0 : 0.25);
      const radius = Math.min(11.5, Math.max(6.5, 6 + Math.log10(Math.max(10, node.lines)) * 1.4));
      pos[node.id] = {
        x: cx + Math.cos(angle) * rx,
        y: cy + Math.sin(angle) * ry,
        r: radius,
        node,
      };
    });

    // 3. Constelação Esquerda (arco externo): Frontend UI
    const fe = byLayer.frontend || [];
    fe.forEach((node, idx) => {
      const spread = fe.length > 1 ? (idx / (fe.length - 1) - 0.5) * 1.25 : 0;
      const angle = Math.PI + spread;
      pos[node.id] = {
        x: cx + Math.cos(angle) * 375,
        y: cy + Math.sin(angle) * 205,
        r: 12,
        node,
      };
    });

    // 4. Constelação Direita (arco externo): Turso Cloud + Portais Externos
    const right = [...(byLayer.database || []), ...(byLayer.external || [])];
    right.forEach((node, idx) => {
      const spread = right.length > 1 ? (idx / (right.length - 1) - 0.5) * 1.35 : 0;
      const angle = spread;
      pos[node.id] = {
        x: cx + Math.cos(angle) * 375,
        y: cy + Math.sin(angle) * 205,
        r: node.layer === "database" ? 13.5 : 11,
        node,
      };
    });

    return pos;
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

  const activeFocusId = hoveredId || selectedId;
  const selectedNode = useMemo(
    () => nodes.find((n) => n.id === selectedId) || nodes[0] || null,
    [nodes, selectedId]
  );

  const neighborIds = useMemo(() => {
    const set = new Set<string>();
    if (!activeFocusId) return set;
    set.add(activeFocusId);
    for (const e of edges) {
      if (e.from === activeFocusId) set.add(e.to);
      if (e.to === activeFocusId) set.add(e.from);
    }
    return set;
  }, [edges, activeFocusId]);

  const inboundEdges = useMemo(
    () => (selectedNode ? edges.filter((e) => e.to === selectedNode.id) : []),
    [edges, selectedNode]
  );
  const outboundEdges = useMemo(
    () => (selectedNode ? edges.filter((e) => e.from === selectedNode.id) : []),
    [edges, selectedNode]
  );

  const svgRef = useRef<SVGSVGElement | null>(null);

  useEffect(() => {
    const el = svgRef.current;
    if (!el) return;
    const onNativeWheel = (e: WheelEvent) => {
      e.preventDefault();
      const factor = e.deltaY < 0 ? 1.12 : 0.89;
      setZoom((z) => Math.min(2.6, Math.max(0.55, Number((z * factor).toFixed(2)))));
    };
    el.addEventListener("wheel", onNativeWheel, { passive: false });
    return () => el.removeEventListener("wheel", onNativeWheel);
  }, []);

  const handleMouseDown = (e: React.MouseEvent<SVGSVGElement>) => {
    dragRef.current = { active: true, sx: e.clientX, sy: e.clientY, px: pan.x, py: pan.y };
  };

  const handleMouseMove = (e: React.MouseEvent<SVGSVGElement>) => {
    if (!dragRef.current.active) return;
    const dx = (e.clientX - dragRef.current.sx) / zoom;
    const dy = (e.clientY - dragRef.current.sy) / zoom;
    setPan({ x: dragRef.current.px + dx, y: dragRef.current.py + dy });
  };

  const handleMouseUp = () => {
    dragRef.current.active = false;
  };

  const resetCamera = () => {
    setZoom(1);
    setPan({ x: 0, y: 0 });
  };

  if (loading && !data) {
    return (
      <div className="rounded-2xl border border-hairline bg-elevated p-10 text-center text-sm text-ink-muted">
        Carregando Galáxia do Codebase Memory e memórias operacionais...
      </div>
    );
  }

  if (!data) {
    return (
      <div className="rounded-2xl border border-hairline bg-elevated p-8 text-center space-y-3">
        <p className="text-sm text-ink-muted">
          Não foi possível carregar os dados de Memória &amp; Arquitetura.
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
      {/* 1. Cabeçalho + Badges de Runtime + Atalho CBM Lens Local */}
      <div className="rounded-2xl border border-hairline bg-elevated p-5 flex flex-col lg:flex-row lg:items-center justify-between gap-4">
        <div>
          <div className="inline-flex items-center gap-1.5 text-xs font-semibold text-brand-ink">
            <Brain size={14} />
            Codebase Memory Galaxy · AST Auto-Discovery
          </div>
          <h2 className="text-base font-semibold text-ink mt-0.5">
            Galáxia Arquitetural &amp; Memória Viva do Prospect-On
          </h2>
          <p className="text-xs text-ink-muted mt-0.5">
            Arraste o espaço, dê zoom no scroll ou clique em qualquer estrela para inspecionar dependências em tempo real.
          </p>
        </div>

        <div className="flex items-center gap-2 flex-wrap">
          <span className="inline-flex items-center gap-1 px-2.5 py-1 rounded-full text-[11px] font-semibold bg-emerald-500/12 text-emerald-600 dark:text-emerald-400">
            <Zap size={11} />
            Turso Keep-Alive {runtime.turso_keep_alive_pool ? "ON" : "OFF"}
          </span>
          <span className="inline-flex items-center gap-1 px-2.5 py-1 rounded-full text-[11px] font-semibold bg-emerald-500/12 text-emerald-600 dark:text-emerald-400">
            <Layers size={11} />
            Batch SQL {runtime.turso_batch_pipeline ? "ON" : "OFF"}
          </span>
          <a
            href="http://localhost:9749"
            target="_blank"
            rel="noopener noreferrer"
            className="inline-flex items-center gap-1 px-2.5 py-1 rounded-full text-[11px] font-medium border border-hairline bg-surface hover:border-brand/40 text-ink-secondary hover:text-brand-ink transition-colors"
            title="Abre o binário local 3D do DeusData/codebase-memory-mcp se estiver rodando na porta 9749"
          >
            <Cpu size={11} />
            <span>CBM Lens 3D Local</span>
            <ExternalLink size={10} />
          </a>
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

      {/* 2. Métricas estruturais */}
      <div className="grid grid-cols-2 md:grid-cols-3 xl:grid-cols-6 gap-3">
        <div className="rounded-xl border border-hairline bg-elevated p-3.5">
          <p className="text-[11px] text-ink-muted">Estrelas (Módulos)</p>
          <p className="text-2xl font-bold text-ink tabular-nums mt-1">{totals.nodes}</p>
        </div>
        <div className="rounded-xl border border-hairline bg-elevated p-3.5">
          <p className="text-[11px] text-ink-muted">Órbitas (Conexões)</p>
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

      {/* 3. Galáxia Interativa + Inspetor Lateral */}
      <div
        className={
          fullscreen
            ? "fixed inset-4 z-50 grid grid-cols-1 xl:grid-cols-12 gap-4 bg-canvas/95 backdrop-blur-md p-4 rounded-2xl border border-hairline shadow-2xl"
            : "grid grid-cols-1 xl:grid-cols-12 gap-4 items-stretch"
        }
      >
        {/* Canvas Galáxia (8 cols) */}
        <div className="xl:col-span-8 rounded-2xl border border-white/10 bg-[#070B14] text-white p-4 flex flex-col gap-3 relative overflow-hidden">
          {/* Toolbar superior da Galáxia */}
          <div className="flex flex-wrap items-center justify-between gap-2 relative z-10">
            <div className="flex items-center gap-1 flex-wrap">
              {[
                { id: "ALL", label: "Galáxia Completa" },
                { id: "frontend", label: "Frontend" },
                { id: "gateway", label: "Rust" },
                { id: "api", label: "FastAPI" },
                { id: "agents", label: "Agentes" },
                { id: "database", label: "Turso" },
                { id: "external", label: "Externos" },
              ].map((f) => (
                <button
                  key={f.id}
                  type="button"
                  onClick={() => setLayerFilter(f.id)}
                  className={`px-2.5 py-1 rounded-lg text-[11px] font-medium transition-colors ${
                    layerFilter === f.id
                      ? "bg-[#E04400] text-white"
                      : "bg-white/5 border border-white/10 text-slate-300 hover:text-white hover:bg-white/10"
                  }`}
                >
                  {f.label}
                </button>
              ))}
            </div>

            <div className="flex items-center gap-1.5">
              <div className="relative">
                <Search size={12} className="absolute left-2.5 top-1/2 -translate-y-1/2 text-slate-400" />
                <input
                  type="text"
                  value={search}
                  onChange={(e) => setSearch(e.target.value)}
                  placeholder="Localizar estrela..."
                  className="h-8 pl-7 pr-2.5 rounded-lg border border-white/15 bg-white/5 text-xs text-white placeholder:text-slate-400 focus:outline-none focus:border-[#E04400] w-40"
                />
              </div>

              <button
                type="button"
                onClick={() => setZoom((z) => Math.min(2.6, Number((z * 1.2).toFixed(2))))}
                className="w-8 h-8 rounded-lg bg-white/5 hover:bg-white/15 border border-white/10 inline-flex items-center justify-center text-slate-200"
                title="Aumentar zoom"
              >
                <ZoomIn size={14} />
              </button>
              <button
                type="button"
                onClick={() => setZoom((z) => Math.max(0.55, Number((z * 0.82).toFixed(2))))}
                className="w-8 h-8 rounded-lg bg-white/5 hover:bg-white/15 border border-white/10 inline-flex items-center justify-center text-slate-200"
                title="Diminuir zoom"
              >
                <ZoomOut size={14} />
              </button>
              <button
                type="button"
                onClick={resetCamera}
                className="w-8 h-8 rounded-lg bg-white/5 hover:bg-white/15 border border-white/10 inline-flex items-center justify-center text-slate-200"
                title="Centralizar galáxia"
              >
                <RotateCcw size={13} />
              </button>
              <button
                type="button"
                onClick={() => setFullscreen((f) => !f)}
                className="w-8 h-8 rounded-lg bg-white/5 hover:bg-white/15 border border-white/10 inline-flex items-center justify-center text-slate-200"
                title={fullscreen ? "Sair da tela cheia" : "Tela cheia"}
              >
                {fullscreen ? <Minimize2 size={14} /> : <Maximize2 size={14} />}
              </button>
            </div>
          </div>

          {/* Viewport SVG da Galáxia */}
          <div className="relative flex-1 rounded-xl border border-white/10 bg-[radial-gradient(ellipse_at_center,#111A30_0%,#070B14_75%)] overflow-hidden min-h-[460px]">
            <svg
              ref={svgRef}
              viewBox="0 0 960 540"
              onMouseDown={handleMouseDown}
              onMouseMove={handleMouseMove}
              onMouseUp={handleMouseUp}
              onMouseLeave={handleMouseUp}
              className="w-full h-full min-h-[460px] cursor-grab active:cursor-grabbing select-none"
              role="img"
              aria-label="Galáxia Arquitetural Interativa do Prospect-On"
            >
              <defs>
                <filter id="po-star-glow" x="-60%" y="-60%" width="220%" height="220%">
                  <feGaussianBlur stdDeviation="4" result="blur" />
                  <feMerge>
                    <feMergeNode in="blur" />
                    <feMergeNode in="SourceGraphic" />
                  </feMerge>
                </filter>
              </defs>

              {/* Estrelas de fundo fixas */}
              <g pointerEvents="none">
                {BG_STARS.map((st, idx) => (
                  <circle key={idx} cx={st.x} cy={st.y} r={st.r} fill="#CBD5E1" opacity={st.op} />
                ))}
              </g>

              {/* Câmera (Zoom + Pan centrados) */}
              <g
                transform={`translate(${480 + pan.x * zoom}, ${270 + pan.y * zoom}) scale(${zoom}) translate(-480, -270)`}
              >
                {/* Anéis orbitais sutis */}
                <ellipse cx="480" cy="270" rx="168" ry="115" fill="none" stroke="#334155" strokeDasharray="3 6" strokeOpacity="0.45" />
                <ellipse cx="480" cy="270" rx="255" ry="178" fill="none" stroke="#334155" strokeDasharray="3 6" strokeOpacity="0.35" />
                <ellipse cx="480" cy="270" rx="375" ry="205" fill="none" stroke="#1E293B" strokeDasharray="2 8" strokeOpacity="0.55" />

                {/* Arestas orbitais */}
                {edges.map((edge, idx) => {
                  const a = positionedNodes[edge.from];
                  const b = positionedNodes[edge.to];
                  if (!a || !b) return null;
                  const isFocusEdge =
                    activeFocusId && (edge.from === activeFocusId || edge.to === activeFocusId);
                  const visible = filteredNodeIds.has(edge.from) && filteredNodeIds.has(edge.to);
                  const mx = (a.x + b.x) / 2 + (a.y - b.y) * 0.08;
                  const my = (a.y + b.y) / 2 + (b.x - a.x) * 0.08;
                  return (
                    <path
                      key={`${edge.from}-${edge.to}-${idx}`}
                      d={`M ${a.x} ${a.y} Q ${mx} ${my} ${b.x} ${b.y}`}
                      fill="none"
                      stroke={isFocusEdge ? "#FF6B2B" : "#475569"}
                      strokeWidth={isFocusEdge ? 1.8 : 0.85}
                      strokeOpacity={!visible ? 0.05 : isFocusEdge ? 0.9 : 0.22}
                    />
                  );
                })}

                {/* Estrelas (Nós) */}
                {Object.values(positionedNodes).map(({ x, y, r, node }) => {
                  const meta = LAYER_META[node.layer];
                  const isSelected = selectedNode?.id === node.id;
                  const isNeighbor = neighborIds.has(node.id);
                  const matches = filteredNodeIds.has(node.id);
                  const dimmed = !matches || (activeFocusId && !isNeighbor);
                  const showLabel = isSelected || isNeighbor || node.layer !== "agents" || zoom >= 1.25;

                  return (
                    <g
                      key={node.id}
                      transform={`translate(${x}, ${y})`}
                      onClick={(e) => {
                        e.stopPropagation();
                        setSelectedId(node.id);
                      }}
                      onMouseEnter={() => setHoveredId(node.id)}
                      onMouseLeave={() => setHoveredId(null)}
                      className="cursor-pointer transition-opacity duration-200"
                      opacity={dimmed ? 0.2 : 1}
                    >
                      {/* Halo externo */}
                      <circle
                        r={isSelected ? r + 9 : r + 4}
                        fill={meta.color}
                        opacity={isSelected ? 0.28 : 0.14}
                        filter={isSelected ? "url(#po-star-glow)" : undefined}
                      />
                      {/* Núcleo da estrela */}
                      <circle
                        r={isSelected ? r + 2 : r}
                        fill={meta.color}
                        stroke={isSelected ? "#FFFFFF" : "#0F172A"}
                        strokeWidth={isSelected ? 2.2 : 1.2}
                      />
                      <circle r={Math.max(2, r * 0.35)} fill="#FFFFFF" opacity="0.85" />

                      {showLabel && (
                        <text
                          y={r + 13}
                          textAnchor="middle"
                          fontSize={isSelected ? "10.5" : "8.8"}
                          fontWeight={isSelected ? "700" : "600"}
                          fill={isSelected ? "#FFFFFF" : "#CBD5E1"}
                          style={{ textShadow: "0 1px 4px rgba(0,0,0,0.9)" }}
                        >
                          {node.label.length > 22 ? node.label.slice(0, 21) + "…" : node.label}
                        </text>
                      )}
                    </g>
                  );
                })}
              </g>
            </svg>

            {/* Legenda flutuante no rodapé da Galáxia */}
            <div className="absolute bottom-2.5 left-3 right-3 flex items-center justify-between gap-2 text-[10px] text-slate-300 pointer-events-none flex-wrap">
              <div className="flex items-center gap-3 flex-wrap bg-black/45 backdrop-blur-sm px-3 py-1 rounded-full border border-white/10">
                {(Object.keys(LAYER_META) as ArchNode["layer"][]).map((k) => (
                  <span key={k} className="inline-flex items-center gap-1.5">
                    <span
                      className="w-2 h-2 rounded-full"
                      style={{ backgroundColor: LAYER_META[k].color }}
                    />
                    {LAYER_META[k].label}
                  </span>
                ))}
              </div>
              <span className="bg-black/45 backdrop-blur-sm px-2.5 py-1 rounded-full border border-white/10 font-mono">
                Zoom {Math.round(zoom * 100)}%
              </span>
            </div>
          </div>
        </div>

        {/* Inspetor da Estrela Selecionada (4 cols) */}
        <div className="xl:col-span-4 rounded-2xl border border-hairline bg-elevated p-5 flex flex-col justify-between gap-4 overflow-y-auto max-h-[560px]">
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
                    <div className="space-y-1 max-h-28 overflow-y-auto pr-1">
                      {inboundEdges.map((e, i) => (
                        <button
                          key={i}
                          type="button"
                          onClick={() => setSelectedId(e.from)}
                          className="w-full text-left px-2.5 py-1.5 rounded-lg bg-surface hover:border-brand/40 border border-hairline flex items-center justify-between text-[11px]"
                        >
                          <span className="font-medium text-ink truncate pr-2">
                            {positionedNodes[e.from]?.node.label || e.from}
                          </span>
                          <span className="text-ink-muted font-mono text-[10px] shrink-0">
                            {e.label}
                          </span>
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
                    <div className="space-y-1 max-h-28 overflow-y-auto pr-1">
                      {outboundEdges.map((e, i) => (
                        <button
                          key={i}
                          type="button"
                          onClick={() => setSelectedId(e.to)}
                          className="w-full text-left px-2.5 py-1.5 rounded-lg bg-surface hover:border-brand/40 border border-hairline flex items-center justify-between text-[11px]"
                        >
                          <span className="font-medium text-ink truncate pr-2">
                            {positionedNodes[e.to]?.node.label || e.to}
                          </span>
                          <span className="text-ink-muted font-mono text-[10px] shrink-0">
                            {e.label}
                          </span>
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

      {/* 4. Memória Operacional Viva (Turso Cloud) */}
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

          <div className="flex items-center gap-2 text-xs flex-wrap">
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
