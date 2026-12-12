"use client";

import React, { useEffect, useState } from "react";
import Link from "next/link";
import {
  AlertTriangle,
  ArrowRight,
  BookOpen,
  Building2,
  Calculator,
  Check,
  ChevronDown,
  ChevronUp,
  Clock,
  Copy,
  ExternalLink,
  FileCheck2,
  FolderKanban,
  Gavel,
  MessageCircle,
  Printer,
  Scale,
  Search,
  ShieldCheck,
  Sparkles,
} from "lucide-react";
import { api } from "../lib/api";
import { DrLiQuotaStatus } from "./DrLiCalculadora2027";
import DrLiCredibilitySeals from "./DrLiCredibilitySeals";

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

interface PlaybookScenario {
  id: string;
  title: string;
  tag: string;
  lawRef: string;
  prazo: string;
  plainSummary: string;
  actionTip: string;
  isCalcShortcut?: boolean;
}

const PLAYBOOKS: PlaybookScenario[] = [
  {
    id: "IMPUGNACAO_EDITAL",
    title: "Edital exigindo atestado ou marca abusiva",
    tag: "Impugnação · Art. 164",
    lawRef: "Lei 14.133/2021 · Arts. 9º, 67 e 164",
    prazo: "Até 3 dias úteis antes da abertura do pregão",
    plainSummary:
      "O órgão não pode exigir atestados desproporcionais, marcas sem justificativa técnica ou critérios que direcionem a licitação.",
    actionTip: "Gere a Impugnação formal em PDF A4 e protocole no portal antes do prazo de 3 dias úteis.",
  },
  {
    id: "RECURSO_INABILITACAO",
    title: "Fui inabilitado ou desclassificado injustamente",
    tag: "Recurso · Art. 165",
    lawRef: "Lei 14.133/2021 · Arts. 12, 64 e 165",
    prazo: "Intenção imediata na sessão + 3 dias úteis para razões",
    plainSummary:
      "Erros formais sanáveis ou documentos complementares não podem causar inabilitação sumária sem diligência do pregoeiro.",
    actionTip: "Manifeste intenção de recurso no chat na hora e protocole as razões geradas pelo Dr. Li.",
  },
  {
    id: "LANCE_INEXEQUIVEL",
    title: "Concorrente deu lance inexequível / muito baixo",
    tag: "Diligência · Art. 59",
    lawRef: "Lei 14.133/2021 · Art. 59 (§ 2º e § 4º)",
    prazo: "Durante a aceitação da proposta ou fase recursal",
    plainSummary:
      "Propostas manifestamente abaixo dos custos reais de insumos, encargos e impostos devem passar por diligência de planilha aberta.",
    actionTip: "Peça formalmente a abertura de diligência de exequibilidade com base no Art. 59.",
  },
  {
    id: "EMPATE_FICTO_MEEPP",
    title: "Quero usar o benefício ME/EPP (Empate Ficto)",
    tag: "Preferência · LC 123",
    lawRef: "LC nº 123/2006 · Arts. 44 e 45",
    prazo: "Até 5 minutos após o encerramento dos lances no Pregão",
    plainSummary:
      "ME e EPP têm direito de cobrir a melhor proposta se ficarem até 5% acima (no pregão) ou 10% (nas demais modalidades).",
    actionTip: "Tenha o requerimento pronto caso o pregoeiro ou sistema não abra a convocação automática.",
  },
  {
    id: "ORCAMENTO_SIGILOSO",
    title: "Orçamento do edital está sigiloso",
    tag: "Sigilo · Art. 24",
    lawRef: "Lei 14.133/2021 · Arts. 24 e 164",
    prazo: "Esclarecimento até 3 dias úteis antes da abertura",
    plainSummary:
      "O valor estimado pode ficar sigiloso se justificado, mas os quantitativos e especificações técnicas são sempre obrigatórios.",
    actionTip: "Se faltarem quantitativos ou critérios claros, protocole o Pedido de Esclarecimento A4.",
  },
  {
    id: "REEQUILIBRIO_2027_SHORTCUT",
    title: "Imposto novo 2027 alterou meu contrato",
    tag: "Reforma 2027 · Art. 124",
    lawRef: "LC 214/2025 + Lei 14.133 Art. 124/134",
    prazo: "A qualquer tempo após impacto tributário superveniente",
    plainSummary:
      "A extinção do PIS/COFINS e entrada da CBS/IBS em 2027 configura Fato do Príncipe e garante pedido de reequilíbrio contratual.",
    actionTip: "Abra a Calculadora 2027 · Dr. Li para calcular o delta exato e gerar a minuta A4.",
    isCalcShortcut: true,
  },
];

