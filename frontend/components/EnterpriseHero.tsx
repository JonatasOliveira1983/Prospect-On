"use client";

import React from "react";
import Link from "next/link";
import { motion } from "framer-motion";
import {
  ChevronRight,
  Lock,
  Radio,
  Search,
  ShieldCheck,
  Sparkles,
} from "lucide-react";

const PREVIEW_BIDS = [
  {
    orgao: "Pref. de Hortolândia · SP",
    portal: "PNCP",
    valor: "R$ 8,66M",
    tag: "Aptidão 96%",
  },
  {
    orgao: "Município de Santos · SP",
    portal: "Licitações-e",
    valor: "R$ 9,21M",
    tag: "Art. 164 OK",
  },
  {
    orgao: "Município de Itaporanga · SP",
    portal: "BLL · PNCP",
    valor: "R$ 6,57M",
    tag: "Dossiê A4",
  },
];

export default function EnterpriseHero() {
  return (
    <section className="relative min-h-[calc(100svh-64px)] flex flex-col justify-between overflow-hidden border-b border-white/[0.08] bg-[#FAFAFB] dark:bg-[#050507]">
      {/* Matriz de pontos luminosos nas laterais (estética pro.reactbits.dev) */}
      <div
        aria-hidden="true"
        className="pointer-events-none select-none absolute inset-0 opacity-35 dark:opacity-75"
        style={{
          backgroundImage:
            "radial-gradient(rgba(255,255,255,0.16) 1px, transparent 1px)",
          backgroundSize: "16px 16px",
          maskImage:
            "radial-gradient(ellipse 52% 62% at 50% 42%, transparent 25%, rgba(0,0,0,0.45) 70%, #000 100%)",
          WebkitMaskImage:
            "radial-gradient(ellipse 52% 62% at 50% 42%, transparent 25%, rgba(0,0,0,0.45) 70%, #000 100%)",
        }}
      />

      {/* Glow atmosférico sutil na lateral direita e atrás do palco inferior */}
      <div
        aria-hidden="true"
        className="pointer-events-none select-none absolute -top-24 right-[-10%] w-[560px] h-[560px] rounded-full blur-[160px] opacity-20 dark:opacity-30"
        style={{
          background:
            "radial-gradient(circle, rgba(220,38,38,0.55) 0%, rgba(127,29,29,0.2) 50%, transparent 75%)",
        }}
      />
      <div
        aria-hidden="true"
        className="pointer-events-none select-none absolute bottom-[-120px] left-1/2 -translate-x-1/2 w-[900px] h-[360px] rounded-full blur-[140px] opacity-20 dark:opacity-30"
        style={{
          background:
            "radial-gradient(circle, rgba(220,38,38,0.5) 0%, rgba(16,185,129,0.18) 55%, transparent 75%)",
        }}
      />

      {/* BLOCO SUPERIOR: Tipografia de alto impacto alinhada à esquerda (estilo pro.reactbits.dev) */}
      <div className="relative z-10 max-w-6xl w-full mx-auto px-5 sm:px-8 pt-12 sm:pt-16 lg:pt-20 pb-10">
        <motion.div
          initial={{ opacity: 0, y: 14 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.5, ease: [0.22, 1, 0.36, 1] }}
          className="max-w-3xl space-y-6"
        >
          {/* Micro-tag compacta estilo "New · 16+ Portais" */}
          <div className="inline-flex items-center gap-2 px-2.5 py-1 rounded-full bg-surface dark:bg-white/[0.06] border border-hairline dark:border-white/[0.1] text-[11px] font-medium text-ink-secondary">
            <span className="px-1.5 py-0.5 rounded-full bg-brand/15 text-brand-ink dark:text-red-400 font-semibold text-[10px]">
              v9.0
            </span>
            <span className="text-ink-muted dark:text-zinc-300">
              Ciclo 360º · Obscura JS + 16 Portais
            </span>
          </div>

          {/* Headline gigante de 2 linhas com cor de destaque vibrante */}
          <h1
            className="text-5xl sm:text-6xl lg:text-[72px] font-bold tracking-[-0.04em] leading-[0.98] text-ink dark:text-white"
            style={{
              fontFamily:
                "'Plus Jakarta Sans', 'Space Grotesk', var(--font-sans), sans-serif",
            }}
          >
            Licitações com IA.
            <span className="block mt-1 bg-gradient-to-r from-[#FF4D4D] via-[#EF4444] to-[#FB7185] bg-clip-text text-transparent">
              Vitória previsível.
            </span>
          </h1>

          {/* Subtítulo enxuto de 2 linhas */}
          <p className="text-base sm:text-[17px] text-ink-secondary dark:text-zinc-400 leading-[1.6] max-w-xl">
            Radar multi-portal em tempo real, auditoria automática de certidões no
            Cofre da Laura, dossiês A4 e trava Stop-Loss — tudo em uma única
            plataforma para vencer na Lei nº 14.133.
          </p>

          {/* Barra de ações estilo pro.reactbits.dev: botão branco sólido + link limpo + prova social */}
          <div className="flex flex-wrap items-center gap-5 pt-2">
            <Link
              href="/boas-vindas"
              className="h-11 px-6 rounded-lg bg-zinc-950 dark:bg-white hover:bg-zinc-800 dark:hover:bg-zinc-200 text-white dark:text-zinc-950 text-sm font-semibold inline-flex items-center gap-2 transition-all shadow-[0_0_24px_rgba(255,255,255,0.14)]"
            >
              <span>Testar 15 dias grátis</span>
            </Link>

            <a
              href="#vitrine"
              className="text-sm font-medium text-ink dark:text-zinc-200 hover:text-brand-ink dark:hover:text-white inline-flex items-center gap-1 transition-colors group"
            >
              <span>Explorar plataforma</span>
              <ChevronRight
                size={15}
                className="transition-transform group-hover:translate-x-0.5 text-ink-muted"
              />
            </a>

            <span className="hidden sm:inline-block h-4 w-px bg-hairline dark:bg-white/15" />

            <span className="text-xs text-ink-muted dark:text-zinc-500 font-medium">
              16+ portais · 27 UFs · 944 artigos Planalto
            </span>
          </div>
        </motion.div>
      </div>

      {/* PALCO INFERIOR LARGO (Browser Frame estilo pro.reactbits.dev ancorado na base da dobra) */}
      <motion.div
        initial={{ opacity: 0, y: 28 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.65, delay: 0.12, ease: [0.22, 1, 0.36, 1] }}
        className="relative z-10 max-w-6xl w-full mx-auto px-4 sm:px-8"
      >
        <div className="rounded-t-2xl border border-b-0 border-slate-200/90 dark:border-white/[0.12] bg-white/95 dark:bg-[#0B0C10]/95 backdrop-blur-xl shadow-[0_-10px_80px_rgba(0,0,0,0.55)] overflow-hidden">
          {/* Barra de endereço minimalista */}
          <div className="h-10 px-4 border-b border-hairline dark:border-white/[0.08] bg-surface/80 dark:bg-white/[0.02] flex items-center justify-between gap-4">
            <div className="flex items-center gap-1.5">
              <span className="w-2.5 h-2.5 rounded-full bg-zinc-300 dark:bg-white/15" />
              <span className="w-2.5 h-2.5 rounded-full bg-zinc-300 dark:bg-white/15" />
              <span className="w-2.5 h-2.5 rounded-full bg-zinc-300 dark:bg-white/15" />
            </div>

            <div className="inline-flex items-center gap-1.5 px-3 py-1 rounded-md bg-canvas/80 dark:bg-white/[0.04] border border-hairline dark:border-white/[0.06] text-[11px] font-mono text-ink-muted">
              <Lock size={10} className="text-emerald-500" />
              <span>app.prospect-on.com/oraculo</span>
            </div>

            <div className="hidden sm:flex items-center gap-1.5 text-[10.5px] font-mono text-emerald-500">
              <span className="w-1.5 h-1.5 rounded-full bg-emerald-500 animate-pulse" />
              <span>AO VIVO</span>
            </div>
          </div>

          {/* Interior do Palco: 3 módulos visuais dark-editorial lado a lado */}
          <div className="relative p-4 sm:p-6 grid grid-cols-1 md:grid-cols-12 gap-4 bg-[#07080B]">
            {/* Módulo 1: Radar Brasil 3D (arte dark-editorial) */}
            <div className="md:col-span-4 rounded-xl border border-white/[0.09] bg-[#0D0F14] overflow-hidden relative group min-h-[210px] flex flex-col justify-end">
              <img
                src="/blog/pncp-radar-ia.jpg"
                alt="Radar Nacional PNCP 3D"
                className="absolute inset-0 w-full h-full object-cover opacity-80 group-hover:scale-105 transition-transform duration-700"
              />
              <div className="absolute inset-0 bg-gradient-to-t from-[#07080B] via-[#07080B]/45 to-transparent" />
              <div className="relative z-10 p-4 space-y-1">
                <span className="inline-flex items-center gap-1.5 text-[10px] font-mono uppercase tracking-wider text-red-400">
                  <Radio size={11} />
                  Radar Multi-Portal
                </span>
                <p className="text-sm font-semibold text-white">
                  PNCP, Compras.gov, PCP &amp; DOU
                </p>
                <p className="text-[11px] text-zinc-400">
                  Busca por voz ou texto com relevância real e zero ruído.
                </p>
              </div>
            </div>

            {/* Módulo 2 (Central): Feed vivo do Oráculo */}
            <div className="md:col-span-5 rounded-xl border border-white/[0.09] bg-[#0D0F14] p-4 flex flex-col justify-between gap-3">
              <div className="flex items-center justify-between gap-2 pb-2.5 border-b border-white/[0.07]">
                <div className="inline-flex items-center gap-2 text-xs font-medium text-white">
                  <Sparkles size={13} className="text-red-400" />
                  <span>Oráculo Nacional · Resultados</span>
                </div>
                <span className="text-[10px] font-mono text-zinc-400 inline-flex items-center gap-1">
                  <Search size={10} /> SP · Abertas
                </span>
              </div>

              <div className="space-y-2">
                {PREVIEW_BIDS.map((b) => (
                  <div
                    key={b.orgao}
                    className="rounded-lg border border-white/[0.06] bg-white/[0.025] px-3 py-2 flex items-center justify-between gap-2"
                  >
                    <div className="min-w-0">
                      <p className="text-xs font-medium text-zinc-100 truncate">
                        {b.orgao}
                      </p>
                      <p className="text-[10px] font-mono text-zinc-400">
                        {b.portal} · <span className="text-emerald-400">{b.tag}</span>
                      </p>
                    </div>
                    <span className="text-xs font-mono font-semibold text-white shrink-0">
                      {b.valor}
                    </span>
                  </div>
                ))}
              </div>
            </div>

            {/* Módulo 3: Cofre da Laura 3D (arte dark-editorial) */}
            <div className="md:col-span-3 rounded-xl border border-white/[0.09] bg-[#0D0F14] overflow-hidden relative group min-h-[210px] flex flex-col justify-end">
              <img
                src="/blog/habilitacao-cofre.jpg"
                alt="Cofre da Laura 3D"
                className="absolute inset-0 w-full h-full object-cover opacity-80 group-hover:scale-105 transition-transform duration-700"
              />
              <div className="absolute inset-0 bg-gradient-to-t from-[#07080B] via-[#07080B]/45 to-transparent" />
              <div className="relative z-10 p-4 space-y-1">
                <span className="inline-flex items-center gap-1.5 text-[10px] font-mono uppercase tracking-wider text-emerald-400">
                  <ShieldCheck size={11} />
                  Cofre da Laura
                </span>
                <p className="text-sm font-semibold text-white">
                  Habilitação &amp; Stop-Loss
                </p>
                <p className="text-[11px] text-zinc-400">
                  Certidões, CNAEs e margem 2027 auditados na hora.
                </p>
              </div>
            </div>

            {/* Fade suave na base do browser frame (exatamente como pro.reactbits.dev) */}
            <div
              aria-hidden="true"
              className="pointer-events-none absolute inset-x-0 bottom-0 h-14 bg-gradient-to-t from-[#050507] to-transparent z-20"
            />
          </div>
        </div>
      </motion.div>
    </section>
  );
}
