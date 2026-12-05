"use client";
import { api, resolveLeadImageUrl, BACKEND } from '@/lib/api';
import { getCondoIntelligence, CondoIntel } from '@/lib/condoData';

import { useState, useEffect } from "react";
import { createPortal } from "react-dom";
import { motion, AnimatePresence } from "framer-motion";
import ChatPanel from "./ChatPanel";
import {
  X,
  Save,
  MapPin,
  Phone,
  Mail,
  Globe,
  ExternalLink,
  Clock,
  Loader2,
  User,
  Sparkles,
  Flame,
  Star,
  Check,
  Image as ImageIcon,
  AlertCircle,
  Building2,
  Building,
  ScrollText,
  Briefcase,
  ShieldAlert,
  Copy,
  ShieldCheck,
  AlertTriangle,
  Maximize2,
  DollarSign,
  Layers,
  Camera,
  Download,
  FileText
} from "lucide-react";
import OpportunityA4Modal from "./OpportunityA4Modal";

interface Lead {
  id?: string;
  name: string;
  address: string;
  score: number;
  email?: string;
  social_url?: string;
  booking_url?: string;
  phone?: string;
  responsavel_contato?: string;
  responsavel_nome?: string;
  website?: string;
  vision_image_url?: string;
  interaction_notes?: string;
  return_date?: string;
  contact_status?: string;
  is_favorite?: boolean | number;
  intencao_ativa?: boolean | number;
  resumo_sinal?: string;
  link_fonte?: string;
  score_urgencia?: number;
  categoria_demanda?: string;
  pilar?: string;
  crm_notes?: string;
  crm_response?: string;
  cnpj?: string;
  idade_anos?: number;
  fundacao?: string;
  alerta_nbr?: string;
  gatilho_venda?: string;
  torres?: number;
  andares?: number;
  area_fachada?: string;
  source?: string;
  justification?: string;
  [key: string]: any;
}

interface Props {
  lead: Lead;
  isOpen: boolean;
  onClose: () => void;
  onSave: () => void;
  readOnly?: boolean;
}

