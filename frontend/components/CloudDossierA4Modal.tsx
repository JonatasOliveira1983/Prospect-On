"use client";

import React, { useRef, useState } from "react";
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
} from "lucide-react";

interface CloudDossierA4ModalProps {
  mode: "dossier" | "spreadsheet";
  dossier?: any;
  savedItems?: any[];
  userName?: string;
  onClose: () => void;
}

export default function CloudDossierA4Modal({
  mode,
  dossier,
  savedItems = [],
  userName = "",
  onClose,
}: CloudDossierA4ModalProps) {
  const sheetRef = useRef<HTMLDivElement>(null);
  const [exportingPdf, setExportingPdf] = useState(false);

  const handleDownloadPdf = async () => {
    if (!sheetRef.current) return;
    try {
      setExportingPdf(true);
      const html2canvas = (await import("html2canvas")).default;
      const { jsPDF } = await import("jspdf");

      const canvas = await html2canvas(sheetRef.current, {
        scale: 2,
        useCORS: true,
        backgroundColor: "#ffffff",
      });

      const imgData = canvas.toDataURL("image/png");
      const pdf = new jsPDF({ orientation: "portrait", unit: "mm", format: "a4" });
      const pdfWidth = pdf.internal.pageSize.getWidth();
      const pdfHeight = pdf.internal.pageSize.getHeight();
      const imgWidth = pdfWidth;
      const imgHeight = (canvas.height * imgWidth) / canvas.width;

      let heightLeft = imgHeight;
      let position = 0;

      pdf.addImage(imgData, "PNG", 0, position, imgWidth, imgHeight);
      heightLeft -= pdfHeight;

      while (heightLeft > 0) {
        position = heightLeft - imgHeight;
        pdf.addPage();
        pdf.addImage(imgData, "PNG", 0, position, imgWidth, imgHeight);
        heightLeft -= pdfHeight;
      }

      const fileName =
        mode === "dossier"
          ? `Dossie_A4_${(dossier?.identificacao?.edital_number || "PNCP").replace(/[^\w-]/g, "_")}.pdf`
          : `Planilha_Oportunidades_A4_${new Date().toISOString().slice(0, 10)}.pdf`;

      pdf.save(fileName);
    } catch (err) {
      console.error("Erro ao gerar PDF A4:", err);
      window.print();
    } finally {
      setExportingPdf(false);
    }
  };

  const handleShareWhatsApp = () => {
    let text = "";
    if (mode === "dossier" && dossier) {
      const id = dossier.identificacao || {};
      const laya = dossier.laya || {};
      const fontes = dossier.fontes_oficiais || {};
      const val = Number(id.estimated_value || 0).toLocaleString("pt-BR", {
        style: "currency",
        currency: "BRL",
      });
      text =
        `*DOSSIÊ EXECUTIVO A4 — PROSPECTONE*\n` +
        `🏛️ *Órgão:* ${id.orgao}\n` +
        `📍 *Local:* ${id.city}/${id.uf}\n` +
        `📄 *Edital:* ${id.edital_number} (${id.modality})\n` +
        `💰 *Valor Estimado:* ${id.estimated_value > 0 ? val : "Sigiloso / Não informado"}\n` +
        `📅 *Sessão:* ${id.session_date}\n` +
        `🛡️ *Parecer Laya:* ${laya.status} (${laya.score}/100) • ${laya.selo_laya}\n\n` +
        `🔗 *Link Oficial PNCP:* ${fontes.portal_pncp_url || "N/D"}`;
    } else {
      const top = savedItems.slice(0, 8);
      const linhas = top
        .map(
          (it, idx) =>
            `${idx + 1}. *${it.orgao}* (${it.city}/${it.uf}) — ${it.edital_number}\n   Valor: ${
              Number(it.estimated_value || 0) > 0
                ? Number(it.estimated_value).toLocaleString("pt-BR", { style: "currency", currency: "BRL" })
                : "Não informado"
            }\n   Link: ${it.pncp_url}`
        )
        .join("\n\n");
      text = `*PLANILHA DE OPORTUNIDADES SALVAS — PROSPECTONE*\nTotal: ${savedItems.length} oportunidade(s)\n\n${linhas}`;
    }
    window.open(`https://wa.me/?text=${encodeURIComponent(text)}`, "_blank", "noopener,noreferrer");
  };

  const id = dossier?.identificacao || {};
  const laya = dossier?.laya || {};
  const hermes = dossier?.hermes || {};
  const fontes = dossier?.fontes_oficiais || {};
  const anexos: any[] = fontes.anexos || [];

  return (
    <div className="fixed inset-0 z-[100] bg-slate-950/85 backdrop-blur-md flex flex-col items-center overflow-y-auto p-3 sm:p-6">
      {/* Barra de ações (não aparece na impressão) */}
      <div className="w-full max-w-[210mm] flex flex-wrap items-center justify-between gap-2 bg-slate-900 border border-white/10 rounded-2xl px-4 py-3 mb-4 print:hidden shadow-2xl">
        <div className="flex items-center gap-2 text-white">
          <FileText className="text-yellow-400" size={18} />
          <span className="text-sm font-black tracking-tight">
            {mode === "dossier" ? "Folha A4 — Dossiê da Oportunidade" : "Folha A4 — Planilha de Oportunidades"}
          </span>
        </div>

        <div className="flex flex-wrap items-center gap-2">
          <button
            onClick={handleDownloadPdf}
            disabled={exportingPdf}
            className="px-3.5 py-2 rounded-xl bg-yellow-400 hover:bg-yellow-300 text-slate-950 font-black text-xs flex items-center gap-1.5 transition-all cursor-pointer"
          >
            <FileDown size={15} />
            <span>{exportingPdf ? "Gerando PDF..." : "Baixar PDF A4"}</span>
          </button>

          <button
            onClick={() => window.print()}
            className="px-3.5 py-2 rounded-xl bg-white/10 hover:bg-white/20 text-white font-bold text-xs flex items-center gap-1.5 transition-all cursor-pointer"
          >
            <Printer size={15} />
            <span>Imprimir</span>
          </button>

          <button
            onClick={handleShareWhatsApp}
            className="px-3.5 py-2 rounded-xl bg-emerald-500 hover:bg-emerald-400 text-slate-950 font-black text-xs flex items-center gap-1.5 transition-all cursor-pointer"
          >
            <Share2 size={15} />
            <span>WhatsApp</span>
          </button>

          <button
            onClick={onClose}
            className="p-2 rounded-xl bg-red-500/15 hover:bg-red-500/25 text-red-400 transition-all cursor-pointer"
            title="Fechar"
          >
            <X size={18} />
          </button>
        </div>
      </div>

      {/* FOLHA A4 BRANCA ESTRUTURADA */}
      <div
        ref={sheetRef}
        className="w-full max-w-[210mm] min-h-[297mm] bg-white text-slate-900 rounded-xl shadow-2xl p-6 sm:p-10 print:shadow-none print:rounded-none print:p-6 font-sans"
      >
        {/* Cabeçalho A4 */}
        <div className="border-b-2 border-slate-900 pb-4 mb-6 flex flex-col sm:flex-row sm:items-center sm:justify-between gap-3">
          <div>
            <p className="text-[10px] font-black uppercase tracking-[0.25em] text-amber-600">
              PROSPECTONE CLOUD • INTELIGÊNCIA EM LICITAÇÕES
            </p>
            <h1 className="text-xl font-black text-slate-950 mt-1">
              {mode === "dossier"
                ? `DOSSIÊ EXECUTIVO DE OPORTUNIDADE`
                : `PLANILHA CONSOLIDADA DE OPORTUNIDADES`}
            </h1>
            <p className="text-xs text-slate-600 mt-0.5">
              {mode === "dossier"
                ? `Gerado em ${dossier?.gerado_em || new Date().toLocaleDateString("pt-BR")} • Empresa: ${
                    dossier?.empresa_usuaria?.company_name || userName || "Usuário"
                  }`
                : `Usuário: ${userName || "Conta ProspectOne"} • Total de oportunidades: ${savedItems.length}`}
            </p>
          </div>
          {mode === "dossier" && laya?.selo_laya && (
            <div className="bg-slate-100 border border-slate-300 rounded-lg px-3 py-2 text-right">
              <p className="text-[9px] font-bold uppercase text-slate-500">Selo de Auditoria Laya</p>
              <p className="text-xs font-mono font-black text-slate-900">{laya.selo_laya}</p>
            </div>
          )}
        </div>

        {mode === "dossier" && dossier ? (
          <div className="space-y-5 text-xs leading-relaxed">
            {/* 1. Identificação Oficial */}
            <section className="border border-slate-200 rounded-lg p-4 bg-slate-50/60">
              <h2 className="text-xs font-black uppercase tracking-wider text-slate-900 mb-3 flex items-center gap-1.5">
                <span className="w-5 h-5 rounded bg-slate-900 text-white inline-flex items-center justify-center text-[10px]">1</span>
                Identificação Oficial do Certame (PNCP)
              </h2>
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-2.5">
                <div><span className="font-bold text-slate-500">Órgão:</span> <span className="font-bold text-slate-900">{id.orgao}</span></div>
                <div><span className="font-bold text-slate-500">CNPJ Órgão:</span> {id.cnpj_orgao}</div>
                <div><span className="font-bold text-slate-500">Localidade:</span> {id.city}/{id.uf}</div>
                <div><span className="font-bold text-slate-500">Edital / Processo:</span> {id.edital_number} ({id.process_number})</div>
                <div><span className="font-bold text-slate-500">Modalidade:</span> {id.modality}</div>
                <div>
                  <span className="font-bold text-slate-500">Valor Estimado:</span>{" "}
                  <span className="font-black text-emerald-700">
                    {Number(id.estimated_value || 0) > 0
                      ? Number(id.estimated_value).toLocaleString("pt-BR", { style: "currency", currency: "BRL" })
                      : "Sigiloso / Não informado"}
                  </span>
                </div>
                <div><span className="font-bold text-slate-500">Publicação:</span> {id.publish_date}</div>
                <div><span className="font-bold text-slate-500">Sessão / Abertura:</span> <span className="font-bold text-red-700">{id.session_date}</span></div>
              </div>
            </section>

            {/* 2. Parecer Laya */}
            <section className="border border-slate-200 rounded-lg p-4">
              <div className="flex items-center justify-between gap-2 mb-2">
                <h2 className="text-xs font-black uppercase tracking-wider text-slate-900 flex items-center gap-1.5">
                  <span className="w-5 h-5 rounded bg-slate-900 text-white inline-flex items-center justify-center text-[10px]">2</span>
                  Parecer de Aderência — Auditora Laya ({laya.nicho_avaliado})
                </h2>
                <span
                  className={`px-2.5 py-0.5 rounded-full font-black text-[11px] ${
                    laya.status === "APTO"
                      ? "bg-emerald-100 text-emerald-800 border border-emerald-300"
                      : laya.status === "ATENCAO"
                      ? "bg-amber-100 text-amber-800 border border-amber-300"
                      : "bg-red-100 text-red-800 border border-red-300"
                  }`}
                >
                  {laya.status} • Score {laya.score}/100
                </span>
              </div>
              <ul className="space-y-1 text-slate-700">
                {(laya.motivos || []).map((m: string, i: number) => (
                  <li key={i} className="flex items-start gap-1.5">
                    <CheckCircle2 size={14} className="text-emerald-600 shrink-0 mt-0.5" />
                    <span>{m}</span>
                  </li>
                ))}
                {(laya.alertas || []).map((a: string, i: number) => (
                  <li key={`a-${i}`} className="flex items-start gap-1.5 text-amber-800">
                    <AlertTriangle size={14} className="text-amber-600 shrink-0 mt-0.5" />
                    <span>{a}</span>
                  </li>
                ))}
              </ul>
            </section>

            {/* 3. Resumo e Escopo Hermes */}
            <section className="border border-slate-200 rounded-lg p-4">
              <h2 className="text-xs font-black uppercase tracking-wider text-slate-900 mb-2 flex items-center gap-1.5">
                <span className="w-5 h-5 rounded bg-slate-900 text-white inline-flex items-center justify-center text-[10px]">3</span>
                Resumo Executivo & Escopo ({hermes.motor || "Hermes"})
              </h2>
              <p className="text-slate-800 mb-3">{hermes.resumo_executivo}</p>
              {Array.isArray(hermes.escopo_servicos) && hermes.escopo_servicos.length > 0 && (
                <div>
                  <p className="font-bold text-slate-700 mb-1">Itens / Escopo Principal:</p>
                  <ul className="list-disc pl-5 space-y-1 text-slate-700">
                    {hermes.escopo_servicos.map((s: string, i: number) => (
                      <li key={i}>{s}</li>
                    ))}
                  </ul>
                </div>
              )}
            </section>

            {/* 4. Requisitos e Trechos Citados */}
            <section className="border border-slate-200 rounded-lg p-4">
              <h2 className="text-xs font-black uppercase tracking-wider text-slate-900 mb-2 flex items-center gap-1.5">
                <span className="w-5 h-5 rounded bg-slate-900 text-white inline-flex items-center justify-center text-[10px]">4</span>
                Requisitos de Habilitação & Estratégia de Lances
              </h2>
              <ul className="list-disc pl-5 space-y-1 text-slate-700 mb-3">
                {(hermes.requisitos_habilitacao || []).map((r: string, i: number) => (
                  <li key={i}>{r}</li>
                ))}
              </ul>
              <div className="bg-amber-50 border border-amber-200 rounded-lg p-3 text-slate-800">
                <p className="font-black text-amber-900 mb-1 flex items-center gap-1">
                  <Sparkles size={13} /> Estratégia de Lances (Hermes):
                </p>
                <p>{hermes.estrategia_lances}</p>
              </div>
            </section>

            {/* 5. Fontes Oficiais e Links de Origem (Prova de Origem) */}
            <section className="border-2 border-slate-900 rounded-lg p-4 bg-slate-50">
              <h2 className="text-xs font-black uppercase tracking-wider text-slate-900 mb-2 flex items-center gap-1.5">
                <Link2 size={15} /> Fontes Oficiais de Origem (Links para Download do Edital e Anexos)
              </h2>
              <p className="text-[11px] text-slate-600 mb-2">
                Todas as informações acima foram extraídas diretamente dos documentos públicos abaixo:
                {fontes.paginas_lidas > 0 && (
                  <span className="font-bold text-slate-900"> ({fontes.paginas_lidas} de {fontes.total_paginas_pdf} páginas lidas em memória)</span>
                )}
              </p>
              <div className="space-y-1.5">
                {fontes.portal_pncp_url && (
                  <div className="flex items-center justify-between gap-2 bg-white border border-slate-200 rounded px-3 py-1.5">
                    <span className="font-bold text-slate-800">Portal Oficial PNCP (Página do Edital)</span>
                    <a
                      href={fontes.portal_pncp_url}
                      target="_blank"
                      rel="noopener noreferrer"
                      className="text-blue-700 underline font-bold inline-flex items-center gap-1 shrink-0"
                    >
                      Abrir no PNCP <ExternalLink size={12} />
                    </a>
                  </div>
                )}
                {anexos.map((ax, i) => (
                  <div key={i} className="flex items-center justify-between gap-2 bg-white border border-slate-200 rounded px-3 py-1.5">
                    <div className="min-w-0">
                      <span className="font-bold text-slate-900 block truncate">{ax.titulo}</span>
                      <span className="text-[10px] text-slate-500">{ax.tipo} • {ax.data_publicacao}</span>
                    </div>
                    <a
                      href={ax.url}
                      target="_blank"
                      rel="noopener noreferrer"
                      className="text-blue-700 underline font-bold inline-flex items-center gap-1 shrink-0"
                    >
                      Baixar Anexo <ExternalLink size={12} />
                    </a>
                  </div>
                ))}
                {anexos.length === 0 && (
                  <p className="text-[11px] text-slate-500 italic">
                    Nenhum anexo PDF listado separadamente na API; consulte o link oficial do PNCP acima.
                  </p>
                )}
              </div>
            </section>
          </div>
        ) : (
          /* MODO PLANILHA CONSOLIDADA A4 */
          <div className="space-y-4 text-xs">
            <div className="overflow-x-auto">
              <table className="w-full border-collapse border border-slate-300">
                <thead>
                  <tr className="bg-slate-900 text-white text-left text-[10px] uppercase">
                    <th className="p-2 border border-slate-300">#</th>
                    <th className="p-2 border border-slate-300">Órgão / Município</th>
                    <th className="p-2 border border-slate-300">Edital / Modalidade</th>
                    <th className="p-2 border border-slate-300">Objeto</th>
                    <th className="p-2 border border-slate-300 text-right">Valor Est.</th>
                    <th className="p-2 border border-slate-300">Sessão</th>
                    <th className="p-2 border border-slate-300">Laya</th>
                    <th className="p-2 border border-slate-300">Link Oficial</th>
                  </tr>
                </thead>
                <tbody>
                  {savedItems.map((it, idx) => (
                    <tr key={it.id || idx} className={idx % 2 === 0 ? "bg-white" : "bg-slate-50"}>
                      <td className="p-2 border border-slate-300 font-bold">{idx + 1}</td>
                      <td className="p-2 border border-slate-300">
                        <div className="font-bold text-slate-900">{it.orgao}</div>
                        <div className="text-[10px] text-slate-500">{it.city}/{it.uf}</div>
                      </td>
                      <td className="p-2 border border-slate-300">
                        <div className="font-bold">{it.edital_number}</div>
                        <div className="text-[10px] text-slate-500">{it.modality}</div>
                      </td>
                      <td className="p-2 border border-slate-300 max-w-[220px]">
                        <p className="line-clamp-3 text-[11px] text-slate-700">{it.objeto}</p>
                      </td>
                      <td className="p-2 border border-slate-300 text-right font-bold whitespace-nowrap">
                        {Number(it.estimated_value || 0) > 0
                          ? Number(it.estimated_value).toLocaleString("pt-BR", { style: "currency", currency: "BRL" })
                          : "Sigiloso"}
                      </td>
                      <td className="p-2 border border-slate-300 whitespace-nowrap text-[11px]">{it.session_date}</td>
                      <td className="p-2 border border-slate-300 font-bold text-[10px]">
                        {it.laya_status ? `${it.laya_status} (${it.laya_score})` : "SALVA"}
                      </td>
                      <td className="p-2 border border-slate-300">
                        <a
                          href={it.pncp_url}
                          target="_blank"
                          rel="noopener noreferrer"
                          className="text-blue-700 underline font-bold text-[10px]"
                        >
                          PNCP
                        </a>
                      </td>
                    </tr>
                  ))}
                  {savedItems.length === 0 && (
                    <tr>
                      <td colSpan={8} className="p-6 text-center text-slate-500">
                        Nenhuma oportunidade salva na sua planilha ainda.
                      </td>
                    </tr>
                  )}
                </tbody>
              </table>
            </div>
          </div>
        )}

        <div className="mt-8 pt-3 border-t border-slate-200 flex items-center justify-between text-[10px] text-slate-500">
          <span className="flex items-center gap-1">
            <ShieldCheck size={12} className="text-slate-700" />
            ProspectOne Cloud • Documento gerado exclusivamente com dados oficiais PNCP
          </span>
          <span>Página A4</span>
        </div>
      </div>
    </div>
  );
}
