"use client";
import Link from "next/link";
import { ArrowLeft } from "lucide-react";

export default function TermosUso() {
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
          Termos de Uso
        </h1>
        
        <div className="space-y-6 text-slate-300 font-light leading-relaxed">
          <p>
            Bem-vindo à <strong>ProspectOne</strong>. Ao acessar e utilizar este sistema, você concorda com os presentes Termos de Uso e diretrizes operacionais.
          </p>
          
          <h2 className="text-xl font-bold text-white mt-8 mb-4">1. Finalidade do Sistema</h2>
          <p>
            A ProspectOne é uma ferramenta de inteligência de mercado, prospecção e gestão estratégica de oportunidades comerciais de grande porte.
          </p>
          
          <h2 className="text-xl font-bold text-white mt-8 mb-4">2. Credenciais e Acesso Restrito</h2>
          <p>
            O acesso aos módulos do sistema é restrito a operadores e administradores devidamente cadastrados. As credenciais são individuais e intransferíveis.
          </p>
          
          <h2 className="text-xl font-bold text-white mt-8 mb-4">3. Propriedade Intelectual</h2>
          <p>
            Todos os algoritmos, modelos de enriquecimento de dados, interface e arquitetura pertencem à ProspectOne. É vedada a reprodução ou engenharia reversa sem autorização expressa.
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
