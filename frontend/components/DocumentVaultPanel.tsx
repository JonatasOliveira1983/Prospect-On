"use client";

import React, { useEffect, useState } from "react";
import Link from "next/link";
import {
  ShieldCheck,
  Plus,
  Trash2,
  AlertTriangle,
  CheckCircle2,
  Clock,
  Building2,
  Search,
  Upload,
  FileText,
  ExternalLink,
  Check,
  ArrowLeft,
  Image as ImageIcon,
  Pin,
  FolderOpen,
  ChevronDown,
  ChevronUp,
  FileCheck2,
  MessageCircle,
  Printer,
  Copy,
  X,
  Calculator,
} from "lucide-react";
import { api } from "../lib/api";
import CompanyReadinessA4Modal from "./CompanyReadinessA4Modal";

const DOC_TYPES = [
  { value: "CONTRATO_SOCIAL", label: "Contrato Social / Cartão CNPJ" },
  { value: "CND_FEDERAL", label: "CND Federal / PGFN" },
  { value: "FGTS", label: "CRF / FGTS" },
  { value: "CNDT", label: "CNDT (Trabalhista)" },
  { value: "CND_ESTADUAL", label: "CND Estadual" },
  { value: "CND_MUNICIPAL", label: "CND Municipal" },
  { value: "BALANCO", label: "Balanço Patrimonial" },
  { value: "ATESTADO_TECNICO", label: "Atestado de Capacidade Técnica / CAT" },
  { value: "DECL_INEXISTENCIA_FATO", label: "Declaração de Fato Impeditivo" },
  { value: "DECL_MENOR", label: "Declaração Art. 7º XXXIII (Menor)" },
  { value: "DECL_ME_EPP", label: "Declaração de Enquadramento ME/EPP" },
  { value: "DECL_VISTORIA", label: "Declaração de Vistoria" },
  { value: "DECL_PCD", label: "Declaração Reserva de Cargos (PCD)" },
];

function getInitials(name?: string) {
  const clean = (name || "EM").trim();
  const words = clean.split(/\s+/).filter(Boolean);
  if (words.length >= 2) return (words[0][0] + words[1][0]).toUpperCase();
  return clean.slice(0, 2).toUpperCase();
}

function formatCnpjDisplay(raw?: string) {
  const d = (raw || "").replace(/\D/g, "");
  if (d.length !== 14) return raw || "Não informado";
  return `${d.slice(0, 2)}.${d.slice(2, 5)}.${d.slice(5, 8)}/${d.slice(8, 12)}-${d.slice(12)}`;
}

async function processLogoUpload(file: File): Promise<string> {
  if (file.type === "image/svg+xml" || file.name.toLowerCase().endsWith(".svg")) {
    return new Promise((resolve, reject) => {
      const reader = new FileReader();
      reader.onload = () => resolve(String(reader.result || ""));
      reader.onerror = () => reject(new Error("Falha ao ler arquivo SVG"));
      reader.readAsDataURL(file);
    });
  }
  return new Promise((resolve, reject) => {
    const reader = new FileReader();
    reader.onload = () => {
      const img = new window.Image();
      img.onload = () => {
        const maxSide = 360;
        const ratio = Math.min(1, maxSide / Math.max(img.width || 1, img.height || 1));
        const w = Math.max(1, Math.round(img.width * ratio));
        const h = Math.max(1, Math.round(img.height * ratio));
        const canvas = document.createElement("canvas");
        canvas.width = w;
        canvas.height = h;
        const ctx = canvas.getContext("2d");
        if (!ctx) {
          resolve(String(reader.result || ""));
          return;
        }
        ctx.clearRect(0, 0, w, h);
        ctx.drawImage(img, 0, 0, w, h);
        resolve(canvas.toDataURL("image/png"));
      };
      img.onerror = () => reject(new Error("Não foi possível carregar a imagem do logo"));
      img.src = String(reader.result || "");
    };
    reader.onerror = () => reject(new Error("Falha ao ler arquivo"));
    reader.readAsDataURL(file);
  });
}

