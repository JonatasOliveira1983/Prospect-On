"use client";

import React, { useCallback, useEffect, useMemo, useRef, useState } from "react";
import Link from "next/link";
import { AnimatePresence, motion } from "framer-motion";
import {
  AlertTriangle,
  ArrowLeft,
  ArrowRight,
  BarChart3,
  Check,
  CheckCircle2,
  Copy,
  Cpu,
  Edit3,
  Eye,
  FileCheck2,
  FileDown,
  FileText,
  Globe2,
  Grid,
  ImagePlus,
  Layers,
  Loader2,
  Lock,
  MapPin,
  Maximize2,
  Mic,
  Minimize2,
  MoveDown,
  MoveUp,
  Palette,
  Play,
  Plus,
  Radar,
  RefreshCw,
  Rocket,
  Route,
  Save,
  Scale,
  ShieldCheck,
  Sparkles,
  Trash2,
  X,
  ZoomIn,
  ZoomOut,
} from "lucide-react";
import { api } from "../lib/api";
import { BRAZIL_IBGE_STATES } from "./brazilIbgePaths";

export type PresentationTemplate = "orbital" | "globe" | "journey" | "freeform";
export type PresentationTheme = "white" | "editorial" | "dark" | "custom";

export interface PreziNode {
  id: string;
  shortLabel: string;
  tag: string;
  title: string;
  subtitle: string;
  bullets: string[];
  accent: string;
  x: number;
  y: number;
  scale: number;
  rotation: number;
  imageUrl?: string;
  speakerNote?: string;
}

export interface PresentationSummary {
  id: string;
  title: string;
  description: string;
  template: PresentationTemplate;
  theme: PresentationTheme;
  custom_bg: string;
  show_logo: boolean;
  slides_count: number;
  created_by: string;
  created_at: string;
  updated_at: string;
}

export interface PresentationFull extends Omit<PresentationSummary, "slides_count"> {
  slides: PreziNode[];
}

const CENTER_X = 2000;
const CENTER_Y = 1200;
const ORBIT_RADIUS = 720;
const EXPANDED_W = 860;
const EXPANDED_H = 470;
const BUBBLE_SIZE = 112;

const STATION_COLORS = [
  "#EF3333",
  "#F59E0B",
  "#10B981",
  "#3B82F6",
  "#8B5CF6",
  "#06B6D4",
  "#EC4899",
  "#14B8A6",
];

const HIGHLIGHT_UFS = new Set(["SP", "MG", "RJ", "DF", "PR", "RS", "BA", "CE", "PE", "GO", "AM", "PA"]);

function computeLayoutPositions(
  nodes: PreziNode[],
  template: PresentationTemplate
): PreziNode[] {
  const n = nodes.length;
  if (n === 0) return nodes;

  if (template === "orbital" || template === "globe") {
    // Distribui as estações em círculo perfeito ao redor do Mapa do Brasil / Globo (começando embaixo-esquerda como no Prezi clássico e girando sentido horário)
    const startAngle = (130 * Math.PI) / 180;
    return nodes.map((node, i) => {
      const angle = startAngle + (i / n) * Math.PI * 2;
      return {
        ...node,
        x: Math.round(CENTER_X + Math.cos(angle) * ORBIT_RADIUS),
        y: Math.round(CENTER_Y + Math.sin(angle) * ORBIT_RADIUS),
        rotation: 0,
      };
    });
  }

  if (template === "journey") {
    // Trilha sinuosa horizontal da estação 1 até a última
    const stepX = 520;
    const startX = 650;
    return nodes.map((node, i) => ({
      ...node,
      x: Math.round(startX + i * stepX),
      y: Math.round(CENTER_Y + (i % 2 === 0 ? -210 : 210)),
      rotation: 0,
    }));
  }

  // Freeform: grade limpa inicial
  const cols = Math.min(3, Math.max(2, Math.ceil(Math.sqrt(n))));
  return nodes.map((node, i) => {
    const col = i % cols;
    const row = Math.floor(i / cols);
    return {
      ...node,
      x: Math.round(1050 + col * 960),
      y: Math.round(780 + row * 620),
      rotation: 0,
    };
  });
}

const DEFAULT_STATIONS_RAW: PreziNode[] = [
  {
    id: "problema",
    shortLabel: "O Choque",
    tag: "ESTAÇÃO 01 · POR QUE AGORA?",
    title: "Lei 14.133 + Fim do PIS/COFINS (CBS/IBS)",
    subtitle:
      "Compras públicas movimentam bilhões em 27 UFs, mas o empresário enfrenta dois choques regulatórios simultâneos.",
    bullets: [
      "Nova Lei de Licitações (14.133/2021) exige precisão jurídica e documental",
      "Reforma Tributária (LC 214/2025): fim de PIS/COFINS e entrada de CBS/IBS",
      "Empresários estão perdidos no cálculo de impostos — quem errar margem quebra",
    ],
    accent: "#EF3333",
    x: 0,
    y: 0,
    scale: 1,
    rotation: 0,
    imageUrl: "",
    speakerNote:
      "Parte 1 (Sistema): abra situando o timing — estamos na maior virada tributária e jurídica da década nas compras públicas.",
  },
  {
    id: "voz",
    shortLabel: "Chat por Voz",
    tag: "ESTAÇÃO 02 · UX DIFERENCIADA",
    title: "Aperte o Play e Fale com a Plataforma",
    subtitle:
      "Enquanto rivais exigem filtros complexos, no Prospect-On o empresário fala o que quer e os agentes executam.",
    bullets: [
      "Comando por voz: 'Quero X oportunidades, acima de R$ Y, do nicho Z, até a data W'",
      "Argos varre e deduplica 16+ portais oficiais em 27 UFs em segundos",
      "Cofre da Laura já audita os PDFs e certidões da empresa contra o edital",
    ],
    accent: "#F97316",
    x: 0,
    y: 0,
    scale: 1,
    rotation: 0,
    imageUrl: "/prezi/voice-chat.jpg",
    speakerNote:
      "Parte 1 (Sistema): destaque o diferencial de experiência — apertar o play e pedir oportunidades por valor, nicho e data falando naturalmente.",
  },
  {
    id: "drli",
    shortLabel: "Dr. Li",
    tag: "ESTAÇÃO 03 · JURÍDICO EM RAM",
    title: "Dr. Li: Página Exata + Minutas A4",
    subtitle:
      "Especialista jurídico em memória embasado nos 944 artigos da Lei 14.133/2021 — zero achismo.",
    bullets: [
      "Lê o edital inteiro em memória e cita a página e o item exatos",
      "Gera Esclarecimento, Impugnação, Recurso e Reequilíbrio em PDF A4",
      "Entrega em segundos o que uma consultoria tradicional cobra caro e leva dias",
    ],
    accent: "#0D9488",
    x: 0,
    y: 0,
    scale: 1,
    rotation: 0,
    imageUrl: "/prezi/dr-li.jpg",
    speakerNote:
      "Parte 1 (Sistema): mostre o Dr. Li gerando peças jurídicas reais citando a página exata do edital.",
  },
  {
    id: "calculadora",
    shortLabel: "Calc. CBS/IBS",
    tag: "ESTAÇÃO 04 · REFORMA + STOP-LOSS",
    title: "Calculadora CBS/IBS + Trava Stop-Loss",
    subtitle:
      "Resolve a maior dor atual do empresário (fim do PIS/COFINS) e protege a margem mínima ao vivo no pregão.",
    bullets: [
      "Simulador tributário LC 214/2025 (CBS + IBS por UF, 2026–2033) já funcionando",
      "Trava automática Stop-Loss na Sala Sentinela impede lances no prejuízo",
      "Isca irresistível para aquisição (CAC baixo) e retenção forte (churn baixo)",
    ],
    accent: "#EAB308",
    x: 0,
    y: 0,
    scale: 1,
    rotation: 0,
    imageUrl: "/prezi/tax-calculator.jpg",
    speakerNote:
      "Parte 1 (Sistema): todo empresário está perdido com o fim do PIS/COFINS — nossa calculadora resolve isso e protege a margem.",
  },
  {
    id: "escala",
    shortLabel: "Escala & Marketing",
    tag: "ESTAÇÃO 05 · CRESCIMENTO ACELERADO",
    title: "Produto Pronto · Foco Total em Tração",
    subtitle:
      "Sistema 100% construído em nuvem: o próximo salto é tráfego pago, marca forte e experiência impecável.",
    bullets: [
      "Tráfego Pago (Meta/Google Ads) com isca da Calculadora CBS/IBS + 15 dias grátis",
      "Marketing de autoridade (Dr. Li, Lei 14.133 e demonstrações reais por voz)",
      "Onboarding & CS para maximizar conversão em planos anuais e serviços VIP",
    ],
    accent: "#6366F1",
    x: 0,
    y: 0,
    scale: 1,
    rotation: 0,
    imageUrl: "/prezi/growth-scale.jpg",
    speakerNote:
      "Transição: aqui você conclui a parte do sistema e passa a palavra para falar de mercado, concorrentes e valores.",
  },
  {
    id: "mercado",
    shortLabel: "Mercado & Exit",
    tag: "ESTAÇÃO 06 · VALIDAÇÃO REAL",
    title: "2 Anos com IA Valem por 15 de Mercado",
    subtitle:
      "Incumbentes levaram 11 a 25+ anos para formar base. Em 2024, uma entrante com IA provou tração rápida e Exit.",
    bullets: [
      "ConLicitação (25+ anos): +20.000 empresas · Effecti (13 anos): +3.000 · SIGA Pregão (11 anos): +3.000–3.400",
      "Licitei (fev/2024, <3 anos): 4.000–6.000 usuários + aporte de R$ 3,5M em 4 meses",
      "Liquidez comprovada: Licitei teve Exit (venda) em set/2025 para a MicroTécnica (MTEC)",
    ],
    accent: "#9D174D",
    x: 0,
    y: 0,
    scale: 1,
    rotation: 0,
    imageUrl: "",
    speakerNote:
      "Parte 2 (Negócio): mostre os números reais dos concorrentes — IA + tráfego acelera em 2 anos o que levava 15 e gera Exit.",
  },
  {
    id: "monetizacao",
    shortLabel: "Valores & Receita",
    tag: "ESTAÇÃO 07 · DUPLA RECEITA PRONTA",
    title: "SaaS Recorrente + Serviços High-Ticket",
    subtitle:
      "Checkout Asaas 100% integrado (Pix, Cartão e Boleto) + entrada sem atrito com 15 dias grátis sem cartão.",
    bullets: [
      "SaaS Recorrente (MRR): Essencial R$ 147/mês · Profissional R$ 297/mês · Enterprise R$ 597/mês",
      "Serviços (Cashflow imediato): SICAF R$ 497 · Mentoria 2027 R$ 997 · Operação VIP R$ 19.997",
      "Os serviços pagam o CAC na entrada enquanto alimentam a base recorrente",
    ],
    accent: "#3B82F6",
    x: 0,
    y: 0,
    scale: 1,
    rotation: 0,
    imageUrl: "",
    speakerNote:
      "Parte 2 (Negócio): detalhe os 3 planos recorrentes e os 3 pacotes de serviços já prontos no checkout Asaas.",
  },
  {
    id: "convite",
    shortLabel: "A Oportunidade",
    tag: "ESTAÇÃO 08 · PRÓXIMO PASSO",
    title: "Entrar Cedo na Nova Geração do Setor",
    subtitle:
      "Sistema pronto, diferenciais únicos (Voz, Dr. Li, CBS/IBS), dupla monetização e setor com Exit comprovado.",
    bullets: [
      "Produto 100% operacional em nuvem com arquitetura enxuta e escalável",
      "Dupla receita ativa (R$ 147/mês até R$ 19.997) pronta para escalar com tráfego",
      "Vamos estruturar juntos a aceleração do Prospect-On em todo o Brasil",
    ],
    accent: "#111827",
    x: 0,
    y: 0,
    scale: 1,
    rotation: 0,
    imageUrl: "",
    speakerNote:
      "Parte 2 (Fechamento): espaço aberto para a conversa sobre aporte, alocação e próximos passos.",
  },
];

const FALLBACK_ORBITAL_NODES = computeLayoutPositions(DEFAULT_STATIONS_RAW, "orbital");

function isDarkHex(hex: string): boolean {
  const clean = (hex || "#FFFFFF").replace("#", "").trim();
  const full =
    clean.length === 3
      ? clean
          .split("")
          .map((c) => c + c)
          .join("")
      : clean.padEnd(6, "F").slice(0, 6);
  const r = parseInt(full.slice(0, 2), 16) || 255;
  const g = parseInt(full.slice(2, 4), 16) || 255;
  const b = parseInt(full.slice(4, 6), 16) || 255;
  const lum = (0.299 * r + 0.587 * g + 0.114 * b) / 255;
  return lum < 0.52;
}

function resolveBgColor(theme: PresentationTheme, customBg: string): string {
  if (theme === "white") return "#FFFFFF";
  if (theme === "editorial") return "#F4F6F9";
  if (theme === "dark") return "#07080C";
  return customBg || "#FFFFFF";
}

function getStationIcon(node: PreziNode, idx: number) {
  const key = `${node.id} ${node.shortLabel} ${node.title}`.toLowerCase();
  if (key.includes("prob") || key.includes("choque") || key.includes("dor")) return AlertTriangle;
  if (key.includes("mercad") || key.includes("exit") || key.includes("compar")) return BarChart3;
  if (key.includes("voz") || key.includes("chat") || key.includes("argos")) return Mic;
  if (key.includes("laura") || key.includes("cofre")) return FileCheck2;
  if (key.includes("dr") || key.includes("jur")) return Scale;
  if (key.includes("calc") || key.includes("cbs") || key.includes("sentinela") || key.includes("stop"))
    return ShieldCheck;
  if (key.includes("monet") || key.includes("saas") || key.includes("receit")) return Layers;
  if (key.includes("escala") || key.includes("anjo") || key.includes("convit") || key.includes("oportun"))
    return Rocket;
  const fallbacks = [Sparkles, Globe2, Cpu, FileText, Lock, CheckCircle2];
  return fallbacks[idx % fallbacks.length];
}

