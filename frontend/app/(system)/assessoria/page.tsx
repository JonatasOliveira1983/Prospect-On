"use client";

import React, { useEffect, useState } from "react";
import {
  ArrowRight,
  Check,
  CheckCircle2,
  Copy,
  CreditCard,
  ExternalLink,
  MessageCircle,
  QrCode,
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
    tagline: "Deixe sua empresa 100% regularizada para disputar no Compras.gov.br.",
    deliverables: [
      "Diagnóstico oficial no SICAF + Auditoria dos 6 Níveis no Cofre da Laura",
      "Conferência de todas as certidões, Contrato Social e Balanço",
      "Orientação para e-CPF/e-CNPJ e acesso Gov.br Selo Ouro",
      "Acompanhamento guiado até a aprovação no SICAF Digital",
      "Raio-X Executivo A4 + alertas automáticos de validade",
    ],
  },
  {
    id: "mentoria_pro",
    tier: "PRO",
    name: "Mentoria Estratégica & Precificação 2027",
    price: 997,
    price_label: "R$ 997",
    payment_note: "Pagamento único · Pix, Cartão ou Boleto",
    tagline: "Analise editais reais, precifique na Reforma 2027 e dispute com método.",
    highlight: true,
    deliverables: [
      "Tudo do pacote START (Habilitação SICAF 6 Níveis) incluído",
      "2 sessões individuais ao vivo (online) com especialista",
      "Análise completa de 1 edital real com Dossiê Executivo A4 (Dr. Li)",
      "Simulação na Calculadora 2027 (LC 214/2025) + Piso Stop-Loss",
      "Configuração de Boletim Argos, Mercado Atlas e Sala Sentinela",
      "Suporte prioritário por 15 dias direto no WhatsApp",
    ],
  },
  {
    id: "assessoria_vip",
    tier: "VIP",
    name: "Operação Licitatória Completa",
    price: 19997,
    price_label: "R$ 19.997",
    payment_note: "Pix, Cartão ou Boleto · Atendimento VIP Direto",
    tagline: "Estruturação completa do setor de licitações do edital ao contrato.",
    deliverables: [
      "Implantação 360º completa (até 3 CNPJs/filiais) com SICAF e Cofre auditados",
      "Acompanhamento executivo por 90 dias com reuniões semanais",
      "Curadoria semanal de oportunidades reais filtradas por CNAE e margem",
      "Até 10 Dossiês Executivos A4 completos (Ciclo 360º + Reforma 2027)",
      "Apoio estratégico em esclarecimentos, impugnações e recursos (Lei 14.133)",
      "Bônus exclusivo: Plano Enterprise (R$ 597/mês) incluído por 6 meses (R$ 3.582 em software) + linha direta VIP no WhatsApp",
    ],
  },
];

function buildWhatsAppUrl(pkgTitle: string, companyName?: string) {
  const compPart = companyName ? ` pela empresa ${companyName}` : "";
  const msg = `Olá! Vim pelo Prospect-On${compPart} e quero informações sobre ${pkgTitle}.`;
  return `https://wa.me/${WHATSAPP_NUMBER}?text=${encodeURIComponent(msg)}`;
}

