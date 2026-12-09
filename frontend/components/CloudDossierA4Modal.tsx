"use client";

import React, { useEffect, useLayoutEffect, useMemo, useRef, useState } from "react";
import { createPortal } from "react-dom";
import {
  X,
  Printer,
  FileDown,
  Share2,
  ExternalLink,
  ShieldCheck,
  FileText,
  CheckCircle2,
  AlertTriangle,
  Link2,
  Sparkles,
  Maximize2,
  Minimize2,
  TrendingUp,
  RefreshCw,
  MessageCircle,
  ChevronDown,
} from "lucide-react";
import ProspectLogo from "./ProspectLogo";

const SHEET_WIDTH_PX = 794;
const SHEET_HEIGHT_PX = 1122;
const SHEET_PAD_X = 52; // ~14mm
const SHEET_PAD_Y = 45; // ~12mm
const BLOCK_GAP = 14;

interface CloudDossierA4ModalProps {
  mode: "dossier" | "spreadsheet";
  dossier?: any;
  savedItems?: any[];
  userName?: string;
  onRegenerate?: () => void;
  onClose: () => void;
}

interface AtomicBlock {
  id: string;
  node: React.ReactNode;
}

function chunkArray<T>(arr: T[], size: number): T[][] {
  if (!Array.isArray(arr) || arr.length === 0) return [];
  const out: T[][] = [];
  for (let i = 0; i < arr.length; i += size) {
    out.push(arr.slice(i, i + size));
  }
  return out;
}

function formatMoneyBR(val: any, orcamentoSigiloso?: boolean, fallbackText = "NÃO INFORMADO NO DOCUMENTO OFICIAL"): string {
  const num = Number(val || 0);
  if (num > 0) {
    return num.toLocaleString("pt-BR", { style: "currency", currency: "BRL" });
  }
  if (orcamentoSigiloso) return "Sigiloso (Art. 24)";
  return fallbackText;
}

