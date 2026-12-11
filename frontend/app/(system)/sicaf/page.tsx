"use client";

import React, { useEffect, useState } from "react";
import Link from "next/link";
import {
  AlertTriangle,
  ArrowUpRight,
  Award,
  Building2,
  Check,
  CheckCircle2,
  ExternalLink,
  FileCheck2,
  KeyRound,
  RefreshCw,
  Save,
  Settings2,
  ShieldCheck,
  Sparkles,
  Video,
  X,
  XCircle,
} from "lucide-react";
import { api } from "../../../lib/api";

const ADMIN_EMAIL = "jonatasprojetos2013@gmail.com";
const DEFAULT_CERTISIGN_URL = "https://certisign.com.br/certisignclub?cod_rev=129792";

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

function SicafOfficialSeals() {
  return (
    <div className="grid grid-cols-1 md:grid-cols-3 gap-3.5">
      {/* Selo 1: SICAF Digital · Compras.gov.br */}
      <div className="flex items-center gap-3.5 p-4 rounded-2xl border border-hairline bg-elevated">
        <svg viewBox="0 0 48 48" className="w-11 h-11 shrink-0" aria-hidden="true">
          <defs>
            <linearGradient id="sicafShield" x1="0%" y1="0%" x2="100%" y2="100%">
              <stop offset="0%" stopColor="#1E3A8A" />
              <stop offset="100%" stopColor="#0F172A" />
            </linearGradient>
          </defs>
          <rect width="48" height="48" rx="12" fill="url(#sicafShield)" />
          <path
            d="M24 9L36 14V23C36 30.2 30.8 36.2 24 39C17.2 36.2 12 30.2 12 23V14L24 9Z"
            fill="none"
            stroke="#F59E0B"
            strokeWidth="2.2"
          />
          <path
            d="M19 24.5L22.5 28L30 20"
            fill="none"
            stroke="#34D399"
            strokeWidth="2.6"
            strokeLinecap="round"
            strokeLinejoin="round"
          />
        </svg>
        <div>
          <p className="text-sm font-bold text-ink">SICAF Digital · Compras.gov.br</p>
          <p className="text-[13px] text-ink-secondary">
            Consulta direta na API oficial de Dados Abertos do Governo Federal
          </p>
        </div>
      </div>

      {/* Selo 2: CertisignClub · ICP-Brasil */}
      <div className="flex items-center gap-3.5 p-4 rounded-2xl border border-hairline bg-elevated">
        <svg viewBox="0 0 48 48" className="w-11 h-11 shrink-0" aria-hidden="true">
          <defs>
            <linearGradient id="certBadge" x1="0%" y1="0%" x2="100%" y2="100%">
              <stop offset="0%" stopColor="#312E81" />
              <stop offset="100%" stopColor="#1E1B4B" />
            </linearGradient>
          </defs>
          <rect width="48" height="48" rx="12" fill="url(#certBadge)" />
          <circle cx="24" cy="21" r="9.5" fill="none" stroke="#F59E0B" strokeWidth="2.2" />
          <path
            d="M20.5 21L23 23.5L28 18.5"
            fill="none"
            stroke="#FFFFFF"
            strokeWidth="2.4"
            strokeLinecap="round"
            strokeLinejoin="round"
          />
          <path
            d="M19 29.5L17 39L24 35.5L31 39L29 29.5"
            fill="none"
            stroke="#E04400"
            strokeWidth="2.2"
            strokeLinecap="round"
            strokeLinejoin="round"
          />
        </svg>
        <div>
          <p className="text-sm font-bold text-ink">CertisignClub · ICP-Brasil</p>
          <p className="text-[13px] text-ink-secondary">
            Emissão oficial por videoconferência com validade jurídica nacional
          </p>
        </div>
      </div>

      {/* Selo 3: Auditoria Laura · 6 Níveis */}
      <div className="flex items-center gap-3.5 p-4 rounded-2xl border border-hairline bg-elevated">
        <svg viewBox="0 0 48 48" className="w-11 h-11 shrink-0" aria-hidden="true">
          <rect width="48" height="48" rx="12" fill="#0B101B" />
          <rect x="13" y="10" width="22" height="28" rx="4" fill="none" stroke="#E04400" strokeWidth="2.2" />
          <line x1="18" y1="18" x2="30" y2="18" stroke="#F59E0B" strokeWidth="2.2" strokeLinecap="round" />
          <line x1="18" y1="24" x2="30" y2="24" stroke="#F59E0B" strokeWidth="2.2" strokeLinecap="round" />
          <line x1="18" y1="30" x2="25" y2="30" stroke="#34D399" strokeWidth="2.2" strokeLinecap="round" />
        </svg>
        <div>
          <p className="text-sm font-bold text-ink">Auditoria Laura · 6 Níveis</p>
          <p className="text-[13px] text-ink-secondary">
            Conferência real de certidões, validades e atestados do seu Cofre
          </p>
        </div>
      </div>
    </div>
  );
}