function ProspectOnLogo({
  darkSurface,
  active = true,
  staticMode = false,
}: {
  darkSurface: boolean;
  active?: boolean;
  staticMode?: boolean;
}) {
  return (
    <div className="inline-flex items-center gap-2.5 select-none whitespace-nowrap">
      <div className="relative w-12 h-7 rounded-full bg-gradient-to-br from-[#EF3333] to-[#B80000] p-1 shadow-[0_2px_14px_rgba(239,51,51,0.35)] border border-black/10 flex items-center shrink-0">
        {staticMode ? (
          <div
            style={{ transform: `translateX(${active ? 20 : 0}px)` }}
            className="w-5 h-5 rounded-full bg-white flex items-center justify-center shadow"
          >
            <div className="w-2 h-2 rounded-full border-2 border-[#D00000]" />
          </div>
        ) : (
          <motion.div
            animate={{ x: active ? 20 : 0 }}
            transition={{ type: "spring", stiffness: 260, damping: 22 }}
            className="w-5 h-5 rounded-full bg-white flex items-center justify-center shadow"
          >
            <div className="w-2 h-2 rounded-full border-2 border-[#D00000]" />
          </motion.div>
        )}
      </div>
      <span
        className={`text-lg font-black tracking-tight ${
          darkSurface ? "text-white" : "text-slate-900"
        }`}
      >
        PROSPECT<span className="text-[#EF3333]">-ON</span>
      </span>
    </div>
  );
}

/** Peça Visual Central Protagonista: Mapa Oficial do Brasil (IBGE) ou Globo com Brasil em Destaque */
function CenterVisualHero({
  mode,
  darkSurface,
  stationsCount,
  onStart,
}: {
  mode: "orbital" | "globe";
  darkSurface: boolean;
  stationsCount: number;
  onStart: () => void;
}) {
  const isGlobe = mode === "globe";

  return (
    <div
      style={{
        left: CENTER_X - 310,
        top: CENTER_Y - 310,
        width: 620,
        height: 620,
      }}
      onClick={(e) => {
        e.stopPropagation();
        onStart();
      }}
      className="absolute flex flex-col items-center justify-center cursor-pointer group select-none"
    >
      {/* Sombra projetada estilo Prezi clássico */}
      <div
        className="absolute bottom-6 w-[340px] h-[36px] rounded-full blur-xl pointer-events-none"
        style={{
          background: darkSurface ? "rgba(239,51,51,0.22)" : "rgba(15,23,42,0.18)",
        }}
      />

      {/* Esfera 3D (modo Globo) OU Halo Circular Editorial (modo Brasil) */}
      <div
        className={`relative w-[430px] h-[430px] rounded-full flex items-center justify-center transition-transform duration-500 group-hover:scale-[1.03] ${
          isGlobe
            ? "shadow-[inset_-34px_-28px_60px_rgba(0,0,0,0.45),0_28px_65px_rgba(15,23,42,0.28)]"
            : darkSurface
            ? "bg-gradient-to-br from-[#121622] to-[#090B12] border border-white/10 shadow-[0_24px_70px_rgba(0,0,0,0.5)]"
            : "bg-gradient-to-br from-white via-slate-50 to-slate-100 border border-slate-200/90 shadow-[0_24px_70px_rgba(15,23,42,0.12)]"
        }`}
        style={
          isGlobe
            ? {
                background: darkSurface
                  ? "radial-gradient(circle at 32% 28%, #334155 0%, #0F172A 55%, #020617 100%)"
                  : "radial-gradient(circle at 32% 28%, #475569 0%, #1E293B 55%, #0B0F19 100%)",
              }
            : undefined
        }
      >
        {/* Meridianos/Paralelos sutis no modo Globo */}
        {isGlobe && (
          <svg
            viewBox="0 0 430 430"
            className="absolute inset-0 w-full h-full pointer-events-none opacity-25"
          >
            <ellipse cx="215" cy="215" rx="195" ry="70" fill="none" stroke="#FFFFFF" strokeWidth="1" strokeDasharray="4 6" />
            <ellipse cx="215" cy="215" rx="195" ry="140" fill="none" stroke="#FFFFFF" strokeWidth="1" strokeDasharray="4 6" />
            <ellipse cx="215" cy="215" rx="85" ry="195" fill="none" stroke="#FFFFFF" strokeWidth="1" strokeDasharray="4 6" />
            <ellipse cx="215" cy="215" rx="150" ry="195" fill="none" stroke="#FFFFFF" strokeWidth="1" strokeDasharray="4 6" />
          </svg>
        )}

        {/* Mapa Vetorial Oficial do Brasil (27 UFs IBGE) */}
        <svg
          viewBox="0 0 600 600"
          className={`relative z-10 drop-shadow-md ${
            isGlobe ? "w-[295px] h-[295px]" : "w-[330px] h-[330px]"
          }`}
        >
          {BRAZIL_IBGE_STATES.map((st) => {
            const isHot = HIGHLIGHT_UFS.has(st.uf);
            const fill = isGlobe
              ? isHot
                ? "#EF3333"
                : "#FCA5A5"
              : darkSurface
              ? isHot
                ? "#EF3333"
                : "#1E293B"
              : isHot
              ? "#EF3333"
              : "#CBD5E1";
            return (
              <path
                key={st.uf}
                d={st.d}
                fill={fill}
                fillOpacity={isHot ? 0.92 : 0.82}
                stroke={isGlobe || darkSurface ? "#0F172A" : "#FFFFFF"}
                strokeWidth={2}
              />
            );
          })}

          {/* Pulsos luminosos em polos estratégicos (SP, DF, BA, AM, RS) */}
          {BRAZIL_IBGE_STATES.filter((s) => ["SP", "DF", "BA", "AM", "RS"].includes(s.uf)).map(
            (st) => (
              <g key={`pin-${st.uf}`}>
                <circle cx={st.cx} cy={st.cy} r={14} fill="#EF3333" fillOpacity={0.28} />
                <circle cx={st.cx} cy={st.cy} r={5.5} fill="#FFFFFF" stroke="#EF3333" strokeWidth={2.5} />
              </g>
            )
          )}
        </svg>

        {/* Selo central flutuante na base da esfera */}
        <div
          className={`absolute -bottom-5 z-20 px-5 py-2.5 rounded-2xl border shadow-xl flex items-center gap-4 ${
            darkSurface
              ? "bg-[#0F131D] border-white/15 text-white"
              : "bg-white border-slate-200 text-slate-900"
          }`}
        >
          <div className="text-center">
            <div className="text-base font-black text-[#EF3333] leading-none">27 UFs</div>
            <div className="text-[10px] font-bold opacity-60 mt-0.5">Brasil 100%</div>
          </div>
          <div className="w-px h-7 bg-current opacity-15" />
          <div className="text-center">
            <div className="text-base font-black leading-none">16+ Fontes</div>
            <div className="text-[10px] font-bold opacity-60 mt-0.5">PNCP & Estatais</div>
          </div>
          <div className="w-px h-7 bg-current opacity-15" />
          <div className="text-center">
            <div className="text-base font-black leading-none">{stationsCount} Etapas</div>
            <div className="text-[10px] font-bold opacity-60 mt-0.5">Ciclo 360°</div>
          </div>
        </div>
      </div>
    </div>
  );
}

