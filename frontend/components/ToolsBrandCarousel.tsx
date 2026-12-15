"use client";

import React, { useEffect, useState } from "react";
import Link from "next/link";
import {
  ArrowRight,
  ChevronLeft,
  ChevronRight,
  Pause,
  Play,
  ShieldCheck,
} from "lucide-react";

export interface BrandToolSlide {
  id: string;
  name: string;
  suite: string;
  tagline: string;
  description: string;
  proof: string;
  logo: string;
  bannerBg: string;
  panelHref: string;
  panelCta: string;
}

const BRAND_SLIDES: BrandToolSlide[] = [
  {
    id: "ciclo-360",
    name: "Ciclo 360º · Prospect-On",
    suite: "Orquestração Completa via Oráculo",
    tagline: "Da descoberta do edital ao relatório A4 pronto para disputar",
    description:
      "Cruza em um único comando sua empresa ativa (Cofre da Laura), o edital no Kanban, preços do Mercado Atlas, impacto 2027 (LC 214/2025) e trava Stop-Loss, salvando o relatório A4 no Dr. Li.",
    proof: "9 ferramentas conectadas · PDF A4 + WhatsApp",
    logo: "/tools/logo-ciclo-360.webp",
    bannerBg: "/banners/tools/banner-ciclo-360.webp",
    panelHref:
      "/captacao-oportunidades?tab=search&q=Execute%20uma%20an%C3%A1lise%20completa%20Ciclo%20360%C2%BA%20com%20minha%20empresa%20ativa",
    panelCta: "Acionar Ciclo 360º no Oráculo",
  },
  {
    id: "calculadora-2027",
    name: "Calculadora 2027 · Dr. Li",
    suite: "Escritório do Dr. Li",
    tagline: "Proteja sua margem antes da virada da Reforma Tributária",
    description:
      "Simula CBS, IBS, extinção do PIS/COFINS e Simples Nacional por dentro do DAS (Art. 41 da LC 214/2025), calculando o Piso Seguro de Lance e o comparativo real entre regimes.",
    proof: "Base LC 214/2025 · Metodologia Receita Federal",
    logo: "/dr-li/logo-calculadora-2027.webp",
    bannerBg: "/banners/tools/banner-calculadora-2027.webp",
    panelHref: "/dr-li?tab=calculadora",
    panelCta: "Abrir Calculadora 2027",
  },
  {
    id: "codigo-licitatorio",
    name: "Código Licitatório · Dr. Li",
    suite: "Escritório do Dr. Li",
    tagline: "Segurança jurídica prática sem perder horas procurando leis",
    description:
      "6 playbooks prontos para impugnação, recurso, inexequibilidade, reequilíbrio, empate ficto e dispensa — respaldados nos 944 artigos oficiais do Planalto com peça A4 pronta.",
    proof: "Lei 14.133/2021 · LC 123/2006 · LC 214/2025",
    logo: "/dr-li/logo-codigo-licitatorio.webp",
    bannerBg: "/banners/tools/banner-codigo-licitatorio.webp",
    panelHref: "/dr-li?tab=codigo",
    panelCta: "Abrir Código Licitatório",
  },
  {
    id: "dossies-a4",
    name: "Dossiês & Relatórios A4 · Dr. Li",
    suite: "Escritório do Dr. Li",
    tagline: "Toda a inteligência do edital organizada para decisão rápida",
    description:
      "Central executiva com parecer de aptidão real, cronograma de sessão, check-up fiscal 2027, peças jurídicas e Relatórios do Ciclo 360º — prontos para PDF A4 ou WhatsApp.",
    proof: "Zero dados inventados · Citação real de página",
    logo: "/dr-li/logo-dossies-a4.webp",
    bannerBg: "/banners/tools/banner-dossies-a4.webp",
    panelHref: "/dr-li?tab=dossies",
    panelCta: "Abrir Central de Dossiês A4",
  },
  {
    id: "boletim-argos",
    name: "Boletim Argos · Radar Diário",
    suite: "Inteligência Contínua",
    tagline: "Oportunidades do seu CNAE chegam filtradas todos os dias",
    description:
      "Varre automaticamente PNCP, Compras.gov.br, Portal de Compras Públicas, DOU Seção 3 e Querido Diário cruzando com o CNAE e a UF da sua empresa para envio por e-mail ou WhatsApp.",
    proof: "Multi-portal oficial · Filtro por CNAE e UF",
    logo: "/tools/logo-boletim-argos.webp",
    bannerBg: "/banners/tools/banner-boletim-argos.webp",
    panelHref: "/boletins",
    panelCta: "Abrir Boletim Argos",
  },
  {
    id: "mercado-atlas",
    name: "Mercado Atlas · Preços & CATMAT",
    suite: "Inteligência de Mercado",
    tagline: "Descubra o preço real praticado antes de montar sua proposta",
    description:
      "Calcula média e mediana sem outliers em editais e atas reais do PNCP, mapeia órgãos compradores e contratos vencendo em 90 dias, e consulta códigos oficiais CATMAT/CATSER.",
    proof: "Mediana sem outliers · CATMAT/CATSER oficial",
    logo: "/tools/logo-mercado-atlas.webp",
    bannerBg: "/banners/tools/banner-mercado-atlas.webp",
    panelHref: "/mercado",
    panelCta: "Abrir Mercado Atlas",
  },
  {
    id: "sala-sentinela",
    name: "Sala Sentinela · Disputa & Stop-Loss",
    suite: "Operação de Pregão",
    tagline: "Dispute lances sem cair no prejuízo ou na inexequibilidade",
    description:
      "Simula sua escada tática de lances em tempo real travando o piso mínimo pela margem da empresa ativa e alertando abaixo de 75% do estimado (Art. 59 § 4º da Lei 14.133/2021).",
    proof: "Trava Stop-Loss · Alerta Art. 59 § 4º (75%)",
    logo: "/tools/logo-sala-sentinela.webp",
    bannerBg: "/banners/tools/banner-sala-sentinela.webp",
    panelHref: "/sala-disputa",
    panelCta: "Abrir Sala Sentinela",
  },
  {
    id: "sicaf-certificado",
    name: "SICAF & Certificado · Laura",
    suite: "Habilitação Federal & ICP-Brasil",
    tagline: "Destrave seu CNPJ para vender ao Governo Federal com segurança",
    description:
      "Consulta oficial do CNPJ no Compras.gov.br, auditoria automática dos 6 Níveis do SICAF pelo Cofre da Laura e emissão rápida de e-CPF e e-CNPJ ICP-Brasil via CertisignClub.",
    proof: "API Compras.gov.br · Parceiro CertisignClub",
    logo: "/tools/logo-sicaf-certificado.webp",
    bannerBg: "/banners/tools/banner-sicaf-certificado.webp",
    panelHref: "/sicaf",
    panelCta: "Abrir Central SICAF & Certificado",
  },
  {
    id: "assessoria-mentoria",
    name: "Assessoria & Mentoria · Prospect-On",
    suite: "Serviços Especializados & VIP",
    tagline: "Acompanhamento humano do SICAF ao contrato assinado com o Governo",
    description:
      "Pacotes Start SICAF (6 Níveis), Mentoria Estratégica & Precificação Reforma 2027 e Operação VIP High-Ticket com checkout Asaas e atendimento direto no WhatsApp.",
    proof: "Start R$ 497 · Pro R$ 997 · VIP R$ 19.997",
    logo: "/tools/logo-assessoria-mentoria.webp",
    bannerBg: "/banners/tools/banner-assessoria-mentoria.webp",
    panelHref: "/assessoria",
    panelCta: "Conhecer Assessoria & Mentoria",
  },
];

