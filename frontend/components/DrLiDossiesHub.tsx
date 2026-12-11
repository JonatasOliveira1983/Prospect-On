"use client";

import React, { useEffect, useMemo, useState } from "react";
import Link from "next/link";
import {
  ArrowRight,
  BookOpen,
  Calculator,
  Check,
  Copy,
  Eye,
  FileText,
  FolderKanban,
  MessageCircle,
  Printer,
  Search,
  Sparkles,
  X,
} from "lucide-react";
import { api } from "../lib/api";
import { DrLiQuotaStatus } from "./DrLiCalculadora2027";
import DrLiCredibilitySeals from "./DrLiCredibilitySeals";

type DocFilter = "ALL" | "CHECKUP_PRE_PREGAO" | "REEQUILIBRIO_ART124" | "PECA_JURIDICA";

interface DrLiDossiesHubProps {
  quota: DrLiQuotaStatus | null;
  onOpenCalculadora: () => void;
  onOpenCodigo: () => void;
}

export default function DrLiDossiesHub({
  quota,
  onOpenCalculadora,
  onOpenCodigo,
}: DrLiDossiesHubProps) {
  const [filter, setFilter] = useState<DocFilter>("ALL");
  const [search, setSearch] = useState("");
  const [previewDoc, setPreviewDoc] = useState<{ title: string; text: string; whatsapp?: string } | null>(null);
  const [copiedId, setCopiedId] = useState("");
  const [savedBiddings, setSavedBiddings] = useState<any[]>([]);

  useEffect(() => {
    api
      .biddingSaved()
      .then((r) => (r.ok ? r.json() : null))
      .then((d) => {
        const list = Array.isArray(d?.items) ? d.items : Array.isArray(d) ? d : [];
        setSavedBiddings(list);
      })
      .catch(() => {});
  }, []);

  const reports = useMemo(() => {
    const raw = quota?.recent_reports || [];
    return raw.filter((r) => {
      const mode = String(r.metadata?.report_mode || "CHECKUP_PRE_PREGAO").toUpperCase();
      if (filter !== "ALL" && mode !== filter) return false;
      if (search.trim()) {
        const q = search.trim().toLowerCase();
        return (
          (r.title || "").toLowerCase().includes(q) ||
          (r.summary || "").toLowerCase().includes(q)
        );
      }
      return true;
    });
  }, [quota, filter, search]);

  const handlePrintA4 = (title: string, reportText: string) => {
    if (!reportText) return;
    const w = window.open("", "_blank", "width=880,height=980");
    if (!w) return;
    const safeTitle = String(title || "Documento A4 · Dr. Li").replace(/</g, "&lt;");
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

  const handleCopy = async (id: string, text: string) => {
    try {
      await navigator.clipboard.writeText(text);
      setCopiedId(id);
      setTimeout(() => setCopiedId(""), 2500);
    } catch {}
  };

  const badgeForMode = (mode?: string) => {
    const m = String(mode || "").toUpperCase();
    if (m === "REEQUILIBRIO_ART124") {
      return { label: "Reequilíbrio Art. 124", cls: "bg-amber-500/15 text-amber-300 border-amber-500/30" };
    }
    if (m === "PECA_JURIDICA") {
      return { label: "Peça Jurídica A4", cls: "bg-sky-500/15 text-sky-300 border-sky-500/30" };
    }
    return { label: "Check-up 2027", cls: "bg-[#E04400]/15 text-amber-300 border-[#E04400]/35" };
  };

  return (
    <div className="space-y-5">
      {/* Caixa de Apresentação com Logomarca + Resumo */}
      <div className="rounded-2xl border border-hairline bg-elevated p-5 flex flex-col lg:flex-row lg:items-center justify-between gap-4">
        <div className="flex items-start gap-4">
          <img
            src="/dr-li/logo-dossies-a4.webp"
            alt="Logomarca Dossiês & Relatórios A4 · Dr. Li"
            className="w-16 h-16 rounded-2xl border border-amber-500/30 shadow-lg shadow-[#E04400]/15 shrink-0 object-cover"
          />
          <div className="space-y-1">
            <span className="inline-flex items-center gap-1 px-2.5 py-0.5 rounded-full bg-[#E04400]/15 border border-[#E04400]/35 text-[10px] font-bold uppercase tracking-wider text-amber-300">
              Central Executiva · PDF A4 &amp; WhatsApp
            </span>
            <h2 className="text-lg sm:text-xl font-bold text-ink tracking-tight">
              Dossiês &amp; Relatórios A4 · Dr. Li
            </h2>
            <p className="text-xs text-ink-secondary max-w-2xl leading-relaxed">
              Todos os documentos gerados no Escritório do Dr. Li — <strong>Check-ups da Calculadora 2027</strong>, <strong>Requerimentos de Reequilíbrio (Art. 124)</strong>, <strong>Peças Jurídicas</strong> e seus <strong>Editais do Kanban</strong> — organizados num só arquivo para baixar em PDF A4 ou enviar pelo WhatsApp.
            </p>
          </div>
        </div>

        <div className="flex flex-wrap items-center gap-2 shrink-0">
          <button
            type="button"
            onClick={onOpenCalculadora}
            className="h-9 px-3.5 rounded-xl bg-brand hover:bg-brand-hover text-white text-xs font-semibold inline-flex items-center gap-1.5 cursor-pointer"
          >
            <Calculator size={13} />
            <span>Novo Check-up 2027</span>
          </button>
          <button
            type="button"
            onClick={onOpenCodigo}
            className="h-9 px-3.5 rounded-xl border border-hairline-strong bg-surface hover:bg-hover text-ink text-xs font-semibold inline-flex items-center gap-1.5 cursor-pointer"
          >
            <BookOpen size={13} />
            <span>Nova Peça Jurídica</span>
          </button>
        </div>
      </div>

      {/* Filtros + Busca + Lista de Documentos A4 do Dr. Li */}
      <div className="rounded-2xl border border-hairline bg-elevated p-5 space-y-4">
        <div className="flex flex-col md:flex-row md:items-center justify-between gap-3">
          <div className="flex items-center gap-1.5 flex-wrap text-xs">
            {[
              { id: "ALL", label: "Todos" },
              { id: "CHECKUP_PRE_PREGAO", label: "Check-ups 2027" },
              { id: "REEQUILIBRIO_ART124", label: "Reequilíbrios Art. 124" },
              { id: "PECA_JURIDICA", label: "Peças Jurídicas" },
            ].map((f) => (
              <button
                key={f.id}
                type="button"
                onClick={() => setFilter(f.id as DocFilter)}
                className={`h-8 px-3 rounded-lg border text-xs font-medium cursor-pointer transition-colors ${
                  filter === f.id
                    ? "border-brand bg-brand/15 text-brand-ink font-semibold"
                    : "border-hairline bg-surface text-ink-secondary hover:text-ink"
                }`}
              >
                {f.label}
              </button>
            ))}
          </div>

          <div className="relative w-full md:w-64">
            <Search size={14} className="absolute left-3 top-1/2 -translate-y-1/2 text-ink-muted" />
            <input
              type="text"
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              placeholder="Filtrar documentos..."
              className="w-full h-8 pl-8 pr-3 rounded-lg border border-hairline-strong bg-surface text-xs text-ink focus:outline-none focus:border-brand"
            />
          </div>
        </div>

        {!quota?.is_unlimited && (
          <div className="rounded-xl border border-amber-500/25 bg-amber-500/[0.05] px-4 py-2.5 flex flex-wrap items-center justify-between gap-2 text-xs">
            <span className="text-ink-secondary">
              Cota do Teste Grátis (15 dias):{" "}
              <strong className="text-ink">
                {quota?.report_remaining ?? 3} de {quota?.report_limit ?? 3}
              </strong>{" "}
              documentos A4 restantes.
            </span>
            <Link
              href="/planos"
              className="inline-flex items-center gap-1 text-amber-400 hover:underline font-semibold"
            >
              <Sparkles size={12} />
              <span>Liberar relatórios A4 ilimitados</span>
              <ArrowRight size={12} />
            </Link>
          </div>
        )}

        {reports.length === 0 ? (
          <div className="rounded-xl border border-dashed border-hairline-strong bg-surface p-8 text-center space-y-2">
            <FileText size={22} className="mx-auto text-ink-muted" />
            <p className="text-xs font-semibold text-ink">
              Nenhum documento A4 encontrado neste filtro.
            </p>
            <p className="text-xs text-ink-muted">
              Gere um <strong>Check-up na Calculadora 2027</strong> ou uma{" "}
              <strong>Peça no Código Licitatório</strong> — tudo fica salvo aqui automaticamente.
            </p>
          </div>
        ) : (
          <div className="space-y-2.5">
            {reports.map((rep) => {
              const b = badgeForMode(rep.metadata?.report_mode);
              const reportText = rep.metadata?.report_text || "";
              const waText = rep.metadata?.whatsapp_text || "";
              return (
                <div
                  key={rep.id}
                  className="rounded-xl border border-hairline bg-surface p-4 flex flex-col md:flex-row md:items-center justify-between gap-3"
                >
                  <div className="min-w-0 space-y-1">
                    <div className="flex flex-wrap items-center gap-2">
                      <span
                        className={`text-[10px] font-bold uppercase tracking-wider px-2 py-0.5 rounded-full border ${b.cls}`}
                      >
                        {b.label}
                      </span>
                      <span className="text-[10px] text-ink-muted">
                        {rep.created_at ? new Date(rep.created_at).toLocaleString("pt-BR") : ""}
                      </span>
                    </div>
                    <p className="text-xs sm:text-sm font-bold text-ink truncate">{rep.title}</p>
                    <p className="text-[11px] text-ink-secondary">{rep.summary}</p>
                  </div>

                  <div className="flex flex-wrap items-center gap-1.5 shrink-0">
                    {reportText && (
                      <button
                        type="button"
                        onClick={() =>
                          setPreviewDoc({ title: rep.title, text: reportText, whatsapp: waText })
                        }
                        className="h-8 px-2.5 rounded-lg border border-hairline bg-elevated hover:bg-hover text-[11px] text-ink-secondary inline-flex items-center gap-1 cursor-pointer"
                      >
                        <Eye size={12} />
                        <span>Visualizar</span>
                      </button>
                    )}
                    {reportText && (
                      <button
                        type="button"
                        onClick={() => handlePrintA4(rep.title, reportText)}
                        className="h-8 px-3 rounded-lg bg-[#E04400] hover:bg-[#c83b00] text-white text-[11px] font-semibold inline-flex items-center gap-1 cursor-pointer"
                      >
                        <Printer size={12} />
                        <span>PDF A4</span>
                      </button>
                    )}
                    {waText && (
                      <a
                        href={`https://wa.me/?text=${encodeURIComponent(waText)}`}
                        target="_blank"
                        rel="noopener noreferrer"
                        className="h-8 px-3 rounded-lg bg-emerald-600 hover:bg-emerald-500 text-white text-[11px] font-semibold inline-flex items-center gap-1"
                      >
                        <MessageCircle size={12} />
                        <span>WhatsApp</span>
                      </a>
                    )}
                    {reportText && (
                      <button
                        type="button"
                        onClick={() => handleCopy(rep.id, reportText)}
                        className="h-8 px-2.5 rounded-lg border border-hairline bg-elevated hover:bg-hover text-[11px] text-ink-secondary inline-flex items-center gap-1 cursor-pointer"
                        title="Copiar texto"
                      >
                        {copiedId === rep.id ? <Check size={12} className="text-emerald-400" /> : <Copy size={12} />}
                      </button>
                    )}
                  </div>
                </div>
              );
            })}
          </div>
        )}
      </div>

      {/* Seção de Editais do Kanban (Ponte direta para Dossiês de Editais) */}
      <div className="rounded-2xl border border-hairline bg-elevated p-5 space-y-3">
        <div className="flex flex-wrap items-center justify-between gap-2">
          <div className="flex items-center gap-2">
            <FolderKanban size={15} className="text-amber-400" />
            <h3 className="text-sm font-bold text-ink">
              Editais no Kanban ({savedBiddings.length})
            </h3>
          </div>
          <Link
            href="/captacao-oportunidades?tab=saved"
            className="text-xs font-semibold text-brand-ink hover:underline inline-flex items-center gap-1"
          >
            <span>Abrir Planilha &amp; Kanban completo</span>
            <ArrowRight size={12} />
          </Link>
        </div>

        {savedBiddings.length === 0 ? (
          <p className="text-xs text-ink-muted">
            Salve licitações na Captação Nacional para gerar Dossiês 50/50 e simulá-las na Calculadora 2027 com 1 clique.
          </p>
        ) : (
          <div className="grid grid-cols-1 md:grid-cols-2 gap-2.5">
            {savedBiddings.slice(0, 6).map((b: any) => {
              const id = String(b.pncp_id || b.id);
              return (
                <div
                  key={id}
                  className="rounded-xl border border-hairline bg-surface p-3.5 flex items-center justify-between gap-3"
                >
                  <div className="min-w-0">
                    <p className="text-xs font-semibold text-ink truncate">
                      {b.uf ? `[${b.uf}] ` : ""}{b.objeto || b.title || b.orgao || id}
                    </p>
                    <p className="text-[11px] text-ink-muted truncate">{b.orgao || "Órgão Público"}</p>
                  </div>
                  <Link
                    href="/captacao-oportunidades?tab=saved"
                    className="h-7 px-2.5 rounded-lg border border-hairline bg-elevated hover:border-brand/40 text-[11px] font-semibold text-brand-ink shrink-0 inline-flex items-center gap-1"
                  >
                    <span>Dossiê</span>
                    <ArrowRight size={11} />
                  </Link>
                </div>
              );
            })}
          </div>
        )}
      </div>

      {/* Modal de Prévia Rápida */}
      {previewDoc && (
        <div className="fixed inset-0 z-50 bg-black/70 backdrop-blur-sm flex items-center justify-center p-4">
          <div className="w-full max-w-3xl rounded-2xl border border-hairline bg-elevated shadow-2xl overflow-hidden flex flex-col max-h-[85vh]">
            <div className="px-5 py-4 border-b border-hairline flex items-center justify-between gap-3">
              <p className="text-sm font-bold text-ink truncate">{previewDoc.title}</p>
              <button
                type="button"
                onClick={() => setPreviewDoc(null)}
                className="w-8 h-8 rounded-lg hover:bg-hover flex items-center justify-center text-ink-muted cursor-pointer"
              >
                <X size={16} />
              </button>
            </div>
            <pre className="p-5 text-xs text-ink-secondary whitespace-pre-wrap font-sans leading-relaxed overflow-y-auto flex-1">
              {previewDoc.text}
            </pre>
            <div className="px-5 py-3.5 border-t border-hairline flex flex-wrap items-center justify-end gap-2 bg-surface">
              <button
                type="button"
                onClick={() => handlePrintA4(previewDoc.title, previewDoc.text)}
                className="h-9 px-4 rounded-xl bg-[#E04400] hover:bg-[#c83b00] text-white text-xs font-semibold inline-flex items-center gap-1.5 cursor-pointer"
              >
                <Printer size={13} />
                <span>Baixar PDF A4</span>
              </button>
              {previewDoc.whatsapp && (
                <a
                  href={`https://wa.me/?text=${encodeURIComponent(previewDoc.whatsapp)}`}
                  target="_blank"
                  rel="noopener noreferrer"
                  className="h-9 px-4 rounded-xl bg-emerald-600 hover:bg-emerald-500 text-white text-xs font-semibold inline-flex items-center gap-1.5"
                >
                  <MessageCircle size={13} />
                  <span>Enviar no WhatsApp</span>
                </a>
              )}
            </div>
          </div>
        </div>
      )}

      <DrLiCredibilitySeals />
    </div>
  );
}