export default function AssessoriaMentoriaPage() {
  const [packages, setPackages] = useState<AssessoriaPackage[]>(DEFAULT_PACKAGES);
  const [activeCompanyName, setActiveCompanyName] = useState("");
  const [selectedPkg, setSelectedPkg] = useState<AssessoriaPackage | null>(null);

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
      if (!res.ok) throw new Error(json?.detail || "Falha ao gerar cobrança no Asaas.");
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
    <div className="max-w-6xl mx-auto px-4 sm:px-6 py-6 space-y-10">
      {/* BLOCO 1: HERO CINEMATOGRÁFICO LIMPO */}
      <section className="relative overflow-hidden rounded-2xl border border-hairline bg-[#0B101B] text-white min-h-[310px] sm:min-h-[340px] flex flex-col justify-between">
        <img
          src="/banners/tools/banner-assessoria-mentoria.webp"
          alt=""
          aria-hidden="true"
          className="absolute inset-0 w-full h-full object-cover object-right select-none pointer-events-none"
        />
        <div
          aria-hidden="true"
          className="pointer-events-none absolute inset-0 bg-gradient-to-r from-[#0B101B] via-[#0B101B]/92 sm:via-[#0B101B]/82 to-[#0B101B]/30 sm:to-transparent"
        />

        <div className="relative z-10 p-6 sm:p-9 flex flex-col justify-between h-full gap-6">
          <div className="inline-flex items-center gap-2.5 text-xs font-semibold uppercase tracking-wider text-amber-300">
            <img
              src="/tools/logo-assessoria-mentoria.webp"
              alt="Assessoria & Mentoria"
              width={22}
              height={22}
              className="w-5 h-5 rounded object-cover"
            />
            <span>Assessoria &amp; Mentoria · Prospect-On</span>
          </div>

          <div className="max-w-xl space-y-2.5">
            <h1 className="text-3xl sm:text-4xl font-bold tracking-tight text-white leading-tight">
              Acompanhamento especialista do SICAF ao contrato assinado
            </h1>
            <p className="text-[15px] sm:text-base text-slate-300 leading-relaxed">
              Contratação transparente via <strong>Asaas</strong> (Pix, Cartão ou Boleto) com atendimento direto no WhatsApp <strong>{WHATSAPP_DISPLAY}</strong>.
            </p>
          </div>

          <div className="flex flex-wrap items-center gap-3">
            <a
              href="#pacotes"
              className="h-11 px-5 rounded-xl bg-[#E04400] hover:bg-[#c83b00] text-white text-[15px] font-semibold inline-flex items-center gap-2 transition-colors"
            >
              <span>Escolher pacote</span>
              <ArrowRight size={16} />
            </a>
            <a
              href={buildWhatsAppUrl("Assessoria & Mentoria Prospect-On", activeCompanyName)}
              target="_blank"
              rel="noopener noreferrer"
              className="h-11 px-4 rounded-xl bg-white/10 hover:bg-white/15 border border-white/15 text-white text-sm font-medium inline-flex items-center gap-2 transition-colors"
            >
              <MessageCircle size={16} className="text-emerald-400" />
              <span>WhatsApp {WHATSAPP_DISPLAY}</span>
            </a>
          </div>
        </div>
      </section>

      {/* BLOCO 2: GRADE UNIFICADA DOS 3 PACOTES (SEM POLUIÇÃO VISUAL) */}
      <section id="pacotes" className="space-y-4">
        <div>
          <h2 className="text-2xl font-bold text-ink tracking-tight">
            Planos de Assessoria &amp; Mentoria
          </h2>
          <p className="text-[15px] text-ink-secondary mt-0.5">
            Entregáveis claros em cada nível. Início imediato após confirmação do pagamento.
          </p>
        </div>

        <div className="grid grid-cols-1 lg:grid-cols-3 gap-5 items-stretch">
          {packages.map((pkg) => {
            const isPro = Boolean(pkg.highlight);
            const isVip = pkg.id === "assessoria_vip";
            return (
              <div
                key={pkg.id}
                className={`rounded-2xl p-6 sm:p-7 flex flex-col justify-between space-y-6 transition-colors ${
                  isPro
                    ? "border-2 border-[#E04400] bg-elevated shadow-lg"
                    : "border border-hairline bg-elevated"
                }`}
              >
                <div className="space-y-5">
                  <div className="flex items-center justify-between gap-2">
                    <span className="text-xs font-bold uppercase tracking-wider text-brand-ink">
                      {pkg.tier}
                    </span>
                    {isPro && (
                      <span className="text-xs font-semibold text-amber-400">
                        Mais escolhido
                      </span>
                    )}
                    {isVip && (
                      <span className="text-xs font-semibold text-ink-muted">
                        High-Ticket
                      </span>
                    )}
                  </div>

                  <div className="space-y-1.5">
                    <h3 className="text-xl font-bold text-ink leading-snug">{pkg.name}</h3>
                    <p className="text-[15px] text-ink-secondary leading-relaxed">
                      {pkg.tagline}
                    </p>
                  </div>

                  <div className="pt-4 border-t border-hairline">
                    <p className="text-3xl font-extrabold text-ink tabular-nums">
                      {pkg.price_label}
                    </p>
                    <p className="text-xs text-ink-muted mt-1">{pkg.payment_note}</p>
                  </div>

                  <ul className="space-y-2.5 text-[15px] text-ink-secondary pt-2">
                    {pkg.deliverables.map((item, idx) => (
                      <li key={idx} className="flex items-start gap-2.5">
                        <Check size={17} className="text-emerald-500 shrink-0 mt-0.5" />
                        <span className="leading-snug">{item}</span>
                      </li>
                    ))}
                  </ul>
                </div>

                <div className="space-y-2.5 pt-4 border-t border-hairline">
                  <button
                    type="button"
                    onClick={() => openCheckout(pkg)}
                    className={`w-full h-11 px-4 rounded-xl text-[15px] font-semibold inline-flex items-center justify-center gap-2 transition-colors cursor-pointer ${
                      isPro
                        ? "bg-[#E04400] hover:bg-[#c83b00] text-white"
                        : "bg-surface hover:bg-[#E04400] hover:text-white border border-hairline text-ink"
                    }`}
                  >
                    <CreditCard size={16} />
                    <span>Contratar {pkg.tier}</span>
                  </button>

                  <a
                    href={buildWhatsAppUrl(
                      `${pkg.tier} — ${pkg.name} (${pkg.price_label})`,
                      activeCompanyName
                    )}
                    target="_blank"
                    rel="noopener noreferrer"
                    className="w-full h-10 px-4 rounded-xl text-sm font-medium text-ink-secondary hover:text-ink inline-flex items-center justify-center gap-1.5 transition-colors"
                  >
                    <MessageCircle size={15} className="text-emerald-500" />
                    <span>Tirar dúvidas no WhatsApp</span>
                  </a>
                </div>
              </div>
            );
          })}
        </div>
      </section>

      {/* MODAL CHECKOUT ASAAS (PIX QR CODE / CARTÃO / BOLETO) */}
      {selectedPkg && (
        <div className="fixed inset-0 z-50 bg-black/75 backdrop-blur-sm flex items-center justify-center p-4">
          <div className="w-full max-w-lg rounded-2xl border border-hairline bg-elevated shadow-2xl overflow-hidden max-h-[92vh] flex flex-col">
            <div className="px-6 py-4 border-b border-hairline flex items-center justify-between">
              <div>
                <p className="text-xs font-bold uppercase tracking-wider text-brand-ink">
                  Checkout Asaas · {selectedPkg.tier}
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
                  <div className="inline-flex items-center gap-2 text-sm font-semibold text-emerald-500">
                    <CheckCircle2 size={17} /> Cobrança gerada no Asaas
                  </div>

                  {checkoutResult.pix_qr_code && (
                    <div className="space-y-3">
                      <p className="text-sm text-ink-secondary">
                        Escaneie o QR Code Pix abaixo ou copie o código:
                      </p>
                      <div className="inline-block p-3 rounded-2xl bg-white border border-hairline">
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
                          className="w-full h-11 px-4 rounded-xl bg-surface hover:bg-white/10 border border-hairline text-ink text-sm font-semibold inline-flex items-center justify-center gap-2 cursor-pointer"
                        >
                          <Copy size={15} />
                          <span>
                            {copiedPix ? "Pix copiado!" : "Copiar código Pix Copia e Cola"}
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
                        className="w-full h-11 px-5 rounded-xl bg-[#E04400] hover:bg-[#c83b00] text-white text-[15px] font-semibold inline-flex items-center justify-center gap-2 transition-colors"
                      >
                        <span>Abrir fatura oficial Asaas</span>
                        <ExternalLink size={15} />
                      </a>
                    )}

                    <a
                      href={buildWhatsAppUrl(
                        `Acabei de gerar o pagamento do pacote ${selectedPkg.tier} (${selectedPkg.price_label})`,
                        activeCompanyName
                      )}
                      target="_blank"
                      rel="noopener noreferrer"
                      className="w-full h-11 px-4 rounded-xl border border-hairline bg-surface text-ink text-sm font-semibold inline-flex items-center justify-center gap-2"
                    >
                      <MessageCircle size={16} className="text-emerald-500" />
                      <span>Confirmar no WhatsApp {WHATSAPP_DISPLAY}</span>
                    </a>
                  </div>
                </div>
              ) : (
                <form onSubmit={handleCheckoutSubmit} className="space-y-4">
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
                      />
                    </label>
                    <label className="space-y-1 block">
                      <span className="text-xs font-semibold text-ink-secondary">CPF ou CNPJ</span>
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
                      WhatsApp com DDD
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
                    <p className="text-sm text-red-400">{checkoutError}</p>
                  )}

                  <button
                    type="submit"
                    disabled={submitting}
                    className="w-full h-11 rounded-xl bg-[#E04400] hover:bg-[#c83b00] text-white text-[15px] font-semibold inline-flex items-center justify-center gap-2 transition-colors cursor-pointer disabled:opacity-60"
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