export default function DocumentVaultPanel() {
  const [companies, setCompanies] = useState<any[]>([]);
  const [loadingCompanies, setLoadingCompanies] = useState(true);
  const [viewMode, setViewMode] = useState<"list" | "detail">("list");
  const [editingCompanyId, setEditingCompanyId] = useState<string>("");

  const [cnpjInput, setCnpjInput] = useState("");
  const [lookingUp, setLookingUp] = useState(false);
  const [lookupError, setLookupError] = useState("");
  const [compNotice, setCompNotice] = useState("");

  const [nomeFantasia, setNomeFantasia] = useState("");
  const [razaoSocial, setRazaoSocial] = useState("");
  const [porte, setPorte] = useState("");
  const [situacaoCadastral, setSituacaoCadastral] = useState("");
  const [cnaePrincipal, setCnaePrincipal] = useState("");
  const [cnaesSecundarios, setCnaesSecundarios] = useState("");
  const [uf, setUf] = useState("BRASIL");
  const [city, setCity] = useState("");
  const [address, setAddress] = useState("");
  const [niche, setNiche] = useState("");
  const [minMargin, setMinMargin] = useState("15");
  const [taxRegime, setTaxRegime] = useState("");
  const [logoData, setLogoData] = useState("");
  const [savingComp, setSavingComp] = useState(false);
  const [togglingCompId, setTogglingCompId] = useState<string | null>(null);

  // Acordeões (fechados por padrão na edição para não exigir scroll) + Raio-X A4 da Empresa
  const [openIdentity, setOpenIdentity] = useState(false);
  const [openVaultDocs, setOpenVaultDocs] = useState(false);
  const [readinessData, setReadinessData] = useState<any>(null);
  const [loadingReadiness, setLoadingReadiness] = useState(false);
  const [showReadinessModal, setShowReadinessModal] = useState(false);
  const [openingDocId, setOpeningDocId] = useState<string | null>(null);
  const [docPreviewModal, setDocPreviewModal] = useState<{
    title: string;
    fileName?: string;
    notice?: string;
    text: string;
  } | null>(null);

  // Documentos da empresa em edição/visualização
  const [docs, setDocs] = useState<any[]>([]);
  const [loadingDocs, setLoadingDocs] = useState(false);
  const [docType, setDocType] = useState("CND_FEDERAL");
  const [title, setTitle] = useState("");
  const [issuer, setIssuer] = useState("");
  const [expiryDate, setExpiryDate] = useState("");
  const [selectedFile, setSelectedFile] = useState<File | null>(null);
  const [savingDoc, setSavingDoc] = useState(false);
  const [docMsg, setDocMsg] = useState("");

  const populateForm = (comp?: any) => {
    setLookupError("");
    setCompNotice("");
    if (!comp) {
      setEditingCompanyId("");
      setCnpjInput("");
      setNomeFantasia("");
      setRazaoSocial("");
      setPorte("");
      setSituacaoCadastral("");
      setCnaePrincipal("");
      setCnaesSecundarios("");
      setUf("BRASIL");
      setCity("");
      setAddress("");
      setNiche("");
      setMinMargin("15");
      setTaxRegime("");
      setLogoData("");
      setDocs([]);
      setReadinessData(null);
      return;
    }
    setEditingCompanyId(comp.id || "");
    setCnpjInput(comp.cnpj || "");
    setNomeFantasia(comp.nome_fantasia || "");
    setRazaoSocial(comp.razao_social || "");
    setPorte(comp.porte || "");
    setSituacaoCadastral(comp.situacao_cadastral || "");
    setCnaePrincipal(comp.cnae_principal || "");
    setCnaesSecundarios(comp.cnaes_secundarios || "");
    setUf(comp.uf || "BRASIL");
    setCity(comp.city || "");
    setAddress(comp.address || "");
    setNiche(comp.niche || "");
    setMinMargin(String(comp.min_margin ?? 15));
    setTaxRegime(comp.tax_regime || "");
    setLogoData(comp.logo_data || "");
  };

  const loadReadiness = async (companyId?: string) => {
    if (!companyId) {
      setReadinessData(null);
      return;
    }
    setLoadingReadiness(true);
    try {
      const res = await api.getCompanyReadinessReport(companyId);
      if (res.ok) {
        const d = await res.json();
        setReadinessData(d);
        if (d?.summary?.regime) {
          setTaxRegime(d.summary.regime);
        }
      }
    } catch {
    } finally {
      setLoadingReadiness(false);
    }
  };

  const handleOpenDocument = async (d: any) => {
    setOpeningDocId(d.id);
    try {
      const res = await api.fetchUserDocumentFile(d.id);
      if (res.ok) {
        const blob = await res.blob();
        const url = URL.createObjectURL(blob);
        window.open(url, "_blank", "noopener,noreferrer");
        setTimeout(() => URL.revokeObjectURL(url), 60000);
        return;
      }
      const err = await res.json().catch(() => null);
      const det = err?.detail;
      if (det && typeof det === "object" && det.extracted_text) {
        setDocPreviewModal({
          title: det.title || d.title || "Documento do Cofre",
          fileName: det.file_name || d.file_name,
          notice: det.message,
          text: det.extracted_text,
        });
        return;
      }
      if (d.extracted_text) {
        setDocPreviewModal({
          title: d.title || "Documento do Cofre",
          fileName: d.file_name,
          notice: "Exibindo o texto real lido e preservado pela Laura.",
          text: d.extracted_text,
        });
        return;
      }
      setDocMsg(
        (typeof det === "string" ? det : det?.message) ||
          "Não foi possível abrir o arquivo agora. Tente reenviar o PDF para o Cofre."
      );
    } catch {
      setDocMsg("Erro de conexão ao abrir o documento.");
    } finally {
      setOpeningDocId(null);
    }
  };

  const loadCompanies = async (syncId?: string) => {
    setLoadingCompanies(true);
    try {
      const res = await api.getUserCompanies();
      if (res.ok) {
        const d = await res.json();
        const list = d.items || [];
        setCompanies(list);
        if (syncId) {
          const found = list.find((c: any) => c.id === syncId);
          if (found) populateForm(found);
        }
      }
    } catch {
    } finally {
      setLoadingCompanies(false);
    }
  };

  const loadDocs = async (companyId?: string) => {
    if (!companyId) {
      setDocs([]);
      return;
    }
    setLoadingDocs(true);
    try {
      const res = await api.getUserDocuments(companyId);
      if (res.ok) {
        const d = await res.json();
        setDocs(d.items || []);
      }
    } finally {
      setLoadingDocs(false);
    }
  };

  useEffect(() => {
    loadCompanies();
  }, []);

  useEffect(() => {
    if (viewMode === "detail" && editingCompanyId) {
      loadDocs(editingCompanyId);
      loadReadiness(editingCompanyId);
    }
  }, [viewMode, editingCompanyId]);

  const openCompanyDetail = (comp?: any) => {
    populateForm(comp);
    setDocMsg("");
    setSelectedFile(null);
    setTitle("");
    setOpenIdentity(!comp);
    setOpenVaultDocs(false);
    setShowReadinessModal(false);
    setViewMode("detail");
  };

  const handleLookupCnpj = async () => {
    const clean = cnpjInput.replace(/\D/g, "");
    if (clean.length !== 14) {
      setLookupError("Informe um CNPJ com 14 dígitos para consultar");
      return;
    }
    setLookingUp(true);
    setLookupError("");
    try {
      const res = await api.lookupCompanyCnpj(clean);
      if (!res.ok) {
        const err = await res.json().catch(() => ({}));
        throw new Error(err.detail || "Não foi possível consultar este CNPJ");
      }
      const d = await res.json();
      setRazaoSocial(d.razao_social || "");
      if (!nomeFantasia.trim() || d.nome_fantasia) {
        setNomeFantasia(d.nome_fantasia || d.razao_social || "");
      }
      setPorte(d.porte || "");
      setSituacaoCadastral(d.situacao_cadastral || "");
      setCnaePrincipal(d.cnae_principal || "");
      setCnaesSecundarios(d.cnaes_secundarios || "");
      setUf(d.uf || "BRASIL");
      setCity(d.city || "");
      setAddress(d.address || "");
      if (d.tax_regime) {
        setTaxRegime(d.tax_regime);
      }
      if (!niche && d.cnae_principal) {
        setNiche(d.cnae_principal.split(" - ").slice(1).join(" - ") || d.cnae_principal);
      }
    } catch (err: any) {
      setLookupError(err?.message || "Erro na consulta do CNPJ");
    } finally {
      setLookingUp(false);
    }
  };

  const handleLogoFileChange = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file) return;
    try {
      const dataUrl = await processLogoUpload(file);
      setLogoData(dataUrl);
      setCompNotice("Logo carregado — clique em Salvar Empresa para gravar.");
    } catch (err: any) {
      setLookupError(err?.message || "Erro ao processar imagem do logo");
    }
  };

  const handleSaveCompany = async (e: React.FormEvent) => {
    e.preventDefault();
    const razaoFinal = (razaoSocial || nomeFantasia).trim();
    if (!razaoFinal) return;
    setSavingComp(true);
    setLookupError("");
    setCompNotice("");
    try {
      const existingComp = companies.find((c) => c.id === editingCompanyId);
      const res = await api.saveUserCompany({
        id: editingCompanyId || undefined,
        cnpj: cnpjInput.replace(/\D/g, ""),
        razao_social: razaoFinal,
        nome_fantasia: (nomeFantasia || razaoFinal).trim(),
        porte: porte.trim(),
        situacao_cadastral: situacaoCadastral.trim(),
        cnae_principal: cnaePrincipal.trim(),
        cnaes_secundarios: cnaesSecundarios.trim(),
        uf: uf.trim().toUpperCase() || "BRASIL",
        city: city.trim(),
        address: address.trim(),
        niche: niche.trim(),
        min_margin: parseFloat(minMargin) || 15,
        tax_regime: taxRegime,
        logo_data: logoData,
        is_default: existingComp ? existingComp.is_default : companies.length === 0,
      });
      if (res.ok) {
        const d = await res.json();
        const savedId = d.item?.id || editingCompanyId;
        await loadCompanies(savedId);
        if (savedId) {
          setEditingCompanyId(savedId);
          loadReadiness(savedId);
        }
        setCompNotice("Empresa e Regime Tributário salvos! O Dr. Li e a Calculadora 2027 já usam esses dados.");
        window.dispatchEvent(new Event("activecompanychange"));
      } else {
        setLookupError("Não foi possível salvar os dados da empresa.");
      }
    } finally {
      setSavingComp(false);
    }
  };

  const handleToggleActiveCompany = async (id: string, currentlyActive: boolean) => {
    setTogglingCompId(id);
    setLookupError("");
    // Atualização otimista imediata na UI
    setCompanies((prev) =>
      prev.map((c) => ({
        ...c,
        is_default: currentlyActive ? false : c.id === id,
      }))
    );
    try {
      const res = currentlyActive
        ? await api.clearDefaultUserCompanies()
        : await api.setDefaultUserCompany(id);
      if (!res.ok) {
        setLookupError("Não foi possível atualizar o status da empresa. Tente novamente.");
      }
      await loadCompanies(editingCompanyId === id ? id : undefined);
      window.dispatchEvent(new Event("activecompanychange"));
    } catch {
      setLookupError("Erro de conexão ao atualizar a empresa.");
      await loadCompanies(editingCompanyId === id ? id : undefined);
    } finally {
      setTogglingCompId(null);
    }
  };

  const handleDeleteCompany = async (id: string) => {
    await api.deleteUserCompany(id);
    if (editingCompanyId === id) {
      populateForm(undefined);
      setViewMode("list");
    }
    await loadCompanies();
    window.dispatchEvent(new Event("activecompanychange"));
  };

  const handleAddDoc = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!editingCompanyId || (!title.trim() && !selectedFile)) return;
    setSavingDoc(true);
    setDocMsg("");
    try {
      let res: Response;
      if (selectedFile) {
        const fd = new FormData();
        fd.append("file", selectedFile);
        fd.append("doc_type", docType);
        fd.append("title", (title || selectedFile.name).trim());
        fd.append("company_id", editingCompanyId);
        fd.append("issuer", issuer.trim());
        fd.append("expiry_date", expiryDate);
        res = await api.uploadUserDocument(fd);
      } else {
        res = await api.saveUserDocument({
          company_id: editingCompanyId,
          doc_type: docType,
          title: title.trim(),
          issuer: issuer.trim(),
          expiry_date: expiryDate,
        });
      }
      if (res.ok) {
        const data = await res.json().catch(() => ({}));
        setTitle("");
        setIssuer("");
        setExpiryDate("");
        setSelectedFile(null);
        setDocMsg(
          data.item?.has_extracted_text
            ? "Documento enviado e lido pela Laura para confronto automático"
            : "Documento salvo no Cofre da empresa"
        );
        await loadDocs(editingCompanyId);
      }
    } finally {
      setSavingDoc(false);
    }
  };

  const handleDeleteDoc = async (id: string) => {
    await api.deleteUserDocument(id);
    await loadDocs(editingCompanyId);
  };

  const badgeFor = (status: string, days: number | null) => {
    if (status === "VENCIDO") {
      return (
        <span className="px-2 py-0.5 rounded-md bg-[var(--status-danger-bg)] text-[var(--status-danger)] text-[11px] font-medium inline-flex items-center gap-1">
          <AlertTriangle size={12} strokeWidth={1.5} /> Vencido
        </span>
      );
    }
    if (status === "VENCE_EM_BREVE") {
      return (
        <span className="px-2 py-0.5 rounded-md bg-[var(--status-warning-bg)] text-[var(--status-warning)] text-[11px] font-medium inline-flex items-center gap-1 tabular-nums">
          <Clock size={12} strokeWidth={1.5} /> Vence em {days}d
        </span>
      );
    }
    return (
      <span className="px-2 py-0.5 rounded-md bg-[var(--status-success-bg)] text-[var(--status-success)] text-[11px] font-medium inline-flex items-center gap-1 tabular-nums">
        <CheckCircle2 size={12} strokeWidth={1.5} />{" "}
        {status === "VALIDO" ? `Válido (${days}d)` : "Sem validade"}
      </span>
    );
  };

  const currentCompany = companies.find((c) => c.id === editingCompanyId);

  if (viewMode === "list") {
    return (
      <div className="space-y-6">
        <section className="bg-elevated border border-hairline rounded-xl p-5 sm:p-6 space-y-5 shadow-sm">
          <div className="flex flex-wrap items-center justify-between gap-3">
            <div className="space-y-1">
              <h2 className="text-lg font-bold tracking-tight text-ink flex items-center gap-2">
                <Building2 size={18} strokeWidth={1.5} className="text-brand-ink" />
                <span>Empresas Participantes</span>
              </h2>
              <p className="text-xs text-ink-muted">
                Cadastre quantas empresas desejar, suba o logo de cada uma e clique em <strong>Fixar ativa</strong>. A empresa fixada vincula automaticamente a Captação PNCP, os Dossiês A4 e o Cofre da Laura.
              </p>
            </div>
            <button
              type="button"
              onClick={() => openCompanyDetail(undefined)}
              className="h-10 px-4 rounded-xl bg-brand hover:bg-brand-hover text-white text-xs font-semibold inline-flex items-center gap-2 cursor-pointer shadow-sm shrink-0"
            >
              <Plus size={15} />
              <span>Cadastrar nova empresa</span>
            </button>
          </div>

          {loadingCompanies ? (
            <div className="py-12 text-center text-xs text-ink-muted">Carregando empresas cadastradas...</div>
          ) : companies.length === 0 ? (
            <div className="py-12 px-6 text-center bg-surface border border-dashed border-hairline-strong rounded-xl space-y-3">
              <div className="w-12 h-12 rounded-xl bg-brand/10 text-brand-ink mx-auto flex items-center justify-center">
                <Building2 size={24} strokeWidth={1.5} />
              </div>
              <div className="space-y-1 max-w-md mx-auto">
                <p className="text-sm font-semibold text-ink">Nenhuma empresa participante cadastrada ainda</p>
                <p className="text-xs text-ink-muted">
                  Comece cadastrando sua primeira empresa (ex.: <strong>BASE FORTE</strong>), suba o logo oficial e anexe certidões e atestados técnicos para auditar os editais.
                </p>
              </div>
              <button
                type="button"
                onClick={() => openCompanyDetail(undefined)}
                className="h-10 px-5 rounded-xl bg-brand hover:bg-brand-hover text-white text-xs font-semibold inline-flex items-center gap-2 cursor-pointer"
              >
                <Plus size={15} />
                <span>Cadastrar primeira empresa</span>
              </button>
            </div>
          ) : (
            <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-4">
              {companies.map((comp) => {
                const brandTitle = (comp.nome_fantasia || comp.razao_social || "Empresa").trim();
                const showRazaoSub =
                  comp.razao_social &&
                  comp.nome_fantasia &&
                  comp.razao_social.trim().toUpperCase() !== comp.nome_fantasia.trim().toUpperCase();
                return (
                  <div
                    key={comp.id}
                    className={`rounded-xl border p-4 flex flex-col justify-between gap-4 transition-all ${
                      comp.is_default
                        ? "bg-surface border-brand/70 shadow-sm"
                        : "bg-canvas border-hairline hover:border-hairline-strong"
                    }`}
                  >
                    <button
                      type="button"
                      onClick={() => openCompanyDetail(comp)}
                      className="text-left space-y-3 cursor-pointer w-full group"
                    >
                      <div className="flex items-start gap-3.5">
                        <div className="w-14 h-14 rounded-xl bg-white border border-hairline flex items-center justify-center overflow-hidden shrink-0 shadow-xs">
                          {comp.logo_data ? (
                            <img
                              src={comp.logo_data}
                              alt={brandTitle}
                              className="w-full h-full object-contain p-1"
                            />
                          ) : (
                            <span className="text-base font-black text-[#181715]">
                              {getInitials(brandTitle)}
                            </span>
                          )}
                        </div>

                        <div className="min-w-0 flex-1 space-y-1">
                          <div className="flex items-center justify-between gap-2">
                            {comp.is_default ? (
                              <span className="px-2 py-0.5 rounded-md bg-[var(--status-success-bg)] text-[var(--status-success)] text-[10px] font-bold uppercase tracking-wider inline-flex items-center gap-1">
                                <Pin size={10} /> Ativa / Fixada
                              </span>
                            ) : (
                              <span className="text-[10px] font-medium uppercase tracking-wider text-ink-muted">
                                Empresa cadastrada
                              </span>
                            )}
                          </div>
                          <h3 className="text-base sm:text-lg font-black tracking-tight text-ink uppercase leading-tight group-hover:text-brand-ink transition-colors truncate">
                            {brandTitle}
                          </h3>
                          {showRazaoSub && (
                            <p className="text-[11px] text-ink-secondary line-clamp-1">{comp.razao_social}</p>
                          )}
                        </div>
                      </div>

                      <div className="text-[11px] text-ink-muted space-y-1 pt-1 border-t border-hairline/70">
                        <p className="font-mono tabular-nums text-ink-secondary">
                          CNPJ {formatCnpjDisplay(comp.cnpj)} · {comp.city ? `${comp.city}/${comp.uf}` : comp.uf || "BRASIL"}
                        </p>
                        <p className="line-clamp-1">
                          Nicho: <span className="text-ink font-medium">{comp.niche || "Geral"}</span> · Stop-Loss {comp.min_margin ?? 15}%
                        </p>
                      </div>
                    </button>

                    <div className="flex flex-wrap items-center gap-1.5 pt-2 border-t border-hairline">
                      <button
                        type="button"
                        onClick={() => openCompanyDetail(comp)}
                        className="flex-1 h-8 px-3 rounded-lg bg-elevated hover:bg-surface border border-hairline-strong text-xs font-medium text-ink inline-flex items-center justify-center gap-1.5 cursor-pointer"
                      >
                        <FolderOpen size={13} className="text-brand-ink" />
                        <span>Abrir empresa &amp; Cofre</span>
                      </button>

                      <button
                        type="button"
                        disabled={togglingCompId === comp.id}
                        onClick={() => handleToggleActiveCompany(comp.id, Boolean(comp.is_default))}
                        className={`h-8 px-2.5 rounded-lg text-[11px] font-semibold inline-flex items-center gap-1 cursor-pointer transition-colors disabled:opacity-60 ${
                          comp.is_default
                            ? "bg-[var(--status-success-bg)] text-[var(--status-success)] hover:opacity-85"
                            : "bg-brand/10 hover:bg-brand/20 text-brand-ink"
                        }`}
                        title={
                          comp.is_default
                            ? "Desativar empresa (buscas sem cruzar com empresa)"
                            : "Ativar empresa na Captação PNCP, Chat e Dossiê A4"
                        }
                      >
                        <Pin size={12} />
                        <span>
                          {togglingCompId === comp.id
                            ? "..."
                            : comp.is_default
                            ? "Desativar"
                            : "Ativar"}
                        </span>
                      </button>

                      <button
                        type="button"
                        onClick={() => handleDeleteCompany(comp.id)}
                        className="h-8 w-8 rounded-lg bg-red-50 hover:bg-red-100 text-red-700 inline-flex items-center justify-center cursor-pointer"
                        title="Remover empresa"
                      >
                        <Trash2 size={13} />
                      </button>
                    </div>
                  </div>
                );
              })}
            </div>
          )}
        </section>
      </div>
    );
  }

  const displayBrand = (nomeFantasia || razaoSocial || "Nova Empresa Participante").trim();

  return (
    <div className="space-y-6">
      {/* Cabeçalho da Empresa + Navegação de Volta */}
      <div className="bg-elevated border border-hairline rounded-xl p-4 sm:p-5 flex flex-wrap items-center justify-between gap-3 shadow-sm">
        <div className="flex items-center gap-3 min-w-0">
          <button
            type="button"
            onClick={() => setViewMode("list")}
            className="h-9 px-3 rounded-lg bg-surface hover:bg-canvas border border-hairline-strong text-xs font-medium text-ink inline-flex items-center gap-1.5 cursor-pointer shrink-0"
          >
            <ArrowLeft size={14} />
            <span>Empresas</span>
          </button>

          <div className="w-11 h-11 rounded-xl bg-white border border-hairline flex items-center justify-center overflow-hidden shrink-0">
            {logoData ? (
              <img src={logoData} alt={displayBrand} className="w-full h-full object-contain p-1" />
            ) : (
              <span className="text-sm font-black text-[#181715]">{getInitials(displayBrand)}</span>
            )}
          </div>

          <div className="min-w-0">
            <h2 className="text-base sm:text-lg font-black tracking-tight text-ink uppercase truncate">
              {displayBrand}
            </h2>
            <p className="text-[11px] text-ink-muted truncate">
              {editingCompanyId
                ? `CNPJ ${formatCnpjDisplay(cnpjInput)} • Documentos, Logo e Cofre da Laura`
                : "Cadastro de nova empresa participante"}
            </p>
          </div>
        </div>

        <div className="flex flex-wrap items-center gap-2 shrink-0">
          {editingCompanyId && (
            <button
              type="button"
              onClick={async () => {
                setShowReadinessModal(true);
                await loadReadiness(editingCompanyId);
              }}
              className="h-9 px-3.5 rounded-lg bg-[#E04400] hover:bg-[#c83b00] text-white text-xs font-semibold inline-flex items-center gap-1.5 cursor-pointer transition-colors shadow-sm"
            >
              <FileCheck2 size={14} />
              <span>{loadingReadiness ? "Gerando Raio-X..." : "Raio-X Completo A4"}</span>
            </button>
          )}
          {currentCompany && (
            <button
              type="button"
              disabled={togglingCompId === currentCompany.id}
              onClick={() => handleToggleActiveCompany(currentCompany.id, Boolean(currentCompany.is_default))}
              className={`h-9 px-3.5 rounded-lg text-xs font-semibold inline-flex items-center gap-1.5 cursor-pointer transition-colors disabled:opacity-60 ${
                currentCompany.is_default
                  ? "bg-[var(--status-success-bg)] text-[var(--status-success)] hover:opacity-85 border border-[var(--status-success)]/30"
                  : "bg-brand hover:bg-brand-hover text-white"
              }`}
              title={
                currentCompany.is_default
                  ? "Clique para desativar e pesquisar sem vincular empresa"
                  : "Ativar empresa para cruzar oportunidades, chat e dossiê"
              }
            >
              {currentCompany.is_default ? <Check size={14} /> : <Pin size={13} />}
              <span>
                {togglingCompId === currentCompany.id
                  ? "Atualizando..."
                  : currentCompany.is_default
                  ? "Empresa Ativa (Desativar)"
                  : "Ativar empresa"}
              </span>
            </button>
          )}
        </div>
      </div>

      {/* Resumo Executivo no Cabeçalho (sem precisar rolar a tela) */}
      {editingCompanyId && (
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-3 text-xs">
          <div className="rounded-xl border border-hairline bg-elevated p-3.5 space-y-1">
            <span className="text-[10px] font-bold uppercase tracking-wider text-ink-muted">
              Regime Tributário (Base Dr. Li)
            </span>
            <p className={`text-sm font-bold ${taxRegime ? "text-ink" : "text-amber-400"}`}>
              {taxRegime === "SIMPLES_NACIONAL"
                ? "Simples Nacional"
                : taxRegime === "LUCRO_PRESUMIDO"
                ? "Lucro Presumido"
                : taxRegime === "LUCRO_REAL"
                ? "Lucro Real"
                : "Não definido"}
            </p>
            <p className="text-[11px] text-ink-muted">
              {porte || "Porte não informado"} · Margem {minMargin || "15"}%
            </p>
          </div>

          <div className="rounded-xl border border-hairline bg-elevated p-3.5 space-y-1">
            <span className="text-[10px] font-bold uppercase tracking-wider text-ink-muted">
              Prontidão p/ Licitar
            </span>
            <p className="text-sm font-bold text-ink tabular-nums">
              {readinessData?.summary
                ? `${readinessData.summary.score}% (${readinessData.summary.core_ok}/${readinessData.summary.core_total} itens OK)`
                : `${docs.length} arquivo(s) no Cofre`}
            </p>
            <p className="text-[11px] text-ink-muted truncate">
              {readinessData?.summary?.expired_count > 0
                ? `${readinessData.summary.expired_count} certidão(ões) vencida(s)`
                : readinessData?.summary?.missing_labels?.length
                ? `Faltam: ${readinessData.summary.missing_labels.slice(0, 2).join(", ")}`
                : "Documentação principal conferida"}
            </p>
          </div>

          <div className="rounded-xl border border-hairline bg-elevated p-3.5 space-y-1">
            <span className="text-[10px] font-bold uppercase tracking-wider text-ink-muted">
              Acervo / Atestado Técnico
            </span>
            <p
              className={`text-sm font-bold ${
                readinessData?.summary?.has_atestado ? "text-emerald-400" : "text-amber-400"
              }`}
            >
              {readinessData?.summary?.has_atestado
                ? `Anexado (${readinessData.summary.atestados_count})`
                : "Pendente no Cofre"}
            </p>
            <p className="text-[11px] text-ink-muted truncate">
              {cnaePrincipal || "Informe o CNAE principal"}
            </p>
          </div>

          <div className="rounded-xl border border-brand/30 bg-brand/[0.05] p-3.5 flex flex-col justify-between gap-1.5">
            <div>
              <span className="text-[10px] font-bold uppercase tracking-wider text-amber-400">
                Conexão Reforma 2027
              </span>
              <p className="text-xs font-semibold text-ink mt-0.5">
                {readinessData?.summary
                  ? `Impacto estimado: ${readinessData.summary.delta_2027_pp >= 0 ? "+" : ""}${readinessData.summary.delta_2027_pp.toFixed(2)} p.p.`
                  : "Sincronizado com o Dr. Li"}
              </p>
            </div>
            <Link
              href="/dr-li?tab=calculadora"
              className="text-[11px] font-semibold text-brand-ink hover:underline inline-flex items-center gap-1"
            >
              <Calculator size={12} />
              <span>Abrir na Calculadora 2027 →</span>
            </Link>
          </div>
        </div>
      )}

      {/* Bloco 1 — Identidade, Logo, Dados Cadastrais & Regime Tributário (Expansível) */}
      <section className="bg-elevated border border-hairline rounded-xl shadow-sm overflow-hidden">
        <button
          type="button"
          onClick={() => setOpenIdentity((v) => !v)}
          className="w-full p-4 sm:p-5 flex items-center justify-between gap-3 text-left hover:bg-surface/50 transition-colors cursor-pointer"
        >
          <div className="space-y-0.5 min-w-0">
            <h3 className="text-sm font-semibold text-ink flex items-center gap-2">
              <Building2 size={16} strokeWidth={1.5} className="text-brand-ink shrink-0" />
              <span>Identidade, Dados Cadastrais &amp; Regime Tributário</span>
            </h3>
            <p className="text-xs text-ink-muted truncate">
              {razaoSocial || "Preencha o CNPJ, Regime Tributário (Simples/Presumido/Real) e CNAE — base para a Calculadora 2027 e o Dr. Li."}
            </p>
          </div>
          <span className="h-8 px-3 rounded-lg border border-hairline bg-surface text-xs font-semibold text-ink-secondary inline-flex items-center gap-1.5 shrink-0">
            <span>{openIdentity ? "Recolher" : "Expandir"}</span>
            {openIdentity ? <ChevronUp size={14} /> : <ChevronDown size={14} />}
          </span>
        </button>

        {openIdentity && (
          <div className="px-5 pb-5 sm:px-6 sm:pb-6 pt-2 border-t border-hairline">
            <form onSubmit={handleSaveCompany} className="space-y-4">
          {/* Upload de Logo + Nome Principal */}
          <div className="bg-surface border border-hairline rounded-xl p-4 flex flex-col sm:flex-row sm:items-center gap-4">
            <div className="w-20 h-20 rounded-xl bg-white border border-hairline-strong flex items-center justify-center overflow-hidden shrink-0">
              {logoData ? (
                <img src={logoData} alt="Logo da empresa" className="w-full h-full object-contain p-1.5" />
              ) : (
                <div className="text-center text-[#7C7970]">
                  <ImageIcon size={22} className="mx-auto mb-0.5 opacity-60" />
                  <span className="text-[9px] font-semibold uppercase">Sem logo</span>
                </div>
              )}
            </div>

            <div className="flex-1 space-y-2">
              <label className="block text-[11px] font-semibold uppercase tracking-wider text-ink-muted">
                Logo Oficial da Empresa Participante
              </label>
              <div className="flex flex-wrap items-center gap-2">
                <label className="h-9 px-3.5 rounded-lg bg-canvas hover:bg-elevated border border-dashed border-hairline-strong text-xs font-medium text-ink inline-flex items-center gap-2 cursor-pointer">
                  <Upload size={14} className="text-brand-ink" />
                  <span>{logoData ? "Trocar logo (PNG/JPG/SVG)" : "Subir logo da empresa"}</span>
                  <input
                    type="file"
                    accept="image/png,image/jpeg,image/webp,image/svg+xml"
                    className="hidden"
                    onChange={handleLogoFileChange}
                  />
                </label>
                {logoData && (
                  <button
                    type="button"
                    onClick={() => setLogoData("")}
                    className="h-9 px-3 rounded-lg bg-red-50 hover:bg-red-100 text-red-700 text-xs font-medium cursor-pointer"
                  >
                    Remover logo
                  </button>
                )}
              </div>
              <p className="text-[11px] text-ink-muted">
                Recomendado: PNG com fundo transparente ou JPG em alta nitidez.
              </p>
            </div>
          </div>

          {/* Consulta CNPJ */}
          <div className="flex flex-col sm:flex-row gap-2.5">
            <input
              value={cnpjInput}
              onChange={(e) => setCnpjInput(e.target.value)}
              placeholder="Digite o CNPJ (14 dígitos) para buscar automaticamente"
              className="flex-1 h-10 px-3.5 rounded-lg bg-canvas border border-hairline-strong text-sm text-ink placeholder:text-ink-muted focus:border-brand outline-none font-mono tabular-nums"
            />
            <button
              type="button"
              onClick={handleLookupCnpj}
              disabled={lookingUp}
              className="h-10 px-4 rounded-lg bg-surface hover:bg-canvas border border-hairline-strong text-ink text-xs font-medium inline-flex items-center justify-center gap-2 cursor-pointer disabled:opacity-50"
            >
              <Search size={15} strokeWidth={1.5} className="text-brand-ink" />
              <span>{lookingUp ? "Consultando..." : "Consultar CNPJ"}</span>
            </button>
          </div>

          {lookupError && <p className="text-xs text-[var(--status-danger)]">{lookupError}</p>}
          {compNotice && <p className="text-xs text-[var(--status-success)] font-medium">{compNotice}</p>}

          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-3">
            <div className="lg:col-span-2 space-y-1">
              <label className="block text-[11px] font-medium text-ink-secondary">
                Nome em destaque / Marca (ex.: BASE FORTE) *
              </label>
              <input
                value={nomeFantasia}
                onChange={(e) => setNomeFantasia(e.target.value)}
                placeholder="Ex.: BASE FORTE"
                required
                className="w-full h-10 px-3 rounded-lg bg-canvas border border-hairline-strong text-sm font-semibold text-ink placeholder:text-ink-muted focus:border-brand outline-none"
              />
            </div>

            <div className="lg:col-span-2 space-y-1">
              <label className="block text-[11px] font-medium text-ink-secondary">Razão Social *</label>
              <input
                value={razaoSocial}
                onChange={(e) => setRazaoSocial(e.target.value)}
                placeholder="Razão social completa"
                required
                className="w-full h-10 px-3 rounded-lg bg-canvas border border-hairline-strong text-xs text-ink placeholder:text-ink-muted focus:border-brand outline-none"
              />
            </div>

            <input
              value={porte}
              onChange={(e) => setPorte(e.target.value)}
              placeholder="Porte (ME, EPP, Demais)"
              className="h-10 px-3 rounded-lg bg-canvas border border-hairline-strong text-xs text-ink placeholder:text-ink-muted focus:border-brand outline-none"
            />
            <input
              value={uf}
              onChange={(e) => setUf(e.target.value)}
              placeholder="UF (ex: SP)"
              className="h-10 px-3 rounded-lg bg-canvas border border-hairline-strong text-xs text-ink placeholder:text-ink-muted focus:border-brand outline-none"
            />
            <input
              value={city}
              onChange={(e) => setCity(e.target.value)}
              placeholder="Cidade sede"
              className="h-10 px-3 rounded-lg bg-canvas border border-hairline-strong text-xs text-ink placeholder:text-ink-muted focus:border-brand outline-none"
            />
            <input
              type="number"
              min="0"
              max="80"
              step="0.5"
              value={minMargin}
              onChange={(e) => setMinMargin(e.target.value)}
              placeholder="Margem mínima %"
              className="h-10 px-3 rounded-lg bg-canvas border border-hairline-strong text-xs text-ink placeholder:text-ink-muted focus:border-brand outline-none tabular-nums"
            />
            <div className="lg:col-span-2 space-y-1">
              <label className="block text-[11px] font-medium text-ink-secondary">
                Regime Tributário (usado na Calculadora 2027 &amp; Dr. Li) *
              </label>
              <select
                value={taxRegime}
                onChange={(e) => setTaxRegime(e.target.value)}
                className="w-full h-10 px-3 rounded-lg bg-canvas border border-hairline-strong text-xs font-semibold text-ink focus:border-brand outline-none"
              >
                <option value="">Selecione o regime tributário...</option>
                <option value="SIMPLES_NACIONAL">Simples Nacional</option>
                <option value="LUCRO_PRESUMIDO">Lucro Presumido</option>
                <option value="LUCRO_REAL">Lucro Real</option>
              </select>
            </div>
            <div className="lg:col-span-2 space-y-1">
              <label className="block text-[11px] font-medium text-ink-secondary">
                Nicho de licitação (ex: pintura predial, engenharia)
              </label>
              <input
                value={niche}
                onChange={(e) => setNiche(e.target.value)}
                placeholder="Nicho de licitação (ex: pintura predial)"
                className="w-full h-10 px-3 rounded-lg bg-canvas border border-hairline-strong text-xs text-ink placeholder:text-ink-muted focus:border-brand outline-none"
              />
            </div>
            <input
              value={cnaePrincipal}
              onChange={(e) => setCnaePrincipal(e.target.value)}
              placeholder="CNAE principal"
              className="lg:col-span-4 h-10 px-3 rounded-lg bg-canvas border border-hairline-strong text-xs text-ink placeholder:text-ink-muted focus:border-brand outline-none"
            />
          </div>

          <div className="flex justify-end">
            <button
              type="submit"
              disabled={savingComp || !(razaoSocial.trim() || nomeFantasia.trim())}
              className="h-10 px-5 rounded-xl bg-brand hover:bg-brand-hover text-white font-semibold text-xs inline-flex items-center gap-1.5 cursor-pointer disabled:opacity-50"
            >
              <Check size={15} strokeWidth={1.8} />
              <span>
                {savingComp
                  ? "Salvando..."
                  : editingCompanyId
                  ? "Salvar alterações da empresa"
                  : "Cadastrar empresa participante"}
              </span>
            </button>
          </div>
            </form>
          </div>
        )}
      </section>

      {/* Bloco 2 — Documentos & Certidões da Empresa (Cofre da Laura · Expansível) */}
      <section className="bg-elevated border border-hairline rounded-xl shadow-sm overflow-hidden">
        <button
          type="button"
          onClick={() => setOpenVaultDocs((v) => !v)}
          className="w-full p-4 sm:p-5 flex items-center justify-between gap-3 text-left hover:bg-surface/50 transition-colors cursor-pointer"
        >
          <div className="space-y-0.5 min-w-0">
            <h3 className="text-sm font-semibold text-ink flex items-center gap-2">
              <ShieldCheck size={16} strokeWidth={1.5} className="text-brand-ink shrink-0" />
              <span>Cofre da Laura — Documentos, Certidões &amp; Atestados ({docs.length})</span>
            </h3>
            <p className="text-xs text-ink-muted truncate">
              Envie Contrato Social, CNDs, FGTS, CNDT e Atestados Técnicos para a Laura auditar editais e compor o Raio-X A4.
            </p>
          </div>
          <span className="h-8 px-3 rounded-lg border border-hairline bg-surface text-xs font-semibold text-ink-secondary inline-flex items-center gap-1.5 shrink-0">
            <span>{openVaultDocs ? "Recolher" : "Expandir"}</span>
            {openVaultDocs ? <ChevronUp size={14} /> : <ChevronDown size={14} />}
          </span>
        </button>

        {openVaultDocs && (
          <div className="px-5 pb-5 sm:px-6 sm:pb-6 pt-3 border-t border-hairline space-y-5">

        {!editingCompanyId ? (
          <div className="p-5 rounded-xl bg-surface border border-hairline text-xs text-ink-secondary">
            Salve o cadastro da empresa acima primeiro para liberar o envio dos documentos e certidões específicos dela.
          </div>
        ) : (
          <>
            <form
              onSubmit={handleAddDoc}
              className="bg-surface border border-hairline rounded-xl p-4 space-y-3"
            >
              <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-3">
                <select
                  value={docType}
                  onChange={(e) => setDocType(e.target.value)}
                  className="h-10 px-3 rounded-lg bg-canvas border border-hairline-strong text-xs text-ink focus:border-brand outline-none"
                >
                  {DOC_TYPES.map((t) => (
                    <option key={t.value} value={t.value}>
                      {t.label}
                    </option>
                  ))}
                </select>

                <input
                  value={title}
                  onChange={(e) => setTitle(e.target.value)}
                  placeholder="Identificação (ex: CND Federal Matriz)"
                  className="lg:col-span-2 h-10 px-3 rounded-lg bg-canvas border border-hairline-strong text-xs text-ink placeholder:text-ink-muted focus:border-brand outline-none"
                />

                <input
                  type="date"
                  value={expiryDate}
                  onChange={(e) => setExpiryDate(e.target.value)}
                  title="Data de validade"
                  className="h-10 px-3 rounded-lg bg-canvas border border-hairline-strong text-xs text-ink focus:border-brand outline-none tabular-nums"
                />
              </div>

              <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 pt-1">
                <label className="h-10 px-3.5 rounded-lg bg-canvas hover:bg-elevated border border-dashed border-hairline-strong text-xs text-ink-secondary hover:text-ink inline-flex items-center gap-2 cursor-pointer transition-colors">
                  <Upload size={15} strokeWidth={1.5} className="text-brand-ink" />
                  <span className="truncate max-w-[280px]">
                    {selectedFile
                      ? `Arquivo selecionado: ${selectedFile.name}`
                      : "Anexar arquivo PDF ou imagem (CND, Contrato, Atestado)"}
                  </span>
                  <input
                    type="file"
                    accept=".pdf,image/*"
                    className="hidden"
                    onChange={(e) => {
                      const f = e.target.files?.[0] || null;
                      setSelectedFile(f);
                      if (f && !title.trim()) {
                        setTitle(f.name.replace(/\.[^.]+$/, ""));
                      }
                    }}
                  />
                </label>

                <button
                  type="submit"
                  disabled={savingDoc || (!title.trim() && !selectedFile)}
                  className="h-10 px-4 rounded-lg bg-brand hover:bg-brand-hover text-white font-medium text-xs inline-flex items-center justify-center gap-1.5 cursor-pointer disabled:opacity-50"
                >
                  <Plus size={15} strokeWidth={1.5} />
                  <span>{savingDoc ? "Enviando..." : "Adicionar ao Cofre"}</span>
                </button>
              </div>

              {docMsg && (
                <p className="text-xs text-[var(--status-success)] font-medium">{docMsg}</p>
              )}
            </form>

            {loadingDocs ? (
              <p className="text-xs text-ink-muted py-4">Carregando certidões...</p>
            ) : docs.length === 0 ? (
              <div className="py-8 text-center text-xs text-ink-muted border border-hairline rounded-xl bg-canvas">
                Nenhum documento anexado para {displayBrand} ainda. Envie um PDF ou imagem acima para a Laura ler e validar automaticamente.
              </div>
            ) : (
              <div className="divide-y divide-hairline border border-hairline rounded-xl bg-canvas overflow-hidden">
                {docs.map((d) => {
                  const audited = (readinessData?.vault_inventory || []).find(
                    (it: any) => it.id === d.id
                  );
                  const effStatus =
                    audited && audited.validity_status !== "SEM_VALIDADE"
                      ? audited.validity_status
                      : d.validity_status;
                  const effDays =
                    audited && audited.days_to_expiry !== null && audited.days_to_expiry !== undefined
                      ? audited.days_to_expiry
                      : d.days_to_expiry;
                  return (
                  <div
                    key={d.id}
                    className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 px-4 py-3"
                  >
                    <div className="min-w-0 space-y-0.5">
                      <div className="flex flex-wrap items-center gap-2">
                        <FileText size={14} strokeWidth={1.5} className="text-ink-muted shrink-0" />
                        <span className="text-xs font-medium text-ink truncate">{d.title}</span>
                        {badgeFor(effStatus, effDays)}
                        {d.has_extracted_text && (
                          <span className="px-2 py-0.5 rounded-md bg-surface border border-hairline text-[11px] text-ink-secondary">
                            Lido pela Laura
                          </span>
                        )}
                      </div>
                      <p className="text-[11px] text-ink-muted pl-5">
                        {audited?.effective_type || d.doc_type}
                        {d.file_name ? ` · ${d.file_name}` : ""}
                        {audited?.expiry_display && audited.validity_status !== "SEM_VALIDADE"
                          ? ` · ${audited.expiry_display}`
                          : d.expiry_date
                          ? ` · Vencimento: ${d.expiry_date}`
                          : ""}
                      </p>
                    </div>

                    <div className="flex items-center gap-2 shrink-0 self-end sm:self-auto">
                      {(d.has_file || d.has_extracted_text) && (
                        <button
                          type="button"
                          disabled={openingDocId === d.id}
                          onClick={() => handleOpenDocument(d)}
                          className="h-8 px-2.5 rounded-lg bg-surface hover:bg-elevated border border-hairline text-xs text-ink-secondary hover:text-ink inline-flex items-center gap-1 cursor-pointer disabled:opacity-50"
                        >
                          <span>{openingDocId === d.id ? "Abrindo..." : "Abrir"}</span>
                          <ExternalLink size={12} strokeWidth={1.5} />
                        </button>
                      )}
                      <button
                        type="button"
                        onClick={() => handleDeleteDoc(d.id)}
                        className="p-2 rounded-lg text-ink-muted hover:text-[var(--status-danger)] cursor-pointer"
                        title="Remover documento"
                      >
                        <Trash2 size={14} strokeWidth={1.5} />
                      </button>
                    </div>
                  </div>
                  );
                })}
              </div>
            )}
          </>
        )}
          </div>
        )}
      </section>

      {/* Modal Folha A4 Diagramada: Raio-X Completo da Empresa Participante */}
      {showReadinessModal && readinessData && (
        <CompanyReadinessA4Modal
          data={readinessData}
          logoData={logoData}
          displayBrand={displayBrand}
          onClose={() => setShowReadinessModal(false)}
          onRefresh={() => loadReadiness(editingCompanyId)}
          refreshing={loadingReadiness}
        />
      )}

      {/* Modal Organizado de Leitura do Documento Auditado pela Laura */}
      {docPreviewModal && (
        <div className="fixed inset-0 z-50 bg-black/80 backdrop-blur-sm flex items-center justify-center p-3 sm:p-6">
          <div className="w-full max-w-4xl rounded-2xl border border-white/15 bg-[#0D1322] shadow-2xl overflow-hidden flex flex-col max-h-[90vh]">
            <div className="px-5 py-3.5 border-b border-white/10 flex flex-wrap items-center justify-between gap-3 bg-[#090E1A]">
              <div className="min-w-0">
                <p className="text-sm font-bold text-white truncate">{docPreviewModal.title}</p>
                {docPreviewModal.fileName && (
                  <p className="text-[11px] text-slate-400 truncate">
                    {docPreviewModal.fileName} · Conteúdo estruturado e auditado pela Laura
                  </p>
                )}
              </div>
              <div className="flex items-center gap-2">
                <button
                  type="button"
                  onClick={() => {
                    const w = window.open("", "_blank", "width=860,height=960");
                    if (!w) return;
                    const safeTitle = String(docPreviewModal.title || "").replace(/</g, "&lt;");
                    const safeBody = String(docPreviewModal.text || "").replace(/</g, "&lt;");
                    w.document.write(`<!doctype html><html lang="pt-BR"><head><meta charset="utf-8" /><title>${safeTitle}</title><style>@page{size:A4;margin:16mm}body{font-family:"Segoe UI",Arial,sans-serif;color:#0f172a;line-height:1.55;font-size:11.5px}h1{font-size:15px;border-bottom:2px solid #E04400;padding-bottom:8px}pre{white-space:pre-wrap;font-family:"Segoe UI",Arial,sans-serif}</style></head><body><h1>${safeTitle}</h1><pre>${safeBody}</pre></body></html>`);
                    w.document.close();
                    w.focus();
                    w.print();
                  }}
                  className="h-8 px-3 rounded-lg bg-[#E04400] hover:bg-[#c83b00] text-white text-xs font-semibold inline-flex items-center gap-1.5 cursor-pointer"
                >
                  <Printer size={13} />
                  <span>Imprimir / PDF</span>
                </button>
                <button
                  type="button"
                  onClick={() => setDocPreviewModal(null)}
                  className="w-8 h-8 rounded-lg hover:bg-white/10 flex items-center justify-center text-slate-400 hover:text-white cursor-pointer"
                >
                  <X size={16} />
                </button>
              </div>
            </div>

            <div className="p-4 sm:p-6 overflow-y-auto flex-1 bg-slate-900/70">
              <div className="max-w-[760px] mx-auto bg-white text-slate-900 rounded-xl shadow-xl p-6 sm:p-8 space-y-4">
                <div className="flex flex-wrap items-center justify-between gap-2 border-b-2 border-[#E04400] pb-3">
                  <div>
                    <p className="text-sm font-extrabold text-slate-900">{docPreviewModal.title}</p>
                    <p className="text-[11px] text-slate-500">
                      {docPreviewModal.fileName || "Documento no Cofre da Laura"}
                    </p>
                  </div>
                  <span className="text-[10px] font-bold px-2.5 py-1 rounded-full bg-emerald-50 text-emerald-800 border border-emerald-200">
                    ✓ Auditado pela Laura
                  </span>
                </div>

                {/* Renderização estruturada por seções e pares rótulo/valor */}
                <div className="space-y-2.5 text-xs">
                  {(() => {
                    const lines = (docPreviewModal.text || "")
                      .split(/\r?\n/)
                      .map((l) => l.trim())
                      .filter(Boolean);
                    const blocks: React.ReactNode[] = [];
                    for (let i = 0; i < lines.length; i++) {
                      const line = lines[i];
                      const isSectionHeader =
                        /^\d{2}\s+[A-ZÁÉÍÓÚÃÕÇ]/.test(line) ||
                        (line.length > 8 && line.length < 75 && line === line.toUpperCase() && !/[0-9.,/-]{6,}/.test(line) && i + 1 < lines.length && lines[i + 1] === lines[i + 1].toUpperCase());
                      if (isSectionHeader) {
                        blocks.push(
                          <div
                            key={`sec-${i}`}
                            className="pt-3 pb-1 border-b border-slate-200 text-[11px] font-extrabold uppercase tracking-wider text-[#C83B00]"
                          >
                            {line}
                          </div>
                        );
                        continue;
                      }
                      const isLabel =
                        line.length <= 46 &&
                        line === line.toUpperCase() &&
                        /[A-ZÁÉÍÓÚÃÕÇ]{3,}/.test(line) &&
                        i + 1 < lines.length &&
                        lines[i + 1] !== lines[i + 1].toUpperCase();
                      if (isLabel) {
                        const val = lines[i + 1];
                        i += 1;
                        blocks.push(
                          <div
                            key={`kv-${i}`}
                            className="grid grid-cols-1 sm:grid-cols-12 gap-1 sm:gap-3 py-1.5 px-3 rounded-lg bg-slate-50 border border-slate-100"
                          >
                            <span className="sm:col-span-4 text-[10px] font-bold uppercase tracking-wide text-slate-500">
                              {line}
                            </span>
                            <span className="sm:col-span-8 text-xs font-semibold text-slate-900 break-words">
                              {val}
                            </span>
                          </div>
                        );
                        continue;
                      }
                      blocks.push(
                        <p key={`p-${i}`} className="text-xs text-slate-700 leading-relaxed px-1">
                          {line}
                        </p>
                      );
                    }
                    return blocks;
                  })()}
                </div>
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
