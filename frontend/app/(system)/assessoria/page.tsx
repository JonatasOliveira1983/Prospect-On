"use client";

import React, { useEffect, useState } from "react";
import {
  ArrowRight,
  Award,
  Check,
  CheckCircle2,
  Copy,
  CreditCard,
  ExternalLink,
  MessageCircle,
  QrCode,
  ShieldCheck,
  Sparkles,
  X,
} from "lucide-react";
import { api } from "../../../lib/api";

const WHATSAPP_NUMBER = "5511939461138";
const WHATSAPP_DISPLAY = "(11) 93946-1138";

interface AssessoriaPackage {
  id: string;
  tier: string;
  name: string;
  price: number;
  price_label: string;
  payment_note: string;
  tagline: string;
  highlight?: boolean;
  deliverables: string[];
}

const DEFAULT_PACKAGES: AssessoriaPackage[] = [
  {
    id: "sicaf_start",
    tier: "START",
    name: "Habilitação SICAF Completa (6 Níveis)",
    price: 497,
    price_label: "R$ 497",
    payment_note: "Pagamento único · Pix, Cartão ou Boleto",
    tagline:
      "Para empresas que querem sair do zero e ficar 100% habilitadas para disputar no Compras.gov.br.",
    deliverables: [
      "Diagnóstico oficial do CNPJ no SICAF + Auditoria dos 6 Níveis no Cofre da Laura",
      "Conferência de todas as certidões (Federal, FGTS, Trabalhista, Estadual, Municipal, Contrato Social e Balanço)",
      "Orientação passo a passo para emissão do e-CPF/e-CNPJ e acesso Gov.br Selo Ouro",
      "Acompanhamento guiado do protocolo dos 6 Níveis até a aprovação no SICAF Digital",
      "Entrega do Raio-X Executivo A4 de Habilitação + Cofre configurado com alertas de validade",
    ],
  },
  {
    id: "mentoria_pro",
    tier: "PRO",
    name: "Mentoria Estratégica & Precificação 2027",
    price: 997,
    price_label: "R$ 997",
    payment_note: "Pagamento único · Pix, Cartão ou Boleto",
    tagline:
      "Para empresas que querem analisar editais reais, precificar sem prejuízo na Reforma 2027 e disputar com método.",
    highlight: true,
    deliverables: [
      "Tudo do pacote START (Habilitação SICAF 6 Níveis) incluído",
      "2 sessões individuais ao vivo (online) de mentoria prática",
      "Análise completa de 1 edital real do seu nicho com Dossiê Executivo A4 (Dr. Li)",
      "Simulação tributária personalizada na Calculadora 2027 (LC 214/2025) com Piso Seguro de Lance (Stop-Loss)",
      "Configuração do Boletim Argos, Mercado Atlas (CATMAT/Preços) e estratégia na Sala Sentinela",
      "Suporte prioritário por 15 dias direto no WhatsApp",
    ],
  },
  {
    id: "assessoria_vip",
    tier: "VIP",
    name: "Operação Licitatória Completa (High-Ticket)",
    price: 19997,
    price_label: "R$ 19.997",
    payment_note: "Pix, Cartão ou Boleto · Atendimento VIP Direto",
    tagline:
      "Para empresas que querem estruturar um setor completo de vendas ao Governo, do edital ao contrato assinado.",
    deliverables: [
      "Implantação 360º completa da operação licitatória (até 3 CNPJs/filiais) com SICAF 6 Níveis e Cofre auditados",
      "Acompanhamento executivo por 90 dias com reuniões semanais de estratégia e gestão do Kanban",
      "Curadoria semanal de oportunidades reais nos portais oficiais filtradas por CNAE, UF e margem alvo",
      "Elaboração assistida de até 10 Dossiês Executivos A4 completos (Ciclo 360º + Reforma 2027 + Stop-Loss)",
      "Apoio estratégico em esclarecimentos, impugnações e recursos (Lei nº 14.133/2021) com o Dr. Li",
      "Plano Enterprise do Prospect-On incluído por 6 meses + linha direta VIP no WhatsApp",
    ],
  },
];