interface DrLiCodigoLicitatorioProps {
  quota: DrLiQuotaStatus | null;
  onQuotaUpdate?: (q: DrLiQuotaStatus) => void;
  onOpenCalculadoraReequilibrio?: () => void;
}

export default function DrLiCodigoLicitatorio({
  quota,
  onQuotaUpdate,
  onOpenCalculadoraReequilibrio,
}: DrLiCodigoLicitatorioProps) {
  const [selectedPlaybook, setSelectedPlaybook] = useState<PlaybookScenario>(PLAYBOOKS[0]);

  // Vínculo com Empresa / Kanban
  const [companies, setCompanies] = useState<any[]>([]);
  const [savedBiddings, setSavedBiddings] = useState<any[]>([]);
  const [selectedCompanyId, setSelectedCompanyId] = useState("");
  const [selectedBiddingId, setSelectedBiddingId] = useState("");

  const [orgao, setOrgao] = useState("");
  const [numeroEdital, setNumeroEdital] = useState("");
  const [objeto, setObjeto] = useState("");
  const [empresaNome, setEmpresaNome] = useState("");
  const [empresaCnpj, setEmpresaCnpj] = useState("");
  const [pontoContestado, setPontoContestado] = useState("");

  // Geração da Peça A4
  const [pieceResult, setPieceResult] = useState<any>(null);
  const [loadingPiece, setLoadingPiece] = useState(false);
  const [pieceError, setPieceError] = useState("");
  const [copiedPiece, setCopiedPiece] = useState(false);

  // Busca no Código Oficial (944 artigos)
  const [normsInfo, setNormsInfo] = useState<any>(null);
  const [legalQuery, setLegalQuery] = useState("");
  const [selectedNorm, setSelectedNorm] = useState("");
  const [articles, setArticles] = useState<LegalArticle[]>([]);
  const [loadingLegal, setLoadingLegal] = useState(false);
  const [expandedArt, setExpandedArt] = useState<string>("");
  const [copiedArtId, setCopiedArtId] = useState("");

  useEffect(() => {
    api
      .getLegalNorms()
      .then((r) => (r.ok ? r.json() : null))
      .then((d) => d && setNormsInfo(d))
      .catch(() => {});

    api
      .getUserCompanies()
      .then((r) => (r.ok ? r.json() : null))
      .then((d) => {
        const list = Array.isArray(d?.items) ? d.items : [];
        setCompanies(list);
        const def = list.find((c: any) => c.is_default) || list[0];
        if (def) {
          setSelectedCompanyId(String(def.id || ""));
          setEmpresaNome(def.razao_social || def.nome_fantasia || "");
          setEmpresaCnpj(def.cnpj || "");
        }
      })
      .catch(() => {});

    api
      .biddingSaved()
      .then((r) => (r.ok ? r.json() : null))
      .then((d) => {
        const list = Array.isArray(d?.items) ? d.items : Array.isArray(d) ? d : [];
        setSavedBiddings(list);
      })
      .catch(() => {});

    runLegalSearch("", "");
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  const runLegalSearch = async (qStr = legalQuery, normStr = selectedNorm) => {
    setLoadingLegal(true);
    try {
      const res = await api.searchLegalArticles(qStr, normStr, 10);
      if (res.ok) {
        const d = await res.json();
        setArticles(d.items || []);
      }
    } catch {
    } finally {
      setLoadingLegal(false);
    }
  };

  const handleSelectCompany = (cid: string) => {
    setSelectedCompanyId(cid);
    const c = companies.find((item) => String(item.id) === cid);
    if (!c) return;
    setEmpresaNome(c.razao_social || c.nome_fantasia || "");
    setEmpresaCnpj(c.cnpj || "");
  };

  const handleSelectBidding = (bidId: string) => {
    setSelectedBiddingId(bidId);
    const b = savedBiddings.find((item) => String(item.pncp_id || item.id) === bidId);
    if (!b) return;
    setOrgao(b.orgao || b.orgao_nome || "");
    setNumeroEdital(b.numero_edital || b.pncp_id || "");
    setObjeto(b.objeto || b.title || "");
  };

  const handleGeneratePiece = async (customPlaybookId?: string, artNorm?: string, artNum?: string) => {
    setLoadingPiece(true);
    setPieceError("");
    try {
      const res = await api.generateDrLiLegalPlaybookReport({
        playbook_id: customPlaybookId || selectedPlaybook.id,
        orgao_contratante: orgao.trim(),
        numero_edital: numeroEdital.trim(),
        objeto: objeto.trim(),
        empresa_nome: empresaNome.trim(),
        empresa_cnpj: empresaCnpj.trim(),
        ponto_contestado: pontoContestado.trim(),
        article_norm: artNorm || "",
        article_num: artNum || "",
      });
      const data = await res.json().catch(() => null);
      if (!res.ok) {
        const msg =
          data?.detail?.message ||
          (typeof data?.detail === "string" ? data.detail : "Não foi possível gerar a peça jurídica.");
        setPieceError(msg);
        if (data?.detail?.quota && onQuotaUpdate) onQuotaUpdate(data.detail.quota);
        return;
      }
      setPieceResult(data);
      if (data?.quota && onQuotaUpdate) onQuotaUpdate(data.quota);
    } catch {
      setPieceError("Falha de conexão ao gerar a Peça A4 do Dr. Li.");
    } finally {
      setLoadingPiece(false);
    }
  };

  const handlePrintPiece = () => {
    if (!pieceResult?.report_text) return;
    const w = window.open("", "_blank", "width=880,height=980");
    if (!w) return;
    const safeTitle = String(pieceResult.report_title || "Peça Jurídica A4 · Dr. Li").replace(/</g, "&lt;");
    const safeBody = String(pieceResult.report_text || "").replace(/</g, "&lt;");
    w.document.write(`<!doctype html><html lang="pt-BR"><head><meta charset="utf-8" /><title>${safeTitle}</title>
      <style>
        @page { size: A4; margin: 18mm; }
        body { font-family: "Segoe UI", Arial, sans-serif; color: #0f172a; line-height: 1.55; font-size: 11.5px; }
        .header { display:flex; align-items:center; justify-content:space-between; border-bottom: 2px solid #E04400; padding-bottom: 10px; margin-bottom: 16px; }
        .brand { font-size: 15px; font-weight: 800; color: #0f172a; }
        .sub { font-size: 10px; color: #475569; margin-top: 2px; }
        .seal { font-size: 9.5px; font-weight: 700; color: #9a3412; background: #fff7ed; border: 1px solid #fdba74; padding: 4px 8px; border-radius: 999px; }
        pre { white-space: pre-wrap; font-family: "Segoe UI", Arial, sans-serif; margin: 0; }
        .footer { margin-top: 24px; padding-top: 10px; border-top: 1px solid #cbd5e1; font-size: 9.5px; color: #64748b; }
      </style></head><body>
      <div class="header">
        <div>
          <div class="brand">Dr. Li · Código Licitatório &amp; Inteligência Jurídica (Prospect-On)</div>
          <div class="sub">${safeTitle}</div>
        </div>
        <div class="seal">Base Legal Verificada · Lei 14.133/2021 &amp; LC 123/2006</div>
      </div>
      <pre>${safeBody}</pre>
      <div class="footer">
        Documento gerado pelo Prospect-On (Escritório do Dr. Li) com artigos literais oficiais do Planalto. Recomenda-se revisão final antes do protocolo.
      </div>
      </body></html>`);
    w.document.close();
    w.focus();
    w.print();
  };

  const handleCopyPiece = async () => {
    if (!pieceResult?.report_text) return;
    try {
      await navigator.clipboard.writeText(pieceResult.report_text);
      setCopiedPiece(true);
      setTimeout(() => setCopiedPiece(false), 2500);
    } catch {}
  };

  const handleSendWhatsApp = () => {
    const text =
      pieceResult?.whatsapp_text ||
      `*Dr. Li · Código Licitatório*\n${selectedPlaybook.title}\nPrazo: ${selectedPlaybook.prazo}\nBase: ${selectedPlaybook.lawRef}`;
    window.open(`https://wa.me/?text=${encodeURIComponent(text)}`, "_blank", "noopener,noreferrer");
  };

  const handleCopyArticle = async (art: LegalArticle) => {
    const formatted = `${art.label} (${art.norm_title})\n${art.text}\nFonte oficial: ${art.source_url}`;
    try {
      await navigator.clipboard.writeText(formatted);
      setCopiedArtId(`${art.norm_id}-${art.article}`);
      setTimeout(() => setCopiedArtId(""), 2500);
    } catch {}
  };

  return (
    <div className="space-y-5">
      {/* Caixa de Apresentação com Logomarca + Resumo + Cota */}
      <div className="rounded-2xl border border-hairline bg-elevated p-5 flex flex-col lg:flex-row lg:items-center justify-between gap-4">
        <div className="flex items-start gap-4">
          <img
            src="/dr-li/logo-codigo-licitatorio.webp"
            alt="Logomarca Código Licitatório · Dr. Li"
            className="w-16 h-16 rounded-2xl border border-amber-500/30 shadow-lg shadow-[#E04400]/15 shrink-0 object-cover"
          />
          <div className="space-y-1">
            <div className="flex flex-wrap items-center gap-2">
              <span className="inline-flex items-center gap-1 px-2.5 py-0.5 rounded-full bg-[#E04400]/15 border border-[#E04400]/35 text-[10px] font-bold uppercase tracking-wider text-amber-300">
                Ferramenta Oficial · Dr. Li
              </span>
              <span className="text-[11px] text-ink-muted">
                {normsInfo?.total_articles || 944} artigos verificados · Planalto
              </span>
            </div>
            <h2 className="text-lg sm:text-xl font-bold text-ink tracking-tight">
              Código Licitatório · Dr. Li
            </h2>
            <p className="text-xs text-ink-secondary max-w-2xl leading-relaxed">
              Sem precisar ler 944 artigos na mão: escolha <strong>o que aconteceu no seu pregão</strong>, veja o prazo e o seu direito em linguagem simples e gere a <strong>Peça Jurídica A4 pronta</strong> (Impugnação, Recurso, Diligência ou Esclarecimento) já com citações literais do Planalto.
            </p>
          </div>
        </div>

        {!quota?.is_unlimited && (
          <div className="rounded-xl border border-amber-500/25 bg-[#0B101B] p-3.5 w-full sm:w-auto sm:min-w-[230px] space-y-2 shrink-0">
            <div className="flex items-center justify-between text-[11px]">
              <span className="text-amber-300 font-semibold">Relatórios / Peças A4</span>
              <span className="font-bold text-white tabular-nums">
                {quota?.report_remaining ?? 3} / {quota?.report_limit ?? 3}
              </span>
            </div>
            <Link
              href="/planos"
              className="w-full h-8 px-3 rounded-lg bg-[#E04400]/20 hover:bg-[#E04400]/30 border border-[#E04400]/40 text-amber-200 text-[11px] font-semibold inline-flex items-center justify-center gap-1.5 transition-colors"
            >
              <Sparkles size={12} />
              <span>Liberar peças A4 ilimitadas</span>
            </Link>
          </div>
        )}
      </div>

      {/* CAMADA 1: "O QUE ACONTECEU NO SEU PREGÃO?" (6 CENÁRIOS PRÁTICOS) */}
      <div className="space-y-3">
        <div className="flex items-center justify-between gap-2">
          <h3 className="text-sm font-bold text-ink flex items-center gap-2">
            <Gavel size={15} className="text-amber-400" />
            <span>O que aconteceu no seu pregão? Escolha a situação prática:</span>
          </h3>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-3">
          {PLAYBOOKS.map((pb) => {
            const active = selectedPlaybook.id === pb.id && !pb.isCalcShortcut;
            return (
              <button
                key={pb.id}
                type="button"
                onClick={() => {
                  if (pb.isCalcShortcut && onOpenCalculadoraReequilibrio) {
                    onOpenCalculadoraReequilibrio();
                    return;
                  }
                  setSelectedPlaybook(pb);
                  setPieceResult(null);
                  setPieceError("");
                }}
                className={`text-left rounded-2xl border p-4 space-y-2 transition-all cursor-pointer ${
                  active
                    ? "border-brand bg-brand/10 shadow-md"
                    : pb.isCalcShortcut
                    ? "border-amber-500/30 bg-amber-500/[0.04] hover:border-amber-400/60"
                    : "border-hairline bg-elevated hover:border-hairline-strong"
                }`}
              >
                <div className="flex items-center justify-between gap-2">
                  <span
                    className={`text-[10px] font-bold uppercase tracking-wider px-2 py-0.5 rounded-full ${
                      pb.isCalcShortcut
                        ? "bg-amber-500/20 text-amber-300"
                        : active
                        ? "bg-brand text-white"
                        : "bg-surface border border-hairline text-ink-muted"
                    }`}
                  >
                    {pb.tag}
                  </span>
                  {pb.isCalcShortcut && <Calculator size={13} className="text-amber-400" />}
                </div>

                <p className="text-xs sm:text-sm font-bold text-ink leading-snug">{pb.title}</p>
                <p className="text-[11px] text-ink-secondary leading-relaxed line-clamp-2">
                  {pb.plainSummary}
                </p>
                <div className="pt-1 flex items-center gap-1.5 text-[10px] text-ink-muted">
                  <Clock size={11} className="text-amber-400 shrink-0" />
                  <span className="truncate">{pb.prazo}</span>
                </div>
              </button>
            );
          })}
        </div>
      </div>

      {/* CAMADA 2: PAINEL DE AÇÃO DO CENÁRIO SELECIONADO (TRADUÇÃO + GERADOR DE PEÇA A4) */}
      <div className="rounded-2xl border border-brand/30 bg-elevated p-5 space-y-4">
        <div className="flex flex-wrap items-start justify-between gap-3">
          <div className="space-y-1">
            <span className="inline-flex items-center gap-1.5 text-[11px] font-bold text-brand-ink">
              <Scale size={13} />
              {selectedPlaybook.lawRef}
            </span>
            <h3 className="text-base font-bold text-ink">{selectedPlaybook.title}</h3>
          </div>

          <div className="flex flex-wrap items-center gap-2 text-xs w-full sm:w-auto min-w-0">
            {savedBiddings.length > 0 && (
              <div className="flex items-center gap-1.5 w-full sm:w-auto min-w-0">
                <FolderKanban size={13} className="text-amber-400 shrink-0" />
                <select
                  value={selectedBiddingId}
                  onChange={(e) => handleSelectBidding(e.target.value)}
                  className="h-9 sm:h-8 px-2.5 rounded-lg border border-hairline-strong bg-surface text-ink text-xs w-full min-w-0 max-w-full sm:max-w-[220px]"
                >
                  <option value="">Puxar do Kanban...</option>
                  {savedBiddings.slice(0, 25).map((b: any) => {
                    const id = String(b.pncp_id || b.id);
                    return (
                      <option key={id} value={id}>
                        {b.uf ? `[${b.uf}] ` : ""}{String(b.objeto || b.orgao || id).slice(0, 40)}
                      </option>
                    );
                  })}
                </select>
              </div>
            )}
            {companies.length > 0 && (
              <div className="flex items-center gap-1.5 w-full sm:w-auto min-w-0">
                <Building2 size={13} className="text-emerald-400 shrink-0" />
                <select
                  value={selectedCompanyId}
                  onChange={(e) => handleSelectCompany(e.target.value)}
                  className="h-9 sm:h-8 px-2.5 rounded-lg border border-hairline-strong bg-surface text-ink text-xs w-full min-w-0 max-w-full sm:max-w-[200px]"
                >
                  <option value="">Vincular empresa...</option>
                  {companies.map((c: any) => (
                    <option key={String(c.id)} value={String(c.id)}>
                      {c.nome_fantasia || c.razao_social}
                    </option>
                  ))}
                </select>
              </div>
            )}
          </div>
        </div>

        {/* Tradução Executiva em 3 pontos */}
        <div className="grid grid-cols-1 md:grid-cols-3 gap-3 text-xs">
          <div className="rounded-xl border border-hairline bg-surface p-3.5 space-y-1">
            <span className="text-[10px] font-bold uppercase tracking-wider text-emerald-400">
              Seu Direito
            </span>
            <p className="text-ink-secondary leading-relaxed">{selectedPlaybook.plainSummary}</p>
          </div>
          <div className="rounded-xl border border-hairline bg-surface p-3.5 space-y-1">
            <span className="text-[10px] font-bold uppercase tracking-wider text-amber-400">
              Prazo Legal
            </span>
            <p className="text-ink-secondary leading-relaxed">{selectedPlaybook.prazo}</p>
          </div>
          <div className="rounded-xl border border-hairline bg-surface p-3.5 space-y-1">
            <span className="text-[10px] font-bold uppercase tracking-wider text-sky-400">
              Como Agir Agora
            </span>
            <p className="text-ink-secondary leading-relaxed">{selectedPlaybook.actionTip}</p>
          </div>
        </div>

        {/* Campos rápidos para personalizar a Peça A4 */}
        <div className="grid grid-cols-1 sm:grid-cols-3 gap-2.5 text-xs">
          <input
            type="text"
            value={orgao}
            onChange={(e) => setOrgao(e.target.value)}
            placeholder="Órgão licitante (ex.: Prefeitura de Campinas)"
            className="h-9 px-3 rounded-xl border border-hairline-strong bg-surface text-ink focus:outline-none focus:border-brand"
          />
          <input
            type="text"
            value={numeroEdital}
            onChange={(e) => setNumeroEdital(e.target.value)}
            placeholder="Nº do Pregão / Edital"
            className="h-9 px-3 rounded-xl border border-hairline-strong bg-surface text-ink focus:outline-none focus:border-brand"
          />
          <input
            type="text"
            value={objeto}
            onChange={(e) => setObjeto(e.target.value)}
            placeholder="Objeto da licitação"
            className="h-9 px-3 rounded-xl border border-hairline-strong bg-surface text-ink focus:outline-none focus:border-brand"
          />
        </div>

        <textarea
          rows={2}
          value={pontoContestado}
          onChange={(e) => setPontoContestado(e.target.value)}
          placeholder="Descreva em 1 ou 2 frases o ponto específico do edital ou do ocorrido (opcional — se vazio, o Dr. Li usa o texto-base padrão)..."
          className="w-full px-3 py-2 rounded-xl border border-hairline-strong bg-surface text-xs text-ink focus:outline-none focus:border-brand"
        />

        {pieceError && (
          <div className="rounded-xl border border-rose-500/40 bg-rose-500/10 p-3 text-xs text-rose-300 flex flex-wrap items-center justify-between gap-2">
            <span className="inline-flex items-center gap-1.5">
              <AlertTriangle size={14} />
              {pieceError}
            </span>
            <Link href="/planos" className="font-semibold text-amber-300 hover:underline inline-flex items-center gap-1">
              <span>Conhecer Planos</span>
              <ArrowRight size={12} />
            </Link>
          </div>
        )}

        <div className="flex flex-wrap items-center justify-between gap-3">
          <button
            type="button"
            onClick={() => handleGeneratePiece()}
            disabled={loadingPiece}
            className="h-10 px-5 rounded-xl bg-brand hover:bg-brand-hover text-white text-xs font-semibold inline-flex items-center gap-2 transition-colors cursor-pointer disabled:opacity-60"
          >
            <FileCheck2 size={15} />
            <span>
              {loadingPiece
                ? "Dr. Li redigindo peça A4 com base no Planalto..."
                : `Montar Peça A4 · ${selectedPlaybook.tag}`}
            </span>
          </button>

          {!quota?.is_unlimited && (
            <span className="text-[11px] text-ink-muted">
              Restam <strong className="text-ink">{quota?.report_remaining ?? 3}</strong> de{" "}
              {quota?.report_limit ?? 3} documentos A4 no teste ·{" "}
              <Link href="/planos" className="text-brand-ink font-semibold hover:underline">
                Ver Planos
              </Link>
            </span>
          )}
        </div>

        {/* Prévia da Peça A4 Gerada */}
        {pieceResult && (
          <div className="pt-4 border-t border-hairline space-y-3">
            <div className="flex flex-wrap items-center justify-between gap-2">
              <div>
                <p className="text-xs font-bold text-ink">{pieceResult.report_title}</p>
                <p className="text-[11px] text-ink-muted">
                  Salvo automaticamente em <strong>Dossiês &amp; Relatórios A4 · Dr. Li</strong>
                </p>
              </div>
              <div className="flex flex-wrap items-center gap-2">
                <button
                  type="button"
                  onClick={handlePrintPiece}
                  className="h-9 px-3.5 rounded-xl bg-[#E04400] hover:bg-[#c83b00] text-white text-xs font-semibold inline-flex items-center gap-1.5 cursor-pointer"
                >
                  <Printer size={13} />
                  <span>Baixar PDF A4</span>
                </button>
                <button
                  type="button"
                  onClick={handleSendWhatsApp}
                  className="h-9 px-3.5 rounded-xl bg-emerald-600 hover:bg-emerald-500 text-white text-xs font-semibold inline-flex items-center gap-1.5 cursor-pointer"
                >
                  <MessageCircle size={13} />
                  <span>Enviar no WhatsApp</span>
                </button>
                <button
                  type="button"
                  onClick={handleCopyPiece}
                  className="h-9 px-3 rounded-xl border border-hairline bg-surface hover:bg-hover text-xs text-ink-secondary inline-flex items-center gap-1.5 cursor-pointer"
                >
                  {copiedPiece ? <Check size={13} className="text-emerald-400" /> : <Copy size={13} />}
                  <span>{copiedPiece ? "Copiado" : "Copiar"}</span>
                </button>
              </div>
            </div>

            <pre className="rounded-xl border border-hairline bg-surface p-4 text-[11px] text-ink-secondary whitespace-pre-wrap font-sans leading-relaxed max-h-[340px] overflow-y-auto">
              {pieceResult.report_text}
            </pre>

            {Array.isArray(pieceResult.cited_articles) && pieceResult.cited_articles.length > 0 && (
              <div className="flex flex-wrap items-center gap-2">
                <span className="text-[11px] font-semibold text-ink-muted">Artigos citados:</span>
                {pieceResult.cited_articles.map((a: any) => (
                  <a
                    key={`${a.norm_short}-${a.article}`}
                    href={a.source_url}
                    target="_blank"
                    rel="noopener noreferrer"
                    className="inline-flex items-center gap-1 px-2.5 py-1 rounded-full bg-brand/10 border border-brand/25 text-brand-ink text-[11px] font-medium hover:underline"
                  >
                    <span>{a.label}</span>
                    <ExternalLink size={10} />
                  </a>
                ))}
              </div>
            )}
          </div>
        )}
      </div>

      {/* CAMADA 3: BUSCA RÁPIDA NO CÓDIGO OFICIAL (ARTIGOS COLAPSÁVEIS — SEM MURO DE TEXTO) */}
      <div className="rounded-2xl border border-hairline bg-elevated p-5 space-y-4">
        <div className="flex flex-wrap items-center justify-between gap-2">
          <div>
            <h3 className="text-sm font-bold text-ink flex items-center gap-2">
              <BookOpen size={15} className="text-amber-400" />
              <span>Consulta Direta à Legislação ({normsInfo?.total_articles || 944} artigos oficiais)</span>
            </h3>
            <p className="text-[11px] text-ink-muted">
              Pesquise um artigo específico para conferir o texto literal do Planalto ou usá-lo direto em uma Peça A4.
            </p>
          </div>
        </div>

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
              placeholder="Ex.: 'Art. 75 dispensa', 'Art. 67 atestado', 'empate ficto', 'LC 214'..."
              className="w-full h-10 pl-10 pr-4 rounded-xl border border-hairline-strong bg-surface text-xs text-ink placeholder:text-ink-muted focus:outline-none focus:border-brand"
            />
          </div>
          <select
            value={selectedNorm}
            onChange={(e) => setSelectedNorm(e.target.value)}
            className="h-10 px-3 rounded-xl border border-hairline-strong bg-surface text-xs text-ink w-full sm:w-auto min-w-0 max-w-full focus:outline-none focus:border-brand"
          >
            <option value="">Todas as normas</option>
            {(normsInfo?.norms || []).map((n: any) => (
              <option key={n.id} value={n.id}>
                {n.short_name} ({n.articles_count} arts.)
              </option>
            ))}
          </select>
          <button
            type="submit"
            disabled={loadingLegal}
            className="h-10 px-5 rounded-xl bg-brand hover:bg-brand-hover text-white text-xs font-semibold cursor-pointer"
          >
            {loadingLegal ? "Buscando..." : "Pesquisar"}
          </button>
        </form>

        <div className="space-y-2">
          {articles.map((art) => {
            const key = `${art.norm_id}-${art.article}`;
            const isOpen = expandedArt === key;
            return (
              <div
                key={key}
                className="rounded-xl border border-hairline bg-surface overflow-hidden"
              >
                <div className="p-3.5 flex flex-wrap items-center justify-between gap-2">
                  <button
                    type="button"
                    onClick={() => setExpandedArt(isOpen ? "" : key)}
                    className="flex items-center gap-2 text-left min-w-0 flex-1 cursor-pointer"
                  >
                    <ShieldCheck size={14} className="text-amber-400 shrink-0" />
                    <span className="text-xs font-bold text-brand-ink shrink-0">{art.label}</span>
                    <span className="text-[11px] text-ink-muted truncate">{art.norm_title}</span>
                    {isOpen ? (
                      <ChevronUp size={14} className="text-ink-muted ml-auto shrink-0" />
                    ) : (
                      <ChevronDown size={14} className="text-ink-muted ml-auto shrink-0" />
                    )}
                  </button>

                  <div className="flex items-center gap-1.5 shrink-0">
                    <button
                      type="button"
                      onClick={() => handleGeneratePiece("ARTIGO_AVULSO", art.norm_id, art.article)}
                      className="h-7 px-2.5 rounded-lg bg-brand/15 hover:bg-brand/25 border border-brand/30 text-[11px] font-semibold text-brand-ink cursor-pointer"
                    >
                      Usar em Peça A4
                    </button>
                    <button
                      type="button"
                      onClick={() => handleCopyArticle(art)}
                      className="h-7 px-2 rounded-lg border border-hairline bg-elevated hover:bg-hover text-[11px] text-ink-secondary inline-flex items-center gap-1 cursor-pointer"
                    >
                      {copiedArtId === key ? <Check size={11} className="text-emerald-400" /> : <Copy size={11} />}
                    </button>
                    <a
                      href={art.source_url}
                      target="_blank"
                      rel="noopener noreferrer"
                      className="h-7 px-2 rounded-lg border border-hairline bg-elevated hover:bg-hover text-[11px] text-ink-secondary inline-flex items-center"
                      title="Abrir fonte oficial no Planalto"
                    >
                      <ExternalLink size={11} />
                    </a>
                  </div>
                </div>

                {isOpen && (
                  <div className="px-4 pb-4 pt-2 border-t border-hairline text-xs text-ink-secondary whitespace-pre-wrap leading-relaxed bg-elevated/40">
                    {art.text}
                  </div>
                )}
              </div>
            );
          })}
        </div>
      </div>

      <DrLiCredibilitySeals />
    </div>
  );
}
