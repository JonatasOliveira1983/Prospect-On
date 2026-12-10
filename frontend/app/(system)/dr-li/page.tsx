"use client";

import React, { useEffect, useState } from "react";
import Link from "next/link";
import {
  ArrowRight,
  BookOpen,
  Calculator,
  Check,
  CheckCircle2,
  Copy,
  ExternalLink,
  FileText,
  Printer,
  Scale,
  Search,
} from "lucide-react";
import { IconDrLi } from "../../../components/ProspectIcons";
import { api } from "../../../lib/api";

type DrLiTab = "overview" | "vademecum" | "reequilibrio";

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

const UFS = [
  "SP", "MG", "RJ", "PR", "RS", "SC", "BA", "CE", "PE", "DF", "GO", "ES",
  "MT", "MS", "PA", "AM", "MA", "PB", "RN", "AL", "SE", "PI", "RO", "TO",
  "AC", "AP", "RR",
];

function brl(v: number): string {
  return (v || 0).toLocaleString("pt-BR", { style: "currency", currency: "BRL" });
}

export default function DrLiCentralPage() {
  const [activeTab, setActiveTab] = useState<DrLiTab>("overview");

  // Estado Vade Mecum
  const [normsInfo, setNormsInfo] = useState<any>(null);
  const [legalQuery, setLegalQuery] = useState("");
  const [selectedNorm, setSelectedNorm] = useState("");
  const [articles, setArticles] = useState<LegalArticle[]>([]);
  const [loadingLegal, setLoadingLegal] = useState(false);
  const [copiedId, setCopiedId] = useState("");

  // Estado Reequilíbrio (Art. 124 + LC 214)
  const [orgao, setOrgao] = useState("");
  const [numContrato, setNumContrato] = useState("");
  const [objeto, setObjeto] = useState("");
  const [empresaNome, setEmpresaNome] = useState("");
  const [empresaCnpj, setEmpresaCnpj] = useState("");
  const [valorContrato, setValorContrato] = useState("250000");
  const [ufDestino, setUfDestino] = useState("SP");
  const [anoImpacto, setAnoImpacto] = useState(2027);
  const [regimeAtual, setRegimeAtual] = useState("LUCRO_PRESUMIDO");
  const [tipoOperacao, setTipoOperacao] = useState("SERVICO");
  const [classificacaoRtc, setClassificacaoRtc] = useState("PADRAO");
  const [creditosPct, setCreditosPct] = useState("15");
  const [observacoes, setObservacoes] = useState("");
  const [reeqResult, setReeqResult] = useState<any>(null);
  const [loadingReeq, setLoadingReeq] = useState(false);
  const [copiedMinuta, setCopiedMinuta] = useState(false);

  useEffect(() => {
    if (typeof window !== "undefined") {
      const sp = new URLSearchParams(window.location.search);
      const t = sp.get("tab");
      if (t === "vademecum" || t === "reequilibrio" || t === "overview") {
        setActiveTab(t);
      }
    }
    api
      .getLegalNorms()
      .then((r) => (r.ok ? r.json() : null))
      .then((d) => d && setNormsInfo(d))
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
    if (activeTab === "vademecum") {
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

  const handleGenerateReequilibrio = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!orgao.trim() || !numContrato.trim() || !objeto.trim()) return;
    setLoadingReeq(true);
    try {
      const res = await api.generateReequilibrio({
        orgao_contratante: orgao.trim(),
        numero_contrato: numContrato.trim(),
        objeto_contrato: objeto.trim(),
        empresa_nome: empresaNome.trim(),
        empresa_cnpj: empresaCnpj.trim(),
        valor_contrato: parseFloat(valorContrato) || 0,
        uf_destino: ufDestino,
        ano_impacto: anoImpacto,
        regime_atual: regimeAtual,
        tipo_operacao: tipoOperacao,
        classificacao_rtc: classificacaoRtc,
        creditos_insumos_pct: parseFloat(creditosPct) || 0,
        margem_desejada_pct: 15,
        observacoes: observacoes.trim(),
      });
      if (res.ok) {
        setReeqResult(await res.json());
      }
    } catch {
    } finally {
      setLoadingReeq(false);
    }
  };

  const handleCopyMinuta = async () => {
    if (!reeqResult?.minuta_text) return;
    try {
      await navigator.clipboard.writeText(reeqResult.minuta_text);
      setCopiedMinuta(true);
      setTimeout(() => setCopiedMinuta(false), 2500);
    } catch {}
  };

  const handlePrintMinuta = () => {
    if (!reeqResult?.minuta_text) return;
    const w = window.open("", "_blank", "width=850,height=960");
    if (!w) return;
    const escaped = String(reeqResult.minuta_text)
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;");
    w.document.write(`<!doctype html><html lang="pt-BR"><head><meta charset="utf-8"/><title>Requerimento de Reequilíbrio — Prospect-On Dr. Li</title><style>body{font-family:Georgia,serif;max-width:740px;margin:36px auto;line-height:1.6;color:#111;font-size:13px;white-space:pre-wrap}@media print{body{margin:18mm}}</style></head><body>${escaped}</body></html>`);
    w.document.close();
    w.focus();
    setTimeout(() => w.print(), 250);
  };

  return (
    <div className="w-full max-w-[1440px] mx-auto px-4 sm:px-6 lg:px-8 py-6 space-y-6">
      {/* Cabeçalho + Sub-abas */}
      <div className="rounded-2xl border border-brand/25 bg-elevated p-6 space-y-5">
        <div className="flex flex-wrap items-center justify-between gap-4">
          <div className="flex items-center gap-3.5">
            <IconDrLi size={44} />
            <div>
              <span className="inline-flex items-center gap-1.5 px-2.5 py-0.5 rounded-full bg-brand/12 text-brand-ink text-[11px] font-semibold">
                Base Legal Verificada · {normsInfo?.total_articles || 944} artigos oficiais indexados
              </span>
              <h1 className="text-xl font-semibold text-ink mt-1">
                Dr. Li · Inteligência Jurídica, Vade Mecum &amp; Reequilíbrio
              </h1>
            </div>
          </div>

          <Link
            href="/captacao-oportunidades?tab=search"
            className="h-9 px-4 rounded-xl bg-brand hover:bg-brand-hover text-white text-xs font-semibold inline-flex items-center gap-2 transition-colors"
          >
            <span>Analisar Edital no PNCP</span>
            <ArrowRight size={14} />
          </Link>
        </div>

        {/* Navegação de Abas */}
        <div className="flex items-center gap-2 border-t border-hairline pt-4 overflow-x-auto">
          {[
            { id: "overview", label: "Central Dr. Li", Icon: Scale },
            { id: "vademecum", label: "Vade Mecum Licitatório (944 arts.)", Icon: BookOpen },
            { id: "reequilibrio", label: "Reequilíbrio · Reforma Tributária (Art. 124)", Icon: Calculator },
          ].map((t) => {
            const Icon = t.Icon;
            return (
              <button
                key={t.id}
                type="button"
                onClick={() => setActiveTab(t.id as DrLiTab)}
                className={`h-9 px-3.5 rounded-xl text-xs font-semibold inline-flex items-center gap-1.5 transition-colors shrink-0 ${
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

      {/* ABA 1: VISÃO GERAL */}
      {activeTab === "overview" && (
        <div className="space-y-5">
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4 text-xs">
            <div className="p-5 rounded-2xl border border-hairline bg-elevated space-y-2.5 flex flex-col justify-between">
              <div className="space-y-2">
                <FileText size={20} className="text-brand-ink" />
                <p className="text-sm font-semibold text-ink">Dossiê Executivo A4 &amp; Chat 50/50</p>
                <p className="text-ink-secondary leading-relaxed">
                  Lê os PDFs oficiais do edital e do Termo de Referência, responde perguntas em tela dividida e gera Impugnações (Art. 164) e Recursos com citação literal da lei.
                </p>
              </div>
              <Link
                href="/captacao-oportunidades?tab=saved"
                className="text-brand-ink font-semibold hover:underline inline-flex items-center gap-1 pt-2"
              >
                Abrir meus dossiês <ArrowRight size={12} />
              </Link>
            </div>

            <div className="p-5 rounded-2xl border border-hairline bg-elevated space-y-2.5 flex flex-col justify-between">
              <div className="space-y-2">
                <BookOpen size={20} className="text-brand-ink" />
                <p className="text-sm font-semibold text-ink">Vade Mecum Licitatório Verificado</p>
                <p className="text-ink-secondary leading-relaxed">
                  Pesquisa instantânea na Lei nº 14.133/2021, LC nº 123/2006 (ME/EPP), LC nº 214/2025 (Reforma Tributária) e Lei Anticorrupção — direto da fonte oficial.
                </p>
              </div>
              <button
                type="button"
                onClick={() => setActiveTab("vademecum")}
                className="text-left text-brand-ink font-semibold hover:underline inline-flex items-center gap-1 pt-2"
              >
                Abrir Vade Mecum <ArrowRight size={12} />
              </button>
            </div>

            <div className="p-5 rounded-2xl border border-brand/25 bg-brand/[0.04] space-y-2.5 flex flex-col justify-between">
              <div className="space-y-2">
                <Calculator size={20} className="text-brand-ink" />
                <p className="text-sm font-semibold text-ink">Reequilíbrio Econômico-Financeiro</p>
                <p className="text-ink-secondary leading-relaxed">
                  Gere em segundos o requerimento pronto para protocolo (Arts. 124 e 134 da Lei 14.133) com Memória de Cálculo Oficial da Reforma Tributária (CBS/IBS).
                </p>
              </div>
              <button
                type="button"
                onClick={() => setActiveTab("reequilibrio")}
                className="text-left text-brand-ink font-semibold hover:underline inline-flex items-center gap-1 pt-2"
              >
                Gerar Requerimento A4 <ArrowRight size={12} />
              </button>
            </div>
          </div>

          <div className="rounded-2xl border border-hairline bg-elevated p-5 flex flex-wrap items-center justify-between gap-3 text-xs">
            <span className="inline-flex items-center gap-1.5 text-ink-secondary">
              <CheckCircle2 size={15} className="text-emerald-500" />
              Todas as petições do Dr. Li agora recebem automaticamente artigos literais verificados (Planalto + ctresb/leis).
            </span>
            <Link href="/blog" className="text-brand-ink hover:underline font-semibold">
              Ler guias do Dr. Li no Blog →
            </Link>
          </div>
        </div>
      )}

      {/* ABA 2: VADE MECUM LICITATÓRIO */}
      {activeTab === "vademecum" && (
        <div className="space-y-4">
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
                  placeholder="Busque por artigo ou tema (ex: 'Art. 67', 'sigiloso', 'empate ficto', 'reequilíbrio', 'impugnação')..."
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
                className="h-10 px-5 rounded-xl bg-brand hover:bg-brand-hover text-white text-xs font-semibold transition-colors"
              >
                {loadingLegal ? "Buscando..." : "Pesquisar"}
              </button>
            </form>

            <div className="flex items-center gap-1.5 flex-wrap text-[11px]">
              <span className="text-ink-muted mr-1">Atalhos frequentes:</span>
              {["Art. 24 sigiloso", "Art. 67 atestado", "Art. 75 dispensa", "Art. 124 reequilíbrio", "Art. 164 impugnação", "empate ficto"].map((tag) => (
                <button
                  key={tag}
                  type="button"
                  onClick={() => {
                    setLegalQuery(tag);
                    runLegalSearch(tag, selectedNorm);
                  }}
                  className="px-2.5 py-1 rounded-full border border-hairline bg-surface hover:border-brand/40 text-ink-secondary hover:text-brand-ink transition-colors"
                >
                  {tag}
                </button>
              ))}
            </div>
          </div>

          <div className="grid grid-cols-1 gap-3">
            {articles.map((art) => {
              const key = `${art.norm_id}-${art.article}`;
              return (
                <div
                  key={key}
                  className="rounded-2xl border border-hairline bg-elevated p-5 space-y-2.5"
                >
                  <div className="flex flex-wrap items-center justify-between gap-2">
                    <div className="flex items-center gap-2">
                      <span className="px-2.5 py-0.5 rounded-full bg-brand/12 text-brand-ink text-[11px] font-bold">
                        {art.label}
                      </span>
                      <span className="text-[11px] text-ink-muted">{art.norm_title}</span>
                    </div>
                    <div className="flex items-center gap-2">
                      <button
                        type="button"
                        onClick={() => handleCopyArticle(art)}
                        className="px-2.5 py-1 rounded-lg border border-hairline bg-surface hover:border-brand/40 text-[11px] font-medium text-ink inline-flex items-center gap-1"
                      >
                        {copiedId === key ? <Check size={12} className="text-emerald-500" /> : <Copy size={12} />}
                        <span>{copiedId === key ? "Copiado!" : "Copiar citação"}</span>
                      </button>
                      <a
                        href={art.source_url}
                        target="_blank"
                        rel="noopener noreferrer"
                        className="px-2.5 py-1 rounded-lg border border-hairline bg-surface hover:border-brand/40 text-[11px] font-medium text-brand-ink inline-flex items-center gap-1"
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
            {!loadingLegal && articles.length === 0 && (
              <div className="rounded-2xl border border-hairline bg-elevated p-8 text-center text-xs text-ink-muted">
                Nenhum artigo encontrado para esta busca. Tente outro termo ou número de artigo.
              </div>
            )}
          </div>
        </div>
      )}

      {/* ABA 3: GERADOR DE REEQUILÍBRIO ECONÔMICO-FINANCEIRO */}
      {activeTab === "reequilibrio" && (
        <div className="grid grid-cols-1 xl:grid-cols-12 gap-5 items-start">
          <form
            onSubmit={handleGenerateReequilibrio}
            className="xl:col-span-5 rounded-2xl border border-hairline bg-elevated p-5 space-y-3.5 text-xs"
          >
            <div>
              <h2 className="text-sm font-semibold text-ink">
                Dados do Contrato Vigente
              </h2>
              <p className="text-[11px] text-ink-muted mt-0.5">
                O Atlas calcula o impacto oficial CBS/IBS (LC 214/2025) e o Dr. Li redige o requerimento com os Arts. 124 e 134 da Lei 14.133/2021.
              </p>
            </div>

            <label className="block space-y-1">
              <span className="font-medium text-ink-secondary">Órgão Contratante *</span>
              <input
                required
                type="text"
                value={orgao}
                onChange={(e) => setOrgao(e.target.value)}
                placeholder="Ex.: Prefeitura Municipal de São Paulo / Câmara Municipal"
                className="w-full h-9 px-3 rounded-xl border border-hairline-strong bg-surface text-ink focus:outline-none focus:border-brand"
              />
            </label>

            <div className="grid grid-cols-2 gap-2.5">
              <label className="block space-y-1">
                <span className="font-medium text-ink-secondary">Nº do Contrato *</span>
                <input
                  required
                  type="text"
                  value={numContrato}
                  onChange={(e) => setNumContrato(e.target.value)}
                  placeholder="Ex.: 042/2025"
                  className="w-full h-9 px-3 rounded-xl border border-hairline-strong bg-surface text-ink focus:outline-none focus:border-brand"
                />
              </label>
              <label className="block space-y-1">
                <span className="font-medium text-ink-secondary">Valor Vigente (R$) *</span>
                <input
                  required
                  type="number"
                  min="1"
                  step="100"
                  value={valorContrato}
                  onChange={(e) => setValorContrato(e.target.value)}
                  className="w-full h-9 px-3 rounded-xl border border-hairline-strong bg-surface text-ink font-mono focus:outline-none focus:border-brand"
                />
              </label>
            </div>

            <label className="block space-y-1">
              <span className="font-medium text-ink-secondary">Objeto do Contrato *</span>
              <input
                required
                type="text"
                value={objeto}
                onChange={(e) => setObjeto(e.target.value)}
                placeholder="Ex.: Prestação de serviços contínuos de marketing digital e comunicação"
                className="w-full h-9 px-3 rounded-xl border border-hairline-strong bg-surface text-ink focus:outline-none focus:border-brand"
              />
            </label>

            <div className="grid grid-cols-2 gap-2.5">
              <label className="block space-y-1">
                <span className="font-medium text-ink-secondary">Razão Social (opcional)</span>
                <input
                  type="text"
                  value={empresaNome}
                  onChange={(e) => setEmpresaNome(e.target.value)}
                  placeholder="Sua empresa"
                  className="w-full h-9 px-3 rounded-xl border border-hairline-strong bg-surface text-ink focus:outline-none focus:border-brand"
                />
              </label>
              <label className="block space-y-1">
                <span className="font-medium text-ink-secondary">CNPJ (opcional)</span>
                <input
                  type="text"
                  value={empresaCnpj}
                  onChange={(e) => setEmpresaCnpj(e.target.value)}
                  placeholder="00.000.000/0001-00"
                  className="w-full h-9 px-3 rounded-xl border border-hairline-strong bg-surface text-ink font-mono focus:outline-none focus:border-brand"
                />
              </label>
            </div>

            <div className="grid grid-cols-3 gap-2">
              <label className="block space-y-1">
                <span className="font-medium text-ink-secondary">UF</span>
                <select
                  value={ufDestino}
                  onChange={(e) => setUfDestino(e.target.value)}
                  className="w-full h-9 px-2.5 rounded-xl border border-hairline-strong bg-surface text-ink"
                >
                  {UFS.map((u) => (
                    <option key={u} value={u}>{u}</option>
                  ))}
                </select>
              </label>
              <label className="block space-y-1">
                <span className="font-medium text-ink-secondary">Ano Impacto</span>
                <select
                  value={anoImpacto}
                  onChange={(e) => setAnoImpacto(parseInt(e.target.value, 10))}
                  className="w-full h-9 px-2.5 rounded-xl border border-hairline-strong bg-surface text-ink"
                >
                  {[2026, 2027, 2028, 2029, 2030, 2031, 2032, 2033].map((y) => (
                    <option key={y} value={y}>{y}</option>
                  ))}
                </select>
              </label>
              <label className="block space-y-1">
                <span className="font-medium text-ink-secondary">Créditos (%)</span>
                <input
                  type="number"
                  min="0"
                  max="80"
                  value={creditosPct}
                  onChange={(e) => setCreditosPct(e.target.value)}
                  className="w-full h-9 px-2.5 rounded-xl border border-hairline-strong bg-surface text-ink font-mono"
                />
              </label>
            </div>

            <div className="grid grid-cols-2 gap-2.5">
              <label className="block space-y-1">
                <span className="font-medium text-ink-secondary">Regime Atual</span>
                <select
                  value={regimeAtual}
                  onChange={(e) => setRegimeAtual(e.target.value)}
                  className="w-full h-9 px-2.5 rounded-xl border border-hairline-strong bg-surface text-ink"
                >
                  <option value="LUCRO_PRESUMIDO">Lucro Presumido</option>
                  <option value="LUCRO_REAL">Lucro Real</option>
                  <option value="SIMPLES_NACIONAL">Simples Nacional</option>
                </select>
              </label>
              <label className="block space-y-1">
                <span className="font-medium text-ink-secondary">Tipo / Classificação</span>
                <select
                  value={classificacaoRtc}
                  onChange={(e) => setClassificacaoRtc(e.target.value)}
                  className="w-full h-9 px-2.5 rounded-xl border border-hairline-strong bg-surface text-ink"
                >
                  <option value="PADRAO">Integral Padrão</option>
                  <option value="REDUCAO_30">Redução 30% (Engenharia)</option>
                  <option value="REDUCAO_60">Redução 60% (Saúde/Educ.)</option>
                </select>
              </label>
            </div>

            <label className="block space-y-1">
              <span className="font-medium text-ink-secondary">Observações adicionais (opcional)</span>
              <textarea
                rows={2}
                value={observacoes}
                onChange={(e) => setObservacoes(e.target.value)}
                placeholder="Ex.: Contrato com renovação anual prevista para o próximo trimestre..."
                className="w-full p-2.5 rounded-xl border border-hairline-strong bg-surface text-ink focus:outline-none focus:border-brand"
              />
            </label>

            <button
              type="submit"
              disabled={loadingReeq}
              className="w-full h-10 rounded-xl bg-brand hover:bg-brand-hover text-white text-xs font-semibold transition-colors"
            >
              {loadingReeq ? "Gerando Requerimento..." : "Gerar Requerimento + Memória de Cálculo"}
            </button>
          </form>

          {/* Resultado da Minuta */}
          <div className="xl:col-span-7 rounded-2xl border border-hairline bg-elevated p-5 space-y-4">
            {!reeqResult ? (
              <div className="py-16 text-center space-y-2">
                <Scale size={28} className="mx-auto text-brand-ink opacity-80" />
                <p className="text-sm font-semibold text-ink">
                  Minuta pronta para protocolo aparecerá aqui
                </p>
                <p className="text-xs text-ink-muted max-w-md mx-auto">
                  Preencha os dados do contrato à esquerda para combinar a Memória de Cálculo CBS/IBS (Receita Federal) com os Arts. 124 e 134 literais da Lei nº 14.133/2021.
                </p>
              </div>
            ) : (
              <>
                <div className="flex flex-wrap items-center justify-between gap-2 pb-3 border-b border-hairline">
                  <div className="flex items-center gap-3 text-xs">
                    <span className="px-2.5 py-1 rounded-lg bg-surface border border-hairline">
                      Atual: <strong>{brl(reeqResult.summary.valor_atual)}</strong>
                    </span>
                    <span className="px-2.5 py-1 rounded-lg bg-brand/12 text-brand-ink font-semibold">
                      Proposto: {brl(reeqResult.summary.novo_valor_proposto)} (+{reeqResult.summary.pct_ajuste}%)
                    </span>
                  </div>
                  <div className="flex items-center gap-2">
                    <button
                      type="button"
                      onClick={handleCopyMinuta}
                      className="h-8 px-3 rounded-lg border border-hairline bg-surface hover:border-brand/40 text-xs font-medium text-ink inline-flex items-center gap-1.5"
                    >
                      {copiedMinuta ? <Check size={13} className="text-emerald-500" /> : <Copy size={13} />}
                      <span>{copiedMinuta ? "Copiado!" : "Copiar"}</span>
                    </button>
                    <button
                      type="button"
                      onClick={handlePrintMinuta}
                      className="h-8 px-3 rounded-lg bg-brand hover:bg-brand-hover text-white text-xs font-semibold inline-flex items-center gap-1.5"
                    >
                      <Printer size={13} />
                      <span>Imprimir / PDF A4</span>
                    </button>
                  </div>
                </div>

                <pre className="p-4 rounded-xl border border-hairline bg-surface text-xs text-ink whitespace-pre-wrap font-sans leading-relaxed max-h-[540px] overflow-y-auto">
                  {reeqResult.minuta_text}
                </pre>
              </>
            )}
          </div>
        </div>
      )}
    </div>
  );
}
