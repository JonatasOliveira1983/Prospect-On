"use client";

import React, { Suspense, useEffect, useState } from "react";
import Link from "next/link";
import { useSearchParams } from "next/navigation";
import {
  ArrowLeft,
  ArrowRight,
  Check,
  CheckCircle2,
  Copy,
  CreditCard,
  ExternalLink,
  FileText,
  Lock,
  QrCode,
  ShieldCheck,
} from "lucide-react";
import ProspectLogo from "../../components/ProspectLogo";
import ProspectLoader from "../../components/ProspectLoader";
import { api } from "../../lib/api";

const CHECKOUT_PLANS: Record<
  string,
  {
    id: string;
    name: string;
    monthly: number;
    yearlyMonthly: number;
    yearlyTotal: number;
    subtitle: string;
    highlights: string[];
  }
> = {
  essencial: {
    id: "essencial",
    name: "Essencial",
    monthly: 147,
    yearlyMonthly: 117,
    yearlyTotal: 1404,
    subtitle: "Para ME e EPP que estão estruturando a participação no PNCP.",
    highlights: [
      "1 empresa (CNPJ) no Cofre da Laura",
      "Oráculo PNCP com busca conversacional e voz",
      "Até 20 Dossiês Executivos A4 completos/mês",
      "Planilha, Kanban e alerta Art. 164",
    ],
  },
  profissional: {
    id: "profissional",
    name: "Profissional",
    monthly: 297,
    yearlyMonthly: 247,
    yearlyTotal: 2964,
    subtitle: "Para empresas que disputam pregões e dispensas toda semana.",
    highlights: [
      "Até 5 empresas (CNPJs) no Cofre Multi-Empresa",
      "Dossiês A4 e Pergunte ao Edital ilimitados (Dr. Li)",
      "Peças Lei 14.133 (Esclarecimento, Impugnação, Recurso)",
      "Mercado Atlas, Sala Sentinela + Stop-Loss e Boletim Diário",
    ],
  },
  enterprise: {
    id: "enterprise",
    name: "Enterprise",
    monthly: 597,
    yearlyMonthly: 497,
    yearlyTotal: 5964,
    subtitle: "Para assessorias de licitação, consórcios e grupos econômicos.",
    highlights: [
      "Empresas (CNPJs) ilimitadas no Cofre Documental",
      "Múltiplos usuários com auditoria administrativa",
      "Conector Chrome para sala de disputa ao vivo",
      "Base OpenViking dedicada + onboarding assistido",
    ],
  },
};

