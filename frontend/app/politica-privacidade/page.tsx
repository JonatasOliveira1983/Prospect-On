"use client";

import Link from "next/link";
import { ArrowLeft, ShieldCheck } from "lucide-react";
import ProspectLogo from "../../components/ProspectLogo";

export default function PoliticaPrivacidadePage() {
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
            <ShieldCheck size={16} />
            <span>LGPD & Proteção de Dados</span>
          </div>
          <h1 className="text-3xl font-semibold tracking-tight text-ink">
            Política de Privacidade — Prospect-On
          </h1>
          <p className="text-xs text-ink-muted">Última atualização: Dezembro de 2026</p>

          <section className="space-y-2 text-sm text-ink-secondary leading-relaxed">
            <h2 className="text-base font-medium text-ink">1. Coleta e Isolamento de Dados</h2>
            <p>
              O <strong>Prospect-On</strong> coleta apenas as informações necessárias para autenticação (nome, e-mail, senha e opcionalmente CNPJ/telefone) e para a personificação das suas buscas em licitações públicas (nicho de atuação, UFs, cidades e capacidade técnica).
            </p>
            <p>
              Todos os dados de pesquisas, oportunidades salvas e dossiês gerados são armazenados de forma isolada por identificador de conta (<code>user_id</code>), garantindo que nenhum outro usuário tenha acesso à sua planilha ou histórico.
            </p>
          </section>

          <section className="space-y-2 text-sm text-ink-secondary leading-relaxed">
            <h2 className="text-base font-medium text-ink">2. Origem Pública das Informações</h2>
            <p>
              Os dados de editais, dispensas e anexos exibidos na plataforma são consultados diretamente em portais públicos oficiais (como o PNCP — Portal Nacional de Contratações Públicas), preservando sempre o link original para conferência e download pelo usuário.
            </p>
          </section>

          <section className="space-y-2 text-sm text-ink-secondary leading-relaxed">
            <h2 className="text-base font-medium text-ink">3. Direitos do Titular</h2>
            <p>
              Você pode atualizar seus dados cadastrais e sua personificação a qualquer momento na página <strong>Minha Conta</strong> ou solicitar a exclusão definitiva de seus registros junto à administração da plataforma.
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
          <Link href="/termos-uso" className="font-semibold hover:text-brand-ink">
            Termos de Uso
          </Link>
        </div>
      </footer>
    </div>
  );
}
