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
import { ReformaMcpSpotlightBanner } from "../components/DashboardBanners";
import MonitoredEcosystemBanner from "../components/MonitoredEcosystemBanner";
import ToolsBrandCarousel from "../components/ToolsBrandCarousel";
import {
  BlurText,
  CountUp,
  DecryptedText,
  GradientText,
  RevealOnScroll,
  ShinyText,
  SoftAurora,
  SpotlightCard,
  WaveLetteringCanvas,
} from "../components/ui/ReactBits";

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
    q: "Como funciona o teste gratuito de 15 dias?",
    a: "Você acessa a página de boas-vindas, escolhe as ferramentas que quer testar, faz seu pré-cadastro sem cartão de crédito e libera 15 dias gratuitos. Depois do teste, você pode escolher um plano a partir de R$ 147/mês dentro da própria plataforma.",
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
            <Link href="/boas-vindas" className="hover:text-ink transition-colors">
              Teste grátis
            </Link>
            <Link href="/blog" className="hover:text-ink transition-colors">
              Blog
            </Link>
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
              href="/boas-vindas"
              className="h-9 px-3.5 rounded-lg bg-brand hover:bg-brand-hover text-white text-xs font-medium inline-flex items-center gap-1.5 transition-colors"
            >
              <span>Testar 15 dias grátis</span>
            </Link>
          </div>
        </div>
      </header>

      {/* HERO FULL-VIEWPORT (100svh) COM MAR DE PALAVRAS 3D (WAVE LETTERING) */}
      <section className="relative min-h-[calc(100svh-64px)] flex flex-col justify-between overflow-hidden border-b border-hairline bg-canvas dark:bg-[#06080D]">
        <SoftAurora />
        <WaveLetteringCanvas className="opacity-85 dark:opacity-100" />
        {/* Vinheta radial sutil atrás do texto principal para 100% de legibilidade */}
        <div
          aria-hidden="true"
          className="pointer-events-none select-none absolute inset-0 z-[1] hidden dark:block"
          style={{
            background:
              "radial-gradient(ellipse 62% 52% at 50% 40%, rgba(6,8,13,0.82) 0%, rgba(6,8,13,0.42) 58%, transparent 100%)",
          }}
        />
        <div
          aria-hidden="true"
          className="pointer-events-none select-none absolute inset-x-0 bottom-0 h-28 bg-gradient-to-t from-canvas dark:from-[#06080D] to-transparent z-[1]"
        />

        <div className="relative z-10 flex-1 flex flex-col items-center justify-center max-w-5xl mx-auto px-4 sm:px-6 py-12 sm:py-16 text-center space-y-7">
          {/* Selo executivo com telemetria */}
          <div className="inline-flex flex-wrap items-center justify-center gap-2.5 px-4 py-1.5 rounded-full bg-surface/90 dark:bg-[#0B0E16]/85 border border-hairline dark:border-white/15 text-xs font-medium backdrop-blur-md shadow-lg">
            <span className="w-2 h-2 rounded-full bg-brand animate-pulse" />
            <ShinyText text="Ciclo 360º · Inteligência em Licitações" />
            <span className="hidden sm:inline text-hairline-strong">·</span>
            <DecryptedText
              text="PNCP · PCP · DOU · OBSCURA"
              className="hidden sm:inline font-mono text-[10.5px] tracking-wider text-ink-muted"
            />
          </div>

          {/* Headline Display Opção A (Space Grotesk + Plus Jakarta Sans) */}
          <h1
            className="text-4xl sm:text-6xl lg:text-[68px] font-bold tracking-[-0.035em] text-ink leading-[1.03] max-w-4xl drop-shadow-[0_4px_24px_rgba(0,0,0,0.45)]"
            style={{ fontFamily: "'Space Grotesk', 'Plus Jakarta Sans', var(--font-sans), sans-serif" }}
          >
            <BlurText text="Navegue um mar de oportunidades" className="block" />
            <GradientText className="mt-1.5">do edital ao lance vencedor</GradientText>
          </h1>

          <p className="text-base sm:text-lg text-ink-secondary leading-relaxed max-w-2xl mx-auto">
            Pesquise licitações reais em 16+ portais oficiais conversando por texto ou voz,
            cruze certidões no Cofre da Laura, gere dossiês A4 com citação literal de página e
            proteja sua margem com Stop-Loss e Reforma Tributária 2027.
          </p>

          {/* CTAs centralizados */}
          <div className="space-y-3 pt-1">
            <div className="flex flex-wrap items-center justify-center gap-3.5">
              <Link
                href="/boas-vindas"
                className="h-12 px-7 rounded-xl bg-brand hover:bg-brand-hover text-white text-sm font-semibold inline-flex items-center gap-2 transition-all shadow-[0_0_28px_rgba(220,38,38,0.42)] hover:shadow-[0_0_42px_rgba(220,38,38,0.65)] hover:-translate-y-0.5"
              >
                <span>Testar grátis por 15 dias</span>
                <ArrowRight size={16} strokeWidth={2} />
              </Link>
              <Link
                href="/login"
                className="h-12 px-6 rounded-xl bg-elevated/90 dark:bg-[#0B0E16]/85 hover:bg-surface dark:hover:bg-white/[0.1] border border-hairline-strong dark:border-white/15 text-ink text-sm font-medium inline-flex items-center gap-2 backdrop-blur-md transition-colors"
              >
                <span>Já tenho conta</span>
              </Link>
            </div>
            <p className="text-xs text-ink-muted">
              Planos a partir de R$ 147/mês após o teste gratuito · Sem cartão para começar.
            </p>
          </div>

          {/* Métricas em cards glassmorphic */}
          <div className="grid grid-cols-3 gap-3 sm:gap-5 pt-2 w-full max-w-2xl">
            <SpotlightCard className="rounded-xl border border-hairline dark:border-white/12 bg-surface/80 dark:bg-[#0B0E16]/75 backdrop-blur-md px-4 py-3.5 text-center shadow-lg">
              <p
                className="text-2xl sm:text-3xl font-bold text-ink tabular-nums"
                style={{ fontFamily: "'Space Grotesk', sans-serif" }}
              >
                <CountUp to={16} suffix="+" />
              </p>
              <p className="text-[11px] sm:text-xs text-ink-muted mt-0.5">Portais monitorados</p>
            </SpotlightCard>
            <SpotlightCard className="rounded-xl border border-hairline dark:border-white/12 bg-surface/80 dark:bg-[#0B0E16]/75 backdrop-blur-md px-4 py-3.5 text-center shadow-lg">
              <p
                className="text-2xl sm:text-3xl font-bold text-ink tabular-nums"
                style={{ fontFamily: "'Space Grotesk', sans-serif" }}
              >
                <CountUp to={27} suffix=" UFs" />
              </p>
              <p className="text-[11px] sm:text-xs text-ink-muted mt-0.5">Radar Brasil ao vivo</p>
            </SpotlightCard>
            <SpotlightCard className="rounded-xl border border-hairline dark:border-white/12 bg-surface/80 dark:bg-[#0B0E16]/75 backdrop-blur-md px-4 py-3.5 text-center shadow-lg">
              <p
                className="text-2xl sm:text-3xl font-bold text-ink tabular-nums"
                style={{ fontFamily: "'Space Grotesk', sans-serif" }}
              >
                <CountUp to={944} />
              </p>
              <p className="text-[11px] sm:text-xs text-ink-muted mt-0.5">Artigos do Planalto</p>
            </SpotlightCard>
          </div>
        </div>

        {/* Indicador sutil de scroll no rodapé da Hero 100svh */}
        <div className="relative z-10 pb-5 flex justify-center">
          <a
            href="#vitrine"
            className="inline-flex flex-col items-center gap-1 text-[11px] font-medium text-ink-muted hover:text-ink transition-colors group"
          >
            <span>Role para explorar o Ciclo 360º</span>
            <ChevronDown size={15} className="animate-bounce text-brand-ink" />
          </a>
        </div>
      </section>

      {/* VITRINE INTERATIVA DAS 7 MARCAS & CICLO 360º */}
      <section id="vitrine" className="w-full max-w-7xl mx-auto px-4 sm:px-6 pt-12 pb-4">
        <ToolsBrandCarousel variant="landing" />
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
            <SpotlightCard
              spotlightColor="rgba(220, 38, 38, 0.16)"
              className="rounded-xl border border-hairline-strong dark:border-white/12 bg-elevated dark:bg-[#0D1017] shadow-[0_20px_60px_rgba(0,0,0,0.4)]"
            >
              <div className="px-4 h-10 border-b border-hairline bg-surface/80 dark:bg-white/[0.03] flex items-center justify-between gap-2 text-xs text-ink-muted">
                <span className="font-medium text-ink truncate inline-flex items-center gap-2">
                  <span className="w-2 h-2 rounded-full bg-emerald-500 animate-pulse" />
                  Oráculo Nacional · Ao vivo
                </span>
                <DecryptedText
                  text="PNCP · PCP · DOU · OBSCURA"
                  className="font-mono text-[10.5px] tracking-wider text-ink-muted shrink-0"
                />
              </div>
              <div className="aspect-video w-full overflow-hidden bg-[#090B10]">
                <img
                  src="/blog/pncp-radar-ia.jpg"
                  alt="Radar Nacional PNCP e Oráculo Multi-Portal Prospect-On"
                  className="w-full h-full object-cover"
                />
              </div>
            </SpotlightCard>
          </div>
        </div>

        {/* Bloco 2: Cofre Multi-Empresa */}
        <div className="grid grid-cols-1 lg:grid-cols-12 gap-10 items-center">
          <div className="lg:col-span-7 order-2 lg:order-1">
            <SpotlightCard
              spotlightColor="rgba(16, 185, 129, 0.14)"
              className="rounded-xl border border-hairline-strong dark:border-white/12 bg-elevated dark:bg-[#0D1017] shadow-[0_20px_60px_rgba(0,0,0,0.4)]"
            >
              <div className="px-4 h-10 border-b border-hairline bg-surface/80 dark:bg-white/[0.03] flex items-center justify-between gap-2 text-xs text-ink-muted">
                <span className="font-medium text-ink truncate inline-flex items-center gap-2">
                  <span className="w-2 h-2 rounded-full bg-emerald-500" />
                  Cofre Multi-Empresa (Laura) · Auditoria Ativa
                </span>
                <span className="font-mono text-[10.5px] tracking-wider text-ink-muted shrink-0">
                  CNPJ · CND · ATESTADOS
                </span>
              </div>
              <div className="aspect-video w-full overflow-hidden bg-[#090B10]">
                <img
                  src="/blog/habilitacao-cofre.jpg"
                  alt="Cofre Multi-Empresa da Laura e controle documental"
                  className="w-full h-full object-cover"
                />
              </div>
            </SpotlightCard>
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
        <RevealOnScroll>
          <div id="agentes" className="grid grid-cols-1 md:grid-cols-3 gap-6 pt-4">
            <SpotlightCard className="bg-elevated border border-hairline rounded-xl p-6 space-y-3">
              <Scale size={20} strokeWidth={1.5} className="text-brand-ink" />
              <h4 className="text-base font-semibold text-ink">Dr. Li · Edital e Jurídico</h4>
              <p className="text-xs text-ink-secondary leading-relaxed">
                Pergunte ao Edital em memória RAM com citação literal da página e gere minutas de
                Esclarecimento, Impugnação e Recurso na Lei nº 14.133/2021.
              </p>
            </SpotlightCard>

            <SpotlightCard className="bg-elevated border border-hairline rounded-xl p-6 space-y-3">
              <Kanban size={20} strokeWidth={1.5} className="text-brand-ink" />
              <h4 className="text-base font-semibold text-ink">Kanban MCP via Chat</h4>
              <p className="text-xs text-ink-secondary leading-relaxed">
                Diga &quot;quero participar da oportunidade 1&quot; ou &quot;move para Proposta
                Enviada&quot; e o Oráculo registra e atualiza todo o seu funil automaticamente.
              </p>
            </SpotlightCard>

            <SpotlightCard className="bg-elevated border border-hairline rounded-xl p-6 space-y-3">
              <Radio size={20} strokeWidth={1.5} className="text-brand-ink" />
              <h4 className="text-base font-semibold text-ink">Atlas &amp; Sala Sentinela</h4>
              <p className="text-xs text-ink-secondary leading-relaxed">
                Benchmark de preços PNCP/CATMAT sem outliers e simulador de lances ao vivo com
                trava de Stop-Loss pela margem mínima da empresa.
              </p>
            </SpotlightCard>
          </div>
        </RevealOnScroll>
      </section>

      {/* SEÇÃO: MONTE SEU TESTE GRATUITO DE 15 DIAS */}
      <section
        id="teste-gratis"
        className="border-y border-hairline bg-surface/60 py-16 lg:py-20 px-4 sm:px-6"
      >
        <div className="max-w-5xl mx-auto space-y-6">
          <div className="rounded-2xl bg-elevated border border-hairline p-8 sm:p-10 text-center space-y-5 shadow-lg">
            <p className="text-xs font-medium text-brand-ink">
              Experimente na prática antes de escolher um plano
            </p>
            <h2 className="text-3xl font-semibold text-ink tracking-tight">
              Monte seu teste gratuito de 15 dias em menos de 1 minuto
            </h2>
            <p className="text-sm text-ink-secondary max-w-2xl mx-auto leading-relaxed">
              Conheça cada ferramenta do Prospect-On, libere o Oráculo PNCP, Cofre da Laura,
              Dossiê A4 (Dr. Li) e Kanban sem cadastrar cartão de crédito.
            </p>
            <div className="flex flex-wrap items-center justify-center gap-3 pt-1">
              <Link
                href="/boas-vindas"
                className="h-11 px-6 rounded-lg bg-brand hover:bg-brand-hover text-white text-sm font-medium inline-flex items-center gap-2 transition-colors"
              >
                <span>Começar teste grátis de 15 dias</span>
                <ArrowRight size={16} strokeWidth={1.5} />
              </Link>
              <Link
                href="/login"
                className="h-11 px-5 rounded-lg bg-surface hover:bg-canvas border border-hairline-strong text-ink text-sm font-medium inline-flex items-center transition-colors"
              >
                Já tenho conta
              </Link>
            </div>
            <p className="text-xs text-ink-muted">
              Planos a partir de R$ 147/mês disponíveis dentro da plataforma após o período gratuito.
            </p>
          </div>

        </div>
      </section>

      {/* SUITE 2026: REFORMA TRIBUTÁRIA (LC 214/2025), VADE MECUM OFICIAL & MCP */}
      <section className="max-w-7xl mx-auto px-4 sm:px-6 pb-8 space-y-6">
        <ReformaMcpSpotlightBanner variant="blog" />
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4 text-xs">
          <SpotlightCard className="rounded-xl border border-hairline bg-elevated p-5 space-y-2">
            <p className="text-[11px] font-semibold text-brand-ink">LC nº 214/2025 · Receita Federal</p>
            <h3 className="text-sm font-semibold text-ink">Calculadora CBS/IBS &amp; Stop-Loss</h3>
            <p className="text-ink-secondary leading-relaxed">
              Simule a transição tributária 2026–2033 por UF do órgão comprador e trave o preço mínimo de lance sem corroer sua margem.
            </p>
          </SpotlightCard>
          <SpotlightCard className="rounded-xl border border-hairline bg-elevated p-5 space-y-2">
            <p className="text-[11px] font-semibold text-brand-ink">Planalto Oficial + ctresb/leis</p>
            <h3 className="text-sm font-semibold text-ink">Vade Mecum (944 arts.) &amp; Reequilíbrio Art. 124</h3>
            <p className="text-ink-secondary leading-relaxed">
              Dr. Li consulta literalmente a Lei 14.133, LC 123 e LC 214 e gera Requerimento de Reequilíbrio Econômico-Financeiro em PDF A4.
            </p>
          </SpotlightCard>
          <SpotlightCard className="rounded-xl border border-hairline bg-elevated p-5 space-y-2">
            <p className="text-[11px] font-semibold text-brand-ink">Protocolo MCP · Agentes Autônomos</p>
            <h3 className="text-sm font-semibold text-ink">Integração MCP para Hermes &amp; IAs</h3>
            <p className="text-ink-secondary leading-relaxed">
              Conecte agentes externos via MCP para pesquisar editais, consultar artigos oficiais, simular CBS/IBS e gerar PDFs A4 automaticamente.
            </p>
          </SpotlightCard>
        </div>
        <MonitoredEcosystemBanner />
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

      {/* CONTEÚDO & BLOG */}
      <section className="max-w-7xl mx-auto px-4 sm:px-6 pb-16 lg:pb-20">
        <div className="rounded-2xl border border-hairline bg-elevated p-6 sm:p-8 space-y-6">
          <div className="flex flex-wrap items-end justify-between gap-4">
            <div className="space-y-1">
              <p className="text-xs font-medium text-brand-ink">Conteúdo especializado</p>
              <h2 className="text-2xl font-semibold text-ink tracking-tight">
                Blog Prospect-On · Lei 14.133 e Fontes Oficiais
              </h2>
            </div>
            <Link
              href="/blog"
              className="h-9 px-4 rounded-lg bg-surface hover:bg-canvas border border-hairline-strong text-xs font-medium text-ink inline-flex items-center gap-1.5"
            >
              <span>Ver todos os artigos</span>
              <ArrowRight size={14} />
            </Link>
          </div>
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4 text-xs">
            {[
              {
                tag: "Guia Prático · Lei 14.133",
                title: "Dispensa Eletrônica na Lei nº 14.133/2021: como funciona e como participar",
                slug: "dispensa-eletronica-lei-14133-passo-a-passo",
                img: "/blog/foto-dispensa.jpg",
              },
              {
                tag: "Fonte Oficial · PNCP / Gov.br",
                title: "PNCP: como acompanhar avisos, editais e retificações oficiais sem perder prazos",
                slug: "pncp-como-acompanhar-avisos-e-editais-oficiais",
                img: "/blog/pncp-radar-ia.jpg",
              },
              {
                tag: "Guia de Habilitação · Cofre",
                title: "Habilitação, Certidões e Atestados (TCU/AGU): o checklist para não ser desclassificado",
                slug: "checklist-certidoes-habilitacao-licitacoes",
                img: "/blog/habilitacao-cofre.jpg",
              },
            ].map((art) => (
              <SpotlightCard
                key={art.slug}
                className="group rounded-xl border border-hairline bg-surface overflow-hidden"
              >
                <Link
                  href={`/blog/${art.slug}`}
                  className="flex flex-col justify-between h-full"
                >
                  <div>
                    <div className="aspect-video bg-[#090B10] overflow-hidden relative">
                      <img
                        src={art.img}
                        alt={art.title}
                        className="w-full h-full object-cover transition-transform duration-500 group-hover:scale-105"
                      />
                      <div className="pointer-events-none absolute inset-0 bg-gradient-to-t from-black/50 via-transparent to-transparent" />
                    </div>
                    <div className="p-4 space-y-2">
                      <span className="text-[11px] font-medium text-brand-ink block">{art.tag}</span>
                      <p className="text-sm font-semibold text-ink leading-snug group-hover:text-brand-ink transition-colors">{art.title}</p>
                    </div>
                  </div>
                  <div className="px-4 pb-4">
                    <span className="text-xs text-brand-ink inline-flex items-center gap-1 font-medium">
                      Ler artigo <ArrowRight size={12} className="transition-transform group-hover:translate-x-0.5" />
                    </span>
                  </div>
                </Link>
              </SpotlightCard>
            ))}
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
              <p className="font-semibold text-ink">Acesso &amp; Teste</p>
              <div className="flex flex-col gap-2 text-ink-secondary">
                <Link href="/boas-vindas" className="text-brand-ink font-medium hover:underline">
                  Testar grátis por 15 dias
                </Link>
                <Link href="/blog" className="hover:text-ink">
                  Blog Prospect-On
                </Link>
                <Link href="/login" className="hover:text-ink">
                  Acessar minha conta
                </Link>
                <span className="text-[11px] text-ink-muted">
                  Planos a partir de R$ 147/mês após o teste
                </span>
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
