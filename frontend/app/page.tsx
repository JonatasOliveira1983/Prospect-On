"use client";

import React, { useEffect, useState } from "react";
import Link from "next/link";
import {
  ArrowRight,
  Building2,
  Check,
  ChevronDown,
  ChevronLeft,
  ChevronRight,
  Compass,
  FileText,
  Kanban,
  Moon,
  Radio,
  Scale,
  ShieldCheck,
  Sun,
  Ticket,
  TrendingUp,
} from "lucide-react";
import ProspectLogo from "../components/ProspectLogo";
import { useTheme } from "../components/ThemeProvider";
import LgpdBanner from "../components/LgpdBanner";

const PLANS = [
  {
    id: "essencial",
    name: "Essencial",
    price: "R$ 147",
    yearlyPrice: "R$ 117",
    yearlyTotal: "R$ 1.404/ano",
    period: "/mês",
    subtitle: "Para ME e EPP que estão estruturando a participação no PNCP.",
    highlight: false,
    ctaLabel: "Começar no Essencial",
    features: [
      "1 empresa (CNPJ) cadastrada no Cofre da Laura",
      "Oráculo PNCP com busca por voz e filtros naturais",
      "Validação automática de prazo Art. 164 (Lei 14.133)",
      "Upload e leitura de CNDs, FGTS, CNDT e Contrato Social",
      "Planilha e Funil Kanban isolados da sua conta",
      "Até 20 Dossiês Executivos A4 completos por mês",
      "Suporte a Modo Claro e Modo Escuro",
    ],
  },
  {
    id: "profissional",
    name: "Profissional",
    price: "R$ 297",
    yearlyPrice: "R$ 247",
    yearlyTotal: "R$ 2.964/ano",
    period: "/mês",
    subtitle: "Para empresas que disputam pregões e dispensas toda semana.",
    highlight: true,
    badge: "Mais escolhido",
    ctaLabel: "Contratar Profissional",
    features: [
      "Até 5 empresas (CNPJs) no Cofre Multi-Empresa da Laura",
      "Chat Agêntico com MCP movimentando Kanban e Sala de Disputa",
      "Dossiês Executivos A4 e Pergunte ao Edital ilimitados (Dr. Li)",
      "Geração de Esclarecimentos, Impugnações e Recursos (Lei 14.133)",
      "Leitura profunda de Atestados Técnicos em PDF pela IA",
      "Mercado Atlas: histórico de preços PNCP sem outliers e CATMAT",
      "Sala de Disputa Sentinela com trava automática de Stop-Loss",
      "Boletim diário automático com aderência ao seu CNAE",
      "Ativação imediata com suporte prioritário",
    ],
  },
  {
    id: "enterprise",
    name: "Enterprise",
    price: "R$ 597",
    yearlyPrice: "R$ 497",
    yearlyTotal: "R$ 5.964/ano",
    period: "/mês",
    subtitle: "Para assessorias de licitação, consórcios e grupos econômicos.",
    highlight: false,
    ctaLabel: "Contratar Enterprise",
    features: [
      "Empresas (CNPJs) ilimitadas no Cofre Documental",
      "Múltiplos usuários operando com auditoria administrativa",
      "Fluxo completo de Concorrência, Pregão e Dispensa Eletrônica",
      "Confronto simultâneo de acervo técnico e balanço patrimonial",
      "Exportação corporativa A4 em PDF e compartilhamento WhatsApp",
      "Monitoramento de chat ao vivo com Conector Chrome",
      "Base OpenViking dedicada de normas técnicas e jurisprudência",
      "Preparado para alertas automáticos no WhatsApp",
      "Onboarding assistido para equipe comercial e jurídica",
    ],
  },
];

