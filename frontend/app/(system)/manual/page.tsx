"use client";

import React from "react";
import Link from "next/link";
import { BookOpen, ArrowRight, Sparkles } from "lucide-react";

const MODULES = [
  {
    agent: "Argos",
    role: "Captação PNCP & Boletins Diários",
    image: "/manual/argos_captacao.png",
    href: "/captacao-oportunidades?tab=search",
    tabLabel: "Abrir Busca PNCP (Argos)",
    summary:
      "O vigilante que varre o Portal Nacional de Contratações Públicas (PNCP) em tempo real e monta seu Boletim Diário automático.",
    steps: [
      "Informe seu nicho/palavra-chave, UF (ou Brasil todo), município e modalidade (Pregão, Dispensa, Concorrência).",
      "Clique em Buscar no PNCP para receber editais reais com link oficial e anexos para download.",
      "Na aba Boletim (Argos), gere a varredura dos últimos 3 dias cruzada com o perfil da sua empresa.",
    ],
  },
  {
    agent: "Dr. Li",
    role: "Oráculo de Editais, Pergunte ao Edital, Dossiê A4 & Jurídico",
    image: "/manual/dr_li_edital.png",
    href: "/captacao-oportunidades?tab=search",
    tabLabel: "Usar Dr. Li nos Editais",
    summary:
      "Estrategista técnico e jurídico (Lei nº 14.133/2021). Lê o PDF oficial em memória RAM, responde dúvidas citando a página exata e redige petições.",
    steps: [
      "Em qualquer oportunidade, clique em 'Dr. Li (Edital & Jurídico)' para fazer perguntas diretas ao PDF (ex: visita técnica, balanço, prazos).",
      "Na aba Jurídico do modal, escolha Pedido de Esclarecimento, Impugnação (Art. 164) ou Recurso (Art. 165) e gere a minuta pronta.",
      "Clique em 'Gerar Dossiê A4 (Dr. Li + Laura)' para emitir a Folha A4 completa em PDF ou enviar por WhatsApp.",
    ],
  },
  {
    agent: "Laura",
    role: "Auditora de Aptidão & Cofre de Certidões",
    image: "/manual/laura_cofre.png",
    href: "/captacao-oportunidades?tab=vault",
    tabLabel: "Abrir Cofre (Laura)",
    summary:
      "Controla suas certidões (CND Federal, FGTS, CNDT, Estadual, Municipal, Balanço e Atestados) e cruza a validade com cada edital.",
    steps: [
      "Cadastre seus documentos e datas de validade na aba Cofre (Laura).",
      "Acompanhe os alertas automáticos de 'Válido', 'Vence em breve' (<=15 dias) ou 'Vencido'.",
      "Sempre que o Dr. Li gerar um Dossiê A4, a Laura audita automaticamente se sua empresa está com a habilitação em dia.",
    ],
  },
  {
    agent: "Fluxo Operacional",
    role: "Planilha, Funil Kanban & Meu Histórico",
    image: "/manual/kanban_historico.png",
    href: "/captacao-oportunidades?tab=saved",
    tabLabel: "Abrir Planilha & Kanban",
    summary:
      "Organize as licitações salvas da sua equipe por etapa de disputa e acompanhe sua taxa de vitória real.",
    steps: [
      "Salve as oportunidades promissoras da busca PNCP na sua Planilha.",
      "Alterne para o modo 'Ver Funil Kanban' e mova cada processo: Analisando → Habilitação OK → Proposta Enviada → Em Disputa → Ganha/Perdida.",
      "Acompanhe os indicadores de total disputado e taxa de conversão no topo da aba.",
    ],
  },
  {
    agent: "Atlas",
    role: "Inteligência de Mercado, Preços & CATMAT/CATSER",
    image: "/manual/atlas_mercado.png",
    href: "/captacao-oportunidades?tab=market",
    tabLabel: "Abrir Mercado (Atlas)",
    summary:
      "Analisa preços reais praticados no PNCP (média, mediana e mínimo sem outliers), mapeia contratos/atas a vencer e consulta códigos CATMAT/CATSER.",
    steps: [
      "Digite o serviço/material e UF em 'Mercado (Atlas)' e clique em Analisar Mercado.",
      "Veja a mediana de preços reais do PNCP, os principais fornecedores/órgãos e contratos que vencem nos próximos 90 dias.",
      "Use a busca CATMAT/CATSER (Compras.gov) para encontrar o código oficial e clicar em 'Usar na Busca'.",
    ],
  },
  {
    agent: "Sentinela",
    role: "Sala de Disputa, Monitor de Chat & Trava Stop-Loss",
    image: "/manual/sentinela_disputa.png",
    href: "/captacao-oportunidades?tab=dispute",
    tabLabel: "Abrir Disputa (Sentinela)",
    summary:
      "Monitora alertas do chat do pregoeiro (integrado à extensão Chrome) e calcula o próximo lance protegendo sua margem mínima.",
    steps: [
      "Selecione uma licitação salva da sua Planilha para preencher o ID PNCP e o valor estimado.",
      "Inicie o Monitor para acompanhar convocações urgentes no chat (ou conecte a extensão em extension_pregao_connector/).",
      "Informe seu custo direto base e decremento (%): a trava Stop-Loss bloqueia lances abaixo da sua margem mínima.",
    ],
  },
];

