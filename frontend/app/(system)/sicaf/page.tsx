"use client";

import React, { useEffect, useState } from "react";
import Link from "next/link";
import {
  AlertTriangle,
  ArrowUpRight,
  Building2,
  Check,
  CheckCircle2,
  ChevronDown,
  ChevronUp,
  ExternalLink,
  KeyRound,
  RefreshCw,
  Save,
  Settings2,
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
}

export default function SicafCertificadoPage() {
  const [loading, setLoading] = useState(true);
  const [data, setData] = useState<any>(null);
  const [error, setError] = useState("");
  const [isAdmin, setIsAdmin] = useState(false);
  const [expandedLevel, setExpandedLevel] = useState<string | null>("Nível III");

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
        e?.message || "Não foi possível consultar o servidor SICAF neste momento."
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
      if (!res.ok) throw new Error(json?.detail || "Falha ao salvar.");
      setData((prev: any) => (prev ? { ...prev, partner_config: json.config } : prev));
      setConfigSavedMsg("Configuração salva!");
      setTimeout(() => {
        setShowConfigModal(false);
        setConfigSavedMsg("");
      }, 800);
    } catch (err: any) {
      setConfigSavedMsg(err?.message || "Erro ao salvar.");
    } finally {
      setSavingConfig(false);
    }
  };

  const statusPill = (status: string) => {
    const s = String(status || "").toUpperCase();
    if (s === "OK" || s === "ATIVO_NO_SICAF") {
      return (
        <span className="inline-flex items-center gap-1.5 text-xs font-semibold text-emerald-500">
          <CheckCircle2 size={14} /> OK
        </span>
      );
    }
    if (s === "VENCIDO" || s === "ATIVO_COM_PENDENCIAS") {
      return (
        <span className="inline-flex items-center gap-1.5 text-xs font-semibold text-red-400">
          <XCircle size={14} /> {s === "VENCIDO" ? "Vencido" : "Pendência no SICAF"}
        </span>
      );
    }
    if (s === "PARCIAL") {
      return (
        <span className="inline-flex items-center gap-1.5 text-xs font-semibold text-amber-400">
          <AlertTriangle size={14} /> Parcial
        </span>
      );
    }
    return <span className="text-xs font-medium text-ink-muted">Pendente</span>;
  };

  const partner: PartnerConfig = {
    ...cfgForm,
    ...(data?.partner_config || {}),
    ecpf_url: data?.partner_config?.ecpf_url || cfgForm.ecpf_url || DEFAULT_CERTISIGN_URL,
    ecnpj_url: data?.partner_config?.ecnpj_url || cfgForm.ecnpj_url || DEFAULT_CERTISIGN_URL,
  };
  const sicafOfficial = data?.sicaf_official;
  const levels: SicafLevel[] = data?.levels || [];
  const comprovantes: any[] = sicafOfficial?.comprovantes || [];
  const sicafPortalUrl =
    data?.portal_urls?.sicaf_web || "https://www3.comprasnet.gov.br/sicaf-web/";

  return (
    <div className="max-w-6xl mx-auto px-4 sm:px-6 py-6 space-y-10">
      {/* BLOCO 1: HERO CINEMATOGRÁFICO + FAIXA DE CREDIBILIDADE SEM CAIXAS */}
      <div className="space-y-0">
        <section className="relative overflow-hidden rounded-2xl border border-hairline bg-[#0B101B] text-white min-h-[310px] sm:min-h-[330px] flex flex-col justify-between">
          <img
            src="/banners/tools/banner-sicaf-certificado.webp"
            alt=""
            aria-hidden="true"
            className="absolute inset-0 w-full h-full object-cover object-right select-none pointer-events-none"
          />
          <div
            aria-hidden="true"
            className="pointer-events-none absolute inset-0 bg-gradient-to-r from-[#0B101B] via-[#0B101B]/92 sm:via-[#0B101B]/82 to-[#0B101B]/30 sm:to-transparent"
          />

          <div className="relative z-10 p-6 sm:p-9 flex flex-col justify-between h-full gap-6">
            <div className="flex items-center justify-between gap-3">
              <div className="inline-flex items-center gap-2.5 text-xs font-semibold uppercase tracking-wider text-amber-300">
                <img
                  src="/tools/logo-sicaf-certificado.webp"
                  alt="SICAF & Certificado"
                  width={22}
                  height={22}
                  className="w-5 h-5 rounded object-cover"
                />
                <span>SICAF &amp; Certificado Digital · ICP-Brasil</span>
              </div>

              {isAdmin && (
                <button
                  type="button"
                  onClick={() => setShowConfigModal(true)}
                  title="Configurar CertisignClub (Admin)"
                  className="w-8 h-8 rounded-lg bg-white/5 hover:bg-white/15 border border-white/10 text-slate-300 flex items-center justify-center transition-colors cursor-pointer"
                >
                  <Settings2 size={15} />
                </button>
              )}
            </div>

            <div className="max-w-xl space-y-2.5">
              <h1 className="text-3xl sm:text-4xl font-bold tracking-tight text-white leading-tight">
                Habilite sua empresa no SICAF para licitações federais
              </h1>
              <p className="text-[15px] sm:text-base text-slate-300 leading-relaxed">
                Emita seu <strong>e-CPF ou e-CNPJ por videoconferência</strong> na loja oficial Certisign e acompanhe em tempo real a situação do seu CNPJ no Compras.gov.br.
              </p>
            </div>

            <div className="flex flex-wrap items-center gap-3">
              <a
                href={partner.ecpf_url}
                target="_blank"
                rel="noopener noreferrer"
                className="h-11 px-5 rounded-xl bg-[#E04400] hover:bg-[#c83b00] text-white text-[15px] font-semibold inline-flex items-center gap-2 transition-colors"
              >
                <KeyRound size={16} />
                <span>Emitir Certificado Digital</span>
                <ExternalLink size={14} />
              </a>
              <a
                href={sicafPortalUrl}
                target="_blank"
                rel="noopener noreferrer"
                className="h-11 px-4 rounded-xl bg-white/10 hover:bg-white/15 border border-white/15 text-white text-sm font-medium inline-flex items-center gap-1.5 transition-colors"
              >
                <span>Portal SICAF Digital (Gov.br)</span>
                <ArrowUpRight size={15} />
              </a>
            </div>
          </div>
        </section>

        {/* Faixa limpa de credibilidade (zero caixas soltas) */}
        <div className="flex flex-wrap items-center justify-between gap-4 py-4 px-2 border-b border-hairline text-sm text-ink-secondary">
          <div className="flex items-center gap-2">
            <span className="w-2 h-2 rounded-full bg-emerald-500" />
            <span>
              <strong className="text-ink">SICAF Digital</strong> · Consulta direta na API Compras.gov.br
            </span>
          </div>
          <div className="flex items-center gap-2">
            <span className="w-2 h-2 rounded-full bg-amber-400" />
            <span>
              <strong className="text-ink">CertisignClub</strong> · Emissão ICP-Brasil por videoconferência
            </span>
          </div>
          <div className="flex items-center gap-2">
            <span className="w-2 h-2 rounded-full bg-[#E04400]" />
            <span>
              <strong className="text-ink">Cofre da Laura</strong> · Auditoria automática dos 6 Níveis
            </span>
          </div>
        </div>
      </div>

      {/* BLOCO 2: EMISSÃO DE CERTIFICADO DIGITAL (1 SUPERFÍCIE LIMPA EM 2 COLUNAS) */}
      <section className="space-y-4">
        <div className="flex flex-wrap items-end justify-between gap-2">
          <div>
            <h2 className="text-2xl font-bold text-ink tracking-tight">
              Certificado Digital ICP-Brasil
            </h2>
            <p className="text-[15px] text-ink-secondary mt-0.5">
              Validação online em minutos. Sem token USB no modelo A1 ou Nuvem.
            </p>
          </div>
          <Link
            href="/assessoria"
            className="text-sm font-semibold text-brand-ink hover:underline inline-flex items-center gap-1"
          >
            <span>Prefere assessoria completa para o SICAF?</span>
            <ArrowUpRight size={15} />
          </Link>
        </div>

        <div className="rounded-2xl border border-hairline bg-elevated grid grid-cols-1 md:grid-cols-2 divide-y md:divide-y-0 md:divide-x divide-hairline">
          {/* Coluna 1: e-CPF */}
          <div className="p-6 sm:p-7 flex flex-col justify-between space-y-6">
            <div className="space-y-3">
              <div className="flex items-center justify-between gap-2">
                <h3 className="text-xl font-bold text-ink">e-CPF A1 ou Nuvem</h3>
                <span className="text-xs font-semibold text-brand-ink">Obrigatório p/ SICAF</span>
              </div>
              <p className="text-[15px] text-ink-secondary leading-relaxed">
                Necessário para o responsável legal acessar o Gov.br Selo Ouro e credenciar o CNPJ no SICAF Digital.
              </p>
              <ul className="space-y-2 text-[15px] text-ink-secondary pt-2">
                <li className="flex items-center gap-2.5">
                  <Check size={16} className="text-emerald-500 shrink-0" />
                  <span>Acesso imediato ao Compras.gov.br e SICAF</span>
                </li>
                <li className="flex items-center gap-2.5">
                  <Check size={16} className="text-emerald-500 shrink-0" />
                  <span>Emissão 100% online por videoconferência</span>
                </li>
              </ul>
            </div>
            <a
              href={partner.ecpf_url}
              target="_blank"
              rel="noopener noreferrer"
              className="h-11 px-5 rounded-xl bg-[#E04400] hover:bg-[#c83b00] text-white text-[15px] font-semibold inline-flex items-center justify-center gap-2 transition-colors"
            >
              <span>Emitir e-CPF na Certisign</span>
              <ExternalLink size={15} />
            </a>
          </div>

          {/* Coluna 2: e-CNPJ */}
          <div className="p-6 sm:p-7 flex flex-col justify-between space-y-6">
            <div className="space-y-3">
              <div className="flex items-center justify-between gap-2">
                <h3 className="text-xl font-bold text-ink">e-CNPJ A1 / PME</h3>
                <span className="text-xs font-medium text-ink-muted">Empresas &amp; ME/EPP</span>
              </div>
              <p className="text-[15px] text-ink-secondary leading-relaxed">
                Identidade digital da empresa para assinar propostas, atas, contratos públicos e emitir NF-e.
              </p>
              <ul className="space-y-2 text-[15px] text-ink-secondary pt-2">
                <li className="flex items-center gap-2.5">
                  <Check size={16} className="text-emerald-500 shrink-0" />
                  <span>Assinatura digital de contratos e declarações</span>
                </li>
                <li className="flex items-center gap-2.5">
                  <Check size={16} className="text-emerald-500 shrink-0" />
                  <span>Opção e-CNPJ PME com valor reduzido para ME/EPP</span>
                </li>
              </ul>
            </div>
            <a
              href={partner.ecnpj_url}
              target="_blank"
              rel="noopener noreferrer"
              className="h-11 px-5 rounded-xl bg-surface hover:bg-white/10 border border-hairline text-ink text-[15px] font-semibold inline-flex items-center justify-center gap-2 transition-colors"
            >
              <span>Emitir e-CNPJ na Certisign</span>
              <ExternalLink size={15} />
            </a>
          </div>
        </div>
      </section>

      {/* BLOCO 3: PAINEL ÚNICO UNIFICADO — STATUS SICAF OFICIAL + 6 NÍVEIS EXPANSÍVEIS */}
      <section className="space-y-4">
        <div className="flex flex-wrap items-center justify-between gap-3">
          <div>
            <h2 className="text-2xl font-bold text-ink tracking-tight">
              Situação no SICAF &amp; Auditoria dos 6 Níveis
            </h2>
            <p className="text-[15px] text-ink-secondary mt-0.5">
              Dados ao vivo da API do Compras.gov.br cruzados com o Cofre da Laura.
            </p>
          </div>
          <div className="flex items-center gap-3">
            <button
              type="button"
              onClick={loadDiagnostic}
              disabled={loading}
              className="h-9 px-3.5 rounded-lg border border-hairline bg-surface hover:bg-elevated text-sm font-medium text-ink inline-flex items-center gap-1.5 cursor-pointer disabled:opacity-60"
            >
              <RefreshCw size={14} className={loading ? "animate-spin" : ""} />
              <span>Atualizar</span>
            </button>
            <Link
              href="/captacao-oportunidades?tab=vault"
              className="text-sm font-semibold text-brand-ink hover:underline inline-flex items-center gap-1"
            >
              <span>Cofre da Laura</span>
              <ArrowUpRight size={14} />
            </Link>
          </div>
        </div>

        {error && (
          <div className="p-4 rounded-xl border border-amber-500/30 bg-amber-500/10 text-sm text-amber-300 flex items-center justify-between gap-3">
            <span>{error}</span>
            <button
              type="button"
              onClick={loadDiagnostic}
              className="font-semibold underline cursor-pointer"
            >
              Tentar novamente
            </button>
          </div>
        )}

        {loading && !data ? (
          <div className="rounded-2xl border border-hairline bg-elevated p-10 text-center text-[15px] text-ink-muted">
            Consultando API oficial do Compras.gov.br e auditando o Cofre da Laura...
          </div>
        ) : !data?.has_company ? (
          <div className="rounded-2xl border border-hairline bg-elevated p-8 flex flex-col sm:flex-row sm:items-center justify-between gap-4">
            <div className="flex items-start gap-3.5">
              <Building2 size={24} className="text-brand-ink shrink-0 mt-0.5" />
              <div>
                <h3 className="text-lg font-bold text-ink">Nenhuma empresa ativa</h3>
                <p className="text-[15px] text-ink-secondary">
                  Ative sua empresa em Empresas Participantes para consultar o CNPJ no SICAF oficial.
                </p>
              </div>
            </div>
            <Link
              href="/captacao-oportunidades?tab=vault"
              className="h-10 px-5 rounded-xl bg-[#E04400] hover:bg-[#c83b00] text-white text-sm font-semibold inline-flex items-center gap-1.5 shrink-0"
            >
              <span>Ativar empresa</span>
              <ArrowUpRight size={15} />
            </Link>
          </div>
        ) : (
          <div className="rounded-2xl border border-hairline bg-elevated overflow-hidden">
            {/* Cabeçalho unificado: Empresa + Status Oficial Compras.gov.br + Prontidão % */}
            <div className="p-6 sm:p-7 border-b border-hairline flex flex-col lg:flex-row lg:items-center justify-between gap-6">
              <div className="space-y-1.5">
                <div className="flex flex-wrap items-center gap-3">
                  <h3 className="text-xl font-bold text-ink">
                    {data.company.razao_social || data.company.nome}
                  </h3>
                  {statusPill(sicafOfficial?.status)}
                </div>
                <p className="text-sm text-ink-muted font-mono">
                  CNPJ {data.company.cnpj} · {data.company.uf} · {data.company.tax_regime || "Regime no Cofre"}
                </p>
                <p className="text-[15px] text-ink-secondary pt-1">
                  {sicafOfficial?.message}
                </p>

                {/* Comprovantes públicos reais retornados pelo Compras.gov.br */}
                {comprovantes.length > 0 && (
                  <div className="flex flex-wrap gap-x-5 gap-y-1.5 pt-2 text-xs text-ink-secondary">
                    {comprovantes.slice(0, 4).map((c, idx) => (
                      <span key={idx} className="inline-flex items-center gap-1.5">
                        <span
                          className={`w-1.5 h-1.5 rounded-full ${
                            String(c.situacao).toLowerCase().includes("vencid")
                              ? "bg-red-400"
                              : "bg-emerald-500"
                          }`}
                        />
                        <span>
                          {c.tipo} ({c.abrangencia}):{" "}
                          <strong className="text-ink">{c.situacao}</strong> · Val. {c.validade}
                        </span>
                      </span>
                    ))}
                  </div>
                )}
              </div>

              <div className="lg:w-64 shrink-0 space-y-2">
                <div className="flex items-baseline justify-between">
                  <span className="text-xs font-semibold uppercase tracking-wider text-ink-muted">
                    Prontidão 6 Níveis
                  </span>
                  <span className="text-2xl font-bold text-ink tabular-nums">
                    {data.readiness_pct}%
                  </span>
                </div>
                <div className="w-full h-2 rounded-full bg-surface overflow-hidden">
                  <div
                    className="h-full rounded-full bg-[#E04400] transition-all duration-500"
                    style={{ width: `${data.readiness_pct}%` }}
                  />
                </div>
                <p className="text-xs text-ink-muted">
                  {data.levels_ok} de {data.levels_total} níveis completos · Verificado em{" "}
                  {sicafOfficial?.checked_at}
                </p>
              </div>
            </div>

            {/* Lista limpa dos 6 Níveis (acordeão com divide-y — zero card-ception!) */}
            <div className="divide-y divide-hairline">
              {levels.map((lv) => {
                const isOpen = expandedLevel === lv.level;
                return (
                  <div key={lv.level}>
                    <button
                      type="button"
                      onClick={() => setExpandedLevel(isOpen ? null : lv.level)}
                      className="w-full px-6 py-4 flex items-center justify-between gap-4 hover:bg-surface/60 transition-colors text-left cursor-pointer"
                    >
                      <div className="flex flex-wrap items-center gap-3 min-w-0">
                        <span className="text-xs font-bold uppercase tracking-wider text-brand-ink w-16 shrink-0">
                          {lv.level}
                        </span>
                        <span className="text-[15px] font-semibold text-ink">
                          {lv.title}
                        </span>
                        <span className="hidden sm:inline text-sm text-ink-muted truncate">
                          — {lv.items.length} item(ns)
                        </span>
                      </div>

                      <div className="flex items-center gap-4 shrink-0">
                        {statusPill(lv.status)}
                        {isOpen ? (
                          <ChevronUp size={16} className="text-ink-muted" />
                        ) : (
                          <ChevronDown size={16} className="text-ink-muted" />
                        )}
                      </div>
                    </button>

                    {isOpen && (
                      <div className="px-6 pb-5 pt-1 bg-surface/40 space-y-3">
                        <div className="divide-y divide-hairline border-y border-hairline">
                          {lv.items.map((it) => (
                            <div
                              key={it.key}
                              className="py-3 flex flex-wrap items-center justify-between gap-3"
                            >
                              <div>
                                <p className="text-[15px] font-medium text-ink">{it.label}</p>
                                <p className="text-xs text-ink-muted mt-0.5">
                                  {it.validity}
                                  {it.doc_title ? ` · ${it.doc_title}` : ""}
                                </p>
                              </div>
                              {statusPill(it.status)}
                            </div>
                          ))}
                        </div>
                        <p className="text-sm text-ink-secondary">
                          <strong className="text-ink">Orientação Laura:</strong> {lv.tip}
                        </p>
                      </div>
                    )}
                  </div>
                );
              })}
            </div>
          </div>
        )}
      </section>

      {/* MODAL ADMIN DISCRETO */}
      {showConfigModal && isAdmin && (
        <div className="fixed inset-0 z-50 bg-black/70 backdrop-blur-sm flex items-center justify-center p-4">
          <div className="w-full max-w-lg rounded-2xl border border-hairline bg-elevated shadow-2xl overflow-hidden">
            <div className="px-6 py-4 border-b border-hairline flex items-center justify-between">
              <h3 className="text-base font-bold text-ink">
                Configurar CertisignClub (Admin)
              </h3>
              <button
                type="button"
                onClick={() => setShowConfigModal(false)}
                className="w-8 h-8 rounded-lg hover:bg-surface flex items-center justify-center text-ink-muted cursor-pointer"
              >
                <X size={16} />
              </button>
            </div>

            <form onSubmit={handleSavePartnerConfig} className="p-6 space-y-4 text-sm">
              <div className="grid grid-cols-2 gap-3">
                <label className="space-y-1 block">
                  <span className="text-xs font-semibold text-ink-secondary">Parceiro</span>
                  <input
                    type="text"
                    value={cfgForm.partner_name}
                    onChange={(e) => setCfgForm({ ...cfgForm, partner_name: e.target.value })}
                    className="w-full h-10 px-3 rounded-xl border border-hairline bg-surface text-ink"
                  />
                </label>
                <label className="space-y-1 block">
                  <span className="text-xs font-semibold text-ink-secondary">Código Revendedor</span>
                  <input
                    type="text"
                    value={cfgForm.partner_code}
                    onChange={(e) => setCfgForm({ ...cfgForm, partner_code: e.target.value })}
                    className="w-full h-10 px-3 rounded-xl border border-hairline bg-surface text-ink"
                  />
                </label>
              </div>
              <label className="space-y-1 block">
                <span className="text-xs font-semibold text-ink-secondary">Link e-CPF</span>
                <input
                  type="url"
                  value={cfgForm.ecpf_url}
                  onChange={(e) => setCfgForm({ ...cfgForm, ecpf_url: e.target.value })}
                  className="w-full h-10 px-3 rounded-xl border border-hairline bg-surface text-ink"
                />
              </label>
              <label className="space-y-1 block">
                <span className="text-xs font-semibold text-ink-secondary">Link e-CNPJ</span>
                <input
                  type="url"
                  value={cfgForm.ecnpj_url}
                  onChange={(e) => setCfgForm({ ...cfgForm, ecnpj_url: e.target.value })}
                  className="w-full h-10 px-3 rounded-xl border border-hairline bg-surface text-ink"
                />
              </label>

              {configSavedMsg && (
                <p className="text-sm font-semibold text-emerald-500">{configSavedMsg}</p>
              )}

              <div className="flex justify-end gap-2 pt-2">
                <button
                  type="button"
                  onClick={() => setShowConfigModal(false)}
                  className="h-10 px-4 rounded-xl border border-hairline text-sm text-ink-secondary cursor-pointer"
                >
                  Cancelar
                </button>
                <button
                  type="submit"
                  disabled={savingConfig}
                  className="h-10 px-5 rounded-xl bg-[#E04400] hover:bg-[#c83b00] text-white text-sm font-semibold inline-flex items-center gap-1.5 cursor-pointer"
                >
                  <Save size={14} />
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