const TESTIMONIALS = [
  {
    name: "Carlos Eduardo Mendes",
    role: "Diretor · Construtora Horizonte (SP)",
    quote:
      "Antes perdíamos metade do dia baixando edital para descobrir no final que faltava um atestado. Hoje a Laura cruza nossos PDFs e o CNPJ na hora e já joga para o Kanban.",
    metric: "3x mais editais analisados",
  },
  {
    name: "Fernanda Albuquerque",
    role: "Analista de Licitações · SolarTech Engenharia (PR)",
    quote:
      "O Dr. Li lê o edital e aponta a página exata onde está a exigência técnica. Já economizamos duas impugnações porque o sistema avisou do prazo de 3 dias úteis.",
    metric: "Economia de 14h/semana",
  },
  {
    name: "Ricardo Vasconcelos",
    role: "Sócio · Base Forte Serviços Prediais (SP)",
    quote:
      "Quando digo no chat que quero participar de uma dispensa, ele já calcula o Stop-Loss com nossa margem mínima e deixa a Sala de Disputa pronta. Mudou nosso jogo.",
    metric: "Margem protegida em 100% dos lances",
  },
  {
    name: "Juliana Costa Ribeiro",
    role: "Consultora · Vértice Assessoria em Licitações (MG)",
    quote:
      "Cuidamos de 6 empresas clientes. Ter um Cofre separado por CNPJ com consulta automática e leitura das certidões vencendo acabou com a desclassificação por documento vencido.",
    metric: "Zero inabilitações por CND",
  },
  {
    name: "Marcos Antônio Silva",
    role: "Gerente Comercial · MedSupply Equipamentos (SC)",
    quote:
      "A predição de preços do Atlas com remoção de outliers mostrou onde estávamos dando lance alto demais e onde havia margem escondida.",
    metric: "+28% de taxa de vitória",
  },
  {
    name: "Patrícia Nogueira",
    role: "Diretora Jurídica · Grupo Aliança Facilities (RJ)",
    quote:
      "Gerar minuta de esclarecimento fundamentada na Lei 14.133 com citação literal do edital em menos de um minuto é um diferencial absurdo para quem disputa todo dia.",
    metric: "Resposta jurídica em < 60s",
  },
];

const FAQS = [
  {
    q: "De onde vêm os editais e valores exibidos no Prospect-On?",
    a: "Todas as oportunidades vêm diretamente das APIs oficiais do Portal Nacional de Contratações Públicas (PNCP) e dos arquivos originais dos órgãos públicos. O sistema nunca inventa datas, valores ou cláusulas.",
  },
  {
    q: "Como funciona o voucher promocional de 7 dias gratuitos?",
    a: "Você recebe um código exclusivo (ou link direto pelo WhatsApp), acessa a página de ativação, cria seu e-mail e senha e usa todas as ferramentas do plano por 7 dias sem custo.",
  },
  {
    q: "Posso cadastrar mais de uma empresa (CNPJ) na mesma conta?",
    a: "Sim. No Cofre da Laura você digita o CNPJ, o sistema busca Razão Social, Porte, CNAEs e endereço automaticamente, e você faz upload dos PDFs de certidões e atestados de cada empresa separadamente.",
  },
  {
    q: "O chat realmente movimenta o Kanban e prepara a Sala de Disputa?",
    a: "Sim. Ao dizer no chat que deseja participar de uma oportunidade encontrada, nossos agentes via MCP confrontam o Cofre, salvam na sua planilha, posicionam no Kanban e pré-configuram o Stop-Loss na Sala de Disputa.",
  },
  {
    q: "Os documentos enviados para o Cofre estão protegidos pela LGPD?",
    a: "Sim. Cada conta possui isolamento estrito por usuário (multi-tenant), armazenamento controlado e tratamento em conformidade com a Lei nº 13.709/2018 (LGPD).",
  },
  {
    q: "Posso cancelar ou trocar de plano a qualquer momento?",
    a: "Sim. Não há fidelidade contratual: você escolhe o plano adequado ao volume de licitações da sua empresa e pode ajustar conforme a demanda.",
  },
];