export default function ManualPage() {
  return (
    <div className="max-w-7xl mx-auto space-y-6 animate-fadeIn">
      <div className="bg-elevated border border-hairline rounded-2xl p-6 shadow-sm flex flex-col md:flex-row md:items-center justify-between gap-4">
        <div className="space-y-1">
          <div className="flex items-center gap-2 text-brand-ink text-xs font-semibold uppercase tracking-wider">
            <BookOpen size={15} />
            <span>Oráculo PNCP • Manual do Operador</span>
          </div>
          <h1 className="text-xl sm:text-2xl font-semibold text-ink">
            Como funciona cada aba e o Esquadrão de Agentes do Prospect-On
          </h1>
          <p className="text-xs text-ink-muted max-w-2xl">
            Guia visual rápido com o papel de cada agente especializado (**Argos**, **Dr. Li**, **Laura**, **Atlas** e **Sentinela**) e o passo a passo para operar com dados reais do PNCP.
          </p>
        </div>

        <Link
          href="/captacao-oportunidades?tab=search"
          className="px-5 py-3 rounded-xl bg-brand hover:bg-brand-hover text-white font-medium text-xs inline-flex items-center gap-2 shrink-0 shadow-sm"
        >
          <Sparkles size={15} />
          <span>Ir para Captação PNCP</span>
        </Link>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-5">
        {MODULES.map((m) => (
          <div
            key={m.agent + m.role}
            className="bg-elevated border border-hairline rounded-2xl p-5 shadow-sm flex flex-col justify-between gap-4"
          >
            <div className="space-y-4">
              <div className="flex items-start gap-4">
                <img
                  src={m.image}
                  alt={m.agent}
                  className="w-20 h-20 rounded-xl border border-hairline object-cover shrink-0 bg-canvas"
                />
                <div className="space-y-1">
                  <span className="inline-block px-2.5 py-0.5 rounded-lg bg-brand/10 text-brand-ink text-[10px] font-semibold uppercase tracking-wider">
                    {m.agent}
                  </span>
                  <h2 className="text-sm font-semibold text-ink">{m.role}</h2>
                  <p className="text-xs text-ink-muted">{m.summary}</p>
                </div>
              </div>

              <ol className="space-y-1.5 bg-surface border border-hairline rounded-xl p-3.5 text-xs text-ink-secondary list-decimal list-inside">
                {m.steps.map((st, idx) => (
                  <li key={idx} className="leading-relaxed">
                    {st}
                  </li>
                ))}
              </ol>
            </div>

            <div className="flex justify-end">
              <Link
                href={m.href}
                className="px-4 py-2 rounded-xl bg-[#081B4B] hover:bg-[#0D286B] text-white font-medium text-xs inline-flex items-center gap-1.5 transition-all"
              >
                <span>{m.tabLabel}</span>
                <ArrowRight size={13} />
              </Link>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
