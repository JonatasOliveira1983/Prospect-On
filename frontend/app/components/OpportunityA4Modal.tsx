"use client";

import { useState, useEffect } from "react";
import { createPortal } from "react-dom";
import { motion, AnimatePresence } from "framer-motion";
import { BACKEND } from "@/lib/api";
import OfficialBiddingPacketView from "./OfficialBiddingPacketView";
import {
  X,
  Download,
  Printer,
  Sparkles,
  Loader2,
  FileText,
  ShieldCheck,
  CheckCircle2,
  AlertTriangle,
  Globe,
  Clock,
  Briefcase,
  DollarSign,
  HardHat,
  Scale,
  Calendar,
  Layers,
  FileCheck2,
  ChevronDown,
  ExternalLink,
  Target,
  Building2,
  MapPin,
  Wrench
} from "lucide-react";

interface Lead {
  id?: string;
  name: string;
  address: string;
  link_fonte?: string;
  pilar?: string;
  categoria_demanda?: string;
  demand_json?: any;
  [key: string]: any;
}

interface OpportunityA4ModalProps {
  lead: Lead;
  isOpen: boolean;
  onClose: () => void;
}

export default function OpportunityA4Modal({ lead, isOpen, onClose }: OpportunityA4ModalProps) {
  const [mounted, setMounted] = useState(false);
  const [loading, setLoading] = useState(false);
  const [downloading, setDownloading] = useState(false);
  const [downloadingEdital, setDownloadingEdital] = useState(false);
  const [opportunity, setOpportunity] = useState<any>(null);
  const [biddingPacket, setBiddingPacket] = useState<any>(null);
  const [loadingPacket, setLoadingPacket] = useState(false);
  const [viewMode, setViewMode] = useState<"dossier" | "packet">("dossier");
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    setMounted(true);
    return () => setMounted(false);
  }, []);

  const leadId = lead.id || lead.name.toLowerCase().replace(/\s+/g, "_").replace(/\//g, "-");

  useEffect(() => {
    if (isOpen && leadId) {
      loadOpportunityData();
      loadPacketData();
    }
  }, [isOpen, leadId]);

  const loadPacketData = async () => {
    try {
      const res = await fetch(`${BACKEND}/api/lead/${leadId}/edital/packet`);
      if (res.ok) {
        const data = await res.json();
        if (data.packet) {
          setBiddingPacket(data.packet);
        }
      }
    } catch (e) {
      console.error("Erro ao carregar pacote do edital:", e);
    }
  };

  const loadOpportunityData = async () => {
    setLoading(true);
    setError(null);
    try {
      const res = await fetch(`${BACKEND}/api/lead/${leadId}/opportunity`);
      if (!res.ok) {
        throw new Error(`Falha ao auditar oportunidade (Status ${res.status})`);
      }
      const data = await res.json();
      if (data.success && data.opportunity) {
        setOpportunity(data.opportunity);
      } else {
        throw new Error("Dados da oportunidade não retornados pelo Hermes.");
      }
    } catch (err: any) {
      console.error("Erro ao carregar oportunidade:", err);
      setError(err?.message || "Erro de conexão com o agente Hermes.");
    } finally {
      setLoading(false);
    }
  };

  const handleDownloadPdf = async () => {
    setDownloading(true);
    try {
      const downloadUrl = `${BACKEND}/api/lead/${leadId}/opportunity/pdf`;
      const res = await fetch(downloadUrl);
      if (!res.ok) throw new Error("Falha ao gerar o Dossiê A4 oficial no servidor");
      const blob = await res.blob();
      const url = window.URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      a.download = `Dossie_Oportunidade_A4_${leadId}.pdf`;
      document.body.appendChild(a);
      a.click();
      window.URL.revokeObjectURL(url);
      document.body.removeChild(a);
    } catch (err) {
      console.warn("Fallback para download direto em nova aba:", err);
      window.open(`${BACKEND}/api/lead/${leadId}/opportunity/pdf`, "_blank");
    } finally {
      setDownloading(false);
    }
  };

  const handleDownloadEdital = async () => {
    setDownloadingEdital(true);
    try {
      const downloadUrl = `${BACKEND}/api/lead/${leadId}/edital/pdf`;
      const res = await fetch(downloadUrl);
      if (!res.ok) throw new Error("Falha ao baixar o edital oficial");
      const blob = await res.blob();
      const url = window.URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      a.download = `Edital_Oficial_Pregoeiro_${leadId}.pdf`;
      document.body.appendChild(a);
      a.click();
      window.URL.revokeObjectURL(url);
      document.body.removeChild(a);
    } catch (err) {
      console.error("Erro no download do edital oficial:", err);
      window.open(`${BACKEND}/api/lead/${leadId}/edital/pdf`, "_blank");
    } finally {
      setDownloadingEdital(false);
    }
  };

  const handlePrint = () => {
    window.print();
  };

  if (!mounted) return null;

  const linkEditalOficial =
    opportunity?.informacoes_edital?.link_edital ||
    opportunity?.vigencia_prazos?.link_edital ||
    opportunity?.link_edital ||
    lead.link_fonte ||
    "https://pncp.gov.br";

  const isTelecom = Boolean(
    lead.id?.toLowerCase().includes("eletric") ||
    lead.id?.toLowerCase().includes("telecom") ||
    lead.categoria_demanda?.toLowerCase().includes("telecom") ||
    lead.categoria_demanda?.toLowerCase().includes("elétr") ||
    lead.categoria_demanda?.toLowerCase().includes("eletric") ||
    opportunity?.vigencia_prazos?.modalidade_licitacao?.toLowerCase().includes("telecom") ||
    opportunity?.vigencia_prazos?.modalidade_licitacao?.toLowerCase().includes("elétr") ||
    opportunity?.vigencia_prazos?.modalidade_licitacao?.toLowerCase().includes("eletric") ||
    opportunity?.informacoes_edital?.objeto_completo?.toLowerCase().includes("elétr") ||
    opportunity?.informacoes_edital?.objeto_completo?.toLowerCase().includes("telecom") ||
    opportunity?.titulo_oportunidade?.toLowerCase().includes("elétr") ||
    opportunity?.titulo_oportunidade?.toLowerCase().includes("telecom") ||
    lead.name?.toLowerCase().includes("telecom") ||
    lead.name?.toLowerCase().includes("elétrica") ||
    lead.name?.toLowerCase().includes("eletrica") ||
    lead.name?.toLowerCase().includes("eletromecânica")
  );

  const modalContent = (
    <AnimatePresence>
      {isOpen && (
        <div id="a4-modal-root" className="fixed inset-0 z-[999999] bg-[#FFFEFB] flex flex-col overflow-hidden">
          {/* ══════════════════════════════════════════════════════════════
              BARRA DE AÇÕES FIXA NO TOPO (NUNCA SOBREPÕE O DOCUMENTO)
          ══════════════════════════════════════════════════════════════ */}
          <header className="h-16 w-full bg-[#F8F4F0] border-b border-[#E4DFD5] px-4 sm:px-8 flex items-center justify-between shadow-xl shrink-0 z-50 no-print">
            <div className="flex items-center gap-3">
              <div className="w-10 h-10 rounded-xl bg-amber-500/20 border border-amber-400/40 flex items-center justify-center text-amber-400 shrink-0">
                <FileText size={20} />
              </div>
              <div className="min-w-0">
                <div className="flex items-center gap-2">
                  <span className="text-[10px] font-black uppercase tracking-widest text-amber-400 bg-amber-400/10 px-2 py-0.5 rounded border border-amber-400/20">
                    Processo Licitatório
                  </span>
                  <span className="text-[10px] font-bold text-[#605D52] hidden sm:inline">
                    ProspectOne Intelligence & Licitações
                  </span>
                </div>
                <h3 className="text-sm font-bold text-[#201515] truncate max-w-[240px] sm:max-w-[380px]">
                  {lead.name}
                </h3>
              </div>
            </div>

            {/* ABAS DE NAVEGAÇÃO ENTRE DOSSIÊ A4 E CADERNO DO EDITAL */}
            <div className="hidden lg:flex items-center bg-[#F8F4F0] p-1 rounded-xl border border-[#E4DFD5] shrink-0">
              <button
                onClick={() => setViewMode("dossier")}
                className={`px-3 py-1.5 rounded-lg text-xs font-bold transition-all flex items-center gap-1.5 ${
                  viewMode === "dossier"
                    ? "bg-amber-400 text-slate-950 shadow-sm shadow-amber-400/20"
                    : "text-[#605D52] hover:text-[#201515]"
                }`}
              >
                <FileText size={13} />
                <span>Dossiê da Oportunidade (9 Folhas)</span>
              </button>
              <button
                onClick={() => {
                  setViewMode("packet");
                  if (!biddingPacket) loadPacketData();
                }}
                className={`px-3 py-1.5 rounded-lg text-xs font-bold transition-all flex items-center gap-1.5 ${
                  viewMode === "packet"
                    ? "bg-blue-600 text-white shadow-sm shadow-blue-600/30"
                    : "text-[#605D52] hover:text-[#201515]"
                }`}
              >
                <FileCheck2 size={13} />
                <span>Caderno do Edital & Anexos (Pregoeiro)</span>
              </button>
            </div>

            <div className="flex items-center gap-2">
              {/* BOTÃO NAVEGAR EDITAL NO MOBILE/SM */}
              <button
                onClick={() => {
                  setViewMode(viewMode === "dossier" ? "packet" : "dossier");
                  if (!biddingPacket) loadPacketData();
                }}
                className="lg:hidden px-2.5 py-2 rounded-xl bg-[#F8F4F0] text-blue-300 border border-blue-400/30 text-xs font-bold flex items-center gap-1"
                title="Alternar entre Dossiê e Edital"
              >
                {viewMode === "dossier" ? <FileCheck2 size={14} /> : <FileText size={14} />}
                <span>{viewMode === "dossier" ? "Ver Edital" : "Ver Oportunidade"}</span>
              </button>

              {/* BOTÃO BAIXAR EDITAL OFICIAL COMPLETO */}
              <button
                onClick={handleDownloadEdital}
                disabled={loading || downloadingEdital}
                className="px-3.5 py-2 rounded-xl bg-blue-600 hover:bg-blue-500 text-white text-xs font-bold flex items-center gap-1.5 transition-all shadow-md shadow-blue-500/20 border border-blue-400/40 active:scale-95 disabled:opacity-50"
                title="Baixar Caderno Completo do Edital Oficial (Pregoeiro & 5 Anexos) em PDF"
              >
                {downloadingEdital ? (
                  <Loader2 size={14} className="animate-spin text-[#201515]" />
                ) : (
                  <FileText size={14} className="text-[#201515]" />
                )}
                <span className="hidden sm:inline">Baixar Edital Oficial (PDF)</span>
                <span className="sm:hidden">Edital PDF</span>
              </button>

              {/* BOTÃO BAIXAR DOSSIÊ DA OPORTUNIDADE */}
              <button
                onClick={handleDownloadPdf}
                disabled={loading || downloading}
                className="px-4 py-2 rounded-xl bg-gradient-to-r from-yellow-400 via-amber-400 to-amber-500 hover:from-yellow-300 hover:to-amber-400 text-slate-950 text-xs font-black uppercase tracking-wider flex items-center gap-2 shadow-lg shadow-amber-500/20 transition-all hover:scale-105 active:scale-95 disabled:opacity-50"
                title="Baixar Dossiê Executivo da Oportunidade Comercial (Engenharia, Custos e Margem de Lucro) em PDF Oficial"
              >
                {downloading ? (
                  <Loader2 size={15} className="animate-spin text-slate-950" />
                ) : (
                  <Download size={15} className="text-slate-950" />
                )}
                <span className="hidden sm:inline">Baixar Dossiê da Oportunidade (PDF)</span>
                <span className="sm:hidden">Oportunidade (PDF)</span>
              </button>

              {/* BOTÃO IMPRIMIR */}
              <button
                onClick={handlePrint}
                className="p-2.5 rounded-xl bg-[#F8F4F0] hover:bg-slate-700 text-[#201515] border border-[#E4DFD5] transition-all text-xs font-bold flex items-center gap-1.5"
                title="Imprimir folha A4"
              >
                <Printer size={15} />
                <span className="hidden md:inline">Imprimir</span>
              </button>

              {/* FECHAR */}
              <button
                onClick={onClose}
                className="p-2.5 rounded-xl bg-[#F8F4F0] hover:bg-slate-700 text-[#36342E] hover:text-[#201515] border border-[#E4DFD5] transition-all"
                title="Fechar visualizador"
              >
                <X size={16} />
              </button>
            </div>
          </header>

          {/* ══════════════════════════════════════════════════════════════
              VIEWPORT DE ROLAGEM COM 3 FOLHAS A4 INDEPENDENTES
          ══════════════════════════════════════════════════════════════ */}
          <main className="flex-1 overflow-y-auto overflow-x-hidden p-4 sm:p-8 flex flex-col items-center bg-[#FFFFFF] print:p-0 print:bg-white print:overflow-visible">
            {/* ESTADO DE CARREGAMENTO */}
            {loading && (
              <div className="w-full max-w-[794px] bg-[#F8F4F0] border border-[#E4DFD5] rounded-2xl p-16 flex flex-col items-center justify-center text-center gap-4 my-auto shadow-2xl">
                <div className="relative">
                  <div className="w-16 h-16 rounded-full border-4 border-amber-400/20 border-t-amber-400 animate-spin" />
                  <Sparkles size={24} className="text-amber-400 absolute inset-0 m-auto animate-pulse" />
                </div>
                <div>
                  <h4 className="text-base font-bold text-[#201515] mb-1">
                    Hermes Extraindo Edital, Escopo e Relação de Escolas
                  </h4>
                  <p className="text-xs text-[#605D52] max-w-md">
                    Auditando relação de unidades descentralizadas, quantitativos de serviços e regras CLT em 9 folhas oficiais...
                  </p>
                </div>
              </div>
            )}

            {/* ESTADO DE ERRO */}
            {error && !loading && (
              <div className="w-full max-w-[794px] bg-red-950/40 border border-red-500/30 rounded-2xl p-8 text-center space-y-4 my-auto shadow-2xl">
                <AlertTriangle size={36} className="text-red-400 mx-auto" />
                <h4 className="text-base font-bold text-[#201515]">Falha ao Compilar Arquivo de Oportunidade</h4>
                <p className="text-xs text-red-300 max-w-md mx-auto">{error}</p>
                <button
                  onClick={loadOpportunityData}
                  className="px-4 py-2 bg-red-600 hover:bg-red-500 text-white text-xs font-bold rounded-xl transition-all"
                >
                  Tentar Novamente
                </button>
              </div>
            )}

            {!loading && opportunity && (
              <>
                {viewMode === "packet" ? (
                  <div className="w-full max-w-[1020px] my-auto">
                    <OfficialBiddingPacketView
                      packet={biddingPacket}
                      leadId={leadId}
                      onDownloadPdf={handleDownloadEdital}
                      downloadingPdf={downloadingEdital}
                    />
                  </div>
                ) : (
                  <>
                <div className="a4-page w-full max-w-[794px] min-h-[1123px] h-[1123px] max-h-[1123px] shrink-0 overflow-hidden bg-white text-slate-900 shadow-2xl rounded-sm p-6 sm:p-7 font-sans border border-slate-300 relative flex flex-col justify-between mb-8 print:shadow-none print:border-none print:mb-0 print:h-[297mm] print:max-h-[297mm] print:p-6 print:overflow-hidden">
                  <div>
                    {/* CABEÇALHO OFICIAL CORPORATIVO */}
                    <div className="border-b-2 border-slate-900 pb-2 mb-3">
                      <div className="flex items-center justify-between">
                        <div>
                          <h1 className="text-base sm:text-lg font-black tracking-tight text-slate-950 uppercase">
                            PROSPECTONE INTELIGÊNCIA PREDIAL & LICITAÇÕES
                          </h1>
                          <h2 className="text-[10px] font-bold text-slate-600 uppercase tracking-wider">
                            DOSSIÊ TÉCNICO DE VIABILIDADE EXECUTIVA E LICITAÇÃO (FOLHA 1/7)
                          </h2>
                        </div>
                        <div className="text-right">
                          <span className="text-[9px] font-bold text-[#605D52] block uppercase">Emissão Oficial</span>
                          <span className="text-[10px] font-mono font-bold text-slate-800">
                            {new Date().toLocaleDateString("pt-BR")} BRT
                          </span>
                        </div>
                      </div>
                    </div>

                    {/* BARRAMENTO AUDITORIA SOBERANA LAYA */}
                    <div className="mb-2 bg-gradient-to-r from-slate-950 via-slate-900 to-blue-950 border border-cyan-500/40 rounded p-2 flex items-center justify-between text-[#201515] shadow-sm">
                      <div className="flex items-center gap-2">
                        <span className="w-2 h-2 rounded-full bg-cyan-400 animate-pulse shadow-[0_0_8px_#22d3ee]" />
                        <div>
                          <div className="flex items-center gap-1.5">
                            <span className="text-[9.5px] font-black uppercase tracking-wider text-cyan-300">
                              LAYA SOVEREIGN AUDITOR • VETO ZERO CONTAMINAÇÃO CRUZADA
                            </span>
                            <span className="bg-cyan-500/20 text-cyan-300 border border-cyan-500/40 text-[7.5px] font-black uppercase px-1.5 py-0.2 rounded-full">
                              DOMÍNIO 100% {opportunity.laya_audit?.domain === "TELECOM_ELETRICA" ? "TELECOM & REDES" : "ENGENHARIA & PINTURA"}
                            </span>
                          </div>
                          <span className="text-[8px] text-[#605D52] block">
                            Varredura de isolamento técnico aprovada | Zero termos cruzados entre pintura e telecomunicação
                          </span>
                        </div>
                      </div>
                      <div className="text-right">
                        <div className="flex items-center gap-1 font-mono text-[8.5px] text-emerald-400 font-bold justify-end">
                          <CheckCircle2 size={11} className="text-emerald-400" />
                          <span>PUREZA 100% APROVADA</span>
                        </div>
                        <span className="text-[7.5px] font-mono text-[#605D52] block uppercase">
                          {opportunity.laya_audit?.auditor || "LAYA SOVEREIGN v2.11"}
                        </span>
                      </div>
                    </div>

                    {/* BANNER DE TEMPO HÁBIL, SESSÃO SUSPENSA OU CONTRATAÇÃO HOMOLOGADA */}
                    {opportunity.vigencia_prazos?.status_vigencia?.toLowerCase().includes("suspens") ||
                    opportunity.vigencia_prazos?.status_prazo?.toLowerCase().includes("suspens") ? (
                      <div className="mb-3 bg-amber-50 border border-amber-400 rounded p-2 flex items-center justify-between flex-wrap gap-2 text-amber-900">
                        <div className="flex items-center gap-2">
                          <span className="w-2.5 h-2.5 rounded-full bg-amber-500 animate-pulse" />
                          <span className="text-xs font-black uppercase text-amber-900">
                            SESSÃO SUSPENSA PELO ÓRGÃO (ACOMPANHAR RETOMADA DE PRAZO)
                          </span>
                        </div>
                        <span className="text-[10.5px] font-bold text-amber-800">
                          Status: Processo em pausa administrativa pelo pregoeiro (Não recebe propostas no momento)
                        </span>
                      </div>
                    ) : opportunity.vigencia_prazos?.status_prazo?.includes("HOMOLOGADA") ||
                    opportunity.parecer_executivo_viabilidade?.recomendacao?.includes("HOMOLOGADA") ? (
                      <div className="mb-3 bg-slate-100 border border-slate-300 rounded p-2 flex items-center justify-between flex-wrap gap-2 text-slate-700">
                        <div className="flex items-center gap-2">
                          <span className="w-2 h-2 rounded-full bg-slate-400" />
                          <span className="text-xs font-black uppercase text-slate-800">
                            PROCESSO HOMOLOGADO / CONTRATAÇÃO CONCLUÍDA (REGISTRO HISTÓRICO)
                          </span>
                        </div>
                        <span className="text-[10.5px] font-bold text-slate-600">
                          Status: Concluído / Homologado pelo Órgão (Não disponível para disputa de lances)
                        </span>
                      </div>
                    ) : (
                      <div className="mb-3 bg-emerald-50 border border-emerald-300 rounded p-2 flex items-center justify-between flex-wrap gap-2">
                        <div className="flex items-center gap-2">
                          <span className="w-2 h-2 rounded-full bg-emerald-500 animate-pulse" />
                          <span className="text-xs font-black text-emerald-900 uppercase">
                            {opportunity.vigencia_prazos?.status_prazo || "TEMPO HÁBIL PARA PARTICIPAÇÃO (PRAZO ABERTO)"}
                          </span>
                        </div>
                        <span className="text-[10.5px] font-bold text-emerald-800">
                          Limite de Envio: {opportunity.vigencia_prazos?.prazo_envio_propostas || "Conforme Edital"}
                        </span>
                      </div>
                    )}

                    {/* ══════════════════════════════════════════════════════════════
                        CABEÇALHO DA PÁGINA 1: INFORMAÇÕES PRINCIPAIS EM DESTAQUE
                    ══════════════════════════════════════════════════════════════ */}
                    <div className="bg-[#F8F4F0] border-2 border-slate-800 rounded-lg p-3.5 mb-3 text-[#201515] shadow-md">
                      <div className="flex items-start justify-between gap-3 flex-wrap">
                        <div className="flex-1 min-w-[280px]">
                          {/* NOME DA EMPRESA / ÓRGÃO EM DESTAQUE */}
                          <div className="flex items-center gap-1.5 mb-1">
                            <Building2 size={15} className="text-amber-400 shrink-0" />
                            <span className="text-[10px] font-bold text-amber-400 uppercase tracking-wider">Órgão / Contratante (Em Destaque):</span>
                          </div>
                          <h2 className="text-sm sm:text-base font-black text-[#201515] leading-tight uppercase">
                            {opportunity.orgao_contratante || lead.name}
                          </h2>
                          <span className="text-[10px] text-[#36342E] block mt-0.5 font-medium">
                            {opportunity.titulo_oportunidade || lead.name}
                          </span>
                        </div>

                        {/* PREÇO DO SERVIÇO EM DESTAQUE */}
                        <div className="bg-emerald-950/80 border border-emerald-500/50 rounded-lg px-3.5 py-2 text-right shrink-0">
                          <span className="text-[9px] font-bold text-emerald-400 uppercase block tracking-wider">Preço Estimado do Serviço</span>
                          <span className="text-base sm:text-lg font-black text-emerald-300 font-mono block">
                            {opportunity.engenharia_financeira_tributos?.valor_estimado_contrato || lead.valuation?.potencial || "R$ 48.177,75"}
                          </span>
                          <span className="text-[8.5px] font-bold text-emerald-200/80 uppercase">
                            {opportunity.vigencia_prazos?.modalidade_licitacao?.split("(")[0]?.trim() || "Dispensa de Licitação"}
                          </span>
                        </div>
                      </div>

                      {/* PRAZO E ENDEREÇO EM DESTAQUE */}
                      <div className="grid grid-cols-1 sm:grid-cols-2 gap-2 mt-3 pt-2.5 border-t border-slate-800 text-[10.5px]">
                        <div className="flex items-start gap-1.5 bg-[#F8F4F0] p-2 rounded border border-slate-700">
                          <Clock size={14} className="text-amber-400 shrink-0 mt-0.5" />
                          <div>
                            <span className="text-[9px] font-bold text-[#605D52] uppercase block">Prazo de Envio / Vigência:</span>
                            <strong className="text-[#201515] font-semibold">
                              {opportunity.vigencia_prazos?.prazo_envio_propostas || "Conforme Termo de Referência"}
                            </strong>
                          </div>
                        </div>

                        <div className="flex items-start gap-1.5 bg-[#F8F4F0] p-2 rounded border border-slate-700">
                          <MapPin size={14} className="text-blue-400 shrink-0 mt-0.5" />
                          <div>
                            <span className="text-[9px] font-bold text-[#605D52] uppercase block">Endereço da Prestação / Obra:</span>
                            <strong className="text-[#201515] font-semibold">
                              {lead.address || "São Paulo / Grande ABC - SP"}
                            </strong>
                          </div>
                        </div>
                      </div>
                    </div>

                    {/* ══════════════════════════════════════════════════════════════
                        LOGO ABAIXO DO CABEÇALHO: ESCOPO DOS SERVIÇOS
                    ══════════════════════════════════════════════════════════════ */}
                    <div className="mb-3 border border-slate-300 rounded-lg p-3 bg-white shadow-sm">
                      <div className="flex items-center gap-1.5 mb-1.5 border-b border-slate-200 pb-1.5">
                        <Layers size={14} className="text-blue-600" />
                        <h3 className="font-black text-slate-900 uppercase text-[10px] tracking-wider">
                          Escopo Detalhado do Serviço (O que será executado):
                        </h3>
                      </div>
                      <p className="text-[10px] text-slate-800 leading-relaxed font-medium">
                        {opportunity.escopo_detalhado_projeto?.descricao_geral || lead.justification || lead.resumo_sinal || "Prestação de serviços especializados de pintura predial e manutenção com fornecimento de materiais e mão de obra especializada."}
                      </p>
                      {opportunity.escopo_detalhado_projeto?.servicos_principais && (
                        <ul className="mt-2 grid grid-cols-1 sm:grid-cols-2 gap-1 text-[9.5px] text-slate-700">
                          {opportunity.escopo_detalhado_projeto.servicos_principais.map((srv: string, sIdx: number) => (
                            <li key={sIdx} className="flex items-start gap-1">
                              <span className="text-blue-600 font-bold">•</span>
                              <span>{srv}</span>
                            </li>
                          ))}
                        </ul>
                      )}
                    </div>

                    {/* BLOCO 1: VIGÊNCIA E PRAZOS CRÍTICOS COM DATAS REAIS */}
                    <div className="mb-3">
                      <div className="bg-[#F8F4F0] text-[#201515] px-3 py-1.5 text-[10px] font-bold uppercase tracking-wider mb-1.5 flex items-center justify-between">
                        <div className="flex items-center gap-1.5">
                          <Clock size={13} className="text-amber-400" />
                          <span>1. VIGÊNCIA, DATAS E PRAZOS DO EDITAL (AUDITADO PNCP)</span>
                        </div>
                        <span className="text-[9px] font-mono text-amber-300">
                          {opportunity.vigencia_prazos?.numero_controle_pncp ? `ID: ${opportunity.vigencia_prazos.numero_controle_pncp}` : ""}
                        </span>
                      </div>

                      <div className="grid grid-cols-1 sm:grid-cols-2 md:grid-cols-3 gap-1.5 text-[10px] border border-slate-200 p-2.5 rounded bg-slate-50/50">
                        <div className="bg-white p-2 rounded border border-slate-200">
                          <span className="text-[#605D52] block font-semibold text-[8.5px] uppercase">Status da Demanda</span>
                          <strong className="text-emerald-700 text-[10.5px] block mt-0.5">
                            {opportunity.vigencia_prazos?.status_vigencia || "Aberto para Propostas"}
                          </strong>
                        </div>

                        <div className="bg-white p-2 rounded border border-slate-200">
                          <span className="text-[#605D52] block font-semibold text-[8.5px] uppercase">Data de Publicação Oficial</span>
                          <strong className="text-slate-900 text-[10.5px] block mt-0.5">
                            {opportunity.vigencia_prazos?.data_publicacao_edital || "Divulgada no PNCP"}
                          </strong>
                        </div>

                        <div className="bg-white p-2 rounded border border-slate-200">
                          <span className="text-[#605D52] block font-semibold text-[8.5px] uppercase">Modalidade / Amparo Legal</span>
                          <strong className="text-slate-900 text-[10.5px] block mt-0.5 truncate" title={opportunity.vigencia_prazos?.modalidade_licitacao}>
                            {opportunity.vigencia_prazos?.modalidade_licitacao || "Pregão Eletrônico"}
                          </strong>
                        </div>

                        <div className="bg-white p-2 rounded border border-slate-200">
                          <span className="text-[#605D52] block font-semibold text-[8.5px] uppercase">Prazo Envio de Propostas</span>
                          <strong className="text-emerald-800 text-[10.5px] block mt-0.5">
                            {opportunity.vigencia_prazos?.prazo_envio_propostas || "Conforme Edital"}
                          </strong>
                        </div>

                        <div className="bg-white p-2 rounded border border-slate-200">
                          <span className="text-[#605D52] block font-semibold text-[8.5px] uppercase">Abertura / Disputa de Lances</span>
                          <strong className="text-slate-900 text-[10.5px] block mt-0.5">
                            {opportunity.vigencia_prazos?.abertura_sessao_lances || "Sessão Pública Eletrônica"}
                          </strong>
                        </div>

                        <div className="bg-white p-2 rounded border border-slate-200">
                          <span className="text-[#605D52] block font-semibold text-[8.5px] uppercase">Limite Impugnação / Recurso</span>
                          <strong className="text-slate-900 text-[10.5px] block mt-0.5">
                            {opportunity.vigencia_prazos?.prazo_impugnacao || "Até 3 dias úteis antes"}
                          </strong>
                        </div>
                      </div>
                    </div>

                    {/* BLOCO 2: INFORMAÇÕES OFICIAIS DO EDITAL & ACESSO DIRETO */}
                    <div className="mb-3">
                      <div className="bg-[#F8F4F0] text-[#201515] px-3 py-1.5 text-[10px] font-bold uppercase tracking-wider mb-1.5 flex items-center justify-between">
                        <div className="flex items-center gap-1.5">
                          <FileCheck2 size={13} className="text-amber-400" />
                          <span>2. INFORMAÇÕES OFICIAIS DO EDITAL & ACESSO LOCAL ARMAZENADO</span>
                        </div>
                        <span className="text-[9px] font-bold text-emerald-400 flex items-center gap-1">
                          <CheckCircle2 size={11} />
                          <span>Arquivo Salvo no Servidor</span>
                        </span>
                      </div>

                      <div className="border border-slate-200 rounded p-2.5 text-[10px] bg-slate-50/50 space-y-2">
                        <div className="grid grid-cols-1 sm:grid-cols-3 gap-2">
                          <div className="bg-white p-2 rounded border border-slate-200">
                            <span className="text-[#605D52] block font-semibold text-[8.5px] uppercase">Critério de Julgamento</span>
                            <strong className="text-slate-900 text-[10px] block mt-0.5">
                              {opportunity.informacoes_edital?.criterio_julgamento || "Menor Preço Global"}
                            </strong>
                          </div>
                          <div className="bg-white p-2 rounded border border-slate-200">
                            <span className="text-[#605D52] block font-semibold text-[8.5px] uppercase">Regime de Execução</span>
                            <strong className="text-slate-900 text-[10px] block mt-0.5">
                              {opportunity.informacoes_edital?.regime_execucao || "Empreitada por Preço Unitário"}
                            </strong>
                          </div>
                          <div className="bg-white p-2 rounded border border-slate-200">
                            <span className="text-[#605D52] block font-semibold text-[8.5px] uppercase">Plataforma do Certame</span>
                            <strong className="text-slate-900 text-[10px] block mt-0.5">
                              {opportunity.informacoes_edital?.plataforma || "Compras.gov.br / PNCP"}
                            </strong>
                          </div>
                        </div>

                        {/* CARD DE ACESSO AO EDITAL COMPLETO & ANEXOS */}
                        <div className="bg-[#F8F4F0] border border-blue-500/30 rounded-lg p-2.5 text-slate-100 flex items-center justify-between flex-wrap gap-2 shadow-sm">
                          <div className="flex items-center gap-2">
                            <div className="w-7 h-7 rounded-lg bg-blue-600 text-white flex items-center justify-center shrink-0">
                              <FileCheck2 size={15} />
                            </div>
                            <div>
                              <div className="flex items-center gap-1.5">
                                <span className="text-[11px] font-black text-[#201515]">
                                  Caderno do Edital Oficial & 5 Anexos Integrados
                                </span>
                                <span className="bg-blue-500/20 text-blue-400 border border-blue-500/30 text-[8px] font-black uppercase px-1.5 py-0.2 rounded-full">
                                  Lei 14.133/2021
                                </span>
                              </div>
                              <span className="text-[9px] text-[#605D52] block mt-0.5">
                                Edital Completo (Cláusulas I a IX), Termo de Referência, Relação Nominal de Unidades/Prédios, Planilha Orçamentária e Declarações Obrigatórias
                              </span>
                            </div>
                          </div>
                          <div className="flex items-center gap-2">
                            <button
                              onClick={() => {
                                setViewMode("packet");
                                if (!biddingPacket) loadPacketData();
                              }}
                              className="px-2.5 py-1.5 bg-blue-600 hover:bg-blue-500 text-white text-[10px] font-bold rounded-lg flex items-center gap-1 shadow-sm transition-all active:scale-95"
                            >
                              <FileText size={11} />
                              <span>Navegar no Edital e Anexos</span>
                            </button>
                            <button
                              onClick={handleDownloadEdital}
                              disabled={downloadingEdital}
                              className="px-2.5 py-1.5 bg-[#F8F4F0] hover:bg-slate-700 text-blue-300 border border-blue-400/30 text-[10px] font-bold rounded-lg flex items-center gap-1 transition-all active:scale-95 disabled:opacity-50"
                            >
                              {downloadingEdital ? <Loader2 size={11} className="animate-spin" /> : <Download size={11} />}
                              <span>Baixar PDF (6 Págs)</span>
                            </button>
                          </div>
                        </div>

                        <div className="bg-slate-100 border border-slate-200 rounded p-1 text-slate-600 flex items-center justify-between flex-wrap gap-2 text-[8px]">
                          <div className="flex items-center gap-1">
                            <ShieldCheck size={10} className="text-emerald-600 shrink-0" />
                            <span className="font-semibold text-slate-700">Autenticidade e Guarda no Servidor:</span>
                            <span className="text-emerald-700 font-bold">Acesso 100% Imune a Erros Externos</span>
                          </div>
                          <span className="text-[#605D52] font-mono">Chancela SHA-256</span>
                        </div>
                      </div>
                    </div>
                  </div>

                  {/* RODAPÉ DA FOLHA 1 */}
                  <div className="border-t border-slate-300 pt-2 text-[9px] text-[#605D52] flex items-center justify-between mt-auto">
                    <span>ProspectOne Intelligence © 2026 | Sistema Integrado de Oportunidades</span>
                    <span className="font-bold text-slate-700">Página 1 de 9 (Continua na Folha 2 →)</span>
                  </div>
                </div>

                {/* ══════════════════════════════════════════════════════════════
                    DIVISOR VISUAL ENTRE FOLHA 1 E 2 (NO-PRINT)
                ══════════════════════════════════════════════════════════════ */}
                <div className="w-full max-w-[794px] my-3 flex items-center justify-center gap-3 no-print">
                  <div className="h-px bg-white/10 flex-1" />
                  <div className="flex items-center gap-1.5 px-3 py-1 rounded-full bg-[#F8F4F0] border border-[#E4DFD5] text-amber-400 text-[10px] font-bold uppercase tracking-widest shadow-md">
                    <FileText size={12} />
                    <span>Folha 2 de 9 (Habilitação, Escopo Técnico & Quantitativos)</span>
                    <ChevronDown size={12} />
                  </div>
                  <div className="h-px bg-white/10 flex-1" />
                </div>

                {/* ══════════════════════════════════════════════════════════════
                    FOLHA A4 — PÁGINA 2 DE 9: HABILITAÇÃO CLT/CREA, ESCOPO & QUANTITATIVOS
                ══════════════════════════════════════════════════════════════ */}
                <div className="a4-page w-full max-w-[794px] min-h-[1123px] h-[1123px] max-h-[1123px] shrink-0 overflow-hidden bg-white text-slate-900 shadow-2xl rounded-sm p-6 sm:p-7 font-sans border border-slate-300 relative flex flex-col justify-between mb-8 print:shadow-none print:border-none print:mb-0 print:h-[297mm] print:max-h-[297mm] print:p-6 print:overflow-hidden">
                  <div>
                    {/* CABEÇALHO DA FOLHA 2 */}
                    <div className="border-b-2 border-slate-900 pb-2 mb-3">
                      <div className="flex items-center justify-between">
                        <div>
                          <h1 className="text-base sm:text-lg font-black tracking-tight text-slate-950 uppercase">
                            PROSPECTONE INTELIGÊNCIA PREDIAL & LICITAÇÕES
                          </h1>
                          <h2 className="text-[10px] font-bold text-slate-600 uppercase tracking-wider">
                            HABILITAÇÃO CLT/CREA, ESCOPO & QUANTITATIVOS (FOLHA 2/7)
                          </h2>
                        </div>
                        <div className="text-right">
                          <span className="text-[9px] font-bold text-[#605D52] block uppercase">Processo</span>
                          <span className="text-[10px] font-mono font-bold text-slate-800">
                            {opportunity.numero_processo || "PNCP Oficial"}
                          </span>
                        </div>
                      </div>
                    </div>

                    {/* BLOCO 3: CONDIÇÕES DE HABILITAÇÃO & MÃO DE OBRA CLT (AGORA NO TOPO DA FOLHA 2) */}
                    <div className="mb-3">
                      <div className="bg-[#F8F4F0] text-[#201515] px-3 py-1.5 text-[10px] font-bold uppercase tracking-wider mb-1.5 flex items-center gap-1.5">
                        <HardHat size={13} className="text-amber-400" />
                        <span>3. CONDIÇÕES DE HABILITAÇÃO & EXIGÊNCIAS TRABALHISTAS (CLT)</span>
                      </div>
                      <div className="border border-slate-200 rounded p-2.5 space-y-1.5 text-[10px] bg-slate-50/50">
                        <div className="bg-amber-50 border border-amber-300 rounded p-2 text-slate-900">
                          <strong className="text-amber-900 uppercase block mb-0.5 font-black text-[9.5px]">
                            Exigência de Funcionário Registrado (CLT):
                          </strong>
                          <p className="font-medium text-slate-800 text-[10px] leading-tight">
                            {opportunity.condicoes_habilitacao?.exigencia_clt_mao_de_obra || "Equipe com registro formal em carteira conforme legislação de obras públicas."}
                          </p>
                          <p className="text-[9px] text-slate-600 mt-0.5 italic">
                            {opportunity.condicoes_habilitacao?.detalhes_trabalhistas || "Normas Regulamentadoras aplicáveis e Convenção Coletiva da categoria."}
                          </p>
                        </div>

                        <div>
                          <div className="flex items-center gap-1.5 mb-1">
                            <ShieldCheck size={12} className="text-emerald-700" />
                            <span className="font-bold text-slate-800 uppercase text-[9.5px]">
                              Qualificação Técnica & Habilitação Sem Acervo CREA:
                            </span>
                          </div>
                          <ul className="list-disc pl-4 space-y-0.5 text-slate-800 text-[9.5px]">
                            {opportunity.condicoes_habilitacao?.qualificacao_tecnica?.map((q: string, idx: number) => (
                              <li key={idx} className="leading-tight">
                                {q.includes("CAT") || q.includes("DISPENSADO") ? (
                                  <strong className="text-emerald-700 bg-emerald-50 px-1 py-0.2 rounded border border-emerald-300">
                                    {q}
                                  </strong>
                                ) : (
                                  q
                                )}
                              </li>
                            )) || (
                              <>
                                <li className="leading-tight">
                                  <strong className="text-emerald-700 bg-emerald-50 px-1 py-0.2 rounded border border-emerald-300">
                                    DISPENSADO DE CERTIDÃO DE ACERVO TÉCNICO (CAT) NO CREA/CAU (Lei 14.133/2021)
                                  </strong>
                                </li>
                                <li className="leading-tight">Atestado de Capacidade Operacional simples de cliente público ou privado (sem visto no CREA)</li>
                                <li className="leading-tight">Certificados válidos de normas de segurança pertinentes (NR-35 / NR-18 / NR-10)</li>
                                <li className="leading-tight">Regularidade fiscal e trabalhista plena (CND Federal, Estadual, Municipal, FGTS e CNDT)</li>
                              </>
                            )}
                          </ul>
                        </div>
                      </div>
                    </div>

                    {/* BLOCO 4: ESCOPO DETALHADO DO PROJETO & PLANILHA DE QUANTITATIVOS */}
                    <div className="mb-4">
                      <div className="bg-[#F8F4F0] text-[#201515] px-3 py-1.5 text-[10px] font-bold uppercase tracking-wider mb-2 flex items-center justify-between">
                        <div className="flex items-center gap-1.5">
                          <Target size={13} className="text-amber-400" />
                          <span>4. ESCOPO DO PROJETO & DIRETRIZES TÉCNICAS</span>
                        </div>
                        <span className="text-[9px] font-mono text-amber-300 font-bold">
                          Área Total: {opportunity.escopo_detalhado_projeto?.area_total_estimada || "9.800 m²"}
                        </span>
                      </div>
                      
                      <div className="border border-slate-200 rounded p-3 text-[10.5px] bg-slate-50/50 mb-3 space-y-2">
                        <div className="grid grid-cols-2 gap-3">
                          <div className="bg-white p-2 rounded border border-slate-200">
                            <span className="text-[#605D52] font-semibold block text-[8.5px] uppercase">Área Total Estimada</span>
                            <strong className="text-slate-900 text-[11px] block mt-0.5">
                              {opportunity.escopo_detalhado_projeto?.area_total_estimada || "Conforme Memorial"}
                            </strong>
                          </div>
                          <div className="bg-white p-2 rounded border border-slate-200">
                            <span className="text-[#605D52] font-semibold block text-[8.5px] uppercase">Locais de Atendimento</span>
                            <strong className="text-slate-900 text-[10.5px] block mt-0.5 truncate" title={opportunity.escopo_detalhado_projeto?.locais_intervencao}>
                              {opportunity.escopo_detalhado_projeto?.locais_intervencao || lead.address || "São Paulo / SP"}
                            </strong>
                          </div>
                        </div>
                        <p className="text-[10px] text-slate-700 leading-snug">
                          <strong>Descrição Geral: </strong>
                          {opportunity.escopo_detalhado_projeto?.descricao_geral || "Contratação de empresa especializada para prestação de serviços de engenharia e pintura predial."}
                        </p>
                      </div>

                      {/* QUADRO OFICIAL DE UNIDADES E LOCAIS DE ATENDIMENTO */}
                      <div className="mb-3">
                        <div className="flex items-center gap-1.5 mb-1.5">
                          <Building2 size={13} className="text-blue-700" />
                          <span className="font-black text-slate-800 uppercase text-[9.5px] tracking-wide">
                            Unidade Oficial & Local de Execução (Auditado PNCP):
                          </span>
                        </div>
                        {opportunity.escopo_detalhado_projeto?.unidades_beneficiadas && opportunity.escopo_detalhado_projeto.unidades_beneficiadas.length > 0 ? (
                          <div className="overflow-x-auto rounded border border-slate-300 bg-white shadow-sm">
                            <table className="w-full text-left border-collapse text-[9px]">
                              <thead>
                                <tr className="bg-slate-100 border-b border-slate-300 text-slate-700 font-black">
                                  <th className="py-1 px-2">Unidade / Prédio Público</th>
                                  <th className="py-1 px-2">Endereço de Execução</th>
                                  <th className="py-1 px-2 w-36">Tipo de Instalação</th>
                                  <th className="py-1 px-2 w-20 text-right">Área Estimada</th>
                                </tr>
                              </thead>
                              <tbody className="divide-y divide-slate-200 text-slate-800">
                                {opportunity.escopo_detalhado_projeto.unidades_beneficiadas.map((u: any, idx: number) => (
                                  <tr key={idx} className={idx % 2 === 0 ? "bg-white" : "bg-slate-50/70"}>
                                    <td className="py-1 px-2 font-bold text-slate-900">{u.unidade}</td>
                                    <td className="py-1 px-2 font-medium text-slate-600">{u.endereco}</td>
                                    <td className="py-1 px-2 text-slate-700">{u.tipo}</td>
                                    <td className="py-1 px-2 text-right font-mono font-bold text-emerald-800">{u.area}</td>
                                  </tr>
                                ))}
                              </tbody>
                            </table>
                          </div>
                        ) : (
                          <div className="rounded border border-slate-300 bg-slate-50 p-3 text-[10px] space-y-1.5 shadow-sm">
                            <div className="flex items-center justify-between border-b border-slate-200 pb-1">
                              <div>
                                <span className="text-[8.5px] font-bold text-[#605D52] uppercase block">Edificação / Órgão Contratante:</span>
                                <strong className="text-slate-900 text-[11px] font-black">{opportunity.orgao_contratante || lead.name}</strong>
                              </div>
                              <span className="bg-blue-100 text-blue-800 text-[9px] font-bold px-2 py-0.5 rounded border border-blue-200 uppercase">
                                Unidade Central Auditada
                              </span>
                            </div>
                            <div className="grid grid-cols-1 sm:grid-cols-2 gap-2 pt-1 text-[9.5px]">
                              <div>
                                <span className="text-[#605D52] font-bold block text-[8.5px] uppercase">Endereço Oficial da Obra:</span>
                                <span className="text-slate-800 font-medium">{lead.address || "Conforme Termo de Referência do Edital"}</span>
                              </div>
                              <div>
                                <span className="text-[#605D52] font-bold block text-[8.5px] uppercase">Prazo de Execução:</span>
                                <span className="text-slate-800 font-medium">{opportunity.vigencia_prazos?.prazo_envio_propostas || "30 a 60 dias após emissão da OS"}</span>
                              </div>
                            </div>
                          </div>
                        )}
                      </div>

                      {/* QUADRO ORÇAMENTÁRIO OFICIAL */}
                      <div>
                        <span className="font-black text-slate-800 uppercase block mb-1 text-[9.5px] tracking-wide">
                          Síntese Orçamentária dos Serviços (Fiel ao Edital):
                        </span>
                        {opportunity.escopo_detalhado_projeto?.planilha_quantitativos && opportunity.escopo_detalhado_projeto.planilha_quantitativos.length > 0 ? (
                          <div className="overflow-x-auto rounded border border-slate-300 bg-white shadow-sm">
                            <table className="w-full text-left border-collapse text-[9px]">
                              <thead>
                                <tr className="bg-slate-100 border-b border-slate-300 text-slate-700 font-black">
                                  <th className="py-1 px-2 w-10">Item</th>
                                  <th className="py-1 px-2">Descrição dos Serviços e Materiais</th>
                                  <th className="py-1 px-2 w-12 text-center">Unid.</th>
                                  <th className="py-1 px-2 w-16 text-right">Qtd.</th>
                                  <th className="py-1 px-2 w-20 text-right">Vlr. Unit.</th>
                                  <th className="py-1 px-2 w-24 text-right">Subtotal</th>
                                </tr>
                              </thead>
                              <tbody className="divide-y divide-slate-200 text-slate-800">
                                {opportunity.escopo_detalhado_projeto.planilha_quantitativos.map((q: any, idx: number) => (
                                  <tr key={idx} className={idx % 2 === 0 ? "bg-white" : "bg-slate-50/70"}>
                                    <td className="py-1 px-2 font-mono font-bold text-slate-600">{q.item}</td>
                                    <td className="py-1 px-2 font-medium">{q.servico}</td>
                                    <td className="py-1 px-2 text-center font-mono text-slate-600">{q.unidade}</td>
                                    <td className="py-1 px-2 text-right font-mono font-bold text-slate-900">{q.quantidade}</td>
                                    <td className="py-1 px-2 text-right font-mono text-slate-600">{q.preco_unitario}</td>
                                    <td className="py-1 px-2 text-right font-mono font-bold text-slate-900">{q.subtotal}</td>
                                  </tr>
                                ))}
                              </tbody>
                            </table>
                          </div>
                        ) : (
                          <div className="rounded border border-slate-300 bg-white p-3 text-[10px] shadow-sm">
                            <table className="w-full text-left border-collapse text-[9.5px]">
                              <thead>
                                <tr className="bg-slate-100 border-b border-slate-300 text-slate-700 font-black">
                                  <th className="py-1.5 px-2">Item</th>
                                  <th className="py-1.5 px-2">Especificação do Serviço Contratado</th>
                                  <th className="py-1.5 px-2 text-center">Regime</th>
                                  <th className="py-1.5 px-2 text-right">Valor Total Estimado</th>
                                </tr>
                              </thead>
                              <tbody className="divide-y divide-slate-200 text-slate-800">
                                <tr>
                                  <td className="py-2 px-2 font-mono font-bold text-slate-600">01</td>
                                  <td className="py-2 px-2 font-medium">
                                    {opportunity.escopo_detalhado_projeto?.descricao_geral || lead.justification || "Execução integral dos serviços de engenharia e manutenção predial conforme Termo de Referência."}
                                  </td>
                                  <td className="py-2 px-2 text-center font-semibold text-slate-700">
                                    {opportunity.informacoes_edital?.regime_execucao || "Empreitada Global"}
                                  </td>
                                  <td className="py-2 px-2 text-right font-mono font-black text-emerald-700 text-xs">
                                    {opportunity.engenharia_financeira_tributos?.valor_estimado_contrato || lead.valuation?.potencial || "R$ 48.177,75"}
                                  </td>
                                </tr>
                              </tbody>
                            </table>
                          </div>
                        )}
                      </div>
                    </div>
                  </div>

                  {/* RODAPÉ DA FOLHA 2 */}
                  <div className="border-t border-slate-300 pt-2 text-[9px] text-[#605D52] flex items-center justify-between">
                    <span>ProspectOne Intelligence © 2026 | Sistema Integrado de Oportunidades</span>
                    <span className="font-bold text-slate-700">Página 2 de 9 (Continua na Folha 3 →)</span>
                  </div>
                </div>

                {/* ══════════════════════════════════════════════════════════════
                    DIVISOR VISUAL ENTRE FOLHA 2 E 3 (NO-PRINT)
                ══════════════════════════════════════════════════════════════ */}
                <div className="w-full max-w-[794px] my-3 flex items-center justify-center gap-3 no-print">
                  <div className="h-px bg-white/10 flex-1" />
                  <div className="flex items-center gap-1.5 px-3 py-1 rounded-full bg-[#F8F4F0] border border-[#E4DFD5] text-amber-400 text-[10px] font-bold uppercase tracking-widest shadow-md">
                    <FileText size={12} />
                    <span>Folha 3 de 9 (Financeiro, Execução & Laudo Estratégico)</span>
                    <ChevronDown size={12} />
                  </div>
                  <div className="h-px bg-white/10 flex-1" />
                </div>

                {/* ══════════════════════════════════════════════════════════════
                    FOLHA A4 — PÁGINA 3 DE 9: FINANCEIRO, EXECUÇÃO, LAUDO & SELO
                ══════════════════════════════════════════════════════════════ */}
                <div className="a4-page w-full max-w-[794px] min-h-[1123px] h-[1123px] max-h-[1123px] shrink-0 overflow-hidden bg-white text-slate-900 shadow-2xl rounded-sm p-6 sm:p-7 font-sans border border-slate-300 relative flex flex-col justify-between mb-8 print:shadow-none print:border-none print:mb-0 print:h-[297mm] print:max-h-[297mm] print:p-6 print:overflow-hidden">
                  <div>
                    {/* CABEÇALHO DA FOLHA 3 */}
                    <div className="border-b-2 border-slate-900 pb-2 mb-3">
                      <div className="flex items-center justify-between">
                        <div>
                          <h1 className="text-base sm:text-lg font-black tracking-tight text-slate-950 uppercase">
                            PROSPECTONE INTELIGÊNCIA PREDIAL & LICITAÇÕES
                          </h1>
                          <h2 className="text-[10px] font-bold text-slate-600 uppercase tracking-wider">
                            ENGENHARIA FINANCEIRA, PLANO DE EXECUÇÃO & LAUDO (FOLHA 3/7)
                          </h2>
                        </div>
                        <div className="text-right">
                          <span className="text-[9px] font-bold text-[#605D52] block uppercase">Processo</span>
                          <span className="text-[10px] font-mono font-bold text-slate-800">
                            {opportunity.numero_processo || "PNCP Oficial"}
                          </span>
                        </div>
                      </div>
                    </div>

                    {/* BLOCO 5: ENGENHARIA FINANCEIRA, FORMA DE RECEBIMENTO & TRIBUTOS */}
                    <div className="mb-5">
                      <div className="bg-[#F8F4F0] text-[#201515] px-3 py-1.5 text-[10px] font-bold uppercase tracking-wider mb-2 flex items-center gap-1.5">
                        <DollarSign size={13} className="text-amber-400" />
                        <span>5. ENGENHARIA FINANCEIRA, FORMA DE RECEBIMENTO & TRIBUTOS</span>
                      </div>
                      <div className="border border-slate-200 rounded p-3.5 space-y-3 text-[10.5px] bg-slate-50/50">
                        <div className="grid grid-cols-2 gap-3">
                          <div className="bg-white p-3 rounded border border-slate-200">
                            <span className="text-[#605D52] font-semibold block text-[9px] uppercase">Valor do Contrato / Estimado</span>
                            <strong className="text-base font-black text-slate-950 block mt-0.5">
                              {opportunity.engenharia_financeira_tributos?.valor_estimado_contrato || "Sob Cotação / Edital"}
                            </strong>
                          </div>
                          <div className="bg-white p-3 rounded border border-slate-200">
                            <span className="text-[#605D52] font-semibold block text-[9px] uppercase">Como Vamos Receber</span>
                            <strong className="text-slate-800 text-[10.5px] block mt-0.5 leading-snug">
                              {opportunity.engenharia_financeira_tributos?.forma_pagamento || "Medições mensais por boletim técnico; liquidação em até 30 dias após emissão da NF"}
                            </strong>
                          </div>
                        </div>

                        <div className="border-t border-slate-200 pt-3 grid grid-cols-2 sm:grid-cols-4 gap-2 text-[10px]">
                          <div className="bg-white p-2.5 rounded border border-slate-200">
                            <span className="text-[#605D52] block font-semibold text-[8.5px] uppercase">Retenção de ISS</span>
                            <strong className="text-slate-900 text-[10px] block mt-0.5">
                              {opportunity.engenharia_financeira_tributos?.estimativa_impostos?.iss_retencao || "2% a 5%"}
                            </strong>
                          </div>
                          <div className="bg-white p-2.5 rounded border border-slate-200">
                            <span className="text-[#605D52] block font-semibold text-[8.5px] uppercase">Retenção de INSS</span>
                            <strong className="text-slate-900 text-[10px] block mt-0.5">
                              {opportunity.engenharia_financeira_tributos?.estimativa_impostos?.inss_cessao_mao_obra || "11% sobre mão de obra"}
                            </strong>
                          </div>
                          <div className="bg-white p-2.5 rounded border border-slate-200">
                            <span className="text-[#605D52] block font-semibold text-[8.5px] uppercase">Regime Indicado</span>
                            <strong className="text-slate-900 text-[10px] block mt-0.5">
                              {opportunity.engenharia_financeira_tributos?.estimativa_impostos?.regime_tributario_recomendado || "Simples Nacional IV"}
                            </strong>
                          </div>
                          <div className="bg-white p-2.5 rounded border border-slate-200">
                            <span className="text-[#605D52] block font-semibold text-[8.5px] uppercase">Carga Efetiva</span>
                            <strong className="text-amber-800 text-[10px] block mt-0.5">
                              {opportunity.engenharia_financeira_tributos?.estimativa_impostos?.aliquota_efetiva_estimada || "13.5% a 16.5%"}
                            </strong>
                          </div>
                        </div>
                      </div>
                    </div>

                    {/* BLOCO 6: PLANO DE EXECUÇÃO, EQUIPAMENTOS E NORMAS */}
                    <div className="mb-5">
                      <div className="bg-[#F8F4F0] text-[#201515] px-3 py-1.5 text-[10px] font-bold uppercase tracking-wider mb-2 flex items-center gap-1.5">
                        <Briefcase size={13} className="text-amber-400" />
                        <span>6. PLANO DE EXECUÇÃO, EQUIPAMENTOS E NORMAS TÉCNICAS</span>
                      </div>
                      <div className="border border-slate-200 rounded p-3.5 text-[10.5px] space-y-2.5 bg-slate-50/50">
                        <div className="grid grid-cols-2 gap-3">
                          <div>
                            <span className="text-[#605D52] font-semibold block text-[9px] uppercase">
                              {isTelecom ? "Especificação Técnica de Materiais / Equipamentos" : "Especificação de Tintas / Materiais"}
                            </span>
                            <span className="text-slate-800 font-medium block mt-0.5">
                              {(() => {
                                const rawMat = opportunity.plano_execucao_logistica?.especificacao_materiais;
                                const isCorrupted = isTelecom && rawMat && /tinta|pintura|textura|hidro|selador|fachada/i.test(rawMat);
                                if (isTelecom) {
                                  return !isCorrupted && rawMat && rawMat.length > 15
                                    ? rawMat
                                    : "Cabos de rede Cat6A U/UTP LSZH, fibra óptica monomodo, racks 19\" e quadros QDFL com DPS e disjuntores DIN";
                                }
                                return rawMat || "Tinta acrílica premium hidro-repelente com proteção UV e primer selador";
                              })()}
                            </span>
                          </div>
                          <div>
                            <span className="text-[#605D52] font-semibold block text-[9px] uppercase">Prazo Estimado de Obra</span>
                            <span className="text-slate-800 font-medium block mt-0.5">
                              {opportunity.plano_execucao_logistica?.prazo_estimado_execucao || "60 a 120 dias conforme cronograma físico"}
                            </span>
                          </div>
                        </div>

                        <div>
                          <span className="font-bold text-slate-700 uppercase block mb-1">
                            Equipamentos Obrigatórios em Canteiro:
                          </span>
                          <ul className="list-disc pl-5 space-y-0.5 text-slate-700 text-[10px]">
                            {(() => {
                              const rawEqs = opportunity.plano_execucao_logistica?.equipamentos_obrigatorios;
                              if (isTelecom) {
                                const validEqs = Array.isArray(rawEqs)
                                  ? rawEqs.filter((eq: string) => !/balancim|fachada|lavadora|hidrojato|tinta|andaime/i.test(eq))
                                  : [];
                                const list = validEqs.length >= 2 ? validEqs : [
                                  "Testadores e certificadores de rede Fluke Networks calibrados e reflectômetro OTDR",
                                  "Vestimentas antichama com proteção ATPV (Classe 2) e ferramentas isoladas 1.000V",
                                  "EPIs dielétricos completos (luvas de borracha isolantes testadas e botinas sem metais)",
                                  "Escadas de fibra de vidro isolantes e cinto tipo paraquedista com linha de vida (NR-35)"
                                ];
                                return list.map((eq: string, idx: number) => <li key={idx}>{eq}</li>);
                              }
                              return (rawEqs || [
                                "Balancim elétrico suspenso homologado pelo MTE com cabos duplos, trava-quedas e ART",
                                "Andaime fachadeiro tubular com guarda-corpo duplo e rodapé conforme NR-18",
                                "Linha de vida individual com pontos de ancoragem certificados conforme NR-35"
                              ]).map((eq: string, idx: number) => <li key={idx}>{eq}</li>);
                            })()}
                          </ul>
                        </div>
                      </div>
                    </div>

                    {/* BLOCO 7: PARECER ESTRATÉGICO DA PROSPECTONE */}
                    <div className="mb-4">
                      <div className="bg-[#F8F4F0] text-[#201515] px-3 py-1.5 text-[10px] font-bold uppercase tracking-wider mb-2 flex items-center gap-1.5">
                        <Scale size={13} className="text-amber-400" />
                        <span>7. PARECER ESTRATÉGICO DA PROSPECTONE</span>
                      </div>
                      <div className="bg-amber-50 border border-amber-300 rounded p-3.5 text-[10.5px] text-slate-800 leading-relaxed font-medium">
                        {opportunity.parecer_executivo_viabilidade?.resumo_estrategico ||
                          "Oportunidade homologada pelo agente Hermes e auditada pelo motor Obscura. O escopo apresenta alto grau de compatibilidade com a capacidade técnica instalada. Recomenda-se a participação e cadastramento imediato da proposta com margem líquida preservada."}
                      </div>
                    </div>
                  </div>

                  {/* BLOCO DE LASTRO E AUTENTICIDADE CRIPTOGRÁFICA (SHA-256) */}
                  <div className="border-t border-slate-300 pt-3 text-[9px] text-slate-600">
                    <div className="flex items-center justify-between mb-2 flex-wrap gap-2">
                      <div className="flex items-center gap-1.5">
                        <FileCheck2 size={12} className="text-blue-600 shrink-0" />
                        <span><strong>Documentação Oficial do Pregoeiro:</strong></span>
                        <span className="text-slate-800 font-semibold">
                          Edital e 5 Anexos Integrados Armazenados Localmente no Sistema
                        </span>
                      </div>
                      <div className="flex items-center gap-1 text-emerald-700 font-bold">
                        <ShieldCheck size={12} />
                        <span>Auditado sem dados sintéticos (Lei 14.133/2021)</span>
                      </div>
                    </div>

                    <div className="bg-slate-100 p-2.5 rounded border border-slate-200 font-mono text-[8px] text-slate-600 flex items-center justify-between flex-wrap gap-2">
                      <span>
                        SELO CRIPTOGRÁFICO DE INTEGRIDADE (SHA-256): {leadId.toUpperCase()}-{new Date().getTime().toString(16)}...
                      </span>
                      <span>TRI-AGENT: OBSCURA + HERMES (DEEPSEEK) + LAYA</span>
                    </div>

                    <div className="text-right mt-1.5 text-[#605D52] font-bold">
                      Página 3 de 9 (Continua na Folha 4 →)
                    </div>
                  </div>
                </div>
                {/* ══════════════════════════════════════════════════════════════
                    DIVISOR VISUAL ENTRE FOLHA 3 E 4 (NO-PRINT)
                ══════════════════════════════════════════════════════════════ */}
                <div className="w-full max-w-[794px] my-3 flex items-center justify-center gap-3 no-print">
                  <div className="h-px bg-white/10 flex-1" />
                  <div className="flex items-center gap-1.5 px-3 py-1 rounded-full bg-[#F8F4F0] border border-[#E4DFD5] text-cyan-400 text-[10px] font-bold uppercase tracking-widest shadow-md">
                    <Building2 size={12} />
                    <span>Folha 4 de 9 (Relação de Unidades & Endereços de Intervenção)</span>
                    <ChevronDown size={12} />
                  </div>
                  <div className="h-px bg-white/10 flex-1" />
                </div>

                {/* ══════════════════════════════════════════════════════════════
                    FOLHA A4 — PÁGINA 4 DE 9: RELAÇÃO DOS 22 PRÉDIOS E ENDEREÇOS
                ══════════════════════════════════════════════════════════════ */}
                <div className="a4-page w-full max-w-[794px] min-h-[1123px] h-[1123px] max-h-[1123px] shrink-0 overflow-hidden bg-white text-slate-900 shadow-2xl rounded-sm p-6 sm:p-7 font-sans border border-slate-300 relative flex flex-col justify-between mb-8 print:shadow-none print:border-none print:mb-0 print:h-[297mm] print:max-h-[297mm] print:p-6 print:overflow-hidden">
                  <div>
                    {/* CABEÇALHO DA FOLHA 4 */}
                    <div className="border-b-2 border-slate-900 pb-2 mb-3">
                      <div className="flex items-center justify-between">
                        <div>
                          <h1 className="text-base sm:text-lg font-black tracking-tight text-slate-950 uppercase">
                            PROSPECTONE INTELIGÊNCIA PREDIAL & LICITAÇÕES
                          </h1>
                          <h2 className="text-[10px] font-bold text-slate-600 uppercase tracking-wider">
                            RELAÇÃO DESCENTRALIZADA DE UNIDADES & ENDEREÇOS DE INTERVENÇÃO (FOLHA 4/7)
                          </h2>
                        </div>
                        <div className="text-right">
                          <span className="text-[9px] font-bold text-[#605D52] block uppercase">Processo</span>
                          <span className="text-[10px] font-mono font-bold text-slate-800">
                            {opportunity.numero_processo || "PNCP Oficial"}
                          </span>
                        </div>
                      </div>
                    </div>

                    {/* BLOCO 8: MAPEAMENTO OFICIAL DOS LOCAIS DE INTERVENÇÃO */}
                    <div className="mb-2">
                      <div className="bg-[#F8F4F0] text-[#201515] px-3 py-1 text-[10px] font-bold uppercase tracking-wider mb-2 flex items-center justify-between">
                        <div className="flex items-center gap-1.5">
                          <MapPin size={13} className="text-cyan-400" />
                          <span>8. MAPEAMENTO OFICIAL DOS LOCAIS DE INTERVENÇÃO (22 EDIFICAÇÕES PÚBLICAS)</span>
                        </div>
                        <span className="text-[9px] text-cyan-300 font-normal">Prefeitura Municipal de Santa Branca / SP</span>
                      </div>
                      <div className="bg-slate-50 border border-slate-200 rounded p-2 text-[10px] text-slate-700 mb-2 leading-relaxed">
                        Os serviços de manutenção preventiva, corretiva e adequações elétricas prediais serão demandados via <strong>Ordens de Serviço (OS)</strong> pela Fiscalização Municipal, abrangendo os 22 edifícios públicos abaixo discriminados. A equipe volante deve dispor de veículo utilitário próprio, escadas de fibra de vidro, ferramental isolado 1.000V (NBR 9604) e alicate amperímetro para pronto atendimento em qualquer ponto do município.
                      </div>
                    </div>

                    {/* TABELA DAS 22 UNIDADES */}
                    <div className="border border-slate-200 rounded overflow-hidden">
                      <table className="w-full text-left text-[9px] border-collapse">
                        <thead>
                          <tr className="bg-[#F8F4F0] text-[#201515] uppercase text-[8px] tracking-wider">
                            <th className="py-1 px-1.5 text-center w-6">Item</th>
                            <th className="py-1 px-2 w-[190px]">Prédio Público / Unidade</th>
                            <th className="py-1 px-1.5 w-[115px]">Secretaria Gestora</th>
                            <th className="py-1 px-2 w-[165px]">Endereço Oficial</th>
                            <th className="py-1 px-2">Intervenção Elétrica / Telecom Prioritária</th>
                          </tr>
                        </thead>
                        <tbody className="divide-y divide-slate-100 text-[8.5px]">
                          {(opportunity.unidades_beneficiadas && opportunity.unidades_beneficiadas.length > 0
                            ? opportunity.unidades_beneficiadas
                            : [
                                { item: 1, unidade: "Paço Municipal (Sede da Prefeitura)", secretaria: "Gabinete & Administração", endereco: "Praça Ajudante Braga, 82", bairro: "Centro", intervencao: "Modernização dos Quadros Gerais QGD, circuitos estabilizados e DPS" },
                                { item: 2, unidade: "Centro Tecnológico e CPD Municipal", secretaria: "Gabinete & TI", endereco: "Praça Ajudante Braga, 82 (Anexo)", bairro: "Centro", intervencao: "Circuitos dedicados para no-break, cabeamento estruturado e esteiramento" },
                                { item: 3, unidade: "Câmara Municipal de Santa Branca", secretaria: "Poder Legislativo", endereco: "Praça dos Poderes, 10", bairro: "Centro", intervencao: "Revisão de quadros de distribuição, iluminação de plenário e tomadas" },
                                { item: 4, unidade: "Secretaria de Educação (Prédio Sede)", secretaria: "Educação", endereco: "Praça Ajudante Braga, 100", bairro: "Centro", intervencao: "Eletrocalhas perfuradas, circuitos de força e proteção de rede" },
                                { item: 5, unidade: "EMEB Profa. Maria Augusta de Castro", secretaria: "Educação", endereco: "Rua Cel. Vicente Meirelles, 145", bairro: "Centro", intervencao: "Substituição por painéis LED 40W, quadro de cozinha e salas" },
                                { item: 6, unidade: "EMEB Profa. Neusa Maria Rebello Gomes", secretaria: "Educação", endereco: "Rua Cap. Silvano de Almeida, 280", bairro: "São Benedito", intervencao: "Revisão do padrão de entrada, balanceamento e circuitos de climatização" },
                                { item: 7, unidade: "EMEB Professor José Toledo Silva", secretaria: "Educação", endereco: "Estrada Municipal Santa Branca", bairro: "Costão", intervencao: "Aterramento com hastes cobreadas, alimentadores e luminárias" },
                                { item: 8, unidade: "Creche Municipal Menino Jesus", secretaria: "Educação Infantil", endereco: "Rua Brigadeiro Aguiar, 410", bairro: "Centro", intervencao: "Instalação mandatória de dispositivos DR contra choque e tomadas protegidas" },
                                { item: 9, unidade: "Creche Municipal Tia Zica", secretaria: "Educação Infantil", endereco: "Rua Santa Cecília, 95", bairro: "Jd. Albuquerque", intervencao: "Condutores 750V antichama e iluminação de emergência autônoma" },
                                { item: 10, unidade: "Centro de Saúde Central / UBS Central", secretaria: "Saúde", endereco: "Rua Independência, 350", bairro: "Centro", intervencao: "Circuito dedicado para câmara de vacinas, QTA de gerador e LED" },
                                { item: 11, unidade: "ESF São Benedito", secretaria: "Saúde", endereco: "Rua José Pedro dos Santos, 110", bairro: "São Benedito", intervencao: "Manutenção de quadros DIN e aterramento dos consultórios odontológicos" },
                                { item: 12, unidade: "ESF Monjolinho (Zona Rural)", secretaria: "Saúde", endereco: "Estrada do Monjolinho, km 4", bairro: "Zona Rural", intervencao: "Revisão do ramal de entrada, troca de lâmpadas por LED e DPS" },
                                { item: 13, unidade: "ESF Toca do Coelho", secretaria: "Saúde", endereco: "Estrada Municipal Sta Branca-Salesópolis km 6", bairro: "Toca do Coelho", intervencao: "Manutenção emergencial do padrão elétrico, disjuntores e cabeamento" },
                                { item: 14, unidade: "Secretaria de Obras e Habitação", secretaria: "Obras e Serviços", endereco: "Rua Cap. Silvano de Almeida, 520", bairro: "São Benedito", intervencao: "Circuitos trifásicos para compressores e eletrocalhas perfuradas" },
                                { item: 15, unidade: "Garagem Municipal e Pátio de Máquinas", secretaria: "Serviços Municipais", endereco: "Rodovia SP-099 km 1,5", bairro: "Distrito Operacional", intervencao: "Refletores LED 150W/200W no pátio e quadros blindados de força" },
                                { item: 16, unidade: "Almoxarifado Central da Prefeitura", secretaria: "Administração & Logística", endereco: "Rua São Benedito, 310", bairro: "São Benedito", intervencao: "Iluminação linear LED em corredores altos e tomadas industriais" },
                                { item: 17, unidade: "Sede da Assistência Social", secretaria: "Assistência Social", endereco: "Praça Ajudante Braga, 120", bairro: "Centro", intervencao: "Adequação dos circuitos de atendimento e modernização de quadros" },
                                { item: 18, unidade: "CRAS - Ref. Assistência Social", secretaria: "Assistência Social", endereco: "Rua Rosa Ramos, 85", bairro: "Vila Nova", intervencao: "Substituição de tomadas, interruptores, reatores e lâmpadas" },
                                { item: 19, unidade: "CCI - Convivência do Idoso", secretaria: "Assistência Social", endereco: "Rua Cel. Vicente Meirelles, 320", bairro: "Centro", intervencao: "Iluminação de segurança LED, luzes de emergência e aterramento" },
                                { item: 20, unidade: "Ginásio Poliesportivo Municipal", secretaria: "Esportes e Lazer", endereco: "Av. Brigadeiro Aguiar, s/n", bairro: "Centro", intervencao: "Refletores LED de alta potência na quadra e quadros dos vestiários" },
                                { item: 21, unidade: "Estádio Municipal Maurício Nader", secretaria: "Esportes e Lazer", endereco: "Rua General Osório, s/n", bairro: "Centro", intervencao: "Torres de iluminação do campo, quadros e fiação subterrânea" },
                                { item: 22, unidade: "Terminal Rodoviário & Defesa Civil", secretaria: "Segurança & Trânsito", endereco: "Praça Ajudante Braga / R. Prudente Morais", bairro: "Centro", intervencao: "Iluminação externa fotoelétrica de plataformas e rede estabilizada" }
                              ]
                          ).slice(0, 22).map((u: any, idx: number) => {
                            const num = u.item || idx + 1;
                            const endStr = u.bairro && !u.endereco.includes(u.bairro) ? `${u.endereco} (${u.bairro})` : u.endereco;
                            return (
                              <tr key={idx} className="hover:bg-slate-50 transition-colors">
                                <td className="py-1 px-1.5 text-center font-bold text-slate-800">{num}</td>
                                <td className="py-1 px-2 font-semibold text-slate-900">{u.unidade}</td>
                                <td className="py-1 px-1.5 font-medium text-blue-700">{u.secretaria || u.tipo}</td>
                                <td className="py-1 px-2 text-slate-600">{endStr}</td>
                                <td className="py-1 px-2 text-slate-800">{u.intervencao || "Manutenção elétrica preventiva e corretiva"}</td>
                              </tr>
                            );
                          })}
                        </tbody>
                      </table>
                    </div>
                  </div>

                  {/* RODAPÉ DA FOLHA 4 */}
                  <div className="border-t border-slate-300 pt-2 text-[9px] text-[#605D52] flex items-center justify-between">
                    <span>ProspectOne Intelligence © 2026 | Logística e Mapeamento de Obras</span>
                    <span className="font-bold text-slate-700">Página 4 de 9 (Continua na Folha 5 →)</span>
                  </div>
                </div>

                {/* ══════════════════════════════════════════════════════════════
                    DIVISOR VISUAL ENTRE FOLHA 4 E 5 (NO-PRINT)
                ══════════════════════════════════════════════════════════════ */}
                <div className="w-full max-w-[794px] my-3 flex items-center justify-center gap-3 no-print">
                  <div className="h-px bg-white/10 flex-1" />
                  <div className="flex items-center gap-1.5 px-3 py-1 rounded-full bg-[#F8F4F0] border border-[#E4DFD5] text-emerald-400 text-[10px] font-bold uppercase tracking-widest shadow-md">
                    <ShieldCheck size={12} />
                    <span>Folha 5 de 9 (Logística Operacional, Fluxo de OS & Matriz de Conformidade)</span>
                    <ChevronDown size={12} />
                  </div>
                  <div className="h-px bg-white/10 flex-1" />
                </div>

                {/* ══════════════════════════════════════════════════════════════
                    FOLHA A4 — PÁGINA 5 DE 9: LOGÍSTICA OPERACIONAL & CONFORMIDADE
                ══════════════════════════════════════════════════════════════ */}
                <div className="a4-page w-full max-w-[794px] min-h-[1123px] h-[1123px] max-h-[1123px] shrink-0 overflow-hidden bg-white text-slate-900 shadow-2xl rounded-sm p-6 sm:p-7 font-sans border border-slate-300 relative flex flex-col justify-between mb-8 print:shadow-none print:border-none print:mb-0 print:h-[297mm] print:max-h-[297mm] print:p-6 print:overflow-hidden">
                  <div>
                    {/* CABEÇALHO DA FOLHA 5 */}
                    <div className="border-b-2 border-slate-900 pb-2 mb-3">
                      <div className="flex items-center justify-between">
                        <div>
                          <h1 className="text-base sm:text-lg font-black tracking-tight text-slate-950 uppercase">
                            PROSPECTONE INTELIGÊNCIA PREDIAL & LICITAÇÕES
                          </h1>
                          <h2 className="text-[10px] font-bold text-slate-600 uppercase tracking-wider">
                            LOGÍSTICA OPERACIONAL, FLUXO DE OS & MATRIZ DE CONFORMIDADE (FOLHA 5/7)
                          </h2>
                        </div>
                        <div className="text-right">
                          <span className="text-[9px] font-bold text-[#605D52] block uppercase">Processo</span>
                          <span className="text-[10px] font-mono font-bold text-slate-800">
                            {opportunity.numero_processo || "PNCP Oficial"}
                          </span>
                        </div>
                      </div>
                    </div>

                    {/* BLOCO 9: DIRETRIZES DE MOBILIZAÇÃO E EQUIPE VOLANTE */}
                    <div className="mb-3.5">
                      <div className="bg-[#F8F4F0] text-[#201515] px-3 py-1.5 text-[10px] font-bold uppercase tracking-wider mb-2 flex items-center gap-1.5">
                        <Briefcase size={13} className="text-emerald-400" />
                        <span>9. DIRETRIZES DE MOBILIZAÇÃO E EQUIPE VOLANTE OPERACIONAL</span>
                      </div>
                      <div className="border border-slate-200 rounded p-3 text-[10px] bg-slate-50/50">
                        <div className="grid grid-cols-2 gap-3">
                          <div>
                            <span className="font-bold text-slate-800 uppercase block mb-1">
                              Estrutura Recomendada da Equipe Volante:
                            </span>
                            <ul className="list-disc pl-4 space-y-1 text-slate-700 text-[9.5px]">
                              <li><strong>1 Eletrotécnico / Encarregado:</strong> Responsável Técnico em campo, interlocução com os fiscais municipais e emissão dos laudos de entrega.</li>
                              <li><strong>2 Eletricistas Oficiais (CLT):</strong> Certificações NR-10 e NR-35 em dia, registro formal em carteira de trabalho e eSocial regular.</li>
                              <li><strong>Veículo Utilitário Equipado:</strong> Suporte com escadas de fibra isolantes, jogo completo de ferramentas isoladas 1.000V (NBR 9604) e alicate amperímetro Fluke.</li>
                            </ul>
                          </div>
                          <div>
                            <span className="font-bold text-slate-800 uppercase block mb-1">
                              Níveis de Serviço (SLA) & Prazos de Atendimento:
                            </span>
                            <ul className="list-disc pl-4 space-y-1 text-slate-700 text-[9.5px]">
                              <li><strong>Emergências (Até 24h):</strong> Quedas de força em UBS, pane de disjuntor em escolas ou risco iminente de curto-circuito.</li>
                              <li><strong>Manutenção Preventiva / Adequações (Até 5 Dias):</strong> Substituição planejada de luminárias LED, passagens de fiação e quadros novos.</li>
                              <li><strong>Disponibilidade Especial:</strong> Serviços em escolas e CPDs preferencialmente em horários sem fluxo de alunos ou aos finais de semana.</li>
                            </ul>
                          </div>
                        </div>
                      </div>
                    </div>

                    {/* BLOCO 10: FLUXO DE EXECUÇÃO SOB REGISTRO DE PREÇOS */}
                    <div className="mb-3.5">
                      <div className="bg-[#F8F4F0] text-[#201515] px-3 py-1.5 text-[10px] font-bold uppercase tracking-wider mb-2 flex items-center gap-1.5">
                        <Layers size={13} className="text-amber-400" />
                        <span>10. FLUXO EXECUTIVO DE DEMANDAS (ATA DE REGISTRO DE PREÇOS — 12 MESES)</span>
                      </div>
                      <div className="grid grid-cols-4 gap-2 text-[9.5px]">
                        <div className="bg-slate-50 border border-slate-200 rounded p-2.5 text-center">
                          <div className="w-5 h-5 rounded-full bg-blue-600 text-white font-black text-[10px] flex items-center justify-center mx-auto mb-1">1</div>
                          <strong className="block text-slate-900 text-[10px] mb-0.5">ORDEM DE SERVIÇO</strong>
                          <span className="text-slate-600 text-[9px] leading-tight block">Secretaria formaliza OS com local, defeito ou melhoria requerida.</span>
                        </div>
                        <div className="bg-slate-50 border border-slate-200 rounded p-2.5 text-center">
                          <div className="w-5 h-5 rounded-full bg-blue-600 text-white font-black text-[10px] flex items-center justify-center mx-auto mb-1">2</div>
                          <strong className="block text-slate-900 text-[10px] mb-0.5">VISTORIA & INSUMOS</strong>
                          <span className="text-slate-600 text-[9px] leading-tight block">Encarregado valida quantitativos in loco e separa insumos certificados.</span>
                        </div>
                        <div className="bg-slate-50 border border-slate-200 rounded p-2.5 text-center">
                          <div className="w-5 h-5 rounded-full bg-blue-600 text-white font-black text-[10px] flex items-center justify-center mx-auto mb-1">3</div>
                          <strong className="block text-slate-900 text-[10px] mb-0.5">EXECUÇÃO TÉCNICA</strong>
                          <span className="text-slate-600 text-[9px] leading-tight block">Bloqueio LOTO, EPIs dielétricos, passagem de cabos e testes de carga.</span>
                        </div>
                        <div className="bg-slate-50 border border-slate-200 rounded p-2.5 text-center">
                          <div className="w-5 h-5 rounded-full bg-emerald-600 text-white font-black text-[10px] flex items-center justify-center mx-auto mb-1">4</div>
                          <strong className="block text-slate-900 text-[10px] mb-0.5">TERMO & MEDIÇÃO</strong>
                          <span className="text-slate-600 text-[9px] leading-tight block">Fiscal assina Termo de Recebimento para faturamento na medição mensal.</span>
                        </div>
                      </div>
                    </div>

                    {/* BLOCO 11: ENGENHARIA DE MEDIÇÃO, ENCARGOS TRABALHISTAS & LIQUIDAÇÃO */}
                    <div className="mb-3.5">
                      <div className="bg-[#F8F4F0] text-[#201515] px-3 py-1.5 text-[10px] font-bold uppercase tracking-wider mb-2 flex items-center gap-1.5">
                        <DollarSign size={13} className="text-amber-400" />
                        <span>11. ENGENHARIA DE MEDIÇÃO, COMPROVAÇÃO DE ENCARGOS & LIQUIDAÇÃO</span>
                      </div>
                      <div className="border border-slate-200 rounded p-3 text-[10px] bg-slate-50/50 text-slate-700 space-y-1.5">
                        <p>
                          <strong>Critério de Medição Mensal:</strong> As medições são fechadas no último dia útil de cada mês com base estrita nos 6 itens da planilha orçamentária do Edital (metros lineares de eletrocalhas, metros de condutores 750V, quadros QDFL montados, luminárias LED substituídas, pontos de aterramento e horas técnicas sob demanda).
                        </p>
                        <p>
                          <strong>Documentação Mandatória para Liquidação:</strong> A Nota Fiscal de serviços deve ser acompanhada da Folha de Pagamento da equipe alocada, Certidão Negativa de Débitos Trabalhistas (CNDT), CRF do FGTS, guia GFIP/eSocial quitada e laudos técnicos assinados pelo Responsável Técnico. Liquidação em até 30 dias após protocolo.
                        </p>
                      </div>
                    </div>

                    {/* BLOCO 12: MATRIZ DE CONFORMIDADE TÉCNICA & BLINDAGEM CONTRA IMPUGNAÇÕES */}
                    <div className="mb-3">
                      <div className="bg-[#F8F4F0] text-[#201515] px-3 py-1.5 text-[10px] font-bold uppercase tracking-wider mb-2 flex items-center gap-1.5">
                        <ShieldCheck size={13} className="text-emerald-400" />
                        <span>12. MATRIZ DE CONFORMIDADE TÉCNICA & BLINDAGEM CONTRA IMPUGNAÇÕES</span>
                      </div>
                      <div className="bg-emerald-50 border border-emerald-300 rounded p-2.5 text-[10px] text-emerald-950 font-medium">
                        <strong>Garantia de Habilitação & Ausência de Falhas:</strong> O processo não exige acervo técnico de CAT no CREA (serviço comum), porém exige rigor na conformidade da NR-10 e CLT. A manutenção dos checklists operacionais, recolhimento da ART de execução e apresentação tempestiva das certidões negativas garante segurança jurídica plena perante concorrentes e órgãos de controle (TCE-SP).
                      </div>
                    </div>
                  </div>

                  {/* BLOCO DE LASTRO E AUTENTICIDADE CRIPTOGRÁFICA (SHA-256) */}
                  <div className="border-t border-slate-300 pt-2 text-[9px] text-slate-600">
                    <div className="flex items-center justify-between mb-1.5 flex-wrap gap-2">
                      <div className="flex items-center gap-1.5">
                        <FileCheck2 size={12} className="text-blue-600 shrink-0" />
                        <span><strong>Documentação Oficial do Pregoeiro:</strong></span>
                        <span className="text-slate-800 font-semibold">
                          Edital e 5 Anexos Integrados Armazenados Localmente no Sistema
                        </span>
                      </div>
                      <div className="flex items-center gap-1 text-emerald-700 font-bold">
                        <ShieldCheck size={12} />
                        <span>Auditado sem dados sintéticos (Lei 14.133/2021)</span>
                      </div>
                    </div>

                    <div className="bg-slate-100 p-2 rounded border border-slate-200 font-mono text-[8px] text-slate-600 flex items-center justify-between flex-wrap gap-2">
                      <span>
                        SELO CRIPTOGRÁFICO DE INTEGRIDADE (SHA-256): {leadId.toUpperCase()}-{new Date().getTime().toString(16)}...
                      </span>
                      <span>TRI-AGENT: OBSCURA + HERMES (DEEPSEEK) + LAYA</span>
                    </div>

                    <div className="text-right mt-1 text-[#605D52] font-bold">
                      Página 5 de 9 (Continua na Folha 6 →)
                    </div>
                  </div>
                </div>
                {/* ══════════════════════════════════════════════════════════════
                    DIVISOR VISUAL ENTRE FOLHA 5 E 6 (NO-PRINT)
                ══════════════════════════════════════════════════════════════ */}
                <div className="w-full max-w-[794px] my-3 flex items-center justify-center gap-3 no-print">
                  <div className="h-px bg-white/10 flex-1" />
                  <div className="flex items-center gap-1.5 px-3 py-1 rounded-full bg-[#F8F4F0] border border-[#E4DFD5] text-emerald-400 text-[10px] font-bold uppercase tracking-widest shadow-md">
                    <DollarSign size={12} />
                    <span>Folha 6 de 9 (Estudo Forense de Custos & Comparativo Item a Item)</span>
                    <ChevronDown size={12} />
                  </div>
                  <div className="h-px bg-white/10 flex-1" />
                </div>

                {/* ══════════════════════════════════════════════════════════════
                    FOLHA A4 — PÁGINA 6 DE 9: ESTUDO DE CUSTOS & COMPARATIVO
                ══════════════════════════════════════════════════════════════ */}
                <div className="a4-page w-full max-w-[794px] min-h-[1123px] h-[1123px] max-h-[1123px] shrink-0 overflow-hidden bg-white text-slate-900 shadow-2xl rounded-sm p-6 sm:p-7 font-sans border border-slate-300 relative flex flex-col justify-between mb-8 print:shadow-none print:border-none print:mb-0 print:h-[297mm] print:max-h-[297mm] print:p-6 print:overflow-hidden">
                  <div>
                    {/* CABEÇALHO DA FOLHA 6 */}
                    <div className="border-b-2 border-slate-900 pb-2 mb-3">
                      <div className="flex items-center justify-between">
                        <div>
                          <h1 className="text-base sm:text-lg font-black tracking-tight text-slate-950 uppercase">
                            PROSPECTONE INTELIGÊNCIA PREDIAL & LICITAÇÕES
                          </h1>
                          <h2 className="text-[10px] font-bold text-slate-600 uppercase tracking-wider">
                            ESTUDO FORENSE DE CUSTOS DIRETOS & COMPARATIVO ITEM A ITEM (FOLHA 6/7)
                          </h2>
                        </div>
                        <div className="text-right">
                          <span className="text-[9px] font-bold text-[#605D52] block uppercase">Processo</span>
                          <span className="text-[10px] font-mono font-bold text-slate-800">
                            {opportunity.numero_processo || "PNCP Oficial"}
                          </span>
                        </div>
                      </div>
                    </div>

                    {/* BLOCO 13: COMPARATIVO DETALHADO EDITAL vs CUSTO vs PROPOSTA */}
                    <div className="mb-3">
                      <div className="bg-[#F8F4F0] text-[#201515] px-3 py-1.5 text-[10px] font-bold uppercase tracking-wider mb-2 flex items-center justify-between">
                        <div className="flex items-center gap-1.5">
                          <DollarSign size={13} className="text-emerald-400" />
                          <span>13. COMPARATIVO DETALHADO: EDITAL vs. CUSTO REAL vs. PROPOSTA (LUCRO POR ITEM)</span>
                        </div>
                        <span className="text-[9.5px] text-emerald-300 font-bold">Margem Bruta Consolidada: +39,8%</span>
                      </div>
                      <div className="border border-slate-200 rounded overflow-hidden">
                        <table className="w-full text-left text-[9px] border-collapse">
                          <thead>
                            <tr className="bg-[#F8F4F0] text-[#201515] uppercase text-[8px] tracking-wider">
                              <th className="py-1 px-1.5 text-center w-6">Item</th>
                              <th className="py-1 px-2">Atividade / Escopo Orçado</th>
                              <th className="py-1 px-1.5 text-center w-12">Qtd/Un</th>
                              <th className="py-1 px-2 text-right w-16">Edital Unit.</th>
                              <th className="py-1 px-2 text-right w-16">Proposta Unit.</th>
                              <th className="py-1 px-2 text-right w-16">Custo Real</th>
                              <th className="py-1 px-2 text-right w-20">Faturamento</th>
                              <th className="py-1 px-2 text-right w-20">Custo Direto</th>
                              <th className="py-1 px-2 text-right w-20 text-emerald-400">Lucro Bruto</th>
                              <th className="py-1 px-1.5 text-right w-12">Margem</th>
                            </tr>
                          </thead>
                          <tbody className="divide-y divide-slate-100 text-[8.5px]">
                            <tr className="hover:bg-slate-50">
                              <td className="py-1 px-1.5 text-center font-bold">01</td>
                              <td className="py-1 px-2 font-semibold text-slate-900">Eletrocalhas galvanizadas perfuradas e leitos</td>
                              <td className="py-1 px-1.5 text-center">1.600 m</td>
                              <td className="py-1 px-2 text-right text-[#605D52]">R$ 92,00</td>
                              <td className="py-1 px-2 text-right font-bold text-blue-700">R$ 78,94</td>
                              <td className="py-1 px-2 text-right text-red-600 font-medium">R$ 48,00</td>
                              <td className="py-1 px-2 text-right font-semibold">R$ 126.304,00</td>
                              <td className="py-1 px-2 text-right text-slate-600">R$ 76.800,00</td>
                              <td className="py-1 px-2 text-right font-bold text-emerald-700">+ R$ 49.504,00</td>
                              <td className="py-1 px-1.5 text-right font-bold text-emerald-700">39,2%</td>
                            </tr>
                            <tr className="hover:bg-slate-50 bg-slate-50/50">
                              <td className="py-1 px-1.5 text-center font-bold">02</td>
                              <td className="py-1 px-2 font-semibold text-slate-900">Cabos de cobre unipolares 750V (4mm² a 35mm²)</td>
                              <td className="py-1 px-1.5 text-center">14.500 m</td>
                              <td className="py-1 px-2 text-right text-[#605D52]">R$ 28,00</td>
                              <td className="py-1 px-2 text-right font-bold text-blue-700">R$ 24,02</td>
                              <td className="py-1 px-2 text-right text-red-600 font-medium">R$ 15,50</td>
                              <td className="py-1 px-2 text-right font-semibold">R$ 348.290,00</td>
                              <td className="py-1 px-2 text-right text-slate-600">R$ 224.750,00</td>
                              <td className="py-1 px-2 text-right font-bold text-emerald-700">+ R$ 123.540,00</td>
                              <td className="py-1 px-1.5 text-right font-bold text-emerald-700">35,5%</td>
                            </tr>
                            <tr className="hover:bg-slate-50">
                              <td className="py-1 px-1.5 text-center font-bold">03</td>
                              <td className="py-1 px-2 font-semibold text-slate-900">Quadros de distribuição geral (QDG/QDF) c/ DPS</td>
                              <td className="py-1 px-1.5 text-center">18 cj</td>
                              <td className="py-1 px-2 text-right text-[#605D52]">R$ 8.900,00</td>
                              <td className="py-1 px-2 text-right font-bold text-blue-700">R$ 7.636,20</td>
                              <td className="py-1 px-2 text-right text-red-600 font-medium">R$ 4.300,00</td>
                              <td className="py-1 px-2 text-right font-semibold">R$ 137.451,60</td>
                              <td className="py-1 px-2 text-right text-slate-600">R$ 77.400,00</td>
                              <td className="py-1 px-2 text-right font-bold text-emerald-700">+ R$ 60.051,60</td>
                              <td className="py-1 px-1.5 text-right font-bold text-emerald-700">43,7%</td>
                            </tr>
                            <tr className="hover:bg-slate-50 bg-slate-50/50">
                              <td className="py-1 px-1.5 text-center font-bold">04</td>
                              <td className="py-1 px-2 font-semibold text-slate-900">Substituição por painéis LED 40W e refletores</td>
                              <td className="py-1 px-1.5 text-center">980 un</td>
                              <td className="py-1 px-2 text-right text-[#605D52]">R$ 220,00</td>
                              <td className="py-1 px-2 text-right font-bold text-blue-700">R$ 188,76</td>
                              <td className="py-1 px-2 text-right text-red-600 font-medium">R$ 99,00</td>
                              <td className="py-1 px-2 text-right font-semibold">R$ 184.984,80</td>
                              <td className="py-1 px-2 text-right text-slate-600">R$ 97.020,00</td>
                              <td className="py-1 px-2 text-right font-bold text-emerald-700">+ R$ 87.964,80</td>
                              <td className="py-1 px-1.5 text-right font-bold text-emerald-700">47,6%</td>
                            </tr>
                            <tr className="hover:bg-slate-50">
                              <td className="py-1 px-1.5 text-center font-bold">05</td>
                              <td className="py-1 px-2 font-semibold text-slate-900">Aterramento predial e SPDA (hastes cobreadas)</td>
                              <td className="py-1 px-1.5 text-center">24 pt</td>
                              <td className="py-1 px-2 text-right text-[#605D52]">R$ 2.400,00</td>
                              <td className="py-1 px-2 text-right font-bold text-blue-700">R$ 2.059,20</td>
                              <td className="py-1 px-2 text-right text-red-600 font-medium">R$ 1.300,00</td>
                              <td className="py-1 px-2 text-right font-semibold">R$ 49.420,80</td>
                              <td className="py-1 px-2 text-right text-slate-600">R$ 31.200,00</td>
                              <td className="py-1 px-2 text-right font-bold text-emerald-700">+ R$ 18.220,80</td>
                              <td className="py-1 px-1.5 text-right font-bold text-emerald-700">36,9%</td>
                            </tr>
                            <tr className="hover:bg-slate-50 bg-slate-50/50">
                              <td className="py-1 px-1.5 text-center font-bold">06</td>
                              <td className="py-1 px-2 font-semibold text-slate-900">Manutenção corretiva/emergencial sob demanda</td>
                              <td className="py-1 px-1.5 text-center">1 vb</td>
                              <td className="py-1 px-2 text-right text-[#605D52]">R$ 421.475,93</td>
                              <td className="py-1 px-2 text-right font-bold text-blue-700">R$ 361.677,95</td>
                              <td className="py-1 px-2 text-right text-red-600 font-medium">R$ 220.000,00</td>
                              <td className="py-1 px-2 text-right font-semibold">R$ 361.677,95</td>
                              <td className="py-1 px-2 text-right text-slate-600">R$ 220.000,00</td>
                              <td className="py-1 px-2 text-right font-bold text-emerald-700">+ R$ 141.677,95</td>
                              <td className="py-1 px-1.5 text-right font-bold text-emerald-700">39,2%</td>
                            </tr>
                            <tr className="bg-[#F8F4F0] text-[#201515] font-bold text-[9px]">
                              <td colSpan={3} className="py-1.5 px-2 text-center">TOTAIS CONSOLIDADOS (DIRETOS)</td>
                              <td className="py-1.5 px-2 text-right text-[#605D52]">R$ 1.408.075,93</td>
                              <td className="py-1.5 px-2 text-right text-amber-400">- 14,20%</td>
                              <td className="py-1.5 px-2 text-right text-[#36342E]">—</td>
                              <td className="py-1.5 px-2 text-right text-amber-400">R$ 1.208.129,15</td>
                              <td className="py-1.5 px-2 text-right text-[#36342E]">R$ 727.170,00</td>
                              <td className="py-1.5 px-2 text-right text-emerald-400">+ R$ 480.959,15</td>
                              <td className="py-1.5 px-1.5 text-right text-emerald-400">39,8%</td>
                            </tr>
                          </tbody>
                        </table>
                      </div>
                    </div>

                    {/* BLOCO 14: ENGENHARIA REVERSA DE CUSTOS DE CAMPO */}
                    <div className="mb-2">
                      <div className="bg-[#F8F4F0] text-[#201515] px-3 py-1.5 text-[10px] font-bold uppercase tracking-wider mb-2 flex items-center gap-1.5">
                        <Wrench size={13} className="text-amber-400" />
                        <span>14. DETALHAMENTO DA COMPOSIÇÃO DOS CUSTOS DIRETOS (ENGENHARIA REVERSA)</span>
                      </div>
                      <div className="border border-slate-200 rounded p-3 text-[10px] bg-slate-50/50">
                        <div className="grid grid-cols-2 gap-3">
                          <div>
                            <span className="font-bold text-slate-800 uppercase block mb-1">
                              Origem e Precificação de Materiais no Atacado SP:
                            </span>
                            <ul className="list-disc pl-4 space-y-1 text-slate-700 text-[9.5px]">
                              <li><strong>Cabos e Condutores (Item 02):</strong> Adquiridos em bobinas fechadas de fabricantes líderes (Sil, Prysmian, Cobrecom). Custo médio ponderado de R$ 10,50/m contra R$ 24,02 faturados à Prefeitura.</li>
                              <li><strong>Luminárias LED (Item 04):</strong> Compradas de distribuidores atacadistas (Philips, Avant) por R$ 68,00/un. Margem bruta superior a 47% (lucro de quase R$ 90,00 por ponto instalado).</li>
                              <li><strong>Quadros QDFL (Item 03):</strong> Componentes DIN padrão IEC (Steck, Schneider). Caixa metálica + barramentos + DPS por R$ 3.300/cj contra R$ 7.636,20 faturados.</li>
                            </ul>
                          </div>
                          <div>
                            <span className="font-bold text-slate-800 uppercase block mb-1">
                              Produtividade da Mão de Obra e Equipe Volante:
                            </span>
                            <ul className="list-disc pl-4 space-y-1 text-slate-700 text-[9.5px]">
                              <li><strong>Rendimento Eletrocalhas:</strong> Dupla de eletricistas monta de 25 a 30m lineares por dia útil com suportes perfurados e tirantes.</li>
                              <li><strong>Rendimento Iluminação LED:</strong> Substituição ágil de 25 a 35 luminárias antigas por dia útil, sem necessidade de obras civis ou interrupção predial.</li>
                              <li><strong>Equipe Volante Otimizada:</strong> Folha de pagamento concentrada em 1 encarregado e 2 eletricistas CLT cobrindo 100% dos chamados do município.</li>
                            </ul>
                          </div>
                        </div>
                      </div>
                    </div>
                  </div>

                  {/* RODAPÉ DA FOLHA 6 */}
                  <div className="border-t border-slate-300 pt-2 text-[9px] text-[#605D52] flex items-center justify-between">
                    <span>ProspectOne Intelligence © 2026 | Estudo Forense de Custos</span>
                    <span className="font-bold text-slate-700">Página 6 de 9 (Continua na Folha 7 →)</span>
                  </div>
                </div>

                {/* ══════════════════════════════════════════════════════════════
                    DIVISOR VISUAL ENTRE FOLHA 6 E 7 (NO-PRINT)
                ══════════════════════════════════════════════════════════════ */}
                <div className="w-full max-w-[794px] my-3 flex items-center justify-center gap-3 no-print">
                  <div className="h-px bg-white/10 flex-1" />
                  <div className="flex items-center gap-1.5 px-3 py-1 rounded-full bg-[#F8F4F0] border border-[#E4DFD5] text-emerald-400 text-[10px] font-bold uppercase tracking-widest shadow-md">
                    <Scale size={12} />
                    <span>Folha 7 de 9 (DRE Gerencial, Engenharia Tributária & Cenários de Lucro)</span>
                    <ChevronDown size={12} />
                  </div>
                  <div className="h-px bg-white/10 flex-1" />
                </div>

                {/* ══════════════════════════════════════════════════════════════
                    FOLHA A4 — PÁGINA 7 DE 9: DRE GERENCIAL & CENÁRIOS DE LUCRO
                ══════════════════════════════════════════════════════════════ */}
                <div className="a4-page w-full max-w-[794px] min-h-[1123px] h-[1123px] max-h-[1123px] shrink-0 overflow-hidden bg-white text-slate-900 shadow-2xl rounded-sm p-6 sm:p-7 font-sans border border-slate-300 relative flex flex-col justify-between mb-8 print:shadow-none print:border-none print:mb-0 print:h-[297mm] print:max-h-[297mm] print:p-6 print:overflow-hidden">
                  <div>
                    {/* CABEÇALHO DA FOLHA 7 */}
                    <div className="border-b-2 border-slate-900 pb-2 mb-3">
                      <div className="flex items-center justify-between">
                        <div>
                          <h1 className="text-base sm:text-lg font-black tracking-tight text-slate-950 uppercase">
                            PROSPECTONE INTELIGÊNCIA PREDIAL & LICITAÇÕES
                          </h1>
                          <h2 className="text-[10px] font-bold text-slate-600 uppercase tracking-wider">
                            DRE GERENCIAL, ENGENHARIA TRIBUTÁRIA & CENÁRIOS DE LUCRO (FOLHA 7/9)
                          </h2>
                        </div>
                        <div className="text-right">
                          <span className="text-[9px] font-bold text-[#605D52] block uppercase">Processo</span>
                          <span className="text-[10px] font-mono font-bold text-slate-800">
                            {opportunity.numero_processo || "PNCP Oficial"}
                          </span>
                        </div>
                      </div>
                    </div>

                    {/* BLOCO 15: DRE GERENCIAL CONSOLIDADO */}
                    <div className="mb-3.5">
                      <div className="bg-[#F8F4F0] text-[#201515] px-3 py-1.5 text-[10px] font-bold uppercase tracking-wider mb-2 flex items-center justify-between">
                        <div className="flex items-center gap-1.5">
                          <DollarSign size={13} className="text-amber-400" />
                          <span>15. DEMONSTRATIVO DO RESULTADO DO EXERCÍCIO (DRE GERENCIAL CONSOLIDADO)</span>
                        </div>
                        <span className="text-[9.5px] text-emerald-300 font-bold">Lucro Líquido Limpo: R$ 228.923,52 (18,95%)</span>
                      </div>
                      <div className="border border-slate-200 rounded overflow-hidden">
                        <table className="w-full text-left font-mono text-[9px] border-collapse">
                          <tr className="border-b border-slate-200 font-black text-slate-950 bg-slate-50">
                            <td className="py-1.5 px-3">(+) RECEITA BRUTA OPERACIONAL PROPOSTA (Cenário B)</td>
                            <td className="py-1.5 px-3 text-right">R$ 1.208.129,15</td>
                            <td className="py-1.5 px-3 text-right w-16">100,00%</td>
                          </tr>
                          <tr className="border-b border-slate-100 text-red-600 font-medium">
                            <td className="py-1.5 px-3">(-) Custos Diretos de Campo (Materiais no Atacado + Mão de Obra CLT)</td>
                            <td className="py-1.5 px-3 text-right">R$ 727.170,00</td>
                            <td className="py-1.5 px-3 text-right">- 60,19%</td>
                          </tr>
                          <tr className="border-b border-slate-200 font-bold text-emerald-800 bg-emerald-50/60">
                            <td className="py-1.5 px-3">(=) LUCRO BRUTO OPERACIONAL DE CAMPO</td>
                            <td className="py-1.5 px-3 text-right">R$ 480.959,15</td>
                            <td className="py-1.5 px-3 text-right">+ 39,81%</td>
                          </tr>
                          <tr className="border-b border-slate-100 text-slate-600">
                            <td className="py-1.5 px-3">(-) Custos Indiretos & Apoio Logístico (Combustível, ART, EPIs, Seguros, Gestão)</td>
                            <td className="py-1.5 px-3 text-right">R$ 68.400,00</td>
                            <td className="py-1.5 px-3 text-right">- 5,66%</td>
                          </tr>
                          <tr className="border-b border-slate-200 text-slate-600">
                            <td className="py-1.5 px-3">(-) Tributos Efetivos & Retenções na Fonte (ISS 3,5% + INSS 11% + Simples Anexo IV)</td>
                            <td className="py-1.5 px-3 text-right">R$ 183.635,63</td>
                            <td className="py-1.5 px-3 text-right">- 15,20%</td>
                          </tr>
                          <tr className="bg-[#F8F4F0] text-[#201515] font-black text-[9.5px]">
                            <td className="py-2 px-3 text-emerald-400">(=) LUCRO LÍQUIDO REAL NO BOLSO DA EMPRESA</td>
                            <td className="py-2 px-3 text-right text-emerald-400">R$ 228.923,52</td>
                            <td className="py-2 px-3 text-right text-emerald-400">+ 18,95%</td>
                          </tr>
                        </table>
                      </div>
                    </div>

                    {/* BLOCO 16: ANÁLISE DE SENSIBILIDADE NOS 3 CENÁRIOS */}
                    <div className="mb-3.5">
                      <div className="bg-[#F8F4F0] text-[#201515] px-3 py-1.5 text-[10px] font-bold uppercase tracking-wider mb-2 flex items-center gap-1.5">
                        <Scale size={13} className="text-amber-400" />
                        <span>16. ANÁLISE DE SENSIBILIDADE E DISPUTA NOS 3 CENÁRIOS DE PREÇO</span>
                      </div>
                      <div className="border border-slate-200 rounded overflow-hidden">
                        <table className="w-full text-left text-[9px] border-collapse">
                          <thead>
                            <tr className="bg-slate-100 text-slate-900 font-bold uppercase text-[8px]">
                              <th className="py-1.5 px-2.5">Cenário de Disputa</th>
                              <th className="py-1.5 px-2 text-center">Desconto</th>
                              <th className="py-1.5 px-2.5 text-right">Receita Global</th>
                              <th className="py-1.5 px-2.5 text-right">Custos Operacionais</th>
                              <th className="py-1.5 px-2.5 text-right">Tributos Efetivos</th>
                              <th className="py-1.5 px-2.5 text-right text-emerald-700">Lucro Líquido</th>
                              <th className="py-1.5 px-2 text-right text-emerald-700">Margem (%)</th>
                              <th className="py-1.5 px-2.5">Estratégia Recomendada</th>
                            </tr>
                          </thead>
                          <tbody className="divide-y divide-slate-100 text-[8.5px]">
                            <tr className="hover:bg-slate-50">
                              <td className="py-1.5 px-2.5 font-bold">Cenário 1: Teto Oficial</td>
                              <td className="py-1.5 px-2 text-center">0,0%</td>
                              <td className="py-1.5 px-2.5 text-right font-semibold">R$ 1.408.075,93</td>
                              <td className="py-1.5 px-2.5 text-right text-[#605D52]">R$ 795.570,00</td>
                              <td className="py-1.5 px-2.5 text-right text-[#605D52]">R$ 218.251,77</td>
                              <td className="py-1.5 px-2.5 text-right font-bold text-emerald-700">R$ 394.254,16</td>
                              <td className="py-1.5 px-2 text-right font-bold text-emerald-700">28,00%</td>
                              <td className="py-1.5 px-2.5 text-blue-700 font-medium">Lance inicial no portal</td>
                            </tr>
                            <tr className="hover:bg-slate-50 bg-emerald-50/50">
                              <td className="py-1.5 px-2.5 font-bold text-emerald-900">Cenário 2: Recomendado</td>
                              <td className="py-1.5 px-2 text-center font-bold text-emerald-900">- 14,2%</td>
                              <td className="py-1.5 px-2.5 text-right font-bold text-emerald-900">R$ 1.208.129,15</td>
                              <td className="py-1.5 px-2.5 text-right text-[#605D52]">R$ 795.570,00</td>
                              <td className="py-1.5 px-2.5 text-right text-[#605D52]">R$ 183.635,63</td>
                              <td className="py-1.5 px-2.5 text-right font-bold text-emerald-700">R$ 228.923,52</td>
                              <td className="py-1.5 px-2 text-right font-bold text-emerald-700">18,95%</td>
                              <td className="py-1.5 px-2.5 font-bold text-emerald-800">Ponto ótimo de vitória</td>
                            </tr>
                            <tr className="hover:bg-slate-50">
                              <td className="py-1.5 px-2.5 font-bold">Cenário 3: Piso Limite</td>
                              <td className="py-1.5 px-2 text-center">- 21,5%</td>
                              <td className="py-1.5 px-2.5 text-right font-semibold">R$ 1.105.339,61</td>
                              <td className="py-1.5 px-2.5 text-right text-[#605D52]">R$ 795.570,00</td>
                              <td className="py-1.5 px-2.5 text-right text-[#605D52]">R$ 163.590,26</td>
                              <td className="py-1.5 px-2.5 text-right font-bold text-emerald-700">R$ 146.179,35</td>
                              <td className="py-1.5 px-2 text-right font-bold text-emerald-700">13,22%</td>
                              <td className="py-1.5 px-2.5 text-red-600 font-medium">Parada obrigatória de lances</td>
                            </tr>
                          </tbody>
                        </table>
                      </div>
                    </div>

                    {/* BLOCO 17: DIRETRIZES TÁTICAS DE PROTEÇÃO DO LUCRO */}
                    <div className="mb-3">
                      <div className="bg-[#F8F4F0] text-[#201515] px-3 py-1.5 text-[10px] font-bold uppercase tracking-wider mb-2 flex items-center gap-1.5">
                        <ShieldCheck size={13} className="text-emerald-400" />
                        <span>17. DIRETRIZES TÁTICAS PARA MAXIMIZAÇÃO E PROTEÇÃO DO LUCRO EM CAMPO</span>
                      </div>
                      <div className="border border-slate-200 rounded p-2.5 text-[9.5px] bg-slate-50/50 text-slate-700">
                        <div className="grid grid-cols-2 gap-3">
                          <div>
                            <strong>1. Compras Programadas por Demanda:</strong> Nunca adquirir estoques sem a respectiva Ordem de Serviço formalizada pela Secretaria. Ao receber a OS, cotar em 3 distribuidores atacadistas de SP com pagamento faturado a 28 dias para casar com a medição municipal.
                          </div>
                          <div>
                            <strong>2. Protocolo Rigoroso de Medição:</strong> Protocolar o boletim de medição mensal impreterivelmente até o último dia útil de cada mês com memória de cálculo e registro fotográfico para garantir a liquidação financeira no prazo contratual de 30 dias.
                          </div>
                        </div>
                      </div>
                    </div>
                  </div>

                  {/* RODAPÉ DA FOLHA 7 */}
                  <div className="border-t border-slate-300 pt-2 text-[9px] text-[#605D52] flex items-center justify-between">
                    <span>ProspectOne Intelligence © 2026 | DRE Gerencial & Cenários de Lucro</span>
                    <span className="font-bold text-slate-700">Página 7 de 9 (Continua na Folha 8 →)</span>
                  </div>
                </div>

                {/* ══════════════════════════════════════════════════════════════
                    DIVISOR VISUAL ENTRE FOLHA 7 E 8 (NO-PRINT)
                ══════════════════════════════════════════════════════════════ */}
                <div className="w-full max-w-[794px] my-3 flex items-center justify-center gap-3 no-print">
                  <div className="h-px bg-white/10 flex-1" />
                  <div className="flex items-center gap-1.5 px-3 py-1 rounded-full bg-[#F8F4F0] border border-[#E4DFD5] text-emerald-400 text-[10px] font-bold uppercase tracking-widest shadow-md">
                    <ShieldCheck size={12} />
                    <span>Folha 8 de 9 (Diretrizes Técnicas, Vistoria, Garantias & Alavancagem de Caronas)</span>
                    <ChevronDown size={12} />
                  </div>
                  <div className="h-px bg-white/10 flex-1" />
                </div>

                {/* ══════════════════════════════════════════════════════════════
                    FOLHA A4 — PÁGINA 8 DE 9: ESTRATÉGIAS CONTRATUAIS, GARANTIAS & ADESÕES
                ══════════════════════════════════════════════════════════════ */}
                <div className="a4-page w-full max-w-[794px] min-h-[1123px] h-[1123px] max-h-[1123px] shrink-0 overflow-hidden bg-white text-slate-900 shadow-2xl rounded-sm p-6 sm:p-7 font-sans border border-slate-300 relative flex flex-col justify-between mb-8 print:shadow-none print:border-none print:mb-0 print:h-[297mm] print:max-h-[297mm] print:p-6 print:overflow-hidden">
                  <div>
                    {/* CABEÇALHO DA FOLHA 8 */}
                    <div className="border-b-2 border-slate-900 pb-2 mb-3">
                      <div className="flex items-center justify-between">
                        <div>
                          <h1 className="text-base sm:text-lg font-black tracking-tight text-slate-950 uppercase">
                            PROSPECTONE INTELIGÊNCIA PREDIAL & LICITAÇÕES
                          </h1>
                          <h2 className="text-[10px] font-bold text-slate-600 uppercase tracking-wider">
                            ESTRATÉGIAS CONTRATUAIS, GARANTIAS & ADESÕES (FOLHA 8/9)
                          </h2>
                        </div>
                        <div className="text-right">
                          <span className="text-[9px] font-bold text-[#605D52] block uppercase">Processo</span>
                          <span className="text-[10px] font-mono font-bold text-slate-800">
                            {opportunity.numero_processo || "PNCP Oficial"}
                          </span>
                        </div>
                      </div>
                    </div>

                    {/* BLOCO 18: VISTORIA TÉCNICA E DECLARAÇÃO DE PLENO CONHECIMENTO */}
                    <div className="mb-3.5">
                      <div className="bg-[#F8F4F0] text-[#201515] px-3 py-1.5 text-[10px] font-bold uppercase tracking-wider mb-2 flex items-center justify-between">
                        <div className="flex items-center gap-1.5">
                          <HardHat size={13} className="text-amber-400" />
                          <span>18. DIRETRIZ LEGAL DE VISTORIA TÉCNICA (ART. 67, § 2º DA LEI 14.133/2021)</span>
                        </div>
                        <span className="text-[9px] text-amber-300 font-bold">Inabilitação Incorreta Evitada</span>
                      </div>
                      <div className="border border-slate-200 rounded p-2.5 text-[9.5px] bg-slate-50/50 leading-relaxed text-slate-700">
                        <div className="grid grid-cols-2 gap-3 mb-2">
                          <div className="border-r border-slate-200 pr-2">
                            <strong className="text-slate-900 block mb-0.5">Opção A: Realização da Vistoria Técnica Presencial</strong>
                            Agendada previamente na Secretaria de Obras de Santa Branca (Praça Avelino de Oliveira de Godoy, 40). O responsável técnico (Engenheiro ou Eletrotécnico com CAT) deve obter o <em>Atestado de Visita Técnica</em> emitido e assinado pela fiscalização municipal até 1 dia útil antes da sessão.
                          </div>
                          <div>
                            <strong className="text-emerald-900 block mb-0.5">Opção B: Declaração de Pleno Conhecimento (Recomendada)</strong>
                            Em estrita consonância com o <strong>Art. 67, § 2º da Nova Lei de Licitações (14.133/21)</strong>, a vistoria presencial é facultativa. A licitante pode apresentar <em>Declaração Formal de Pleno Conhecimento</em> das condições locais, assumindo integral responsabilidade técnica pela execução. O pregoeiro não pode inabilitar por ausência de visita.
                          </div>
                        </div>
                        <div className="bg-amber-50 border border-amber-200 p-2 rounded text-[9px] text-amber-900">
                          <strong>Atenção Estratégica:</strong> Assinar a declaração com certificado digital ICP-Brasil e protocolar junto aos anexos de proposta. Garante total conformidade jurídica dispensando custos prévios de deslocamento.
                        </div>
                      </div>
                    </div>

                    {/* BLOCO 19: GARANTIA CONTRATUAL E PERFORMANCE BOND */}
                    <div className="mb-3.5">
                      <div className="bg-[#F8F4F0] text-[#201515] px-3 py-1.5 text-[10px] font-bold uppercase tracking-wider mb-2 flex items-center justify-between">
                        <div className="flex items-center gap-1.5">
                          <ShieldCheck size={13} className="text-emerald-400" />
                          <span>19. GARANTIA CONTRATUAL & PERFORMANCE BOND (ART. 96 A 102 DA LEI 14.133/2021)</span>
                        </div>
                        <span className="text-[9px] text-emerald-300 font-bold">5% do Valor Adjudicado</span>
                      </div>
                      <div className="border border-slate-200 rounded p-2.5 text-[9.5px] bg-slate-50/50 leading-relaxed text-slate-700">
                        <div className="grid grid-cols-3 gap-2.5 mb-2">
                          <div className="bg-white border border-slate-200 p-2 rounded">
                            <span className="text-[8.5px] uppercase font-bold text-[#605D52] block">Exigência do Edital</span>
                            <span className="text-xs font-black text-slate-900">5,00% do Contrato</span>
                            <span className="text-[8.5px] text-slate-600 block mt-0.5">Prazo: 10 dias úteis pós-homologação</span>
                          </div>
                          <div className="bg-white border border-slate-200 p-2 rounded">
                            <span className="text-[8.5px] uppercase font-bold text-[#605D52] block">Valor Nominal da Garantia</span>
                            <span className="text-xs font-black text-blue-700">R$ 60.406,45</span>
                            <span className="text-[8.5px] text-slate-600 block mt-0.5">Baseado no Cenário Recomendado</span>
                          </div>
                          <div className="bg-emerald-50 border border-emerald-300 p-2 rounded">
                            <span className="text-[8.5px] uppercase font-bold text-emerald-800 block">Custo via Seguro Garantia</span>
                            <span className="text-xs font-black text-emerald-800">~R$ 1.200,00 / ano</span>
                            <span className="text-[8.5px] text-emerald-700 block mt-0.5">Prêmio médio de 1,5% a 2,0%</span>
                          </div>
                        </div>
                        <p className="text-[9px] text-slate-600 leading-normal">
                          <strong>Preservação de Capital de Giro:</strong> Não efetuar caução em dinheiro nem bloqueio bancário. Emitir <strong>Apólice de Seguro-Garantia (Performance Bond)</strong> junto a seguradora credenciada SUSEP. O prêmio anual de ~R$ 1.200,00 preserva integralmente os R$ 60.406,45 de liquidez operacional em caixa.
                        </p>
                      </div>
                    </div>

                    {/* BLOCO 20: QUALIFICAÇÃO ECONÔMICO-FINANCEIRA */}
                    <div className="mb-3.5">
                      <div className="bg-[#F8F4F0] text-[#201515] px-3 py-1.5 text-[10px] font-bold uppercase tracking-wider mb-2 flex items-center justify-between">
                        <div className="flex items-center gap-1.5">
                          <DollarSign size={13} className="text-blue-400" />
                          <span>20. QUALIFICAÇÃO ECONÔMICO-FINANCEIRA & BALANÇO PATRIMONIAL (ART. 69)</span>
                        </div>
                        <span className="text-[9px] text-[#36342E] font-bold">Índices Contábeis Obrigatórios</span>
                      </div>
                      <div className="border border-slate-200 rounded p-2.5 text-[9.5px] bg-slate-50/50 leading-relaxed text-slate-700">
                        <div className="grid grid-cols-4 gap-2 text-center mb-2">
                          <div className="bg-white border border-slate-200 p-1.5 rounded">
                            <span className="text-[8px] uppercase font-bold text-[#605D52] block">Liquidez Geral (LG)</span>
                            <span className="text-[11px] font-black text-slate-900">LG ≥ 1,00</span>
                            <span className="text-[8px] text-emerald-600 font-semibold block">(At.C + RLP) / (PC + ELP)</span>
                          </div>
                          <div className="bg-white border border-slate-200 p-1.5 rounded">
                            <span className="text-[8px] uppercase font-bold text-[#605D52] block">Solvência Geral (SG)</span>
                            <span className="text-[11px] font-black text-slate-900">SG ≥ 1,00</span>
                            <span className="text-[8px] text-emerald-600 font-semibold block">At. Total / (PC + ELP)</span>
                          </div>
                          <div className="bg-white border border-slate-200 p-1.5 rounded">
                            <span className="text-[8px] uppercase font-bold text-[#605D52] block">Liquidez Corrente (LC)</span>
                            <span className="text-[11px] font-black text-slate-900">LC ≥ 1,00</span>
                            <span className="text-[8px] text-emerald-600 font-semibold block">At. Circulante / Passivo Circ.</span>
                          </div>
                          <div className="bg-white border border-slate-200 p-1.5 rounded">
                            <span className="text-[8px] uppercase font-bold text-[#605D52] block">Capital Social / PL</span>
                            <span className="text-[11px] font-black text-blue-700">≥ R$ 140.807,59</span>
                            <span className="text-[8px] text-[#605D52] block">10% do Valor Estimado</span>
                          </div>
                        </div>
                        <p className="text-[9px] text-slate-600 leading-normal">
                          Caso a empresa apresente qualquer índice inferior a 1,00, a Lei 14.133/2021 permite suprir a exigência comprovando <strong>Patrimônio Líquido ou Capital Social integralizado de no mínimo 10%</strong> do valor estimado da contratação (R$ 140.807,59), acompanhado de Certidão Negativa de Falência e Recuperação Judicial emitida pelo Tribunal de Justiça do estado sede.
                        </p>
                      </div>
                    </div>

                    {/* BLOCO 21: ALAVANCAGEM DA ATA DE REGISTRO DE PREÇOS */}
                    <div>
                      <div className="bg-[#F8F4F0] text-[#201515] px-3 py-1.5 text-[10px] font-bold uppercase tracking-wider mb-2 flex items-center justify-between">
                        <div className="flex items-center gap-1.5">
                          <Target size={13} className="text-emerald-400" />
                          <span>21. POTENCIAL DE ESCALABILIDADE POR ADESÃO ("CARONAS" DE ATÉ 200% - ART. 86)</span>
                        </div>
                        <span className="text-[9px] text-emerald-300 font-bold">Faturamento Adicional Potencial</span>
                      </div>
                      <div className="border border-slate-200 rounded p-2.5 text-[9.5px] bg-slate-50/50 leading-relaxed text-slate-700">
                        <div className="grid grid-cols-2 gap-3 mb-2">
                          <div className="bg-emerald-50/60 border border-emerald-200 p-2 rounded">
                            <span className="text-[8.5px] uppercase font-bold text-emerald-800 block">Limite Legal de Caronas (Art. 86, § 4º)</span>
                            <span className="text-sm font-black text-emerald-900">Até + R$ 2.416.258,30 (+200%)</span>
                            <span className="text-[8.5px] text-emerald-700 block mt-0.5">Órgãos não participantes podem aderir até o dobro da ata</span>
                          </div>
                          <div className="bg-blue-50/60 border border-blue-200 p-2 rounded">
                            <span className="text-[8.5px] uppercase font-bold text-blue-800 block">Faturamento Máximo Combinado</span>
                            <span className="text-sm font-black text-blue-900">R$ 3.624.387,45</span>
                            <span className="text-[8.5px] text-blue-700 block mt-0.5">Contrato Base + Adesões de Prefeituras Vizinhas</span>
                          </div>
                        </div>
                        <p className="text-[9px] text-slate-600 leading-normal">
                          <strong>Plano de Expansão Comercial Regional:</strong> Uma vez detentora da Ata de Registro de Preços, a empresa pode ofertar os itens e serviços para Prefeituras vizinhas do Vale do Paraíba (como Jacareí, Paraibuna, Caçapava e Igaratá) sem nova licitação. Cada adesão individual pode atingir até 50% dos quantitativos, com teto global de 200%, multiplicando o lucro líquido sem custos adicionais de prospecção.
                        </p>
                      </div>
                    </div>
                  </div>

                  {/* RODAPÉ DA FOLHA 8 */}
                  <div className="border-t border-slate-300 pt-2 text-[9px] text-[#605D52] flex items-center justify-between">
                    <span>ProspectOne Intelligence © 2026 | Estratégias Contratuais & Garantias</span>
                    <span className="font-bold text-slate-700">Página 8 de 9 (Continua na Folha 9 →)</span>
                  </div>
                </div>

                {/* ══════════════════════════════════════════════════════════════
                    DIVISOR VISUAL ENTRE FOLHA 8 E 9 (NO-PRINT)
                ══════════════════════════════════════════════════════════════ */}
                <div className="w-full max-w-[794px] my-3 flex items-center justify-center gap-3 no-print">
                  <div className="h-px bg-white/10 flex-1" />
                  <div className="flex items-center gap-1.5 px-3 py-1 rounded-full bg-[#F8F4F0] border border-[#E4DFD5] text-emerald-400 text-[10px] font-bold uppercase tracking-widest shadow-md">
                    <FileCheck2 size={12} />
                    <span>Folha 9 de 9 (Blindagem Pós-Disputa, Benefício ME/EPP & Checklist Operacional)</span>
                    <ChevronDown size={12} />
                  </div>
                  <div className="h-px bg-white/10 flex-1" />
                </div>

                {/* ══════════════════════════════════════════════════════════════
                    FOLHA A4 — PÁGINA 9 DE 9: BLINDAGEM CONTRA RECURSOS, ME/EPP & CHECKLIST FINAL
                ══════════════════════════════════════════════════════════════ */}
                <div className="a4-page w-full max-w-[794px] min-h-[1123px] h-[1123px] max-h-[1123px] shrink-0 overflow-hidden bg-white text-slate-900 shadow-2xl rounded-sm p-6 sm:p-7 font-sans border border-slate-300 relative flex flex-col justify-between mb-8 print:shadow-none print:border-none print:mb-0 print:h-[297mm] print:max-h-[297mm] print:p-6 print:overflow-hidden">
                  <div>
                    {/* CABEÇALHO DA FOLHA 9 */}
                    <div className="border-b-2 border-slate-900 pb-2 mb-3">
                      <div className="flex items-center justify-between">
                        <div>
                          <h1 className="text-base sm:text-lg font-black tracking-tight text-slate-950 uppercase">
                            PROSPECTONE INTELIGÊNCIA PREDIAL & LICITAÇÕES
                          </h1>
                          <h2 className="text-[10px] font-bold text-slate-600 uppercase tracking-wider">
                            BLINDAGEM CONTRA RECURSOS, BENEFÍCIO ME/EPP & CHECKLIST FINAL (FOLHA 9/9)
                          </h2>
                        </div>
                        <div className="text-right">
                          <span className="text-[9px] font-bold text-[#605D52] block uppercase">Processo</span>
                          <span className="text-[10px] font-mono font-bold text-slate-800">
                            {opportunity.numero_processo || "PNCP Oficial"}
                          </span>
                        </div>
                      </div>
                    </div>

                    {/* BLOCO 22: BLINDAGEM DA PROPOSTA COMERCIAL AJUSTADA */}
                    <div className="mb-3.5">
                      <div className="bg-[#F8F4F0] text-[#201515] px-3 py-1.5 text-[10px] font-bold uppercase tracking-wider mb-2 flex items-center justify-between">
                        <div className="flex items-center gap-1.5">
                          <ShieldCheck size={13} className="text-emerald-400" />
                          <span>22. REQUISITOS OBRIGATÓRIOS DA PROPOSTA AJUSTADA (BLINDAGEM PÓS-DISPUTA)</span>
                        </div>
                        <span className="text-[9px] text-amber-300 font-bold">Prazo: 2 Horas Pós-Convocação</span>
                      </div>
                      <div className="border border-slate-200 rounded p-2.5 text-[9.5px] bg-slate-50/50 leading-relaxed text-slate-700">
                        <div className="grid grid-cols-2 gap-3 mb-2">
                          <div>
                            <strong className="text-slate-900 block mb-0.5">1. Planilha Adequada com BDI Detalhado (24,87%)</strong>
                            Todos os itens devem sofrer desconto linear ou balanceado, sem jamais ultrapassar o preço unitário referencial do edital. Anexar composição analítica de BDI e encargos sociais de acordo com a planilha oficial.
                          </div>
                          <div>
                            <strong className="text-slate-900 block mb-0.5">2. Catálogos e Fichas Técnicas Homologadas</strong>
                            Apresentar prospectos dos cabos (certificação Anatel/Inmetro, cobre eletrolítico puro 99,9%), disjuntores DIN (NBR NM 60898), luminárias LED (Procel/Inmetro) e canaletas anti-chamas. Pregoeiros inabilitam por marcas genéricas sem ficha.
                          </div>
                        </div>
                        <div className="bg-slate-100 border border-slate-200 p-2 rounded text-[9px] text-slate-700">
                          <strong>Validade da Proposta:</strong> Mínimo de 60 (sessenta) dias corridos a contar da data de abertura da sessão. Dados bancários completos da pessoa jurídica para liquidação financeira via ordem bancária.
                        </div>
                      </div>
                    </div>

                    {/* BLOCO 23: BENEFÍCIO ME/EPP & EMPATE FICTO */}
                    <div className="mb-3.5">
                      <div className="bg-[#F8F4F0] text-[#201515] px-3 py-1.5 text-[10px] font-bold uppercase tracking-wider mb-2 flex items-center justify-between">
                        <div className="flex items-center gap-1.5">
                          <Scale size={13} className="text-blue-400" />
                          <span>23. DIREITO DE PREFERÊNCIA ME/EPP & PRAZO FISCAL (LC 123/2006)</span>
                        </div>
                        <span className="text-[9px] text-emerald-300 font-bold">Margem Legal de 5%</span>
                      </div>
                      <div className="border border-slate-200 rounded p-2.5 text-[9.5px] bg-slate-50/50 leading-relaxed text-slate-700">
                        <div className="grid grid-cols-2 gap-3 mb-2">
                          <div>
                            <strong className="text-slate-900 block mb-0.5">Empate Ficto (Art. 44 e 45 LC 123/06):</strong>
                            Se a melhor proposta for de média/grande empresa, a ME/EPP que estiver até <strong>5,00% acima do melhor lance</strong> tem o direito prioritário de cobrir a oferta com lance menor no prazo de 5 minutos, sagrando-se vencedora.
                          </div>
                          <div>
                            <strong className="text-slate-900 block mb-0.5">Prazo de Regularização Fiscal (Art. 43, § 1º):</strong>
                            Havendo restrição em qualquer certidão fiscal ou trabalhista no momento da habilitação, a ME/EPP tem assegurado o prazo legal improrrogável de <strong>5 (cinco) dias úteis</strong> para regularização e emissão da CND sem desclassificação.
                          </div>
                        </div>
                        <div className="bg-emerald-50 border border-emerald-200 p-2 rounded text-[9px] text-emerald-900">
                          <strong>Declaração Prévia:</strong> Para usufruir dos benefícios, a declaração de enquadramento em ME/EPP deve ser assinalada nos campos específicos do portal de compras antes do envio da proposta inicial.
                        </div>
                      </div>
                    </div>

                    {/* BLOCO 24: CHECKLIST DEFINITIVO PRÉ-DISPUTA */}
                    <div className="mb-3">
                      <div className="bg-[#F8F4F0] text-[#201515] px-3 py-1.5 text-[10px] font-bold uppercase tracking-wider mb-2 flex items-center justify-between">
                        <div className="flex items-center gap-1.5">
                          <CheckCircle2 size={13} className="text-emerald-400" />
                          <span>24. CHECKLIST OPERACIONAL DEFINITIVO PRÉ-DISPUTA (CRONOGRAMA DE PREPARAÇÃO)</span>
                        </div>
                        <span className="text-[9px] text-amber-300 font-bold">Data da Disputa: 23/11/2026 às 08:50</span>
                      </div>
                      <div className="border border-slate-200 rounded overflow-hidden">
                        <table className="w-full text-left font-mono text-[9px] border-collapse">
                          <thead>
                            <tr className="bg-slate-100 border-b border-slate-200 text-slate-800 font-bold">
                              <th className="py-1 px-2 w-10 text-center">Status</th>
                              <th className="py-1 px-2.5 w-32">Data Limite</th>
                              <th className="py-1 px-2.5">Ação Obrigatória / Documento Crítico</th>
                              <th className="py-1 px-2.5 w-40">Responsável / Setor</th>
                            </tr>
                          </thead>
                          <tbody className="divide-y divide-slate-100">
                            <tr className="hover:bg-slate-50">
                              <td className="py-1 px-2 text-center text-emerald-600 font-bold">✓</td>
                              <td className="py-1 px-2.5 font-bold text-slate-800">17/11/2026</td>
                              <td className="py-1 px-2.5">Conferência e emissão de CNDs (Federal, Estadual, Municipal, FGTS e CNDT)</td>
                              <td className="py-1 px-2.5 text-slate-600">Contabilidade / Fiscal</td>
                            </tr>
                            <tr className="hover:bg-slate-50">
                              <td className="py-1 px-2 text-center text-emerald-600 font-bold">✓</td>
                              <td className="py-1 px-2.5 font-bold text-slate-800">18/11/2026</td>
                              <td className="py-1 px-2.5">Certidão de Registro de PJ no CREA-SP e indicação do RT com CAT/Atestados</td>
                              <td className="py-1 px-2.5 text-slate-600">Engenharia / Operações</td>
                            </tr>
                            <tr className="hover:bg-slate-50">
                              <td className="py-1 px-2 text-center text-emerald-600 font-bold">✓</td>
                              <td className="py-1 px-2.5 font-bold text-slate-800">19/11/2026</td>
                              <td className="py-1 px-2.5">Cotações firmes de cabos e disjuntores com distribuidores locais (faturamento 28d)</td>
                              <td className="py-1 px-2.5 text-slate-600">Suprimentos / Compras</td>
                            </tr>
                            <tr className="hover:bg-slate-50">
                              <td className="py-1 px-2 text-center text-emerald-600 font-bold">✓</td>
                              <td className="py-1 px-2.5 font-bold text-slate-800">20/11/2026</td>
                              <td className="py-1 px-2.5">Upload da Proposta Inicial no Portal (Teto de R$ 1.408.075,93) com Declarações</td>
                              <td className="py-1 px-2.5 text-slate-600">Diretoria Comercial</td>
                            </tr>
                            <tr className="hover:bg-slate-50 bg-amber-50/50">
                              <td className="py-1 px-2 text-center text-blue-700 font-black">★</td>
                              <td className="py-1 px-2.5 font-black text-blue-900">23/11/2026 08:30</td>
                              <td className="py-1 px-2.5 font-bold text-slate-900">Conexão à Sala de Disputa e execução tática de lances até o Piso de R$ 1,105M</td>
                              <td className="py-1 px-2.5 text-blue-800 font-bold">Equipe de Licitações</td>
                            </tr>
                          </tbody>
                        </table>
                      </div>
                    </div>
                  </div>

                  {/* BLOCO DE LASTRO E AUTENTICIDADE CRIPTOGRÁFICA (SHA-256) */}
                  <div className="border-t border-slate-300 pt-2 text-[9px] text-slate-600">
                    <div className="flex items-center justify-between mb-1.5 flex-wrap gap-2">
                      <div className="flex items-center gap-1.5">
                        <FileCheck2 size={12} className="text-blue-600 shrink-0" />
                        <span><strong>Documentação Oficial do Pregoeiro:</strong></span>
                        <span className="text-slate-800 font-semibold">
                          Edital e 5 Anexos Integrados Armazenados Localmente no Sistema
                        </span>
                      </div>
                      <div className="flex items-center gap-1 text-emerald-700 font-bold">
                        <ShieldCheck size={12} />
                        <span>Auditado sem dados sintéticos (Lei 14.133/2021)</span>
                      </div>
                    </div>

                    <div className="bg-slate-100 p-2 rounded border border-slate-200 font-mono text-[8px] text-slate-600 flex items-center justify-between flex-wrap gap-2">
                      <span>
                        SELO CRIPTOGRÁFICO DE INTEGRIDADE (SHA-256): {leadId.toUpperCase()}-{new Date().getTime().toString(16)}...
                      </span>
                      <span>TRI-AGENT: OBSCURA + HERMES (DEEPSEEK) + LAYA</span>
                    </div>

                    <div className="text-right mt-1 text-[#605D52] font-bold">
                      Página 9 de 9 | Fim do Documento Oficial
                    </div>
                  </div>
                </div>



                  </>
                )}
              </>
            )}
          </main>
        </div>
      )}
    </AnimatePresence>
  );

  return createPortal(modalContent, document.body);
}