/** Visual Infográfico Temático embutido dentro de cada estação quando em Zoom-In (caso o usuário não tenha subido foto própria) */
function StationInfographic({
  node,
  darkSurface,
  stopLossActive,
  onToggleStopLoss,
}: {
  node: PreziNode;
  darkSurface: boolean;
  stopLossActive: boolean;
  onToggleStopLoss: () => void;
}) {
  const key = `${node.id} ${node.shortLabel} ${node.title}`.toLowerCase();
  const cardBg = darkSurface
    ? "bg-white/[0.04] border-white/10"
    : "bg-slate-50 border-slate-200/90";

  if (key.includes("mercad") || key.includes("exit")) {
    return (
      <div className={`rounded-2xl border p-4 space-y-2.5 ${cardBg}`}>
        <div className="flex items-center justify-between">
          <span className="text-[11px] font-extrabold uppercase tracking-wider text-[#9D174D]">
            Tempo de Mercado vs. Tração
          </span>
          <span className="text-[10px] font-black px-2 py-0.5 rounded-full bg-[#EF3333] text-white">
            EXIT 2025
          </span>
        </div>
        {[
          { name: "ConLicitação", years: "25+ anos", base: "+20k empresas", pct: 95, hot: false },
          { name: "Effecti", years: "13 anos", base: "+3k empresas", pct: 52, hot: false },
          { name: "SIGA Pregão", years: "11 anos", base: "+3k–3.4k", pct: 55, hot: false },
          { name: "Licitei (IA)", years: "< 3 anos", base: "4k–6k · R$3,5M", pct: 74, hot: true },
        ].map((row) => (
          <div key={row.name} className="space-y-1">
            <div className="flex items-center justify-between text-[11px]">
              <span className={`font-bold ${row.hot ? "text-[#EF3333]" : ""}`}>
                {row.name} <span className="font-normal opacity-60">({row.years})</span>
              </span>
              <span className="font-extrabold">{row.base}</span>
            </div>
            <div className={`h-2 rounded-full overflow-hidden ${darkSurface ? "bg-white/10" : "bg-slate-200"}`}>
              <div
                className="h-full rounded-full"
                style={{
                  width: `${row.pct}%`,
                  backgroundColor: row.hot ? "#EF3333" : darkSurface ? "#64748B" : "#475569",
                }}
              />
            </div>
          </div>
        ))}
        <div className="text-[10px] font-bold text-emerald-600 pt-1">
          Exit comprovado: Licitei vendida à MicroTécnica (MTEC) em set/2025.
        </div>
      </div>
    );
  }

  if (key.includes("monet") || key.includes("saas") || key.includes("receit")) {
    return (
      <div className={`rounded-2xl border p-4 space-y-2.5 ${cardBg}`}>
        <div className="flex items-center justify-between">
          <span className="text-[11px] font-extrabold uppercase tracking-wider text-blue-600">
            Checkout Asaas Pronto
          </span>
          <span className="text-[10px] font-bold px-2 py-0.5 rounded-full bg-emerald-500/15 text-emerald-600">
            Pix · Cartão · Boleto
          </span>
        </div>
        <div>
          <div className="text-[10px] font-extrabold uppercase opacity-60 mb-1">
            Planos SaaS Recorrentes
          </div>
          <div className="grid grid-cols-3 gap-1.5 text-center">
            {[
              { name: "Essencial", val: "R$ 147", sub: "/mês" },
              { name: "Profissional", val: "R$ 297", sub: "/mês" },
              { name: "Enterprise", val: "R$ 597", sub: "/mês" },
            ].map((p) => (
              <div
                key={p.name}
                className={`rounded-xl p-2 border ${
                  darkSurface ? "bg-black/30 border-white/10" : "bg-white border-slate-200"
                }`}
              >
                <div className="text-[9px] font-bold opacity-60">{p.name}</div>
                <div className="text-xs font-black text-blue-600">{p.val}</div>
                <div className="text-[9px] opacity-50">{p.sub}</div>
              </div>
            ))}
          </div>
        </div>
        <div>
          <div className="text-[10px] font-extrabold uppercase opacity-60 mb-1">
            Serviços & High-Ticket (Paga o CAC)
          </div>
          <div className="grid grid-cols-3 gap-1.5 text-center">
            {[
              { name: "SICAF Start", val: "R$ 497" },
              { name: "Mentoria Pro", val: "R$ 997" },
              { name: "VIP 360°", val: "R$ 19.997" },
            ].map((s) => (
              <div
                key={s.name}
                className={`rounded-xl p-2 border ${
                  s.name.includes("VIP")
                    ? "bg-[#EF3333]/10 border-[#EF3333]/40 text-[#EF3333]"
                    : darkSurface
                    ? "bg-black/30 border-white/10"
                    : "bg-white border-slate-200"
                }`}
              >
                <div className="text-[9px] font-bold opacity-75">{s.name}</div>
                <div className="text-xs font-black">{s.val}</div>
              </div>
            ))}
          </div>
        </div>
      </div>
    );
  }

  if (key.includes("prob") || key.includes("choque")) {
    return (
      <div className={`rounded-2xl border p-4 space-y-2.5 ${cardBg}`}>
        <div className="text-[11px] font-extrabold uppercase tracking-wider text-[#EF3333]">
          Duplo Choque Regulatório
        </div>
        <div
          className={`rounded-xl p-3 border ${
            darkSurface ? "bg-black/30 border-white/10" : "bg-white border-slate-200"
          }`}
        >
          <div className="text-xs font-black">1. Lei 14.133/2021</div>
          <div className="text-[11px] opacity-70 mt-0.5">
            944 artigos · exigência técnica e jurídica elevada
          </div>
        </div>
        <div className="rounded-xl p-3 border border-[#EF3333]/40 bg-[#EF3333]/10">
          <div className="text-xs font-black text-[#EF3333]">
            2. Reforma Tributária (LC 214/2025)
          </div>
          <div className="text-[11px] opacity-85 mt-0.5">
            Fim do PIS/COFINS → entrada de CBS + IBS por UF (2026–2033)
          </div>
        </div>
      </div>
    );
  }

  if (key.includes("convit") || key.includes("oportun")) {
    return (
      <div className={`rounded-2xl border p-4 space-y-2.5 ${cardBg}`}>
        <div className="rounded-xl bg-[#EF3333] text-white p-3.5 text-center shadow-md">
          <div className="text-base font-black">Parceria & Escala Nacional</div>
          <div className="text-[11px] opacity-90">Produto Pronto · Foco em Tração</div>
        </div>
        <div className="grid grid-cols-2 gap-2 text-center">
          <div className={`rounded-xl p-2.5 border ${darkSurface ? "bg-black/30 border-white/10" : "bg-white border-slate-200"}`}>
            <div className="text-xs font-black text-emerald-600">R$ 147 → R$ 19.997</div>
            <div className="text-[10px] opacity-65">Dupla Receita Asaas</div>
          </div>
          <div className={`rounded-xl p-2.5 border ${darkSurface ? "bg-black/30 border-white/10" : "bg-white border-slate-200"}`}>
            <div className="text-xs font-black">Exit &lt; 3 anos</div>
            <div className="text-[10px] opacity-65">Validado no Setor</div>
          </div>
        </div>
        <div className="text-center text-xs font-black opacity-80 pt-0.5">prospect-on.com</div>
      </div>
    );
  }

  if (key.includes("sentinela") || key.includes("stop") || key.includes("disputa")) {
    return (
      <div className={`rounded-2xl border p-4 space-y-3 ${cardBg}`}>
        <div className="flex items-center justify-between">
          <span className="text-[11px] font-extrabold uppercase tracking-wider text-[#EF3333]">
            Sala Sentinela · Stop-Loss
          </span>
          <button
            type="button"
            onClick={(e) => {
              e.stopPropagation();
              onToggleStopLoss();
            }}
            className="text-[11px] font-bold px-2.5 py-1 rounded-lg bg-[#EF3333] hover:bg-[#DC2626] text-white cursor-pointer"
          >
            Simular trava
          </button>
        </div>
        <div className="grid grid-cols-3 gap-2 text-center">
          <div className={`rounded-xl p-2 ${darkSurface ? "bg-black/30" : "bg-white border border-slate-200"}`}>
            <div className="text-[10px] opacity-60">Mínimo</div>
            <div className="text-xs font-black">R$ 184</div>
          </div>
          <div className="rounded-xl p-2 bg-cyan-500/15 border border-cyan-500/30">
            <div className="text-[10px] text-cyan-600 font-bold">Mediana</div>
            <div className="text-xs font-black text-cyan-600">R$ 212</div>
          </div>
          <div className={`rounded-xl p-2 ${darkSurface ? "bg-black/30" : "bg-white border border-slate-200"}`}>
            <div className="text-[10px] opacity-60">CBS/IBS</div>
            <div className="text-xs font-black">Por UF</div>
          </div>
        </div>
        <div
          className={`rounded-xl border p-3 flex items-center justify-between transition-colors ${
            stopLossActive
              ? "border-[#EF3333] bg-[#EF3333]/10 text-[#EF3333]"
              : "border-emerald-500 bg-emerald-500/10 text-emerald-600"
          }`}
        >
          <div>
            <div className="text-xs font-black">
              {stopLossActive ? "TRAVA STOP-LOSS ATIVADA" : "MARGEM SEGURA (18,4%)"}
            </div>
            <div className="text-[11px] opacity-80">
              {stopLossActive
                ? "Bloqueado abaixo de 12% líquido"
                : "Lance aprovado após CBS/IBS"}
            </div>
          </div>
          <Lock size={18} />
        </div>
      </div>
    );
  }

  if (key.includes("laura") || key.includes("cofre")) {
    return (
      <div className={`rounded-2xl border p-4 space-y-2 ${cardBg}`}>
        <div className="text-[11px] font-extrabold uppercase tracking-wider text-emerald-600">
          Auditoria Automática de PDFs
        </div>
        {[
          { label: "CND Federal / PGFN", ok: true, note: "Válida" },
          { label: "Certidão FGTS (CRF)", ok: true, note: "PDF lido" },
          { label: "Atestado Técnico", ok: true, note: "> 50% OK" },
          { label: "Certidão Municipal", ok: false, note: "Vence 3d" },
        ].map((r) => (
          <div
            key={r.label}
            className={`flex items-center justify-between px-3 py-1.5 rounded-lg text-xs border ${
              darkSurface ? "bg-black/25 border-white/10" : "bg-white border-slate-200"
            }`}
          >
            <span className="font-semibold flex items-center gap-1.5">
              {r.ok ? (
                <CheckCircle2 size={14} className="text-emerald-500" />
              ) : (
                <AlertTriangle size={14} className="text-amber-500" />
              )}
              {r.label}
            </span>
            <span className={`text-[10px] font-bold ${r.ok ? "text-emerald-600" : "text-amber-600"}`}>
              {r.note}
            </span>
          </div>
        ))}
      </div>
    );
  }

  if (key.includes("dr") || key.includes("jur")) {
    return (
      <div className={`rounded-2xl border p-4 space-y-2.5 ${cardBg}`}>
        <div className="text-[11px] font-extrabold uppercase tracking-wider text-teal-600">
          Citação Exata + Minutas A4
        </div>
        <div
          className={`rounded-xl p-3 text-xs leading-relaxed border ${
            darkSurface
              ? "bg-teal-500/10 border-teal-400/20 text-teal-100"
              : "bg-teal-50 border-teal-200 text-teal-950"
          }`}
        >
          <strong>Verificado:</strong> Entrega em 15 dias úteis (<strong>Pág. 47, Item 8.3</strong>).
          Visita facultativa Art. 63 §2º (<strong>Pág. 61</strong>).
        </div>
        <div className="grid grid-cols-2 gap-1.5">
          {["Esclarecimento", "Impugnação", "Recurso", "Reequilíbrio"].map((m) => (
            <div
              key={m}
              className={`px-2.5 py-1.5 rounded-lg text-[11px] font-bold flex items-center justify-between border ${
                darkSurface ? "bg-black/25 border-white/10" : "bg-white border-slate-200"
              }`}
            >
              <span>{m}</span>
              <span className="text-[9px] text-[#EF3333]">PDF</span>
            </div>
          ))}
        </div>
      </div>
    );
  }

  if (key.includes("argos") || key.includes("radar")) {
    return (
      <div className={`rounded-2xl border p-4 space-y-2.5 ${cardBg}`}>
        <div className="text-[11px] font-extrabold uppercase tracking-wider text-[#EF3333]">
          16+ Portais Monitorados
        </div>
        <div className="grid grid-cols-2 gap-1.5">
          {[
            "PNCP Oficial",
            "Compras.gov.br",
            "Compras Públicas",
            "BLL & BNC",
            "Sistema S",
            "Caixa & Petrobras",
          ].map((p) => (
            <div
              key={p}
              className={`px-2.5 py-2 rounded-lg text-[11px] font-semibold flex items-center gap-1.5 border ${
                darkSurface ? "bg-black/25 border-white/10" : "bg-white border-slate-200"
              }`}
            >
              <Globe2 size={12} className="text-[#EF3333] shrink-0" />
              <span className="truncate">{p}</span>
            </div>
          ))}
        </div>
      </div>
    );
  }

  if (key.includes("oferta") || key.includes("cta")) {
    return (
      <div className={`rounded-2xl border p-4 space-y-3 text-center ${cardBg}`}>
        <div className="rounded-xl bg-[#EF3333] text-white p-3.5 shadow-md">
          <div className="text-xl font-black">15 Dias Grátis</div>
          <div className="text-[11px] opacity-90">Sem cartão de crédito</div>
        </div>
        <div
          className={`rounded-xl p-3 border ${
            darkSurface ? "bg-black/25 border-white/10" : "bg-white border-slate-200"
          }`}
        >
          <div className="text-lg font-black text-emerald-600">A partir de R$ 147/mês</div>
          <div className="text-[11px] font-bold opacity-70 mt-0.5">prospect-on.com</div>
        </div>
      </div>
    );
  }

  // Infográfico genérico de barras/progresso para A Dor, Segurança, Comparativo e novos nós
  return (
    <div className={`rounded-2xl border p-4 space-y-3 ${cardBg}`}>
      <div className="flex items-center justify-between">
        <span className="text-[11px] font-extrabold uppercase tracking-wider opacity-70">
          Indicador Visual
        </span>
        <span
          className="text-[10px] font-bold px-2 py-0.5 rounded-full text-white"
          style={{ backgroundColor: node.accent || "#EF3333" }}
        >
          Ciclo 360°
        </span>
      </div>
      <div className="flex items-end gap-2.5 h-28 pt-2 px-2">
        {[38, 62, 48, 86, 98].map((h, i) => (
          <div key={i} className="flex-1 flex flex-col items-center gap-1 h-full justify-end">
            <div
              className="w-full rounded-t-lg transition-all"
              style={{
                height: `${h}%`,
                backgroundColor: i >= 3 ? node.accent || "#EF3333" : darkSurface ? "#334155" : "#CBD5E1",
              }}
            />
          </div>
        ))}
      </div>
      <div className="text-[11px] opacity-70 text-center">
        Ganho de velocidade e controle com agentes autônomos
      </div>
    </div>
  );
}

