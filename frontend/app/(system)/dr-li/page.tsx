"use client";

import React, { useEffect, useState } from "react";
import Link from "next/link";
import {
  ArrowRight,
  BookOpen,
  Calculator,
  Check,
  Copy,
  ExternalLink,
  FileText,
  MessageCircle,
  Printer,
  Scale,
  Search,
  Sparkles,
} from "lucide-react";
import { IconDrLi } from "../../../components/ProspectIcons";
import DrLiCalculadora2027, { DrLiQuotaStatus } from "../../../components/DrLiCalculadora2027";
import DrLiCredibilitySeals from "../../../components/DrLiCredibilitySeals";
import { api } from "../../../lib/api";

type DrLiTab = "overview" | "calculadora" | "codigo" | "dossies";

interface LegalArticle {
  norm_id: string;
  norm_short: string;
  norm_title: string;
  category: string;
  article: string;
  label: string;
  text: string;
  source_url: string;
  repo_url: string;
}

const TOOL_CARDS: Array<{
  id: DrLiTab;
  title: string;
  badge: string;
  logo: string;
  summary: string;
  cta: string;
  highlight?: boolean;
}> = [
  {
    id: "calculadora",
    title: "Calculadora 2027 · Dr. Li",
    badge: "Reforma Tributária · LC 214/2025",
    logo: "/dr-li/logo-calculadora-2027.webp",
    summary:
      "Simule o fim do PIS/COFINS e a entrada da CBS + IBS em 2027 com um botão liga/desliga. Calcule seu piso seguro de lance (Stop-Loss), vincule à empresa ou edital e gere o Check-up ou Pedido de Reequilíbrio (Art. 124) em PDF A4 e WhatsApp.",
    cta: "Abrir Calculadora 2027",
    highlight: true,
  },
  {
    id: "codigo",
    title: "Código Licitatório · Dr. Li",
    badge: "944 artigos oficiais · Planalto",
    logo: "/dr-li/logo-codigo-licitatorio.webp",
    summary:
      "Motor jurídico verificado com a Lei nº 14.133/2021, LC nº 123/2006 (ME/EPP) e LC nº 214/2025. Embasa automaticamente os relatórios A4 do Dr. Li e permite consultas rápidas por situação prática de pregão.",
    cta: "Abrir Código Licitatório",
  },
  {
    id: "dossies",
    title: "Dossiês & Relatórios A4 · Dr. Li",
    badge: "Central de Documentos A4 & WhatsApp",
    logo: "/dr-li/logo-dossies-a4.webp",
    summary:
      "Todos os seus Check-ups Tributários 2027, Requerimentos de Reequilíbrio (Art. 124) e Dossiês Executivos de Editais reunidos num só lugar — prontos para baixar em PDF A4 ou enviar pelo WhatsApp.",
    cta: "Abrir Dossiês & Relatórios A4",
  },
];