function buildWhatsAppUrl(pkgTitle: string, companyName?: string) {
  const compPart = companyName ? ` pela empresa ${companyName}` : "";
  const msg = `Olá! Vim pelo Prospect-On${compPart} e quero saber mais / contratar o pacote ${pkgTitle}.`;
  return `https://wa.me/${WHATSAPP_NUMBER}?text=${encodeURIComponent(msg)}`;
}

export default function AssessoriaMentoriaPage() {
  const [packages, setPackages] = useState<AssessoriaPackage[]>(DEFAULT_PACKAGES);
  const [activeCompanyName, setActiveCompanyName] = useState("");
  const [selectedPkg, setSelectedPkg] = useState<AssessoriaPackage | null>(null);

  // Checkout Asaas state
  const [billingType, setBillingType] = useState<"PIX" | "CREDIT_CARD" | "BOLETO">("PIX");
  const [name, setName] = useState("");
  const [email, setEmail] = useState("");
  const [cpfCnpj, setCpfCnpj] = useState("");
  const [phone, setPhone] = useState("");
  const [submitting, setSubmitting] = useState(false);
  const [checkoutError, setCheckoutError] = useState("");
  const [checkoutResult, setCheckoutResult] = useState<any>(null);
  const [copiedPix, setCopiedPix] = useState(false);

  useEffect(() => {
    try {
      const raw = localStorage.getItem("currentUser");
      if (raw) {
        const u = JSON.parse(raw);
        if (u?.name) setName(u.name);
        if (u?.email) setEmail(u.email);
      }
    } catch {
      // ignore
    }

    api
      .getAssessoriaPackages()
      .then((r) => (r.ok ? r.json() : null))
      .then((json) => {
        if (json?.items?.length) setPackages(json.items);
      })
      .catch(() => {});

    api
      .getUserCompanies()
      .then((r) => (r.ok ? r.json() : null))
      .then((json) => {
        const list = json?.companies || json?.items || [];
        const active = list.find((c: any) => c.is_active) || list[0];
        if (active) {
          setActiveCompanyName(active.nome_fantasia || active.razao_social || "");
          if (active.cnpj) setCpfCnpj(active.cnpj);
        }
      })
      .catch(() => {});
  }, []);

  const openCheckout = (pkg: AssessoriaPackage) => {
    setSelectedPkg(pkg);
    setCheckoutResult(null);
    setCheckoutError("");
    setCopiedPix(false);
  };

  const handleCheckoutSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!selectedPkg) return;
    setSubmitting(true);
    setCheckoutError("");
    try {
      const res = await api.createAssessoriaCheckout({
        package_id: selectedPkg.id,
        billing_type: billingType,
        name,
        email,
        cpf_cnpj: cpfCnpj,
        phone,
        company_name: activeCompanyName,
      });
      const json = await res.json();
      if (!res.ok) {
        throw new Error(json?.detail || "Não foi possível gerar o pagamento no Asaas.");
      }
      setCheckoutResult(json);
    } catch (err: any) {
      setCheckoutError(err?.message || "Erro ao gerar checkout.");
    } finally {
      setSubmitting(false);
    }
  };

  const handleCopyPix = () => {
    if (!checkoutResult?.pix_copy_paste) return;
    navigator.clipboard.writeText(checkoutResult.pix_copy_paste);
    setCopiedPix(true);
    setTimeout(() => setCopiedPix(false), 2500);
  };

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 py-6 space-y-8">
      {/* 1. HERO CINEMATOGRÁFICO EXCLUSIVO */}
      <section className="relative overflow-hidden rounded-2xl border border-hairline bg-[#0B101B] text-white shadow-2xl min-h-[340px] sm:min-h-[370px] flex flex-col justify-between">
        <img
          src="/banners/tools/banner-assessoria-mentoria.webp"
          alt=""
          aria-hidden="true"
          className="absolute inset-0 w-full h-full object-cover object-right select-none pointer-events-none"
        />
        <div
          aria-hidden="true"
          className="pointer-events-none absolute inset-0 bg-gradient-to-r from-[#0B101B] via-[#0B101B]/92 sm:via-[#0B101B]/82 to-[#0B101B]/35 sm:to-transparent"
        />

        <div className="relative z-10 p-6 sm:p-9 lg:p-10 flex flex-col justify-between h-full gap-6">
          <div className="inline-flex items-center gap-2.5 px-3.5 py-1.5 rounded-full bg-[#0B101B]/80 backdrop-blur-md border border-white/15 self-start">
            <img
              src="/tools/logo-assessoria-mentoria.webp"
              alt="Assessoria & Mentoria · Prospect-On"
              width={24}
              height={24}
              className="w-6 h-6 rounded-md object-cover"
            />
            <span className="text-xs font-semibold uppercase tracking-wider text-amber-300">
              Assessoria &amp; Mentoria · Prospect-On
            </span>
          </div>

          <div className="max-w-2xl space-y-3">
            <h1 className="text-3xl sm:text-4xl font-bold tracking-tight text-white leading-tight">
              Acelere seus resultados com acompanhamento especialista em licitações
            </h1>
            <p className="text-base sm:text-lg text-slate-200 leading-relaxed">
              Do <strong>Credenciamento SICAF (6 Níveis)</strong> à <strong>Precificação na Reforma Tributária 2027</strong> e estruturação completa do seu setor comercial governamental. Contratação direta via Asaas (Pix, Cartão ou Boleto) com atendimento real no WhatsApp.
            </p>
          </div>

          <div className="flex flex-wrap items-center gap-3">
            <a
              href="#pacotes-assessoria"
              className="h-12 px-6 rounded-xl bg-[#E04400] hover:bg-[#c83b00] text-white text-[15px] font-semibold inline-flex items-center gap-2 shadow-lg shadow-[#E04400]/30 transition-colors"
            >
              <span>Ver pacotes e entregáveis</span>
              <ArrowRight size={16} />
            </a>
            <a
              href={buildWhatsAppUrl("Assessoria & Mentoria Prospect-On", activeCompanyName)}
              target="_blank"
              rel="noopener noreferrer"
              className="h-12 px-5 rounded-xl bg-emerald-600 hover:bg-emerald-700 text-white text-[15px] font-semibold inline-flex items-center gap-2 shadow-lg transition-colors"
            >
              <MessageCircle size={17} />
              <span>Falar no WhatsApp {WHATSAPP_DISPLAY}</span>
            </a>
          </div>
        </div>
      </section>

      {/* 2. OS 3 PACOTES COM ENTREGÁVEIS COMPLETOS + CHECKOUT ASAAS */}
      <section id="pacotes-assessoria" className="space-y-5">
        <div className="space-y-1.5">
          <p className="text-xs font-bold uppercase tracking-wider text-brand-ink">
            Escolha o nível ideal para o momento da sua empresa
          </p>
          <h2 className="text-2xl sm:text-3xl font-bold text-ink tracking-tight">
            Pacotes de Assessoria &amp; Mentoria com entregáveis claros
          </h2>
          <p className="text-[15px] sm:text-base text-ink-secondary max-w-3xl">
            Pagamento seguro processado pelo <strong>Asaas</strong> (Pix imediato, Cartão ou Boleto). Assim que confirmar, nosso time aciona você diretamente pelo WhatsApp <strong>{WHATSAPP_DISPLAY}</strong>.
          </p>
        </div>

        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6 items-stretch">
          {packages.map((pkg) => {
            const isVip = pkg.id === "assessoria_vip";
            const isPro = pkg.highlight;
            return (
              <div
                key={pkg.id}
                className={`rounded-2xl p-6 sm:p-7 flex flex-col justify-between space-y-6 transition-all ${
                  isPro
                    ? "border-2 border-[#E04400] bg-elevated shadow-xl"
                    : isVip
                    ? "border-2 border-amber-500/60 bg-gradient-to-b from-[#0B101B] to-[#131B2E] text-white shadow-2xl"
                    : "border border-hairline bg-elevated shadow-sm"
                }`}
              >
                <div className="space-y-5">
                  <div className="flex items-center justify-between gap-2">
                    <span
                      className={`px-3 py-1 rounded-full text-xs font-bold uppercase tracking-wider ${
                        isVip
                          ? "bg-amber-500/20 text-amber-300 border border-amber-400/40"
                          : isPro
                          ? "bg-[#E04400]/15 text-brand-ink border border-[#E04400]/30"
                          : "bg-surface text-ink-secondary border border-hairline"
                      }`}
                    >
                      {pkg.tier}
                    </span>
                    {isPro && (
                      <span className="text-xs font-bold text-brand-ink uppercase">
                        Mais procurado
                      </span>
                    )}
                    {isVip && (
                      <span className="inline-flex items-center gap-1 text-xs font-bold text-amber-300 uppercase">
                        <Award size={14} /> High-Ticket
                      </span>
                    )}
                  </div>

                  <div className="space-y-2">
                    <h3
                      className={`text-xl font-bold leading-snug ${
                        isVip ? "text-white" : "text-ink"
                      }`}
                    >
                      {pkg.name}
                    </h3>
                    <p
                      className={`text-[15px] leading-relaxed ${
                        isVip ? "text-slate-300" : "text-ink-secondary"
                      }`}
                    >
                      {pkg.tagline}
                    </p>
                  </div>

                  <div className="pt-3 border-t border-white/10">
                    <p
                      className={`text-3xl sm:text-4xl font-extrabold tracking-tight ${
                        isVip ? "text-amber-300" : "text-ink"
                      }`}
                    >
                      {pkg.price_label}
                    </p>
                    <p
                      className={`text-xs mt-1 ${
                        isVip ? "text-slate-400" : "text-ink-muted"
                      }`}
                    >
                      {pkg.payment_note}
                    </p>
                  </div>

                  <div className="space-y-2.5 pt-2">
                    <p
                      className={`text-xs font-bold uppercase tracking-wider ${
                        isVip ? "text-amber-300" : "text-ink-muted"
                      }`}
                    >
                      O que você recebe:
                    </p>
                    <ul className="space-y-3 text-[15px]">
                      {pkg.deliverables.map((item, idx) => (
                        <li key={idx} className="flex items-start gap-2.5">
                          <Check
                            size={18}
                            className={`shrink-0 mt-0.5 ${
                              isVip ? "text-amber-400" : "text-emerald-500"
                            }`}
                          />
                          <span
                            className={`leading-snug ${
                              isVip ? "text-slate-200" : "text-ink-secondary"
                            }`}
                          >
                            {item}
                          </span>
                        </li>
                      ))}
                    </ul>
                  </div>
                </div>

                <div className="space-y-2.5 pt-4 border-t border-white/10">
                  <button
                    type="button"
                    onClick={() => openCheckout(pkg)}
                    className={`w-full h-12 px-5 rounded-xl text-[15px] font-semibold inline-flex items-center justify-center gap-2 transition-colors cursor-pointer ${
                      isVip
                        ? "bg-amber-500 hover:bg-amber-400 text-[#0B101B] shadow-lg"
                        : "bg-[#E04400] hover:bg-[#c83b00] text-white shadow-md shadow-[#E04400]/25"
                    }`}
                  >
                    <CreditCard size={17} />
                    <span>Contratar {pkg.tier} ({pkg.price_label})</span>
                  </button>

                  <a
                    href={buildWhatsAppUrl(
                      `${pkg.tier} — ${pkg.name} (${pkg.price_label})`,
                      activeCompanyName
                    )}
                    target="_blank"
                    rel="noopener noreferrer"
                    className={`w-full h-11 px-4 rounded-xl text-sm font-semibold inline-flex items-center justify-center gap-2 transition-colors ${
                      isVip
                        ? "border border-emerald-500/50 bg-emerald-500/15 hover:bg-emerald-500/25 text-emerald-300"
                        : "border border-hairline bg-surface hover:border-emerald-500/40 text-ink"
                    }`}
                  >
                    <MessageCircle size={16} className="text-emerald-500" />
                    <span>Tirar dúvidas no WhatsApp</span>
                  </a>
                </div>
              </div>
            );
          })}
        </div>
      </section>

      {/* GARANTIA & ATENDIMENTO DIRETO */}
      <section className="rounded-2xl border border-hairline bg-elevated p-6 flex flex-col md:flex-row md:items-center justify-between gap-4">
        <div className="flex items-start gap-3.5">
          <span className="w-11 h-11 rounded-xl bg-emerald-500/15 text-emerald-500 flex items-center justify-center shrink-0">
            <ShieldCheck size={22} />
          </span>
          <div className="space-y-1">
            <h3 className="text-base font-bold text-ink">
              Pagamento processado via Asaas · Atendimento humano direto
            </h3>
            <p className="text-[15px] text-ink-secondary">
              Todas as contratações geram fatura oficial Asaas (Pix, Cartão ou Boleto) e iniciam com alinhamento direto pelo WhatsApp <strong>{WHATSAPP_DISPLAY}</strong>.
            </p>
          </div>
        </div>
        <a
          href={buildWhatsAppUrl("Dúvida sobre Assessoria Prospect-On", activeCompanyName)}
          target="_blank"
          rel="noopener noreferrer"
          className="h-11 px-5 rounded-xl bg-emerald-600 hover:bg-emerald-700 text-white text-sm font-semibold inline-flex items-center justify-center gap-2 shrink-0 transition-colors"
        >
          <MessageCircle size={16} />
          <span>Chamar no WhatsApp</span>
        </a>
      </section>

      {/* MODAL CHECKOUT ASAAS REAL (PIX QR CODE / CARTÃO / BOLETO) */}
      {selectedPkg && (
        <div className="fixed inset-0 z-50 bg-black/75 backdrop-blur-sm flex items-center justify-center p-4">
          <div className="w-full max-w-lg rounded-2xl border border-hairline bg-elevated shadow-2xl overflow-hidden max-h-[92vh] flex flex-col">
            <div className="px-6 py-4 border-b border-hairline flex items-center justify-between bg-surface/60">
              <div>
                <p className="text-xs font-bold uppercase tracking-wider text-brand-ink">
                  Checkout Seguro Asaas · {selectedPkg.tier}
                </p>
                <h3 className="text-lg font-bold text-ink">
                  {selectedPkg.name} — {selectedPkg.price_label}
                </h3>
              </div>
              <button
                type="button"
                onClick={() => setSelectedPkg(null)}
                className="w-9 h-9 rounded-lg hover:bg-surface flex items-center justify-center text-ink-muted cursor-pointer"
              >
                <X size={18} />
              </button>
            </div>

            <div className="p-6 overflow-y-auto space-y-5">
              {checkoutResult ? (
                <div className="space-y-5 text-center">
                  <div className="inline-flex items-center gap-2 px-4 py-1.5 rounded-full bg-emerald-500/15 border border-emerald-500/30 text-emerald-500 text-sm font-semibold">
                    <CheckCircle2 size={16} /> Cobrança gerada com sucesso no Asaas!
                  </div>

                  {checkoutResult.pix_qr_code && (
                    <div className="space-y-3">
                      <p className="text-sm text-ink-secondary">
                        Escaneie o QR Code Pix abaixo ou copie o código Pix Copia e Cola:
                      </p>
                      <div className="inline-block p-3 rounded-2xl bg-white border border-hairline shadow">
                        <img
                          src={`data:image/png;base64,${checkoutResult.pix_qr_code}`}
                          alt="QR Code Pix Asaas"
                          className="w-48 h-48 mx-auto"
                        />
                      </div>
                      {checkoutResult.pix_copy_paste && (
                        <button
                          type="button"
                          onClick={handleCopyPix}
                          className="w-full h-11 px-4 rounded-xl bg-surface hover:bg-brand/10 border border-hairline text-ink text-sm font-semibold inline-flex items-center justify-center gap-2 cursor-pointer"
                        >
                          <Copy size={15} />
                          <span>
                            {copiedPix ? "Código Pix copiado!" : "Copiar código Pix Copia e Cola"}
                          </span>
                        </button>
                      )}
                    </div>
                  )}

                  <div className="space-y-2.5 pt-2">
                    {checkoutResult.invoice_url && (
                      <a
                        href={checkoutResult.invoice_url}
                        target="_blank"
                        rel="noopener noreferrer"
                        className="w-full h-12 px-5 rounded-xl bg-[#E04400] hover:bg-[#c83b00] text-white text-[15px] font-semibold inline-flex items-center justify-center gap-2 transition-colors"
                      >
                        <span>Abrir fatura oficial Asaas (Cartão / Pix / Boleto)</span>
                        <ExternalLink size={16} />
                      </a>
                    )}

                    <a
                      href={buildWhatsAppUrl(
                        `Acabei de gerar o pagamento do pacote ${selectedPkg.tier} (${selectedPkg.price_label})`,
                        activeCompanyName
                      )}
                      target="_blank"
                      rel="noopener noreferrer"
                      className="w-full h-11 px-4 rounded-xl bg-emerald-600 hover:bg-emerald-700 text-white text-sm font-semibold inline-flex items-center justify-center gap-2 transition-colors"
                    >
                      <MessageCircle size={16} />
                      <span>Enviar comprovante / falar no WhatsApp {WHATSAPP_DISPLAY}</span>
                    </a>
                  </div>
                </div>
              ) : (
                <form onSubmit={handleCheckoutSubmit} className="space-y-4">
                  {/* Forma de pagamento */}
                  <div className="space-y-1.5">
                    <span className="text-xs font-bold uppercase tracking-wider text-ink-secondary">
                      Forma de pagamento
                    </span>
                    <div className="grid grid-cols-3 gap-2">
                      {(
                        [
                          { id: "PIX", label: "Pix", icon: QrCode },
                          { id: "CREDIT_CARD", label: "Cartão", icon: CreditCard },
                          { id: "BOLETO", label: "Boleto", icon: Sparkles },
                        ] as const
                      ).map((opt) => {
                        const Icon = opt.icon;
                        const active = billingType === opt.id;
                        return (
                          <button
                            key={opt.id}
                            type="button"
                            onClick={() => setBillingType(opt.id)}
                            className={`h-11 rounded-xl border text-sm font-semibold inline-flex items-center justify-center gap-1.5 cursor-pointer transition-colors ${
                              active
                                ? "border-[#E04400] bg-[#E04400]/15 text-brand-ink"
                                : "border-hairline bg-surface text-ink-secondary hover:text-ink"
                            }`}
                          >
                            <Icon size={15} />
                            <span>{opt.label}</span>
                          </button>
                        );
                      })}
                    </div>
                  </div>

                  <label className="space-y-1 block">
                    <span className="text-xs font-semibold text-ink-secondary">
                      Nome completo ou Razão Social
                    </span>
                    <input
                      type="text"
                      required
                      value={name}
                      onChange={(e) => setName(e.target.value)}
                      className="w-full h-11 px-3.5 rounded-xl border border-hairline bg-surface text-ink text-sm"
                      placeholder="Seu nome ou nome da empresa"
                    />
                  </label>

                  <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
                    <label className="space-y-1 block">
                      <span className="text-xs font-semibold text-ink-secondary">E-mail</span>
                      <input
                        type="email"
                        required
                        value={email}
                        onChange={(e) => setEmail(e.target.value)}
                        className="w-full h-11 px-3.5 rounded-xl border border-hairline bg-surface text-ink text-sm"
                        placeholder="voce@empresa.com.br"
                      />
                    </label>
                    <label className="space-y-1 block">
                      <span className="text-xs font-semibold text-ink-secondary">
                        CPF ou CNPJ
                      </span>
                      <input
                        type="text"
                        required
                        value={cpfCnpj}
                        onChange={(e) => setCpfCnpj(e.target.value)}
                        className="w-full h-11 px-3.5 rounded-xl border border-hairline bg-surface text-ink text-sm"
                        placeholder="Somente números"
                      />
                    </label>
                  </div>

                  <label className="space-y-1 block">
                    <span className="text-xs font-semibold text-ink-secondary">
                      WhatsApp com DDD (para iniciar o atendimento)
                    </span>
                    <input
                      type="tel"
                      required
                      value={phone}
                      onChange={(e) => setPhone(e.target.value)}
                      className="w-full h-11 px-3.5 rounded-xl border border-hairline bg-surface text-ink text-sm"
                      placeholder="(11) 99999-9999"
                    />
                  </label>

                  {checkoutError && (
                    <div className="p-3 rounded-xl bg-red-500/10 border border-red-500/30 text-sm text-red-500">
                      {checkoutError}
                    </div>
                  )}

                  <button
                    type="submit"
                    disabled={submitting}
                    className="w-full h-12 rounded-xl bg-[#E04400] hover:bg-[#c83b00] text-white text-[15px] font-semibold inline-flex items-center justify-center gap-2 shadow-lg shadow-[#E04400]/25 transition-colors cursor-pointer disabled:opacity-60"
                  >
                    <span>
                      {submitting
                        ? "Gerando cobrança no Asaas..."
                        : `Gerar pagamento ${selectedPkg.price_label}`}
                    </span>
                    <ArrowRight size={16} />
                  </button>
                </form>
              )}
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
