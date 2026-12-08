"use client";

import React, { useState } from "react";
import {
  FileText,
  Download,
  Building2,
  Calendar,
  CheckCircle2,
  Scale,
  ShieldCheck,
  FileCheck2,
  DollarSign,
  MapPin,
  ClipboardList,
  AlertCircle,
  Copy,
  Check,
  ChevronRight,
  ExternalLink,
  Loader2
} from "lucide-react";

interface OfficialBiddingPacketViewProps {
  packet: any;
  leadId: string;
  onDownloadPdf: () => void;
  downloadingPdf: boolean;
}

export default function OfficialBiddingPacketView({
  packet,
  leadId,
  onDownloadPdf,
  downloadingPdf
}: OfficialBiddingPacketViewProps) {
  const [activeTab, setActiveTab] = useState<string>("edital");
  const [copiedIndex, setCopiedIndex] = useState<number | null>(null);

  if (!packet) {
    return (
      <div className="p-12 text-center text-[#605D52]">
        <Loader2 className="w-8 h-8 animate-spin mx-auto text-amber-400 mb-2" />
        <p className="text-xs font-bold">Carregando Caderno Oficial do Edital e Anexos...</p>
      </div>
    );
  }

  const edital = packet.edital_texto_completo || {};
  const clausulas = edital.clausulas || [];
  const anexos = packet.anexos || [];

  const handleCopyText = (text: string, idx: number) => {
    navigator.clipboard.writeText(text);
    setCopiedIndex(idx);
    setTimeout(() => setCopiedIndex(null), 2500);
  };

  return (
    <div className="w-full bg-[#F8F4F0] text-slate-100 rounded-2xl border border-slate-800 overflow-hidden shadow-2xl">
      {/* HEADER OFICIAL DO PREGOEIRO */}
      <div className="bg-gradient-to-r from-slate-950 via-slate-900 to-slate-950 p-6 border-b border-slate-800">
        <div className="flex flex-col lg:flex-row items-start lg:items-center justify-between gap-4">
          <div>
            <div className="flex items-center gap-2 mb-1.5 flex-wrap">
              <span className="px-2.5 py-0.5 rounded-full text-[10px] font-black uppercase tracking-wider bg-blue-500/20 text-blue-400 border border-blue-500/30">
                Documentação Oficial do Pregoeiro
              </span>
              <span className="px-2.5 py-0.5 rounded-full text-[10px] font-black uppercase tracking-wider bg-emerald-500/20 text-emerald-400 border border-emerald-500/30 flex items-center gap-1">
                <CheckCircle2 size={11} />
                Lei 14.133/2021
              </span>
              <span className="px-2.5 py-0.5 rounded-full text-[10px] font-black uppercase tracking-wider bg-amber-500/20 text-amber-400 border border-amber-500/30">
                100% Salvo no Sistema
              </span>
            </div>
            <h2 className="text-xl font-black text-[#201515] tracking-tight">
              {packet.orgao}
            </h2>
            <p className="text-xs text-[#605D52] mt-0.5">
              {packet.numero_processo} • Modalidade: <strong className="text-[#201515]">{packet.modalidade}</strong> • Critério: <strong className="text-[#201515]">{packet.criterio_julgamento}</strong>
            </p>
          </div>

          <div className="flex items-center gap-3">
            <button
              onClick={onDownloadPdf}
              disabled={downloadingPdf}
              className="px-4 py-2.5 rounded-xl bg-gradient-to-r from-blue-600 to-blue-500 hover:from-blue-500 hover:to-blue-400 text-[#201515] text-xs font-black uppercase tracking-wider flex items-center gap-2 shadow-lg shadow-blue-500/20 transition-all active:scale-95 disabled:opacity-50"
            >
              {downloadingPdf ? (
                <Loader2 size={15} className="animate-spin" />
              ) : (
                <Download size={15} />
              )}
              <span>Baixar Caderno Completo (PDF Oficial)</span>
            </button>
          </div>
        </div>

        {/* METADADOS ESSENCIAIS */}
        <div className="grid grid-cols-2 sm:grid-cols-4 gap-3 mt-5 pt-4 border-t border-slate-800/80 text-xs">
          <div className="bg-[#FFFFFF] p-2.5 rounded-xl border border-[#E4DFD5]">
            <span className="text-[10px] text-[#605D52] block font-semibold">Valor Total Estimado</span>
            <strong className="text-emerald-400 text-sm font-black">{packet.valor_total_estimado}</strong>
          </div>
          <div className="bg-[#FFFFFF] p-2.5 rounded-xl border border-[#E4DFD5]">
            <span className="text-[10px] text-[#605D52] block font-semibold">Prazo Envio de Propostas</span>
            <strong className="text-amber-400 text-xs font-bold">{packet.limite_propostas}</strong>
          </div>
          <div className="bg-[#FFFFFF] p-2.5 rounded-xl border border-[#E4DFD5]">
            <span className="text-[10px] text-[#605D52] block font-semibold">Abertura Sessão de Lances</span>
            <strong className="text-[#201515] text-xs font-bold">{packet.data_abertura}</strong>
          </div>
          <div className="bg-[#FFFFFF] p-2.5 rounded-xl border border-[#E4DFD5]">
            <span className="text-[10px] text-[#605D52] block font-semibold">Plataforma Oficial</span>
            <strong className="text-blue-400 text-xs font-bold truncate block">{packet.plataforma}</strong>
          </div>
        </div>
      </div>

      {/* CORPO COM MENU LATERAL E CONTEÚDO */}
      <div className="flex flex-col md:flex-row min-h-[550px]">
        {/* NAVEGAÇÃO ENTRE EDITAL E ANEXOS */}
        <div className="w-full md:w-64 bg-[#FFFFFF] border-r border-slate-800 p-3 space-y-1.5 shrink-0">
          <span className="text-[9px] font-black uppercase tracking-wider text-[#605D52] px-3 py-1 block">
            Índice de Documentos Oficiais
          </span>

          <button
            onClick={() => setActiveTab("edital")}
            className={`w-full text-left px-3 py-2.5 rounded-xl text-xs font-bold transition-all flex items-center justify-between ${
              activeTab === "edital"
                ? "bg-blue-600 text-white shadow-md shadow-blue-600/30"
                : "text-[#36342E] hover:bg-[#F8F4F0] hover:text-[#201515]"
            }`}
          >
            <div className="flex items-center gap-2 truncate">
              <FileText size={15} className={activeTab === "edital" ? "text-[#201515]" : "text-blue-400"} />
              <span className="truncate">Edital na Íntegra (I a IX)</span>
            </div>
            <ChevronRight size={13} className="opacity-60" />
          </button>

          {anexos.map((anexo: any) => {
            const isSelected = activeTab === anexo.codigo;
            return (
              <button
                key={anexo.codigo}
                onClick={() => setActiveTab(anexo.codigo)}
                className={`w-full text-left px-3 py-2.5 rounded-xl text-xs font-bold transition-all flex items-center justify-between ${
                  isSelected
                    ? "bg-blue-600 text-white shadow-md shadow-blue-600/30"
                    : "text-[#36342E] hover:bg-[#F8F4F0] hover:text-[#201515]"
                }`}
              >
                <div className="flex items-center gap-2 truncate">
                  {anexo.codigo === "ANEXO_I" && <ClipboardList size={15} className={isSelected ? "text-[#201515]" : "text-amber-400"} />}
                  {anexo.codigo === "ANEXO_II" && <MapPin size={15} className={isSelected ? "text-[#201515]" : "text-emerald-400"} />}
                  {anexo.codigo === "ANEXO_III" && <DollarSign size={15} className={isSelected ? "text-[#201515]" : "text-[#FF4F00]"} />}
                  {anexo.codigo === "ANEXO_IV" && <FileCheck2 size={15} className={isSelected ? "text-[#201515]" : "text-purple-400"} />}
                  {anexo.codigo === "ANEXO_V" && <Scale size={15} className={isSelected ? "text-[#201515]" : "text-rose-400"} />}
                  <span className="truncate">{anexo.titulo.split("—")[0].trim()}</span>
                </div>
                <ChevronRight size={13} className="opacity-60" />
              </button>
            );
          })}
        </div>

        {/* PAINEL DE CONTEÚDO PRINCIPAL */}
        <div className="flex-1 p-6 overflow-y-auto max-h-[750px] bg-[#F8F4F0]">
          {/* TAB 1: EDITAL NA ÍNTEGRA */}
          {activeTab === "edital" && (
            <div className="space-y-6">
              <div className="border-b border-slate-800 pb-4">
                <span className="text-[10px] font-black text-blue-400 uppercase tracking-widest block mb-1">
                  Texto Completo Publicado
                </span>
                <h3 className="text-lg font-black text-[#201515]">
                  Edital de Licitação Pública nº {packet.numero_processo}
                </h3>
              </div>

              {/* Preâmbulo */}
              <div className="bg-[#FFFFFF] p-4 rounded-xl border border-slate-800 text-xs text-[#36342E] leading-relaxed font-sans">
                <strong className="text-amber-400 block mb-1 uppercase tracking-wide text-[10px]">
                  Preâmbulo Oficial
                </strong>
                {edital.preambulo}
              </div>

              {/* Cláusulas I a IX */}
              <div className="space-y-4">
                {clausulas.map((c: any, idx: number) => (
                  <div key={idx} className="bg-[#FFFFFF] p-4 rounded-xl border border-slate-800/80">
                    <div className="flex items-center justify-between mb-2">
                      <h4 className="text-xs font-black text-amber-400 tracking-wide uppercase">
                        {c.numero} — {c.titulo}
                      </h4>
                      <button
                        onClick={() => handleCopyText(c.texto, idx)}
                        className="text-[10px] text-[#605D52] hover:text-[#201515] flex items-center gap-1 bg-[#F8F4F0] px-2 py-1 rounded border border-[#E4DFD5]"
                        title="Copiar texto da cláusula"
                      >
                        {copiedIndex === idx ? <Check size={11} className="text-emerald-400" /> : <Copy size={11} />}
                        <span>{copiedIndex === idx ? "Copiado!" : "Copiar"}</span>
                      </button>
                    </div>
                    <p className="text-xs text-[#36342E] leading-relaxed whitespace-pre-line font-mono text-[11.5px]">
                      {c.texto}
                    </p>
                  </div>
                ))}
              </div>
            </div>
          )}

          {/* TAB: ANEXO I (TR) */}
          {activeTab === "ANEXO_I" && (
            <div className="space-y-5">
              <div className="border-b border-slate-800 pb-3">
                <span className="text-[10px] font-black text-amber-400 uppercase tracking-widest block mb-1">
                  Especificação Técnica e Diretrizes
                </span>
                <h3 className="text-lg font-black text-[#201515]">
                  Anexo I — Termo de Referência (TR) e Memorial Descritivo
                </h3>
                <p className="text-xs text-[#605D52] mt-1">
                  {anexos[0]?.resumo}
                </p>
              </div>

              <div className="grid grid-cols-1 gap-4 text-xs">
                <div className="bg-[#FFFFFF] p-4 rounded-xl border border-slate-800">
                  <span className="font-bold text-amber-400 uppercase text-[10px] block mb-1.5">
                    1. Justificativa Pública da Demanda
                  </span>
                  <p className="text-[#36342E] leading-relaxed">
                    {anexos[0]?.conteudo?.justificativa}
                  </p>
                </div>

                <div className="bg-[#FFFFFF] p-4 rounded-xl border border-slate-800">
                  <span className="font-bold text-blue-400 uppercase text-[10px] block mb-1.5">
                    {anexos[0]?.conteudo?.especificacao_titulo || "2. Especificação Técnica de Materiais e Equipamentos"}
                  </span>
                  <p className="text-[#36342E] leading-relaxed">
                    {anexos[0]?.conteudo?.especificacao_materiais || anexos[0]?.conteudo?.especificacao_tintas}
                  </p>
                </div>

                <div className="bg-[#FFFFFF] p-4 rounded-xl border border-slate-800">
                  <span className="font-bold text-emerald-400 uppercase text-[10px] block mb-1.5">
                    {anexos[0]?.conteudo?.metodologia_titulo || "3. Metodologia de Execução e Instalações"}
                  </span>
                  <p className="text-[#36342E] leading-relaxed">
                    {anexos[0]?.conteudo?.metodologia_execucao || anexos[0]?.conteudo?.preparacao_superficie}
                  </p>
                </div>

                <div className="bg-[#FFFFFF] p-4 rounded-xl border border-slate-800">
                  <span className="font-bold text-rose-400 uppercase text-[10px] block mb-1.5">
                    {anexos[0]?.conteudo?.seguranca_titulo || "4. Segurança e Normas Regulamentadoras"}
                  </span>
                  <p className="text-[#36342E] leading-relaxed">
                    {anexos[0]?.conteudo?.seguranca_trabalho}
                  </p>
                </div>
              </div>
            </div>
          )}

          {/* TAB: ANEXO II (UNIDADES E PRÉDIOS) */}
          {activeTab === "ANEXO_II" && (
            <div className="space-y-5">
              <div className="border-b border-slate-800 pb-3 flex items-center justify-between flex-wrap gap-2">
                <div>
                  <span className="text-[10px] font-black text-emerald-400 uppercase tracking-widest block mb-1">
                    Locais Descentralizados de Atendimento
                  </span>
                  <h3 className="text-lg font-black text-[#201515]">
                    {anexos[1]?.titulo || "Anexo II — Relação Nominal de Unidades e Prédios Atendidos"}
                  </h3>
                </div>
                <div className="px-3 py-1.5 bg-emerald-950/60 border border-emerald-500/30 rounded-xl text-emerald-400 font-black text-xs">
                  Escopo Total: {anexos[1]?.area_total_m2}
                </div>
              </div>

              <div className="border border-slate-800 rounded-xl overflow-hidden shadow-lg">
                <table className="w-full text-left text-xs">
                  <thead className="bg-[#FFFEFB] text-[#36342E] font-bold uppercase text-[10px] border-b border-slate-800">
                    <tr>
                      <th className="p-3">Unidade / Prédio Beneficiado</th>
                      <th className="p-3">Endereço do Imóvel</th>
                      <th className="p-3">Tipologia da Instalação</th>
                      <th className="p-3 text-right">Metragem / Demanda</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-slate-800/60 bg-[#FFFFFF]">
                    {anexos[1]?.unidades?.map((u: any, idx: number) => (
                      <tr key={idx} className="hover:bg-[#F8F4F0]/40 transition-colors">
                        <td className="p-3 font-bold text-[#201515] flex items-center gap-2">
                          <Building2 size={13} className="text-emerald-400 shrink-0" />
                          <span>{u.unidade}</span>
                        </td>
                        <td className="p-3 text-[#36342E] font-mono text-[11px]">{u.endereco}</td>
                        <td className="p-3 text-[#605D52]">{u.tipo}</td>
                        <td className="p-3 text-right font-black text-emerald-400">{u.area}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>
          )}

          {/* TAB: ANEXO III (PLANILHA DE QUANTITATIVOS & CRONOGRAMA) */}
          {activeTab === "ANEXO_III" && (
            <div className="space-y-6">
              <div className="border-b border-slate-800 pb-3 flex items-center justify-between flex-wrap gap-2">
                <div>
                  <span className="text-[10px] font-black text-[#FF4F00] uppercase tracking-widest block mb-1">
                    Orçamento Referencial Oficial
                  </span>
                  <h3 className="text-lg font-black text-[#201515]">
                    Anexo III — Planilha Orçamentária de Quantitativos e Cronograma
                  </h3>
                </div>
                <div className="px-3 py-1.5 bg-yellow-950/60 border border-yellow-500/30 rounded-xl text-[#FF4F00] font-black text-xs">
                  Total Global: {anexos[2]?.valor_global}
                </div>
              </div>

              {/* Tabela de Itens */}
              <div className="border border-slate-800 rounded-xl overflow-hidden shadow-lg">
                <table className="w-full text-left text-xs">
                  <thead className="bg-[#FFFEFB] text-[#36342E] font-bold uppercase text-[10px] border-b border-slate-800">
                    <tr>
                      <th className="p-3 w-12 text-center">Item</th>
                      <th className="p-3">Descrição dos Serviços e Materiais</th>
                      <th className="p-3 w-16 text-center">Unid.</th>
                      <th className="p-3 w-20 text-right">Qtd.</th>
                      <th className="p-3 w-24 text-right">Preço Unit.</th>
                      <th className="p-3 w-28 text-right">Subtotal</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-slate-800/60 bg-[#FFFFFF]">
                    {anexos[2]?.itens?.map((it: any, idx: number) => (
                      <tr key={idx} className="hover:bg-[#F8F4F0]/40 transition-colors">
                        <td className="p-3 text-center font-bold text-amber-400">{it.item}</td>
                        <td className="p-3 text-[#201515] font-semibold">{it.servico}</td>
                        <td className="p-3 text-center text-[#605D52] font-mono">{it.unidade}</td>
                        <td className="p-3 text-right font-mono text-[#36342E]">{it.quantidade}</td>
                        <td className="p-3 text-right font-mono text-[#36342E]">{it.preco_unitario}</td>
                        <td className="p-3 text-right font-black text-emerald-400 font-mono">{it.subtotal}</td>
                      </tr>
                    ))}
                  </tbody>
                  <tfoot className="bg-[#FFFEFB] border-t border-slate-700">
                    <tr>
                      <td colSpan={5} className="p-3 text-right font-black uppercase text-[#36342E] text-xs">
                        Valor Total Estimado da Obra
                      </td>
                      <td className="p-3 text-right font-black text-emerald-400 text-sm font-mono">
                        {anexos[2]?.valor_global}
                      </td>
                    </tr>
                  </tfoot>
                </table>
              </div>

              {/* Cronograma Físico-Financeiro */}
              <div className="mt-4">
                <h4 className="text-xs font-black uppercase tracking-wider text-[#605D52] mb-2">
                  Cronograma Físico-Financeiro Previsto
                </h4>
                <div className="grid grid-cols-1 md:grid-cols-3 gap-3 text-xs">
                  {anexos[2]?.cronograma?.map((cr: any, idx: number) => (
                    <div key={idx} className="bg-[#FFFFFF] p-3.5 rounded-xl border border-slate-800">
                      <div className="flex items-center justify-between mb-1.5">
                        <span className="font-black text-amber-400 text-xs">{cr.etapa}</span>
                        <span className="px-2 py-0.5 rounded bg-blue-500/20 text-blue-400 font-black text-[10px]">
                          {cr.percentual}
                        </span>
                      </div>
                      <p className="text-[11px] text-[#36342E] mb-2 leading-relaxed">{cr.servicos}</p>
                      <strong className="text-emerald-400 font-mono font-bold block">{cr.valor}</strong>
                    </div>
                  ))}
                </div>
              </div>
            </div>
          )}

          {/* TAB: ANEXO IV (DECLARAÇÕES DO PREGOEIRO) */}
          {activeTab === "ANEXO_IV" && (
            <div className="space-y-5">
              <div className="border-b border-slate-800 pb-3">
                <span className="text-[10px] font-black text-purple-400 uppercase tracking-widest block mb-1">
                  Modelos Prontos para Preenchimento e Assinatura
                </span>
                <h3 className="text-lg font-black text-[#201515]">
                  Anexo IV — Declarações Oficiais Obrigatórias do Pregoeiro
                </h3>
                <p className="text-xs text-[#605D52] mt-1">
                  Estes modelos devem ser preenchidos, timbrados e assinados pelo representante legal da empresa para habilitação no certame.
                </p>
              </div>

              <div className="space-y-4">
                {anexos[3]?.declaracoes?.map((dec: any, idx: number) => (
                  <div key={idx} className="bg-[#FFFFFF] p-4 rounded-xl border border-slate-800">
                    <div className="flex items-center justify-between mb-2">
                      <h4 className="text-xs font-black text-purple-300 tracking-wide">
                        {dec.titulo}
                      </h4>
                      <button
                        onClick={() => handleCopyText(dec.texto, 100 + idx)}
                        className="text-[10px] text-[#605D52] hover:text-[#201515] flex items-center gap-1 bg-[#F8F4F0] px-2 py-1 rounded border border-[#E4DFD5]"
                        title="Copiar texto da declaração"
                      >
                        {copiedIndex === 100 + idx ? <Check size={11} className="text-emerald-400" /> : <Copy size={11} />}
                        <span>{copiedIndex === 100 + idx ? "Copiado!" : "Copiar Texto"}</span>
                      </button>
                    </div>
                    <p className="text-xs text-[#36342E] leading-relaxed italic bg-[#F8F4F0] p-3 rounded-lg border border-[#E4DFD5] font-serif">
                      "{dec.texto}"
                    </p>
                    <div className="mt-3 pt-2 border-t border-slate-800/80 text-[10px] text-[#605D52] font-mono">
                      [ ] Local e Data: ________________________, _____ de ________________ de 2026.<br />
                      [ ] Razão Social: _____________________________________ | CNPJ: ________________________<br />
                      [ ] Assinatura do Representante Legal: ____________________________________________________
                    </div>
                  </div>
                ))}
              </div>
            </div>
          )}

          {/* TAB: ANEXO V (MINUTA DE CONTRATO) */}
          {activeTab === "ANEXO_V" && (
            <div className="space-y-5">
              <div className="border-b border-slate-800 pb-3">
                <span className="text-[10px] font-black text-rose-400 uppercase tracking-widest block mb-1">
                  Instrumento Contratual
                </span>
                <h3 className="text-lg font-black text-[#201515]">
                  Anexo V — Minuta do Contrato Administrativo e Fiscalização
                </h3>
                <p className="text-xs text-[#605D52] mt-1">
                  {anexos[4]?.resumo}
                </p>
              </div>

              <div className="space-y-3">
                {anexos[4]?.clausulas_resumo?.map((cl: any, idx: number) => (
                  <div key={idx} className="bg-[#FFFFFF] p-3.5 rounded-xl border border-slate-800">
                    <strong className="text-rose-400 text-xs block mb-1">
                      {cl.clausula}
                    </strong>
                    <p className="text-xs text-[#36342E] leading-relaxed">
                      {cl.conteudo}
                    </p>
                  </div>
                ))}
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
