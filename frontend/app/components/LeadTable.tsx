"use client";
import { api, resolveLeadImageUrl } from '@/lib/api';

import { useState, useEffect } from "react";
import { motion } from "framer-motion";
import {
  MapPin,
  ChevronRight,
  ChevronLeft,
  Mail,
  Globe,
  Phone,
  Star,
  Trash2,
  Building2,
  Building,
  ScrollText,
  Briefcase,
  Lock,
  User,
  FileText
} from "lucide-react";
import LeadDetailModal from "./LeadDetailModal";
import OpportunityA4Modal from "./OpportunityA4Modal";

interface Lead {
  id?: string;
  name: string;
  address: string;
  score: number;
  category?: string;
  responsavel_nome?: string;
  responsavel_contato?: string;
  phone?: string;
  source?: string;
  email?: string;
  social_url?: string;
  website?: string;
  vision_image_url?: string;
  is_favorite?: boolean | number;
  interaction_notes?: string;
  return_date?: string;
  contact_status?: string;
  intencao_ativa?: boolean | number;
  resumo_sinal?: string;
  link_fonte?: string;
  score_urgencia?: number;
  categoria_demanda?: string;
  pilar?: string;
  crm_notes?: string;
  crm_response?: string;
  reserved_by_user_id?: number;
  reserved_by_name?: string;
  reserved_by_email?: string;
  has_chat_messages?: number;
}

const STATUS_DOT: Record<string, string> = {
  'Negócio Fechado':   'bg-[#FF4F00] shadow-[0_0_8px_rgba(250,204,21,0.6)]',
  'Reunião Agendada':  'bg-yellow-300 animate-pulse',
  'Proposta Enviada':  'bg-slate-300',
  'Contato Iniciado':  'bg-blue-400',
  'Sem Interesse':     'bg-rose-500',
};

const ITEMS_PER_PAGE = 100;

