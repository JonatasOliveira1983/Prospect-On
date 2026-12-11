"use client";

import React, { useEffect, useState } from "react";
import Link from "next/link";
import {
  AlertTriangle,
  ArrowUpRight,
  Award,
  Building2,
  CheckCircle2,
  ExternalLink,
  FileCheck2,
  KeyRound,
  RefreshCw,
  Save,
  Settings2,
  ShieldCheck,
  Sparkles,
  X,
  XCircle,
} from "lucide-react";
import { api } from "../../../lib/api";

const ADMIN_EMAIL = "jonatasprojetos2013@gmail.com";

interface SicafLevelItem {
  key: string;
  label: string;
  status: string;
  validity: string;
  doc_title: string;
}

interface SicafLevel {
  level: string;
  title: string;
  description: string;
  status: string;
  items: SicafLevelItem[];
  tip: string;
}

interface PartnerConfig {
  partner_name: string;
  partner_code: string;
  ecpf_url: string;
  ecnpj_url: string;
  cloud_cert_url: string;
  assessoria_url: string;
  assessoria_price: string;
  assessoria_label: string;
  updated_at?: string;
}

export default function SicafCertificadoPage() {
  const [loading, setLoading] = useState(true);
  const [data, setData] = useState<any>(null);
  const [error, setError] = useState("");
  const [isAdmin, setIsAdmin] = useState(false);

  // Modal de configuração CertisignClub (somente Admin)
  const [showConfigModal, setShowConfigModal] = useState(false);
  const [savingConfig, setSavingConfig] = useState(false);
  const [configSavedMsg, setConfigSavedMsg] = useState("");
  const [cfgForm, setCfgForm] = useState<PartnerConfig>({
    partner_name: "CertisignClub (Certisign)",
    partner_code: "",
    ecpf_url: "",
    ecnpj_url: "",
    cloud_cert_url: "",
    assessoria_url: "",
    assessoria_price: "R$ 497,00",
    assessoria_label: "Assessoria SICAF Completa (6 Níveis)",
  });

  useEffect(() => {
    try {
      const raw = localStorage.getItem("currentUser");
      if (raw) {
        const u = JSON.parse(raw);
        setIsAdmin(String(u?.email || "").trim().toLowerCase() === ADMIN_EMAIL);
      }
    } catch {
      // ignore
    }
    loadDiagnostic();
  }, []);

  const loadDiagnostic = async () => {
    setLoading(true);
    setError("");
    try {
      const res = await api.getSicafDiagnostic();
      if (!res.ok) throw new Error(`Erro HTTP ${res.status}`);
      const json = await res.json();
      setData(json);
      if (json?.partner_config) {
        setCfgForm((prev) => ({ ...prev, ...json.partner_config }));
      }
    } catch (e: any) {
      setError(e?.message || "Não foi possível carregar o Diagnóstico SICAF.");
    } finally {
      setLoading(false);
    }
  };

  const handleSavePartnerConfig = async (e: React.FormEvent) => {
    e.preventDefault();
    setSavingConfig(true);
    setConfigSavedMsg("");
    try {
      const res = await api.updateSicafPartnerConfig(cfgForm);
      const json = await res.json();
      if (!res.ok) throw new Error(json?.detail || "Falha ao salvar configuração.");
      setData((prev: any) => (prev ? { ...prev, partner_config: json.config } : prev));
      setConfigSavedMsg("Links do CertisignClub e Assessoria salvos com sucesso!");
      setTimeout(() => {
        setShowConfigModal(false);
        setConfigSavedMsg("");
      }, 900);
    } catch (err: any) {
      setConfigSavedMsg(err?.message || "Erro ao salvar.");
    } finally {
      setSavingConfig(false);
    }
  };

  const statusBadge = (status: string) => {
    const s = String(status || "").toUpperCase();
    if (s === "OK" || s === "ATIVO_NO_SICAF") {
      return (
        <span className="inline-flex items-center gap-1 px-2.5 py-0.5 rounded-full text-[11px] font-semibold bg-emerald-500/15 text-emerald-600 dark:text-emerald-400 border border-emerald-500/30">
          <CheckCircle2 size={12} /> OK
        </span>
      );
    }
    if (s === "VENCIDO" || s === "INATIVO_NO_SICAF") {
      return (
        <span className="inline-flex items-center gap-1 px-2.5 py-0.5 rounded-full text-[11px] font-semibold bg-red-500/15 text-red-600 dark:text-red-400 border border-red-500/30">
          <XCircle size={12} /> VENCIDO
        </span>
      );
    }
    if (s === "PARCIAL") {
      return (
        <span className="inline-flex items-center gap-1 px-2.5 py-0.5 rounded-full text-[11px] font-semibold bg-amber-500/15 text-amber-600 dark:text-amber-300 border border-amber-500/30">
          <AlertTriangle size={12} /> PARCIAL
        </span>
      );
    }
    return (
      <span className="inline-flex items-center gap-1 px-2.5 py-0.5 rounded-full text-[11px] font-semibold bg-slate-500/15 text-ink-secondary border border-hairline">
        PENDENTE
      </span>
    );
  };

  const partner: PartnerConfig = data?.partner_config || cfgForm;
  const sicafOfficial = data?.sicaf_official;
  const levels: SicafLevel[] = data?.levels || [];
  const sicafPortalUrl = data?.portal_urls?.sicaf_web || "https://www3.comprasnet.gov.br/sicaf-web/";

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 py-6 space-y-6">
      {/* CABEÇALHO EXECUTIVO DA MARCA */}
      <section className="relative overflow-hidden rounded-2xl border border-hairline bg-[#0B101B] text-white p-6 sm:p-7 shadow-xl">
        <div className="pointer-events-none absolute inset-0 bg-gradient-to-br from-[#E04400]/20 via-amber-500/10 to-transparent" />
        <div className="relative z-10 flex flex-col lg:flex-row lg:items-center justify-between gap-5">
          <div className="flex items-start sm:items-center gap-4">
            <img
              src="/tools/logo-sicaf-certificado.webp"
              alt="Central SICAF & Certificado · Laura"
              width={64}
              height={64}
              className="w-16 h-16 rounded-2xl border border-white/15 shadow-lg object-cover shrink-0"
            />
            <div className="space-y-1">
              <div className="flex flex-wrap items-center gap-2">
                <span className="px-2.5 py-0.5 rounded-full bg-[#E04400]/20 border border-[#E04400]/40 text-[11px] font-semibold uppercase tracking-wider text-amber-300">
                  Habilitação Federal &amp; ICP-Brasil
                </span>
                {data?.company?.nome && (
                  <span className="px-2.5 py-0.5 rounded-full bg-white/10 border border-white/15 text-[11px] font-medium text-slate-200">
                    Empresa ativa: {data.company.nome}
                  </span>
                )}
              </div>
              <h1 className="text-2xl sm:text-3xl font-bold tracking-tight text-white">
                Central SICAF &amp; Certificado · Laura
              </h1>
              <p className="text-sm text-slate-300 max-w-2xl leading-relaxed">
                Consulta real na API oficial do Compras.gov.br, auditoria automática dos 6 Níveis do SICAF pelo Cofre da Laura e emissão rápida de Certificado Digital ICP-Brasil via parceiro {partner.partner_name}.
              </p>
            </div>
          </div>

          <div className="flex flex-wrap items-center gap-2.5 shrink-0">
            <button
              type="button"
              onClick={loadDiagnostic}
              disabled={loading}
              className="h-10 px-4 rounded-xl bg-white/10 hover:bg-white/15 border border-white/15 text-white text-xs font-semibold inline-flex items-center gap-2 transition-colors cursor-pointer disabled:opacity-60"
            >
              <RefreshCw size={14} className={loading ? "animate-spin" : ""} />
              <span>Consultar SICAF agora</span>
            </button>
            <a
              href={sicafPortalUrl}
              target="_blank"
              rel="noopener noreferrer"
              className="h-10 px-4 rounded-xl bg-[#E04400] hover:bg-[#c83b00] text-white text-xs font-semibold inline-flex items-center gap-2 shadow-lg shadow-[#E04400]/25 transition-colors"
            >
              <span>Abrir SICAF Digital (Gov.br)</span>
              <ExternalLink size={13} />
            </a>
            {isAdmin && (
              <button
                type="button"
                onClick={() => setShowConfigModal(true)}
                className="h-10 px-3.5 rounded-xl bg-amber-500/20 hover:bg-amber-500/30 border border-amber-400/40 text-amber-200 text-xs font-semibold inline-flex items-center gap-1.5 transition-colors cursor-pointer"
              >
                <Settings2 size={14} />
                <span>Configurar CertisignClub</span>
              </button>
            )}
          </div>
        </div>
      </section>

      {error && (
        <div className="rounded-xl border border-red-500/30 bg-red-500/10 p-4 text-sm text-red-500">
          {error}
        </div>
      )}

      {/* BLOCO 1: STATUS OFICIAL NO COMPRAS.GOV.BR + PRONTIDÃO DOS 6 NÍVEIS */}
      {loading && !data ? (
        <div className="rounded-2xl border border-hairline bg-elevated p-10 text-center text-sm text-ink-muted">
          Consultando API oficial do Compras.gov.br e auditando os 6 Níveis do SICAF no Cofre da Laura...
        </div>
      ) : !data?.has_company ? (
        <div className="rounded-2xl border border-hairline bg-elevated p-8 text-center space-y-4">
          <Building2 size={32} className="mx-auto text-brand-ink" />
          <div className="space-y-1">
            <h2 className="text-lg font-semibold text-ink">Nenhuma Empresa Participante ativa</h2>
            <p className="text-sm text-ink-secondary max-w-md mx-auto">
              Cadastre ou ative sua empresa no Cofre da Laura para consultar automaticamente o CNPJ no SICAF oficial e montar o diagnóstico dos 6 níveis.
            </p>
          </div>
          <Link
            href="/captacao-oportunidades?tab=vault"
            className="h-10 px-5 rounded-xl bg-brand hover:bg-brand-hover text-white text-sm font-semibold inline-flex items-center gap-2 transition-colors"
          >
            <span>Ir para Empresas Participantes</span>
            <ArrowUpRight size={15} />
          </Link>
        </div>
      ) : (
        <>
          <div className="grid grid-cols-1 lg:grid-cols-12 gap-5">
            {/* Status Oficial API Compras.gov.br */}
            <div className="lg:col-span-7 rounded-2xl border border-hairline bg-elevated p-5 sm:p-6 space-y-4">
              <div className="flex items-start justify-between gap-3">
                <div>
                  <p className="text-xs font-semibold uppercase tracking-wider text-brand-ink">
                    Consulta Oficial · API Dados Abertos Compras.gov.br
                  </p>
                  <h2 className="text-lg font-bold text-ink mt-0.5">
                    {data.company.razao_social || data.company.nome}
                  </h2>
                  <p className="text-xs text-ink-muted font-mono mt-0.5">
                    CNPJ: {data.company.cnpj || "NÃO INFORMADO"} · UF: {data.company.uf} · Regime:{" "}
                    {data.company.tax_regime || "Verificar no Cofre"}
                  </p>
                </div>
                {sicafOfficial?.status === "ATIVO_NO_SICAF" ? (
                  <span className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full bg-emerald-500/15 border border-emerald-500/30 text-xs font-semibold text-emerald-600 dark:text-emerald-400 shrink-0">
                    <CheckCircle2 size={14} /> Ativo no SICAF
                  </span>
                ) : sicafOfficial?.status === "NAO_LOCALIZADO_NO_SICAF" ? (
                  <span className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full bg-amber-500/15 border border-amber-500/30 text-xs font-semibold text-amber-600 dark:text-amber-300 shrink-0">
                    <AlertTriangle size={14} /> Não cadastrado no SICAF
                  </span>
                ) : (
                  <span className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full bg-slate-500/15 border border-hairline text-xs font-semibold text-ink-secondary shrink-0">
                    Consulta gov.br indisponível
                  </span>
                )}
              </div>

              <p className="text-sm text-ink-secondary leading-relaxed">
                {sicafOfficial?.message}
              </p>

              {sicafOfficial?.record && (
                <div className="grid grid-cols-2 sm:grid-cols-3 gap-3 pt-2 border-t border-hairline text-xs">
                  <div>
                    <span className="text-ink-muted block">Município / UF</span>
                    <span className="font-semibold text-ink">
                      {sicafOfficial.record.municipio || "—"} / {sicafOfficial.record.uf || "—"}
                    </span>
                  </div>
                  <div>
                    <span className="text-ink-muted block">Porte no SICAF</span>
                    <span className="font-semibold text-ink">
                      {sicafOfficial.record.porte || "—"}
                    </span>
                  </div>
                  <div>
                    <span className="text-ink-muted block">Habilitado p/ Licitar</span>
                    <span className="font-semibold text-ink">
                      {sicafOfficial.record.habilitado_licitar === true
                        ? "Sim"
                        : sicafOfficial.record.habilitado_licitar === false
                        ? "Não"
                        : "Verificar no portal"}
                    </span>
                  </div>
                </div>
              )}

              <div className="flex flex-wrap items-center justify-between gap-2 pt-2 border-t border-hairline text-[11px] text-ink-muted">
                <span>Fonte: {sicafOfficial?.source}</span>
                <span>Verificado em {sicafOfficial?.checked_at}</span>
              </div>
            </div>

            {/* Resumo Prontidão 6 Níveis */}
            <div className="lg:col-span-5 rounded-2xl border border-hairline bg-elevated p-5 sm:p-6 flex flex-col justify-between space-y-4">
              <div className="space-y-2">
                <div className="flex items-center justify-between">
                  <span className="text-xs font-semibold uppercase tracking-wider text-ink-muted">
                    Prontidão SICAF (6 Níveis)
                  </span>
                  <span className="text-2xl font-bold text-ink tabular-nums">
                    {data.readiness_pct}%
                  </span>
                </div>
                <div className="w-full h-2.5 rounded-full bg-surface overflow-hidden border border-hairline">
                  <div
                    className="h-full rounded-full bg-gradient-to-r from-[#E04400] to-[#F59E0B] transition-all duration-500"
                    style={{ width: `${data.readiness_pct}%` }}
                  />
                </div>
                <p className="text-xs text-ink-secondary">
                  <strong>{data.levels_ok}</strong> de <strong>{data.levels_total}</strong> níveis completos com documentos reais no Cofre da Laura (Prontidão Laura: {data.laura_score}%).
                </p>
              </div>

              <div className="space-y-1.5 pt-2 border-t border-hairline">
                <p className="text-xs font-semibold text-ink">Próximos passos imediatos:</p>
                <ul className="space-y-1.5 text-xs text-ink-secondary">
                  {(data.action_plan || []).slice(0, 3).map((step: string, i: number) => (
                    <li key={i} className="flex items-start gap-2">
                      <span className="w-4 h-4 rounded-full bg-brand/15 text-brand-ink text-[10px] font-bold flex items-center justify-center shrink-0 mt-0.5">
                        {i + 1}
                      </span>
                      <span>{step}</span>
                    </li>
                  ))}
                </ul>
              </div>
            </div>
          </div>

          {/* BLOCO 2: CERTIFICADO DIGITAL (CERTISIGNCLUB) + ASSESSORIA SICAF */}
          <section className="space-y-3">
            <div className="flex flex-wrap items-center justify-between gap-2">
              <div>
                <h2 className="text-lg font-bold text-ink">
                  Certificado Digital ICP-Brasil &amp; Credenciamento Assistido
                </h2>
                <p className="text-xs text-ink-secondary">
                  Para entrar no SICAF Digital (Gov.br Selo Ouro), o responsável legal precisa de um e-CPF A1 ou em Nuvem. Emita em minutos por videoconferência.
                </p>
              </div>
              <span className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full bg-surface border border-hairline text-xs font-medium text-ink-secondary">
                <ShieldCheck size={14} className="text-brand-ink" />
                Parceiro oficial: {partner.partner_name}
              </span>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
              {/* Card 1: e-CPF */}
              <div className="rounded-2xl border border-hairline bg-elevated p-5 flex flex-col justify-between space-y-4 hover:border-brand/40 transition-colors">
                <div className="space-y-2">
                  <div className="flex items-center justify-between">
                    <span className="w-9 h-9 rounded-xl bg-brand/15 text-brand-ink flex items-center justify-center">
                      <KeyRound size={18} />
                    </span>
                    <span className="px-2 py-0.5 rounded-full bg-amber-500/15 text-amber-600 dark:text-amber-300 text-[10px] font-bold uppercase">
                      Obrigatório p/ SICAF
                    </span>
                  </div>
                  <h3 className="text-base font-bold text-ink">e-CPF A1 ou Nuvem (ICP-Brasil)</h3>
                  <p className="text-xs text-ink-secondary leading-relaxed">
                    Libera imediatamente o Selo Ouro no Gov.br para vincular seu CNPJ e protocolar os 6 níveis no SICAF Digital por videoconferência.
                  </p>
                </div>

                {partner.ecpf_url ? (
                  <a
                    href={partner.ecpf_url}
                    target="_blank"
                    rel="noopener noreferrer"
                    className="h-10 px-4 rounded-xl bg-[#E04400] hover:bg-[#c83b00] text-white text-xs font-semibold inline-flex items-center justify-center gap-2 transition-colors"
                  >
                    <span>Emitir e-CPF agora</span>
                    <ExternalLink size={13} />
                  </a>
                ) : (
                  <button
                    type="button"
                    onClick={() => isAdmin && setShowConfigModal(true)}
                    className="h-10 px-4 rounded-xl border border-hairline bg-surface text-ink-muted text-xs font-semibold inline-flex items-center justify-center gap-2 cursor-pointer"
                  >
                    <span>
                      {isAdmin
                        ? "Colar link CertisignClub (Admin)"
                        : "Emissão e-CPF em ativação"}
                    </span>
                  </button>
                )}
              </div>

              {/* Card 2: e-CNPJ */}
              <div className="rounded-2xl border border-hairline bg-elevated p-5 flex flex-col justify-between space-y-4 hover:border-brand/40 transition-colors">
                <div className="space-y-2">
                  <div className="flex items-center justify-between">
                    <span className="w-9 h-9 rounded-xl bg-brand/15 text-brand-ink flex items-center justify-center">
                      <Award size={18} />
                    </span>
                    <span className="px-2 py-0.5 rounded-full bg-surface border border-hairline text-ink-secondary text-[10px] font-semibold uppercase">
                      Propostas &amp; Notas
                    </span>
                  </div>
                  <h3 className="text-base font-bold text-ink">e-CNPJ A1 ou Nuvem (ICP-Brasil)</h3>
                  <p className="text-xs text-ink-secondary leading-relaxed">
                    Assine propostas comerciais, declarações unificadas, atas de registro de preço, contratos públicos e emita NF-e sem token físico.
                  </p>
                </div>

                {partner.ecnpj_url || partner.ecpf_url ? (
                  <a
                    href={partner.ecnpj_url || partner.ecpf_url}
                    target="_blank"
                    rel="noopener noreferrer"
                    className="h-10 px-4 rounded-xl bg-surface hover:bg-brand hover:text-white border border-hairline text-ink text-xs font-semibold inline-flex items-center justify-center gap-2 transition-colors"
                  >
                    <span>Emitir e-CNPJ agora</span>
                    <ExternalLink size={13} />
                  </a>
                ) : (
                  <button
                    type="button"
                    onClick={() => isAdmin && setShowConfigModal(true)}
                    className="h-10 px-4 rounded-xl border border-hairline bg-surface text-ink-muted text-xs font-semibold inline-flex items-center justify-center gap-2 cursor-pointer"
                  >
                    <span>
                      {isAdmin
                        ? "Colar link CertisignClub (Admin)"
                        : "Emissão e-CNPJ em ativação"}
                    </span>
                  </button>
                )}
              </div>

              {/* Card 3: Assessoria SICAF Prospect-On */}
              <div className="rounded-2xl border border-brand/30 bg-gradient-to-br from-elevated to-brand/[0.04] p-5 flex flex-col justify-between space-y-4">
                <div className="space-y-2">
                  <div className="flex items-center justify-between">
                    <span className="w-9 h-9 rounded-xl bg-brand/15 text-brand-ink flex items-center justify-center">
                      <Sparkles size={18} />
                    </span>
                    <span className="px-2.5 py-0.5 rounded-full bg-brand/15 text-brand-ink text-xs font-bold">
                      {partner.assessoria_price || "Sob consulta"}
                    </span>
                  </div>
                  <h3 className="text-base font-bold text-ink">
                    {partner.assessoria_label || "Assessoria SICAF Completa (6 Níveis)"}
                  </h3>
                  <p className="text-xs text-ink-secondary leading-relaxed">
                    Prefere não perder tempo no portal do governo? Nossa equipe confere os 6 níveis com a Laura e conduz todo o protocolo no SICAF Digital com você.
                  </p>
                </div>

                {partner.assessoria_url ? (
                  <a
                    href={partner.assessoria_url}
                    target="_blank"
                    rel="noopener noreferrer"
                    className="h-10 px-4 rounded-xl bg-brand hover:bg-brand-hover text-white text-xs font-semibold inline-flex items-center justify-center gap-2 transition-colors"
                  >
                    <span>Solicitar Assessoria SICAF</span>
                    <ArrowUpRight size={14} />
                  </a>
                ) : (
                  <button
                    type="button"
                    onClick={() => isAdmin && setShowConfigModal(true)}
                    className="h-10 px-4 rounded-xl border border-brand/30 bg-brand/10 text-brand-ink text-xs font-semibold inline-flex items-center justify-center gap-2 cursor-pointer"
                  >
                    <span>
                      {isAdmin
                        ? "Configurar link/WhatsApp da Assessoria"
                        : "Assessoria sob demanda"}
                    </span>
                  </button>
                )}
              </div>
            </div>
          </section>

          {/* BLOCO 3: MATRIZ DOS 6 NÍVEIS OFICIAIS DO SICAF DIGITAL */}
          <section className="space-y-3">
            <div className="flex flex-wrap items-center justify-between gap-2">
              <div>
                <h2 className="text-lg font-bold text-ink">
                  Auditoria dos 6 Níveis Oficiais do SICAF (Cofre da Laura)
                </h2>
                <p className="text-xs text-ink-secondary">
                  Cada nível abaixo é preenchido automaticamente com os PDFs e datas reais aferidas pela Laura.
                </p>
              </div>
              <Link
                href="/captacao-oportunidades?tab=vault"
                className="text-xs font-semibold text-brand-ink hover:underline inline-flex items-center gap-1"
              >
                <FileCheck2 size={14} />
                <span>Atualizar documentos no Cofre da Laura</span>
                <ArrowUpRight size={13} />
              </Link>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              {levels.map((lv) => (
                <div
                  key={lv.level}
                  className="rounded-2xl border border-hairline bg-elevated p-5 space-y-3.5"
                >
                  <div className="flex items-start justify-between gap-3">
                    <div>
                      <span className="text-[11px] font-bold uppercase tracking-wider text-brand-ink">
                        {lv.level}
                      </span>
                      <h3 className="text-base font-bold text-ink">{lv.title}</h3>
                      <p className="text-xs text-ink-secondary mt-0.5">{lv.description}</p>
                    </div>
                    {statusBadge(lv.status)}
                  </div>

                  <div className="space-y-2 pt-2 border-t border-hairline">
                    {lv.items.map((it) => (
                      <div
                        key={it.key}
                        className="flex items-start justify-between gap-3 p-2.5 rounded-xl bg-surface border border-hairline"
                      >
                        <div className="min-w-0">
                          <p className="text-xs font-semibold text-ink">{it.label}</p>
                          <p className="text-[11px] text-ink-muted mt-0.5">{it.validity}</p>
                        </div>
                        <div className="shrink-0">{statusBadge(it.status)}</div>
                      </div>
                    ))}
                  </div>

                  <p className="text-[11px] text-ink-muted bg-surface/60 rounded-lg px-3 py-2 border border-hairline">
                    <strong>Dica Laura:</strong> {lv.tip}
                  </p>
                </div>
              ))}
            </div>
          </section>
        </>
      )}

      {/* MODAL ADMIN: CONFIGURAR LINKS & CÓDIGO CERTISIGNCLUB + ASSESSORIA */}
      {showConfigModal && isAdmin && (
        <div className="fixed inset-0 z-50 bg-black/70 backdrop-blur-sm flex items-center justify-center p-4">
          <div className="w-full max-w-xl rounded-2xl border border-hairline bg-elevated shadow-2xl overflow-hidden">
            <div className="px-6 py-4 border-b border-hairline flex items-center justify-between">
              <div>
                <h3 className="text-base font-bold text-ink">
                  Configurar Parceiro CertisignClub &amp; Assessoria SICAF
                </h3>
                <p className="text-xs text-ink-muted">
                  Cole seus links de indicação/parceria abaixo — entra no ar na hora para todos os clientes.
                </p>
              </div>
              <button
                type="button"
                onClick={() => setShowConfigModal(false)}
                className="w-8 h-8 rounded-lg hover:bg-surface flex items-center justify-center text-ink-muted cursor-pointer"
              >
                <X size={16} />
              </button>
            </div>

            <form onSubmit={handleSavePartnerConfig} className="p-6 space-y-4 text-sm">
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
                <label className="space-y-1 block">
                  <span className="text-xs font-semibold text-ink-secondary">Nome do Parceiro</span>
                  <input
                    type="text"
                    value={cfgForm.partner_name}
                    onChange={(e) => setCfgForm({ ...cfgForm, partner_name: e.target.value })}
                    className="w-full h-10 px-3 rounded-xl border border-hairline bg-surface text-ink text-xs"
                    placeholder="CertisignClub (Certisign)"
                  />
                </label>
                <label className="space-y-1 block">
                  <span className="text-xs font-semibold text-ink-secondary">
                    Código / Token Parceiro
                  </span>
                  <input
                    type="text"
                    value={cfgForm.partner_code}
                    onChange={(e) => setCfgForm({ ...cfgForm, partner_code: e.target.value })}
                    className="w-full h-10 px-3 rounded-xl border border-hairline bg-surface text-ink text-xs"
                    placeholder="Ex: CERT-12345"
                  />
                </label>
              </div>

              <label className="space-y-1 block">
                <span className="text-xs font-semibold text-ink-secondary">
                  Link de Venda e-CPF A1 / Nuvem (CertisignClub)
                </span>
                <input
                  type="url"
                  value={cfgForm.ecpf_url}
                  onChange={(e) => setCfgForm({ ...cfgForm, ecpf_url: e.target.value })}
                  className="w-full h-10 px-3 rounded-xl border border-hairline bg-surface text-ink text-xs"
                  placeholder="https://..."
                />
              </label>

              <label className="space-y-1 block">
                <span className="text-xs font-semibold text-ink-secondary">
                  Link de Venda e-CNPJ A1 / Nuvem (CertisignClub)
                </span>
                <input
                  type="url"
                  value={cfgForm.ecnpj_url}
                  onChange={(e) => setCfgForm({ ...cfgForm, ecnpj_url: e.target.value })}
                  className="w-full h-10 px-3 rounded-xl border border-hairline bg-surface text-ink text-xs"
                  placeholder="https://... (se vazio, usa o mesmo link do e-CPF)"
                />
              </label>

              <div className="grid grid-cols-1 sm:grid-cols-3 gap-3 pt-2 border-t border-hairline">
                <label className="sm:col-span-2 space-y-1 block">
                  <span className="text-xs font-semibold text-ink-secondary">
                    Link WhatsApp ou Checkout da Assessoria SICAF
                  </span>
                  <input
                    type="url"
                    value={cfgForm.assessoria_url}
                    onChange={(e) => setCfgForm({ ...cfgForm, assessoria_url: e.target.value })}
                    className="w-full h-10 px-3 rounded-xl border border-hairline bg-surface text-ink text-xs"
                    placeholder="https://wa.me/5511..."
                  />
                </label>
                <label className="space-y-1 block">
                  <span className="text-xs font-semibold text-ink-secondary">Valor exibido</span>
                  <input
                    type="text"
                    value={cfgForm.assessoria_price}
                    onChange={(e) => setCfgForm({ ...cfgForm, assessoria_price: e.target.value })}
                    className="w-full h-10 px-3 rounded-xl border border-hairline bg-surface text-ink text-xs"
                    placeholder="R$ 497,00"
                  />
                </label>
              </div>

              {configSavedMsg && (
                <p className="text-xs font-semibold text-emerald-500">{configSavedMsg}</p>
              )}

              <div className="flex items-center justify-end gap-2 pt-2">
                <button
                  type="button"
                  onClick={() => setShowConfigModal(false)}
                  className="h-10 px-4 rounded-xl border border-hairline text-xs font-semibold text-ink-secondary hover:text-ink cursor-pointer"
                >
                  Cancelar
                </button>
                <button
                  type="submit"
                  disabled={savingConfig}
                  className="h-10 px-5 rounded-xl bg-brand hover:bg-brand-hover text-white text-xs font-semibold inline-flex items-center gap-2 cursor-pointer disabled:opacity-60"
                >
                  <Save size={14} />
                  <span>{savingConfig ? "Salvando..." : "Salvar e ativar agora"}</span>
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
}
