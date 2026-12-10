"use client";

import React from "react";
import Link from "next/link";
import { ArrowRight, BookOpen, CheckCircle2, FileText, Scale } from "lucide-react";
import { IconDrLi } from "../../../components/ProspectIcons";

export default function DrLiCentralPage() {
  return (
    <div className="max-w-5xl mx-auto px-4 sm:px-6 py-10 space-y-8">
      <div className="rounded-2xl border border-emerald-500/30 bg-elevated p-8 space-y-6 shadow-lg">
        <div className="flex flex-wrap items-center justify-between gap-4">
          <div className="flex items-center gap-3.5">
            <IconDrLi size={46} />
            <div>
              <span className="inline-flex items-center gap-1 px-2.5 py-0.5 rounded-full bg-emerald-500/15 text-emerald-700 dark:text-emerald-300 text-[11px] font-semibold">
                Liberado no Teste Grátis de 15 Dias
              </span>
              <h1 className="text-2xl font-semibold text-ink mt-1">
                Dr. Li · Edital, Dossiê A4 &amp; Lei nº 14.133/2021
              </h1>
            </div>
          </div>
          <Link
            href="/captacao-oportunidades?tab=search"
            className="h-10 px-5 rounded-lg bg-brand hover:bg-brand-hover text-white text-xs font-semibold inline-flex items-center gap-2"
          >
            <span>Analisar Edital Agora</span>
            <ArrowRight size={14} />
          </Link>
        </div>

        <p className="text-sm text-ink-secondary leading-relaxed">
          O Dr. Li lê o PDF completo do edital direto da fonte oficial, responde perguntas com citação exata da página e gera minutas de Esclarecimento, Impugnação (Art. 164) e Recurso Administrativo.
        </p>

        <div className="grid grid-cols-1 md:grid-cols-3 gap-4 text-xs">
          <div className="p-4 rounded-xl border border-hairline bg-surface space-y-2">
            <FileText size={18} className="text-brand-ink" />
            <p className="font-semibold text-ink">Dossiê Executivo A4</p>
            <p className="text-ink-secondary">Resumo estruturado com valor estimado, modalidade, sessão e requisitos de habilitação.</p>
          </div>
          <div className="p-4 rounded-xl border border-hairline bg-surface space-y-2">
            <Scale size={18} className="text-brand-ink" />
            <p className="font-semibold text-ink">Pergunte ao Edital (50/50)</p>
            <p className="text-ink-secondary">Tire dúvidas em tela dividida com o edital sem sair da sua lista de oportunidades.</p>
          </div>
          <div className="p-4 rounded-xl border border-hairline bg-surface space-y-2">
            <BookOpen size={18} className="text-brand-ink" />
            <p className="font-semibold text-ink">Guias &amp; Artigos do Dr. Li</p>
            <p className="text-ink-secondary">Acesse análises técnicas da Lei 14.133, TCU e AGU no Blog Prospect-On.</p>
          </div>
        </div>

        <div className="pt-2 flex flex-wrap items-center gap-3 text-xs">
          <span className="inline-flex items-center gap-1.5 text-ink-muted">
            <CheckCircle2 size={14} className="text-emerald-500" />
            Sempre com citação de arquivo e página oficial
          </span>
          <Link href="/blog" className="text-brand-ink hover:underline font-medium">
            Ler artigos do Dr. Li no Blog →
          </Link>
        </div>
      </div>
    </div>
  );
}