export default function DrLiCentralPage() {
  const [activeTab, setActiveTab] = useState<DrLiTab>("overview");
  const [calcDefaultMode, setCalcDefaultMode] = useState<"CHECKUP_PRE_PREGAO" | "REEQUILIBRIO_ART124">(
    "CHECKUP_PRE_PREGAO"
  );

  // Cota & Relatórios recentes do Dr. Li
  const [quota, setQuota] = useState<DrLiQuotaStatus | null>(null);

  // Estado Código Licitatório
  const [normsInfo, setNormsInfo] = useState<any>(null);
  const [legalQuery, setLegalQuery] = useState("");
  const [selectedNorm, setSelectedNorm] = useState("");
  const [articles, setArticles] = useState<LegalArticle[]>([]);
  const [loadingLegal, setLoadingLegal] = useState(false);
  const [copiedId, setCopiedId] = useState("");

  useEffect(() => {
    if (typeof window !== "undefined") {
      const sp = new URLSearchParams(window.location.search);
      const t = sp.get("tab");
      if (t === "calculadora") {
        setActiveTab("calculadora");
      } else if (t === "reequilibrio") {
        setCalcDefaultMode("REEQUILIBRIO_ART124");
        setActiveTab("calculadora");
      } else if (t === "vademecum" || t === "codigo") {
        setActiveTab("codigo");
      } else if (t === "dossies") {
        setActiveTab("dossies");
      } else if (t === "overview") {
        setActiveTab("overview");
      }
    }

    api
      .getLegalNorms()
      .then((r) => (r.ok ? r.json() : null))
      .then((d) => d && setNormsInfo(d))
      .catch(() => {});

    api
      .getDrLiQuota()
      .then((r) => (r.ok ? r.json() : null))
      .then((d) => d && setQuota(d))
      .catch(() => {});
  }, []);

  const runLegalSearch = async (qStr = legalQuery, normStr = selectedNorm) => {
    setLoadingLegal(true);
    try {
      const res = await api.searchLegalArticles(qStr, normStr, 15);
      if (res.ok) {
        const d = await res.json();
        setArticles(d.items || []);
      }
    } catch {
    } finally {
      setLoadingLegal(false);
    }
  };

  useEffect(() => {
    if (activeTab === "codigo") {
      runLegalSearch(legalQuery, selectedNorm);
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [activeTab, selectedNorm]);

  const handleCopyArticle = async (art: LegalArticle) => {
    const formatted = `${art.label} (${art.norm_title})\n${art.text}\nFonte oficial: ${art.source_url}`;
    try {
      await navigator.clipboard.writeText(formatted);
      setCopiedId(`${art.norm_id}-${art.article}`);
      setTimeout(() => setCopiedId(""), 2500);
    } catch {}
  };

  const handlePrintSavedReport = (title: string, reportText: string) => {
    if (!reportText) return;
    const w = window.open("", "_blank", "width=880,height=980");
    if (!w) return;
    const safeTitle = String(title || "Relatório A4 · Dr. Li").replace(/</g, "&lt;");
    const safeBody = String(reportText).replace(/</g, "&lt;");
    w.document.write(`<!doctype html><html lang="pt-BR"><head><meta charset="utf-8" /><title>${safeTitle}</title>
      <style>
        @page { size: A4; margin: 18mm; }
        body { font-family: "Segoe UI", Arial, sans-serif; color: #0f172a; line-height: 1.55; font-size: 11.5px; }
        .header { display:flex; align-items:center; justify-content:space-between; border-bottom: 2px solid #E04400; padding-bottom: 10px; margin-bottom: 16px; }
        .brand { font-size: 15px; font-weight: 800; color: #0f172a; }
        .sub { font-size: 10px; color: #475569; margin-top: 2px; }
        .seal { font-size: 9.5px; font-weight: 700; color: #9a3412; background: #fff7ed; border: 1px solid #fdba74; padding: 4px 8px; border-radius: 999px; }
        pre { white-space: pre-wrap; font-family: "Segoe UI", Arial, sans-serif; margin: 0; }
      </style></head><body>
      <div class="header">
        <div>
          <div class="brand">Dr. Li · Escritório Jurídico &amp; Tributário (Prospect-On)</div>
          <div class="sub">${safeTitle}</div>
        </div>
        <div class="seal">Base Verificada · LC 214/2025 &amp; Lei 14.133/2021</div>
      </div>
      <pre>${safeBody}</pre>
      </body></html>`);
    w.document.close();
    w.focus();
    w.print();
  };

  return (
    <div className="w-full max-w-[1440px] mx-auto px-4 sm:px-6 lg:px-8 py-6 space-y-6">
      {/* Cabeçalho do Escritório do Dr. Li + Navegação das 3 Ferramentas */}
      <div className="rounded-2xl border border-brand/25 bg-elevated p-5 sm:p-6 space-y-5">
        <div className="flex flex-wrap items-center justify-between gap-4">
          <div className="flex items-center gap-3.5">
            <IconDrLi size={46} />
            <div>
              <div className="flex flex-wrap items-center gap-2">
                <span className="inline-flex items-center gap-1.5 px-2.5 py-0.5 rounded-full bg-brand/12 text-brand-ink text-[11px] font-semibold">
                  Escritório do Dr. Li · {normsInfo?.total_articles || 944} artigos oficiais indexados
                </span>
              </div>
              <h1 className="text-xl font-bold text-ink mt-1 tracking-tight">
                Dr. Li · Inteligência Jurídica, Fiscal &amp; Relatórios A4
              </h1>
            </div>
          </div>

          <div className="flex flex-wrap items-center gap-2">
            <Link
              href="/planos"
              className="h-9 px-3.5 rounded-xl border border-amber-500/35 bg-amber-500/10 hover:bg-amber-500/20 text-amber-300 text-xs font-semibold inline-flex items-center gap-1.5 transition-colors"
            >
              <Sparkles size={13} />
              <span>Planos Ilimitados</span>
            </Link>
            <Link
              href="/captacao-oportunidades?tab=search"
              className="h-9 px-4 rounded-xl bg-brand hover:bg-brand-hover text-white text-xs font-semibold inline-flex items-center gap-2 transition-colors"
            >
              <span>Analisar Edital no PNCP</span>
              <ArrowRight size={14} />
            </Link>
          </div>
        </div>

        {/* Selos compactos no cabeçalho */}
        <DrLiCredibilitySeals compact />

        {/* Abas das 3 Ferramentas Oficiais do Dr. Li */}
        <div className="flex items-center gap-2 border-t border-hairline pt-4 overflow-x-auto">
          {[
            { id: "overview", label: "Escritório Dr. Li", Icon: Scale },
            { id: "calculadora", label: "Calculadora 2027 · Dr. Li", Icon: Calculator },
            { id: "codigo", label: "Código Licitatório · Dr. Li", Icon: BookOpen },
            { id: "dossies", label: "Dossiês & Relatórios A4 · Dr. Li", Icon: FileText },
          ].map((t) => {
            const Icon = t.Icon;
            return (
              <button
                key={t.id}
                type="button"
                onClick={() => setActiveTab(t.id as DrLiTab)}
                className={`h-9 px-3.5 rounded-xl text-xs font-semibold inline-flex items-center gap-1.5 transition-colors shrink-0 cursor-pointer ${
                  activeTab === t.id
                    ? "bg-brand text-white shadow-sm"
                    : "bg-surface border border-hairline text-ink-secondary hover:text-ink"
                }`}
              >
                <Icon size={14} />
                <span>{t.label}</span>
              </button>
            );
          })}
        </div>
      </div>

      {/* ABA 1: ESCRITÓRIO DR. LI (VITRINE DAS 3 FERRAMENTAS COM LOGOMARCA + RESUMO) */}
      {activeTab === "overview" && (
        <div className="space-y-5">
          <div className="grid grid-cols-1 lg:grid-cols-3 gap-4">
            {TOOL_CARDS.map((tool) => (
              <div
                key={tool.id}
                className={`rounded-2xl border p-5 flex flex-col justify-between gap-4 transition-all ${
                  tool.highlight
                    ? "border-brand/40 bg-gradient-to-b from-brand/[0.07] to-elevated shadow-lg"
                    : "border-hairline bg-elevated hover:border-hairline-strong"
                }`}
              >
                <div className="space-y-3.5">
                  <div className="flex items-center gap-3.5">
                    <img
                      src={tool.logo}
                      alt={`Logomarca ${tool.title}`}
                      className="w-14 h-14 rounded-2xl border border-amber-500/30 shadow-md shrink-0 object-cover"
                    />
                    <div className="min-w-0">
                      <span className="inline-block text-[10px] font-bold uppercase tracking-wider text-amber-400">
                        {tool.badge}
                      </span>
                      <h2 className="text-base font-bold text-ink leading-snug mt-0.5">
                        {tool.title}
                      </h2>
                    </div>
                  </div>

                  {/* Caixa com texto resumido da ferramenta */}
                  <div className="rounded-xl border border-hairline bg-surface/80 p-3.5">
                    <p className="text-xs text-ink-secondary leading-relaxed">{tool.summary}</p>
                  </div>
                </div>

                <div className="flex items-center justify-between gap-2 pt-1">
                  <button
                    type="button"
                    onClick={() => setActiveTab(tool.id)}
                    className={`h-9 px-4 rounded-xl text-xs font-semibold inline-flex items-center gap-1.5 transition-colors cursor-pointer ${
                      tool.highlight
                        ? "bg-brand hover:bg-brand-hover text-white"
                        : "bg-surface border border-hairline-strong hover:border-brand/50 text-ink"
                    }`}
                  >
                    <span>{tool.cta}</span>
                    <ArrowRight size={13} />
                  </button>

                  {tool.id === "calculadora" && !quota?.is_unlimited && (
                    <span className="text-[11px] text-ink-muted tabular-nums">
                      {quota?.sim_remaining ?? 10}/10 sim · {quota?.report_remaining ?? 3}/3 A4
                    </span>
                  )}
                </div>
              </div>
            ))}
          </div>

          <DrLiCredibilitySeals />
        </div>
      )}

      {/* ABA 2: CALCULADORA 2027 · DR. LI */}
      {activeTab === "calculadora" && (
        <DrLiCalculadora2027
          quota={quota}
          onQuotaUpdate={(q) => setQuota(q)}
          defaultReportMode={calcDefaultMode}
        />
      )}

      {/* ABA 3: CÓDIGO LICITATÓRIO · DR. LI */}
      {activeTab === "codigo" && (
        <div className="space-y-4">
          {/* Caixa de apresentação com Logo + Resumo */}
          <div className="rounded-2xl border border-hairline bg-elevated p-5 flex flex-col sm:flex-row sm:items-center gap-4">
            <img
              src="/dr-li/logo-codigo-licitatorio.webp"
              alt="Logomarca Código Licitatório · Dr. Li"
              className="w-16 h-16 rounded-2xl border border-amber-500/30 shadow-lg shrink-0 object-cover"
            />
            <div className="space-y-1">
              <span className="inline-block text-[10px] font-bold uppercase tracking-wider text-amber-400">
                Base Legal Verificada · Planalto ({normsInfo?.total_articles || 944} artigos)
              </span>
              <h2 className="text-lg font-bold text-ink">Código Licitatório · Dr. Li</h2>
              <p className="text-xs text-ink-secondary max-w-3xl leading-relaxed">
                Consulte em segundos os artigos oficiais da Lei nº 14.133/2021, LC nº 123/2006 (ME/EPP) e LC nº 214/2025 (Reforma Tributária). Esta base também alimenta automaticamente as citações literais dos <strong>Check-ups A4</strong> e <strong>Requerimentos</strong> do Dr. Li.
              </p>
            </div>
          </div>

          <div className="rounded-2xl border border-hairline bg-elevated p-5 space-y-4">
            <form
              onSubmit={(e) => {
                e.preventDefault();
                runLegalSearch(legalQuery, selectedNorm);
              }}
              className="flex flex-col sm:flex-row gap-2.5"
            >
              <div className="relative flex-1">
                <Search size={15} className="absolute left-3.5 top-1/2 -translate-y-1/2 text-ink-muted" />
                <input
                  type="text"
                  value={legalQuery}
                  onChange={(e) => setLegalQuery(e.target.value)}
                  placeholder="Busque por situação prática ou artigo (ex: 'Art. 67 atestado', 'sigiloso', 'empate ficto', 'reequilíbrio')..."
                  className="w-full h-10 pl-10 pr-4 rounded-xl border border-hairline-strong bg-surface text-xs text-ink placeholder:text-ink-muted focus:outline-none focus:border-brand"
                />
              </div>
              <select
                value={selectedNorm}
                onChange={(e) => setSelectedNorm(e.target.value)}
                className="h-10 px-3 rounded-xl border border-hairline-strong bg-surface text-xs text-ink focus:outline-none focus:border-brand"
              >
                <option value="">Todas as normas ({normsInfo?.total_articles || 944} arts.)</option>
                {(normsInfo?.norms || []).map((n: any) => (
                  <option key={n.id} value={n.id}>
                    {n.short_name} ({n.articles_count} arts.)
                  </option>
                ))}
              </select>
              <button
                type="submit"
                disabled={loadingLegal}
                className="h-10 px-5 rounded-xl bg-brand hover:bg-brand-hover text-white text-xs font-semibold transition-colors cursor-pointer"
              >
                {loadingLegal ? "Buscando..." : "Pesquisar"}
              </button>
            </form>

            <div className="flex items-center gap-1.5 flex-wrap text-[11px]">
              <span className="text-ink-muted mr-1">Situações frequentes:</span>
              {[
                { label: "Orçamento sigiloso (Art. 24)", q: "Art. 24 sigiloso" },
                { label: "Exigência de atestado (Art. 67)", q: "Art. 67 atestado" },
                { label: "Dispensa eletrônica (Art. 75)", q: "Art. 75 dispensa" },
                { label: "Reequilíbrio 2027 (Art. 124)", q: "Art. 124 reequilíbrio" },
                { label: "Impugnação de edital (Art. 164)", q: "Art. 164 impugnação" },
                { label: "Empate ficto ME/EPP", q: "empate ficto" },
              ].map((tag) => (
                <button
                  key={tag.label}
                  type="button"
                  onClick={() => {
                    setLegalQuery(tag.q);
                    runLegalSearch(tag.q, selectedNorm);
                  }}
                  className="px-2.5 py-1 rounded-full border border-hairline bg-surface hover:border-brand/40 text-ink-secondary hover:text-brand-ink transition-colors cursor-pointer"
                >
                  {tag.label}
                </button>
              ))}
            </div>
          </div>

          <div className="space-y-3">
            {articles.length === 0 && !loadingLegal && (
              <div className="rounded-2xl border border-hairline bg-elevated p-8 text-center text-xs text-ink-muted">
                Nenhum artigo encontrado para esta busca. Tente um dos atalhos acima.
              </div>
            )}
            {articles.map((art) => {
              const key = `${art.norm_id}-${art.article}`;
              return (
                <div
                  key={key}
                  className="rounded-2xl border border-hairline bg-elevated p-5 space-y-2.5"
                >
                  <div className="flex flex-wrap items-center justify-between gap-2">
                    <div>
                      <span className="text-xs font-bold text-brand-ink">{art.label}</span>
                      <span className="text-[11px] text-ink-muted ml-2">{art.norm_title}</span>
                    </div>
                    <div className="flex items-center gap-2">
                      <button
                        type="button"
                        onClick={() => handleCopyArticle(art)}
                        className="h-7 px-2.5 rounded-lg border border-hairline bg-surface hover:bg-hover text-[11px] text-ink-secondary inline-flex items-center gap-1 cursor-pointer"
                      >
                        {copiedId === key ? <Check size={12} className="text-emerald-400" /> : <Copy size={12} />}
                        <span>{copiedId === key ? "Copiado" : "Copiar citação"}</span>
                      </button>
                      <a
                        href={art.source_url}
                        target="_blank"
                        rel="noopener noreferrer"
                        className="h-7 px-2.5 rounded-lg border border-hairline bg-surface hover:bg-hover text-[11px] text-ink-secondary inline-flex items-center gap-1"
                      >
                        <span>Fonte oficial</span>
                        <ExternalLink size={11} />
                      </a>
                    </div>
                  </div>
                  <p className="text-xs text-ink-secondary whitespace-pre-wrap leading-relaxed">
                    {art.text}
                  </p>
                </div>
              );
            })}
          </div>

          <DrLiCredibilitySeals />
        </div>
      )}

      {/* ABA 4: DOSSIÊS & RELATÓRIOS A4 · DR. LI */}
      {activeTab === "dossies" && (
        <div className="space-y-4">
          {/* Caixa de apresentação com Logo + Resumo */}
          <div className="rounded-2xl border border-hairline bg-elevated p-5 flex flex-col sm:flex-row sm:items-center justify-between gap-4">
            <div className="flex items-start gap-4">
              <img
                src="/dr-li/logo-dossies-a4.webp"
                alt="Logomarca Dossiês & Relatórios A4 · Dr. Li"
                className="w-16 h-16 rounded-2xl border border-amber-500/30 shadow-lg shrink-0 object-cover"
              />
              <div className="space-y-1">
                <span className="inline-block text-[10px] font-bold uppercase tracking-wider text-amber-400">
                  Arquivo Executivo · PDF A4 &amp; WhatsApp
                </span>
                <h2 className="text-lg font-bold text-ink">Dossiês &amp; Relatórios A4 · Dr. Li</h2>
                <p className="text-xs text-ink-secondary max-w-2xl leading-relaxed">
                  Central com todos os <strong>Check-ups da Calculadora 2027</strong>, <strong>Requerimentos de Reequilíbrio (Art. 124)</strong> e acesso direto aos <strong>Dossiês Executivos de Editais</strong> do seu Kanban.
                </p>
              </div>
            </div>

            <div className="flex flex-wrap items-center gap-2 shrink-0">
              <button
                type="button"
                onClick={() => setActiveTab("calculadora")}
                className="h-9 px-3.5 rounded-xl bg-brand hover:bg-brand-hover text-white text-xs font-semibold inline-flex items-center gap-1.5 cursor-pointer"
              >
                <Calculator size={13} />
                <span>Novo Check-up 2027</span>
              </button>
              <Link
                href="/captacao-oportunidades?tab=saved"
                className="h-9 px-3.5 rounded-xl border border-hairline-strong bg-surface hover:bg-hover text-ink text-xs font-semibold inline-flex items-center gap-1.5"
              >
                <span>Dossiês no Kanban</span>
                <ArrowRight size={13} />
              </Link>
            </div>
          </div>

          {/* Lista de Relatórios A4 gerados pelo Dr. Li */}
          <div className="rounded-2xl border border-hairline bg-elevated p-5 space-y-3">
            <div className="flex items-center justify-between">
              <h3 className="text-sm font-bold text-ink">
                Relatórios A4 Gerados Recentemente ({quota?.recent_reports?.length || 0})
              </h3>
              {!quota?.is_unlimited && (
                <Link href="/planos" className="text-xs font-semibold text-brand-ink hover:underline">
                  {quota?.report_remaining ?? 3} de {quota?.report_limit ?? 3} relatórios restantes no teste →
                </Link>
              )}
            </div>

            {(!quota?.recent_reports || quota.recent_reports.length === 0) ? (
              <div className="rounded-xl border border-dashed border-hairline-strong bg-surface p-8 text-center space-y-2">
                <p className="text-xs font-semibold text-ink">
                  Nenhum Relatório A4 gerado ainda na Calculadora 2027.
                </p>
                <p className="text-xs text-ink-muted">
                  Faça uma simulação na <strong>Calculadora 2027 · Dr. Li</strong> e clique em{" "}
                  <em>&ldquo;Gerar Check-up Completo A4&rdquo;</em> — ele aparecerá salvo aqui automaticamente.
                </p>
              </div>
            ) : (
              <div className="space-y-2.5">
                {quota.recent_reports.map((rep) => (
                  <div
                    key={rep.id}
                    className="rounded-xl border border-hairline bg-surface p-4 flex flex-col sm:flex-row sm:items-center justify-between gap-3"
                  >
                    <div className="min-w-0 space-y-0.5">
                      <p className="text-xs font-bold text-ink truncate">{rep.title}</p>
                      <p className="text-[11px] text-ink-secondary">{rep.summary}</p>
                      <p className="text-[10px] text-ink-muted">
                        Gerado em {rep.created_at ? new Date(rep.created_at).toLocaleString("pt-BR") : ""}
                      </p>
                    </div>
                    <div className="flex items-center gap-2 shrink-0">
                      {rep.metadata?.report_text && (
                        <button
                          type="button"
                          onClick={() => handlePrintSavedReport(rep.title, rep.metadata?.report_text)}
                          className="h-8 px-3 rounded-lg bg-[#E04400] hover:bg-[#c83b00] text-white text-[11px] font-semibold inline-flex items-center gap-1.5 cursor-pointer"
                        >
                          <Printer size={12} />
                          <span>PDF A4</span>
                        </button>
                      )}
                      {rep.metadata?.whatsapp_text && (
                        <a
                          href={`https://wa.me/?text=${encodeURIComponent(rep.metadata.whatsapp_text)}`}
                          target="_blank"
                          rel="noopener noreferrer"
                          className="h-8 px-3 rounded-lg bg-emerald-600 hover:bg-emerald-500 text-white text-[11px] font-semibold inline-flex items-center gap-1.5"
                        >
                          <MessageCircle size={12} />
                          <span>WhatsApp</span>
                        </a>
                      )}
                    </div>
                  </div>
                ))}
              </div>
            )}
          </div>

          <DrLiCredibilitySeals />
        </div>
      )}
    </div>
  );
}
