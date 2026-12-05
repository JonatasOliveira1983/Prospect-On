"use client";
import Link from "next/link";
import { ArrowLeft } from "lucide-react";

export default function PoliticaPrivacidade() {
  return (
    <div className="bg-slate-950 min-h-screen text-white font-sans selection:bg-yellow-400 selection:text-slate-900 flex flex-col">
      <header className="w-full py-4 px-6 md:px-8 flex justify-between items-center bg-slate-900/60 border-b border-white/5 backdrop-blur-md">
        <Link href="/" className="font-black text-xl text-white tracking-tight">
          PROSPECT<span className="text-yellow-400">ONE</span>
        </Link>
        <Link 
          href="/" 
          className="text-xs font-bold text-slate-400 hover:text-yellow-400 transition-colors flex items-center gap-1.5"
        >
          <ArrowLeft size={14} /> Voltar ao Acesso
        </Link>
      </header>
      
      <main className="container mx-auto px-6 py-16 max-w-4xl flex-1">
        <h1 className="text-3xl md:text-4xl font-black text-yellow-400 mb-8 uppercase tracking-widest">
          Política de Privacidade
        </h1>
        
        <div className="space-y-6 text-slate-300 font-light leading-relaxed">
          <p>
            A <strong>ProspectOne</strong> valoriza a segurança e privacidade de seus dados. Esta Política de Privacidade descreve as diretrizes de governança, conformidade com a LGPD e tratamento de informações em nossa plataforma de inteligência de mercado.
          </p>
          
          <h2 className="text-xl font-bold text-white mt-8 mb-4">1. Coleta e Finalidade</h2>
          <p>
            A plataforma opera com dados públicos e corporativos estruturados estritamente para inteligência de mercado, prospecção B2B e enriquecimento cadastral corporativo.
          </p>
          
          <h2 className="text-xl font-bold text-white mt-8 mb-4">2. Segurança e Sigilo</h2>
          <p>
            Adotamos padrões avançados de criptografia, isolamento de sessões e controle de acesso restrito por papéis (RBAC). Seus dados operacionais não são comercializados a terceiros.
          </p>
          
          <h2 className="text-xl font-bold text-white mt-8 mb-4">3. Direitos dos Titulares (LGPD)</h2>
          <p>
            Em conformidade com a Lei Geral de Proteção de Dados (Lei nº 13.709/2018), os usuários podem solicitar retificação, esclarecimentos ou exclusão de dados de conta a qualquer momento pelo suporte da plataforma.
          </p>

          <p className="pt-8 text-sm text-slate-500">
            Última atualização: {new Date().toLocaleDateString("pt-BR")}
          </p>
        </div>
      </main>

      <footer className="w-full border-t border-white/5 py-6 px-4 text-center text-slate-500 text-xs bg-slate-950/60">
        &copy; {new Date().getFullYear()} ProspectOne. Todos os direitos reservados.
      </footer>
    </div>
  );
}