export default function LeadTable({ leads, onSave, onDelete, readOnly = false }: { leads: Lead[]; onSave?: () => void; onDelete?: (id: string) => void; readOnly?: boolean }) {
  const [inspectingLead, setInspectingLead] = useState<Lead | null>(null);
  const [opportunityLead, setOpportunityLead] = useState<Lead | null>(null);
  const [favorites, setFavorites] = useState<Record<string, boolean>>({});
  const [currentPage, setCurrentPage] = useState(1);

  const isPublicTender = (lead: Lead) => {
    return lead.pilar === 'A' || lead.category === 'orgao_publico' || !!lead.categoria_demanda || !!(lead.id && lead.id.startsWith('pncp_'));
  };

  const handleOpenLead = (lead: Lead) => {
    if (isPublicTender(lead)) {
      setOpportunityLead(lead);
    } else {
      setInspectingLead(lead);
    }
  };

  useEffect(() => {
    if (leads) {
      setFavorites(
        leads.reduce((acc, curr) => ({
          ...acc,
          [curr.name]: curr.is_favorite === 1 || curr.is_favorite === true
        }), {})
      );
    }
  }, [leads]);

  const totalPages = Math.ceil(leads.length / ITEMS_PER_PAGE);
  const paginatedLeads = leads.slice((currentPage - 1) * ITEMS_PER_PAGE, currentPage * ITEMS_PER_PAGE);

  const handleToggleFavorite = async (e: React.MouseEvent, lead: Lead) => {
    e.stopPropagation();
    if (readOnly) return;

    // Se o lead já estiver reservado por outro usuário, bloquear ação
    if (lead.reserved_by_user_id) {
      alert(`⚠️ Bloqueio de Concorrência:\n\nEste lead já está sendo trabalhado pelo vendedor: ${lead.reserved_by_name} (${lead.reserved_by_email}).\n\nOutro vendedor não pode favoritar este mesmo lead.`);
      return;
    }

    const isCurrentlyFavorite = favorites[lead.name] || false;
    const nextFavorite = !isCurrentlyFavorite;
    setFavorites(prev => ({ ...prev, [lead.name]: nextFavorite }));
    try {
      const leadId = lead.id || lead.name.toLowerCase().replace(/\s+/g, "_").replace(/\//g, "-");
      const res = await api.favorite(leadId, nextFavorite);
      if (!res.ok) {
        setFavorites(prev => ({ ...prev, [lead.name]: isCurrentlyFavorite }));
        try {
          const errData = await res.json();
          if (errData?.detail) {
            alert(`⚠️ Falha ao favoritar:\n\n${errData.detail}`);
          }
        } catch {}
      }
    } catch {
      setFavorites(prev => ({ ...prev, [lead.name]: isCurrentlyFavorite }));
    }
  };

  if (leads.length === 0) {
    return (
      <div className="flex flex-col items-center justify-center py-20 gap-4 text-center">
        <div className="w-16 h-16 rounded-2xl bg-[#F8F4F0] border border-[#E4DFD5] flex items-center justify-center">
          <Star size={28} className="text-slate-600" />
        </div>
        <p className="text-[#605D52] font-bold uppercase tracking-widest text-xs">Nenhum lead no radar ainda</p>
        <p className="text-slate-600 text-xs max-w-xs">Configure os 3 parâmetros acima e clique em <strong className="text-[#FF4F00]">Iniciar Sniper 4 Fases</strong> para começar a capturar leads.</p>
      </div>
    );
  }

  return (
    <>
      {/* Mobile Card View */}
      <div className="grid grid-cols-1 md:hidden gap-3">
        {paginatedLeads.map((lead, i) => {
          const isFav = favorites[lead.name] || false;
          const dotClass = STATUS_DOT[lead.contact_status || ''] || 'bg-slate-600';
          return (
            <motion.div
              key={i}
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: i * 0.04 }}
              className="bg-[#FFFFFF] backdrop-blur-xl border border-[#E4DFD5] hover:border-[#FF4F00]/25 rounded-2xl p-4 flex flex-col gap-3 relative overflow-hidden cursor-pointer"
              onClick={() => setInspectingLead(lead)}
            >
              <div className="flex justify-between items-start gap-3">
                <div className="flex gap-3 flex-1">
                  <div className="w-12 h-12 rounded-xl overflow-hidden bg-[#F8F4F0] border border-slate-700 shrink-0">
                    <img 
                      src={resolveLeadImageUrl(lead.vision_image_url)} 
                      className="w-full h-full object-cover" 
                      alt="" 
                      onError={(e) => {
                        (e.target as HTMLImageElement).src = "https://images.unsplash.com/photo-1545324418-cc1a3fa10c00?w=600&auto=format&fit=crop&q=80";
                      }}
                    />
                  </div>
                  <div className="flex-1 min-w-0">
                    <div className="flex items-center gap-1.5 flex-wrap mb-1">
                      <span className="text-[#FF4F00] font-black text-[9px] uppercase tracking-widest">{lead.source || 'SNIPER TURBO'}</span>
                      
                      {/* Destaque para leads cadastrados manualmente */}
                      {(lead.source || "").includes("Manual") && (
                        <span className="bg-purple-500/15 border border-purple-400/30 text-purple-300 text-[8px] font-black uppercase tracking-widest px-1.5 py-0.5 rounded-full flex items-center gap-1 animate-pulse">
                          <User size={8} /> Lead Personalizado
                        </span>
                      )}
                      
                      {/* Badge de Categoria */}
                      <span className="bg-blue-500/10 border border-blue-500/20 text-blue-400 text-[8px] font-black uppercase tracking-widest px-1.5 py-0.5 rounded-full flex items-center gap-1">
                        <Building2 size={8} /> {
                          lead.category === 'hospital' ? 'Hospital' :
                          lead.category === 'hotel' ? 'Hotel' :
                          lead.category === 'orgao_publico' ? 'Órgão Público' :
                          lead.category === 'escola' ? 'Escola / Univ.' :
                          lead.category === 'grande_porte' ? 'Grande Porte' :
                          lead.category === 'pintura_predial' ? 'Pintura Predial' : (lead.category || 'Obra Predial')
                        }
                      </span>

                      {/* Modalidade / Pilar */}
                      {lead.pilar === 'A' ? (
                        <span className="bg-amber-500/15 border border-amber-400/30 text-amber-300 text-[8px] font-black uppercase tracking-widest px-1.5 py-0.5 rounded-full flex items-center gap-1">
                          🏛️ Licitação Pública
                        </span>
                      ) : lead.pilar === 'B' ? (
                        <span className="bg-emerald-500/15 border border-emerald-400/30 text-emerald-300 text-[8px] font-black uppercase tracking-widest px-1.5 py-0.5 rounded-full flex items-center gap-1">
                          🏢 Obra Privada
                        </span>
                      ) : null}

                      {lead.intencao_ativa ? (
                        <span className="bg-rose-500/15 border border-rose-500/30 text-rose-400 text-[8px] font-black uppercase tracking-widest px-1.5 py-0.5 rounded-full animate-pulse shadow-[0_0_8px_rgba(244,63,94,0.3)] shrink-0">
                          🔥 OPORTUNIDADE ATIVA
                        </span>
                      ) : null}

                      {lead.reserved_by_user_id ? (
                        <span className="bg-purple-500/10 border border-purple-500/25 text-purple-400 text-[8px] font-black uppercase tracking-widest px-2 py-0.5 rounded-full flex items-center gap-1 shrink-0">
                          <Lock size={8} /> Reservado por {lead.reserved_by_name}
                        </span>
                      ) : isFav ? (
                        <span className="bg-[#FF4F00]/15 border border-[#FF4F00]/30 text-[#FF4F00] text-[8px] font-black uppercase tracking-widest px-2 py-0.5 rounded-full flex items-center gap-1 shrink-0 animate-pulse shadow-[0_0_8px_rgba(250,204,21,0.2)]">
                          <Lock size={8} /> Reservado por Você
                        </span>
                      ) : null}
                    </div>
                    <h4 className="text-[#201515] font-black text-sm leading-tight uppercase tracking-tight truncate">{lead.name}</h4>
                    <p className="text-[#605D52] text-[10px] mt-0.5 flex items-center gap-1 truncate">
                      <MapPin size={9} className="text-[#FF4F00]/70 shrink-0" /> {lead.address}
                    </p>
                  </div>
                </div>
                <button
                  onClick={(e) => handleToggleFavorite(e, lead)}
                  className={`p-2.5 rounded-xl transition-all border shrink-0 ${
                    lead.reserved_by_user_id
                      ? 'bg-[#F8F4F0] border-purple-500/30 text-purple-400'
                      : isFav
                      ? 'bg-[#FF4F00]/15 border-[#FF4F00]/30 text-[#FF4F00] shadow-md shadow-yellow-400/5'
                      : 'bg-[#F8F4F0] border-[#E4DFD5] text-[#605D52] hover:text-[#201515]'
                  }`}
                  title={lead.reserved_by_user_id ? `Reservado por ${lead.reserved_by_name}` : isFav ? "Você reservou este lead (Clique para remover)" : "Favoritar lead"}
                >
                  {lead.reserved_by_user_id ? (
                    <Lock size={16} />
                  ) : isFav ? (
                    <div className="relative">
                      <Star size={16} className="fill-yellow-400 text-[#FF4F00]" />
                      <div className="absolute -bottom-1.5 -right-1.5 bg-[#FFFEFB] rounded-full p-[1px] border border-[#FF4F00]/50">
                        <Lock size={8} className="text-[#FF4F00]" />
                      </div>
                    </div>
                  ) : (
                    <Star size={16} />
                  )}
                </button>
              </div>

              <div className="flex items-center justify-between bg-[#F8F4F0] p-2 rounded-xl border border-[#E4DFD5]">
                <div className="flex items-center gap-2">
                  <div className={`w-2 h-2 rounded-full ${dotClass}`} />
                  <span className="text-[10px] font-bold text-[#605D52] uppercase tracking-widest">
                    {lead.contact_status || 'Aguardando Abordagem'}
                  </span>
                </div>
                {lead.has_chat_messages && lead.has_chat_messages > 0 ? (
                  <span className="text-[10px] bg-[#FF4F00]/10 text-[#FF4F00] px-1.5 py-0.5 rounded-full font-bold" title="Tem mensagem no chat">
                    💬 {lead.has_chat_messages}
                  </span>
                ) : null}
              </div>

              <button
                onClick={(e) => { e.stopPropagation(); handleOpenLead(lead); }}
                className="w-full bg-[#FF4F00] hover:bg-[#E04400] text-slate-900 font-black py-2.5 rounded-xl text-xs uppercase tracking-wider flex items-center justify-center gap-2 transition-all active:scale-95"
              >
                {isPublicTender(lead) ? "Dossiê da Oportunidade" : "Ver Detalhes & CRM"}
              </button>
            </motion.div>
          );
        })}
      </div>

      {/* Desktop Table View */}
      <div className="hidden md:block overflow-x-auto">
        <table className="w-full text-left border-separate border-spacing-y-2">
          <thead>
            <tr className="text-[#605D52] text-[10px] uppercase font-black tracking-[0.2em]">
              <th className="px-5 py-4">⭐</th>
              <th className="px-5 py-4">Condomínio / Endereço</th>
              <th className="px-5 py-4">Status Comercial</th>
              <th className="px-5 py-4">Contatos</th>
              <th className="px-5 py-4 text-right">Ação</th>
            </tr>
          </thead>
          <tbody>
            {paginatedLeads.map((lead, i) => {
              const isFav = favorites[lead.name] || false;
              const hasNotes = !!lead.interaction_notes;
              const hasChat = !!(lead.has_chat_messages && lead.has_chat_messages > 0);
              const phoneRaw = lead.phone || lead.responsavel_contato || "";
              const dotClass = STATUS_DOT[lead.contact_status || ''] || 'bg-slate-600';

              return (
                <motion.tr
                  key={i}
                  initial={{ opacity: 0, x: -20 }}
                  animate={{ opacity: 1, x: 0 }}
                  transition={{ delay: i * 0.03 }}
                  className="group bg-[#FFFEFB]/20 hover:bg-[#FFFFFF] border border-[#E4DFD5] hover:border-[#FF4F00]/30 rounded-2xl transition-all cursor-pointer"
                  onClick={() => handleOpenLead(lead)}
                >
                  {/* Favoritar */}
                  <td className="px-5 py-4 first:rounded-l-2xl w-16">
                    <button
                      onClick={(e) => handleToggleFavorite(e, lead)}
                      className={`p-2.5 rounded-xl transition-all border hover:scale-105 active:scale-95 ${
                        lead.reserved_by_user_id
                          ? 'bg-[#F8F4F0] border-purple-500/30 text-purple-400 shadow-md shadow-purple-500/5'
                          : isFav
                          ? 'bg-[#FF4F00]/15 border-[#FF4F00]/30 text-[#FF4F00] shadow-md shadow-yellow-400/10'
                          : 'bg-[#F8F4F0] border-[#E4DFD5] text-[#605D52] hover:text-[#201515]'
                      }`}
                      title={
                        lead.reserved_by_user_id
                          ? `Reservado por ${lead.reserved_by_name}`
                          : isFav
                          ? "Você reservou este lead (Clique para remover)"
                          : "Marcar como Lead Quente"
                      }
                    >
                      {lead.reserved_by_user_id ? (
                        <Lock size={15} />
                      ) : isFav ? (
                        <div className="relative">
                          <Star size={15} className="fill-yellow-400 text-[#FF4F00]" />
                          <div className="absolute -bottom-1.5 -right-1.5 bg-[#FFFEFB] rounded-full p-[1px] border border-[#FF4F00]/50">
                            <Lock size={7} className="text-[#FF4F00]" />
                          </div>
                        </div>
                      ) : (
                        <Star size={15} />
                      )}
                    </button>
                  </td>

                  {/* Nome e Endereço */}
                  <td className="px-5 py-4">
                    <div className="flex items-center gap-3">
                      <div className="w-12 h-12 rounded-xl overflow-hidden bg-[#F8F4F0] border border-slate-700 group-hover:border-[#FF4F00]/40 transition-colors shrink-0">
                        <img 
                          src={resolveLeadImageUrl(lead.vision_image_url)} 
                          className="w-full h-full object-cover" 
                          alt="" 
                          onError={(e) => {
                            (e.target as HTMLImageElement).src = "https://images.unsplash.com/photo-1545324418-cc1a3fa10c00?w=600&auto=format&fit=crop&q=80";
                          }}
                        />
                      </div>
                      <div>
                        <div className="flex items-center gap-2 flex-wrap">
                          <h5 className="text-[#201515] font-black group-hover:text-[#FF4F00] transition-colors uppercase tracking-tight text-sm">{lead.name}</h5>
                          
                          {/* Badge de Categoria */}
                          <span className="bg-blue-500/10 border border-blue-500/20 text-blue-400 text-[8px] font-black uppercase tracking-widest px-2 py-0.5 rounded-full flex items-center gap-1 whitespace-nowrap">
                            <Building2 size={8} /> {
                              lead.category === 'hospital' ? 'Hospital' :
                              lead.category === 'hotel' ? 'Hotel' :
                              lead.category === 'orgao_publico' ? 'Órgão Público' :
                              lead.category === 'escola' ? 'Escola / Univ.' :
                              lead.category === 'grande_porte' ? 'Grande Porte' :
                              lead.category === 'pintura_predial' ? 'Pintura Predial' : (lead.category || 'Obra Predial')
                            }
                          </span>

                          {/* Modalidade / Pilar */}
                          {lead.pilar === 'A' ? (
                            <span className="bg-amber-500/15 border border-amber-400/30 text-amber-300 text-[8px] font-black uppercase tracking-widest px-2 py-0.5 rounded-full flex items-center gap-1 whitespace-nowrap">
                              🏛️ Licitação Pública
                            </span>
                          ) : lead.pilar === 'B' ? (
                            <span className="bg-emerald-500/15 border border-emerald-400/30 text-emerald-300 text-[8px] font-black uppercase tracking-widest px-2 py-0.5 rounded-full flex items-center gap-1 whitespace-nowrap">
                              🏢 Obra Privada
                            </span>
                          ) : null}

                          {/* Lead Personalizado */}
                          {(lead.source || "").includes("Manual") && (
                            <span className="bg-purple-500/15 border border-purple-400/30 text-purple-300 text-[8px] font-black uppercase tracking-widest px-2 py-0.5 rounded-full flex items-center gap-1 whitespace-nowrap animate-pulse">
                              <User size={8} /> Lead Personalizado
                            </span>
                          )}


                          {lead.intencao_ativa ? (
                            <span className="bg-rose-500/15 border border-rose-500/30 text-rose-400 text-[8px] font-black uppercase tracking-widest px-2 py-0.5 rounded-full animate-pulse shadow-[0_0_8px_rgba(244,63,94,0.3)] whitespace-nowrap">
                              🔥 OPORTUNIDADE ATIVA
                            </span>
                          ) : null}

                          {lead.reserved_by_user_id ? (
                            <span className="bg-purple-500/10 border border-purple-500/25 text-purple-400 text-[8px] font-black uppercase tracking-widest px-2 py-0.5 rounded-full flex items-center gap-1 whitespace-nowrap">
                              <Lock size={8} /> Reservado por {lead.reserved_by_name}
                            </span>
                          ) : isFav ? (
                            <span className="bg-[#FF4F00]/10 border border-[#FF4F00]/25 text-[#FF4F00] text-[8px] font-black uppercase tracking-widest px-2 py-0.5 rounded-full flex items-center gap-1 whitespace-nowrap animate-pulse shadow-[0_0_6px_rgba(250,204,21,0.15)]">
                              <Lock size={8} /> Reservado por Você
                            </span>
                          ) : null}
                        </div>
                        <p className="text-[#605D52] text-xs flex items-center gap-1 mt-0.5 font-medium max-w-xs truncate">
                          <MapPin size={10} className="text-[#FF4F00]/60 shrink-0" /> {lead.address}
                        </p>
                      </div>
                    </div>
                  </td>

                  {/* Status Comercial */}
                  <td className="px-5 py-4">
                    <div className="flex flex-col gap-1">
                      <div className="flex items-center gap-2">
                        <div className={`w-2 h-2 rounded-full ${dotClass}`} />
                        <span className="text-xs font-bold text-[#201515] uppercase tracking-tight">
                          {lead.contact_status || 'Aguardando Abordagem'}
                        </span>
                        {hasChat && (
                          <span className="text-[10px] bg-[#FF4F00]/10 text-[#FF4F00] px-1.5 py-0.5 rounded-full font-bold" title="Tem mensagem no chat">
                            💬
                          </span>
                        )}
                      </div>
                      {hasNotes && (
                        <p className="text-[10px] text-[#605D52] italic font-medium max-w-[200px] truncate">
                          "{lead.interaction_notes}"
                        </p>
                      )}
                    </div>
                  </td>

                  {/* Contatos Rápidos */}
                  <td className="px-5 py-4">
                    <div className="flex flex-col gap-1 min-w-[140px]">
                      {phoneRaw && phoneRaw !== 'N/D' ? (
                        <span className="text-xs font-bold text-[#FF4F00] flex items-center gap-1">
                          <Phone size={11} className="shrink-0" /> {phoneRaw}
                        </span>
                      ) : (
                        <span className="text-xs text-slate-600">Sem telefone</span>
                      )}
                      {lead.email && lead.email !== 'N/D' && (
                        <span className="text-xs text-[#605D52] truncate max-w-[200px]" title={lead.email}>
                          <Mail size={11} className="inline mr-1 shrink-0" /> {lead.email}
                        </span>
                      )}
                    </div>
                  </td>

                  {/* Ver Detalhes & Lastro Obscura */}
                  <td className="px-5 py-4 last:rounded-r-2xl text-right">
                    <div className="flex items-center justify-end gap-2">
                      {lead.link_fonte && (
                        <a
                          href={lead.link_fonte}
                          target="_blank"
                          rel="noopener noreferrer"
                          onClick={(e) => e.stopPropagation()}
                          className="px-3 py-2 bg-blue-600/20 hover:bg-blue-600/40 text-blue-300 border border-blue-400/30 text-[10px] font-bold rounded-xl transition-all flex items-center gap-1.5"
                          title="Abrir página oficial que o Obscura navegou e auditou"
                        >
                          <Globe size={11} className="text-cyan-400" />
                          Ver Fonte Oficial
                        </a>
                      )}
                      {/* BOTÃO ARQUIVO DE OPORTUNIDADE (A4 & DOWNLOAD) */}
                      <button
                        onClick={(e) => { e.stopPropagation(); setOpportunityLead(lead); }}
                        className="px-3.5 py-2 bg-gradient-to-r from-amber-500/25 to-yellow-500/20 hover:from-amber-500/40 hover:to-yellow-500/35 text-amber-300 border border-amber-400/40 text-[10px] font-black uppercase tracking-wider rounded-xl transition-all flex items-center gap-1.5 hover:scale-105 active:scale-95 shadow-md shadow-amber-500/10"
                        title="Abrir Arquivo de Oportunidades em formato Folha A4 com download oficial em PDF"
                      >
                        <FileText size={12} className="text-[#FF4F00]" />
                        Arquivo de Oportunidade
                      </button>
                      <button
                        onClick={(e) => { e.stopPropagation(); handleOpenLead(lead); }}
                        className="px-4 py-2 bg-[#FF4F00] hover:bg-[#E04400] text-slate-900 text-[10px] font-black uppercase tracking-widest rounded-xl transition-all hover:scale-105 active:scale-95"
                      >
                        {isPublicTender(lead) ? "Dossiê A4" : "Ver Detalhes"}
                      </button>
                      {onDelete && (
                        <button
                          onClick={(e) => { e.stopPropagation(); if (confirm('Remover este lead?')) onDelete(lead.id || ''); }}
                          className="p-2 bg-[#F8F4F0] hover:bg-red-500/20 text-[#605D52] hover:text-red-400 rounded-xl transition-all border border-[#E4DFD5]"
                          title="Deletar lead"
                        >
                          <Trash2 size={14} />
                        </button>
                      )}
                      <button className="p-2 bg-[#F8F4F0] hover:bg-slate-700 text-[#605D52] hover:text-[#201515] rounded-xl transition-all border border-[#E4DFD5]">
                        <ChevronRight size={14} />
                      </button>
                    </div>
                  </td>
                </motion.tr>
              );
            })}
          </tbody>
        </table>
      </div>

      {/* PAGINAÇÃO */}
      {totalPages > 1 && (
        <div className="flex items-center justify-between px-4 py-3 border-t border-[#E4DFD5]">
          <span className="text-xs text-[#605D52]">
            Página {currentPage} de {totalPages} · {leads.length} leads
          </span>
          <div className="flex gap-1">
            <button
              onClick={() => setCurrentPage(p => Math.max(1, p - 1))}
              disabled={currentPage === 1}
              className="px-4 py-3 min-h-[40px] rounded-lg bg-[#F8F4F0] border border-[#E4DFD5] text-xs font-bold text-[#605D52] hover:text-[#201515] disabled:opacity-30 transition-colors flex items-center gap-1"
            >
              <ChevronLeft size={12} /> Anterior
            </button>
            {Array.from({ length: Math.min(totalPages, 5) }, (_, i) => {
              const page = currentPage <= 3 ? i + 1 : Math.max(1, currentPage - 2) + i;
              if (page > totalPages) return null;
              return (
                <button
                  key={page}
                  onClick={() => setCurrentPage(page)}
                  className={`w-8 h-8 rounded-lg text-xs font-bold transition-colors ${
                    page === currentPage
                      ? 'bg-blue-500 text-white'
                      : 'bg-[#F8F4F0] border border-[#E4DFD5] text-[#605D52] hover:text-[#201515]'
                  }`}
                >
                  {page}
                </button>
              );
            })}
            <button
              onClick={() => setCurrentPage(p => Math.min(totalPages, p + 1))}
              disabled={currentPage === totalPages}
              className="px-4 py-3 min-h-[40px] rounded-lg bg-[#F8F4F0] border border-[#E4DFD5] text-xs font-bold text-[#605D52] hover:text-[#201515] disabled:opacity-30 transition-colors flex items-center gap-1"
            >
              Próximo <ChevronRight size={12} />
            </button>
          </div>
        </div>
      )}

      {inspectingLead && (
        <LeadDetailModal
          lead={inspectingLead}
          isOpen={!!inspectingLead}
          onClose={() => setInspectingLead(null)}
          onSave={() => {
            setInspectingLead(null);
            if (onSave) onSave();
          }}
          readOnly={readOnly || !!inspectingLead.reserved_by_user_id}
        />
      )}

      {opportunityLead && (
        <OpportunityA4Modal
          lead={opportunityLead}
          isOpen={!!opportunityLead}
          onClose={() => setOpportunityLead(null)}
        />
      )}
    </>
  );
}
