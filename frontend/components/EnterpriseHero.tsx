"use client";

import React from "react";
import Link from "next/link";
import { motion } from "framer-motion";
import {
  ArrowRight,
  ChevronDown,
  FileCheck2,
  Mic,
  Search,
  ShieldCheck,
  Terminal,
} from "lucide-react";
import { CountUp, SpotlightCard } from "./ui/ReactBits";

const LIVE_FEED_ROWS = [
  {
    orgao: "Prefeitura de Hortolândia",
    uf: "SP",
    portal: "PNCP Oficial",
    objeto: "Execução de obra de construção civil · infraestrutura pública",
    valor: "R$ 8.664.787",
    sessao: "17/12 · 09:00",
    badge: "Aptidão 96%",
    badgeTone: "emerald",
  },
  {
    orgao: "Município de Santos",
    uf: "SP",
    portal: "Licitações-e BB",
    objeto: "Serviços técnicos especializados de publicidade institucional",
    valor: "R$ 9.214.000",
    sessao: "23/12 · 10:00",
    badge: "Art. 164 · 6d úteis",
    badgeTone: "zinc",
  },
  {
    orgao: "Município de Itaporanga",
    uf: "SP",
    portal: "BLL · PNCP",
    objeto: "Registro de preços para insumos e obras civis",
    valor: "R$ 6.570.978",
    sessao: "15/12 · 08:30",
    badge: "Dossiê A4 pronto",
    badgeTone: "crimson",
  },
] as const;