export default function PreziStudioCanvas() {
  const [list, setList] = useState<PresentationSummary[]>([]);
  const [pres, setPres] = useState<PresentationFull | null>(null);
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [dirty, setDirty] = useState(false);
  const [offlineMode, setOfflineMode] = useState(false);
  const [notice, setNotice] = useState("");

  const [mode, setMode] = useState<"present" | "edit">("present");
  const [activeIndex, setActiveIndex] = useState<number>(-1);
  const [showNotes, setShowNotes] = useState(false);
  const [isFullscreen, setIsFullscreen] = useState(false);
  const [stopLossActive, setStopLossActive] = useState(true);

  const [showNewModal, setShowNewModal] = useState(false);
  const [newTitle, setNewTitle] = useState("");
  const [newTemplate, setNewTemplate] = useState<PresentationTemplate>("orbital");
  const [newTheme, setNewTheme] = useState<PresentationTheme>("white");
  const [creating, setCreating] = useState(false);

  const [uploadingImage, setUploadingImage] = useState(false);
  const fileInputRef = useRef<HTMLInputElement>(null);

  const [exportingPdf, setExportingPdf] = useState(false);
  const [exportProgress, setExportProgress] = useState("");
  const pdfDeckRef = useRef<HTMLDivElement>(null);

  const stageRef = useRef<HTMLDivElement>(null);
  const viewportRef = useRef<HTMLDivElement>(null);
  const [vpSize, setVpSize] = useState({ width: 1280, height: 720 });
  const [manualOffset, setManualOffset] = useState({ x: 0, y: 0, zoomMul: 1 });
  const panStateRef = useRef({ dragging: false, startX: 0, startY: 0, origX: 0, origY: 0 });
  const nodeDragRef = useRef<{
    nodeId: string | null;
    startClientX: number;
    startClientY: number;
    origX: number;
    origY: number;
  }>({ nodeId: null, startClientX: 0, startClientY: 0, origX: 0, origY: 0 });

  const flashNotice = useCallback((msg: string) => {
    setNotice(msg);
    setTimeout(() => setNotice((curr) => (curr === msg ? "" : curr)), 3500);
  }, []);

  const normalizeLoadedPresentation = useCallback((raw: PresentationFull): PresentationFull => {
    const tpl = (raw.template || "orbital") as PresentationTemplate;
    // Se vier do seed antigo com nó "overview" central, remove o card central redundante porque agora o Mapa do Brasil é o centro!
    let slides = Array.isArray(raw.slides) ? raw.slides : [];
    if ((tpl === "orbital" || tpl === "globe") && slides.length > 3 && slides[0]?.id === "overview") {
      slides = slides.slice(1);
    }
    if (tpl === "orbital" || tpl === "globe") {
      slides = computeLayoutPositions(slides, tpl);
    }
    return { ...raw, template: tpl, slides };
  }, []);

  const loadPresentation = useCallback(
    async (id: string) => {
      try {
        const res = await api.adminGetPresentation(id);
        if (!res.ok) throw new Error("Falha");
        const data = await res.json();
        if (data?.presentation) {
          setPres(normalizeLoadedPresentation(data.presentation));
          setActiveIndex(-1);
          setManualOffset({ x: 0, y: 0, zoomMul: 1 });
          setDirty(false);
          setOfflineMode(false);
        }
      } catch {
        flashNotice("Não foi possível carregar essa apresentação do servidor.");
      }
    },
    [flashNotice, normalizeLoadedPresentation]
  );

  const loadList = useCallback(async () => {
    setLoading(true);
    try {
      const res = await api.adminListPresentations();
      if (!res.ok) throw new Error(`HTTP ${res.status}`);
      const data = await res.json();
      const items: PresentationSummary[] = data?.items || [];
      setList(items);
      setOfflineMode(false);
      if (items.length > 0) {
        await loadPresentation(items[0].id);
      }
    } catch {
      setOfflineMode(true);
      const fallback: PresentationFull = {
        id: "local_preview",
        title: "Prospect-On · Apresentação Executiva 2026",
        description: "Apresentação oficial Prospect-On",
        template: "orbital",
        theme: "white",
        custom_bg: "#FFFFFF",
        show_logo: true,
        slides: FALLBACK_ORBITAL_NODES,
        created_by: "local",
        created_at: new Date().toISOString(),
        updated_at: new Date().toISOString(),
      };
      setList([{ ...fallback, slides_count: fallback.slides.length }]);
      setPres(fallback);
      setActiveIndex(-1);
    } finally {
      setLoading(false);
    }
  }, [loadPresentation]);

  useEffect(() => {
    loadList();
  }, [loadList]);

  useEffect(() => {
    const el = viewportRef.current;
    if (!el) return;
    const measure = () => {
      if (el.clientWidth > 0 && el.clientHeight > 0) {
        setVpSize({ width: el.clientWidth, height: el.clientHeight });
      }
    };
    measure();
    if (typeof ResizeObserver === "undefined") return;
    const ro = new ResizeObserver(measure);
    ro.observe(el);
    return () => ro.disconnect();
  }, [loading, mode, isFullscreen]);

  const toggleFullscreen = useCallback(async () => {
    try {
      if (!document.fullscreenElement && stageRef.current) {
        await stageRef.current.requestFullscreen();
      } else if (document.fullscreenElement) {
        await document.exitFullscreen();
      }
    } catch {
      // silencioso
    }
  }, []);

  useEffect(() => {
    const onFs = () => setIsFullscreen(Boolean(document.fullscreenElement));
    document.addEventListener("fullscreenchange", onFs);
    return () => document.removeEventListener("fullscreenchange", onFs);
  }, []);

  const slides = pres?.slides || [];

  const goTo = useCallback((idx: number) => {
    setActiveIndex(idx);
    setManualOffset({ x: 0, y: 0, zoomMul: 1 });
  }, []);

  const goNext = useCallback(() => {
    if (!slides.length) return;
    setActiveIndex((prev) => (prev < slides.length - 1 ? prev + 1 : -1));
    setManualOffset({ x: 0, y: 0, zoomMul: 1 });
  }, [slides.length]);

  const goPrev = useCallback(() => {
    if (!slides.length) return;
    setActiveIndex((prev) => (prev > -1 ? prev - 1 : slides.length - 1));
    setManualOffset({ x: 0, y: 0, zoomMul: 1 });
  }, [slides.length]);

  useEffect(() => {
    const onKeyDown = (e: KeyboardEvent) => {
      if (e.ctrlKey || e.metaKey || e.altKey) return;
      const target = e.target as HTMLElement | null;
      const isTyping =
        target &&
        (["INPUT", "TEXTAREA", "SELECT"].includes(target.tagName) ||
          target.isContentEditable);
      if (isTyping) return;

      if (e.key === "ArrowRight" || e.key === "ArrowDown" || e.key === "PageDown") {
        e.preventDefault();
        goNext();
      } else if (e.key === "ArrowLeft" || e.key === "ArrowUp" || e.key === "PageUp") {
        e.preventDefault();
        goPrev();
      } else if (e.key === " " && target?.tagName !== "BUTTON") {
        e.preventDefault();
        goNext();
      } else if (e.key === "Home" || e.key.toLowerCase() === "m") {
        e.preventDefault();
        goTo(-1);
      } else if (e.key.toLowerCase() === "f") {
        e.preventDefault();
        toggleFullscreen();
      } else if (/^[1-9]$/.test(e.key)) {
        const num = parseInt(e.key, 10) - 1;
        if (num >= 0 && num < slides.length) {
          e.preventDefault();
          goTo(num);
        }
      }
    };
    window.addEventListener("keydown", onKeyDown);
    return () => window.removeEventListener("keydown", onKeyDown);
  }, [goNext, goPrev, goTo, toggleFullscreen, slides.length]);

  // Troca de forma/template direto na barra superior com rearranjo imediato!
  const switchLayoutTemplate = (tpl: PresentationTemplate) => {
    setPres((prev) => {
      if (!prev) return prev;
      return {
        ...prev,
        template: tpl,
        slides: computeLayoutPositions(prev.slides, tpl),
      };
    });
    setActiveIndex(-1);
    setManualOffset({ x: 0, y: 0, zoomMul: 1 });
    setDirty(true);
  };

  const isOrbitalStyle = pres?.template === "orbital" || pres?.template === "globe";

  // Cálculo matemático preciso da Câmera Prezi
  const camera = useMemo(() => {
    const w = vpSize.width;
    const h = vpSize.height;
    if (!slides.length) {
      return { cx: CENTER_X, cy: CENTER_Y, scale: 0.45, rotation: 0 };
    }

    if (activeIndex < 0 || activeIndex >= slides.length) {
      let minX = isOrbitalStyle ? CENTER_X - ORBIT_RADIUS - 380 : Infinity;
      let maxX = isOrbitalStyle ? CENTER_X + ORBIT_RADIUS + 380 : -Infinity;
      let minY = isOrbitalStyle ? CENTER_Y - ORBIT_RADIUS - 220 : Infinity;
      let maxY = isOrbitalStyle ? CENTER_Y + ORBIT_RADIUS + 220 : -Infinity;

      for (const n of slides) {
        const padX = pres?.template === "freeform" ? EXPANDED_W / 2 : 340;
        const padY = pres?.template === "freeform" ? EXPANDED_H / 2 : 180;
        minX = Math.min(minX, n.x - padX);
        maxX = Math.max(maxX, n.x + padX);
        minY = Math.min(minY, n.y - padY);
        maxY = Math.max(maxY, n.y + padY);
      }
      const spanW = Math.max(1200, maxX - minX + 120);
      const spanH = Math.max(900, maxY - minY + 120);
      const fitScale = Math.min((w * 0.92) / spanW, (h * 0.9) / spanH, 0.85);
      return {
        cx: (minX + maxX) / 2,
        cy: (minY + maxY) / 2,
        scale: Math.max(0.18, fitScale),
        rotation: 0,
      };
    }

    const node = slides[activeIndex];
    const fitNodeScale = Math.min((w * 0.88) / EXPANDED_W, (h * 0.82) / EXPANDED_H);
    const scale = Math.max(0.42, Math.min(1.22, fitNodeScale));
    return {
      cx: node.x,
      cy: node.y,
      scale,
      rotation: 0,
    };
  }, [slides, activeIndex, vpSize.width, vpSize.height, isOrbitalStyle, pres?.template]);

  const effectiveScale = Math.max(0.14, Math.min(2.5, camera.scale * manualOffset.zoomMul));
  const translateX = vpSize.width / 2 - camera.cx * effectiveScale + manualOffset.x;
  const translateY = vpSize.height / 2 - camera.cy * effectiveScale + manualOffset.y;

  const onViewportMouseDown = (e: React.MouseEvent<HTMLDivElement>) => {
    if (e.button !== 0) return;
    const target = e.target as HTMLElement;
    if (target.closest("[data-prezi-node='true']")) return;
    panStateRef.current = {
      dragging: true,
      startX: e.clientX,
      startY: e.clientY,
      origX: manualOffset.x,
      origY: manualOffset.y,
    };
  };

  const onViewportMouseMove = (e: React.MouseEvent<HTMLDivElement>) => {
    if (nodeDragRef.current.nodeId && mode === "edit" && pres) {
      const dx = (e.clientX - nodeDragRef.current.startClientX) / effectiveScale;
      const dy = (e.clientY - nodeDragRef.current.startClientY) / effectiveScale;
      const targetId = nodeDragRef.current.nodeId;
      setPres((prev) => {
        if (!prev) return prev;
        return {
          ...prev,
          slides: prev.slides.map((s) =>
            s.id === targetId
              ? {
                  ...s,
                  x: Math.round(nodeDragRef.current.origX + dx),
                  y: Math.round(nodeDragRef.current.origY + dy),
                }
              : s
          ),
        };
      });
      setDirty(true);
      return;
    }

    if (!panStateRef.current.dragging) return;
    setManualOffset((prev) => ({
      ...prev,
      x: panStateRef.current.origX + (e.clientX - panStateRef.current.startX),
      y: panStateRef.current.origY + (e.clientY - panStateRef.current.startY),
    }));
  };

  const onViewportMouseUp = () => {
    panStateRef.current.dragging = false;
    nodeDragRef.current.nodeId = null;
  };

  const onViewportWheel = (e: React.WheelEvent<HTMLDivElement>) => {
    if (e.ctrlKey || mode === "edit" || activeIndex === -1) {
      e.preventDefault();
      const factor = e.deltaY < 0 ? 1.1 : 0.91;
      setManualOffset((prev) => ({
        ...prev,
        zoomMul: Math.max(0.4, Math.min(2.4, prev.zoomMul * factor)),
      }));
    }
  };

  const updatePresField = <K extends keyof PresentationFull>(field: K, value: PresentationFull[K]) => {
    setPres((prev) => (prev ? { ...prev, [field]: value } : prev));
    setDirty(true);
  };

  const updateActiveNode = (patch: Partial<PreziNode>) => {
    if (!pres || activeIndex < 0 || activeIndex >= pres.slides.length) return;
    setPres((prev) => {
      if (!prev) return prev;
      const next = [...prev.slides];
      next[activeIndex] = { ...next[activeIndex], ...patch };
      return { ...prev, slides: next };
    });
    setDirty(true);
  };

  const addNode = () => {
    if (!pres) return;
    const count = pres.slides.length;
    const newNode: PreziNode = {
      id: `node_${Date.now().toString(36)}`,
      shortLabel: `Etapa ${count + 1}`,
      tag: `ESTAÇÃO ${String(count + 1).padStart(2, "0")}`,
      title: "Nova Estação",
      subtitle: "Descreva a mensagem principal deste ponto da apresentação.",
      bullets: ["Destaque principal 1", "Destaque principal 2"],
      accent: STATION_COLORS[count % STATION_COLORS.length],
      x: CENTER_X + 600,
      y: CENTER_Y,
      scale: 1,
      rotation: 0,
      imageUrl: "",
      speakerNote: "",
    };
    const nextSlides =
      pres.template === "freeform"
        ? [...pres.slides, newNode]
        : computeLayoutPositions([...pres.slides, newNode], pres.template);
    setPres({ ...pres, slides: nextSlides });
    setActiveIndex(nextSlides.length - 1);
    setDirty(true);
  };

  const removeActiveNode = () => {
    if (!pres || activeIndex < 0 || pres.slides.length <= 1) return;
    const filtered = pres.slides.filter((_, i) => i !== activeIndex);
    const nextSlides =
      pres.template === "freeform" ? filtered : computeLayoutPositions(filtered, pres.template);
    setPres({ ...pres, slides: nextSlides });
    setActiveIndex(Math.min(activeIndex, nextSlides.length - 1));
    setDirty(true);
  };

  const moveActiveNodeOrder = (dir: -1 | 1) => {
    if (!pres || activeIndex < 0) return;
    const targetIdx = activeIndex + dir;
    if (targetIdx < 0 || targetIdx >= pres.slides.length) return;
    const next = [...pres.slides];
    const [moved] = next.splice(activeIndex, 1);
    next.splice(targetIdx, 0, moved);
    const arranged =
      pres.template === "freeform" ? next : computeLayoutPositions(next, pres.template);
    setPres({ ...pres, slides: arranged });
    setActiveIndex(targetIdx);
    setDirty(true);
  };

  const handleSave = async () => {
    if (!pres) return;
    if (offlineMode) {
      flashNotice("Preview local: inicie o backend para salvar no Turso.");
      setDirty(false);
      return;
    }
    setSaving(true);
    try {
      const res = await api.adminUpdatePresentation(pres.id, {
        title: pres.title,
        description: pres.description,
        template: pres.template,
        theme: pres.theme,
        custom_bg: pres.custom_bg,
        show_logo: pres.show_logo,
        slides: pres.slides,
      });
      if (!res.ok) throw new Error(`HTTP ${res.status}`);
      const data = await res.json();
      if (data?.presentation) {
        setPres(data.presentation);
      }
      setDirty(false);
      flashNotice("Salvo no Turso!");
      setList((prev) =>
        prev.map((item) =>
          item.id === pres.id
            ? {
                ...item,
                title: pres.title,
                template: pres.template,
                theme: pres.theme,
                slides_count: pres.slides.length,
              }
            : item
        )
      );
    } catch {
      flashNotice("Erro ao salvar no Turso.");
    } finally {
      setSaving(false);
    }
  };

  const handleCreatePresentation = async () => {
    const title = newTitle.trim() || "Nova Apresentação Prospect-On";
    setCreating(true);
    const starterSlides = computeLayoutPositions(DEFAULT_STATIONS_RAW, newTemplate);
    try {
      if (offlineMode) {
        const localNew: PresentationFull = {
          id: `local_${Date.now()}`,
          title,
          description: "",
          template: newTemplate,
          theme: newTheme,
          custom_bg: newTheme === "dark" ? "#07080C" : "#FFFFFF",
          show_logo: true,
          slides: starterSlides,
          created_by: "local",
          created_at: new Date().toISOString(),
          updated_at: new Date().toISOString(),
        };
        setPres(localNew);
        setList((prev) => [{ ...localNew, slides_count: starterSlides.length }, ...prev]);
        setActiveIndex(-1);
        setShowNewModal(false);
        setNewTitle("");
        flashNotice("Criada em modo preview local!");
        return;
      }
      const res = await api.adminCreatePresentation({
        title,
        template: newTemplate,
        theme: newTheme,
        custom_bg: newTheme === "dark" ? "#07080C" : "#FFFFFF",
        show_logo: true,
        slides: starterSlides,
      });
      if (!res.ok) throw new Error("Falha ao criar");
      const data = await res.json();
      if (data?.presentation) {
        setPres(data.presentation);
        setList((prev) => [
          { ...data.presentation, slides_count: data.presentation.slides?.length || 0 },
          ...prev,
        ]);
        setActiveIndex(-1);
        setDirty(false);
        setShowNewModal(false);
        setNewTitle("");
        flashNotice("Apresentação criada no Turso!");
      }
    } catch {
      flashNotice("Erro ao criar apresentação.");
    } finally {
      setCreating(false);
    }
  };

  const handleDuplicate = async () => {
    if (!pres || offlineMode) return;
    try {
      const res = await api.adminDuplicatePresentation(pres.id);
      if (!res.ok) throw new Error("Falha");
      const data = await res.json();
      if (data?.presentation) {
        setPres(data.presentation);
        setList((prev) => [
          { ...data.presentation, slides_count: data.presentation.slides?.length || 0 },
          ...prev,
        ]);
        setActiveIndex(-1);
        flashNotice("Apresentação duplicada!");
      }
    } catch {
      flashNotice("Erro ao duplicar.");
    }
  };

  const handleDeletePresentation = async () => {
    if (!pres || offlineMode || list.length <= 1) return;
    if (!window.confirm(`Excluir "${pres.title}"?`)) return;
    try {
      await api.adminDeletePresentation(pres.id);
      const remaining = list.filter((i) => i.id !== pres.id);
      setList(remaining);
      if (remaining[0]) await loadPresentation(remaining[0].id);
      flashNotice("Apresentação excluída.");
    } catch {
      flashNotice("Erro ao excluir.");
    }
  };

  const handleImageUpload = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file || !pres || activeIndex < 0) return;
    setUploadingImage(true);
    try {
      if (offlineMode) {
        const reader = new FileReader();
        reader.onload = () => {
          updateActiveNode({ imageUrl: String(reader.result || "") });
          setUploadingImage(false);
        };
        reader.readAsDataURL(file);
        return;
      }
      const fd = new FormData();
      fd.append("file", file);
      const res = await api.adminUploadPresentationAsset(pres.id, fd);
      if (!res.ok) throw new Error("Falha");
      const data = await res.json();
      if (data?.asset?.data_url) {
        updateActiveNode({ imageUrl: data.asset.data_url });
        flashNotice("Imagem salva no Turso!");
      }
    } catch {
      flashNotice("Erro ao subir imagem.");
    } finally {
      setUploadingImage(false);
      if (fileInputRef.current) fileInputRef.current.value = "";
    }
  };

  const handleExportPdf = async () => {
    if (!pres || exportingPdf) return;
    setExportingPdf(true);
    setExportProgress("Preparando slides...");

    try {
      // Aguarda o container off-screen de impressão montar no DOM
      await new Promise<void>((resolve) =>
        requestAnimationFrame(() => requestAnimationFrame(() => resolve()))
      );

      const container = pdfDeckRef.current;
      if (!container) throw new Error("Container de PDF não encontrado.");

      // Garante que todas as imagens (locais ou base64) estejam carregadas antes da captura
      const imgs = Array.from(container.querySelectorAll("img"));
      await Promise.all(
        imgs.map(
          (img) =>
            new Promise<void>((resolve) => {
              if (img.complete && img.naturalWidth > 0) {
                resolve();
                return;
              }
              const done = () => resolve();
              img.addEventListener("load", done, { once: true });
              img.addEventListener("error", done, { once: true });
              setTimeout(done, 4000);
            })
        )
      );

      const slideElements = Array.from(
        container.querySelectorAll<HTMLDivElement>("[data-pdf-slide='true']")
      );
      if (slideElements.length === 0) throw new Error("Nenhum slide para exportar.");

      const html2canvas = (await import("html2canvas")).default;
      const { jsPDF } = await import("jspdf");

      // Formato Widescreen 16:9 (13.33" x 7.5" -> 338.67mm x 190.5mm)
      const pdf = new jsPDF({
        orientation: "landscape",
        unit: "mm",
        format: [338.67, 190.5],
        compress: true,
      });
      const pdfW = pdf.internal.pageSize.getWidth();
      const pdfH = pdf.internal.pageSize.getHeight();
      const currentBg = resolveBgColor(pres.theme, pres.custom_bg);

      for (let i = 0; i < slideElements.length; i++) {
        setExportProgress(`Slide ${i + 1}/${slideElements.length}`);
        const el = slideElements[i];
        const canvas = await html2canvas(el, {
          scale: 2,
          useCORS: true,
          allowTaint: true,
          backgroundColor: currentBg,
          width: 1280,
          height: 720,
          windowWidth: 1280,
          windowHeight: 720,
          logging: false,
        });

        const imgData = canvas.toDataURL("image/jpeg", 0.94);
        if (i > 0) pdf.addPage([338.67, 190.5], "landscape");
        pdf.addImage(imgData, "JPEG", 0, 0, pdfW, pdfH, undefined, "FAST");
      }

      const safeFileName = (pres.title || "Apresentacao_Prospect_On")
        .normalize("NFD")
        .replace(/[\u0300-\u036f]/g, "")
        .replace(/[^a-zA-Z0-9-_]+/g, "_")
        .replace(/^_+|_+$/g, "")
        .slice(0, 70);

      pdf.save(`${safeFileName || "Apresentacao_Prospect_On"}.pdf`);
      flashNotice("PDF baixado com sucesso!");
    } catch (err) {
      console.error("Erro ao exportar PDF:", err);
      flashNotice("Erro ao gerar o PDF da apresentação.");
    } finally {
      setExportingPdf(false);
      setExportProgress("");
    }
  };

  const bgColor = pres ? resolveBgColor(pres.theme, pres.custom_bg) : "#FFFFFF";
  const darkSurface = isDarkHex(bgColor);
  const activeNode = activeIndex >= 0 && activeIndex < slides.length ? slides[activeIndex] : null;

  // Curvas SVG da Jornada 360°
  const journeyPathD = useMemo(() => {
    if (pres?.template !== "journey" || slides.length < 2) return "";
    let d = `M ${slides[0].x} ${slides[0].y}`;
    for (let i = 1; i < slides.length; i++) {
      const p0 = slides[i - 1];
      const p1 = slides[i];
      const midX = (p0.x + p1.x) / 2;
      d += ` C ${midX} ${p0.y}, ${midX} ${p1.y}, ${p1.x} ${p1.y}`;
    }
    return d;
  }, [pres?.template, slides]);

  if (loading) {
    return (
      <div className="h-screen w-screen flex items-center justify-center bg-white text-slate-800 gap-3">
        <Loader2 className="animate-spin text-[#EF3333]" size={22} />
        <span className="text-sm font-medium">Carregando Prezi Studio...</span>
      </div>
    );
  }

  return (
    <div
      ref={stageRef}
      className="h-screen w-screen flex flex-col overflow-hidden transition-colors duration-500"
      style={{ backgroundColor: bgColor }}
    >
      {/* BARRA SUPERIOR DO STUDIO */}
      <header
        className={`shrink-0 z-30 flex flex-wrap items-center justify-between gap-2 px-4 py-2 border-b backdrop-blur-md transition-colors ${
          darkSurface
            ? "bg-[#07080C]/85 border-white/10 text-white"
            : "bg-white/95 border-slate-200 text-slate-900"
        }`}
      >
        <div className="flex items-center gap-2.5 min-w-0">
          {!isFullscreen && (
            <Link
              href="/admin"
              className={`h-8 px-2.5 rounded-lg text-xs font-semibold inline-flex items-center gap-1.5 border shrink-0 ${
                darkSurface
                  ? "border-white/15 bg-white/5 hover:bg-white/10 text-white/85"
                  : "border-slate-200 bg-slate-50 hover:bg-slate-100 text-slate-700"
              }`}
            >
              <ArrowLeft size={14} />
              Admin
            </Link>
          )}

          {pres?.show_logo && (
            <button
              type="button"
              onClick={() => goTo(-1)}
              className="cursor-pointer hover:opacity-90 shrink-0"
              title="Voltar à Visão Geral (M)"
            >
              <ProspectOnLogo darkSurface={darkSurface} active={activeIndex >= 0} />
            </button>
          )}

          {!isFullscreen && (
            <div className="flex items-center gap-1.5 min-w-0">
              <select
                value={pres?.id || ""}
                onChange={(e) => loadPresentation(e.target.value)}
                className={`h-8 max-w-[200px] rounded-lg px-2 text-xs font-semibold border outline-none cursor-pointer truncate ${
                  darkSurface
                    ? "bg-white/10 border-white/15 text-white"
                    : "bg-white border-slate-300 text-slate-800"
                }`}
              >
                {list.map((item) => (
                  <option key={item.id} value={item.id} className="text-slate-900 bg-white">
                    {item.title}
                  </option>
                ))}
              </select>

              <button
                type="button"
                onClick={() => setShowNewModal(true)}
                className="h-8 px-2.5 rounded-lg bg-[#EF3333] hover:bg-[#DC2626] text-white text-xs font-semibold inline-flex items-center gap-1 cursor-pointer shrink-0"
              >
                <Plus size={14} />
                Nova
              </button>

              {!offlineMode && (
                <>
                  <button
                    type="button"
                    onClick={handleDuplicate}
                    className={`h-8 w-8 rounded-lg border inline-flex items-center justify-center cursor-pointer shrink-0 ${
                      darkSurface
                        ? "border-white/15 bg-white/5 hover:bg-white/10 text-white/80"
                        : "border-slate-200 bg-white hover:bg-slate-100 text-slate-600"
                    }`}
                    title="Duplicar"
                  >
                    <Copy size={13} />
                  </button>
                  {list.length > 1 && (
                    <button
                      type="button"
                      onClick={handleDeletePresentation}
                      className={`h-8 w-8 rounded-lg border inline-flex items-center justify-center cursor-pointer shrink-0 ${
                        darkSurface
                          ? "border-white/15 bg-white/5 hover:bg-red-500/20 text-red-400"
                          : "border-slate-200 bg-white hover:bg-red-50 text-red-600"
                      }`}
                      title="Excluir"
                    >
                      <Trash2 size={13} />
                    </button>
                  )}
                </>
              )}
            </div>
          )}
        </div>

        {/* SELETOR VISÍVEL DE FORMAS DE APRESENTAÇÃO (1 CLIQUE!) */}
        {!isFullscreen && pres && (
          <div
            className={`inline-flex items-center gap-1 p-1 rounded-lg border ${
              darkSurface ? "border-white/15 bg-white/5" : "border-slate-200 bg-slate-100"
            }`}
            title="Trocar forma de apresentação"
          >
            {[
              { id: "orbital", label: "Brasil Orbital", icon: MapPin },
              { id: "globe", label: "Globo", icon: Globe2 },
              { id: "journey", label: "Jornada", icon: Route },
              { id: "freeform", label: "Livre", icon: Layers },
            ].map((tpl) => {
              const Icon = tpl.icon;
              const active = pres.template === tpl.id;
              return (
                <button
                  key={tpl.id}
                  type="button"
                  onClick={() => switchLayoutTemplate(tpl.id as PresentationTemplate)}
                  className={`h-6 px-2.5 rounded-md text-[11px] font-bold inline-flex items-center gap-1 cursor-pointer transition-all ${
                    active
                      ? "bg-[#EF3333] text-white shadow-sm"
                      : darkSurface
                      ? "text-white/75 hover:text-white"
                      : "text-slate-600 hover:text-slate-900"
                  }`}
                >
                  <Icon size={12} />
                  {tpl.label}
                </button>
              );
            })}
          </div>
        )}

        {/* Controles à direita: Fundo, Modo, Salvar, Tela Cheia */}
        <div className="flex items-center gap-1.5 flex-wrap">
          {notice && (
            <span className="text-[11px] font-semibold px-2.5 py-1 rounded-full bg-emerald-500/15 text-emerald-600 border border-emerald-500/30">
              {notice}
            </span>
          )}

          {!isFullscreen && pres && (
            <div
              className={`inline-flex items-center gap-1 p-1 rounded-lg border ${
                darkSurface ? "border-white/15 bg-white/5" : "border-slate-200 bg-slate-100"
              }`}
            >
              {[
                { id: "white", label: "Branco", dot: "#FFFFFF" },
                { id: "editorial", label: "Gelo", dot: "#E2E8F0" },
                { id: "dark", label: "Escuro", dot: "#07080C" },
              ].map((t) => (
                <button
                  key={t.id}
                  type="button"
                  onClick={() => updatePresField("theme", t.id as PresentationTheme)}
                  className={`h-6 px-2 rounded text-[11px] font-semibold inline-flex items-center gap-1 cursor-pointer ${
                    pres.theme === t.id
                      ? "bg-slate-900 text-white"
                      : darkSurface
                      ? "text-white/75"
                      : "text-slate-600"
                  }`}
                >
                  <span
                    className="w-2.5 h-2.5 rounded-full border border-black/20"
                    style={{ backgroundColor: t.dot }}
                  />
                  {t.label}
                </button>
              ))}
              <label className="h-6 px-1.5 rounded inline-flex items-center gap-1 cursor-pointer" title="Cor personalizada">
                <Palette size={12} />
                <input
                  type="color"
                  value={pres.custom_bg || "#FFFFFF"}
                  onChange={(e) => {
                    updatePresField("custom_bg", e.target.value);
                    updatePresField("theme", "custom");
                  }}
                  className="w-4 h-4 border-0 p-0 bg-transparent cursor-pointer"
                />
              </label>
            </div>
          )}

          {!isFullscreen && (
            <div
              className={`inline-flex p-0.5 rounded-lg border ${
                darkSurface ? "border-white/15 bg-white/5" : "border-slate-200 bg-slate-100"
              }`}
            >
              <button
                type="button"
                onClick={() => setMode("present")}
                className={`h-7 px-2.5 rounded-md text-xs font-semibold inline-flex items-center gap-1 cursor-pointer ${
                  mode === "present"
                    ? "bg-slate-900 text-white"
                    : darkSurface
                    ? "text-white/70"
                    : "text-slate-600"
                }`}
              >
                <Eye size={13} />
                Apresentar
              </button>
              <button
                type="button"
                onClick={() => {
                  setMode("edit");
                  if (activeIndex < 0 && slides.length > 0) goTo(0);
                }}
                className={`h-7 px-2.5 rounded-md text-xs font-semibold inline-flex items-center gap-1 cursor-pointer ${
                  mode === "edit"
                    ? "bg-[#EF3333] text-white"
                    : darkSurface
                    ? "text-white/70"
                    : "text-slate-600"
                }`}
              >
                <Edit3 size={13} />
                Editar
              </button>
            </div>
          )}

          {!isFullscreen && (
            <button
              type="button"
              onClick={handleSave}
              disabled={saving}
              className={`h-8 px-3 rounded-lg text-xs font-bold inline-flex items-center gap-1.5 cursor-pointer ${
                dirty
                  ? "bg-emerald-600 hover:bg-emerald-700 text-white"
                  : darkSurface
                  ? "bg-white/10 text-white/80"
                  : "bg-slate-100 text-slate-700"
              }`}
            >
              {saving ? <Loader2 size={13} className="animate-spin" /> : dirty ? <Save size={13} /> : <Check size={13} />}
              {saving ? "Salvando..." : dirty ? "Salvar" : "Salvo"}
            </button>
          )}

          {!isFullscreen && (
            <button
              type="button"
              onClick={handleExportPdf}
              disabled={exportingPdf || !pres}
              className={`h-8 px-3 rounded-lg text-xs font-bold inline-flex items-center gap-1.5 border cursor-pointer disabled:opacity-60 ${
                darkSurface
                  ? "border-white/15 bg-white/10 hover:bg-white/15 text-white"
                  : "border-slate-300 bg-white hover:bg-slate-100 text-slate-800 shadow-sm"
              }`}
              title="Baixar apresentação completa em PDF (16:9)"
            >
              {exportingPdf ? (
                <Loader2 size={13} className="animate-spin text-[#EF3333]" />
              ) : (
                <FileDown size={13} className="text-[#EF3333]" />
              )}
              <span>{exportingPdf ? exportProgress || "Gerando PDF..." : "Baixar PDF"}</span>
            </button>
          )}

          <button
            type="button"
            onClick={() => setShowNotes((v) => !v)}
            className={`h-8 px-2.5 rounded-lg text-xs font-semibold border cursor-pointer ${
              showNotes
                ? "border-[#EF3333] bg-[#EF3333]/10 text-[#EF3333]"
                : darkSurface
                ? "border-white/15 bg-white/5 text-white/80"
                : "border-slate-200 bg-white text-slate-600"
            }`}
          >
            Notas
          </button>

          <button
            type="button"
            onClick={toggleFullscreen}
            className="h-8 px-3 rounded-lg bg-[#EF3333] hover:bg-[#DC2626] text-white text-xs font-semibold inline-flex items-center gap-1.5 cursor-pointer shadow-sm"
            title="Tela Cheia (F)"
          >
            {isFullscreen ? <Minimize2 size={14} /> : <Maximize2 size={14} />}
            <span className="hidden sm:inline">{isFullscreen ? "Sair" : "Tela Cheia"}</span>
          </button>
        </div>
      </header>

      {/* CORPO PRINCIPAL */}
      <div className="flex-1 min-h-0 flex relative overflow-hidden">
        <div
          ref={viewportRef}
          onMouseDown={onViewportMouseDown}
          onMouseMove={onViewportMouseMove}
          onMouseUp={onViewportMouseUp}
          onMouseLeave={onViewportMouseUp}
          onWheel={onViewportWheel}
          className="flex-1 min-w-0 h-full relative overflow-hidden cursor-grab active:cursor-grabbing select-none"
        >
          {/* Textura suave de pontos */}
          <div
            className="absolute inset-0 pointer-events-none"
            style={{
              opacity: darkSurface ? 0.14 : 0.38,
              backgroundImage: darkSurface
                ? "radial-gradient(rgba(255,255,255,0.22) 1px, transparent 1px)"
                : "radial-gradient(rgba(15,23,42,0.13) 1px, transparent 1px)",
              backgroundSize: "34px 34px",
            }}
          />

          {/* MUNDO ESPACIAL PREZI */}
          <motion.div
            animate={{
              x: translateX,
              y: translateY,
              scale: effectiveScale,
              rotate: camera.rotation,
            }}
            transition={{ type: "spring", stiffness: 70, damping: 19, mass: 0.9 }}
            style={{ originX: 0, originY: 0, transformOrigin: "0 0" }}
            className="absolute top-0 left-0 w-[6200px] h-[3000px]"
          >
            {/* CAMADA SVG: ANEL ORBITAL COM SETAS (estilo referência) OU TRILHA DA JORNADA */}
            <svg
              className="absolute inset-0 w-full h-full pointer-events-none overflow-visible"
              width="6200"
              height="3000"
            >
              <defs>
                <marker
                  id="prezi-arrow"
                  markerWidth="10"
                  markerHeight="10"
                  refX="6"
                  refY="3"
                  orient="auto"
                >
                  <path
                    d="M0,0 L0,6 L7,3 z"
                    fill={darkSurface ? "#64748B" : "#94A3B8"}
                  />
                </marker>
              </defs>

              {isOrbitalStyle && (
                <>
                  {/* Anel principal espesso com setas direcionais */}
                  <circle
                    cx={CENTER_X}
                    cy={CENTER_Y}
                    r={ORBIT_RADIUS}
                    fill="none"
                    stroke={darkSurface ? "rgba(255,255,255,0.16)" : "rgba(100,116,139,0.32)"}
                    strokeWidth={7}
                  />
                  {/* Anel interno pontilhado elegante */}
                  <circle
                    cx={CENTER_X}
                    cy={CENTER_Y}
                    r={ORBIT_RADIUS - 140}
                    fill="none"
                    stroke={darkSurface ? "rgba(255,255,255,0.07)" : "rgba(148,163,184,0.22)"}
                    strokeWidth={2}
                    strokeDasharray="10 12"
                  />
                  {/* Setas direcionais entre as estações no anel */}
                  {slides.map((s, idx) => {
                    const next = slides[(idx + 1) % slides.length];
                    if (!next) return null;
                    const a1 = Math.atan2(s.y - CENTER_Y, s.x - CENTER_X);
                    const a2 = Math.atan2(next.y - CENTER_Y, next.x - CENTER_X);
                    let diff = a2 - a1;
                    if (diff < 0) diff += Math.PI * 2;
                    const mid = a1 + diff * 0.5;
                    const ax = CENTER_X + Math.cos(mid) * ORBIT_RADIUS;
                    const ay = CENTER_Y + Math.sin(mid) * ORBIT_RADIUS;
                    const tx = ax - Math.sin(mid) * 28;
                    const ty = ay + Math.cos(mid) * 28;
                    return (
                      <line
                        key={`arrow-${s.id}`}
                        x1={ax - (tx - ax) * 0.4}
                        y1={ay - (ty - ay) * 0.4}
                        x2={tx}
                        y2={ty}
                        stroke={darkSurface ? "#94A3B8" : "#64748B"}
                        strokeWidth={5}
                        markerEnd="url(#prezi-arrow)"
                      />
                    );
                  })}
                </>
              )}

              {pres?.template === "journey" && journeyPathD && (
                <path
                  d={journeyPathD}
                  fill="none"
                  stroke={darkSurface ? "rgba(255,255,255,0.2)" : "rgba(100,116,139,0.35)"}
                  strokeWidth={8}
                  strokeDasharray="16 12"
                />
              )}
            </svg>

            {/* PEÇA CENTRAL PROTAGONISTA: MAPA DO BRASIL OU GLOBO */}
            {isOrbitalStyle && (
              <CenterVisualHero
                mode={pres.template === "globe" ? "globe" : "orbital"}
                darkSurface={darkSurface}
                stationsCount={slides.length}
                onStart={() => goTo(0)}
              />
            )}

            {/* ESTAÇÕES NO ESPAÇO: BOLHAS NUMERADAS NA VISÃO GERAL -> CARD EXECUTIVO RICO NO ZOOM-IN */}
            {slides.map((node, idx) => {
              const isSelected = activeIndex === idx;
              const isExpanded = isSelected || pres?.template === "freeform";
              const Icon = getStationIcon(node, idx);
              const color = node.accent || STATION_COLORS[idx % STATION_COLORS.length];

              // Posiciona o rótulo da bolha pro lado de fora da órbita (esquerda ou direita)
              const labelOnLeft = isOrbitalStyle && node.x < CENTER_X - 40;
              const labelOnTop = isOrbitalStyle && Math.abs(node.x - CENTER_X) <= 40 && node.y < CENTER_Y;

              return (
                <div
                  key={node.id}
                  data-prezi-node="true"
                  onMouseDown={(e) => {
                    if (mode === "edit") {
                      e.stopPropagation();
                      goTo(idx);
                      nodeDragRef.current = {
                        nodeId: node.id,
                        startClientX: e.clientX,
                        startClientY: e.clientY,
                        origX: node.x,
                        origY: node.y,
                      };
                    }
                  }}
                  onClick={(e) => {
                    e.stopPropagation();
                    goTo(idx);
                  }}
                  style={{
                    left: node.x,
                    top: node.y,
                    zIndex: isSelected ? 40 : 20,
                  }}
                  className="absolute -translate-x-1/2 -translate-y-1/2"
                >
                  <AnimatePresence mode="wait">
                    {!isExpanded ? (
                      /* MODO VISÃO GERAL: MEDALHÃO CIRCULAR NUMERADO + RÓTULO INFOGRÁFICO (estilo referência!) */
                      <motion.div
                        key="bubble"
                        initial={{ scale: 0.85, opacity: 0 }}
                        animate={{ scale: 1, opacity: activeIndex === -1 ? 1 : 0.45 }}
                        exit={{ scale: 0.9, opacity: 0 }}
                        whileHover={{ scale: 1.08 }}
                        className="relative flex items-center justify-center cursor-pointer group"
                      >
                        {/* Círculo principal colorido com ícone grande */}
                        <div
                          style={{
                            width: BUBBLE_SIZE,
                            height: BUBBLE_SIZE,
                            backgroundColor: color,
                            boxShadow: `0 16px 38px ${color}45`,
                          }}
                          className="rounded-full border-[6px] border-white flex flex-col items-center justify-center text-white relative"
                        >
                          <Icon size={36} strokeWidth={2.2} />
                          {/* Badge numérico (1, 2, 3...) */}
                          <span
                            className="absolute -top-3 -right-3 w-11 h-11 rounded-full bg-white text-slate-900 font-black text-xl flex items-center justify-center shadow-lg border-4"
                            style={{ borderColor: color }}
                          >
                            {idx + 1}
                          </span>
                        </div>

                        {/* Rótulo Infográfico posicionado para fora do anel */}
                        <div
                          className={`absolute w-[250px] pointer-events-none ${
                            labelOnTop
                              ? "bottom-[128px] left-1/2 -translate-x-1/2 text-center"
                              : labelOnLeft
                              ? "right-[132px] top-1/2 -translate-y-1/2 text-right"
                              : "left-[132px] top-1/2 -translate-y-1/2 text-left"
                          }`}
                        >
                          <div
                            className="text-[11px] font-black uppercase tracking-wider"
                            style={{ color }}
                          >
                            {String(idx + 1).padStart(2, "0")} · {node.shortLabel}
                          </div>
                          <div
                            className={`text-lg font-black leading-tight mt-0.5 ${
                              darkSurface ? "text-white" : "text-slate-900"
                            }`}
                          >
                            {node.title}
                          </div>
                          {/* Mini barras decorativas de infográfico */}
                          <div
                            className={`mt-2 inline-flex items-end gap-1 h-4 ${
                              labelOnLeft ? "justify-end" : "justify-start"
                            }`}
                          >
                            {[45, 75, 55, 100].map((bh, bi) => (
                              <span
                                key={bi}
                                className="w-2 rounded-t"
                                style={{
                                  height: `${bh}%`,
                                  backgroundColor: bi === 3 ? color : darkSurface ? "#334155" : "#CBD5E1",
                                }}
                              />
                            ))}
                          </div>
                        </div>
                      </motion.div>
                    ) : (
                      /* MODO ZOOM-IN (OU CANVAS LIVRE): CARD EXECUTIVO RICO + INFOGRÁFICO / IMAGEM */
                      <motion.div
                        key="expanded"
                        initial={{ scale: 0.72, opacity: 0 }}
                        animate={{ scale: 1, opacity: 1 }}
                        exit={{ scale: 0.85, opacity: 0 }}
                        transition={{ type: "spring", stiffness: 160, damping: 22 }}
                        style={{
                          width: EXPANDED_W,
                          minHeight: EXPANDED_H,
                          borderColor: color,
                        }}
                        className={`rounded-3xl border-2 p-8 flex flex-col justify-between shadow-2xl ${
                          mode === "edit" ? "cursor-move" : "cursor-default"
                        } ${
                          darkSurface
                            ? "bg-[#0E1118] text-white"
                            : "bg-white text-slate-900"
                        }`}
                      >
                        {/* Cabeçalho */}
                        <div className="flex items-start justify-between gap-4">
                          <div className="flex items-center gap-3.5">
                            <div
                              style={{ backgroundColor: color }}
                              className="w-12 h-12 rounded-2xl text-white flex items-center justify-center shrink-0 shadow-md"
                            >
                              <Icon size={24} />
                            </div>
                            <div>
                              <span
                                className="text-xs font-extrabold uppercase tracking-wider"
                                style={{ color }}
                              >
                                {node.tag}
                              </span>
                              <h2 className="text-2xl sm:text-3xl font-black tracking-tight leading-tight">
                                {node.title}
                              </h2>
                            </div>
                          </div>
                          <span
                            className="shrink-0 w-10 h-10 rounded-full font-black text-base flex items-center justify-center text-white shadow"
                            style={{ backgroundColor: color }}
                          >
                            {idx + 1}
                          </span>
                        </div>

                        {node.subtitle && (
                          <p
                            className={`text-sm sm:text-base mt-3 leading-relaxed ${
                              darkSurface ? "text-white/75" : "text-slate-600"
                            }`}
                          >
                            {node.subtitle}
                          </p>
                        )}

                        {/* Grid 2 Colunas: Bullets à esquerda + Imagem ou Infográfico Interativo à direita */}
                        <div className="mt-5 grid grid-cols-12 gap-5 items-center">
                          <ul className="col-span-7 space-y-2.5">
                            {(node.bullets || []).map((b, bi) => (
                              <li
                                key={`${node.id}-b-${bi}`}
                                className={`flex items-start gap-2.5 text-sm font-medium rounded-xl px-3.5 py-2.5 border ${
                                  darkSurface
                                    ? "bg-white/[0.04] border-white/10 text-white/90"
                                    : "bg-slate-50 border-slate-200/80 text-slate-800"
                                }`}
                              >
                                <span
                                  className="w-2 h-2 rounded-full mt-1.5 shrink-0"
                                  style={{ backgroundColor: color }}
                                />
                                <span>{b}</span>
                              </li>
                            ))}
                          </ul>

                          <div className="col-span-5">
                            {node.imageUrl ? (
                              <div className="rounded-2xl overflow-hidden border border-slate-200 bg-white shadow-sm p-1">
                                {/* eslint-disable-next-line @next/next/no-img-element */}
                                <img
                                  src={node.imageUrl}
                                  alt={node.title}
                                  className="w-full h-[235px] object-contain rounded-xl bg-white"
                                />
                              </div>
                            ) : (
                              <StationInfographic
                                node={node}
                                darkSurface={darkSurface}
                                stopLossActive={stopLossActive}
                                onToggleStopLoss={() => setStopLossActive((v) => !v)}
                              />
                            )}
                          </div>
                        </div>
                      </motion.div>
                    )}
                  </AnimatePresence>
                </div>
              );
            })}
          </motion.div>

          {/* Controles flutuantes de Zoom */}
          <div
            className={`absolute right-4 bottom-4 z-20 flex flex-col gap-1.5 p-1.5 rounded-xl border backdrop-blur-md ${
              darkSurface
                ? "bg-[#07080C]/80 border-white/15 text-white"
                : "bg-white/90 border-slate-200 text-slate-700 shadow-sm"
            }`}
          >
            <button
              type="button"
              onClick={() =>
                setManualOffset((p) => ({ ...p, zoomMul: Math.min(2.4, p.zoomMul * 1.18) }))
              }
              className="w-8 h-8 rounded-lg hover:bg-black/10 inline-flex items-center justify-center cursor-pointer"
              title="Aproximar zoom"
            >
              <ZoomIn size={15} />
            </button>
            <button
              type="button"
              onClick={() =>
                setManualOffset((p) => ({ ...p, zoomMul: Math.max(0.4, p.zoomMul * 0.85) }))
              }
              className="w-8 h-8 rounded-lg hover:bg-black/10 inline-flex items-center justify-center cursor-pointer"
              title="Afastar zoom"
            >
              <ZoomOut size={15} />
            </button>
            <button
              type="button"
              onClick={() => goTo(-1)}
              className="w-8 h-8 rounded-lg hover:bg-black/10 inline-flex items-center justify-center cursor-pointer"
              title="Visão Geral (M)"
            >
              <Grid size={15} />
            </button>
          </div>

          {showNotes && (
            <div
              className={`absolute left-4 bottom-4 right-16 max-w-2xl z-20 rounded-xl border px-4 py-3 text-xs backdrop-blur-md flex items-start gap-2.5 ${
                darkSurface
                  ? "bg-[#07080C]/90 border-white/15 text-white/85"
                  : "bg-white/95 border-slate-200 text-slate-700 shadow-md"
              }`}
            >
              <Sparkles size={15} className="text-[#EF3333] shrink-0 mt-0.5" />
              <div>
                <strong>
                  Dica de fala ({activeNode ? activeNode.shortLabel : "Visão Geral"}):
                </strong>{" "}
                {activeNode?.speakerNote ||
                  "Clique em qualquer círculo numerado (1 a 8) ou no botão Iniciar para a câmera voar até a estação."}
              </div>
            </div>
          )}
        </div>

        {/* PAINEL LATERAL ENXUTO DO MODO EDITOR */}
        {mode === "edit" && !isFullscreen && pres && (
          <aside className="w-[330px] shrink-0 h-full bg-white text-slate-900 border-l border-slate-200 flex flex-col overflow-hidden z-20">
            <div className="px-4 py-3 border-b border-slate-200 flex items-center justify-between">
              <div>
                <div className="text-xs font-extrabold uppercase tracking-wider text-[#EF3333]">
                  Editor Simples
                </div>
                <div className="text-[11px] text-slate-500">Edite textos, imagens e ordem</div>
              </div>
              <button
                type="button"
                onClick={addNode}
                className="h-7 px-2.5 rounded-lg bg-[#EF3333] hover:bg-[#DC2626] text-white text-xs font-semibold inline-flex items-center gap-1 cursor-pointer"
              >
                <Plus size={13} />
                Etapa
              </button>
            </div>

            <div className="flex-1 overflow-y-auto p-4 space-y-4">
              <div className="space-y-2.5 pb-3 border-b border-slate-200">
                <label className="block">
                  <span className="text-[11px] font-bold uppercase text-slate-500">
                    Título da Apresentação
                  </span>
                  <input
                    type="text"
                    value={pres.title}
                    onChange={(e) => updatePresField("title", e.target.value)}
                    className="mt-1 w-full h-8 px-2.5 rounded-lg border border-slate-300 text-xs font-medium outline-none focus:border-[#EF3333]"
                  />
                </label>
                <label className="inline-flex items-center gap-2 cursor-pointer">
                  <input
                    type="checkbox"
                    checked={pres.show_logo}
                    onChange={(e) => updatePresField("show_logo", e.target.checked)}
                    className="rounded accent-[#EF3333]"
                  />
                  <span className="text-xs font-semibold text-slate-700">Exibir Logo Prospect-On</span>
                </label>
              </div>

              {activeNode ? (
                <div className="space-y-3">
                  <div className="flex items-center justify-between">
                    <span className="text-xs font-extrabold text-slate-800">
                      Estação {activeIndex + 1} de {slides.length}
                    </span>
                    <div className="flex items-center gap-1">
                      <button
                        type="button"
                        onClick={() => moveActiveNodeOrder(-1)}
                        disabled={activeIndex === 0}
                        className="h-7 w-7 rounded border border-slate-200 hover:bg-slate-100 disabled:opacity-30 inline-flex items-center justify-center cursor-pointer"
                      >
                        <MoveUp size={13} />
                      </button>
                      <button
                        type="button"
                        onClick={() => moveActiveNodeOrder(1)}
                        disabled={activeIndex === slides.length - 1}
                        className="h-7 w-7 rounded border border-slate-200 hover:bg-slate-100 disabled:opacity-30 inline-flex items-center justify-center cursor-pointer"
                      >
                        <MoveDown size={13} />
                      </button>
                      <button
                        type="button"
                        onClick={removeActiveNode}
                        disabled={slides.length <= 1}
                        className="h-7 w-7 rounded border border-red-200 text-red-600 hover:bg-red-50 disabled:opacity-30 inline-flex items-center justify-center cursor-pointer"
                      >
                        <Trash2 size={13} />
                      </button>
                    </div>
                  </div>

                  <div className="grid grid-cols-2 gap-2">
                    <label className="block">
                      <span className="text-[11px] font-bold text-slate-500">Nome curto</span>
                      <input
                        type="text"
                        value={activeNode.shortLabel}
                        onChange={(e) => updateActiveNode({ shortLabel: e.target.value })}
                        className="mt-1 w-full h-8 px-2.5 rounded-lg border border-slate-300 text-xs outline-none focus:border-[#EF3333]"
                      />
                    </label>
                    <label className="block">
                      <span className="text-[11px] font-bold text-slate-500">Cor da estação</span>
                      <div className="mt-1 flex items-center gap-1.5">
                        <input
                          type="color"
                          value={activeNode.accent || "#EF3333"}
                          onChange={(e) => updateActiveNode({ accent: e.target.value })}
                          className="h-8 w-10 rounded border border-slate-300 cursor-pointer"
                        />
                        <input
                          type="text"
                          value={activeNode.accent || "#EF3333"}
                          onChange={(e) => updateActiveNode({ accent: e.target.value })}
                          className="flex-1 h-8 px-2 rounded-lg border border-slate-300 text-xs font-mono"
                        />
                      </div>
                    </label>
                  </div>

                  <label className="block">
                    <span className="text-[11px] font-bold text-slate-500">Título</span>
                    <input
                      type="text"
                      value={activeNode.title}
                      onChange={(e) => updateActiveNode({ title: e.target.value })}
                      className="mt-1 w-full h-8 px-2.5 rounded-lg border border-slate-300 text-xs font-semibold outline-none focus:border-[#EF3333]"
                    />
                  </label>

                  <label className="block">
                    <span className="text-[11px] font-bold text-slate-500">Subtítulo</span>
                    <textarea
                      rows={2}
                      value={activeNode.subtitle}
                      onChange={(e) => updateActiveNode({ subtitle: e.target.value })}
                      className="mt-1 w-full px-2.5 py-1.5 rounded-lg border border-slate-300 text-xs outline-none focus:border-[#EF3333]"
                    />
                  </label>

                  <label className="block">
                    <span className="text-[11px] font-bold text-slate-500">
                      Bullets (1 por linha)
                    </span>
                    <textarea
                      rows={4}
                      value={(activeNode.bullets || []).join("\n")}
                      onChange={(e) =>
                        updateActiveNode({
                          bullets: e.target.value
                            .split("\n")
                            .map((s) => s.trim())
                            .filter(Boolean),
                        })
                      }
                      className="mt-1 w-full px-2.5 py-1.5 rounded-lg border border-slate-300 text-xs outline-none focus:border-[#EF3333]"
                    />
                  </label>

                  <div className="space-y-1.5">
                    <span className="text-[11px] font-bold text-slate-500 block">
                      Imagem customizada (substitui o infográfico)
                    </span>
                    <input
                      ref={fileInputRef}
                      type="file"
                      accept="image/*"
                      onChange={handleImageUpload}
                      className="hidden"
                    />
                    <div className="flex items-center gap-2">
                      <button
                        type="button"
                        onClick={() => fileInputRef.current?.click()}
                        disabled={uploadingImage}
                        className="flex-1 h-8 px-3 rounded-lg border border-slate-300 hover:bg-slate-50 text-xs font-semibold inline-flex items-center justify-center gap-1.5 cursor-pointer"
                      >
                        {uploadingImage ? (
                          <Loader2 size={13} className="animate-spin" />
                        ) : (
                          <ImagePlus size={13} />
                        )}
                        {activeNode.imageUrl ? "Trocar imagem" : "Subir imagem"}
                      </button>
                      {activeNode.imageUrl && (
                        <button
                          type="button"
                          onClick={() => updateActiveNode({ imageUrl: "" })}
                          className="h-8 px-2.5 rounded-lg border border-red-200 text-red-600 hover:bg-red-50 text-xs font-semibold cursor-pointer"
                        >
                          Usar infográfico
                        </button>
                      )}
                    </div>
                  </div>

                  <label className="block">
                    <span className="text-[11px] font-bold text-slate-500">Nota do apresentador</span>
                    <textarea
                      rows={2}
                      value={activeNode.speakerNote || ""}
                      onChange={(e) => updateActiveNode({ speakerNote: e.target.value })}
                      className="mt-1 w-full px-2.5 py-1.5 rounded-lg border border-slate-300 text-xs outline-none focus:border-[#EF3333]"
                    />
                  </label>
                </div>
              ) : (
                <div className="rounded-xl bg-slate-50 border border-slate-200 p-4 text-xs text-slate-600 text-center space-y-1.5">
                  <p>Você está na Visão Geral.</p>
                  <p className="font-bold text-slate-800">
                    Clique em qualquer círculo numerado (1 a {slides.length}) para editar.
                  </p>
                </div>
              )}
            </div>
          </aside>
        )}
      </div>

      {/* BARRA INFERIOR DE NAVEGAÇÃO */}
      <footer
        className={`shrink-0 z-30 px-4 py-2.5 border-t backdrop-blur-md flex items-center justify-between gap-3 ${
          darkSurface
            ? "bg-[#07080C]/85 border-white/10 text-white"
            : "bg-white/95 border-slate-200 text-slate-800"
        }`}
      >
        <button
          type="button"
          onClick={goPrev}
          title="Anterior (← ou PageUp)"
          className={`h-9 px-3.5 rounded-lg text-xs font-semibold inline-flex items-center gap-1.5 cursor-pointer border shrink-0 ${
            darkSurface
              ? "border-white/15 bg-white/5 hover:bg-white/15 text-white"
              : "border-slate-200 bg-white hover:bg-slate-100 text-slate-700"
          }`}
        >
          <ArrowLeft size={14} />
          Anterior
        </button>

        <div className="flex items-center gap-1.5 overflow-x-auto no-scrollbar py-0.5">
          <button
            type="button"
            onClick={() => goTo(-1)}
            className={`px-3 py-1.5 rounded-lg text-xs font-bold whitespace-nowrap cursor-pointer inline-flex items-center gap-1.5 ${
              activeIndex === -1
                ? "bg-[#EF3333] text-white shadow-sm"
                : darkSurface
                ? "bg-white/5 text-white/75 hover:bg-white/15"
                : "bg-slate-100 text-slate-700 hover:bg-slate-200"
            }`}
          >
            <Grid size={12} />
            Visão Geral
          </button>
          {slides.map((s, idx) => (
            <button
              key={s.id}
              type="button"
              onClick={() => goTo(idx)}
              className={`px-3 py-1.5 rounded-lg text-xs font-semibold whitespace-nowrap cursor-pointer inline-flex items-center gap-1.5 ${
                activeIndex === idx
                  ? "text-white shadow-sm"
                  : darkSurface
                  ? "bg-white/5 text-white/70 hover:bg-white/15"
                  : "bg-slate-100 text-slate-600 hover:bg-slate-200"
              }`}
              style={
                activeIndex === idx
                  ? { backgroundColor: s.accent || "#EF3333" }
                  : undefined
              }
            >
              <span className="font-black">{idx + 1}.</span>
              {s.shortLabel}
            </button>
          ))}
        </div>

        <div className="flex items-center gap-2 shrink-0">
          <span className="hidden xl:inline text-[11px] opacity-55 font-medium">
            ← → navegar · 1–8 pular · M mapa · F tela cheia
          </span>
          <button
            type="button"
            onClick={goNext}
            title="Próxima (→, Espaço ou PageDown)"
            className="h-9 px-4 rounded-lg bg-[#EF3333] hover:bg-[#DC2626] text-white text-xs font-bold inline-flex items-center gap-1.5 cursor-pointer shadow-sm"
          >
            {activeIndex === -1 ? (
              <>
                <Play size={13} fill="currentColor" /> Iniciar
              </>
            ) : activeIndex === slides.length - 1 ? (
              <>
                <RefreshCw size={13} /> Visão Geral
              </>
            ) : (
              <>
                Prosseguir <ArrowRight size={14} />
              </>
            )}
          </button>
        </div>
      </footer>

      {/* MODAL NOVA APRESENTAÇÃO */}
      {showNewModal && (
        <div className="fixed inset-0 z-50 bg-black/50 backdrop-blur-sm flex items-center justify-center p-4">
          <div className="w-full max-w-md rounded-2xl bg-white text-slate-900 shadow-2xl border border-slate-200 p-6 space-y-5">
            <div className="flex items-center justify-between">
              <h3 className="text-base font-black">Nova Apresentação Prezi</h3>
              <button
                type="button"
                onClick={() => setShowNewModal(false)}
                className="w-7 h-7 rounded-lg hover:bg-slate-100 inline-flex items-center justify-center cursor-pointer"
              >
                <X size={16} />
              </button>
            </div>

            <div className="space-y-4">
              <label className="block">
                <span className="text-xs font-bold text-slate-600">Nome da apresentação</span>
                <input
                  type="text"
                  placeholder="Ex.: Proposta Comercial · Construtora Alpha"
                  value={newTitle}
                  onChange={(e) => setNewTitle(e.target.value)}
                  className="mt-1 w-full h-9 px-3 rounded-lg border border-slate-300 text-sm outline-none focus:border-[#EF3333]"
                />
              </label>

              <div>
                <span className="text-xs font-bold text-slate-600 block mb-1.5">
                  Forma de apresentação
                </span>
                <div className="grid grid-cols-2 gap-2">
                  {[
                    { id: "orbital", title: "Brasil Orbital", desc: "Mapa IBGE + anel 1..8" },
                    { id: "globe", title: "Globo Orbital", desc: "Planeta + Brasil destaque" },
                    { id: "journey", title: "Jornada 360°", desc: "Trilha sinuosa 1..8" },
                    { id: "freeform", title: "Canvas Livre", desc: "Blocos livres do zero" },
                  ].map((opt) => (
                    <button
                      key={opt.id}
                      type="button"
                      onClick={() => setNewTemplate(opt.id as PresentationTemplate)}
                      className={`p-3 rounded-xl border text-left cursor-pointer ${
                        newTemplate === opt.id
                          ? "border-[#EF3333] bg-[#EF3333]/5 ring-1 ring-[#EF3333]"
                          : "border-slate-200 hover:border-slate-300"
                      }`}
                    >
                      <div className="text-xs font-bold text-slate-900">{opt.title}</div>
                      <div className="text-[10px] text-slate-500 mt-0.5">{opt.desc}</div>
                    </button>
                  ))}
                </div>
              </div>

              <div>
                <span className="text-xs font-bold text-slate-600 block mb-1.5">Fundo inicial</span>
                <div className="grid grid-cols-3 gap-2">
                  {[
                    { id: "white", label: "Branco" },
                    { id: "editorial", label: "Gelo" },
                    { id: "dark", label: "Escuro" },
                  ].map((t) => (
                    <button
                      key={t.id}
                      type="button"
                      onClick={() => setNewTheme(t.id as PresentationTheme)}
                      className={`h-8 rounded-lg border text-xs font-semibold cursor-pointer ${
                        newTheme === t.id
                          ? "border-[#EF3333] bg-[#EF3333] text-white"
                          : "border-slate-200 text-slate-700"
                      }`}
                    >
                      {t.label}
                    </button>
                  ))}
                </div>
              </div>
            </div>

            <div className="flex justify-end gap-2 pt-2">
              <button
                type="button"
                onClick={() => setShowNewModal(false)}
                className="h-9 px-4 rounded-lg border border-slate-200 text-xs font-semibold text-slate-600 cursor-pointer"
              >
                Cancelar
              </button>
              <button
                type="button"
                onClick={handleCreatePresentation}
                disabled={creating}
                className="h-9 px-4 rounded-lg bg-[#EF3333] hover:bg-[#DC2626] text-white text-xs font-bold inline-flex items-center gap-1.5 cursor-pointer"
              >
                {creating && <Loader2 size={14} className="animate-spin" />}
                Criar Apresentação
              </button>
            </div>
          </div>
        </div>
      )}
      {/* DECK OFF-SCREEN 16:9 (1280x720) PARA EXPORTAÇÃO EM PDF */}
      {exportingPdf && pres && (
        <div
          ref={pdfDeckRef}
          aria-hidden="true"
          style={{
            position: "fixed",
            left: "-12000px",
            top: 0,
            width: 1280,
            pointerEvents: "none",
            zIndex: -1,
          }}
        >
          {/* SLIDE 1: CAPA / VISÃO GERAL */}
          <div
            data-pdf-slide="true"
            style={{
              width: 1280,
              height: 720,
              backgroundColor: bgColor,
            }}
            className={`relative overflow-hidden flex flex-col justify-between p-10 ${
              darkSurface ? "text-white" : "text-slate-900"
            }`}
          >
            {/* Textura de pontos */}
            <div
              className="absolute inset-0 pointer-events-none"
              style={{
                opacity: darkSurface ? 0.14 : 0.35,
                backgroundImage: darkSurface
                  ? "radial-gradient(rgba(255,255,255,0.22) 1px, transparent 1px)"
                  : "radial-gradient(rgba(15,23,42,0.13) 1px, transparent 1px)",
                backgroundSize: "34px 34px",
              }}
            />

            {/* Header da Capa */}
            <div className="relative z-10 flex items-center justify-between">
              <div>
                {pres.show_logo ? (
                  <ProspectOnLogo darkSurface={darkSurface} active={true} staticMode={true} />
                ) : (
                  <span className="text-sm font-black uppercase tracking-widest text-[#EF3333]">
                    Apresentação Executiva
                  </span>
                )}
              </div>
              <div
                className={`px-4 py-1.5 rounded-full text-xs font-extrabold uppercase tracking-wider border ${
                  darkSurface
                    ? "bg-white/5 border-white/15 text-white/80"
                    : "bg-white border-slate-200 text-slate-700 shadow-sm"
                }`}
              >
                Visão Geral · {slides.length} Estações
              </div>
            </div>

            {/* Corpo da Capa: Mapa/Globo à esquerda + Roteiro das Estações à direita */}
            <div className="relative z-10 grid grid-cols-12 gap-8 items-center flex-1 my-4">
              <div className="col-span-5 flex flex-col items-center justify-center text-center">
                <div
                  className={`relative w-[330px] h-[330px] rounded-full flex items-center justify-center ${
                    pres.template === "globe"
                      ? "shadow-[inset_-24px_-20px_45px_rgba(0,0,0,0.45),0_20px_50px_rgba(15,23,42,0.28)]"
                      : darkSurface
                      ? "bg-gradient-to-br from-[#121622] to-[#090B12] border border-white/10 shadow-2xl"
                      : "bg-gradient-to-br from-white via-slate-50 to-slate-100 border border-slate-200 shadow-xl"
                  }`}
                  style={
                    pres.template === "globe"
                      ? {
                          background: darkSurface
                            ? "radial-gradient(circle at 32% 28%, #334155 0%, #0F172A 55%, #020617 100%)"
                            : "radial-gradient(circle at 32% 28%, #475569 0%, #1E293B 55%, #0B0F19 100%)",
                        }
                      : undefined
                  }
                >
                  <svg viewBox="0 0 600 600" className="w-[245px] h-[245px]">
                    {BRAZIL_IBGE_STATES.map((st) => {
                      const isHot = HIGHLIGHT_UFS.has(st.uf);
                      const fill =
                        pres.template === "globe"
                          ? isHot
                            ? "#EF3333"
                            : "#FCA5A5"
                          : darkSurface
                          ? isHot
                            ? "#EF3333"
                            : "#1E293B"
                          : isHot
                          ? "#EF3333"
                          : "#CBD5E1";
                      return (
                        <path
                          key={`pdf-uf-${st.uf}`}
                          d={st.d}
                          fill={fill}
                          fillOpacity={isHot ? 0.92 : 0.82}
                          stroke={pres.template === "globe" || darkSurface ? "#0F172A" : "#FFFFFF"}
                          strokeWidth={2}
                        />
                      );
                    })}
                    {BRAZIL_IBGE_STATES.filter((s) =>
                      ["SP", "DF", "BA", "AM", "RS"].includes(s.uf)
                    ).map((st) => (
                      <g key={`pdf-pin-${st.uf}`}>
                        <circle cx={st.cx} cy={st.cy} r={14} fill="#EF3333" fillOpacity={0.28} />
                        <circle
                          cx={st.cx}
                          cy={st.cy}
                          r={5.5}
                          fill="#FFFFFF"
                          stroke="#EF3333"
                          strokeWidth={2.5}
                        />
                      </g>
                    ))}
                  </svg>

                  <div
                    className={`absolute -bottom-4 px-4 py-2 rounded-2xl border shadow-lg flex items-center gap-3 ${
                      darkSurface
                        ? "bg-[#0F131D] border-white/15 text-white"
                        : "bg-white border-slate-200 text-slate-900"
                    }`}
                  >
                    <div className="text-center">
                      <div className="text-sm font-black text-[#EF3333] leading-none">27 UFs</div>
                      <div className="text-[9px] font-bold opacity-60 mt-0.5">Brasil 100%</div>
                    </div>
                    <div className="w-px h-6 bg-current opacity-15" />
                    <div className="text-center">
                      <div className="text-sm font-black leading-none">16+ Fontes</div>
                      <div className="text-[9px] font-bold opacity-60 mt-0.5">PNCP & Estatais</div>
                    </div>
                    <div className="w-px h-6 bg-current opacity-15" />
                    <div className="text-center">
                      <div className="text-sm font-black leading-none">{slides.length} Etapas</div>
                      <div className="text-[9px] font-bold opacity-60 mt-0.5">Ciclo 360°</div>
                    </div>
                  </div>
                </div>
              </div>

              <div className="col-span-7 space-y-4">
                <div>
                  <div className="text-xs font-extrabold uppercase tracking-widest text-[#EF3333]">
                    Mapa da Apresentação
                  </div>
                  <h1 className="text-3xl font-black tracking-tight leading-tight mt-1">
                    {pres.title}
                  </h1>
                  {pres.description && (
                    <p
                      className={`text-sm mt-1.5 ${
                        darkSurface ? "text-white/70" : "text-slate-600"
                      }`}
                    >
                      {pres.description}
                    </p>
                  )}
                </div>

                <div className="grid grid-cols-2 gap-2.5">
                  {slides.map((node, idx) => {
                    const color = node.accent || STATION_COLORS[idx % STATION_COLORS.length];
                    const Icon = getStationIcon(node, idx);
                    return (
                      <div
                        key={`pdf-idx-${node.id}`}
                        className={`rounded-2xl border px-3.5 py-2.5 flex items-center gap-3 ${
                          darkSurface
                            ? "bg-[#0E1118]/90 border-white/10"
                            : "bg-white border-slate-200 shadow-sm"
                        }`}
                      >
                        <div
                          style={{ backgroundColor: color }}
                          className="w-9 h-9 rounded-xl text-white flex items-center justify-center shrink-0 font-black text-sm shadow"
                        >
                          <Icon size={17} />
                        </div>
                        <div className="min-w-0 flex-1">
                          <div
                            className="text-[10px] font-extrabold uppercase tracking-wider truncate"
                            style={{ color }}
                          >
                            {String(idx + 1).padStart(2, "0")} · {node.shortLabel}
                          </div>
                          <div className="text-xs font-bold leading-snug line-clamp-1">
                            {node.title}
                          </div>
                        </div>
                      </div>
                    );
                  })}
                </div>
              </div>
            </div>

            {/* Rodapé da Capa */}
            <div
              className={`relative z-10 flex items-center justify-between text-xs pt-3 border-t ${
                darkSurface
                  ? "border-white/10 text-white/55"
                  : "border-slate-200 text-slate-500"
              }`}
            >
              <span className="font-semibold">{pres.title}</span>
              <span className="font-bold">
                01 / {String(slides.length + 1).padStart(2, "0")}
              </span>
            </div>
          </div>

          {/* SLIDES 2..N+1: UMA PÁGINA WIDESCREEN POR ESTAÇÃO */}
          {slides.map((node, idx) => {
            const color = node.accent || STATION_COLORS[idx % STATION_COLORS.length];
            const Icon = getStationIcon(node, idx);
            const pageNum = String(idx + 2).padStart(2, "0");
            const totalPages = String(slides.length + 1).padStart(2, "0");

            return (
              <div
                key={`pdf-slide-${node.id}`}
                data-pdf-slide="true"
                style={{
                  width: 1280,
                  height: 720,
                  backgroundColor: bgColor,
                }}
                className={`relative overflow-hidden flex flex-col justify-between p-10 ${
                  darkSurface ? "text-white" : "text-slate-900"
                }`}
              >
                {/* Textura de pontos */}
                <div
                  className="absolute inset-0 pointer-events-none"
                  style={{
                    opacity: darkSurface ? 0.14 : 0.35,
                    backgroundImage: darkSurface
                      ? "radial-gradient(rgba(255,255,255,0.22) 1px, transparent 1px)"
                      : "radial-gradient(rgba(15,23,42,0.13) 1px, transparent 1px)",
                    backgroundSize: "34px 34px",
                  }}
                />

                {/* Barra Superior do Slide */}
                <div className="relative z-10 flex items-center justify-between">
                  <div>
                    {pres.show_logo ? (
                      <ProspectOnLogo darkSurface={darkSurface} active={true} staticMode={true} />
                    ) : (
                      <span className="text-sm font-bold opacity-75">{pres.title}</span>
                    )}
                  </div>
                  <div className="flex items-center gap-2">
                    <span
                      style={{ backgroundColor: color }}
                      className="px-3.5 py-1 rounded-full text-xs font-extrabold text-white shadow-sm"
                    >
                      Estação {String(idx + 1).padStart(2, "0")} de{" "}
                      {String(slides.length).padStart(2, "0")}
                    </span>
                  </div>
                </div>

                {/* Card Executivo Centralizado */}
                <div className="relative z-10 flex-1 flex items-center justify-center my-4">
                  <div
                    style={{ borderColor: color }}
                    className={`w-full rounded-3xl border-2 p-8 flex flex-col justify-between shadow-xl ${
                      darkSurface
                        ? "bg-[#0E1118] text-white"
                        : "bg-white text-slate-900"
                    }`}
                  >
                    <div className="flex items-start justify-between gap-4">
                      <div className="flex items-center gap-4">
                        <div
                          style={{ backgroundColor: color }}
                          className="w-14 h-14 rounded-2xl text-white flex items-center justify-center shrink-0 shadow-md"
                        >
                          <Icon size={28} />
                        </div>
                        <div>
                          <span
                            className="text-xs font-extrabold uppercase tracking-wider"
                            style={{ color }}
                          >
                            {node.tag}
                          </span>
                          <h2 className="text-3xl font-black tracking-tight leading-tight mt-0.5">
                            {node.title}
                          </h2>
                        </div>
                      </div>
                      <span
                        className="shrink-0 w-11 h-11 rounded-full font-black text-lg flex items-center justify-center text-white shadow"
                        style={{ backgroundColor: color }}
                      >
                        {idx + 1}
                      </span>
                    </div>

                    {node.subtitle && (
                      <p
                        className={`text-base mt-3 leading-relaxed ${
                          darkSurface ? "text-white/75" : "text-slate-600"
                        }`}
                      >
                        {node.subtitle}
                      </p>
                    )}

                    <div className="mt-6 grid grid-cols-12 gap-6 items-center">
                      <ul className="col-span-7 space-y-3">
                        {(node.bullets || []).map((b, bi) => (
                          <li
                            key={`pdf-${node.id}-b-${bi}`}
                            className={`flex items-start gap-3 text-base font-medium rounded-xl px-4 py-3 border ${
                              darkSurface
                                ? "bg-white/[0.04] border-white/10 text-white/90"
                                : "bg-slate-50 border-slate-200/80 text-slate-800"
                            }`}
                          >
                            <span
                              className="w-2.5 h-2.5 rounded-full mt-1.5 shrink-0"
                              style={{ backgroundColor: color }}
                            />
                            <span>{b}</span>
                          </li>
                        ))}
                      </ul>

                      <div className="col-span-5">
                        {node.imageUrl ? (
                          <div className="rounded-2xl overflow-hidden border border-slate-200 bg-white shadow-sm p-1.5">
                            {/* eslint-disable-next-line @next/next/no-img-element */}
                            <img
                              src={node.imageUrl}
                              alt={node.title}
                              crossOrigin="anonymous"
                              className="w-full h-[250px] object-contain rounded-xl bg-white"
                            />
                          </div>
                        ) : (
                          <StationInfographic
                            node={node}
                            darkSurface={darkSurface}
                            stopLossActive={stopLossActive}
                            onToggleStopLoss={() => {}}
                          />
                        )}
                      </div>
                    </div>

                    {showNotes && node.speakerNote && (
                      <div
                        className={`mt-5 rounded-xl border px-4 py-2.5 text-xs flex items-start gap-2 ${
                          darkSurface
                            ? "bg-white/5 border-white/10 text-white/75"
                            : "bg-slate-50 border-slate-200 text-slate-600"
                        }`}
                      >
                        <Sparkles size={14} className="text-[#EF3333] shrink-0 mt-0.5" />
                        <span>
                          <strong>Nota:</strong> {node.speakerNote}
                        </span>
                      </div>
                    )}
                  </div>
                </div>

                {/* Rodapé do Slide */}
                <div
                  className={`relative z-10 flex items-center justify-between text-xs pt-3 border-t ${
                    darkSurface
                      ? "border-white/10 text-white/55"
                      : "border-slate-200 text-slate-500"
                  }`}
                >
                  <span className="font-semibold">
                    {pres.title} · {node.shortLabel}
                  </span>
                  <span className="font-bold">
                    {pageNum} / {totalPages}
                  </span>
                </div>
              </div>
            );
          })}
        </div>
      )}
    </div>
  );
}
