"use client";

import Link from "next/link";
import { ArrowLeft, FileText } from "lucide-react";
import ProspectLogo from "../../components/ProspectLogo";

export default function TermosUsoPage() {
  return (
    <div className="min-h-screen bg-canvas text-ink flex flex-col justify-between">
      <header className="w-full border-b border-hairline bg-canvas">
        <div className="max-w-4xl mx-auto px-6 py-4 flex items-center justify-between">
          <Link href="/">
            <ProspectLogo height={30} />
          </Link>
          <Link
            href="/"
            className="px-4 py-2 rounded-xl bg-surface hover:bg-elevated border border-hairline text-xs font-medium text-ink inline-flex items-center gap-1.5"
          >
            <ArrowLeft size={14} /> Voltar
          </Link>
        </div>
      </header>

      <main className="flex-1 max-w-4xl w-full mx-auto px-6 py-10 space-y-6">
        <div className="bg-elevated border border-hairline rounded-xl p-6 sm:p-10 space-y-6 shadow-sm">
          <div className="flex items-center gap-2 text-xs font-medium text-brand-ink">
            <FileText size={16} />
            <span>Condições de Uso</span>
          </div>
          <h1 className="text-3xl font-semibold tracking-tight text-ink">
            Termos de Uso — Prospect-On
          </h1>
          <p className="text-xs text-ink-muted">Última atualização: Dezembro de 2026</p>

          <section className="space-y-2 text-sm text-ink-secondary leading-relaxed">
            <h2 className="text-base font-medium text-ink">1. Finalidade da Plataforma</h2>
            <p>
              O <strong>Prospect-On</strong> é uma ferramenta gratuita de inteligência e organização de oportunidades de licitações públicas e prospecção comercial. Os dossiês gerados pelos agentes Hermes e Laya têm caráter analítico e de apoio à decisão.
            </p>
          </section>

          <section className="space-y-2 text-sm text-ink-secondary leading-relaxed">
            <h2 className="text-base font-medium text-ink">2. Conferência nos Documentos Oficiais</h2>
            <p>
              Toda oportunidade e dossiê exibido no Prospect-On inclui os links oficiais do Portal Nacional de Contratações Públicas (PNCP) e dos anexos originais do órgão licitante. É responsabilidade do usuário validar os documentos oficiais antes de protocolar propostas ou lances.
            </p>
          </section>

          <section className="space-y-2 text-sm text-ink-secondary leading-relaxed">
            <h2 className="text-base font-medium text-ink">3. Uso Responsável</h2>
            <p>
              O acesso é pessoal e intransferível. É vedado o uso automatizado abusivo que comprometa a estabilidade da plataforma ou viole os termos dos portais públicos integrados.
            </p>
          </section>
        </div>
      </main>

      <footer className="w-full border-t border-hairline bg-surface py-6 px-6">
        <div className="max-w-4xl mx-auto flex flex-col sm:flex-row items-center justify-between gap-4 text-xs text-ink-muted">
          <div className="flex items-center gap-3">
            <ProspectLogo height={22} />
            <span>&copy; {new Date().getFullYear()} Prospect-On</span>
          </div>
          <Link href="/politica-privacidade" className="font-semibold hover:text-brand-ink">
            Política de Privacidade
          </Link>
        </div>
      </footer>
    </div>
  );
}