export default function LeadDetailModal({ lead, isOpen, onClose, onSave, readOnly = false }: Props) {
  const [mounted, setMounted] = useState(false);
  useEffect(() => {
    setMounted(true);
    return () => setMounted(false);
  }, []);

  const leadId = lead.id || lead.name.toLowerCase().replace(/\s+/g, "_").replace(/\//g, "-");

  const [notes, setNotes] = useState(lead.interaction_notes || "");
  const [returnDate, setReturnDate] = useState(lead.return_date || "");
  const [status, setStatus] = useState(lead.contact_status || "Aguardando Abordagem");
  const [saving, setSaving] = useState(false);
  const [crmNotes, setCrmNotes] = useState(lead.crm_notes || "");
  const [crmResponse, setCrmResponse] = useState(lead.crm_response || "");
  const [currentUser, setCurrentUser] = useState<any>(null);
  const [copiedCnpj, setCopiedCnpj] = useState(false);
  const [showFullPhoto, setShowFullPhoto] = useState(false);
  const [vikingLoading, setVikingLoading] = useState(false);
  const [vikingResult, setVikingResult] = useState<any>(null);
  const [vikingCopied, setVikingCopied] = useState(false);

  // Estado para Arquivo de Oportunidade do Hermes
  const [hermesLoading, setHermesLoading] = useState(false);
  const [opportunityData, setOpportunityData] = useState<any>(null);
  const [showOpportunity, setShowOpportunity] = useState(false);
  const [openOpportunityA4, setOpenOpportunityA4] = useState(false);
  const [downloadingOpportunityPdf, setDownloadingOpportunityPdf] = useState(false);
  const [downloadingEditalPdf, setDownloadingEditalPdf] = useState(false);

  // Inteligência Cadastral e NBR 5674 resolvida
  const intel: CondoIntel = getCondoIntelligence(lead);

  // Estado para foto de fachada
  const initialPhoto = lead.vision_image_url || intel.photo;
  const [fachadaUrl, setFachadaUrl] = useState(initialPhoto);
  const [fachadaInputVisible, setFachadaInputVisible] = useState(false);
  const [fachadaPreview, setFachadaPreview] = useState(initialPhoto);

  useEffect(() => {
    setNotes(lead.interaction_notes || "");
    setReturnDate(lead.return_date || "");
    setStatus(lead.contact_status || "Aguardando Abordagem");
    setCrmNotes(lead.crm_notes || "");
    setCrmResponse(lead.crm_response || "");
    const photoToUse = lead.vision_image_url || intel.photo;
    setFachadaUrl(photoToUse);
    setFachadaPreview(photoToUse);

    if (typeof window !== "undefined") {
      try {
        setCurrentUser(JSON.parse(localStorage.getItem("currentUser") || "{}"));
      } catch {}
    }
  }, [lead]);

  // Normalização do telefone para WhatsApp
  const phoneRaw = lead.phone || lead.responsavel_contato || "";
  const phoneNumbersOnly = phoneRaw.replace(/\D/g, "");

  let whatsappUrl = "";
  if (phoneNumbersOnly) {
    let formattedNum = phoneNumbersOnly;
    if (formattedNum.length === 10 || formattedNum.length === 11) {
      formattedNum = "55" + formattedNum;
    }
    whatsappUrl = `https://wa.me/${formattedNum}`;
  }

  // Google Maps Pinpoint & Street View Links (garantindo fachada e entrada principal do condomínio)
  const mapsUrl = `https://www.google.com/maps/search/?api=1&query=${encodeURIComponent(intel.maps_query || `${lead.name}, ${intel.address || lead.address}`)}`;
  const streetViewUrl = `https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=${intel.street_lat},${intel.street_lng}`;

  const handleCopyCnpj = () => {
    if (intel.cnpj) {
      navigator.clipboard.writeText(intel.cnpj);
      setCopiedCnpj(true);
      setTimeout(() => setCopiedCnpj(false), 2500);
    }
  };

  const handleQueryVikingRAG = async () => {
    setVikingLoading(true);
    try {
      const res = await fetch(`${BACKEND}/api/viking/rag/query`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          query: `Argumentação técnica da ABNT NBR 5674 e laudo de engenharia para fechamento de proposta de pintura de fachada do ${lead.name}`,
          condo_key: intel.key,
          tier: "L1"
        })
      });
      const data = await res.json();
      setVikingResult(data);
    } catch (err) {
      console.error("Erro ao consultar Viking RAG:", err);
    } finally {
      setVikingLoading(false);
    }
  };

  const handleCopyViking = () => {
    if (vikingResult?.answer) {
      navigator.clipboard.writeText(vikingResult.answer);
      setVikingCopied(true);
      setTimeout(() => setVikingCopied(false), 2500);
    }
  };

  const handleLoadOpportunity = async () => {
    if (opportunityData) {
      setShowOpportunity(!showOpportunity);
      return;
    }
    setHermesLoading(true);
    try {
      const res = await fetch(`${BACKEND}/api/lead/${lead.id}/opportunity`);
      const data = await res.json();
      if (data.success && data.opportunity) {
        setOpportunityData(data.opportunity);
        setShowOpportunity(true);
      }
    } catch (e) {
      console.error("Erro ao carregar oportunidade com Hermes:", e);
    } finally {
      setHermesLoading(false);
    }
  };

  const handleDownloadOpportunityPdf = async () => {
    setDownloadingOpportunityPdf(true);
    try {
      const downloadUrl = `${BACKEND}/api/lead/${lead.id}/opportunity/pdf`;
      const res = await fetch(downloadUrl);
      if (!res.ok) throw new Error("Falha no download");
      const blob = await res.blob();
      const url = window.URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      a.download = `Dossie_Oportunidade_${lead.id}.pdf`;
      document.body.appendChild(a);
      a.click();
      window.URL.revokeObjectURL(url);
      document.body.removeChild(a);
    } catch (err) {
      console.error("Erro ao baixar Dossiê de Oportunidade PDF:", err);
      window.open(`${BACKEND}/api/lead/${lead.id}/opportunity/pdf`, "_blank");
    } finally {
      setDownloadingOpportunityPdf(false);
    }
  };

  const handleDownloadEditalPdf = async () => {
    setDownloadingEditalPdf(true);
    try {
      const downloadUrl = `${BACKEND}/api/lead/${lead.id}/edital/pdf`;
      const res = await fetch(downloadUrl);
      if (!res.ok) throw new Error("Falha no download");
      const blob = await res.blob();
      const url = window.URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      a.download = `Edital_Oficial_Pregoeiro_${lead.id}.pdf`;
      document.body.appendChild(a);
      a.click();
      window.URL.revokeObjectURL(url);
      document.body.removeChild(a);
    } catch (err) {
      console.error("Erro ao baixar Edital Oficial:", err);
      window.open(`${BACKEND}/api/lead/${lead.id}/edital/pdf`, "_blank");
    } finally {
      setDownloadingEditalPdf(false);
    }
  };

  async function handleSave() {
    setSaving(true);
    try {
      const body = {
        notes,
        return_date: returnDate || null,
        contact_status: status,
        vision_image_url: fachadaPreview || null
      };
      const res = await api.interaction(leadId, body);
      if (res.ok) {
        onSave();
        onClose();
      } else {
        alert("Erro ao salvar dados comercial.");
      }
    } catch (error) {
      console.error("Erro ao salvar interação no CRM:", error);
      alert("Erro de conexão.");
    } finally {
      setSaving(false);
    }
  }

  function handleApplyFachada() {
    setFachadaPreview(fachadaUrl);
    setFachadaInputVisible(false);
  }

  const modalContent = (
    <AnimatePresence>
      {isOpen && (
        <div className="fixed inset-0 z-[99999] flex items-start md:items-center justify-center overflow-y-auto md:overflow-hidden">
          <motion.div
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
            onClick={onClose}
            className="absolute inset-0 bg-black/85 backdrop-blur-md"
          />

          <motion.div
            initial={{ opacity: 0, scale: 0.98 }}
            animate={{ opacity: 1, scale: 1 }}
            exit={{ opacity: 0, scale: 0.98 }}
            className="bg-slate-950 border border-white/10 w-screen h-screen fixed inset-0 max-w-none rounded-none p-4 sm:p-6 md:p-8 lg:p-10 shadow-2xl relative z-10 flex flex-col md:flex-row gap-6 md:gap-8 overflow-y-auto md:overflow-hidden"
          >
            {/* Warning Banner for ReadOnly */}
            {readOnly && (
              <div className="fixed top-0 left-0 right-0 bg-yellow-400/10 border-b border-yellow-400/20 text-yellow-400 text-[10px] font-black uppercase tracking-[0.2em] py-2 px-6 flex items-center gap-2 z-[25]">
                <ShieldAlert size={14} className="animate-pulse" />
                <span>Modo de Visualização (Outro Vendedor Favoritou / Somente Leitura)</span>
              </div>
            )}

            {/* Close Button */}
            <button
              onClick={onClose}
              className="fixed top-3 right-3 md:top-5 md:right-5 p-2.5 rounded-full bg-slate-900/90 border border-white/15 text-slate-300 hover:text-white hover:bg-slate-800 transition-all z-40 flex items-center gap-2 shadow-xl backdrop-blur-md"
              title="Fechar CRM"
            >
              <span className="text-[10px] font-black uppercase tracking-widest pl-1 hidden sm:inline">Fechar</span>
              <X size={16} />
            </button>

            {/* ══════════════════════════════════════════════════════════════
                COLUNA 1: DOSSIÊ COMPLETO DO CONDOMÍNIO (FACHADA, NBR 5674, CNPJ)
            ══════════════════════════════════════════════════════════════ */}
            <div className={`flex-1 flex flex-col gap-4 md:border-r md:border-white/10 md:pr-6 md:overflow-y-auto md:max-h-full pr-1 scrollbar-thin ${readOnly ? "pt-10 md:pt-4" : "pt-6 md:pt-0"}`}>

              {/* ── 1. CABEÇALHO & BADGES ── */}
              <div>
                <div className="flex items-center gap-1.5 mb-2 flex-wrap">
                  <span className="bg-yellow-400/15 text-yellow-300 text-[9px] font-black uppercase tracking-widest px-2.5 py-0.5 rounded-full border border-yellow-400/30 flex items-center gap-1 shadow-sm">
                    <Sparkles size={9} /> Demanda Verificada
                  </span>
                  <span className="bg-blue-500/15 text-blue-300 text-[9px] font-black uppercase tracking-widest px-2.5 py-0.5 rounded-full border border-blue-500/30 flex items-center gap-1">
                    <Building2 size={9} /> Pilar A: Condomínio Vertical
                  </span>
                  <span className="bg-emerald-500/15 text-emerald-300 text-[9px] font-black uppercase tracking-widest px-2.5 py-0.5 rounded-full border border-emerald-500/30 flex items-center gap-1">
                    <ShieldCheck size={9} /> Dossiê Obscura Ativo
                  </span>
                  {lead.is_favorite ? (
                    <span className="bg-rose-500/15 text-rose-400 text-[9px] font-black uppercase tracking-widest px-2.5 py-0.5 rounded-full border border-rose-500/30 flex items-center gap-1">
                      <Flame size={9} className="fill-rose-400" /> Lead Quente
                    </span>
                  ) : null}
                </div>

                <h2 className="text-xl sm:text-2xl lg:text-3xl font-black text-white uppercase tracking-tight leading-tight pr-6">
                  {lead.name}
                </h2>

                <div className="flex items-center justify-between gap-3 mt-2.5 flex-wrap">
                  <p className="text-slate-300 text-xs flex items-center gap-1.5 font-medium">
                    <MapPin size={13} className="text-yellow-400 shrink-0" />
                    <span>{intel.address || lead.address}</span>
                  </p>

                  <div className="flex items-center gap-2 flex-wrap">
                    <a
                      href={streetViewUrl}
                      target="_blank"
                      rel="noreferrer"
                      className="bg-sky-500/20 hover:bg-sky-500/30 text-sky-300 border border-sky-500/40 text-[10px] font-black uppercase tracking-wider px-2.5 py-1 rounded-lg inline-flex items-center gap-1.5 transition-all shadow-sm hover:scale-[1.02]"
                      title="Ver fachada 360° no Google Street View"
                    >
                      <Camera size={11} className="text-sky-400" /> Street View 360° <ExternalLink size={9} />
                    </a>

                    <a
                      href={mapsUrl}
                      target="_blank"
                      rel="noreferrer"
                      className="bg-yellow-400/20 hover:bg-yellow-400/30 text-yellow-300 border border-yellow-400/40 text-[10px] font-black uppercase tracking-wider px-2.5 py-1 rounded-lg inline-flex items-center gap-1.5 transition-all shadow-sm hover:scale-[1.02]"
                      title="Abrir o ponto exato do condomínio no Google Maps"
                    >
                      <MapPin size={11} className="text-yellow-400" /> Ponto Exato no Maps <ExternalLink size={9} />
                    </a>
                  </div>
                </div>
              </div>

              {/* ── 2. VISTORIA DE FACHADA (IMAGEM BAIXADA LOCALMENTE) ── */}
              <div className="bg-slate-900/80 rounded-2xl border border-white/10 overflow-hidden relative group">
                <div className="relative h-48 sm:h-56 md:h-60 w-full overflow-hidden bg-slate-950">
                  <img
                    src={resolveLeadImageUrl(fachadaPreview)}
                    className="w-full h-full object-cover transition-transform duration-500 group-hover:scale-105"
                    alt={`Fachada de ${lead.name}`}
                    onError={(e) => {
                      (e.target as HTMLImageElement).src = "/static/vistorias/fachada_alphaclub.jpg";
                    }}
                  />
                  <div className="absolute inset-0 bg-gradient-to-t from-slate-950 via-slate-950/20 to-transparent" />

                  {/* Badges sobre a foto */}
                  <div className="absolute top-2.5 left-2.5 right-2.5 flex items-center justify-between gap-2">
                    <span className="bg-black/75 backdrop-blur-md text-emerald-400 text-[9px] font-black uppercase tracking-wider px-2.5 py-1 rounded-lg border border-emerald-500/30 flex items-center gap-1 shadow-md">
                      <ImageIcon size={10} /> Foto de Fachada Baixada
                    </span>

                    <a
                      href={streetViewUrl}
                      target="_blank"
                      rel="noreferrer"
                      className="bg-slate-950/85 hover:bg-sky-500 hover:text-slate-950 backdrop-blur-md text-sky-300 text-[9px] font-black uppercase tracking-wider px-2.5 py-1 rounded-lg border border-sky-400/40 flex items-center gap-1 shadow-md transition-all"
                      title="Ver prédio real no Google Street View 360°"
                    >
                      <Camera size={10} /> Ver Fachada no Street View 360° <ExternalLink size={8} />
                    </a>
                  </div>

                  {/* Métricas do Condomínio Sobrepostas */}
                  <div className="absolute bottom-2.5 left-2.5 right-2.5 flex items-center justify-between text-white text-[10px] font-bold flex-wrap gap-1.5">
                    <div className="flex items-center gap-2">
                      <span className="bg-slate-950/80 backdrop-blur-md px-2.5 py-1 rounded-md border border-white/10 flex items-center gap-1">
                        <Building size={11} className="text-yellow-400" /> {intel.torres} {intel.torres > 1 ? "Torres" : "Torre"}
                      </span>
                      <span className="bg-slate-950/80 backdrop-blur-md px-2.5 py-1 rounded-md border border-white/10 flex items-center gap-1">
                        <Layers size={11} className="text-blue-400" /> {intel.andares} Andares
                      </span>
                      <span className="bg-slate-950/80 backdrop-blur-md px-2.5 py-1 rounded-md border border-white/10 flex items-center gap-1">
                        <Sparkles size={11} className="text-amber-400" /> {intel.area_fachada_m2}
                      </span>
                    </div>

                    {!readOnly && (
                      <button
                        onClick={() => setFachadaInputVisible(v => !v)}
                        className="bg-slate-900/90 hover:bg-yellow-400 hover:text-slate-900 text-slate-300 text-[9px] font-black uppercase tracking-wider px-2 py-1 rounded-md border border-white/15 transition-all flex items-center gap-1 backdrop-blur-sm"
                      >
                        <ImageIcon size={9} /> Alterar Foto
                      </button>
                    )}
                  </div>
                </div>

                {/* Edição de URL da Fachada se necessário */}
                <AnimatePresence>
                  {fachadaInputVisible && !readOnly && (
                    <motion.div
                      initial={{ opacity: 0, height: 0 }}
                      animate={{ opacity: 1, height: "auto" }}
                      exit={{ opacity: 0, height: 0 }}
                      className="p-3 bg-slate-950 border-t border-white/10"
                    >
                      <label className="text-[9px] font-black text-yellow-400 uppercase tracking-widest block mb-1">
                        URL da Foto da Fachada
                      </label>
                      <div className="flex gap-2">
                        <input
                          type="url"
                          value={fachadaUrl}
                          onChange={e => setFachadaUrl(e.target.value)}
                          placeholder="https://exemplo.com/fachada.jpg"
                          className="flex-1 bg-slate-900 border border-white/10 text-white text-xs font-medium rounded-lg px-3 py-1.5 outline-none focus:border-yellow-400"
                        />
                        <button
                          onClick={handleApplyFachada}
                          className="bg-yellow-400 hover:bg-yellow-300 text-slate-900 font-black px-3 py-1.5 rounded-lg text-[9px] uppercase tracking-widest transition-all"
                        >
                          Aplicar
                        </button>
                      </div>
                    </motion.div>
                  )}
                </AnimatePresence>
              </div>

              {/* ── 2.4 LASTRO OFICIAL DOCUMENTADO PELO OBSCURA ── */}
              <div className="bg-gradient-to-r from-blue-950/60 via-slate-900 to-indigo-950/60 border-2 border-blue-400/40 rounded-2xl p-4 shadow-xl">
                <div className="flex items-center justify-between mb-2.5 flex-wrap gap-2">
                  <div className="flex items-center gap-2">
                    <div className="w-8 h-8 rounded-xl bg-blue-500/20 border border-blue-400/40 flex items-center justify-center text-cyan-400 shrink-0">
                      <ShieldCheck size={16} />
                    </div>
                    <div>
                      <h4 className="text-xs font-black text-cyan-300 uppercase tracking-wider flex items-center gap-1.5">
                        Lastro Oficial & Fonte Auditada pelo Obscura
                      </h4>
                      <p className="text-[10px] text-slate-400">
                        {lead.pilar === 'A' ? 'Licitação Pública Oficial' : 'Edificação & Demanda Privada Verificada'}
                      </p>
                    </div>
                  </div>
                  {lead.link_fonte && (
                    <a
                      href={lead.link_fonte}
                      target="_blank"
                      rel="noopener noreferrer"
                      className="px-3 py-1.5 rounded-xl bg-blue-600 hover:bg-blue-500 text-white text-xs font-bold flex items-center gap-1.5 transition-all shadow-md hover:scale-105"
                      title="Abrir página oficial navegada pelo Obscura"
                    >
                      <Globe size={13} />
                      Abrir Fonte Original
                      <ExternalLink size={11} />
                    </a>
                  )}
                </div>

                <div className="grid grid-cols-1 sm:grid-cols-3 gap-2.5 text-xs mt-3">
                  {/* CNPJ Auditado */}
                  <div className="bg-slate-950/80 p-2.5 rounded-xl border border-white/5">
                    <span className="text-[9px] font-black text-slate-500 uppercase tracking-wider block mb-0.5">
                      CNPJ do Solicitante / Entidade
                    </span>
                    <div className="flex items-center justify-between gap-1">
                      <span className="font-mono font-bold text-white text-xs">{intel.cnpj || 'Consultar no Dossiê'}</span>
                      <button
                        onClick={handleCopyCnpj}
                        className="p-1 hover:bg-white/10 rounded text-slate-400 hover:text-yellow-400 transition-colors"
                        title="Copiar CNPJ"
                      >
                        {copiedCnpj ? <Check size={12} className="text-emerald-400" /> : <Copy size={12} />}
                      </button>
                    </div>
                  </div>

                  {/* Canal / Origem Documental */}
                  <div className="bg-slate-950/80 p-2.5 rounded-xl border border-white/5">
                    <span className="text-[9px] font-black text-slate-500 uppercase tracking-wider block mb-0.5">
                      Origem Documental
                    </span>
                    <span className="font-bold text-cyan-300 text-[11px] truncate block" title={lead.source || 'Portal Oficial'}>
                      {lead.source || 'Portal Nacional PNCP'}
                    </span>
                  </div>

                  {/* Responsável / Solicitante */}
                  <div className="bg-slate-950/80 p-2.5 rounded-xl border border-white/5">
                    <span className="text-[9px] font-black text-slate-500 uppercase tracking-wider block mb-0.5">
                      Responsável Oficial
                    </span>
                    <span className="font-bold text-white text-[11px] truncate block" title={lead.responsavel_nome || intel.solicitante_nome}>
                      {lead.responsavel_nome || intel.solicitante_nome || 'Comissão de Obras / Gestão'}
                    </span>
                  </div>
                </div>

                {/* Justificativa / Objeto Real */}
                <div className="mt-3 p-2.5 bg-slate-950/90 rounded-xl border border-white/5 text-[11px] text-slate-300 leading-relaxed">
                  <span className="font-bold text-yellow-400">Objeto & Demanda Auditada: </span>
                  {lead.justification || lead.resumo_sinal || 'Pintura técnica e revitalização predial em conformidade com normas ABNT.'}
                </div>

                {/* BOTÃO ACIONAR HERMES — ARQUIVO DE OPORTUNIDADE */}
                <div className="mt-3 pt-3 border-t border-white/10 flex items-center justify-between flex-wrap gap-2">
                  <div className="flex items-center gap-1.5 text-[11px] text-slate-400">
                    <Sparkles size={13} className="text-yellow-400" />
                    <span>Análise Forense do Edital / Chamamento via <strong>Hermes + Obscura</strong></span>
                  </div>
                  <div className="flex items-center gap-2 flex-wrap">
                    <button
                      onClick={() => setOpenOpportunityA4(true)}
                      className="px-3.5 py-2 rounded-xl bg-gradient-to-r from-yellow-400 via-amber-400 to-amber-500 hover:from-yellow-300 hover:to-amber-400 text-slate-950 text-[10px] font-black uppercase tracking-wider flex items-center gap-1.5 transition-all shadow-md shadow-amber-500/20 active:scale-95"
                      title="Visualizar em formato Folha A4 oficial e baixar PDF"
                    >
                      <FileText size={13} />
                      <span>Arquivo de Oportunidade (Página A4)</span>
                    </button>
                    <button
                      onClick={handleDownloadOpportunityPdf}
                      disabled={downloadingOpportunityPdf}
                      className="px-3 py-2 rounded-xl bg-slate-900 hover:bg-slate-800 text-yellow-400 border border-yellow-400/30 text-[10px] font-black uppercase tracking-wider flex items-center gap-1.5 transition-all active:scale-95 disabled:opacity-50"
                      title="Baixar Dossiê Executivo da Oportunidade Comercial em PDF Oficial"
                    >
                      {downloadingOpportunityPdf ? (
                        <Loader2 size={13} className="animate-spin text-yellow-400" />
                      ) : (
                        <Download size={13} className="text-yellow-400" />
                      )}
                      <span>Baixar Dossiê da Oportunidade (PDF)</span>
                    </button>
                    <button
                      onClick={handleDownloadEditalPdf}
                      disabled={downloadingEditalPdf}
                      className="px-3 py-2 rounded-xl bg-blue-950/80 hover:bg-blue-900 text-blue-300 border border-blue-400/40 text-[10px] font-black uppercase tracking-wider flex items-center gap-1.5 transition-all active:scale-95 disabled:opacity-50"
                      title="Baixar Caderno Completo do Edital Oficial (Pregoeiro & 5 Anexos) em PDF"
                    >
                      {downloadingEditalPdf ? (
                        <Loader2 size={13} className="animate-spin text-blue-300" />
                      ) : (
                        <FileText size={13} className="text-blue-300" />
                      )}
                      <span>Baixar Edital Oficial (PDF)</span>
                    </button>
                  </div>
                </div>

                {/* PAINEL ARQUIVO DE OPORTUNIDADE (HERMES) */}
                {showOpportunity && opportunityData && (
                  <motion.div
                    initial={{ opacity: 0, y: 10 }}
                    animate={{ opacity: 1, y: 0 }}
                    className="mt-4 p-4 rounded-xl bg-slate-950/95 border border-amber-400/40 text-xs space-y-3.5"
                  >
                    {/* Header da Oportunidade */}
                    <div className="flex items-center justify-between pb-2 border-b border-white/10 flex-wrap gap-2">
                      <div>
                        <span className="text-[9px] font-black text-amber-400 uppercase tracking-widest block">
                          Caderno Técnico & Viabilidade Executiva
                        </span>
                        <h5 className="text-sm font-black text-white">{opportunityData.titulo_oportunidade}</h5>
                      </div>
                      <div className="flex items-center gap-2">
                        <span className={`px-2.5 py-1 rounded-full text-[10px] font-black uppercase tracking-wider ${
                          opportunityData.parecer_executivo_viabilidade?.recomendacao?.includes("GO")
                            ? "bg-emerald-500/20 text-emerald-300 border border-emerald-400/40"
                            : "bg-rose-500/20 text-rose-300 border border-rose-400/40"
                        }`}>
                          Parecer: {opportunityData.parecer_executivo_viabilidade?.recomendacao || "Sob Análise"}
                        </span>
                        <span className="bg-yellow-400/20 text-yellow-300 text-[10px] font-mono px-2 py-0.5 rounded font-black border border-yellow-400/30">
                          Score: {opportunityData.parecer_executivo_viabilidade?.score_viabilidade || 90}/100
                        </span>
                      </div>
                    </div>

                    {/* Vigência e Prazos Críticos */}
                    <div className="bg-slate-900/80 p-3 rounded-xl border border-white/5 space-y-1">
                      <span className="text-[10px] font-black text-slate-400 uppercase tracking-wider block">
                        ⏱️ Vigência & Prazos Críticos do Chamamento
                      </span>
                      <div className="grid grid-cols-1 sm:grid-cols-2 gap-2 text-[11px] text-slate-300 pt-1">
                        <div><strong>Status:</strong> <span className="text-emerald-400 font-bold">{opportunityData.vigencia_prazos?.status_vigencia}</span></div>
                        <div><strong>Envio de Propostas:</strong> {opportunityData.vigencia_prazos?.prazo_envio_propostas}</div>
                        <div><strong>Abertura de Lances:</strong> {opportunityData.vigencia_prazos?.abertura_sessao_lances}</div>
                        <div><strong>Prazo Impugnação:</strong> {opportunityData.vigencia_prazos?.prazo_impugnacao}</div>
                      </div>
                    </div>

                    {/* Condições de Habilitação & Mão de Obra CLT */}
                    <div className="bg-slate-900/80 p-3 rounded-xl border border-white/5 space-y-2">
                      <span className="text-[10px] font-black text-amber-300 uppercase tracking-wider block">
                        👷 Exigências de Mão de Obra & Habilitação
                      </span>
                      <div className="p-2.5 rounded-lg bg-slate-950/80 border border-amber-500/20 text-[11px]">
                        <strong className="text-yellow-400 block mb-0.5">Exigência de Funcionário Registrado (CLT):</strong>
                        <p className="text-slate-200">{opportunityData.condicoes_habilitacao?.exigencia_clt_mao_de_obra}</p>
                        <p className="text-[10px] text-slate-400 mt-1 italic">{opportunityData.condicoes_habilitacao?.detalhes_trabalhistas}</p>
                      </div>

                      <div className="space-y-1 text-[11px]">
                        <strong className="text-slate-400 block text-[10px] uppercase">Qualificação Técnica & Certificações:</strong>
                        <ul className="list-disc pl-4 space-y-0.5 text-slate-300 text-[10px]">
                          {opportunityData.condicoes_habilitacao?.qualificacao_tecnica?.map((q: string, idx: number) => (
                            <li key={idx}>{q}</li>
                          ))}
                        </ul>
                      </div>
                    </div>

                    {/* Engenharia Financeira & Tributos a Pagar */}
                    <div className="bg-slate-900/80 p-3 rounded-xl border border-white/5 space-y-2">
                      <span className="text-[10px] font-black text-blue-400 uppercase tracking-wider block">
                        💵 Como Vamos Receber & Estimativa de Impostos
                      </span>
                      <div className="grid grid-cols-1 sm:grid-cols-2 gap-2 text-[11px]">
                        <div className="bg-slate-950/80 p-2 rounded-lg border border-white/5">
                          <span className="text-[9px] text-slate-400 block">Forma de Pagamento:</span>
                          <span className="text-slate-200 font-medium">{opportunityData.engenharia_financeira_tributos?.forma_pagamento}</span>
                        </div>
                        <div className="bg-slate-950/80 p-2 rounded-lg border border-white/5">
                          <span className="text-[9px] text-slate-400 block">Carga Tributária Estimada:</span>
                          <span className="text-yellow-400 font-bold">{opportunityData.engenharia_financeira_tributos?.estimativa_impostos?.aliquota_efetiva_estimada}</span>
                        </div>
                      </div>
                      <div className="text-[10px] text-slate-300 space-y-0.5 bg-slate-950/50 p-2 rounded-lg">
                        <div>• <strong>ISS:</strong> {opportunityData.engenharia_financeira_tributos?.estimativa_impostos?.iss_retencao}</div>
                        <div>• <strong>INSS (Mão de Obra):</strong> {opportunityData.engenharia_financeira_tributos?.estimativa_impostos?.inss_cessao_mao_obra}</div>
                        <div>• <strong>Regime Recomendado:</strong> {opportunityData.engenharia_financeira_tributos?.estimativa_impostos?.regime_tributario_recomendado}</div>
                      </div>
                    </div>

                    {/* Como Vamos Executar (Equipamentos e Materiais) */}
                    <div className="bg-slate-900/80 p-3 rounded-xl border border-white/5 space-y-1.5 text-[11px]">
                      <span className="text-[10px] font-black text-slate-400 uppercase tracking-wider block">
                        🏗️ Logística & Equipamentos de Execução
                      </span>
                      <ul className="list-disc pl-4 space-y-0.5 text-slate-300 text-[10px]">
                        {opportunityData.plano_execucao_logistica?.equipamentos_obrigatorios?.map((eq: string, idx: number) => (
                          <li key={idx}>{eq}</li>
                        ))}
                      </ul>
                      <div className="pt-1 text-[10px] text-slate-400">
                        <strong>Materiais & Tintas:</strong> {opportunityData.plano_execucao_logistica?.especificacao_materiais}
                      </div>
                    </div>

                    {/* Resumo Estratégico */}
                    <div className="p-2.5 rounded-lg bg-amber-500/10 border border-amber-400/20 text-[11px] text-amber-200/90 leading-relaxed">
                      <strong>Parecer Estratégico da ProspectOne: </strong>
                      {opportunityData.parecer_executivo_viabilidade?.resumo_estrategico}
                    </div>
                  </motion.div>
                )}
              </div>

              {/* ── 2.5 DADOS DA COTAÇÃO & SOLICITANTE DO PEDIDO (TEMPO DE VIDA DA DEMANDA) ── */}
              <div className="bg-gradient-to-br from-yellow-950/40 via-slate-900/80 to-slate-950 border-2 border-yellow-400/40 rounded-2xl p-4 relative overflow-hidden shadow-xl shadow-yellow-950/20">
                <div className="absolute top-0 right-0 w-32 h-32 bg-yellow-400/10 rounded-full blur-2xl pointer-events-none" />

                {/* Header com Status e Tempo Restante */}
                <div className="flex items-center justify-between gap-2 mb-3 flex-wrap">
                  <div className="flex items-center gap-2">
                    <div className="w-8 h-8 rounded-xl bg-yellow-400/20 border border-yellow-400/40 flex items-center justify-center text-yellow-400 shrink-0">
                      <Clock size={16} className="animate-pulse" />
                    </div>
                    <div>
                      <div className="flex items-center gap-2 flex-wrap">
                        <h4 className="text-[11px] font-black text-yellow-400 uppercase tracking-widest">
                          Dados da Cotação & Solicitante Oficial
                        </h4>
                        <span className="bg-emerald-500/20 text-emerald-400 text-[9px] font-black uppercase px-2 py-0.5 rounded border border-emerald-500/30">
                          {intel.status_cotacao}
                        </span>
                      </div>
                      <p className="text-[11px] text-slate-300 font-medium">
                        Canal / Origem: <span className="font-bold text-white">{intel.canal_pedido}</span>
                      </p>
                    </div>
                  </div>

                  {/* Badge Tempo Restante */}
                  <div className="bg-amber-500/20 border border-amber-400/40 px-3 py-1.5 rounded-xl text-right">
                    <div className="text-[9px] font-black uppercase text-amber-300 tracking-wider">Janela de Cotação</div>
                    <div className="text-xs font-black text-white flex items-center gap-1 justify-end">
                      <Clock size={12} className="text-yellow-400" />
                      Restam {intel.dias_restantes} dias ({intel.prazo_limite})
                    </div>
                  </div>
                </div>

                {/* Grid com Solicitante, Data do Pedido, Prazo e Contato */}
                <div className="grid grid-cols-1 sm:grid-cols-2 gap-2.5 text-xs mb-3">
                  {/* Solicitante Oficial */}
                  <div className="bg-slate-950/80 p-2.5 rounded-xl border border-white/5 space-y-0.5">
                    <span className="text-[9px] font-black text-slate-500 uppercase tracking-wider block">
                      👤 Solicitante do Orçamento
                    </span>
                    <div className="font-bold text-white text-xs truncate" title={intel.solicitante_nome}>
                      {intel.solicitante_nome}
                    </div>
                    <div className="text-[10px] text-yellow-400 font-semibold truncate" title={intel.solicitante_cargo}>
                      {intel.solicitante_cargo}
                    </div>
                  </div>

                  {/* Data do Pedido e Frescor */}
                  <div className="bg-slate-950/80 p-2.5 rounded-xl border border-white/5 space-y-0.5">
                    <span className="text-[9px] font-black text-slate-500 uppercase tracking-wider block">
                      📅 Data e Horário do Pedido
                    </span>
                    <div className="font-bold text-white text-xs">
                      {intel.data_pedido}
                    </div>
                    <div className="text-[10px] text-emerald-400 font-semibold flex items-center gap-1">
                      <Check size={11} /> Aberta há {intel.dias_aberto} {intel.dias_aberto === 1 ? "dia" : "dias"} (Fresca)
                    </div>
                  </div>

                  {/* Telefone / Ramal do Solicitante */}
                  <div className="bg-slate-950/80 p-2.5 rounded-xl border border-white/5 space-y-0.5">
                    <span className="text-[9px] font-black text-slate-500 uppercase tracking-wider block">
                      📞 Contato Direto do Solicitante
                    </span>
                    <div className="font-bold text-white text-xs font-mono">
                      {intel.solicitante_contato}
                    </div>
                    <div className="text-[10px] text-slate-400">
                      Canal para envio de orçamento
                    </div>
                  </div>

                  {/* Prazo Limite para Entrega da Proposta */}
                  <div className="bg-slate-950/80 p-2.5 rounded-xl border border-white/5 space-y-0.5">
                    <span className="text-[9px] font-black text-slate-500 uppercase tracking-wider block">
                      ⏱️ Prazo Limite para Envio
                    </span>
                    <div className="font-bold text-rose-400 text-xs flex items-center gap-1">
                      Até {intel.prazo_limite}
                    </div>
                    <div className="text-[10px] text-slate-400">
                      Encerramento da fase de 3 propostas
                    </div>
                  </div>
                </div>

                {/* Alerta de Urgência & Decisão na Assembleia */}
                <div className="bg-yellow-400/10 border border-yellow-400/20 rounded-xl p-2.5 text-xs text-yellow-200/90 leading-relaxed">
                  <div className="font-black text-yellow-400 uppercase text-[10px] tracking-wider mb-1 flex items-center gap-1">
                    <AlertTriangle size={12} className="text-yellow-400" /> Motivo de Urgência & Decisão do Condomínio:
                  </div>
                  <p className="text-[11px] text-slate-300">
                    {intel.motivo_urgencia}
                  </p>
                </div>
              </div>

              {/* ── 3. CARD ALERTA ABNT NBR 5674: CICLO DE 5 ANOS DE REPINTURA ── */}
              <div className="bg-gradient-to-br from-amber-950/40 via-slate-900/70 to-slate-950 border-2 border-amber-500/40 rounded-2xl p-4 relative overflow-hidden shadow-lg shadow-amber-950/20">
                <div className="absolute top-0 right-0 w-28 h-28 bg-amber-500/10 rounded-full blur-2xl pointer-events-none" />

                <div className="flex items-center justify-between gap-2 mb-2">
                  <div className="flex items-center gap-2">
                    <div className="w-7 h-7 rounded-lg bg-amber-500/20 border border-amber-500/40 flex items-center justify-center text-amber-400">
                      <AlertTriangle size={15} />
                    </div>
                    <div>
                      <h4 className="text-[10px] font-black text-amber-300 uppercase tracking-widest">
                        Lei de Fachadas & ABNT NBR 5674
                      </h4>
                      <p className="text-[11px] font-bold text-white">
                        Ciclo Quinquenal Obrigatório de Repintura
                      </p>
                    </div>
                  </div>
                  <span className="bg-amber-400 text-slate-950 text-[9px] font-black uppercase px-2 py-0.5 rounded shadow">
                    {intel.ciclo_nbr}
                  </span>
                </div>

                <div className="bg-slate-950/80 rounded-xl p-3 border border-white/5 space-y-1.5 text-xs">
                  <div className="flex items-center justify-between text-slate-400">
                    <span>Tempo de Existência / Fundação:</span>
                    <span className="font-black text-white">{intel.idade} anos ({intel.fundacao})</span>
                  </div>
                  <div className="flex items-center justify-between text-slate-400">
                    <span>Conformidade Técnica:</span>
                    <span className="font-bold text-amber-400">Renovação Técnica Exigida por Norma</span>
                  </div>
                  <div className="pt-1.5 border-t border-white/5 text-slate-300 text-[11px] leading-relaxed">
                    <span className="font-bold text-yellow-400">🎯 Argumento de Fechamento com o Síndico: </span>
                    {intel.gatilho_venda}
                  </div>
                </div>
              </div>

              {/* ── 4. DADOS CADASTRAIS & CANAIS DIGITAIS OFICIAIS ── */}
              <div className="bg-slate-900/60 rounded-2xl p-4 border border-white/10 space-y-3">
                <h4 className="text-[10px] font-black text-slate-400 uppercase tracking-[0.2em] flex items-center gap-1.5">
                  <Building2 size={12} className="text-yellow-400" /> Dados Cadastrais & Contatos Oficiais
                </h4>

                <div className="grid grid-cols-1 sm:grid-cols-2 gap-3 text-xs">
                  {/* CNPJ */}
                  <div className="bg-slate-950/80 p-2.5 rounded-xl border border-white/5">
                    <span className="text-[9px] font-black text-slate-500 uppercase tracking-wider block mb-0.5">
                      CNPJ da Edificação
                    </span>
                    <div className="flex items-center justify-between gap-1">
                      <span className="font-mono font-bold text-white text-xs">{intel.cnpj}</span>
                      <button
                        onClick={handleCopyCnpj}
                        className="p-1 hover:bg-white/10 rounded text-slate-400 hover:text-yellow-400 transition-colors"
                        title="Copiar CNPJ"
                      >
                        {copiedCnpj ? <Check size={12} className="text-emerald-400" /> : <Copy size={12} />}
                      </button>
                    </div>
                  </div>

                  {/* Síndico / Gestão */}
                  <div className="bg-slate-950/80 p-2.5 rounded-xl border border-white/5">
                    <span className="text-[9px] font-black text-slate-500 uppercase tracking-wider block mb-0.5">
                      Síndico / Responsável
                    </span>
                    <span className="font-bold text-white text-[11px] truncate block" title={intel.sindico}>
                      {intel.sindico}
                    </span>
                  </div>

                  {/* Website Oficial */}
                  <div className="bg-slate-950/80 p-2.5 rounded-xl border border-white/5">
                    <span className="text-[9px] font-black text-slate-500 uppercase tracking-wider block mb-0.5">
                      Website Oficial
                    </span>
                    {intel.website ? (
                      <a
                        href={intel.website}
                        target="_blank"
                        rel="noreferrer"
                        className="font-bold text-yellow-400 hover:underline flex items-center gap-1 text-[11px] truncate"
                        title={intel.website}
                      >
                        <Globe size={11} className="shrink-0" />
                        <span className="truncate">{intel.website.replace("https://", "")}</span>
                        <ExternalLink size={9} className="shrink-0" />
                      </a>
                    ) : (
                      <span className="text-slate-600 font-bold">N/D</span>
                    )}
                  </div>

                  {/* Redes Sociais */}
                  <div className="bg-slate-950/80 p-2.5 rounded-xl border border-white/5">
                    <span className="text-[9px] font-black text-slate-500 uppercase tracking-wider block mb-0.5">
                      Rede Social Oficial
                    </span>
                    {intel.social ? (
                      <a
                        href={intel.social}
                        target="_blank"
                        rel="noreferrer"
                        className="font-bold text-yellow-400 hover:underline flex items-center gap-1 text-[11px] truncate"
                        title={intel.social}
                      >
                        <ExternalLink size={11} className="shrink-0" />
                        <span className="truncate">{intel.social.replace("https://www.", "")}</span>
                      </a>
                    ) : (
                      <span className="text-slate-600 font-bold">N/D</span>
                    )}
                  </div>
                </div>

                {/* Escritório da Administradora / Mesa de Cotações */}
                {intel.administradora_nome && (
                  <div className="bg-gradient-to-r from-blue-950/40 to-slate-900/80 p-3 rounded-xl border border-blue-500/30 space-y-2">
                    <div className="flex items-center justify-between">
                      <span className="text-[10px] font-black uppercase text-blue-400 tracking-wider flex items-center gap-1.5">
                        <Building2 size={12} className="text-blue-400" /> Escritório da Administradora (Mesa de Cotações)
                      </span>
                      <span className="text-[9px] font-bold text-slate-400 bg-blue-500/10 px-2 py-0.5 rounded border border-blue-500/20">
                        Canal Direto de Propostas
                      </span>
                    </div>

                    <div className="grid grid-cols-1 sm:grid-cols-2 gap-2 text-xs">
                      <div className="bg-slate-950/70 p-2 rounded-lg border border-white/5">
                        <span className="text-[9px] text-slate-400 block">Administradora Responsável:</span>
                        <span className="font-bold text-white text-[11px] block">{intel.administradora_nome}</span>
                      </div>
                      <div className="bg-slate-950/70 p-2 rounded-lg border border-white/5">
                        <span className="text-[9px] text-slate-400 block">Telefone Fixo do Escritório:</span>
                        <span className="font-bold text-yellow-400 text-[11px] font-mono block">{intel.administradora_telefone}</span>
                      </div>
                      <div className="bg-slate-950/70 p-2 rounded-lg border border-white/5">
                        <span className="text-[9px] text-slate-400 block">WhatsApp Mesa de Fornecedores:</span>
                        <a 
                          href={`https://wa.me/55${(intel.administradora_whatsapp || '').replace(/\D/g, '')}`}
                          target="_blank"
                          rel="noreferrer"
                          className="font-bold text-emerald-400 text-[11px] font-mono flex items-center gap-1 hover:underline"
                        >
                          <Phone size={10} /> {intel.administradora_whatsapp}
                        </a>
                      </div>
                      <div className="bg-slate-950/70 p-2 rounded-lg border border-white/5">
                        <span className="text-[9px] text-slate-400 block">E-mail Dpto. Obras/Cotações:</span>
                        <a 
                          href={`mailto:${intel.administradora_email}?subject=Proposta%20ProspectOne%20-%20${encodeURIComponent(lead.name)}`}
                          className="font-bold text-sky-400 text-[11px] truncate flex items-center gap-1 hover:underline"
                        >
                          <Mail size={10} /> {intel.administradora_email}
                        </a>
                      </div>
                    </div>
                  </div>
                )}

                {/* Barra de Ações Rápidas de Contato */}
                <div className="grid grid-cols-2 gap-2 pt-1">
                  {whatsappUrl ? (
                    <a
                      href={whatsappUrl}
                      target="_blank"
                      rel="noreferrer"
                      className="bg-emerald-500 hover:bg-emerald-400 text-slate-950 font-black py-2.5 px-3 rounded-xl flex items-center justify-center gap-1.5 transition-all text-xs uppercase tracking-wider shadow-lg shadow-emerald-500/10 hover:scale-[1.02]"
                    >
                      <Phone size={13} className="fill-slate-950" /> WhatsApp Direto
                    </a>
                  ) : (
                    <button disabled className="bg-slate-800 text-slate-500 font-bold py-2.5 px-3 rounded-xl text-xs uppercase opacity-50 cursor-not-allowed">
                      Sem WhatsApp
                    </button>
                  )}

                  {lead.email && lead.email !== "N/D" ? (
                    <a
                      href={`mailto:${lead.email}`}
                      className="bg-slate-800 hover:bg-slate-700 border border-white/10 text-white font-black py-2.5 px-3 rounded-xl flex items-center justify-center gap-1.5 transition-all text-xs uppercase tracking-wider hover:scale-[1.02]"
                    >
                      <Mail size={13} className="text-yellow-400" /> Enviar Proposta
                    </a>
                  ) : (
                    <button disabled className="bg-slate-800 text-slate-500 font-bold py-2.5 px-3 rounded-xl text-xs uppercase opacity-50 cursor-not-allowed">
                      Sem E-mail
                    </button>
                  )}
                </div>

                {/* Botão de Download Direto do Dossiê Executivo SHA-256 */}
                <div className="pt-1.5">
                  <a
                    href={`${BACKEND}/api/lead/${lead.id}/pdf`}
                    target="_blank"
                    rel="noreferrer"
                    className="w-full bg-gradient-to-r from-yellow-500 to-amber-400 hover:from-yellow-400 hover:to-amber-300 text-slate-950 font-black py-2.5 px-3 rounded-xl flex items-center justify-center gap-2 transition-all text-xs uppercase tracking-wider shadow-lg shadow-yellow-500/20 hover:scale-[1.01] active:scale-[0.98]"
                  >
                    <Download size={14} className="stroke-[2.5]" /> Baixar Dossiê Oficial (SHA-256)
                  </a>
                </div>
              </div>

              {/* ── 5. ESCOPO TÉCNICO DE ENGENHARIA & ESTIMATIVA COMERCIAL ── */}
              <div className="bg-slate-900/60 rounded-2xl p-4 border border-white/10 space-y-2">
                <div className="flex items-center justify-between">
                  <h4 className="text-[10px] font-black text-slate-400 uppercase tracking-[0.2em] flex items-center gap-1.5">
                    <Briefcase size={12} className="text-yellow-400" /> Escopo Técnico & Estimativa
                  </h4>
                  <span className="bg-emerald-500/20 text-emerald-400 text-[10px] font-black px-2 py-0.5 rounded border border-emerald-500/30">
                    Ticket: {intel.ticket_estimado}
                  </span>
                </div>

                <p className="text-xs text-slate-300 leading-relaxed font-medium bg-slate-950/70 p-3 rounded-xl border border-white/5">
                  {intel.escopo_tecnico}
                </p>

                {lead.resumo_sinal && !lead.resumo_sinal.includes(intel.escopo_tecnico) && (
                  <p className="text-[11px] text-slate-400 italic bg-slate-950/40 p-2.5 rounded-lg border border-white/5">
                    📝 Informações Adicionais: {lead.resumo_sinal}
                  </p>
                )}
              </div>

            </div>

            {/* ══════════════════════════════════════════════════════════════
                COLUNA 2: CONTROLE COMERCIAL & CRM DO VENDEDOR
            ══════════════════════════════════════════════════════════════ */}
            <div className={`flex-1 flex flex-col gap-4 justify-between md:overflow-y-auto md:max-h-full pr-1 scrollbar-thin ${readOnly ? "pt-10 md:pt-4" : "pt-6 md:pt-0"}`}>
              <div className="space-y-4">
                <div>
                  <h3 className="text-base sm:text-lg font-black text-white uppercase tracking-tight mb-1">
                    Gestão Comercial ProspectOne
                  </h3>
                  <p className="text-xs text-slate-400 font-medium">
                    Atualize a evolução da negociação deste lead comissionado.
                  </p>
                </div>

                {/* Status da Abordagem */}
                <div className="flex flex-col gap-1.5">
                  <label className="text-[10px] font-black text-slate-400 uppercase tracking-widest flex items-center gap-1">
                    <Star size={11} className="text-yellow-400" /> Status da Negociação
                  </label>
                  <select
                    value={status}
                    onChange={(e) => setStatus(e.target.value)}
                    disabled={readOnly}
                    className="w-full bg-slate-950 border border-white/10 rounded-xl p-3 text-sm font-bold text-white focus:outline-none focus:border-yellow-400 appearance-none cursor-pointer disabled:opacity-50 disabled:cursor-not-allowed"
                  >
                    <option value="Aguardando Abordagem">🟡 Aguardando Abordagem</option>
                    <option value="Contato Iniciado">🔵 Contato Iniciado (WhatsApp/Ligação)</option>
                    <option value="Proposta Enviada">📧 Proposta Comercial Enviada</option>
                    <option value="Reunião Agendada">📅 Reunião Agendada com Síndico</option>
                    <option value="Negócio Fechado">✅ Negócio Fechado (ProspectOne)</option>
                    <option value="Sem Interesse">❌ Sem Interesse / Sem Demanda</option>
                  </select>
                </div>

                {/* ── OPENVIKING RAG & MCP COPILOT CARD ── */}
                <div className="bg-gradient-to-br from-indigo-950/40 via-slate-900/80 to-slate-950 border border-indigo-500/30 rounded-2xl p-3.5 space-y-2.5 shadow-md relative overflow-hidden">
                  <div className="flex items-center justify-between gap-2 flex-wrap">
                    <div className="flex items-center gap-2">
                      <div className="w-7 h-7 rounded-lg bg-indigo-500/20 border border-indigo-500/40 flex items-center justify-center text-indigo-400 shrink-0">
                        <Sparkles size={13} />
                      </div>
                      <div>
                        <h4 className="text-[10px] font-black text-indigo-300 uppercase tracking-widest flex items-center gap-1.5">
                          OpenViking RAG Copilot
                          <span className="text-[8px] bg-indigo-500/20 text-indigo-300 border border-indigo-500/30 px-1.5 py-0.5 rounded font-mono">
                            v4.0.0-PRO
                          </span>
                        </h4>
                        <p className="text-[10px] text-slate-400">
                          Cruzamento ABNT NBR 5674, NR-35 e Código Civil
                        </p>
                      </div>
                    </div>
                    <button
                      onClick={handleQueryVikingRAG}
                      disabled={vikingLoading}
                      className="bg-indigo-600 hover:bg-indigo-500 text-white font-bold text-[10px] uppercase tracking-wider px-3 py-1.5 rounded-lg transition-all flex items-center gap-1.5 shadow-sm disabled:opacity-50 cursor-pointer"
                    >
                      {vikingLoading ? (
                        <>
                          <Loader2 size={11} className="animate-spin" />
                          <span>Processando...</span>
                        </>
                      ) : (
                        <>
                          <Sparkles size={11} />
                          <span>Consultar Viking RAG</span>
                        </>
                      )}
                    </button>
                  </div>

                  {vikingResult && (
                    <div className="bg-slate-950/90 rounded-xl p-3 border border-indigo-500/20 space-y-2 text-xs">
                      <div className="flex items-center justify-between text-[10px] text-indigo-300 border-b border-white/5 pb-1.5">
                        <span className="font-mono flex items-center gap-1 text-[9px]">
                          <span className="w-1.5 h-1.5 rounded-full bg-emerald-400" />
                          viking://resources/condos/{intel.key} (L1)
                        </span>
                        <button
                          onClick={handleCopyViking}
                          className="hover:text-yellow-400 flex items-center gap-1 font-bold text-[9px] uppercase tracking-wider transition-colors cursor-pointer"
                        >
                          {vikingCopied ? <Check size={11} className="text-emerald-400" /> : <Copy size={11} />}
                          <span>{vikingCopied ? "Copiado!" : "Copiar Parecer"}</span>
                        </button>
                      </div>

                      <div className="text-slate-300 text-[11px] leading-relaxed max-h-48 overflow-y-auto pr-1 scrollbar-thin whitespace-pre-line font-medium">
                        {vikingResult.answer}
                      </div>

                      {vikingResult.citations && (
                        <div className="pt-1.5 border-t border-white/5 flex flex-wrap gap-1">
                          {vikingResult.citations.map((cit: any, idx: number) => (
                            <span key={idx} className="text-[8px] font-mono bg-slate-900 border border-white/10 text-slate-400 px-1.5 py-0.5 rounded">
                              {cit.uri}
                            </span>
                          ))}
                        </div>
                      )}
                    </div>
                  )}
                </div>

                {/* Bloco de Notas Pessoais */}
                <div className="flex flex-col gap-1.5">
                  <label className="text-[10px] font-black text-slate-400 uppercase tracking-widest flex items-center gap-1.5">
                    <ScrollText size={11} className="text-yellow-400" /> Anotações do Contato & Vistoria
                  </label>
                  <textarea
                    value={notes}
                    onChange={(e) => setNotes(e.target.value)}
                    disabled={readOnly}
                    placeholder={readOnly ? "Sem notas." : "Ex: Síndico solicitou proposta com 2 marcas de tinta; próxima assembleia dia 15..."}
                    rows={3}
                    className="w-full bg-slate-950 border border-white/10 focus:border-yellow-400 rounded-xl p-3 text-xs text-white outline-none placeholder-slate-600 transition-colors resize-none font-medium leading-relaxed disabled:opacity-60 disabled:cursor-not-allowed"
                  />
                </div>

                {/* Bate-Papo Interno do Lead */}
                <div className="bg-slate-900/60 border border-white/10 rounded-2xl overflow-hidden min-h-[240px] lg:min-h-[290px]">
                  <ChatPanel
                    leadId={leadId}
                    currentUser={currentUser || { id: 0, name: "", role: "" }}
                    isReadOnly={false}
                  />
                </div>

                {/* Agendamento de Retorno */}
                <div className="flex flex-col gap-1.5">
                  <label className="text-[10px] font-black text-slate-400 uppercase tracking-widest flex items-center gap-1.5">
                    <Clock size={11} className="text-yellow-400" /> Agendar Próximo Retorno
                  </label>
                  <input
                    type="datetime-local"
                    value={returnDate}
                    onChange={(e) => setReturnDate(e.target.value)}
                    disabled={readOnly}
                    className="w-full bg-slate-950 border border-white/10 focus:border-yellow-400 rounded-xl p-3 text-xs font-bold text-white outline-none transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
                  />
                </div>
              </div>

              {/* Botão Salvar Registro no CRM */}
              <button
                onClick={handleSave}
                disabled={saving}
                className="w-full bg-yellow-400 hover:bg-yellow-300 disabled:bg-slate-800 disabled:text-slate-600 text-slate-900 font-black py-3.5 rounded-xl flex items-center justify-center gap-2 transition-all transform active:scale-[0.98] shadow-lg shadow-yellow-400/10 mt-3"
              >
                {saving ? (
                  <>
                    <Loader2 className="animate-spin" size={16} />
                    <span className="uppercase tracking-widest text-xs">Salvando no CRM...</span>
                  </>
                ) : (
                  <>
                    <Save size={16} />
                    <span className="uppercase tracking-widest text-xs">Salvar Registro no CRM</span>
                  </>
                )}
              </button>
            </div>
          </motion.div>
        </div>
      )}

      {openOpportunityA4 && (
        <OpportunityA4Modal
          lead={lead}
          isOpen={openOpportunityA4}
          onClose={() => setOpenOpportunityA4(false)}
        />
      )}
    </AnimatePresence>
  );

  if (!mounted) return null;

  return createPortal(modalContent, document.body);
}