export default function SicafCertificadoPage() {
  const [loading, setLoading] = useState(true);
  const [data, setData] = useState<any>(null);
  const [error, setError] = useState("");
  const [isAdmin, setIsAdmin] = useState(false);

  const [showConfigModal, setShowConfigModal] = useState(false);
  const [savingConfig, setSavingConfig] = useState(false);
  const [configSavedMsg, setConfigSavedMsg] = useState("");
  const [cfgForm, setCfgForm] = useState<PartnerConfig>({
    partner_name: "CertisignClub (Certisign)",
    partner_code: "129792",
    ecpf_url: DEFAULT_CERTISIGN_URL,
    ecnpj_url: DEFAULT_CERTISIGN_URL,
    cloud_cert_url: DEFAULT_CERTISIGN_URL,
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
        setCfgForm((prev) => ({
          ...prev,
          ...json.partner_config,
          ecpf_url: json.partner_config.ecpf_url || DEFAULT_CERTISIGN_URL,
          ecnpj_url: json.partner_config.ecnpj_url || DEFAULT_CERTISIGN_URL,
        }));
      }
    } catch (e: any) {
      setError(
        e?.message || "Não foi possível consultar o servidor SICAF neste momento. Tente novamente."
      );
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
      setConfigSavedMsg("Links salvos e ativados com sucesso!");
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
        <span className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full text-xs font-semibold bg-emerald-500/15 text-emerald-600 dark:text-emerald-400 border border-emerald-500/30">
          <CheckCircle2 size={14} /> OK
        </span>
      );
    }
    if (s === "VENCIDO" || s === "INATIVO_NO_SICAF") {
      return (
        <span className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full text-xs font-semibold bg-red-500/15 text-red-600 dark:text-red-400 border border-red-500/30">
          <XCircle size={14} /> VENCIDO
        </span>
      );
    }
    if (s === "PARCIAL") {
      return (
        <span className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full text-xs font-semibold bg-amber-500/15 text-amber-600 dark:text-amber-300 border border-amber-500/30">
          <AlertTriangle size={14} /> PARCIAL
        </span>
      );
    }
    return (
      <span className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full text-xs font-semibold bg-slate-500/15 text-ink-secondary border border-hairline">
        PENDENTE
      </span>
    );
  };

  const partner: PartnerConfig = {
    ...cfgForm,
    ...(data?.partner_config || {}),
    ecpf_url: data?.partner_config?.ecpf_url || cfgForm.ecpf_url || DEFAULT_CERTISIGN_URL,
    ecnpj_url: data?.partner_config?.ecnpj_url || cfgForm.ecnpj_url || DEFAULT_CERTISIGN_URL,
  };
  const sicafOfficial = data?.sicaf_official;
  const levels: SicafLevel[] = data?.levels || [];
  const sicafPortalUrl =
    data?.portal_urls?.sicaf_web || "https://www3.comprasnet.gov.br/sicaf-web/";

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 py-6 space-y-7">
      {/* 1. HERO CINEMATOGRÁFICO DE CONVERSÃO (Padrão Carrossel Prospect-On) */}
      <section className="relative overflow-hidden rounded-2xl border border-hairline bg-[#0B101B] text-white shadow-2xl min-h-[340px] sm:min-h-[360px] flex flex-col justify-between">
        <img
          src="/banners/tools/banner-sicaf-certificado.webp"
          alt=""
          aria-hidden="true"
          className="absolute inset-0 w-full h-full object-cover object-right select-none pointer-events-none"
        />
        <div
          aria-hidden="true"
          className="pointer-events-none absolute inset-0 bg-gradient-to-r from-[#0B101B] via-[#0B101B]/92 sm:via-[#0B101B]/82 to-[#0B101B]/35 sm:to-transparent"
        />

        <div className="relative z-10 p-6 sm:p-9 lg:p-10 flex flex-col justify-between h-full gap-6">
          {/* Topo: Badge da marca + Engrenagem discreta Admin */}
          <div className="flex items-center justify-between gap-3">
            <div className="inline-flex items-center gap-2.5 px-3.5 py-1.5 rounded-full bg-[#0B101B]/80 backdrop-blur-md border border-white/15">
              <img
                src="/tools/logo-sicaf-certificado.webp"
                alt="SICAF & Certificado"
                width={24}
                height={24}
                className="w-6 h-6 rounded-md object-cover"
              />
              <span className="text-xs font-semibold uppercase tracking-wider text-amber-300">
                Central SICAF &amp; Certificado Digital · ICP-Brasil
              </span>
            </div>

            {isAdmin && (
              <button
                type="button"
                onClick={() => setShowConfigModal(true)}
                title="Configurar links CertisignClub e Assessoria SICAF (Admin)"
                className="w-9 h-9 rounded-xl bg-[#0B101B]/80 hover:bg-white/15 border border-white/15 text-slate-200 flex items-center justify-center transition-colors cursor-pointer"
              >
                <Settings2 size={16} />
              </button>
            )}
          </div>

          {/* Headline + Copy Clara de Valor (Letras grandes e legíveis em ultrawide) */}
          <div className="max-w-2xl space-y-3">
            <h1 className="text-3xl sm:text-4xl font-bold tracking-tight text-white leading-tight">
              Habilite sua empresa no SICAF e comece a disputar licitações federais
            </h1>
            <p className="text-base sm:text-lg text-slate-200 leading-relaxed">
              Sem certificado digital ICP-Brasil e sem cadastro ativo no SICAF, sua empresa fica barrada antes mesmo do pregão começar. Aqui você emite seu <strong>e-CPF ou e-CNPJ por videoconferência</strong> em minutos e confere os <strong>6 Níveis do SICAF</strong> com auditoria real da Laura.
            </p>
          </div>

          {/* CTAs principais */}
          <div className="flex flex-wrap items-center gap-3">
            <a
              href={partner.ecpf_url}
              target="_blank"
              rel="noopener noreferrer"
              className="h-12 px-6 rounded-xl bg-[#E04400] hover:bg-[#c83b00] text-white text-[15px] font-semibold inline-flex items-center gap-2 shadow-lg shadow-[#E04400]/30 transition-colors"
            >
              <KeyRound size={17} />
              <span>Emitir Certificado Digital agora</span>
              <ExternalLink size={15} />
            </a>
            <a
              href={sicafPortalUrl}
              target="_blank"
              rel="noopener noreferrer"
              className="h-12 px-5 rounded-xl bg-white/10 hover:bg-white/15 border border-white/20 text-white text-[15px] font-semibold inline-flex items-center gap-2 backdrop-blur-md transition-colors"
            >
              <span>Acessar SICAF Digital (Gov.br)</span>
              <ArrowUpRight size={16} />
            </a>
            <button
              type="button"
              onClick={loadDiagnostic}
              disabled={loading}
              className="h-12 px-4 rounded-xl bg-[#0B101B]/75 hover:bg-white/10 border border-white/15 text-slate-200 text-sm font-semibold inline-flex items-center gap-2 transition-colors cursor-pointer disabled:opacity-60"
            >
              <RefreshCw size={15} className={loading ? "animate-spin" : ""} />
              <span>Atualizar consulta SICAF</span>
            </button>
          </div>
        </div>
      </section>

      {/* 2. SELOS VETORIAIS DE CREDIBILIDADE (SICAF + CERTISIGN + LAURA) */}
      <SicafOfficialSeals />

      {/* 3. VITRINE DE CONVERSÃO: O QUE VOCÊ DESTRAVA + EMISSÃO IMEDIATA (SEMPRE VISÍVEL) */}
      <section className="space-y-5">
        <div className="space-y-1.5">
          <p className="text-xs font-bold uppercase tracking-wider text-brand-ink">
            Passo 1 · Emissão Oficial CertisignClub &amp; Assessoria
          </p>
          <h2 className="text-2xl sm:text-[28px] font-bold text-ink tracking-tight">
            Escolha o que sua empresa precisa para entrar no SICAF hoje
          </h2>
          <p className="text-[15px] sm:text-base text-ink-secondary max-w-3xl leading-relaxed">
            Ao concluir a emissão pela loja oficial da Certisign abaixo, você faz a validação por <strong>videoconferência no celular ou computador</strong> e recebe seu certificado com validade jurídica ICP-Brasil — pronto para entrar no Gov.br e habilitar seu CNPJ.
          </p>
        </div>

        <div className="grid grid-cols-1 lg:grid-cols-3 gap-5">
          {/* Card 1: e-CPF (Obrigatório para Gov.br & SICAF) */}
          <div className="rounded-2xl border-2 border-[#E04400]/45 bg-elevated p-6 flex flex-col justify-between space-y-5 shadow-lg">
            <div className="space-y-4">
              <div className="flex items-center justify-between gap-2">
                <span className="w-11 h-11 rounded-xl bg-[#E04400]/15 text-brand-ink flex items-center justify-center">
                  <KeyRound size={22} />
                </span>
                <span className="px-3 py-1 rounded-full bg-[#E04400]/15 text-brand-ink text-xs font-bold uppercase">
                  Mais escolhido · Obrigatório SICAF
                </span>
              </div>

              <div className="space-y-1.5">
                <h3 className="text-xl font-bold text-ink">
                  e-CPF A1 ou Nuvem (ICP-Brasil)
                </h3>
                <p className="text-[15px] text-ink-secondary leading-relaxed">
                  É a chave obrigatória do sócio/responsável legal para entrar no <strong>Gov.br Selo Ouro</strong> e cadastrar o CNPJ no <strong>SICAF Digital</strong>.
                </p>
              </div>

              <ul className="space-y-2.5 text-[15px] text-ink-secondary pt-2 border-t border-hairline">
                <li className="flex items-start gap-2.5">
                  <Check size={18} className="text-emerald-500 shrink-0 mt-0.5" />
                  <span>Libera acesso imediato ao SICAF e Compras.gov.br</span>
                </li>
                <li className="flex items-start gap-2.5">
                  <Check size={18} className="text-emerald-500 shrink-0 mt-0.5" />
                  <span>Validação 100% online por videoconferência</span>
                </li>
                <li className="flex items-start gap-2.5">
                  <Check size={18} className="text-emerald-500 shrink-0 mt-0.5" />
                  <span>Modelo A1 ou Nuvem — sem precisar de token USB</span>
                </li>
              </ul>
            </div>

            <a
              href={partner.ecpf_url}
              target="_blank"
              rel="noopener noreferrer"
              className="h-12 px-5 rounded-xl bg-[#E04400] hover:bg-[#c83b00] text-white text-[15px] font-semibold inline-flex items-center justify-center gap-2 shadow-md shadow-[#E04400]/25 transition-colors"
            >
              <span>Emitir e-CPF na Certisign</span>
              <ExternalLink size={16} />
            </a>
          </div>

          {/* Card 2: e-CNPJ / e-CNPJ PME */}
          <div className="rounded-2xl border border-hairline bg-elevated p-6 flex flex-col justify-between space-y-5 hover:border-brand/40 transition-colors">
            <div className="space-y-4">
              <div className="flex items-center justify-between gap-2">
                <span className="w-11 h-11 rounded-xl bg-amber-500/15 text-amber-500 flex items-center justify-center">
                  <Award size={22} />
                </span>
                <span className="px-3 py-1 rounded-full bg-surface border border-hairline text-ink-secondary text-xs font-semibold uppercase">
                  Empresas &amp; ME/EPP
                </span>
              </div>

              <div className="space-y-1.5">
                <h3 className="text-xl font-bold text-ink">
                  e-CNPJ A1 / PME (ICP-Brasil)
                </h3>
                <p className="text-[15px] text-ink-secondary leading-relaxed">
                  A identidade digital oficial da sua empresa para assinar documentos licitatórios e faturar para órgãos públicos.
                </p>
              </div>

              <ul className="space-y-2.5 text-[15px] text-ink-secondary pt-2 border-t border-hairline">
                <li className="flex items-start gap-2.5">
                  <Check size={18} className="text-emerald-500 shrink-0 mt-0.5" />
                  <span>Assine propostas, atas e contratos sem ir ao cartório</span>
                </li>
                <li className="flex items-start gap-2.5">
                  <Check size={18} className="text-emerald-500 shrink-0 mt-0.5" />
                  <span>Emissão de NF-e e acesso completo ao e-CAC</span>
                </li>
                <li className="flex items-start gap-2.5">
                  <Check size={18} className="text-emerald-500 shrink-0 mt-0.5" />
                  <span>Opção e-CNPJ PME com valor reduzido para ME/EPP</span>
                </li>
              </ul>
            </div>

            <a
              href={partner.ecnpj_url}
              target="_blank"
              rel="noopener noreferrer"
              className="h-12 px-5 rounded-xl bg-surface hover:bg-brand hover:text-white border border-hairline text-ink text-[15px] font-semibold inline-flex items-center justify-center gap-2 transition-colors"
            >
              <span>Emitir e-CNPJ na Certisign</span>
              <ExternalLink size={16} />
            </a>
          </div>

          {/* Card 3: Assessoria SICAF Completa */}
          <div className="rounded-2xl border border-amber-500/35 bg-gradient-to-br from-elevated to-amber-500/[0.06] p-6 flex flex-col justify-between space-y-5">
            <div className="space-y-4">
              <div className="flex items-center justify-between gap-2">
                <span className="w-11 h-11 rounded-xl bg-brand/15 text-brand-ink flex items-center justify-center">
                  <Sparkles size={22} />
                </span>
                <span className="px-3 py-1 rounded-full bg-brand/15 text-brand-ink text-sm font-bold">
                  {partner.assessoria_price || "R$ 497,00"}
                </span>
              </div>

              <div className="space-y-1.5">
                <h3 className="text-xl font-bold text-ink">
                  {partner.assessoria_label || "Assessoria SICAF Completa (6 Níveis)"}
                </h3>
                <p className="text-[15px] text-ink-secondary leading-relaxed">
                  Quer economizar tempo e evitar indeferimento por documento errado? Fazemos o protocolo completo com você.
                </p>
              </div>

              <ul className="space-y-2.5 text-[15px] text-ink-secondary pt-2 border-t border-hairline">
                <li className="flex items-start gap-2.5">
                  <Check size={18} className="text-emerald-500 shrink-0 mt-0.5" />
                  <span>Conferência de todos os 6 níveis com a Laura</span>
                </li>
                <li className="flex items-start gap-2.5">
                  <Check size={18} className="text-emerald-500 shrink-0 mt-0.5" />
                  <span>Acompanhamento do cadastro até aprovação no SICAF</span>
                </li>
                <li className="flex items-start gap-2.5">
                  <Check size={18} className="text-emerald-500 shrink-0 mt-0.5" />
                  <span>Cofre configurado com alertas automáticos de validade</span>
                </li>
              </ul>
            </div>

            {partner.assessoria_url ? (
              <a
                href={partner.assessoria_url}
                target="_blank"
                rel="noopener noreferrer"
                className="h-12 px-5 rounded-xl bg-brand hover:bg-brand-hover text-white text-[15px] font-semibold inline-flex items-center justify-center gap-2 transition-colors"
              >
                <span>Quero Assessoria SICAF</span>
                <ArrowUpRight size={16} />
              </a>
            ) : (
              <button
                type="button"
                onClick={() => isAdmin && setShowConfigModal(true)}
                className="h-12 px-5 rounded-xl border border-brand/35 bg-brand/10 text-brand-ink text-[15px] font-semibold inline-flex items-center justify-center gap-2 cursor-pointer"
              >
                <Video size={16} />
                <span>
                  {isAdmin
                    ? "Ativar link WhatsApp/Checkout (Admin)"
                    : "Solicitar com nossa equipe"}
                </span>
              </button>
            )}
          </div>
        </div>
      </section>

      {/* 4. CONSULTA REAL NO COMPRAS.GOV.BR + AUDITORIA DOS 6 NÍVEIS (COFRE DA LAURA) */}
      <section className="space-y-5 pt-2 border-t border-hairline">
        <div className="flex flex-wrap items-end justify-between gap-3">
          <div className="space-y-1">
            <p className="text-xs font-bold uppercase tracking-wider text-brand-ink">
              Passo 2 · Diagnóstico Real da Sua Empresa
            </p>
            <h2 className="text-2xl font-bold text-ink tracking-tight">
              Situação no SICAF Oficial &amp; Auditoria dos 6 Níveis
            </h2>
          </div>
          <Link
            href="/captacao-oportunidades?tab=vault"
            className="text-sm font-semibold text-brand-ink hover:underline inline-flex items-center gap-1.5"
          >
            <FileCheck2 size={16} />
            <span>Gerenciar documentos no Cofre da Laura</span>
            <ArrowUpRight size={15} />
          </Link>
        </div>

        {error && (
          <div className="rounded-xl border border-amber-500/30 bg-amber-500/10 p-4 text-[15px] text-amber-700 dark:text-amber-300 flex flex-wrap items-center justify-between gap-3">
            <span>{error}</span>
            <button
              type="button"
              onClick={loadDiagnostic}
              className="px-3.5 py-1.5 rounded-lg bg-amber-500/20 hover:bg-amber-500/30 font-semibold text-sm cursor-pointer"
            >
              Tentar novamente
            </button>
          </div>
        )}

        {loading && !data ? (
          <div className="rounded-2xl border border-hairline bg-elevated p-10 text-center text-base text-ink-muted">
            Consultando API oficial do Compras.gov.br e auditando os 6 Níveis do SICAF no Cofre da Laura...
          </div>
        ) : !data?.has_company ? (
          <div className="rounded-2xl border border-hairline bg-elevated p-8 text-center space-y-4">
            <Building2 size={36} className="mx-auto text-brand-ink" />
            <div className="space-y-1.5">
              <h3 className="text-xl font-bold text-ink">
                Ative sua Empresa Participante para ver o Raio-X dos 6 Níveis
              </h3>
              <p className="text-[15px] text-ink-secondary max-w-xl mx-auto leading-relaxed">
                Assim que você cadastrar ou ativar sua empresa em <strong>Empresas Participantes</strong>, consultamos automaticamente seu CNPJ na base oficial do SICAF e mostramos exatamente quais certidões estão prontas ou vencidas.
              </p>
            </div>
            <Link
              href="/captacao-oportunidades?tab=vault"
              className="h-11 px-6 rounded-xl bg-brand hover:bg-brand-hover text-white text-[15px] font-semibold inline-flex items-center gap-2 transition-colors"
            >
              <span>Ativar minha empresa no Cofre da Laura</span>
              <ArrowUpRight size={16} />
            </Link>
          </div>
        ) : (
          <>
            <div className="grid grid-cols-1 lg:grid-cols-12 gap-5">
              {/* Status Oficial API Compras.gov.br */}
              <div className="lg:col-span-7 rounded-2xl border border-hairline bg-elevated p-6 space-y-4">
                <div className="flex flex-wrap items-start justify-between gap-3">
                  <div>
                    <p className="text-xs font-bold uppercase tracking-wider text-brand-ink">
                      API Dados Abertos · Compras.gov.br
                    </p>
                    <h3 className="text-xl font-bold text-ink mt-1">
                      {data.company.razao_social || data.company.nome}
                    </h3>
                    <p className="text-sm text-ink-muted font-mono mt-1">
                      CNPJ: {data.company.cnpj || "NÃO INFORMADO"} · UF: {data.company.uf} · Regime:{" "}
                      {data.company.tax_regime || "Verificar no Cofre"}
                    </p>
                  </div>
                  {sicafOfficial?.status === "ATIVO_NO_SICAF" ? (
                    <span className="inline-flex items-center gap-1.5 px-3.5 py-1.5 rounded-full bg-emerald-500/15 border border-emerald-500/30 text-sm font-semibold text-emerald-600 dark:text-emerald-400">
                      <CheckCircle2 size={16} /> Ativo no SICAF
                    </span>
                  ) : sicafOfficial?.status === "NAO_LOCALIZADO_NO_SICAF" ? (
                    <span className="inline-flex items-center gap-1.5 px-3.5 py-1.5 rounded-full bg-amber-500/15 border border-amber-500/30 text-sm font-semibold text-amber-600 dark:text-amber-300">
                      <AlertTriangle size={16} /> Não cadastrado no SICAF
                    </span>
                  ) : (
                    <span className="inline-flex items-center gap-1.5 px-3.5 py-1.5 rounded-full bg-slate-500/15 border border-hairline text-sm font-semibold text-ink-secondary">
                      Consulta gov.br indisponível
                    </span>
                  )}
                </div>

                <p className="text-[15px] text-ink-secondary leading-relaxed">
                  {sicafOfficial?.message}
                </p>

                {sicafOfficial?.record && (
                  <div className="grid grid-cols-1 sm:grid-cols-3 gap-4 pt-3 border-t border-hairline text-sm">
                    <div>
                      <span className="text-ink-muted block text-xs">Município / UF</span>
                      <span className="font-semibold text-ink">
                        {sicafOfficial.record.municipio || "—"} / {sicafOfficial.record.uf || "—"}
                      </span>
                    </div>
                    <div>
                      <span className="text-ink-muted block text-xs">Porte no SICAF</span>
                      <span className="font-semibold text-ink">
                        {sicafOfficial.record.porte || "—"}
                      </span>
                    </div>
                    <div>
                      <span className="text-ink-muted block text-xs">Habilitado p/ Licitar</span>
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

                <div className="flex flex-wrap items-center justify-between gap-2 pt-3 border-t border-hairline text-xs text-ink-muted">
                  <span>Fonte: {sicafOfficial?.source}</span>
                  <span>Verificado em {sicafOfficial?.checked_at}</span>
                </div>
              </div>

              {/* Prontidão 6 Níveis */}
              <div className="lg:col-span-5 rounded-2xl border border-hairline bg-elevated p-6 flex flex-col justify-between space-y-4">
                <div className="space-y-2.5">
                  <div className="flex items-center justify-between">
                    <span className="text-sm font-bold uppercase tracking-wider text-ink-muted">
                      Prontidão SICAF (6 Níveis)
                    </span>
                    <span className="text-3xl font-bold text-ink tabular-nums">
                      {data.readiness_pct}%
                    </span>
                  </div>
                  <div className="w-full h-3 rounded-full bg-surface overflow-hidden border border-hairline">
                    <div
                      className="h-full rounded-full bg-gradient-to-r from-[#E04400] to-[#F59E0B] transition-all duration-500"
                      style={{ width: `${data.readiness_pct}%` }}
                    />
                  </div>
                  <p className="text-[15px] text-ink-secondary">
                    <strong>{data.levels_ok}</strong> de <strong>{data.levels_total}</strong> níveis prontos no Cofre da Laura.
                  </p>
                </div>

                <div className="space-y-2 pt-3 border-t border-hairline">
                  <p className="text-sm font-bold text-ink">O que fazer agora:</p>
                  <ul className="space-y-2 text-[14px] text-ink-secondary">
                    {(data.action_plan || []).slice(0, 3).map((step: string, i: number) => (
                      <li key={i} className="flex items-start gap-2.5">
                        <span className="w-5 h-5 rounded-full bg-brand/15 text-brand-ink text-xs font-bold flex items-center justify-center shrink-0 mt-0.5">
                          {i + 1}
                        </span>
                        <span>{step}</span>
                      </li>
                    ))}
                  </ul>
                </div>
              </div>
            </div>

            {/* Matriz dos 6 Níveis Oficiais */}
            <div className="grid grid-cols-1 md:grid-cols-2 gap-5">
              {levels.map((lv) => (
                <div
                  key={lv.level}
                  className="rounded-2xl border border-hairline bg-elevated p-6 space-y-4"
                >
                  <div className="flex items-start justify-between gap-3">
                    <div>
                      <span className="text-xs font-bold uppercase tracking-wider text-brand-ink">
                        {lv.level}
                      </span>
                      <h3 className="text-lg font-bold text-ink mt-0.5">{lv.title}</h3>
                      <p className="text-[14px] text-ink-secondary mt-1 leading-relaxed">
                        {lv.description}
                      </p>
                    </div>
                    {statusBadge(lv.status)}
                  </div>

                  <div className="space-y-2.5 pt-3 border-t border-hairline">
                    {lv.items.map((it) => (
                      <div
                        key={it.key}
                        className="flex items-start justify-between gap-3 p-3.5 rounded-xl bg-surface border border-hairline"
                      >
                        <div className="min-w-0">
                          <p className="text-[15px] font-semibold text-ink">{it.label}</p>
                          <p className="text-[13px] text-ink-muted mt-0.5">{it.validity}</p>
                        </div>
                        <div className="shrink-0">{statusBadge(it.status)}</div>
                      </div>
                    ))}
                  </div>

                  <p className="text-[13px] text-ink-secondary bg-surface/60 rounded-xl px-4 py-2.5 border border-hairline">
                    <strong className="text-ink">Dica Laura:</strong> {lv.tip}
                  </p>
                </div>
              ))}
            </div>
          </>
        )}
      </section>

      {/* MODAL ADMIN DISCRETO: CONFIGURAR LINKS CERTISIGNCLUB & ASSESSORIA */}
      {showConfigModal && isAdmin && (
        <div className="fixed inset-0 z-50 bg-black/70 backdrop-blur-sm flex items-center justify-center p-4">
          <div className="w-full max-w-xl rounded-2xl border border-hairline bg-elevated shadow-2xl overflow-hidden">
            <div className="px-6 py-4 border-b border-hairline flex items-center justify-between">
              <div>
                <h3 className="text-lg font-bold text-ink">
                  Configurações de Parceiro (Somente Admin)
                </h3>
                <p className="text-sm text-ink-muted">
                  Seu código CertisignClub ({cfgForm.partner_code || "129792"}) já está ativo nos botões. Altere aqui se precisar.
                </p>
              </div>
              <button
                type="button"
                onClick={() => setShowConfigModal(false)}
                className="w-9 h-9 rounded-lg hover:bg-surface flex items-center justify-center text-ink-muted cursor-pointer"
              >
                <X size={18} />
              </button>
            </div>

            <form onSubmit={handleSavePartnerConfig} className="p-6 space-y-4 text-sm">
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
                <label className="space-y-1 block">
                  <span className="text-xs font-semibold text-ink-secondary">Parceiro</span>
                  <input
                    type="text"
                    value={cfgForm.partner_name}
                    onChange={(e) => setCfgForm({ ...cfgForm, partner_name: e.target.value })}
                    className="w-full h-11 px-3.5 rounded-xl border border-hairline bg-surface text-ink text-sm"
                  />
                </label>
                <label className="space-y-1 block">
                  <span className="text-xs font-semibold text-ink-secondary">
                    Código Revendedor
                  </span>
                  <input
                    type="text"
                    value={cfgForm.partner_code}
                    onChange={(e) => setCfgForm({ ...cfgForm, partner_code: e.target.value })}
                    className="w-full h-11 px-3.5 rounded-xl border border-hairline bg-surface text-ink text-sm"
                  />
                </label>
              </div>

              <label className="space-y-1 block">
                <span className="text-xs font-semibold text-ink-secondary">
                  Link e-CPF (CertisignClub)
                </span>
                <input
                  type="url"
                  value={cfgForm.ecpf_url}
                  onChange={(e) => setCfgForm({ ...cfgForm, ecpf_url: e.target.value })}
                  className="w-full h-11 px-3.5 rounded-xl border border-hairline bg-surface text-ink text-sm"
                />
              </label>

              <label className="space-y-1 block">
                <span className="text-xs font-semibold text-ink-secondary">
                  Link e-CNPJ (CertisignClub)
                </span>
                <input
                  type="url"
                  value={cfgForm.ecnpj_url}
                  onChange={(e) => setCfgForm({ ...cfgForm, ecnpj_url: e.target.value })}
                  className="w-full h-11 px-3.5 rounded-xl border border-hairline bg-surface text-ink text-sm"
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
                    className="w-full h-11 px-3.5 rounded-xl border border-hairline bg-surface text-ink text-sm"
                    placeholder="https://wa.me/5511..."
                  />
                </label>
                <label className="space-y-1 block">
                  <span className="text-xs font-semibold text-ink-secondary">Valor exibido</span>
                  <input
                    type="text"
                    value={cfgForm.assessoria_price}
                    onChange={(e) => setCfgForm({ ...cfgForm, assessoria_price: e.target.value })}
                    className="w-full h-11 px-3.5 rounded-xl border border-hairline bg-surface text-ink text-sm"
                  />
                </label>
              </div>

              {configSavedMsg && (
                <p className="text-sm font-semibold text-emerald-500">{configSavedMsg}</p>
              )}

              <div className="flex items-center justify-end gap-2 pt-2">
                <button
                  type="button"
                  onClick={() => setShowConfigModal(false)}
                  className="h-11 px-4 rounded-xl border border-hairline text-sm font-semibold text-ink-secondary hover:text-ink cursor-pointer"
                >
                  Cancelar
                </button>
                <button
                  type="submit"
                  disabled={savingConfig}
                  className="h-11 px-5 rounded-xl bg-brand hover:bg-brand-hover text-white text-sm font-semibold inline-flex items-center gap-2 cursor-pointer disabled:opacity-60"
                >
                  <Save size={15} />
                  <span>{savingConfig ? "Salvando..." : "Salvar"}</span>
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
}