interface ToolsBrandCarouselProps {
  variant: "panel" | "landing";
}

export default function ToolsBrandCarousel({ variant }: ToolsBrandCarouselProps) {
  const [activeIdx, setActiveIdx] = useState(0);
  const [paused, setPaused] = useState(false);

  useEffect(() => {
    if (paused) return;
    const timer = setInterval(() => {
      setActiveIdx((prev) => (prev + 1) % BRAND_SLIDES.length);
    }, 6000);
    return () => clearInterval(timer);
  }, [paused]);

  const current = BRAND_SLIDES[activeIdx];
  const goPrev = () =>
    setActiveIdx((prev) => (prev - 1 + BRAND_SLIDES.length) % BRAND_SLIDES.length);
  const goNext = () => setActiveIdx((prev) => (prev + 1) % BRAND_SLIDES.length);

  return (
    <section
      aria-label="Vitrine de Ferramentas Prospect-On"
      onMouseEnter={() => setPaused(true)}
      onMouseLeave={() => setPaused(false)}
      className={`w-full relative overflow-hidden rounded-2xl border border-white/[0.1] bg-[#090A0E] text-white shadow-[0_24px_70px_rgba(0,0,0,0.45)] ${
        variant === "landing"
          ? "h-[400px] sm:h-[400px] lg:h-[420px]"
          : "h-[380px] sm:h-[340px] lg:h-[360px]"
      }`}
    >
      {/* Imagem de fundo temática em tela cheia (com transição suave) */}
      <img
        key={current.bannerBg}
        src={current.bannerBg}
        alt=""
        aria-hidden="true"
        className="absolute inset-0 w-full h-full object-cover object-right select-none pointer-events-none transition-opacity duration-500"
      />

      {/* Véu gradiente protetor obsidiana: garante 100% de leitura à esquerda sem esconder a cena à direita */}
      <div
        aria-hidden="true"
        className="pointer-events-none absolute inset-0 bg-gradient-to-r from-[#090A0E] via-[#090A0E]/92 sm:via-[#090A0E]/82 to-[#090A0E]/35 sm:to-transparent"
      />
      <div
        aria-hidden="true"
        className="pointer-events-none absolute inset-0 bg-gradient-to-t from-[#090A0E]/75 via-transparent to-[#090A0E]/35"
      />

      {/* Conteúdo padronizado e limpo */}
      <div className="relative z-10 h-full flex flex-col justify-between p-6 sm:p-8 lg:p-10">
        {/* Topo: Assinatura discreta da marca + Controles (Pausar / Voltar / Avançar) */}
        <div className="flex items-center justify-between gap-3">
          <div className="inline-flex items-center gap-2.5 px-3 py-1.5 rounded-full bg-[#090A0E]/75 backdrop-blur-md border border-white/15">
            <img
              src={current.logo}
              alt={current.name}
              width={22}
              height={22}
              className="w-5 h-5 rounded-md object-cover shrink-0"
            />
            <span className="text-[11px] font-semibold uppercase tracking-wider text-red-400">
              {current.suite}
            </span>
          </div>

          <div className="flex items-center gap-1.5">
            <span className="px-2.5 py-1 rounded-lg bg-[#090A0E]/75 backdrop-blur-md border border-white/15 text-[11px] font-mono text-zinc-300 tabular-nums">
              {activeIdx + 1} / {BRAND_SLIDES.length}
            </span>
            <button
              type="button"
              onClick={() => setPaused((p) => !p)}
              title={paused ? "Retomar rotação automática" : "Pausar rotação"}
              aria-label={paused ? "Retomar rotação" : "Pausar rotação"}
              className="w-8 h-8 rounded-lg border border-white/15 bg-[#090A0E]/75 backdrop-blur-md hover:bg-white/15 text-zinc-200 flex items-center justify-center transition-colors cursor-pointer"
            >
              {paused ? <Play size={13} /> : <Pause size={13} />}
            </button>
            <button
              type="button"
              onClick={goPrev}
              aria-label="Banner anterior"
              className="w-8 h-8 rounded-lg border border-white/15 bg-[#090A0E]/75 backdrop-blur-md hover:bg-white/15 text-zinc-200 flex items-center justify-center transition-colors cursor-pointer"
            >
              <ChevronLeft size={15} />
            </button>
            <button
              type="button"
              onClick={goNext}
              aria-label="Próximo banner"
              className="w-8 h-8 rounded-lg border border-white/15 bg-[#090A0E]/75 backdrop-blur-md hover:bg-white/15 text-zinc-200 flex items-center justify-center transition-colors cursor-pointer"
            >
              <ChevronRight size={15} />
            </button>
          </div>
        </div>

        {/* Copy principal alinhada à esquerda (área escura protegida) */}
        <div className="max-w-xl space-y-2.5 my-auto py-2">
          <h3
            className="text-2xl sm:text-3xl font-bold tracking-[-0.03em] text-white leading-tight"
            style={{
              fontFamily:
                "'Plus Jakarta Sans', 'Space Grotesk', var(--font-sans), sans-serif",
            }}
          >
            {current.name}
          </h3>
          <p className="text-[15px] sm:text-base font-medium text-zinc-200 leading-snug">
            {current.tagline}
          </p>
          <p className="text-sm sm:text-[15px] text-zinc-400 leading-relaxed line-clamp-3">
            {current.description}
          </p>
        </div>

        {/* Rodapé limpo: CTA alinhado à identidade Prospect-On + selo de prova real */}
        <div className="flex flex-wrap items-center gap-3">
          {variant === "panel" ? (
            <Link
              href={current.panelHref}
              className="h-10 px-5 rounded-full bg-[#D00000] hover:bg-[#B00000] text-white text-sm font-semibold inline-flex items-center gap-2 shadow-lg shadow-red-900/30 transition-colors"
            >
              <span>{current.panelCta}</span>
              <ArrowRight size={15} />
            </Link>
          ) : (
            <>
              <Link
                href="/boas-vindas"
                className="h-10 px-5 rounded-full bg-white hover:bg-zinc-200 text-zinc-950 text-sm font-semibold inline-flex items-center gap-2 transition-colors"
              >
                <span>Testar grátis por 15 dias</span>
                <ArrowRight size={15} />
              </Link>
              <Link
                href="/planos"
                className="h-10 px-4 rounded-full border border-white/20 bg-[#090A0E]/70 backdrop-blur-md hover:bg-white/15 text-zinc-100 text-sm font-medium inline-flex items-center transition-colors"
              >
                Ver planos
              </Link>
            </>
          )}

          <span className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-full border border-white/15 bg-[#090A0E]/75 backdrop-blur-md text-xs text-zinc-300">
            <ShieldCheck size={14} className="text-[#E53935] shrink-0" />
            <span>{current.proof}</span>
          </span>
        </div>
      </div>

      {/* Linha de progresso discreta de 2px na borda inferior */}
      <div className="pointer-events-none absolute bottom-0 inset-x-0 h-[2px] bg-white/10">
        <div
          className="h-full bg-gradient-to-r from-[#D00000] to-[#EF4444] transition-all duration-500"
          style={{ width: `${((activeIdx + 1) / BRAND_SLIDES.length) * 100}%` }}
        />
      </div>
    </section>
  );
}
