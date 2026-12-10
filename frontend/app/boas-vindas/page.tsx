"use client";

import React, { useMemo, useState } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import {
  ArrowLeft,
  ArrowRight,
  Bell,
  Building2,
  Check,
  CheckCircle2,
  Compass,
  Eye,
  EyeOff,
  FileText,
  Kanban,
  Lock,
  MapPin,
  Radio,
  ShieldCheck,
  Sparkles,
  TrendingUp,
} from "lucide-react";
import ProspectLogo from "../../components/ProspectLogo";
import { api } from "../../lib/api";

const WIZARD_STEPS = [
  { id: "perfil", num: "01", title: "Perfil de atuação", desc: "Segmento e UFs no PNCP" },
  { id: "liberados", num: "02", title: "15 dias liberados", desc: "4 módulos ativos hoje" },
  { id: "avancados", num: "03", title: "Recursos pagos", desc: "Planos a partir de R$ 147" },
  { id: "acesso", num: "04", title: "Liberar acesso", desc: "Criar conta sem cartão" },
];

const SEGMENT_SUGGESTIONS = [
  "Obras e Engenharia",
  "Pintura e Manutenção Predial",
  "TI, Redes e Telecom",
  "Limpeza e Facilities",
  "Fornecimento de Materiais",
];

const UF_OPTIONS = ["BRASIL", "SP", "RJ", "MG", "PR", "SC", "RS", "BA", "GO", "DF"];

const TRIAL_MODULES = [
  {
    id: "captacao",
    title: "Oráculo PNCP + Portal (Argos)",
    desc: "Busca por texto ou voz em editais oficiais com alerta automático de prazo Art. 164.",
    icon: Compass,
  },
  {
    id: "cofre",
    title: "Cofre Multi-Empresa (Laura)",
    desc: "Puxa dados pelo CNPJ, lê certidões e atestados em PDF e avisa sobre vencimentos.",
    icon: Building2,
  },
  {
    id: "dr_li",
    title: "Dr. Li · Dossiê A4 & Edital",
    desc: "Pergunte ao edital com citação da página exata e gere Dossiês Executivos A4.",
    icon: FileText,
  },
  {
    id: "kanban",
    title: "Planilha & Funil Kanban",
    desc: "Organize cada disputa do edital ao envio da proposta em um funil isolado da sua conta.",
    icon: Kanban,
  },
];

const PAID_MODULES = [
  {
    id: "disputa",
    title: "Sala de Disputa & Stop-Loss",
    desc: "Módulo em evolução para acompanhamento de lances com trava de margem mínima.",
    icon: Radio,
  },
  {
    id: "boletim",
    title: "Boletim Diário por CNAE",
    desc: "Envio automático diário de oportunidades aderentes ao perfil da empresa.",
    icon: Bell,
  },
  {
    id: "mercado",
    title: "Mercado & Benchmark CATMAT",
    desc: "Histórico de preços praticados no PNCP com remoção de valores atípicos.",
    icon: TrendingUp,
  },
];

function formatDateBr(isoStr?: string) {
  const dt = isoStr ? new Date(isoStr) : new Date(Date.now() + 15 * 86400000);
  if (Number.isNaN(dt.getTime())) return "em 15 dias";
  return `${String(dt.getDate()).padStart(2, "0")}/${String(dt.getMonth() + 1).padStart(2, "0")}`;
}