export default function EnterpriseHero() {
  return (
    <section className="relative min-h-[calc(100svh-64px)] flex flex-col justify-between overflow-hidden border-b border-hairline bg-[#FAFAFB] dark:bg-[#090A0D]">
      {/* Grade arquitetônica ultra-sutil (Hallmark Modern-Minimal: zero ruído) */}
      <div
        aria-hidden="true"
        className="pointer-events-none select-none absolute inset-0 opacity-[0.45] dark:opacity-[0.22]"
        style={{
          backgroundImage:
            "linear-gradient(to right, rgba(148,163,184,0.12) 1px, transparent 1px), linear-gradient(to bottom, rgba(148,163,184,0.12) 1px, transparent 1px)",
          backgroundSize: "64px 64px",
          maskImage:
            "radial-gradient(ellipse 85% 75% at 55% 40%, #000 30%, transparent 100%)",
          WebkitMaskImage:
            "radial-gradient(ellipse 85% 75% at 55% 40%, #000 30%, transparent 100%)",
        }}
      />

      {/* Único ponto de luz ambiente discreto no topo */}
      <div
        aria-hidden="true"
        className="pointer-events-none select-none absolute -top-40 left-[18%] w-[620px] h-[360px] rounded-full blur-[140px] opacity-15 dark:opacity-20"
        style={{
          background:
            "radial-gradient(circle, rgba(220,38,38,0.55) 0%, transparent 72%)",
        }}
      />

      {/* Conteúdo principal assimétrico 12 colunas */}
      <div className="relative z-10 flex-1 flex items-center">
        <div className="max-w-7xl w-full mx-auto px-4 sm:px-6 py-12 lg:py-16 grid grid-cols-1 lg:grid-cols-12 gap-12 lg:gap-10 items-center">
          {/* Coluna Esquerda: Tipografia cirúrgica, sem pílula genérica */}
          <motion.div
            initial={{ opacity: 0, y: 12 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.45, ease: [0.22, 1, 0.36, 1] }}
            className="lg:col-span-6 space-y-7"
          >
            <div className="flex items-center gap-3 text-[11px] font-mono uppercase tracking-[0.16em] text-ink-muted">
              <span className="w-6 h-px bg-brand" />
              <span>Radar Nacional · Lei nº 14.133/2021</span>
            </div>

            <h1
              className="text-4xl sm:text-5xl xl:text-[56px] font-bold tracking-[-0.035em] text-ink leading-[1.05]"
              style={{
                fontFamily:
                  "'Plus Jakarta Sans', 'Space Grotesk', var(--font-sans), sans-serif",
              }}
            >
              Inteligência em licitações{" "}
              <span className="text-ink-secondary dark:text-zinc-400">
                do edital ao lance vencedor
              </span>
              <span className="text-brand">.</span>
            </h1>

            <p className="text-[15.5px] sm:text-base text-ink-secondary leading-[1.65] max-w-xl">
              Varra 16+ portais oficiais em segundos, audite certidões e CNAEs no
              Cofre da Laura, gere dossiês A4 com citação literal de página e
              proteja sua margem com Stop-Loss e Reforma Tributária 2027.
            </p>

            {/* CTAs limpos */}
            <div className="space-y-2.5 pt-1">
              <div className="flex flex-wrap items-center gap-3">
                <Link
                  href="/boas-vindas"
                  className="h-11 px-6 rounded-lg bg-brand hover:bg-brand-hover text-white text-sm font-semibold inline-flex items-center gap-2 transition-colors shadow-[0_1px_2px_rgba(0,0,0,0.2),0_8px_24px_rgba(220,38,38,0.24)]"
                >
                  <span>Testar grátis por 15 dias</span>
                  <ArrowRight size={15} strokeWidth={2} />
                </Link>
                <Link
                  href="/login"
                  className="h-11 px-5 rounded-lg bg-transparent hover:bg-surface dark:hover:bg-white/[0.04] border border-hairline-strong dark:border-white/12 text-ink text-sm font-medium inline-flex items-center transition-colors"
                >
                  Entrar na plataforma
                </Link>
              </div>
              <p className="text-xs text-ink-muted">
                Sem cartão de crédito · Planos a partir de R$ 147/mês após o teste.
              </p>
            </div>

            {/* Faixa tipográfica de métricas (sem caixas genéricas) */}
            <div className="grid grid-cols-3 gap-6 pt-6 border-t border-hairline dark:border-white/[0.08] max-w-md">
              <div>
                <p className="text-2xl font-bold font-mono text-ink tabular-nums tracking-tight">
                  <CountUp to={16} suffix="+" />
                </p>
                <p className="text-[11px] text-ink-muted mt-0.5">
                  Portais oficiais
                </p>
              </div>
              <div className="border-l border-hairline dark:border-white/[0.08] pl-5">
                <p className="text-2xl font-bold font-mono text-ink tabular-nums tracking-tight">
                  <CountUp to={27} />
                </p>
                <p className="text-[11px] text-ink-muted mt-0.5">
                  UFs monitoradas
                </p>
              </div>
              <div className="border-l border-hairline dark:border-white/[0.08] pl-5">
                <p className="text-2xl font-bold font-mono text-ink tabular-nums tracking-tight">
                  <CountUp to={944} />
                </p>
                <p className="text-[11px] text-ink-muted mt-0.5">
                  Artigos Planalto
                </p>
              </div>
            </div>
          </motion.div>

          {/* Coluna Direita: Palco único de produto (Terminal do Oráculo ao vivo) */}
          <motion.div
            initial={{ opacity: 0, y: 16 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.55, delay: 0.1, ease: [0.22, 1, 0.36, 1] }}
            className="lg:col-span-6"
          >
            <SpotlightCard
              spotlightColor="rgba(255, 255, 255, 0.06)"
              className="rounded-xl border border-slate-200/90 dark:border-white/[0.1] bg-white dark:bg-[#0D1016] shadow-[0_24px_70px_rgba(0,0,0,0.12)] dark:shadow-[0_32px_90px_rgba(0,0,0,0.65)]"
            >
              {/* Barra superior estilo Linear/Palantir */}
              <div className="px-4 h-10 border-b border-hairline dark:border-white/[0.07] bg-surface/70 dark:bg-white/[0.02] flex items-center justify-between gap-3">
                <div className="flex items-center gap-2 text-[11px] font-mono text-ink-muted">
                  <Terminal size={13} className="text-brand-ink" />
                  <span className="text-ink font-medium">oraculo.prospect-on.com</span>
                </div>
                <div className="flex items-center gap-2 text-[10.5px] font-mono text-ink-muted">
                  <span className="w-1.5 h-1.5 rounded-full bg-emerald-500" />
                  <span>PNCP · PCP · DOU · OBSCURA</span>
                </div>
              </div>

              {/* Barra de comando do Oráculo */}
              <div className="p-4 border-b border-hairline dark:border-white/[0.06]">
                <div className="rounded-lg border border-hairline dark:border-white/[0.08] bg-canvas/80 dark:bg-[#080A0F] px-3.5 py-2.5 flex items-center justify-between gap-3">
                  <div className="flex items-center gap-2.5 min-w-0">
                    <Search size={14} className="text-brand-ink shrink-0" />
                    <span className="text-xs text-ink truncate">
                      &ldquo;Licitações abertas em SP acima de R$ 1M com aptidão verificada&rdquo;
                    </span>
                  </div>
                  <div className="flex items-center gap-1.5 shrink-0">
                    <span className="hidden sm:inline-flex items-center px-2 py-0.5 rounded bg-surface dark:bg-white/[0.05] border border-hairline dark:border-white/[0.08] text-[10px] font-mono text-ink-muted">
                      3 fontes
                    </span>
                    <span className="w-6 h-6 rounded-md bg-brand/10 text-brand-ink inline-flex items-center justify-center">
                      <Mic size={12} />
                    </span>
                  </div>
                </div>
              </div>

              {/* Lista de oportunidades reais estruturadas */}
              <div className="divide-y divide-hairline dark:divide-white/[0.06]">
                {LIVE_FEED_ROWS.map((row) => (
                  <div
                    key={row.orgao}
                    className="px-4 py-3.5 hover:bg-surface/60 dark:hover:bg-white/[0.02] transition-colors flex items-start justify-between gap-4"
                  >
                    <div className="min-w-0 space-y-1">
                      <div className="flex flex-wrap items-center gap-2">
                        <span className="text-xs font-semibold text-ink">
                          {row.orgao}
                        </span>
                        <span className="text-[10px] font-mono text-ink-muted">
                          {row.uf}
                        </span>
                        <span className="px-1.5 py-0.5 rounded bg-surface dark:bg-white/[0.05] border border-hairline dark:border-white/[0.08] text-[10px] font-mono text-ink-secondary">
                          {row.portal}
                        </span>
                      </div>
                      <p className="text-[11.5px] text-ink-secondary truncate max-w-[340px]">
                        {row.objeto}
                      </p>
                      <div className="flex items-center gap-3 text-[10.5px] font-mono text-ink-muted">
                        <span>Sessão {row.sessao}</span>
                        <span>·</span>
                        <span
                          className={
                            row.badgeTone === "emerald"
                              ? "text-emerald-500 font-medium"
                              : row.badgeTone === "crimson"
                              ? "text-brand-ink font-medium"
                              : "text-ink-secondary"
                          }
                        >
                          {row.badge}
                        </span>
                      </div>
                    </div>

                    <div className="text-right shrink-0">
                      <p className="text-xs font-mono font-semibold text-ink tabular-nums">
                        {row.valor}
                      </p>
                      <p className="text-[10px] text-ink-muted mt-0.5">Estimado</p>
                    </div>
                  </div>
                ))}
              </div>

              {/* Rodapé técnico do terminal (Laura + Stop-Loss + LC 214/2025) */}
              <div className="px-4 py-3 border-t border-hairline dark:border-white/[0.07] bg-surface/60 dark:bg-white/[0.02] flex flex-wrap items-center justify-between gap-2 text-[11px]">
                <span className="inline-flex items-center gap-1.5 text-ink-secondary">
                  <ShieldCheck size={13} className="text-emerald-500" />
                  <span>Cofre da Laura: 6/6 certidões válidas</span>
                </span>
                <span className="inline-flex items-center gap-1.5 font-mono text-ink-muted">
                  <FileCheck2 size={13} className="text-brand-ink" />
                  <span>Stop-Loss · LC 214/2025 OK</span>
                </span>
              </div>
            </SpotlightCard>
          </motion.div>
        </div>
      </div>

      {/* Rodapé discreto da Hero 100svh */}
      <div className="relative z-10 max-w-7xl w-full mx-auto px-4 sm:px-6 pb-5 flex items-center justify-between text-[11px] font-mono text-ink-muted">
        <span className="hidden sm:inline">
          DADOS OFICIAIS EM TEMPO REAL · ZERO INVENÇÃO
        </span>
        <a
          href="#vitrine"
          className="inline-flex items-center gap-1.5 hover:text-ink transition-colors mx-auto sm:mx-0"
        >
          <span>Explorar Ciclo 360º</span>
          <ChevronDown size={14} className="text-brand-ink" />
        </a>
      </div>
    </section>
  );
}