export default function CloudDossierA4Modal({
  mode,
  dossier,
  savedItems = [],
  userName = "",
  onRegenerate,
  onClose,
}: CloudDossierA4ModalProps) {
  const [mounted, setMounted] = useState(false);
  const [exportingPdf, setExportingPdf] = useState(false);
  const [sharingPdf, setSharingPdf] = useState(false);
  const [shareMenuOpen, setShareMenuOpen] = useState(false);
  const [viewportWidth, setViewportWidth] = useState<number>(
    typeof window !== "undefined" ? window.innerWidth : 1280
  );
  const [fitToScreen, setFitToScreen] = useState(true);

  const measureHeader1Ref = useRef<HTMLDivElement>(null);
  const measureHeaderContRef = useRef<HTMLDivElement>(null);
  const measureFooterRef = useRef<HTMLDivElement>(null);
  const measureBlockRefs = useRef<(HTMLDivElement | null)[]>([]);
  const sheetRefs = useRef<(HTMLDivElement | null)[]>([]);

  const [dossierPages, setDossierPages] = useState<number[][]>([[0]]);

  useEffect(() => {
    setMounted(true);
    document.body.classList.add("printing-a4-modal");
    const prevOverflow = document.body.style.overflow;
    document.body.style.overflow = "hidden";

    const handleResize = () => setViewportWidth(window.innerWidth);
    const handleKeyDown = (e: KeyboardEvent) => {
      if (e.key === "Escape") onClose();
    };
    window.addEventListener("resize", handleResize);
    window.addEventListener("keydown", handleKeyDown);

    return () => {
      document.body.classList.remove("printing-a4-modal");
      document.body.style.overflow = prevOverflow;
      window.removeEventListener("resize", handleResize);
      window.removeEventListener("keydown", handleKeyDown);
    };
  }, [onClose]);

  const id = dossier?.identificacao || {};
  const laya = dossier?.laya || {};
  const hermes = dossier?.hermes || {};
  const atlasMarket = dossier?.atlas_market || null;
  const fontes = dossier?.fontes_oficiais || {};
  const anexos: any[] = Array.isArray(fontes.anexos) ? fontes.anexos : [];
  const empresa = dossier?.empresa_usuaria || {};
  const hasLinkedCompany =
    empresa.linked === true ||
    (empresa.linked !== false &&
      Boolean(
        (empresa.cnpj || empresa.nome_fantasia || empresa.razao_social || "").trim() ||
          (empresa.company_name && empresa.company_name !== "Empresa não configurada")
      ));
  const hasLauraAudit = hasLinkedCompany && laya.active !== false && Boolean(laya.status);
  const companyBrand = hasLinkedCompany
    ? (empresa.nome_fantasia || empresa.company_name || userName || "").trim()
    : "";
  const companyLogo = hasLinkedCompany ? empresa.logo_data || "" : "";
  const companyCnpj = hasLinkedCompany ? empresa.cnpj || "" : "";
  const companyName = companyBrand;
  const generatedAt = dossier?.gerado_em || new Date().toLocaleDateString("pt-BR");

  // Blocos atômicos do Dossiê — nenhum bloco é cortado ao meio entre páginas
  const dossierBlocks: AtomicBlock[] = useMemo(() => {
    if (mode !== "dossier" || !dossier) return [];
    const blocks: AtomicBlock[] = [];
    let secNum = 1;
    const idNum = secNum++;
    const lauraNum = hasLauraAudit ? secNum++ : 0;
    const resumoNum = secNum++;
    const reqNum = secNum++;
    const fontesNum = secNum++;

    const badgeClass =
      "inline-block w-5 h-5 leading-[20px] text-center rounded bg-[#181715] text-white text-[10px] font-black shrink-0";

    // 1. Identificação Técnica Complementar (PNCP)
    blocks.push({
      id: "identificacao",
      node: (
        <section className="border border-[#E4DFD5] rounded-lg p-3.5 bg-[#FAF9F6]">
          <h2 className="text-[11px] font-black uppercase tracking-wider text-[#181715] mb-2.5 flex items-center gap-1.5 leading-snug">
            <span className={badgeClass}>{idNum}</span>
            <span>Identificação Oficial do Certame (PNCP)</span>
          </h2>
          <div className="grid grid-cols-2 gap-x-4 gap-y-1.5 text-[11px]">
            <div>
              <span className="font-semibold text-[#7C7970]">Órgão:</span>{" "}
              <span className="font-bold text-[#181715]">{id.orgao || "N/D"}</span>
            </div>
            <div>
              <span className="font-semibold text-[#7C7970]">Unidade:</span>{" "}
              <span className="text-[#181715]">{id.unidade || "NÃO INFORMADO NO DOCUMENTO OFICIAL"}</span>
            </div>
            <div>
              <span className="font-semibold text-[#7C7970]">CNPJ Órgão:</span>{" "}
              <span className="font-mono tabular-nums text-[#181715]">{id.cnpj_orgao || "N/D"}</span>
            </div>
            <div>
              <span className="font-semibold text-[#7C7970]">ID PNCP:</span>{" "}
              <span className="font-mono tabular-nums text-[#181715]">{id.pncp_id || "N/D"}</span>
            </div>
            <div>
              <span className="font-semibold text-[#7C7970]">Localidade:</span>{" "}
              <span className="text-[#181715]">
                {id.city || "N/D"}/{id.uf || "N/D"}
              </span>
            </div>
            <div>
              <span className="font-semibold text-[#7C7970]">Edital / Processo:</span>{" "}
              <span className="text-[#181715]">
                {id.edital_number || "N/D"} ({id.process_number || "NÃO INFORMADO NO DOCUMENTO OFICIAL"})
              </span>
            </div>
            <div>
              <span className="font-semibold text-[#7C7970]">Publicação PNCP:</span>{" "}
              <span className="tabular-nums text-[#181715]">{id.publish_date || "N/D"}</span>
            </div>
            <div>
              <span className="font-semibold text-[#7C7970]">Situação PNCP:</span>{" "}
              <span className="text-[#181715]">{id.situacao || "Ativa / Em divulgação"}</span>
            </div>
          </div>
        </section>
      ),
    });

    // 2. Parecer de Aderência — Auditora Laura (somente quando há empresa participante vinculada)
    if (hasLauraAudit) {
      blocks.push({
        id: "parecer_laura",
        node: (
          <section className="border border-[#E4DFD5] rounded-lg p-3.5 bg-white">
            <div className="flex items-center justify-between gap-2 mb-2">
              <h2 className="text-[11px] font-black uppercase tracking-wider text-[#181715] flex items-center gap-1.5 leading-snug">
                <span className={badgeClass}>{lauraNum}</span>
                <span>Parecer de Aderência — Auditora Laura ({laya.nicho_avaliado || "Multi-nicho"})</span>
              </h2>
              <span
                className={`px-2.5 py-0.5 rounded-full font-bold text-[10px] leading-normal tabular-nums shrink-0 ${
                  laya.status === "APTO"
                    ? "bg-emerald-50 text-[#15803D] border border-emerald-200"
                    : laya.status === "ATENCAO"
                    ? "bg-amber-50 text-[#B45309] border border-amber-200"
                    : "bg-red-50 text-[#B91C1C] border border-red-200"
                }`}
              >
                {laya.status || "ANÁLISE"} • Score {laya.score ?? 0}/100
              </span>
            </div>
            <ul className="space-y-1 text-[11px] text-[#52504A]">
              {(laya.motivos || []).map((m: string, i: number) => (
                <li key={i} className="flex items-start gap-1.5">
                  <CheckCircle2 size={13} className="text-[#15803D] shrink-0 mt-0.5" />
                  <span>{m}</span>
                </li>
              ))}
              {(laya.alertas || []).map((a: string, i: number) => (
                <li key={`a-${i}`} className="flex items-start gap-1.5 text-[#B45309]">
                  <AlertTriangle size={13} className="text-[#B45309] shrink-0 mt-0.5" />
                  <span>{a}</span>
                </li>
              ))}
            </ul>
            {laya.document_checklist?.items?.length > 0 && (
              <div className="mt-2.5 pt-2 border-t border-[#E4DFD5]">
                <p className="text-[10px] font-bold uppercase tracking-wide text-[#081B4B] mb-1.5">
                  Cruzamento Cofre de Certidões &amp; Declarações ({laya.document_checklist.valid_count}/
                  {laya.document_checklist.total_required} OK):
                </p>
                <div className="flex flex-wrap gap-1.5">
                  {laya.document_checklist.items.map((chk: any, idx: number) => {
                    const ok =
                      chk.status === "VALIDO" ||
                      chk.status === "SEM_VALIDADE" ||
                      chk.status === "VENCE_EM_BREVE";
                    return (
                      <span
                        key={idx}
                        className={`px-2 py-0.5 rounded text-[10px] font-semibold border leading-normal ${
                          ok
                            ? "bg-emerald-50 text-[#15803D] border-emerald-200"
                            : "bg-red-50 text-[#B91C1C] border-red-200"
                        }`}
                      >
                        {chk.item}: {chk.status}
                      </span>
                    );
                  })}
                </div>
              </div>
            )}
          </section>
        ),
      });
    }

    // Resumo Executivo (Dr. Li)
    blocks.push({
      id: "resumo_executivo",
      node: (
        <section className="border border-[#E4DFD5] rounded-lg p-3.5 bg-white">
          <h2 className="text-[11px] font-black uppercase tracking-wider text-[#181715] mb-2 flex items-center gap-1.5 leading-snug">
            <span className={badgeClass}>{resumoNum}</span>
            <span>Resumo Executivo &amp; Objeto ({hermes.motor || "Dr. Li"})</span>
          </h2>
          <p className="text-[11.5px] leading-relaxed text-[#181715]">
            {hermes.resumo_executivo || "NÃO INFORMADO NO DOCUMENTO OFICIAL"}
          </p>
        </section>
      ),
    });

    // 3B. Escopo de Serviços em blocos de até 7 itens para paginar sem quebrar listas grandes
    const escopoList: string[] = Array.isArray(hermes.escopo_servicos) ? hermes.escopo_servicos : [];
    const escopoChunks = chunkArray(escopoList, 7);
    escopoChunks.forEach((chunk, cIdx) => {
      blocks.push({
        id: `escopo_${cIdx}`,
        node: (
          <section className="border border-[#E4DFD5] rounded-lg p-3.5 bg-white">
            <p className="text-[11px] font-bold uppercase tracking-wide text-[#181715] mb-1.5">
              Itens / Escopo Principal {cIdx > 0 ? `(continuação ${cIdx + 1})` : ""}
            </p>
            <ul className="list-disc pl-5 space-y-1 text-[11px] text-[#52504A] leading-snug">
              {chunk.map((item, idx) => (
                <li key={idx}>{item}</li>
              ))}
            </ul>
          </section>
        ),
      });
    });

    // 3C. Lista de Materiais em blocos de até 7 itens
    const matList: string[] = Array.isArray(hermes.lista_materiais) ? hermes.lista_materiais : [];
    const matChunks = chunkArray(matList, 7);
    matChunks.forEach((chunk, cIdx) => {
      blocks.push({
        id: `materiais_${cIdx}`,
        node: (
          <section className="border border-[#E4DFD5] rounded-lg p-3.5 bg-white">
            <p className="text-[11px] font-bold uppercase tracking-wide text-[#181715] mb-1.5">
              Lista de Materiais / Insumos Extraídos {cIdx > 0 ? `(continuação ${cIdx + 1})` : ""}
            </p>
            <ul className="list-disc pl-5 space-y-1 text-[11px] text-[#52504A] leading-snug">
              {chunk.map((m, idx) => (
                <li key={idx}>{m}</li>
              ))}
            </ul>
          </section>
        ),
      });
    });

    // 4. Requisitos de Habilitação (blocos de até 8 itens)
    const reqList: string[] = Array.isArray(hermes.requisitos_habilitacao)
      ? hermes.requisitos_habilitacao
      : [];
    const reqChunks = reqList.length > 0 ? chunkArray(reqList, 8) : [["NÃO INFORMADO NO DOCUMENTO OFICIAL"]];
    reqChunks.forEach((chunk, cIdx) => {
      blocks.push({
        id: `requisitos_${cIdx}`,
        node: (
          <section className="border border-[#E4DFD5] rounded-lg p-3.5 bg-white">
            <h2 className="text-[11px] font-black uppercase tracking-wider text-[#181715] mb-2 flex items-center gap-1.5 leading-snug">
              <span className={badgeClass}>{reqNum}</span>
              <span>Requisitos de Habilitação {cIdx > 0 ? `(continuação ${cIdx + 1})` : ""}</span>
            </h2>
            <ul className="list-disc pl-5 space-y-1 text-[11px] text-[#52504A] leading-snug">
              {chunk.map((r, idx) => (
                <li key={idx}>{r}</li>
              ))}
            </ul>
          </section>
        ),
      });
    });

    // 4A. Pesquisa de Mercado Automática (Atlas · PNCP Real) quando orçamento é sigiloso ou sem valor na capa
    if (atlasMarket && Number(id.estimated_value || 0) <= 0) {
      const aStats = atlasMarket.statistics || {};
      const aSamples: any[] = Array.isArray(atlasMarket.samples) ? atlasMarket.samples.slice(0, 4) : [];
      const aHist: any[] = Array.isArray(atlasMarket.orgao_history) ? atlasMarket.orgao_history.slice(0, 3) : [];
      const hasMarketStats = Number(aStats.sample_size || 0) > 0;

      blocks.push({
        id: "atlas_market_benchmark",
        node: (
          <section className="border border-[#C7D2FE] rounded-lg p-3.5 bg-[#F5F7FF]">
            <div className="flex items-start justify-between gap-2 mb-2">
              <div>
                <h2 className="text-[11px] font-black uppercase tracking-wider text-[#1E3A8A] flex items-center gap-1.5">
                  <TrendingUp size={13} className="text-[#4338CA]" />
                  Pesquisa de Mercado Automática (Atlas · PNCP Real)
                </h2>
                <p className="text-[9.5px] text-[#4338CA] mt-0.5">
                  Termo pesquisado: <strong>&quot;{atlasMarket.query_used || "N/D"}&quot;</strong> • Foco:{" "}
                  <strong>{atlasMarket.uf_focus || "BRASIL"}</strong>
                </p>
              </div>
              <span className="text-[8.5px] font-bold uppercase tracking-wide px-2 py-0.5 rounded bg-white border border-[#C7D2FE] text-[#3730A3] shrink-0">
                Referência externa — Não é valor do Edital
              </span>
            </div>

            {hasMarketStats ? (
              <>
                <div className="grid grid-cols-4 gap-2 mb-2.5">
                  <div className="bg-white border border-[#DDE3FE] rounded px-2 py-1.5">
                    <p className="text-[8.5px] font-bold uppercase text-[#64748B]">Mínimo PNCP</p>
                    <p className="text-[11px] font-black text-[#181715] tabular-nums">
                      {formatMoneyBR(aStats.min, false, "N/D")}
                    </p>
                  </div>
                  <div className="bg-white border border-[#818CF8] rounded px-2 py-1.5">
                    <p className="text-[8.5px] font-bold uppercase text-[#3730A3]">Mediana Mercado</p>
                    <p className="text-[11.5px] font-black text-[#1E3A8A] tabular-nums">
                      {formatMoneyBR(aStats.median, false, "N/D")}
                    </p>
                  </div>
                  <div className="bg-white border border-[#DDE3FE] rounded px-2 py-1.5">
                    <p className="text-[8.5px] font-bold uppercase text-[#64748B]">Média s/ Outliers</p>
                    <p className="text-[11px] font-black text-[#181715] tabular-nums">
                      {formatMoneyBR(aStats.mean, false, "N/D")}
                    </p>
                  </div>
                  <div className="bg-white border border-[#DDE3FE] rounded px-2 py-1.5">
                    <p className="text-[8.5px] font-bold uppercase text-[#64748B]">Máximo PNCP</p>
                    <p className="text-[11px] font-black text-[#181715] tabular-nums">
                      {formatMoneyBR(aStats.max, false, "N/D")}
                    </p>
                  </div>
                </div>

                {aSamples.length > 0 && (
                  <div className="bg-white border border-[#DDE3FE] rounded overflow-hidden mb-2">
                    <table className="w-full text-left border-collapse text-[9.5px]">
                      <thead className="bg-[#EEF2FF] text-[#1E3A8A] uppercase font-bold">
                        <tr>
                          <th className="py-1 px-2 border-b border-[#DDE3FE]">Órgão / UF</th>
                          <th className="py-1 px-2 border-b border-[#DDE3FE]">Objeto PNCP ({aStats.sample_size} amostra(s))</th>
                          <th className="py-1 px-2 border-b border-[#DDE3FE] text-right">Valor</th>
                        </tr>
                      </thead>
                      <tbody>
                        {aSamples.map((s, idx) => (
                          <tr key={idx} className="border-t border-[#F1F5F9] align-top">
                            <td className="py-1.5 px-2 font-semibold text-[#181715] w-[170px] leading-snug break-words">
                              {s.orgao} {s.uf ? `(${s.uf})` : ""}
                            </td>
                            <td className="py-1.5 px-2 text-[#52504A] leading-snug break-words" title={s.objeto}>
                              {String(s.objeto || "").length > 140
                                ? `${String(s.objeto).slice(0, 137)}...`
                                : s.objeto}
                            </td>
                            <td className="py-1.5 px-2 text-right font-bold text-[#15803D] tabular-nums whitespace-nowrap">
                              {formatMoneyBR(s.valor_referencia, false, "N/D")}
                            </td>
                          </tr>
                        ))}
                      </tbody>
                    </table>
                  </div>
                )}
              </>
            ) : (
              <p className="text-[10px] text-[#4338CA] bg-white border border-[#DDE3FE] rounded px-2.5 py-1.5 mb-2">
                Sem amostras compatíveis retornadas pelo PNCP nesta consulta — utilize a aba Mercado (Atlas) para pesquisar termos alternativos.
              </p>
            )}

            {aHist.length > 0 && (
              <div className="bg-white border border-[#DDE3FE] rounded px-2.5 py-2 mb-2">
                <p className="text-[9.5px] font-black uppercase tracking-wide text-[#1E3A8A] mb-1">
                  Histórico de Contratos Públicos deste Órgão (PNCP)
                </p>
                <ul className="space-y-1 text-[10px]">
                  {aHist.map((h, idx) => (
                    <li key={idx} className="flex items-start justify-between gap-2 text-[#52504A] leading-snug">
                      <span className="min-w-0 flex-1 break-words">
                        {h.mesmo_objeto && (
                          <span className="inline-block mr-1.5 px-1.5 py-0.5 rounded bg-emerald-100 text-[#15803D] font-bold text-[8.5px]">
                            Objeto similar
                          </span>
                        )}
                        <span className="text-[#181715] font-medium">{h.objeto}</span>
                      </span>
                      <span className="font-bold text-[#181715] tabular-nums shrink-0">
                        {formatMoneyBR(h.valor_global, false, "N/D")}
                      </span>
                    </li>
                  ))}
                </ul>
              </div>
            )}

            {atlasMarket.disclaimer && (
              <p className="text-[8.5px] text-[#475569] italic">{atlasMarket.disclaimer}</p>
            )}
          </section>
        ),
      });
    }

    // 4B. Estratégia de Lances (bloco próprio destacado — nunca dividido ao meio)
    if (hermes.estrategia_lances) {
      blocks.push({
        id: "estrategia_lances",
        node: (
          <section className="bg-[#FEF8EC] border border-[#EED39B] rounded-lg p-3.5 text-[#181715]">
            <p className="text-[11px] font-black text-[#B45309] mb-1 flex items-center gap-1.5 uppercase tracking-wide">
              <Sparkles size={13} /> Estratégia de Lances &amp; Precificação (Dr. Li)
            </p>
            <p className="text-[11.5px] leading-relaxed text-[#52504A]">{hermes.estrategia_lances}</p>
          </section>
        ),
      });
    }

    // 5. Fontes Oficiais de Origem (cabeçalho + documentos lidos + primeiros anexos; anexos extras paginam)
    const anexosChunks = chunkArray(anexos, 5);
    const firstAnexos = anexosChunks[0] || [];
    blocks.push({
      id: "fontes_oficiais_main",
      node: (
        <section className="border-2 border-[#181715] rounded-lg p-3.5 bg-[#FAF9F6]">
          <h2 className="text-[11px] font-black uppercase tracking-wider text-[#181715] mb-1.5 flex items-center gap-1.5 leading-snug">
            <Link2 size={14} className="text-[#E04400] shrink-0" />
            <span>{fontesNum}. Fontes Oficiais de Origem (Prova Documental PNCP)</span>
          </h2>
          <p className="text-[10.5px] text-[#52504A] mb-2">
            Dados extraídos diretamente dos documentos públicos abaixo
            {fontes.paginas_lidas > 0 ? (
              <span className="font-bold text-[#181715]">
                {" "}
                ({fontes.paginas_lidas} de {fontes.total_paginas_pdf} páginas lidas em memória)
              </span>
            ) : null}
            .
          </p>

          {(fontes.arquivos_lidos || []).length > 0 && (
            <div className="mb-2 bg-emerald-50 border border-emerald-200 rounded px-2.5 py-1.5">
              <p className="text-[9.5px] font-black uppercase tracking-wide text-[#15803D] mb-1">
                Documentos efetivamente lidos ({fontes.arquivos_lidos.length})
              </p>
              <ul className="space-y-0.5">
                {fontes.arquivos_lidos.map((f: string, i: number) => (
                  <li key={i} className="text-[10.5px] text-emerald-900 flex items-start gap-1.5">
                    <CheckCircle2 size={11} className="mt-0.5 shrink-0" />
                    <span className="break-words">{f}</span>
                  </li>
                ))}
              </ul>
            </div>
          )}

          <div className="space-y-1.5">
            {fontes.portal_pncp_url && (() => {
              const isPortalCompras =
                fontes.source_portal === "Portal de Compras Públicas" ||
                String(fontes.portal_pncp_url || "").includes("portaldecompraspublicas");
              return (
                <div className="flex items-center justify-between gap-2 bg-white border border-[#E4DFD5] rounded px-2.5 py-1.5 text-[11px]">
                  <span className="font-bold text-[#181715]">
                    {isPortalCompras
                      ? "Fonte Oficial: Portal de Compras Públicas (Processo)"
                      : "Fonte Oficial: PNCP (Página do Edital)"}
                  </span>
                  <a
                    href={fontes.portal_pncp_url}
                    target="_blank"
                    rel="noopener noreferrer"
                    className="text-[#D00000] underline font-bold inline-flex items-center gap-1 shrink-0"
                  >
                    {isPortalCompras ? "Abrir no Portal" : "Abrir no PNCP"} <ExternalLink size={11} />
                  </a>
                </div>
              );
            })()}

            {firstAnexos.map((ax, i) => (
              <div
                key={i}
                className="flex items-center justify-between gap-2 bg-white border border-[#E4DFD5] rounded px-2.5 py-1.5 text-[11px]"
              >
                <div className="min-w-0 flex-1">
                  <span className="font-bold text-[#181715] block leading-snug break-words">{ax.titulo}</span>
                  <span className="text-[9.5px] text-[#7C7970] leading-snug">
                    {ax.tipo} • {ax.data_publicacao}
                  </span>
                </div>
                <a
                  href={ax.url}
                  target="_blank"
                  rel="noopener noreferrer"
                  className="text-[#E04400] underline font-bold inline-flex items-center gap-1 shrink-0"
                >
                  Baixar Anexo <ExternalLink size={11} />
                </a>
              </div>
            ))}

            {anexos.length === 0 && (
              <p className="text-[10.5px] text-[#7C7970] italic">
                Nenhum anexo PDF listado separadamente na API; consulte o link oficial do PNCP acima.
              </p>
            )}
          </div>
        </section>
      ),
    });

    anexosChunks.slice(1).forEach((chunk, idx) => {
      blocks.push({
        id: `fontes_anexos_cont_${idx}`,
        node: (
          <section className="border border-[#E4DFD5] rounded-lg p-3.5 bg-[#FAF9F6]">
            <p className="text-[10.5px] font-bold uppercase tracking-wide text-[#181715] mb-2">
              Anexos Oficiais PNCP (continuação {idx + 2})
            </p>
            <div className="space-y-1.5">
              {chunk.map((ax, i) => (
                <div
                  key={i}
                  className="flex items-center justify-between gap-2 bg-white border border-[#E4DFD5] rounded px-2.5 py-1.5 text-[11px]"
                >
                  <div className="min-w-0 flex-1">
                    <span className="font-bold text-[#181715] block leading-snug break-words">{ax.titulo}</span>
                    <span className="text-[9.5px] text-[#7C7970] leading-snug">
                      {ax.tipo} • {ax.data_publicacao}
                    </span>
                  </div>
                  <a
                    href={ax.url}
                    target="_blank"
                    rel="noopener noreferrer"
                    className="text-[#E04400] underline font-bold inline-flex items-center gap-1 shrink-0"
                  >
                    Baixar Anexo <ExternalLink size={11} />
                  </a>
                </div>
              ))}
            </div>
          </section>
        ),
      });
    });

    return blocks;
  }, [mode, dossier, id, laya, hermes, atlasMarket, fontes, anexos, hasLauraAudit]);

  // Cabeçalho Executivo da Página 1
  const renderPage1Header = () => (
    <div className="mb-4">
      <div className="h-[3px] w-full bg-[#E04400] rounded-full mb-3.5" />
      <div className="flex items-start justify-between gap-4 border-b border-[#E4DFD5] pb-3.5">
        <div className="min-w-0 flex-1">
          <div className="flex items-center gap-3 mb-2">
            <ProspectLogo height={24} forceTheme="light" />
            <span className="text-[9.5px] font-bold uppercase tracking-[0.14em] text-[#7C7970] border-l border-[#E4DFD5] pl-3">
              {mode === "dossier"
                ? "Dossiê Executivo de Oportunidade • Lei 14.133/2021"
                : "Planilha Consolidada de Oportunidades • PNCP"}
            </span>
          </div>

          {mode === "dossier" ? (
            <>
              <h1 className="text-[17px] font-black tracking-tight text-[#181715] leading-snug">
                {id.orgao || "ÓRGÃO NÃO INFORMADO"}
              </h1>
              <p className="text-[11px] font-semibold text-[#52504A] mt-0.5 leading-snug">
                {id.city || "N/D"}/{id.uf || "N/D"} • Emitido em {generatedAt}
                {hasLinkedCompany && companyName ? ` • Empresa: ${companyName}` : ""}
              </p>
            </>
          ) : (
            <>
              <h1 className="text-[18px] font-black tracking-tight text-[#181715] leading-snug">
                PLANILHA CONSOLIDADA DE OPORTUNIDADES
              </h1>
              <p className="text-[11px] font-semibold text-[#52504A] mt-0.5">
                Usuário: {userName || "Conta Prospect-On"} • Total de oportunidades: {savedItems.length} •{" "}
                {new Date().toLocaleDateString("pt-BR")}
              </p>
            </>
          )}
        </div>

        {mode === "dossier" && (hasLinkedCompany || hasLauraAudit) && (
          <div className="shrink-0 flex flex-col items-end gap-2">
            {hasLinkedCompany && (
              <div className="flex items-center gap-2 bg-[#FAF9F6] border border-[#E4DFD5] rounded-lg px-2.5 py-1.5 max-w-[240px]">
                {companyLogo && (
                  <img
                    src={companyLogo}
                    alt={companyBrand}
                    className="h-7 w-7 object-contain bg-white rounded border border-[#E4DFD5] p-0.5 shrink-0"
                  />
                )}
                <div className="min-w-0 text-right">
                  <p className="text-[8px] font-bold uppercase tracking-wider text-[#7C7970]">
                    Empresa Participante
                  </p>
                  <p className="text-[11px] font-black text-[#181715] uppercase leading-snug break-words">
                    {companyBrand}
                  </p>
                  {companyCnpj && (
                    <p className="text-[8.5px] font-mono text-[#7C7970] tabular-nums leading-normal">
                      CNPJ {companyCnpj}
                    </p>
                  )}
                </div>
              </div>
            )}

            {hasLauraAudit && (
              <div className="bg-[#FAF9F6] border border-[#E4DFD5] rounded-lg px-3 py-2 text-right min-w-[170px]">
                <p className="text-[9px] font-bold uppercase tracking-wider text-[#7C7970]">
                  Auditoria Técnica Laura
                </p>
                <div className="flex items-center justify-end gap-1.5 mt-0.5">
                  <span
                    className={`px-2 py-0.5 rounded text-[10px] font-black leading-normal ${
                      laya.status === "APTO"
                        ? "bg-emerald-50 text-[#15803D]"
                        : laya.status === "ATENCAO"
                        ? "bg-amber-50 text-[#B45309]"
                        : "bg-red-50 text-[#B91C1C]"
                    }`}
                  >
                    {laya.status || "ANÁLISE"}
                  </span>
                  <span className="text-sm font-black text-[#181715] leading-normal tabular-nums">
                    {laya.score ?? 0}/100
                  </span>
                </div>
                {laya.selo_laya && (
                  <p className="text-[8.5px] font-mono text-[#7C7970] mt-1 leading-normal">{laya.selo_laya}</p>
                )}
              </div>
            )}
          </div>
        )}
      </div>

      {mode === "dossier" && (
        <div className="grid grid-cols-4 gap-2.5 mt-3">
          <div className="border border-[#E4DFD5] rounded-lg px-2.5 py-2.5 bg-[#FAF9F6] min-w-0">
            <p className="text-[9px] font-bold uppercase tracking-wider text-[#7C7970] leading-normal">
              Valor Estimado
            </p>
            <p
              className={`text-[12px] font-black tabular-nums mt-1 leading-snug break-words ${
                Number(id.estimated_value || 0) > 0 ? "text-[#15803D]" : "text-[#52504A]"
              }`}
            >
              {formatMoneyBR(id.estimated_value, id.orcamento_sigiloso)}
            </p>
            {Number(id.estimated_value || 0) <= 0 && Number(atlasMarket?.statistics?.median || 0) > 0 && (
              <p className="text-[9.5px] font-bold text-[#3730A3] tabular-nums mt-0.5 leading-snug break-words">
                Ref. Atlas: {formatMoneyBR(atlasMarket.statistics.median)}
              </p>
            )}
          </div>

          <div className="border border-[#E4DFD5] rounded-lg px-2.5 py-2.5 bg-[#FAF9F6] min-w-0">
            <p className="text-[9px] font-bold uppercase tracking-wider text-[#7C7970] leading-normal">
              Sessão / Abertura
            </p>
            <p className="text-[11px] font-black text-[#B91C1C] tabular-nums mt-1 leading-snug break-words">
              {id.session_date || "NÃO INFORMADO NO DOC."}
            </p>
          </div>

          <div className="border border-[#E4DFD5] rounded-lg px-2.5 py-2.5 bg-[#FAF9F6] min-w-0">
            <p className="text-[9px] font-bold uppercase tracking-wider text-[#7C7970] leading-normal">
              Modalidade &amp; Edital
            </p>
            <p className="text-[10.5px] font-bold text-[#181715] mt-1 leading-snug break-words">
              {id.edital_number ? `Edital ${id.edital_number}` : "Edital PNCP"}
            </p>
            <p className="text-[9.5px] font-semibold text-[#52504A] leading-snug break-words">
              {id.modality || "N/D"}
            </p>
          </div>

          <div className="border border-[#E4DFD5] rounded-lg px-2.5 py-2.5 bg-[#FAF9F6] min-w-0">
            <p className="text-[9px] font-bold uppercase tracking-wider text-[#7C7970] leading-normal">
              CNPJ / Processo
            </p>
            <p className="text-[10px] font-mono font-bold text-[#181715] tabular-nums mt-1 leading-snug break-all">
              {id.cnpj_orgao || "N/D"}
            </p>
            {id.process_number && !String(id.process_number).includes("NÃO INFORMADO") && (
              <p className="text-[9px] font-mono text-[#52504A] leading-snug break-words">
                Proc. {id.process_number}
              </p>
            )}
          </div>
        </div>
      )}
    </div>
  );

  // Mini-cabeçalho de continuação para Páginas 2, 3...
  const renderContinuationHeader = () => (
    <div className="flex items-center justify-between gap-3 border-b border-[#E4DFD5] pb-2.5 mb-4">
      <div className="flex items-center gap-2.5 min-w-0">
        <ProspectLogo height={18} forceTheme="light" />
        <span className="text-[10px] font-bold uppercase tracking-wider text-[#7C7970] border-l border-[#E4DFD5] pl-2.5 shrink-0">
          {mode === "dossier" ? "Dossiê Executivo" : "Planilha Consolidada"}
        </span>
        {mode === "dossier" && (
          <span className="text-[11px] font-bold text-[#181715] truncate">
            {id.orgao} ({id.city}/{id.uf})
          </span>
        )}
      </div>
      {mode === "dossier" ? (
        <div className="text-[10px] font-mono text-[#52504A] tabular-nums shrink-0">
          Edital {id.edital_number || "N/D"} • Sessão: {id.session_date || "N/D"}
        </div>
      ) : (
        <div className="text-[10px] text-[#52504A] shrink-0">
          {savedItems.length} oportunidade(s) salva(s)
        </div>
      )}
    </div>
  );

  // Rodapé padronizado para todas as folhas
  const renderFooter = (pageNum: number, totalPages: number) => (
    <div className="mt-4 pt-2.5 border-t border-[#E4DFD5] flex items-center justify-between text-[10px] text-[#7C7970]">
      <span className="flex items-center gap-1.5">
        <ShieldCheck size={12} className="text-[#181715]" />
        <strong className="text-[#181715]">Prospect-On</strong> • Documento gerado exclusivamente com dados oficiais PNCP
      </span>
      <span className="font-bold text-[#181715] tabular-nums">
        Página {pageNum} de {totalPages}
      </span>
    </div>
  );

  // Medição real off-screen para paginar os blocos sem cortes e sem transbordar a folha A4
  useLayoutEffect(() => {
    if (!mounted || mode !== "dossier" || dossierBlocks.length === 0) return;

    const hHeader1 = measureHeader1Ref.current?.getBoundingClientRect().height || 175;
    const hHeaderCont = measureHeaderContRef.current?.getBoundingClientRect().height || 44;
    const hFooter = measureFooterRef.current?.getBoundingClientRect().height || 34;

    const page1Budget = Math.max(260, SHEET_HEIGHT_PX - SHEET_PAD_Y * 2 - hHeader1 - hFooter - 24);
    const pageNBudget = Math.max(360, SHEET_HEIGHT_PX - SHEET_PAD_Y * 2 - hHeaderCont - hFooter - 24);

    const pages: number[][] = [];
    let currentPage: number[] = [];
    let usedHeight = 0;

    for (let i = 0; i < dossierBlocks.length; i++) {
      const h = measureBlockRefs.current[i]?.getBoundingClientRect().height || 120;
      const budget = pages.length === 0 ? page1Budget : pageNBudget;
      const nextHeight = currentPage.length === 0 ? h : usedHeight + BLOCK_GAP + h;

      if (currentPage.length > 0 && nextHeight > budget) {
        pages.push(currentPage);
        currentPage = [i];
        usedHeight = h;
      } else {
        currentPage.push(i);
        usedHeight = nextHeight;
      }
    }

    if (currentPage.length > 0) {
      pages.push(currentPage);
    }

    setDossierPages(pages.length > 0 ? pages : [[0]]);
  }, [mounted, mode, dossierBlocks]);

  // Paginação determinística para o modo Planilha Consolidada
  const spreadsheetPages = useMemo(() => {
    if (mode !== "spreadsheet") return [];
    if (savedItems.length === 0) return [[]];
    const pages: any[][] = [];
    pages.push(savedItems.slice(0, 10));
    let offset = 10;
    while (offset < savedItems.length) {
      pages.push(savedItems.slice(offset, offset + 14));
      offset += 14;
    }
    return pages;
  }, [mode, savedItems]);

  const totalPages = mode === "dossier" ? dossierPages.length : Math.max(1, spreadsheetPages.length);

  // Escala responsiva no mobile/tablet para caber na largura sem quebrar o layout 210mm A4
  const isCompactViewport = viewportWidth < 840;
  const fitScale = Math.min(1, Math.max(0.32, (viewportWidth - 24) / SHEET_WIDTH_PX));
  const activeScale = isCompactViewport && fitToScreen ? fitScale : 1;

  const buildPdfDocument = async () => {
    const elements = sheetRefs.current.filter((el): el is HTMLDivElement => el !== null);
    if (elements.length === 0) return null;

    const html2canvas = (await import("html2canvas")).default;
    const { jsPDF } = await import("jspdf");

    const pdf = new jsPDF({ orientation: "portrait", unit: "mm", format: "a4" });
    const pdfWidth = pdf.internal.pageSize.getWidth();
    const pdfHeight = pdf.internal.pageSize.getHeight();

    for (let i = 0; i < elements.length; i++) {
      const el = elements[i];
      const canvas = await html2canvas(el, {
        scale: 2,
        useCORS: true,
        backgroundColor: "#ffffff",
        width: SHEET_WIDTH_PX,
        height: SHEET_HEIGHT_PX,
        windowWidth: 1200,
        onclone: (clonedDoc) => {
          clonedDoc.querySelectorAll(".a4-sheet-scale-inner").forEach((n) => {
            (n as HTMLElement).style.transform = "none";
          });
          clonedDoc.querySelectorAll(".a4-sheet-scale-shell").forEach((n) => {
            (n as HTMLElement).style.width = `${SHEET_WIDTH_PX}px`;
            (n as HTMLElement).style.height = `${SHEET_HEIGHT_PX}px`;
          });
          clonedDoc
            .querySelectorAll(".a4-sheet-page p, .a4-sheet-page span, .a4-sheet-page td, .a4-sheet-page th")
            .forEach((n) => {
              const nodeEl = n as HTMLElement;
              nodeEl.style.overflow = "visible";
              nodeEl.style.textOverflow = "clip";
            });
        },
      });

      const imgData = canvas.toDataURL("image/png");
      if (i > 0) pdf.addPage();
      pdf.addImage(imgData, "PNG", 0, 0, pdfWidth, pdfHeight);
    }

    const fileName =
      mode === "dossier"
        ? `Dossie_A4_${(dossier?.identificacao?.edital_number || "PNCP").replace(/[^\w-]/g, "_")}.pdf`
        : `Planilha_Oportunidades_A4_${new Date().toISOString().slice(0, 10)}.pdf`;

    return { pdf, fileName };
  };

  const handleDownloadPdf = async () => {
    try {
      setExportingPdf(true);
      const built = await buildPdfDocument();
      if (!built) return;
      built.pdf.save(built.fileName);
    } catch (err) {
      console.error("Erro ao gerar PDF A4:", err);
      window.print();
    } finally {
      setExportingPdf(false);
    }
  };

  const buildWhatsAppText = () => {
    if (mode === "dossier" && dossier) {
      const val = formatMoneyBR(id.estimated_value, id.orcamento_sigiloso);
      return (
        `*DOSSIÊ EXECUTIVO A4 — PROSPECT-ON*\n` +
        `🏛️ *Órgão:* ${id.orgao}\n` +
        `📍 *Local:* ${id.city}/${id.uf}\n` +
        `📄 *Edital:* ${id.edital_number} (${id.modality})\n` +
        `💰 *Valor Estimado:* ${val}\n` +
        `📅 *Sessão:* ${id.session_date}\n` +
        `🛡️ *Parecer Laura:* ${laya.status} (${laya.score}/100) • ${laya.selo_laya}\n\n` +
        `🔗 *Link Oficial:* ${fontes.portal_pncp_url || "N/D"}`
      );
    }
    const top = savedItems.slice(0, 8);
    const linhas = top
      .map((it, idx) => {
        const atlasMed = Number(it.dossier?.atlas_market?.statistics?.median || 0);
        const valLabel =
          Number(it.estimated_value || 0) <= 0 && atlasMed > 0
            ? `Sigiloso (Ref. Atlas: ${formatMoneyBR(atlasMed)})`
            : formatMoneyBR(it.estimated_value, it.orcamento_sigiloso, "Não informado");
        return `${idx + 1}. *${it.orgao}* (${it.city}/${it.uf}) — ${it.edital_number}\n   Valor: ${valLabel}\n   Link: ${it.pncp_url}`;
      })
      .join("\n\n");
    return `*PLANILHA DE OPORTUNIDADES SALVAS — PROSPECT-ON*\nTotal: ${savedItems.length} oportunidade(s)\n\n${linhas}`;
  };

  const handleShareWhatsApp = () => {
    setShareMenuOpen(false);
    const text = buildWhatsAppText();
    const isMobile =
      typeof navigator !== "undefined" &&
      /Android|iPhone|iPad|iPod/i.test(navigator.userAgent);
    const waUrl = isMobile
      ? `https://wa.me/?text=${encodeURIComponent(text)}`
      : `https://web.whatsapp.com/send?text=${encodeURIComponent(text)}`;
    window.open(waUrl, isMobile ? "_blank" : "prospect_whatsapp_web", "noopener,noreferrer");
  };

  const handleSharePdfMobile = async () => {
    try {
      setSharingPdf(true);
      const built = await buildPdfDocument();
      if (!built) return;
      const blob = built.pdf.output("blob");
      const file = new File([blob], built.fileName, { type: "application/pdf" });
      if (
        typeof navigator !== "undefined" &&
        typeof navigator.share === "function" &&
        (!navigator.canShare || navigator.canShare({ files: [file] }))
      ) {
        await navigator.share({
          files: [file],
          title:
            mode === "dossier"
              ? `Dossiê A4 — ${id.orgao || "Oportunidade"}`
              : "Planilha de Oportunidades A4",
          text: buildWhatsAppText(),
        });
        setShareMenuOpen(false);
        return;
      }
      // Fallback para WhatsApp caso o navegador mobile não suporte share de arquivos
      handleShareWhatsApp();
    } catch (err: any) {
      if (err?.name !== "AbortError") {
        console.error("Erro ao compartilhar PDF A4:", err);
        handleShareWhatsApp();
      }
    } finally {
      setSharingPdf(false);
    }
  };

  const renderSpreadsheetTable = (rows: any[], startIndex: number) => (
    <div className="border border-[#E4DFD5] rounded-lg overflow-hidden">
      <table className="w-full border-collapse text-[10.5px]">
        <thead>
          <tr className="bg-[#181715] text-white text-left text-[9.5px] uppercase tracking-wider">
            <th className="py-2 px-2 border-r border-white/15 w-7 text-center">#</th>
            <th className="py-2 px-2 border-r border-white/15 w-[170px]">Órgão / Município</th>
            <th className="py-2 px-2 border-r border-white/15 w-[105px]">Edital / Modal.</th>
            <th className="py-2 px-2 border-r border-white/15">Objeto</th>
            <th className="py-2 px-2 border-r border-white/15 text-right w-[90px]">Valor Est.</th>
            <th className="py-2 px-2 border-r border-white/15 w-[92px]">Sessão</th>
            <th className="py-2 px-2 w-[56px] text-center">PNCP</th>
          </tr>
        </thead>
        <tbody>
          {rows.map((it, idx) => (
            <tr key={it.id || startIndex + idx} className={idx % 2 === 0 ? "bg-white" : "bg-[#FAF9F6]"}>
              <td className="py-2 px-2 border-t border-r border-[#E4DFD5] font-bold text-center tabular-nums">
                {startIndex + idx + 1}
              </td>
              <td className="py-2 px-2 border-t border-r border-[#E4DFD5] align-top">
                <div className="font-bold text-[#181715] leading-snug break-words">{it.orgao}</div>
                <div className="text-[9.5px] text-[#7C7970] leading-snug">
                  {it.city}/{it.uf}
                </div>
              </td>
              <td className="py-2 px-2 border-t border-r border-[#E4DFD5] align-top">
                <div className="font-bold text-[#181715] leading-snug">{it.edital_number}</div>
                <div className="text-[9.5px] text-[#7C7970] leading-snug break-words">{it.modality}</div>
              </td>
              <td className="py-2 px-2 border-t border-r border-[#E4DFD5] align-top">
                <p className="text-[#52504A] leading-snug break-words">
                  {String(it.objeto || "").length > 150
                    ? `${String(it.objeto).slice(0, 147)}...`
                    : it.objeto}
                </p>
              </td>
              <td className="py-2 px-2 border-t border-r border-[#E4DFD5] text-right font-bold tabular-nums whitespace-nowrap text-[#15803D]">
                {Number(it.estimated_value || 0) <= 0 && Number(it.dossier?.atlas_market?.statistics?.median || 0) > 0 ? (
                  <>
                    <span className="text-[#3730A3] block">
                      {formatMoneyBR(it.dossier.atlas_market.statistics.median)}
                    </span>
                    <span className="text-[8px] font-semibold text-[#64748B] block">
                      Ref. Atlas (Sigiloso)
                    </span>
                  </>
                ) : (
                  formatMoneyBR(it.estimated_value, it.orcamento_sigiloso, "A apurar")
                )}
              </td>
              <td className="py-2 px-2 border-t border-r border-[#E4DFD5] whitespace-nowrap font-mono tabular-nums text-[9.5px]">
                {it.session_date && !String(it.session_date).includes("NÃO INFORMADO")
                  ? it.session_date
                  : "N/D"}
              </td>
              <td className="py-2 px-2 border-t border-[#E4DFD5] text-center">
                <a
                  href={it.pncp_url}
                  target="_blank"
                  rel="noopener noreferrer"
                  className="text-[#E04400] underline font-bold text-[10px]"
                >
                  Abrir
                </a>
              </td>
            </tr>
          ))}
          {rows.length === 0 && (
            <tr>
              <td colSpan={7} className="p-6 text-center text-[#7C7970]">
                Nenhuma oportunidade salva na sua planilha ainda.
              </td>
            </tr>
          )}
        </tbody>
      </table>
    </div>
  );

  if (!mounted) return null;

  sheetRefs.current = [];

  const modalContent = (
    <div
      id="a4-modal-root"
      role="dialog"
      aria-modal="true"
      aria-label="Visualizador de Documento A4"
      className="fixed inset-0 z-[100] bg-[#0E0F12]/90 backdrop-blur-md overflow-y-auto overflow-x-hidden"
    >
      {/* Sandbox invisível para medir altura exata dos blocos em 794px (A4 real) */}
      {mode === "dossier" && (
        <div
          aria-hidden="true"
          className="a4-measure-sandbox fixed -left-[99999px] top-0 pointer-events-none opacity-0"
          style={{ width: SHEET_WIDTH_PX, padding: `${SHEET_PAD_Y}px ${SHEET_PAD_X}px` }}
        >
          <div ref={measureHeader1Ref}>{renderPage1Header()}</div>
          <div ref={measureHeaderContRef}>{renderContinuationHeader()}</div>
          <div ref={measureFooterRef}>{renderFooter(1, 1)}</div>
          <div className="space-y-3.5">
            {dossierBlocks.map((b, idx) => (
              <div
                key={b.id}
                ref={(el) => {
                  measureBlockRefs.current[idx] = el;
                }}
              >
                {b.node}
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Barra de ações fixa e responsiva (desktop + mobile) */}
      <div className="a4-print-toolbar sticky top-0 z-30 w-full bg-[#15171C]/95 border-b border-white/10 backdrop-blur-md px-3 sm:px-6 py-2.5 print:hidden">
        <div className="mx-auto flex flex-wrap items-center justify-between gap-2 max-w-[920px]">
          <div className="flex items-center gap-2 min-w-0">
            <FileText className="text-[#FF5A1F] shrink-0" size={18} />
            <span className="text-xs sm:text-sm font-bold tracking-tight text-white truncate">
              {mode === "dossier"
                ? "Folha A4 — Dossiê da Oportunidade"
                : "Folha A4 — Planilha de Oportunidades"}
            </span>
            <span className="px-2 py-0.5 rounded-full bg-white/10 text-[11px] font-semibold text-zinc-200 tabular-nums shrink-0">
              {totalPages} {totalPages === 1 ? "folha A4" : "folhas A4"}
            </span>
          </div>

          <div className="flex flex-wrap items-center gap-1.5 sm:gap-2 relative">
            {isCompactViewport ? (
              <div className="relative">
                <button
                  type="button"
                  onClick={() => setShareMenuOpen((v) => !v)}
                  className="px-3 py-1.5 rounded-lg bg-emerald-600 hover:bg-emerald-700 text-white font-bold text-xs flex items-center gap-1.5 transition-colors cursor-pointer shadow-sm"
                >
                  <Share2 size={14} />
                  <span>Compartilhar</span>
                  <ChevronDown size={13} className={`transition-transform ${shareMenuOpen ? "rotate-180" : ""}`} />
                </button>

                {shareMenuOpen && (
                  <>
                    <div
                      className="fixed inset-0 z-40"
                      onClick={() => setShareMenuOpen(false)}
                    />
                    <div className="absolute right-0 mt-2 w-64 rounded-xl bg-[#1B1E26] border border-white/15 shadow-2xl p-1.5 z-50 flex flex-col gap-1">
                      <button
                        type="button"
                        onClick={handleShareWhatsApp}
                        className="w-full px-3 py-2.5 rounded-lg bg-emerald-600/15 hover:bg-emerald-600/25 text-emerald-300 font-semibold text-xs flex items-center gap-2.5 text-left transition-colors cursor-pointer"
                      >
                        <MessageCircle size={15} className="text-emerald-400 shrink-0" />
                        <div>
                          <div className="font-bold text-white">Enviar no WhatsApp</div>
                          <div className="text-[10px] text-zinc-400">Resumo completo + link oficial</div>
                        </div>
                      </button>

                      <button
                        type="button"
                        onClick={handleSharePdfMobile}
                        disabled={sharingPdf}
                        className="w-full px-3 py-2.5 rounded-lg hover:bg-white/10 text-zinc-100 font-semibold text-xs flex items-center gap-2.5 text-left transition-colors cursor-pointer disabled:opacity-60"
                      >
                        <FileText size={15} className="text-[#FF5A1F] shrink-0" />
                        <div>
                          <div className="font-bold text-white">
                            {sharingPdf ? "Preparando PDF..." : "Enviar PDF A4 no WhatsApp"}
                          </div>
                          <div className="text-[10px] text-zinc-400">Compartilhar documento A4</div>
                        </div>
                      </button>
                    </div>
                  </>
                )}
              </div>
            ) : (
              <>
                {mode === "dossier" && onRegenerate && (
                  <button
                    type="button"
                    onClick={onRegenerate}
                    className="px-2.5 py-1.5 sm:py-2 rounded-lg bg-white/10 hover:bg-white/15 border border-white/15 text-white font-semibold text-xs flex items-center gap-1.5 transition-colors cursor-pointer"
                    title="Reprocessar Dossiê A4 com Edital, TR e Pesquisa de Mercado Atlas"
                  >
                    <RefreshCw size={13} />
                    <span>Atualizar</span>
                  </button>
                )}

                <button
                  type="button"
                  onClick={handleDownloadPdf}
                  disabled={exportingPdf}
                  className="px-3 py-1.5 sm:py-2 rounded-lg bg-[#E04400] hover:bg-[#C23A00] text-white font-bold text-xs flex items-center gap-1.5 transition-colors cursor-pointer disabled:opacity-60"
                >
                  <FileDown size={14} />
                  <span>{exportingPdf ? "Gerando PDF..." : "Baixar PDF A4"}</span>
                </button>

                <button
                  type="button"
                  onClick={() => window.print()}
                  className="px-3 py-1.5 sm:py-2 rounded-lg bg-white hover:bg-zinc-100 text-[#181715] font-bold text-xs flex items-center gap-1.5 transition-colors cursor-pointer"
                >
                  <Printer size={14} />
                  <span>Imprimir</span>
                </button>

                <button
                  type="button"
                  onClick={handleShareWhatsApp}
                  className="px-3 py-1.5 sm:py-2 rounded-lg bg-emerald-600 hover:bg-emerald-700 text-white font-bold text-xs flex items-center gap-1.5 transition-colors cursor-pointer"
                >
                  <Share2 size={14} />
                  <span>WhatsApp</span>
                </button>
              </>
            )}

            <button
              type="button"
              onClick={onClose}
              className="p-1.5 sm:p-2 rounded-lg bg-white/10 hover:bg-red-500/20 text-zinc-200 hover:text-red-300 transition-colors cursor-pointer"
              title="Fechar (Esc)"
              aria-label="Fechar visualizador A4"
            >
              <X size={17} />
            </button>
          </div>
        </div>
      </div>

      {/* Área das Folhas A4 paginadas */}
      <div
        className={`a4-sheets-stack py-4 sm:py-7 px-3 sm:px-6 flex flex-col items-center gap-5 ${
          activeScale === 1 && isCompactViewport ? "overflow-x-auto items-start" : ""
        }`}
      >
        {Array.from({ length: totalPages }).map((_, pageIdx) => {
          const isFirst = pageIdx === 0;
          const isLast = pageIdx === totalPages - 1;
          const blockIdxs = mode === "dossier" ? dossierPages[pageIdx] || [] : [];
          const spRows = mode === "spreadsheet" ? spreadsheetPages[pageIdx] || [] : [];
          const spOffset = pageIdx === 0 ? 0 : 10 + (pageIdx - 1) * 14;

          return (
            <div key={pageIdx} className="flex flex-col items-center shrink-0">
              {totalPages > 1 && (
                <div className="a4-page-badge mb-1.5 text-[11px] font-semibold text-zinc-400 tabular-nums print:hidden">
                  Folha {pageIdx + 1} de {totalPages}
                </div>
              )}

              <div
                className="a4-sheet-scale-shell shrink-0"
                style={{
                  width: Math.round(SHEET_WIDTH_PX * activeScale),
                  height: Math.round(SHEET_HEIGHT_PX * activeScale),
                }}
              >
                <div
                  className="a4-sheet-scale-inner"
                  style={{
                    width: SHEET_WIDTH_PX,
                    transform: activeScale < 1 ? `scale(${activeScale})` : undefined,
                    transformOrigin: "top left",
                  }}
                >
                  <div
                    ref={(el) => {
                      sheetRefs.current[pageIdx] = el;
                    }}
                    className={`a4-sheet ${isLast ? "a4-sheet-last" : ""} bg-white text-[#181715] rounded-lg shadow-2xl flex flex-col justify-between font-sans shrink-0 overflow-hidden`}
                    style={{
                      width: SHEET_WIDTH_PX,
                      height: SHEET_HEIGHT_PX,
                      minHeight: SHEET_HEIGHT_PX,
                      padding: `${SHEET_PAD_Y}px ${SHEET_PAD_X}px`,
                      boxSizing: "border-box",
                    }}
                  >
                    <div className="flex-1 min-h-0 overflow-hidden">
                      {isFirst ? renderPage1Header() : renderContinuationHeader()}

                      {mode === "dossier" && dossier ? (
                        <div className="space-y-3.5">
                          {blockIdxs.map((bi) => {
                            const blk = dossierBlocks[bi];
                            return blk ? <div key={blk.id}>{blk.node}</div> : null;
                          })}
                        </div>
                      ) : (
                        renderSpreadsheetTable(spRows, spOffset)
                      )}
                    </div>

                    {renderFooter(pageIdx + 1, totalPages)}
                  </div>
                </div>
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );

  return createPortal(modalContent, document.body);
}