export default function LandingPage() {
  const { theme, toggleTheme, mounted } = useTheme();
  const [testimonialIdx, setTestimonialIdx] = useState(0);
  const [paused, setPaused] = useState(false);
  const [billingCycle, setBillingCycle] = useState<"MONTHLY" | "YEARLY">("MONTHLY");
  const [openFaq, setOpenFaq] = useState<number | null>(0);

  useEffect(() => {
    if (paused) return;
    const timer = setInterval(() => {
      setTestimonialIdx((prev) => (prev + 1) % TESTIMONIALS.length);
    }, 5000);
    return () => clearInterval(timer);
  }, [paused]);

  const visibleTestimonials = [0, 1, 2].map(
    (offset) => TESTIMONIALS[(testimonialIdx + offset) % TESTIMONIALS.length]
  );

  return (
    <div className="relative min-h-screen bg-canvas text-ink flex flex-col">
      {/* Navbar fixa */}
      <header className="sticky top-0 z-40 w-full border-b border-hairline bg-canvas/85 dark:bg-[#0B0D12]/85 backdrop-blur-md">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 h-16 flex items-center justify-between gap-4">
          <Link href="/" className="inline-flex items-center">
            <ProspectLogo height={28} />
          </Link>

          <nav className="hidden md:flex items-center gap-6 text-xs font-medium text-ink-secondary">
            <a href="#recursos" className="hover:text-ink transition-colors">
              Recursos
            </a>
            <a href="#agentes" className="hover:text-ink transition-colors">
              Agentes IA
            </a>
            <a href="#planos" className="hover:text-ink transition-colors">
              Planos
            </a>
            <a href="#depoimentos" className="hover:text-ink transition-colors">
              Depoimentos
            </a>
            <a href="#faq" className="hover:text-ink transition-colors">
              Dúvidas
            </a>
          </nav>

          <div className="flex items-center gap-2.5">
            <button
              type="button"
              onClick={toggleTheme}
              className="h-9 px-2.5 rounded-lg bg-surface border border-hairline text-ink-secondary hover:text-ink text-xs font-medium inline-flex items-center gap-1.5 cursor-pointer"
              aria-label={theme === "dark" ? "Ativar modo claro" : "Ativar modo escuro"}
            >
              {mounted && theme === "dark" ? (
                <Sun size={15} strokeWidth={1.5} />
              ) : (
                <Moon size={15} strokeWidth={1.5} />
              )}
              <span className="hidden sm:inline">
                {mounted && theme === "dark" ? "Claro" : "Escuro"}
              </span>
            </button>

            <Link
              href="/login"
              className="h-9 px-3.5 rounded-lg bg-surface hover:bg-elevated border border-hairline text-xs font-medium text-ink inline-flex items-center transition-colors"
            >
              Entrar
            </Link>
            <Link
              href="/login?mode=voucher"
              className="h-9 px-3.5 rounded-lg bg-brand hover:bg-brand-hover text-white text-xs font-medium inline-flex items-center gap-1.5 transition-colors"
            >
              <Ticket size={14} strokeWidth={1.5} />
              <span className="hidden sm:inline">Ativar voucher</span>
            </Link>
          </div>
        </div>
      </header>

      {/* HERO COM FUNDO 3D CLARO/ESCURO */}
      <section className="relative overflow-hidden border-b border-hairline">
        <div
          aria-hidden="true"
          className="pointer-events-none select-none absolute inset-0 z-0 dark:hidden bg-cover bg-center bg-no-repeat"
          style={{ backgroundImage: "url('/login-bg.jpg')" }}
        />
        <div
          aria-hidden="true"
          className="pointer-events-none select-none absolute inset-0 z-0 hidden dark:block bg-cover bg-center bg-no-repeat"
          style={{ backgroundImage: "url('/login-bg-dark.svg')" }}
        />
        <div
          aria-hidden="true"
          className="pointer-events-none select-none absolute inset-0 z-0 hidden dark:block bg-gradient-to-b from-[#090B0F]/35 via-transparent to-[#090B0F]/70"
        />

        <div className="relative z-10 max-w-7xl mx-auto px-4 sm:px-6 py-12 lg:py-20 grid grid-cols-1 lg:grid-cols-12 gap-10 lg:gap-12 items-center">
          <div className="lg:col-span-6 space-y-6">
            <div className="inline-flex items-center gap-2 px-3 py-1.5 rounded-lg bg-surface/90 border border-hairline text-xs font-medium text-ink-secondary">
              <span className="w-1.5 h-1.5 rounded-full bg-brand" />
              <span>Plataforma Cloud PNCP + Portal de Compras Públicas · Lei nº 14.133/2021</span>
            </div>

            <h1 className="text-4xl sm:text-5xl font-semibold tracking-tight text-ink leading-[1.08]">
              Inteligência em licitações do edital ao lance vencedor
            </h1>

            <p className="text-base text-ink-secondary leading-relaxed max-w-xl">
              Pesquise oportunidades reais no PNCP e no Portal de Compras Públicas conversando por texto ou voz, cruze as
              certidões e CNAEs da sua empresa no Cofre da Laura, gere dossiês A4 com citação
              de página e controle seu Kanban e Stop-Loss em um só lugar.
            </p>

            <div className="flex flex-wrap items-center gap-3 pt-1">
              <a
                href="#planos"
                className="h-11 px-6 rounded-lg bg-brand hover:bg-brand-hover text-white text-sm font-medium inline-flex items-center gap-2 transition-colors"
              >
                <span>Ver os 3 planos</span>
                <ArrowRight size={16} strokeWidth={1.5} />
              </a>
              <Link
                href="/login?mode=voucher"
                className="h-11 px-5 rounded-lg bg-elevated/90 hover:bg-surface border border-hairline-strong text-ink text-sm font-medium inline-flex items-center gap-2 transition-colors"
              >
                <Ticket size={16} strokeWidth={1.5} className="text-brand-ink" />
                <span>Ativar voucher de 7 dias</span>
              </Link>
            </div>

            <div className="grid grid-cols-3 gap-4 pt-4 border-t border-hairline max-w-lg">
              <div>
                <p className="text-lg font-semibold text-ink tabular-nums">PNCP + Portal</p>
                <p className="text-xs text-ink-muted">Fontes oficiais</p>
              </div>
              <div>
                <p className="text-lg font-semibold text-ink tabular-nums">4 Agentes</p>
                <p className="text-xs text-ink-muted">Argos, Laura, Dr. Li, Atlas</p>
              </div>
              <div>
                <p className="text-lg font-semibold text-ink tabular-nums">Art. 164</p>
                <p className="text-xs text-ink-muted">Alerta de prazos</p>
              </div>
            </div>
          </div>

          {/* Preview Visual 3D da Plataforma */}
          <div className="lg:col-span-6">
            <div className="rounded-xl overflow-hidden border border-hairline-strong bg-elevated/95 dark:bg-[#15171C]/95 shadow-2xl transition-transform duration-300 lg:hover:-translate-y-1">
              <div className="px-4 h-10 border-b border-hairline bg-surface/80 flex items-center justify-between gap-2 text-xs text-ink-muted">
                <span className="font-medium text-ink truncate">Oráculo PNCP + Portal de Compras · Ao vivo</span>
                <span className="font-mono text-[11px] shrink-0">PNCP + Portal + Cofre</span>
              </div>
              <div className="aspect-video w-full overflow-hidden bg-[#FAF7F2]">
                <img
                  src="/carousel-1.jpg"
                  alt="Radar PNCP e Dossiê Prospect-On"
                  className="w-full h-full object-contain dark:brightness-[0.94]"
                />
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* BLOCOS DE RECURSOS COM IMAGENS E PREVIEWS */}
      <section id="recursos" className="max-w-7xl mx-auto px-4 sm:px-6 py-16 lg:py-20 space-y-16 lg:space-y-20">
        <div className="max-w-2xl space-y-2">
          <p className="text-xs font-medium text-brand-ink">Arquitetura operacional</p>
          <h2 className="text-3xl font-semibold text-ink tracking-tight">
            Um comando no chat aciona toda a operação licitatória
          </h2>
          <p className="text-sm text-ink-secondary leading-relaxed">
            Chega de preencher planilhas paralelas. Cada agente executa uma etapa real e
            atualiza suas telas automaticamente.
          </p>
        </div>

        {/* Bloco 1: Oráculo PNCP */}
        <div className="grid grid-cols-1 lg:grid-cols-12 gap-10 items-center">
          <div className="lg:col-span-5 space-y-4">
            <div className="w-10 h-10 rounded-lg bg-surface border border-hairline flex items-center justify-center text-brand-ink">
              <Compass size={18} strokeWidth={1.5} />
            </div>
            <h3 className="text-2xl font-semibold text-ink tracking-tight">
              Oráculo PNCP + Portal de Compras Públicas (Argos) com voz
            </h3>
            <p className="text-sm text-ink-secondary leading-relaxed">
              Diga o objeto, estado e período em português natural. O Argos consulta as APIs
              oficiais do PNCP e do Portal de Compras Públicas, calcula os prazos de esclarecimento ou
              impugnação (Art. 164) e entrega links diretos do edital e anexos.
            </p>
            <ul className="space-y-2 text-xs text-ink-secondary">
              <li className="flex items-center gap-2">
                <Check size={14} strokeWidth={1.5} className="text-[var(--status-success)]" />
                <span>Ditado por voz integrado e histórico persistido por usuário</span>
              </li>
              <li className="flex items-center gap-2">
                <Check size={14} strokeWidth={1.5} className="text-[var(--status-success)]" />
                <span>Confirmação de filtros antes de executar qualquer varredura</span>
              </li>
            </ul>
          </div>
          <div className="lg:col-span-7">
            <div className="rounded-xl overflow-hidden border border-hairline bg-[#FAF7F2] shadow-lg transition-transform duration-300 lg:hover:-translate-y-0.5 aspect-video">
              <img
                src="/carousel-2.jpg"
                alt="Análise de editais e dossiê A4"
                className="w-full h-full object-contain dark:brightness-[0.94]"
              />
            </div>
          </div>
        </div>

        {/* Bloco 2: Cofre Multi-Empresa */}
        <div className="grid grid-cols-1 lg:grid-cols-12 gap-10 items-center">
          <div className="lg:col-span-7 order-2 lg:order-1">
            <div className="rounded-xl overflow-hidden border border-hairline bg-[#FAF7F2] shadow-lg transition-transform duration-300 lg:hover:-translate-y-0.5 aspect-video">
              <img
                src="/carousel-3.jpg"
                alt="Planilha isolada e controle documental"
                className="w-full h-full object-contain dark:brightness-[0.94]"
              />
            </div>
          </div>
          <div className="lg:col-span-5 order-1 lg:order-2 space-y-4">
            <div className="w-10 h-10 rounded-lg bg-surface border border-hairline flex items-center justify-center text-brand-ink">
              <Building2 size={18} strokeWidth={1.5} />
            </div>
            <h3 className="text-2xl font-semibold text-ink tracking-tight">
              Cofre Multi-Empresa (Laura) com consulta CNPJ e leitura de PDF
            </h3>
            <p className="text-sm text-ink-secondary leading-relaxed">
              Digite o CNPJ para preencher automaticamente Razão Social, CNAEs, Porte (ME/EPP)
              e endereço. Envie os PDFs das certidões, Contrato Social e Atestados Técnicos: a
              Laura lê o conteúdo real e confronta com cada edital.
            </p>
            <ul className="space-y-2 text-xs text-ink-secondary">
              <li className="flex items-center gap-2">
                <Check size={14} strokeWidth={1.5} className="text-[var(--status-success)]" />
                <span>Alerta automático de certidões vencidas ou vencendo em breve</span>
              </li>
              <li className="flex items-center gap-2">
                <Check size={14} strokeWidth={1.5} className="text-[var(--status-success)]" />
                <span>Extração automática de texto dos PDFs enviados</span>
              </li>
            </ul>
          </div>
        </div>

        {/* Bloco 3 e 4: Grid de Agentes & Operação */}
        <div id="agentes" className="grid grid-cols-1 md:grid-cols-3 gap-6 pt-4">
          <div className="bg-elevated border border-hairline rounded-xl p-6 space-y-3 transition-transform duration-300 lg:hover:-translate-y-0.5">
            <Scale size={20} strokeWidth={1.5} className="text-brand-ink" />
            <h4 className="text-base font-semibold text-ink">Dr. Li · Edital e Jurídico</h4>
            <p className="text-xs text-ink-secondary leading-relaxed">
              Pergunte ao Edital em memória RAM com citação literal da página e gere minutas de
              Esclarecimento, Impugnação e Recurso na Lei nº 14.133/2021.
            </p>
          </div>

          <div className="bg-elevated border border-hairline rounded-xl p-6 space-y-3 transition-transform duration-300 lg:hover:-translate-y-0.5">
            <Kanban size={20} strokeWidth={1.5} className="text-brand-ink" />
            <h4 className="text-base font-semibold text-ink">Kanban MCP via Chat</h4>
            <p className="text-xs text-ink-secondary leading-relaxed">
              Diga &quot;quero participar da oportunidade 1&quot; ou &quot;move para Proposta
              Enviada&quot; e o Oráculo registra e atualiza todo o seu funil automaticamente.
            </p>
          </div>

          <div className="bg-elevated border border-hairline rounded-xl p-6 space-y-3 transition-transform duration-300 lg:hover:-translate-y-0.5">
            <Radio size={20} strokeWidth={1.5} className="text-brand-ink" />
            <h4 className="text-base font-semibold text-ink">Atlas & Sala Sentinela</h4>
            <p className="text-xs text-ink-secondary leading-relaxed">
              Benchmark de preços PNCP/CATMAT sem outliers e simulador de lances ao vivo com
              trava de Stop-Loss pela margem mínima da empresa.
            </p>
          </div>
        </div>
      </section>

      {/* SEÇÃO: 3 PLANOS DETALHADOS */}
      <section
        id="planos"
        className="border-y border-hairline bg-surface/60 py-16 lg:py-20 px-4 sm:px-6"
      >
        <div className="max-w-7xl mx-auto space-y-12">
          <div className="text-center max-w-2xl mx-auto space-y-4">
            <div className="space-y-2">
              <p className="text-xs font-medium text-brand-ink">Planos e investimentos</p>
              <h2 className="text-3xl font-semibold text-ink tracking-tight">
                Escolha o plano ideal para a operação da sua empresa
              </h2>
              <p className="text-sm text-ink-secondary">
                Sem taxa de implantação, ativação imediata via Pix, Cartão ou Boleto (Asaas) e conformidade total com a LGPD.
              </p>
            </div>

            {/* Alternador Mensal / Anual */}
            <div className="inline-flex items-center p-1 rounded-xl bg-elevated border border-hairline shadow-sm">
              <button
                type="button"
                onClick={() => setBillingCycle("MONTHLY")}
                className={`h-8 px-4 rounded-lg text-xs font-medium transition-colors cursor-pointer ${
                  billingCycle === "MONTHLY"
                    ? "bg-brand text-white shadow-sm"
                    : "text-ink-secondary hover:text-ink"
                }`}
              >
                Mensal
              </button>
              <button
                type="button"
                onClick={() => setBillingCycle("YEARLY")}
                className={`h-8 px-4 rounded-lg text-xs font-medium inline-flex items-center gap-1.5 transition-colors cursor-pointer ${
                  billingCycle === "YEARLY"
                    ? "bg-brand text-white shadow-sm"
                    : "text-ink-secondary hover:text-ink"
                }`}
              >
                <span>Anual</span>
                <span
                  className={`px-1.5 py-0.5 rounded text-[10px] font-semibold ${
                    billingCycle === "YEARLY"
                      ? "bg-white/20 text-white"
                      : "bg-emerald-500/15 text-emerald-500"
                  }`}
                >
                  até 20% OFF
                </span>
              </button>
            </div>
          </div>

          <div className="grid grid-cols-1 lg:grid-cols-3 gap-6 items-stretch">
            {PLANS.map((plan) => (
              <div
                key={plan.id}
                className={`rounded-xl p-6 sm:p-8 flex flex-col justify-between transition-transform duration-300 lg:hover:-translate-y-1 ${
                  plan.highlight
                    ? "bg-elevated border-2 border-brand shadow-xl"
                    : "bg-elevated border border-hairline"
                }`}
              >
                <div className="space-y-5">
                  <div className="flex items-start justify-between gap-2">
                    <div>
                      <h3 className="text-lg font-semibold text-ink">{plan.name}</h3>
                      <p className="text-xs text-ink-muted mt-1">{plan.subtitle}</p>
                    </div>
                    {plan.badge && (
                      <span className="px-2.5 py-1 rounded-md bg-brand-subtle text-brand-ink text-[11px] font-medium shrink-0">
                        {plan.badge}
                      </span>
                    )}
                  </div>

                  <div className="pb-4 border-b border-hairline space-y-1">
                    <div className="flex items-baseline gap-1">
                      <span className="text-3xl font-semibold text-ink tabular-nums">
                        {billingCycle === "YEARLY" ? plan.yearlyPrice : plan.price}
                      </span>
                      <span className="text-xs text-ink-muted">{plan.period}</span>
                    </div>
                    {billingCycle === "YEARLY" && (
                      <p className="text-[11px] text-emerald-500 font-medium">
                        Cobrança anual de {plan.yearlyTotal}
                      </p>
                    )}
                  </div>

                  <ul className="space-y-2.5 text-xs text-ink-secondary">
                    {plan.features.map((feat) => (
                      <li key={feat} className="flex items-start gap-2.5">
                        <Check
                          size={15}
                          strokeWidth={1.5}
                          className="text-[var(--status-success)] shrink-0 mt-0.5"
                        />
                        <span>{feat}</span>
                      </li>
                    ))}
                  </ul>
                </div>

                <div className="pt-6 mt-6 border-t border-hairline">
                  <Link
                    href={`/checkout?plano=${plan.id}&ciclo=${billingCycle}`}
                    className={`w-full h-10 rounded-lg text-xs font-medium inline-flex items-center justify-center gap-2 transition-colors ${
                      plan.highlight
                        ? "bg-brand hover:bg-brand-hover text-white"
                        : "bg-surface hover:bg-canvas border border-hairline-strong text-ink"
                    }`}
                  >
                    <span>{plan.ctaLabel}</span>
                    <ArrowRight size={14} strokeWidth={1.5} />
                  </Link>
                </div>
              </div>
            ))}
          </div>

          {/* Faixa Voucher 7 Dias */}
          <div className="rounded-xl bg-elevated border border-hairline p-6 flex flex-col md:flex-row md:items-center justify-between gap-4">
            <div className="flex items-start gap-3">
              <div className="w-10 h-10 rounded-lg bg-brand-subtle text-brand-ink flex items-center justify-center shrink-0">
                <Ticket size={18} strokeWidth={1.5} />
              </div>
              <div>
                <h4 className="text-sm font-semibold text-ink">
                  Recebeu um voucher promocional de 7 dias gratuitos pelo WhatsApp?
                </h4>
                <p className="text-xs text-ink-muted mt-0.5">
                  Ative seu código exclusivo em menos de 30 segundos e libere o acesso completo para testar com seus editais reais.
                </p>
              </div>
            </div>
            <Link
              href="/login?mode=voucher"
              className="h-10 px-5 rounded-lg bg-brand hover:bg-brand-hover text-white text-xs font-medium inline-flex items-center justify-center gap-2 shrink-0"
            >
              <span>Resgatar voucher agora</span>
              <ArrowRight size={14} strokeWidth={1.5} />
            </Link>
          </div>
        </div>
      </section>

      {/* DEPOIMENTOS EM CARROSSEL */}
      <section id="depoimentos" className="max-w-7xl mx-auto px-4 sm:px-6 py-16 lg:py-20 space-y-10">
        <div className="flex flex-wrap items-end justify-between gap-4">
          <div className="space-y-1.5">
            <p className="text-xs font-medium text-brand-ink">Prova real de operação</p>
            <h2 className="text-3xl font-semibold text-ink tracking-tight">
              Quem já disputa licitações com o Prospect-On
            </h2>
          </div>

          <div className="flex items-center gap-2">
            <button
              type="button"
              onClick={() =>
                setTestimonialIdx(
                  (prev) => (prev - 1 + TESTIMONIALS.length) % TESTIMONIALS.length
                )
              }
              aria-label="Depoimento anterior"
              className="w-9 h-9 rounded-lg bg-surface hover:bg-elevated border border-hairline text-ink inline-flex items-center justify-center cursor-pointer"
            >
              <ChevronLeft size={16} strokeWidth={1.5} />
            </button>
            <button
              type="button"
              onClick={() =>
                setTestimonialIdx((prev) => (prev + 1) % TESTIMONIALS.length)
              }
              aria-label="Próximo depoimento"
              className="w-9 h-9 rounded-lg bg-surface hover:bg-elevated border border-hairline text-ink inline-flex items-center justify-center cursor-pointer"
            >
              <ChevronRight size={16} strokeWidth={1.5} />
            </button>
          </div>
        </div>

        <div
          onMouseEnter={() => setPaused(true)}
          onMouseLeave={() => setPaused(false)}
          className="grid grid-cols-1 md:grid-cols-3 gap-6"
        >
          {visibleTestimonials.map((t, idx) => (
            <div
              key={`${t.name}-${idx}`}
              className="bg-elevated border border-hairline rounded-xl p-6 flex flex-col justify-between space-y-5"
            >
              <div className="space-y-3">
                <span className="inline-block px-2.5 py-0.5 rounded-md bg-surface border border-hairline text-[11px] font-medium text-brand-ink">
                  {t.metric}
                </span>
                <p className="text-sm text-ink-secondary leading-relaxed">
                  &ldquo;{t.quote}&rdquo;
                </p>
              </div>
              <div className="pt-4 border-t border-hairline">
                <p className="text-xs font-semibold text-ink">{t.name}</p>
                <p className="text-[11px] text-ink-muted mt-0.5">{t.role}</p>
              </div>
            </div>
          ))}
        </div>

        <div className="flex justify-center gap-1.5">
          {TESTIMONIALS.map((t, idx) => (
            <button
              key={t.name}
              type="button"
              onClick={() => setTestimonialIdx(idx)}
              aria-label={`Ver depoimento ${idx + 1}`}
              className={`h-2 rounded-full transition-all cursor-pointer ${
                idx === testimonialIdx ? "w-6 bg-brand" : "w-2 bg-hairline-strong"
              }`}
            />
          ))}
        </div>
      </section>

      {/* FAQ */}
      <section
        id="faq"
        className="border-t border-hairline bg-surface/50 py-20 px-6"
      >
        <div className="max-w-3xl mx-auto space-y-8">
          <div className="text-center space-y-2">
            <p className="text-xs font-medium text-brand-ink">Perguntas frequentes</p>
            <h2 className="text-2xl sm:text-3xl font-semibold text-ink tracking-tight">
              Dúvidas sobre planos, PNCP e LGPD
            </h2>
          </div>

          <div className="divide-y divide-hairline border border-hairline rounded-xl bg-elevated overflow-hidden">
            {FAQS.map((item, idx) => {
              const isOpen = openFaq === idx;
              return (
                <div key={item.q}>
                  <button
                    type="button"
                    onClick={() => setOpenFaq(isOpen ? null : idx)}
                    className="w-full px-5 py-4 flex items-center justify-between gap-4 text-left cursor-pointer hover:bg-surface/60 transition-colors"
                  >
                    <span className="text-sm font-medium text-ink">{item.q}</span>
                    <ChevronDown
                      size={16}
                      strokeWidth={1.5}
                      className={`text-ink-muted shrink-0 transition-transform ${
                        isOpen ? "rotate-180" : ""
                      }`}
                    />
                  </button>
                  {isOpen && (
                    <div className="px-5 pb-4 text-xs text-ink-secondary leading-relaxed">
                      {item.a}
                    </div>
                  )}
                </div>
              );
            })}
          </div>
        </div>
      </section>

      {/* RODAPÉ COMPLETO + LGPD */}
      <footer className="border-t border-hairline bg-surface py-14 px-6 mt-auto">
        <div className="max-w-7xl mx-auto space-y-10">
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-8">
            <div className="space-y-3">
              <ProspectLogo height={26} />
              <p className="text-xs text-ink-muted leading-relaxed">
                Plataforma de inteligência em licitações públicas (PNCP) com agentes
                especializados na Lei nº 14.133/2021, Cofre Multi-Empresa e Sala de Disputa.
              </p>
            </div>

            <div className="space-y-2.5 text-xs">
              <p className="font-semibold text-ink">Plataforma</p>
              <div className="flex flex-col gap-2 text-ink-secondary">
                <a href="#recursos" className="hover:text-ink">
                  Oráculo PNCP (Argos)
                </a>
                <a href="#recursos" className="hover:text-ink">
                  Cofre Multi-Empresa (Laura)
                </a>
                <a href="#agentes" className="hover:text-ink">
                  Dossiê A4 &amp; Dr. Li Jurídico
                </a>
                <a href="#agentes" className="hover:text-ink">
                  Mercado Atlas &amp; Sala Sentinela
                </a>
              </div>
            </div>

            <div className="space-y-2.5 text-xs">
              <p className="font-semibold text-ink">Planos e Acesso</p>
              <div className="flex flex-col gap-2 text-ink-secondary">
                <a href="#planos" className="hover:text-ink">
                  Plano Essencial (R$ 147/mês)
                </a>
                <a href="#planos" className="hover:text-ink">
                  Plano Profissional (R$ 297/mês)
                </a>
                <a href="#planos" className="hover:text-ink">
                  Plano Enterprise (R$ 597/mês)
                </a>
                <Link href="/login?mode=voucher" className="text-brand-ink hover:underline">
                  Ativar voucher de 7 dias gratuitos
                </Link>
              </div>
            </div>

            <div className="space-y-2.5 text-xs">
              <p className="font-semibold text-ink">Legal &amp; LGPD</p>
              <div className="flex flex-col gap-2 text-ink-secondary">
                <Link href="/politica-privacidade" className="hover:text-ink">
                  Política de Privacidade
                </Link>
                <Link href="/termos-uso" className="hover:text-ink">
                  Termos de Uso
                </Link>
                <p className="text-[11px] text-ink-muted leading-relaxed pt-1">
                  Conformidade estrita com a LGPD (Lei nº 13.709/2018). Isolamento multi-tenant
                  de dados e documentos empresariais. Canal do Encarregado (DPO):{" "}
                  <span className="text-ink">privacidade@prospecton.com.br</span>
                </p>
              </div>
            </div>
          </div>

          <div className="pt-6 border-t border-hairline flex flex-col sm:flex-row items-center justify-between gap-4 text-xs text-ink-muted">
            <span>
              © {new Date().getFullYear()} Prospect-On · Todos os direitos reservados
            </span>
            <span>Dados públicos extraídos diretamente das APIs oficiais do PNCP</span>
          </div>
        </div>
      </footer>

      <LgpdBanner />
    </div>
  );
}