export default function BoasVindasPage() {
  const router = useRouter();
  const [step, setStep] = useState(0);
  const [done, setDone] = useState(false);

  // Passo 1: Pré-configuração real do Oráculo PNCP
  const [niche, setNiche] = useState("");
  const [selectedUfs, setSelectedUfs] = useState<string[]>(["SP"]);
  const [cnpj, setCnpj] = useState("");

  // Passo 2: Foco prioritário dentro dos módulos já ativos
  const [focusModules, setFocusModules] = useState<string[]>([
    "captacao",
    "cofre",
    "dr_li",
    "kanban",
  ]);

  // Passo 4: Cadastro da conta
  const [name, setName] = useState("");
  const [email, setEmail] = useState("");
  const [phone, setPhone] = useState("");
  const [password, setPassword] = useState("");
  const [confirmPassword, setConfirmPassword] = useState("");
  const [showPassword, setShowPassword] = useState(false);
  const [showConfirmPassword, setShowConfirmPassword] = useState(false);
  const [lgpdAccepted, setLgpdAccepted] = useState(false);
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState("");
  const [createdUser, setCreatedUser] = useState<any>(null);

  const passwordRules = useMemo(() => {
    const p = password || "";
    return {
      minLen: p.length >= 8,
      upper: /[A-Z]/.test(p),
      lower: /[a-z]/.test(p),
      number: /[0-9]/.test(p),
      special: /[^A-Za-z0-9]/.test(p),
      matches: p.length > 0 && p === confirmPassword,
    };
  }, [password, confirmPassword]);

  const isPasswordValid =
    passwordRules.minLen &&
    passwordRules.upper &&
    passwordRules.lower &&
    passwordRules.number &&
    passwordRules.special &&
    passwordRules.matches;

  const toggleUf = (uf: string) => {
    if (uf === "BRASIL") {
      setSelectedUfs(["BRASIL"]);
      return;
    }
    setSelectedUfs((prev) => {
      const withoutBr = prev.filter((u) => u !== "BRASIL");
      if (withoutBr.includes(uf)) {
        const next = withoutBr.filter((u) => u !== uf);
        return next.length > 0 ? next : ["BRASIL"];
      }
      return [...withoutBr, uf];
    });
  };

  const toggleFocusModule = (id: string) => {
    setFocusModules((prev) =>
      prev.includes(id) ? prev.filter((x) => x !== id) : [...prev, id]
    );
  };

  const handleFinish = async (e: React.FormEvent) => {
    e.preventDefault();
    setError("");
    if (!name.trim() || !email.trim() || !password.trim()) {
      setError("Preencha o nome da empresa/responsável, e-mail e senha.");
      return;
    }
    if (!isPasswordValid) {
      setError(
        "Crie uma senha forte com no mínimo 8 caracteres (maiúscula, minúscula, número e caractere especial) e confirme corretamente."
      );
      return;
    }
    if (!lgpdAccepted) {
      setError("Confirme o aceite da Política de Privacidade e dos Termos de Uso (LGPD) para continuar.");
      return;
    }
    setSubmitting(true);
    try {
      const res = await api.register({
        name: name.trim(),
        email: email.trim().toLowerCase(),
        phone: phone.trim(),
        document: cnpj.trim(),
        password: password.trim(),
        selected_tools: focusModules,
        auto_trial_15d: true,
        lgpd_accepted: true,
      });
      const data = await res.json();
      if (!res.ok) {
        setError(data?.detail || "Não foi possível criar sua conta gratuita.");
        return;
      }
      if (data?.token) {
        localStorage.setItem("authToken", data.token);
      }
      if (data?.user) {
        localStorage.setItem("currentUser", JSON.stringify(data.user));
        window.dispatchEvent(new Event("userprofilechange"));
        setCreatedUser(data.user);

        // Salva a pré-configuração real do Oráculo PNCP (segmento + UFs + CNPJ)
        try {
          await api.savePersonalization({
            company_name: name.trim(),
            niche: niche.trim(),
            cnpj: cnpj.trim(),
            target_ufs: selectedUfs.join(","),
          });
        } catch {
          // Não bloqueia o fluxo se personalização falhar
        }
      }
      setDone(true);
    } catch {
      setError("Erro de conexão ao ativar seu teste gratuito.");
    } finally {
      setSubmitting(false);
    }
  };

  const expiresLabel = useMemo(
    () => formatDateBr(createdUser?.trial_expires_at),
    [createdUser]
  );

  return (
    <div className="min-h-screen bg-canvas text-ink flex flex-col">
      {/* Header Prospect-On */}
      <header className="border-b border-hairline bg-surface/90 backdrop-blur sticky top-0 z-30">
        <div className="max-w-6xl mx-auto px-4 sm:px-6 h-16 flex items-center justify-between gap-4">
          <Link href="/" className="inline-flex items-center">
            <ProspectLogo height={28} />
          </Link>
          <div className="flex items-center gap-3 text-xs">
            <span className="hidden sm:inline-flex items-center gap-1.5 px-2.5 py-1 rounded-full bg-brand/10 text-brand-ink font-medium">
              <Sparkles size={13} />
              15 dias gratuitos · Sem cartão
            </span>
            <Link
              href="/login"
              className="px-3 py-1.5 rounded-lg border border-hairline bg-surface hover:bg-elevated text-ink-secondary hover:text-ink transition-colors"
            >
              Já tenho conta
            </Link>
          </div>
        </div>
      </header>

      <main className="flex-1 max-w-6xl w-full mx-auto px-4 sm:px-6 py-8 sm:py-12 flex items-center">
        {done ? (
          <div className="w-full max-w-xl mx-auto rounded-2xl border border-hairline bg-elevated p-8 shadow-xl space-y-6">
            <div className="space-y-2">
              <span className="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-full bg-emerald-500/15 text-emerald-600 dark:text-emerald-300 text-xs font-semibold">
                <CheckCircle2 size={14} />
                Ambiente configurado com sucesso
              </span>
              <h1 className="text-2xl sm:text-3xl font-semibold text-ink">
                Seus 15 dias gratuitos já estão liberados.
              </h1>
              <p className="text-sm text-ink-secondary">
                Acesso ativo até <strong className="text-ink">{expiresLabel}</strong> para{" "}
                <strong className="text-ink">{createdUser?.email || email}</strong>.
              </p>
            </div>

            <div className="rounded-xl border border-hairline bg-surface p-4 text-xs space-y-1.5 text-ink-secondary">
              <p className="font-semibold text-ink">Configuração inicial salva:</p>
              <p>
                Segmento: <strong className="text-ink">{niche.trim() || "Geral PNCP"}</strong>
              </p>
              <p>
                Estados monitorados:{" "}
                <strong className="text-ink">{selectedUfs.join(", ")}</strong>
              </p>
              <p>
                Memórias e evolução diária: <strong className="text-ink">ativadas no seu painel</strong>
              </p>
            </div>

            <button
              type="button"
              onClick={() => router.push("/painel")}
              className="w-full h-12 rounded-lg bg-brand hover:bg-brand-hover text-white text-sm font-semibold inline-flex items-center justify-center gap-2 transition-colors cursor-pointer"
            >
              <span>Acessar Painel Principal</span>
              <ArrowRight size={16} />
            </button>

            <p className="text-[11px] text-center text-ink-muted">
              Planos a partir de R$ 147/mês disponíveis dentro da plataforma quando quiser fazer upgrade.
            </p>
          </div>
        ) : (
          <div className="w-full grid grid-cols-1 lg:grid-cols-12 gap-8 items-start">
            {/* Coluna esquerda: Etapas verticais do Assistente Prospect-On */}
            <aside className="lg:col-span-4 rounded-2xl border border-hairline bg-surface p-6 space-y-6">
              <div className="space-y-1">
                <p className="text-xs font-semibold text-brand-ink">
                  Configuração da conta gratuita
                </p>
                <h2 className="text-lg font-semibold text-ink">
                  Prepare seu painel em 4 passos
                </h2>
              </div>

              <div className="space-y-2.5">
                {WIZARD_STEPS.map((st, idx) => {
                  const active = idx === step;
                  const completed = idx < step;
                  return (
                    <button
                      key={st.id}
                      type="button"
                      onClick={() => setStep(idx)}
                      className={`w-full text-left p-3 rounded-xl border transition-colors flex items-center gap-3 cursor-pointer ${
                        active
                          ? "border-brand bg-brand/10"
                          : completed
                          ? "border-hairline bg-elevated/70"
                          : "border-transparent hover:bg-elevated/40"
                      }`}
                    >
                      <span
                        className={`w-7 h-7 rounded-lg text-xs font-semibold flex items-center justify-center shrink-0 ${
                          active
                            ? "bg-brand text-white"
                            : completed
                            ? "bg-emerald-500/15 text-emerald-600 dark:text-emerald-300"
                            : "bg-elevated text-ink-muted border border-hairline"
                        }`}
                      >
                        {completed ? <Check size={13} /> : st.num}
                      </span>
                      <div className="min-w-0">
                        <p className={`text-xs font-semibold truncate ${active ? "text-ink" : "text-ink-secondary"}`}>
                          {st.title}
                        </p>
                        <p className="text-[11px] text-ink-muted truncate">{st.desc}</p>
                      </div>
                    </button>
                  );
                })}
              </div>

              <div className="pt-4 border-t border-hairline text-[11px] text-ink-muted space-y-1">
                <p className="font-medium text-ink">Resumo do ambiente:</p>
                <p>UFs: {selectedUfs.join(", ")}</p>
                {niche.trim() && <p className="truncate">Segmento: {niche.trim()}</p>}
                <p>Planos a partir de R$ 147/mês após os 15 dias.</p>
              </div>
            </aside>

            {/* Coluna direita: Conteúdo interativo da etapa */}
            <section className="lg:col-span-8 rounded-2xl border border-hairline bg-elevated p-6 sm:p-8 shadow-xl space-y-6">
              {step === 0 && (
                <div className="space-y-6">
                  <div className="space-y-1.5">
                    <span className="text-xs font-semibold text-brand-ink">Passo 01 de 04</span>
                    <h1 className="text-2xl font-semibold text-ink">
                      Qual tipo de licitação sua empresa busca?
                    </h1>
                    <p className="text-xs sm:text-sm text-ink-secondary">
                      Essas preferências já deixam o Oráculo PNCP pré-configurado quando você entrar no seu teste de 15 dias.
                    </p>
                  </div>

                  <div className="space-y-3">
                    <label className="block text-xs font-medium text-ink-secondary">
                      Objeto ou segmento de atuação
                    </label>
                    <input
                      type="text"
                      value={niche}
                      onChange={(e) => setNiche(e.target.value)}
                      placeholder="Ex.: Pintura predial, elétrica, TI ou fornecimento de materiais"
                      className="w-full h-11 px-3.5 rounded-lg border border-hairline-strong bg-surface text-sm text-ink"
                    />
                    <div className="flex flex-wrap gap-1.5">
                      {SEGMENT_SUGGESTIONS.map((seg) => (
                        <button
                          key={seg}
                          type="button"
                          onClick={() => setNiche(seg)}
                          className={`px-2.5 py-1 rounded-md text-[11px] border transition-colors cursor-pointer ${
                            niche === seg
                              ? "border-brand bg-brand/10 text-brand-ink font-medium"
                              : "border-hairline bg-surface text-ink-secondary hover:text-ink"
                          }`}
                        >
                          {seg}
                        </button>
                      ))}
                    </div>
                  </div>

                  <div className="space-y-2.5">
                    <label className="inline-flex items-center gap-1.5 text-xs font-medium text-ink-secondary">
                      <MapPin size={13} className="text-brand-ink" />
                      Estados (UFs) de interesse
                    </label>
                    <div className="flex flex-wrap gap-2">
                      {UF_OPTIONS.map((uf) => {
                        const active = selectedUfs.includes(uf);
                        return (
                          <button
                            key={uf}
                            type="button"
                            onClick={() => toggleUf(uf)}
                            className={`h-8 px-3 rounded-lg text-xs font-medium border transition-colors cursor-pointer ${
                              active
                                ? "bg-brand text-white border-brand"
                                : "bg-surface border-hairline text-ink-secondary hover:text-ink"
                            }`}
                          >
                            {uf}
                          </button>
                        );
                      })}
                    </div>
                  </div>

                  <div className="space-y-1.5">
                    <label className="block text-xs font-medium text-ink-secondary">
                      CNPJ da empresa (opcional — agiliza o Cofre da Laura)
                    </label>
                    <input
                      type="text"
                      value={cnpj}
                      onChange={(e) => setCnpj(e.target.value)}
                      placeholder="00.000.000/0001-00"
                      className="w-full sm:w-72 h-10 px-3 rounded-lg border border-hairline-strong bg-surface text-sm text-ink"
                    />
                  </div>
                </div>
              )}

              {step === 1 && (
                <div className="space-y-6">
                  <div className="space-y-1.5">
                    <span className="text-xs font-semibold text-brand-ink">Passo 02 de 04</span>
                    <h1 className="text-2xl font-semibold text-ink">
                      O que você já usa grátis por 15 dias
                    </h1>
                    <p className="text-xs sm:text-sm text-ink-secondary">
                      Todos os 4 módulos operacionais abaixo já estão ativos no Prospect-On e liberados no seu teste gratuito.
                    </p>
                  </div>

                  <div className="grid grid-cols-1 sm:grid-cols-2 gap-3.5">
                    {TRIAL_MODULES.map((mod) => {
                      const Icon = mod.icon;
                      const checked = focusModules.includes(mod.id);
                      return (
                        <button
                          key={mod.id}
                          type="button"
                          onClick={() => toggleFocusModule(mod.id)}
                          className={`text-left p-4 rounded-xl border transition-colors space-y-2 cursor-pointer ${
                            checked
                              ? "border-brand/50 bg-surface"
                              : "border-hairline bg-surface/50 opacity-75"
                          }`}
                        >
                          <div className="flex items-center justify-between">
                            <div className="w-8 h-8 rounded-lg bg-brand/10 text-brand-ink flex items-center justify-center">
                              <Icon size={16} />
                            </div>
                            <span className="text-[11px] font-medium px-2 py-0.5 rounded-full bg-emerald-500/15 text-emerald-600 dark:text-emerald-300">
                              {checked ? "Incluído" : "Opcional"}
                            </span>
                          </div>
                          <p className="text-sm font-semibold text-ink">{mod.title}</p>
                          <p className="text-xs text-ink-secondary leading-relaxed">{mod.desc}</p>
                        </button>
                      );
                    })}
                  </div>
                </div>
              )}

              {step === 2 && (
                <div className="space-y-6">
                  <div className="space-y-1.5">
                    <span className="text-xs font-semibold text-brand-ink">Passo 03 de 04</span>
                    <h1 className="text-2xl font-semibold text-ink">
                      Módulos avançados dos planos pagos
                    </h1>
                    <p className="text-xs sm:text-sm text-ink-secondary">
                      Estes recursos ficam fora do teste gratuito de 15 dias e integram os planos pagos (a partir de R$ 147/mês) conforme a evolução da plataforma.
                    </p>
                  </div>

                  <div className="space-y-3">
                    {PAID_MODULES.map((mod) => {
                      const Icon = mod.icon;
                      return (
                        <div
                          key={mod.id}
                          className="p-4 rounded-xl border border-hairline bg-surface flex items-start justify-between gap-4"
                        >
                          <div className="flex items-start gap-3">
                            <div className="w-9 h-9 rounded-lg bg-elevated border border-hairline text-ink-muted flex items-center justify-center shrink-0">
                              <Icon size={16} />
                            </div>
                            <div>
                              <p className="text-sm font-semibold text-ink">{mod.title}</p>
                              <p className="text-xs text-ink-secondary mt-0.5">{mod.desc}</p>
                            </div>
                          </div>
                          <span className="inline-flex items-center gap-1 px-2 py-0.5 rounded-full bg-amber-500/15 text-amber-600 dark:text-amber-300 text-[10px] font-semibold shrink-0">
                            <Lock size={10} />
                            Plano Pago
                          </span>
                        </div>
                      );
                    })}
                  </div>
                </div>
              )}

              {step === 3 && (
                <form id="trial-register-form" onSubmit={handleFinish} className="space-y-5">
                  <div className="space-y-1.5">
                    <span className="text-xs font-semibold text-brand-ink">Passo 04 de 04</span>
                    <h1 className="text-2xl font-semibold text-ink">
                      Crie seu acesso e libere 15 dias grátis
                    </h1>
                    <p className="text-xs sm:text-sm text-ink-secondary">
                      Sem cartão de crédito. Suas buscas, empresas e evolução diária ficam salvas na sua conta.
                    </p>
                  </div>

                  <div className="grid grid-cols-1 sm:grid-cols-2 gap-3.5">
                    <div>
                      <label className="block text-xs font-medium text-ink-secondary mb-1">
                        Empresa ou Responsável *
                      </label>
                      <input
                        type="text"
                        required
                        value={name}
                        onChange={(e) => setName(e.target.value)}
                        placeholder="Ex.: Base Forte Serviços Ltda"
                        className="w-full h-10 px-3 rounded-lg border border-hairline-strong bg-surface text-sm text-ink"
                      />
                    </div>
                    <div>
                      <label className="block text-xs font-medium text-ink-secondary mb-1">
                        E-mail profissional *
                      </label>
                      <input
                        type="email"
                        required
                        value={email}
                        onChange={(e) => setEmail(e.target.value)}
                        placeholder="contato@empresa.com.br"
                        className="w-full h-10 px-3 rounded-lg border border-hairline-strong bg-surface text-sm text-ink"
                      />
                    </div>
                    <div>
                      <label className="block text-xs font-medium text-ink-secondary mb-1">
                        WhatsApp
                      </label>
                      <input
                        type="text"
                        value={phone}
                        onChange={(e) => setPhone(e.target.value)}
                        placeholder="(11) 99999-9999"
                        className="w-full h-10 px-3 rounded-lg border border-hairline-strong bg-surface text-sm text-ink"
                      />
                    </div>
                    <div className="hidden sm:block" />
                    <div>
                      <label className="block text-xs font-medium text-ink-secondary mb-1">
                        Crie uma senha *
                      </label>
                      <div className="relative">
                        <input
                          type={showPassword ? "text" : "password"}
                          required
                          value={password}
                          onChange={(e) => setPassword(e.target.value)}
                          placeholder="Mínimo 8 caracteres"
                          className="w-full h-10 pl-3 pr-10 rounded-lg border border-hairline-strong bg-surface text-sm text-ink"
                        />
                        <button
                          type="button"
                          onClick={() => setShowPassword((v) => !v)}
                          aria-label={showPassword ? "Ocultar senha" : "Mostrar senha"}
                          className="absolute right-2.5 top-1/2 -translate-y-1/2 text-ink-muted hover:text-ink cursor-pointer"
                        >
                          {showPassword ? <EyeOff size={15} /> : <Eye size={15} />}
                        </button>
                      </div>
                    </div>
                    <div>
                      <label className="block text-xs font-medium text-ink-secondary mb-1">
                        Confirmar senha *
                      </label>
                      <div className="relative">
                        <input
                          type={showConfirmPassword ? "text" : "password"}
                          required
                          value={confirmPassword}
                          onChange={(e) => setConfirmPassword(e.target.value)}
                          placeholder="Repita a senha"
                          className="w-full h-10 pl-3 pr-10 rounded-lg border border-hairline-strong bg-surface text-sm text-ink"
                        />
                        <button
                          type="button"
                          onClick={() => setShowConfirmPassword((v) => !v)}
                          aria-label={showConfirmPassword ? "Ocultar confirmação" : "Mostrar confirmação"}
                          className="absolute right-2.5 top-1/2 -translate-y-1/2 text-ink-muted hover:text-ink cursor-pointer"
                        >
                          {showConfirmPassword ? <EyeOff size={15} /> : <Eye size={15} />}
                        </button>
                      </div>
                    </div>
                  </div>

                  {/* Checklist visual de senha forte */}
                  <div className="rounded-xl border border-hairline bg-surface p-3.5 grid grid-cols-2 sm:grid-cols-3 gap-2 text-[11px]">
                    {[
                      { ok: passwordRules.minLen, label: "Mín. 8 caracteres" },
                      { ok: passwordRules.upper, label: "Letra maiúscula (A-Z)" },
                      { ok: passwordRules.lower, label: "Letra minúscula (a-z)" },
                      { ok: passwordRules.number, label: "Número (0-9)" },
                      { ok: passwordRules.special, label: "Caractere especial (!@#)" },
                      { ok: passwordRules.matches, label: "Senhas coincidem" },
                    ].map((rule) => (
                      <div
                        key={rule.label}
                        className={`flex items-center gap-1.5 ${
                          rule.ok
                            ? "text-emerald-600 dark:text-emerald-400 font-medium"
                            : "text-ink-muted"
                        }`}
                      >
                        <CheckCircle2 size={12} className="shrink-0" />
                        <span>{rule.label}</span>
                      </div>
                    ))}
                  </div>

                  {/* Quadro de Segurança & LGPD */}
                  <div className="rounded-xl border border-hairline bg-surface/80 p-4 space-y-2.5">
                    <div className="flex items-center gap-2 text-xs font-semibold text-ink">
                      <ShieldCheck size={15} className="text-emerald-600 dark:text-emerald-400 shrink-0" />
                      <span>Proteção de Dados &amp; LGPD (Lei nº 13.709/2018)</span>
                    </div>
                    <ul className="space-y-1 text-[11px] text-ink-secondary">
                      <li>• <strong>Isolamento multi-tenant:</strong> seus CNPJs, certidões e buscas ficam isolados apenas na sua conta.</li>
                      <li>• <strong>Sigilo comercial:</strong> seus documentos não são compartilhados nem exibidos a outros usuários.</li>
                      <li>• <strong>Controle total:</strong> você pode editar ou solicitar a exclusão dos seus dados a qualquer momento.</li>
                    </ul>
                    <label className="flex items-start gap-2 pt-1 text-xs text-ink-secondary cursor-pointer select-none">
                      <input
                        type="checkbox"
                        checked={lgpdAccepted}
                        onChange={(e) => setLgpdAccepted(e.target.checked)}
                        className="mt-0.5 rounded border-hairline-strong accent-brand cursor-pointer"
                      />
                      <span>
                        Li e concordo com a{" "}
                        <Link
                          href="/politica-privacidade"
                          target="_blank"
                          className="text-brand-ink hover:underline font-medium"
                        >
                          Política de Privacidade
                        </Link>{" "}
                        e os{" "}
                        <Link
                          href="/termos-uso"
                          target="_blank"
                          className="text-brand-ink hover:underline font-medium"
                        >
                          Termos de Uso
                        </Link>
                        .
                      </span>
                    </label>
                  </div>

                  {error && (
                    <p className="text-xs text-red-500 bg-red-500/10 border border-red-500/20 rounded-lg px-3 py-2">
                      {error}
                    </p>
                  )}
                </form>
              )}

              {/* Rodapé de navegação do Assistente */}
              <div className="pt-5 border-t border-hairline flex items-center justify-between gap-3">
                {step > 0 ? (
                  <button
                    type="button"
                    onClick={() => setStep((s) => Math.max(0, s - 1))}
                    className="h-10 px-4 rounded-lg border border-hairline bg-surface hover:bg-canvas text-xs font-medium text-ink inline-flex items-center gap-1.5 cursor-pointer"
                  >
                    <ArrowLeft size={14} />
                    Voltar
                  </button>
                ) : (
                  <Link href="/" className="text-xs text-ink-muted hover:text-ink">
                    Voltar para a página inicial
                  </Link>
                )}

                {step < 3 ? (
                  <button
                    key="btn-next"
                    type="button"
                    onClick={() => setStep((s) => Math.min(3, s + 1))}
                    className="h-10 px-5 rounded-lg bg-brand hover:bg-brand-hover text-white text-xs font-semibold inline-flex items-center gap-1.5 cursor-pointer"
                  >
                    <span>Continuar</span>
                    <ArrowRight size={14} />
                  </button>
                ) : (
                  <button
                    key="btn-submit"
                    type="submit"
                    form="trial-register-form"
                    disabled={submitting}
                    className="h-11 px-6 rounded-lg bg-brand hover:bg-brand-hover disabled:opacity-60 text-white text-sm font-semibold inline-flex items-center gap-2 cursor-pointer"
                  >
                    <span>{submitting ? "Ativando 15 dias..." : "Liberar 15 dias grátis"}</span>
                    <ArrowRight size={16} />
                  </button>
                )}
              </div>
            </section>
          </div>
        )}
      </main>
    </div>
  );
}