function CheckoutContent() {
  const searchParams = useSearchParams();
  const initialPlan = (searchParams.get("plano") || "profissional").toLowerCase();
  const initialCycle =
    (searchParams.get("ciclo") || "MONTHLY").toUpperCase() === "YEARLY"
      ? "YEARLY"
      : "MONTHLY";

  const [planId, setPlanId] = useState<string>(
    CHECKOUT_PLANS[initialPlan] ? initialPlan : "profissional"
  );
  const [cycle, setCycle] = useState<"MONTHLY" | "YEARLY">(initialCycle);
  const [billingType, setBillingType] = useState<"PIX" | "CREDIT_CARD" | "BOLETO">("PIX");

  const [name, setName] = useState("");
  const [cpfCnpj, setCpfCnpj] = useState("");
  const [email, setEmail] = useState("");
  const [phone, setPhone] = useState("");
  const [password, setPassword] = useState("");

  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState("");
  const [result, setResult] = useState<any>(null);
  const [copiedPix, setCopiedPix] = useState(false);
  const [paymentConfirmed, setPaymentConfirmed] = useState(false);

  const plan = CHECKOUT_PLANS[planId] || CHECKOUT_PLANS.profissional;
  const totalValue = cycle === "YEARLY" ? plan.yearlyTotal : plan.monthly;
  const displayMonthly = cycle === "YEARLY" ? plan.yearlyMonthly : plan.monthly;

  // Polling automático de confirmação de pagamento Pix
  useEffect(() => {
    if (!result?.payment_id || paymentConfirmed) return;
    const interval = setInterval(async () => {
      try {
        const res = await api.getAsaasPaymentStatus(result.payment_id);
        if (res.ok) {
          const data = await res.json();
          if (data.paid) {
            setPaymentConfirmed(true);
            clearInterval(interval);
          }
        }
      } catch {}
    }, 5000);
    return () => clearInterval(interval);
  }, [result?.payment_id, paymentConfirmed]);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError("");
    setSubmitting(true);
    try {
      const res = await api.createAsaasCheckout({
        plan_id: plan.id,
        cycle,
        billing_type: billingType,
        name: name.trim(),
        email: email.trim().toLowerCase(),
        cpf_cnpj: cpfCnpj.trim(),
        phone: phone.trim(),
        password: password.trim(),
      });
      const data = await res.json().catch(() => ({}));
      if (!res.ok) {
        throw new Error(data.detail || "Não foi possível gerar a cobrança no Asaas.");
      }
      setResult(data);
    } catch (err: any) {
      setError(err?.message || "Erro de conexão ao iniciar o checkout.");
    } finally {
      setSubmitting(false);
    }
  };

  const handleCopyPix = async () => {
    if (!result?.pix_copy_paste) return;
    try {
      await navigator.clipboard.writeText(result.pix_copy_paste);
      setCopiedPix(true);
      setTimeout(() => setCopiedPix(false), 2500);
    } catch {}
  };

  return (
    <div className="min-h-screen bg-canvas text-ink flex flex-col">
      <header className="border-b border-hairline bg-surface/90 backdrop-blur-md sticky top-0 z-30">
        <div className="max-w-6xl mx-auto px-4 sm:px-6 h-16 flex items-center justify-between gap-4">
          <Link href="/" className="inline-flex items-center gap-3">
            <ProspectLogo height={26} />
          </Link>
          <div className="flex items-center gap-3">
            <span className="hidden sm:inline-flex items-center gap-1.5 text-xs text-ink-muted">
              <Lock size={13} className="text-[var(--status-success)]" />
              Ambiente seguro · Asaas
            </span>
            <Link
              href="/#planos"
              className="h-9 px-3 rounded-lg bg-elevated hover:bg-canvas border border-hairline text-xs font-medium text-ink inline-flex items-center gap-1.5"
            >
              <ArrowLeft size={14} />
              <span>Voltar aos planos</span>
            </Link>
          </div>
        </div>
      </header>

      <main className="flex-1 max-w-6xl w-full mx-auto px-4 sm:px-6 py-10 grid grid-cols-1 lg:grid-cols-12 gap-8 items-start">
        {/* Coluna Esquerda: Resumo do Plano */}
        <div className="lg:col-span-5 space-y-5">
          <div className="bg-elevated border border-hairline rounded-2xl p-6 space-y-5 shadow-sm">
            <div className="space-y-2">
              <p className="text-xs font-medium text-brand-ink">Escolha seu plano</p>
              <div className="grid grid-cols-3 gap-1.5 p-1 rounded-xl bg-surface border border-hairline">
                {Object.values(CHECKOUT_PLANS).map((p) => (
                  <button
                    key={p.id}
                    type="button"
                    disabled={Boolean(result)}
                    onClick={() => setPlanId(p.id)}
                    className={`h-8 rounded-lg text-xs font-medium transition-colors cursor-pointer disabled:opacity-60 ${
                      planId === p.id
                        ? "bg-brand text-white shadow-sm"
                        : "text-ink-secondary hover:text-ink"
                    }`}
                  >
                    {p.name}
                  </button>
                ))}
              </div>
            </div>

            <div className="flex items-center justify-between gap-2 p-1 rounded-xl bg-surface border border-hairline">
              <button
                type="button"
                disabled={Boolean(result)}
                onClick={() => setCycle("MONTHLY")}
                className={`flex-1 h-8 rounded-lg text-xs font-medium transition-colors cursor-pointer disabled:opacity-60 ${
                  cycle === "MONTHLY"
                    ? "bg-elevated text-ink border border-hairline shadow-sm"
                    : "text-ink-muted hover:text-ink"
                }`}
              >
                Mensal
              </button>
              <button
                type="button"
                disabled={Boolean(result)}
                onClick={() => setCycle("YEARLY")}
                className={`flex-1 h-8 rounded-lg text-xs font-medium transition-colors cursor-pointer disabled:opacity-60 ${
                  cycle === "YEARLY"
                    ? "bg-elevated text-ink border border-hairline shadow-sm"
                    : "text-ink-muted hover:text-ink"
                }`}
              >
                Anual (até 20% OFF)
              </button>
            </div>

            <div className="pt-2 border-t border-hairline space-y-1">
              <div className="flex items-baseline gap-1.5">
                <span className="text-3xl font-bold text-ink tabular-nums">
                  R$ {displayMonthly}
                </span>
                <span className="text-xs text-ink-muted">/mês</span>
              </div>
              {cycle === "YEARLY" ? (
                <p className="text-xs text-[var(--status-success)] font-medium">
                  Cobrança anual única de R$ {totalValue.toLocaleString("pt-BR")},00
                </p>
              ) : (
                <p className="text-xs text-ink-muted">
                  Assinatura mensal recorrente sem fidelidade
                </p>
              )}
              <p className="text-xs text-ink-secondary pt-1">{plan.subtitle}</p>
            </div>

            <ul className="space-y-2.5 pt-3 border-t border-hairline text-xs text-ink-secondary">
              {plan.highlights.map((item) => (
                <li key={item} className="flex items-start gap-2">
                  <Check
                    size={15}
                    className="text-[var(--status-success)] shrink-0 mt-0.5"
                  />
                  <span>{item}</span>
                </li>
              ))}
            </ul>
          </div>

          <div className="rounded-xl bg-surface border border-hairline p-4 flex items-start gap-3 text-xs text-ink-secondary">
            <ShieldCheck size={18} className="text-brand-ink shrink-0 mt-0.5" />
            <p className="leading-relaxed">
              Pagamento processado diretamente pelo <strong>Asaas</strong> com criptografia ponta a ponta. Assim que o pagamento é confirmado, seu acesso é liberado automaticamente.
            </p>
          </div>
        </div>

        {/* Coluna Direita: Formulário ou Pagamento Gerado */}
        <div className="lg:col-span-7">
          {!result ? (
            <form
              onSubmit={handleSubmit}
              className="bg-elevated border border-hairline rounded-2xl p-6 sm:p-8 shadow-sm space-y-5"
            >
              <div>
                <h1 className="text-xl font-semibold text-ink">
                  Finalizar assinatura · Plano {plan.name}
                </h1>
                <p className="text-xs text-ink-muted mt-1">
                  Preencha seus dados para gerar a cobrança segura no Asaas e criar seu acesso.
                </p>
              </div>

              {error && (
                <div className="p-3 rounded-xl bg-[var(--status-danger-bg)] border border-[var(--status-danger)]/30 text-[var(--status-danger)] text-xs font-medium">
                  {error}
                </div>
              )}

              <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
                <div className="space-y-1">
                  <label className="text-xs font-medium text-ink-secondary">
                    Nome completo ou Razão Social *
                  </label>
                  <input
                    type="text"
                    required
                    value={name}
                    onChange={(e) => setName(e.target.value)}
                    placeholder="Ex: Base Forte Engenharia Ltda"
                    className="w-full h-10 px-3 rounded-lg bg-canvas border border-hairline-strong text-sm text-ink outline-none focus:border-brand"
                  />
                </div>

                <div className="space-y-1">
                  <label className="text-xs font-medium text-ink-secondary">
                    CPF ou CNPJ *
                  </label>
                  <input
                    type="text"
                    required
                    value={cpfCnpj}
                    onChange={(e) => setCpfCnpj(e.target.value)}
                    placeholder="00.000.000/0001-00"
                    className="w-full h-10 px-3 rounded-lg bg-canvas border border-hairline-strong text-sm text-ink outline-none focus:border-brand tabular-nums"
                  />
                </div>
              </div>

              <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
                <div className="space-y-1">
                  <label className="text-xs font-medium text-ink-secondary">
                    E-mail de acesso *
                  </label>
                  <input
                    type="email"
                    required
                    value={email}
                    onChange={(e) => setEmail(e.target.value)}
                    placeholder="voce@empresa.com.br"
                    className="w-full h-10 px-3 rounded-lg bg-canvas border border-hairline-strong text-sm text-ink outline-none focus:border-brand"
                  />
                </div>

                <div className="space-y-1">
                  <label className="text-xs font-medium text-ink-secondary">
                    WhatsApp
                  </label>
                  <input
                    type="text"
                    value={phone}
                    onChange={(e) => setPhone(e.target.value)}
                    placeholder="(11) 99999-9999"
                    className="w-full h-10 px-3 rounded-lg bg-canvas border border-hairline-strong text-sm text-ink outline-none focus:border-brand tabular-nums"
                  />
                </div>
              </div>

              <div className="space-y-1">
                <label className="text-xs font-medium text-ink-secondary">
                  Crie sua senha de acesso ao Prospect-On *
                </label>
                <input
                  type="password"
                  required
                  minLength={4}
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                  placeholder="Mínimo 4 caracteres"
                  className="w-full h-10 px-3 rounded-lg bg-canvas border border-hairline-strong text-sm text-ink outline-none focus:border-brand"
                />
              </div>

              {/* Forma de pagamento */}
              <div className="space-y-2 pt-2">
                <label className="text-xs font-medium text-ink-secondary">
                  Forma de pagamento
                </label>
                <div className="grid grid-cols-3 gap-2.5">
                  {[
                    { id: "PIX" as const, label: "Pix", icon: QrCode, desc: "Imediato" },
                    { id: "CREDIT_CARD" as const, label: "Cartão", icon: CreditCard, desc: "Recorrente" },
                    { id: "BOLETO" as const, label: "Boleto", icon: FileText, desc: "Bancário" },
                  ].map((m) => {
                    const Icon = m.icon;
                    const active = billingType === m.id;
                    return (
                      <button
                        key={m.id}
                        type="button"
                        onClick={() => setBillingType(m.id)}
                        className={`p-3 rounded-xl border text-left transition-all cursor-pointer ${
                          active
                            ? "border-brand bg-brand/10 text-ink shadow-sm"
                            : "border-hairline bg-surface text-ink-secondary hover:border-hairline-strong"
                        }`}
                      >
                        <Icon size={18} className={active ? "text-brand-ink" : "text-ink-muted"} />
                        <p className="text-xs font-semibold mt-1.5">{m.label}</p>
                        <p className="text-[10px] text-ink-muted">{m.desc}</p>
                      </button>
                    );
                  })}
                </div>
              </div>

              <button
                type="submit"
                disabled={submitting}
                className="w-full h-12 rounded-xl bg-brand hover:bg-brand-hover text-white text-sm font-semibold inline-flex items-center justify-center gap-2 cursor-pointer disabled:opacity-60 transition-colors shadow-lg"
              >
                <span>
                  {submitting
                    ? "Gerando cobrança segura no Asaas..."
                    : `Continuar para pagamento · R$ ${totalValue.toLocaleString("pt-BR")},00`}
                </span>
                <ArrowRight size={16} />
              </button>
            </form>
          ) : (
            <div className="bg-elevated border border-hairline rounded-2xl p-6 sm:p-8 shadow-sm space-y-6">
              {paymentConfirmed ? (
                <div className="text-center space-y-4 py-6">
                  <div className="w-14 h-14 rounded-full bg-[var(--status-success-bg)] text-[var(--status-success)] flex items-center justify-center mx-auto">
                    <CheckCircle2 size={30} />
                  </div>
                  <h2 className="text-xl font-semibold text-ink">
                    Pagamento confirmado!
                  </h2>
                  <p className="text-sm text-ink-secondary max-w-md mx-auto">
                    Sua assinatura do plano <strong>{plan.name}</strong> está ativa. Clique abaixo para acessar o Prospect-On com seu e-mail e senha.
                  </p>
                  <Link
                    href="/login"
                    className="h-11 px-6 rounded-xl bg-brand hover:bg-brand-hover text-white text-sm font-semibold inline-flex items-center gap-2"
                  >
                    <span>Acessar o Prospect-On agora</span>
                    <ArrowRight size={16} />
                  </Link>
                </div>
              ) : (
                <>
                  <div className="flex items-start justify-between gap-3">
                    <div>
                      <span className="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-full bg-amber-500/15 text-amber-500 text-[11px] font-semibold">
                        Aguardando pagamento
                      </span>
                      <h2 className="text-lg font-semibold text-ink mt-2">
                        Cobrança gerada · R$ {totalValue.toLocaleString("pt-BR")},00
                      </h2>
                      <p className="text-xs text-ink-muted">
                        Plano {plan.name} ({cycle === "YEARLY" ? "Anual" : "Mensal"})
                      </p>
                    </div>
                  </div>

                  {result.pix_qr_code && (
                    <div className="flex flex-col items-center gap-4 p-5 rounded-xl bg-surface border border-hairline">
                      <img
                        src={`data:image/png;base64,${result.pix_qr_code}`}
                        alt="QR Code Pix Asaas"
                        className="w-48 h-48 rounded-lg bg-white p-2 border border-hairline"
                      />
                      {result.pix_copy_paste && (
                        <div className="w-full space-y-2">
                          <p className="text-xs font-medium text-ink text-center">
                            Pix Copia e Cola
                          </p>
                          <div className="flex gap-2">
                            <input
                              type="text"
                              readOnly
                              value={result.pix_copy_paste}
                              className="flex-1 h-10 px-3 rounded-lg bg-canvas border border-hairline text-[11px] font-mono text-ink-secondary"
                            />
                            <button
                              type="button"
                              onClick={handleCopyPix}
                              className="h-10 px-4 rounded-lg bg-brand hover:bg-brand-hover text-white text-xs font-semibold inline-flex items-center gap-1.5 cursor-pointer shrink-0"
                            >
                              <Copy size={14} />
                              <span>{copiedPix ? "Copiado!" : "Copiar"}</span>
                            </button>
                          </div>
                        </div>
                      )}
                      <p className="text-[11px] text-ink-muted text-center">
                        Esta tela verifica a confirmação do Pix automaticamente a cada 5 segundos.
                      </p>
                    </div>
                  )}

                  <div className="flex flex-wrap gap-3">
                    {result.invoice_url && (
                      <a
                        href={result.invoice_url}
                        target="_blank"
                        rel="noopener noreferrer"
                        className="flex-1 h-11 px-5 rounded-xl bg-brand hover:bg-brand-hover text-white text-xs font-semibold inline-flex items-center justify-center gap-2"
                      >
                        <span>
                          {billingType === "CREDIT_CARD"
                            ? "Pagar com Cartão no Asaas"
                            : billingType === "BOLETO"
                            ? "Abrir Boleto no Asaas"
                            : "Abrir fatura completa no Asaas"}
                        </span>
                        <ExternalLink size={14} />
                      </a>
                    )}
                    <Link
                      href="/login"
                      className="h-11 px-5 rounded-xl bg-surface hover:bg-canvas border border-hairline text-xs font-medium text-ink inline-flex items-center justify-center"
                    >
                      Ir para o Login
                    </Link>
                  </div>
                </>
              )}
            </div>
          )}
        </div>
      </main>
    </div>
  );
}

export default function CheckoutPage() {
  return (
    <Suspense
      fallback={
        <ProspectLoader
          label="Preparando checkout seguro"
          sublabel="Conectando ao Asaas Pagamentos"
        />
      }
    >
      <CheckoutContent />
    </Suspense>
  );
}
