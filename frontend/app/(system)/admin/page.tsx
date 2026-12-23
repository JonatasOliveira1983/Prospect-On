"use client";

import React, { useEffect, useRef, useState } from "react";
import Link from "next/link";
import {
  ShieldCheck,
  Search,
  Download,
  Trash2,
  KeyRound,
  RefreshCw,
  Activity,
  CheckCircle2,
  AlertTriangle,
  UserPlus,
  Ticket,
  Send,
  Copy,
  Check,
  Clock,
  Ban,
  Unlock,
  History,
  X,
  ImageDown,
  Sun,
  Moon,
  Mail,
} from "lucide-react";
import { api, BACKEND } from "../../../lib/api";
import VoucherCardBanner, {
  VOUCHER_FORMAT_DIMENSIONS,
  VoucherBannerFormat,
  VoucherBannerTheme,
} from "../../../components/VoucherCardBanner";
import InfraCapacityPanel, {
  InfraTelemetryData,
} from "../../../components/InfraCapacityPanel";
import AdminMemoryGraphPanel, {
  ArchitectureMemoryPayload,
} from "../../../components/AdminMemoryGraphPanel";
import AdminHealthTrafficLight from "../../../components/AdminHealthTrafficLight";
import { swrGet, swrSet } from "../../../lib/swrCache";

type AdminTab = "overview" | "infra" | "memory" | "vouchers" | "emails" | "users";

function buildPromoCopyPresets(days: number) {
  const label = days >= 365 ? "1 ano" : `${days} ${days === 1 ? "dia" : "dias"}`;
  return [
    `Convite personalizado: teste o Prospect-On por ${label} gratuitos com Oráculo PNCP, Cofre da Laura e Dossiê A4. Planos a partir de R$ 147/mês após o teste.`,
    `Pare de perder editais por prazo ou certidão vencida. Use o Prospect-On grátis por ${label} e conheça nossos planos a partir de R$ 147/mês.`,
    `Sua equipe convidada para testar o Prospect-On na Lei 14.133/2021 por ${label} sem cartão de crédito. Planos a partir de R$ 147/mês.`,
  ];
}

function formatDateBr(iso?: string) {
  if (!iso) return "—";
  try {
    const d = new Date(iso);
    if (isNaN(d.getTime())) return iso.slice(0, 10);
    return d.toLocaleString("pt-BR", {
      day: "2-digit",
      month: "2-digit",
      year: "2-digit",
      hour: "2-digit",
      minute: "2-digit",
    });
  } catch {
    return iso.slice(0, 10);
  }
}

export default function AdminControlPanelPage() {
  const [activeTab, setActiveTab] = useState<AdminTab>("overview");
  const [data, setData] = useState<any>(null);
  const [infraData, setInfraData] = useState<InfraTelemetryData | null>(null);
  const [infraLoading, setInfraLoading] = useState(false);
  const [archMemory, setArchMemory] = useState<ArchitectureMemoryPayload | null>(null);
  const [archMemoryLoading, setArchMemoryLoading] = useState(false);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [searchFilter, setSearchFilter] = useState("");
  const [currentUser, setCurrentUser] = useState<any>(null);

  const [resetUserId, setResetUserId] = useState<number | null>(null);
  const [newPass, setNewPass] = useState("");
  const [resetSendEmail, setResetSendEmail] = useState(true);
  const [resetSaving, setResetSaving] = useState(false);
  const [lastResetAccess, setLastResetAccess] = useState<{
    name: string;
    email: string;
    phone: string;
    password: string;
    emailSent: boolean;
  } | null>(null);
  const [copiedResetAccess, setCopiedResetAccess] = useState(false);
  const [msg, setMsg] = useState("");

  // Criar usuário direto
  const [showCreate, setShowCreate] = useState(false);
  const [newName, setNewName] = useState("");
  const [newEmail, setNewEmail] = useState("");
  const [newUserPass, setNewUserPass] = useState("");
  const [newRole, setNewRole] = useState("user");
  const [creating, setCreating] = useState(false);

  // Convites personalizados de 15 dias
  const [recipientName, setRecipientName] = useState("");
  const [publicSiteUrl, setPublicSiteUrl] = useState("");
  const [voucherCode, setVoucherCode] = useState("");
  const [daysValid, setDaysValid] = useState("15");
  const [maxUses, setMaxUses] = useState("1");
  const [promoCopyIdx, setPromoCopyIdx] = useState<number | null>(0);
  const [promoCopy, setPromoCopy] = useState(() => buildPromoCopyPresets(15)[0]);

  useEffect(() => {
    if (promoCopyIdx !== null) {
      const d = parseInt(daysValid, 10) || 15;
      setPromoCopy(buildPromoCopyPresets(d)[promoCopyIdx] || buildPromoCopyPresets(d)[0]);
    }
  }, [daysValid, promoCopyIdx]);
  const [creatingVoucher, setCreatingVoucher] = useState(false);
  const [copiedCode, setCopiedCode] = useState("");
  const [voucherTheme, setVoucherTheme] = useState<VoucherBannerTheme>("light");
  const [voucherFormat, setVoucherFormat] = useState<VoucherBannerFormat>("square");
  const [downloadingPng, setDownloadingPng] = useState(false);
  const [copyingImage, setCopyingImage] = useState(false);
  const [previewScale, setPreviewScale] = useState(0.5);
  const voucherCardRef = useRef<HTMLDivElement>(null);
  const previewWrapRef = useRef<HTMLDivElement>(null);

  const dims = VOUCHER_FORMAT_DIMENSIONS[voucherFormat];

  // Modal de histórico de auditoria do usuário
  const [activityModal, setActivityModal] = useState<{
    open: boolean;
    user: any;
    logs: any[];
    loading: boolean;
  }>({ open: false, user: null, logs: [], loading: false });

  // Funil de E-mails (Resend)
  const [funnelData, setFunnelData] = useState<any>(null);
  const [funnelLoading, setFunnelLoading] = useState(false);
  const [selectedStepId, setSelectedStepId] = useState("d0_boas_vindas");
  const [funnelSubject, setFunnelSubject] = useState("");
  const [funnelBody, setFunnelBody] = useState("");
  const [testEmailTo, setTestEmailTo] = useState("jonatasprojetos2013@gmail.com");
  const [resendKeyOverride, setResendKeyOverride] = useState("");
  const [sendingFunnel, setSendingFunnel] = useState(false);

  useEffect(() => {
    try {
      setCurrentUser(JSON.parse(localStorage.getItem("currentUser") || "{}"));
    } catch {}
    try {
      const origin = window.location.origin;
      const isLocal =
        window.location.hostname === "localhost" ||
        window.location.hostname === "127.0.0.1";
      const savedSite = (localStorage.getItem("prospect_voucher_site_url") || "").trim();
      const isOldPlaceholder = /^https?:\/\/(www\.)?prospecton\.com(\.br)?\/?$/i.test(savedSite);
      if (!savedSite || (isLocal && isOldPlaceholder)) {
        setPublicSiteUrl(origin);
        localStorage.setItem("prospect_voucher_site_url", origin);
      } else {
        setPublicSiteUrl(savedSite);
      }
    } catch {}
    loadOverview();
  }, []);

  useEffect(() => {
    if (activeTab !== "vouchers") return;
    const el = previewWrapRef.current;
    if (!el) return;

    const updateScale = () => {
      const w = el.clientWidth;
      if (w > 0) {
        const maxH = voucherFormat === "story" ? 540 : 470;
        setPreviewScale(Math.min(1, w / dims.width, maxH / dims.height));
      }
    };

    updateScale();
    if (typeof ResizeObserver === "undefined") return;
    const ro = new ResizeObserver(updateScale);
    ro.observe(el);
    return () => ro.disconnect();
  }, [activeTab, voucherFormat, dims.width, dims.height]);

  const showNotice = (text: string) => {
    setMsg(text);
    setTimeout(() => setMsg(""), 4500);
  };

  const loadInfra = async (force: boolean = false) => {
    if (!force) {
      const cached = swrGet<InfraTelemetryData>("admin_infra", 60_000);
      if (cached) setInfraData(cached);
    }
    setInfraLoading(true);
    try {
      const res = await api.adminInfraTelemetry(force);
      if (res.ok) {
        const d = await res.json();
        setInfraData(d);
        swrSet("admin_infra", d);
      }
    } catch {
    } finally {
      setInfraLoading(false);
    }
  };

  const loadArchMemory = async (force: boolean = false) => {
    if (!force) {
      const cached = swrGet<ArchitectureMemoryPayload>("admin_arch_memory", 60_000);
      if (cached) setArchMemory(cached);
    }
    setArchMemoryLoading(true);
    try {
      const res = await api.adminArchitectureMemory(force);
      if (res.ok) {
        const d = await res.json();
        setArchMemory(d);
        swrSet("admin_arch_memory", d);
      }
    } catch {
    } finally {
      setArchMemoryLoading(false);
    }
  };

  const loadEmailFunnel = async () => {
    setFunnelLoading(true);
    try {
      const res = await api.getAdminEmailFunnel();
      if (res.ok) {
        const d = await res.json();
        setFunnelData(d);
        const steps = d.steps || [];
        const cur = steps.find((s: any) => s.id === selectedStepId) || steps[0];
        if (cur && !funnelSubject) {
          setSelectedStepId(cur.id);
          setFunnelSubject(cur.subject || "");
          setFunnelBody(cur.body_text || "");
        }
      }
    } catch {
    } finally {
      setFunnelLoading(false);
    }
  };

  const handleSelectFunnelStep = (step: any) => {
    setSelectedStepId(step.id);
    setFunnelSubject(step.subject || "");
    setFunnelBody(step.body_text || "");
  };

  const handleSendFunnelTest = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!testEmailTo.trim() || sendingFunnel) return;
    setSendingFunnel(true);
    setError("");
    try {
      const res = await api.sendAdminFunnelTest({
        step_id: selectedStepId,
        to_email: testEmailTo.trim(),
        recipient_name: currentUser?.name || "Jonatas",
        subject: funnelSubject,
        body_text: funnelBody,
        resend_api_key: resendKeyOverride.trim() || undefined,
      });
      const d = await res.json().catch(() => ({}));
      if (!res.ok) throw new Error(d.detail || "Falha ao enviar e-mail de teste via Resend");
      showNotice(`E-mail de teste enviado para ${d.to} (Resend ID: ${d.resend_id})!`);
      loadEmailFunnel();
    } catch (err: any) {
      setError(err?.message || "Erro ao enviar e-mail via Resend");
    } finally {
      setSendingFunnel(false);
    }
  };

  const handleRunFunnelBatch = async () => {
    if (sendingFunnel) return;
    setSendingFunnel(true);
    setError("");
    try {
      const res = await api.runAdminFunnelStep({
        step_id: selectedStepId,
        subject: funnelSubject,
        body_text: funnelBody,
        resend_api_key: resendKeyOverride.trim() || undefined,
      });
      const d = await res.json().catch(() => ({}));
      if (!res.ok) throw new Error(d.detail || "Falha ao disparar etapa do funil");
      showNotice(`Funil disparado: ${d.sent_count} enviado(s), ${d.error_count} erro(s).`);
      loadEmailFunnel();
    } catch (err: any) {
      setError(err?.message || "Erro ao disparar funil");
    } finally {
      setSendingFunnel(false);
    }
  };

  const loadOverview = async (force: boolean = false) => {
    const cached = !force ? swrGet<any>("admin_overview", 60_000) : null;
    if (cached) {
      setData(cached);
      setLoading(false);
    } else {
      setLoading(true);
    }
    setError("");
    try {
      const res = await api.adminOverview(force);
      if (!res.ok) {
        const e = await res.json().catch(() => ({}));
        throw new Error(e.detail || "Sem permissão administrativa");
      }
      const fresh = await res.json();
      setData(fresh);
      swrSet("admin_overview", fresh);
    } catch (err: any) {
      if (!cached) setError(err.message || "Erro ao carregar Painel Admin");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    if (activeTab === "infra" && !infraData && !infraLoading) {
      loadInfra(false);
    } else if (activeTab === "memory" && !archMemory && !archMemoryLoading) {
      loadArchMemory(false);
    } else if (activeTab === "emails" && !funnelData && !funnelLoading) {
      loadEmailFunnel();
    }
  }, [activeTab]);

  const buildAutoVoucherCode = (name = "") => {
    const base = name
      .trim()
      .toUpperCase()
      .replace(/[^A-Z0-9]+/g, "")
      .slice(0, 6);
    const suffix = Math.random().toString(36).substring(2, 6).toUpperCase();
    return `PROSPECT-${base ? `${base}-` : ""}${suffix}`;
  };

  const generateVoucherCode = () => {
    setVoucherCode(buildAutoVoucherCode(recipientName));
  };

  const handleCreateVoucher = async (e: React.FormEvent) => {
    e.preventDefault();
    const finalCode = voucherCode.trim().toUpperCase() || buildAutoVoucherCode(recipientName);
    if (!voucherCode.trim()) setVoucherCode(finalCode);
    setCreatingVoucher(true);
    setError("");
    try {
      const res = await api.adminCreateVoucher({
        code: finalCode,
        recipient_name: recipientName.trim(),
        days_valid: parseInt(daysValid, 10) || 7,
        max_uses: parseInt(maxUses, 10) || 1,
        promo_copy: promoCopy.trim(),
      });
      if (!res.ok) {
        const err = await res.json().catch(() => ({}));
        throw new Error(err.detail || "Erro ao criar voucher");
      }
      await loadOverview();
      const copied = await copyCurrentArtToClipboard();
      showNotice(
        copied
          ? `Voucher ${finalCode} liberado e arte PNG copiada! Clique em Enviar no WhatsApp Web.`
          : `Voucher ${finalCode} criado (${daysValid} dias gratuitos).`
      );
    } catch (err: any) {
      setError(err.message || "Erro ao criar voucher");
    } finally {
      setCreatingVoucher(false);
    }
  };

  const getNormalizedSiteBase = () => {
    let base = (publicSiteUrl || "").trim().replace(/\/+$/, "");
    if (!base) {
      base = typeof window !== "undefined" ? window.location.origin : "http://localhost:3000";
    }
    if (!base.startsWith("http://") && !base.startsWith("https://")) {
      base = `https://${base}`;
    }
    return base;
  };

  const getVoucherLink = (code: string, name?: string, days?: number) => {
    const base = getNormalizedSiteBase();
    const q = new URLSearchParams({ voucher: code });
    if (name && name.trim()) q.set("convidado", name.trim());
    if (days && days > 0) q.set("dias", String(days));
    return `${base}/convite?${q.toString()}`;
  };

  const handleCopyVoucherLink = (code: string, name?: string, days?: number) => {
    navigator.clipboard.writeText(getVoucherLink(code, name, days));
    setCopiedCode(code);
    setTimeout(() => setCopiedCode(""), 3000);
  };

  const captureVoucherCanvas = async () => {
    if (!voucherCardRef.current) return null;
    if (typeof document !== "undefined" && (document as any).fonts?.ready) {
      await (document as any).fonts.ready;
    }
    const imgs = Array.from(voucherCardRef.current.querySelectorAll("img"));
    await Promise.all(
      imgs.map(
        (img) =>
          new Promise<void>((resolve) => {
            if (img.complete && img.naturalWidth > 0) {
              if (typeof img.decode === "function") {
                img.decode().then(() => resolve()).catch(() => resolve());
              } else {
                resolve();
              }
              return;
            }
            img.addEventListener("load", () => resolve(), { once: true });
            img.addEventListener("error", () => resolve(), { once: true });
          })
      )
    );
    const { default: html2canvas } = await import("html2canvas");
    return html2canvas(voucherCardRef.current, {
      scale: 2,
      useCORS: true,
      backgroundColor: null,
      width: dims.width,
      height: dims.height,
      windowWidth: dims.width,
      windowHeight: dims.height,
    });
  };

  const copyCurrentArtToClipboard = async (): Promise<boolean> => {
    try {
      const canvas = await captureVoucherCanvas();
      if (!canvas) return false;
      const blob = await new Promise<Blob | null>((resolve) =>
        canvas.toBlob(resolve, "image/png")
      );
      if (!blob) return false;
      if (
        typeof navigator !== "undefined" &&
        navigator.clipboard?.write &&
        typeof ClipboardItem !== "undefined"
      ) {
        await navigator.clipboard.write([
          new ClipboardItem({ "image/png": blob }),
        ]);
        return true;
      }
      return false;
    } catch {
      return false;
    }
  };

  const buildWhatsAppText = (
    code: string,
    name = "",
    days = 7,
    customCopy = ""
  ) => {
    const finalCode = code.trim().toUpperCase() || "PROSPECT-7DIAS";
    const link = getVoucherLink(finalCode, name, days);
    const greeting = name ? `Olá, ${name}! ` : "Olá! ";
    const body =
      customCopy ||
      `Separei um convite promocional exclusivo do Prospect-On com ${days} dias gratuitos de acesso completo para sua empresa disputar licitações no PNCP com IA.`;
    const benefitLabel = days >= 365 ? "1 ano gratuito (acesso completo)" : `${days} dias gratuitos (acesso completo)`;
    return {
      finalCode,
      link,
      fullText: [
        `${greeting}${body}`,
        "",
        `Código promocional: *${finalCode}*`,
        `Benefício: *${benefitLabel}*`,
        "",
        "Acesse o site pelo link abaixo e ative seu convite:",
        link,
      ].join("\n"),
    };
  };

  const handleCopyWhatsAppText = async () => {
    const finalCode =
      voucherCode.trim().toUpperCase() || buildAutoVoucherCode(recipientName);
    if (!voucherCode.trim()) setVoucherCode(finalCode);
    const { fullText } = buildWhatsAppText(
      finalCode,
      recipientName.trim(),
      parseInt(daysValid, 10) || 7,
      promoCopy.trim()
    );
    try {
      await navigator.clipboard.writeText(fullText);
      showNotice("Texto + link clicável copiados! Cole como legenda no WhatsApp Web.");
    } catch {
      setError("Não foi possível copiar o texto automaticamente.");
    }
  };

  const handleSendWhatsApp = async (
    code: string,
    name = "",
    days = 7,
    customCopy = ""
  ) => {
    const generatedCode = code.trim().toUpperCase() || buildAutoVoucherCode(name);
    if (!code.trim()) setVoucherCode(generatedCode);

    const { finalCode, link, fullText } = buildWhatsAppText(
      generatedCode,
      name,
      days,
      customCopy
    );

    const isMobile =
      typeof navigator !== "undefined" &&
      /Android|iPhone|iPad|iPod/i.test(navigator.userAgent);

    const exists = (data?.vouchers || []).some(
      (v: any) => String(v.code || "").toUpperCase() === finalCode
    );
    if (!exists) {
      api
        .adminCreateVoucher({
          code: finalCode,
          recipient_name: name.trim(),
          days_valid: days,
          max_uses: parseInt(maxUses, 10) || 1,
          promo_copy: customCopy.trim(),
        })
        .then((res) => {
          if (res.ok) loadOverview();
        })
        .catch(() => {});
    }

    // No celular: tenta compartilhar o arquivo PNG real + texto via Web Share API
    if (isMobile && typeof navigator !== "undefined" && typeof navigator.share === "function") {
      try {
        const canvas = await captureVoucherCanvas();
        if (canvas) {
          const blob = await new Promise<Blob | null>((resolve) =>
            canvas.toBlob(resolve, "image/png")
          );
          if (blob) {
            const file = new File(
              [blob],
              `voucher-${finalCode.toLowerCase()}.png`,
              { type: "image/png" }
            );
            if (navigator.canShare?.({ files: [file] })) {
              await navigator.share({
                files: [file],
                title: `Convite Prospect-On · ${finalCode}`,
                text: fullText,
              });
              showNotice("Convite + imagem compartilhados com o WhatsApp!");
              return;
            }
          }
        }
      } catch {
        // Segue para fallback wa.me se usuário cancelar ou navegador bloquear
      }
    }

    const url = isMobile
      ? `https://wa.me/?text=${encodeURIComponent(fullText)}`
      : `https://web.whatsapp.com/send?text=${encodeURIComponent(fullText)}`;

    // Abre/reutiliza aba de forma síncrona no clique para não ser bloqueado pelo navegador
    const waWin = window.open("", "prospect_whatsapp_web");

    const imageCopied = await copyCurrentArtToClipboard();

    if (waWin) {
      waWin.location.href = url;
      waWin.focus();
    } else {
      const a = document.createElement("a");
      a.href = url;
      a.target = "prospect_whatsapp_web";
      a.rel = "noopener noreferrer";
      document.body.appendChild(a);
      a.click();
      document.body.removeChild(a);
    }

    showNotice(
      imageCopied
        ? `WhatsApp Web aberto com o texto + link na caixa e a arte copiada! NÃO aperte Enter antes: dê Ctrl+V primeiro para enviar imagem + texto + link em UMA única mensagem (${link}).`
        : `WhatsApp Web aberto com o texto e o link (${link}). Copie ou baixe a imagem no Estúdio para anexar antes de enviar.`
    );
  };

  const handleCopyVoucherImage = async () => {
    if (!voucherCardRef.current || copyingImage) return;
    setCopyingImage(true);
    try {
      const copied = await copyCurrentArtToClipboard();
      if (copied) {
        showNotice("Imagem copiada! Dê Ctrl+V direto no WhatsApp Web.");
      } else {
        const canvas = await captureVoucherCanvas();
        if (!canvas) return;
        const url = canvas.toDataURL("image/png");
        const a = document.createElement("a");
        a.href = url;
        a.download = `voucher-${(voucherCode || "prospect-on").toLowerCase()}-${voucherFormat}-${voucherTheme}.png`;
        a.click();
        showNotice("Clipboard indisponível neste navegador — arte PNG baixada.");
      }
    } catch (e) {
      console.error(e);
      setError("Não foi possível copiar a imagem. Use Baixar PNG.");
    } finally {
      setCopyingImage(false);
    }
  };

  const handleDownloadVoucherPng = async () => {
    if (!voucherCardRef.current || downloadingPng) return;
    setDownloadingPng(true);
    try {
      const canvas = await captureVoucherCanvas();
      if (!canvas) return;
      const url = canvas.toDataURL("image/png");
      const a = document.createElement("a");
      a.href = url;
      a.download = `voucher-${(voucherCode || "prospect-on").toLowerCase()}-${voucherFormat}-${voucherTheme}.png`;
      a.click();
      showNotice("Arte PNG em alta resolução baixada!");
    } catch (e) {
      console.error(e);
      setError("Não foi possível exportar a arte PNG.");
    } finally {
      setDownloadingPng(false);
    }
  };

  const handleToggleVoucher = async (code: string) => {
    const res = await api.adminToggleVoucher(code);
    if (res.ok) {
      await loadOverview();
      showNotice(`Status do voucher ${code} atualizado`);
    }
  };

  const handleDeleteVoucher = async (code: string) => {
    if (!confirm(`Excluir o voucher ${code}?`)) return;
    const res = await api.adminDeleteVoucher(code);
    if (res.ok) {
      await loadOverview();
      showNotice(`Voucher ${code} removido`);
    }
  };

  const generateTempPassword = () => {
    const chars = "ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnpqrstuvwxyz23456789";
    const arr = new Uint32Array(6);
    if (typeof window !== "undefined" && window.crypto?.getRandomValues) {
      window.crypto.getRandomValues(arr);
    } else {
      for (let i = 0; i < arr.length; i++) arr[i] = Math.floor(Math.random() * 100000);
    }
    let suffix = "";
    for (let i = 0; i < arr.length; i++) {
      suffix += chars[arr[i] % chars.length];
    }
    return `Pr0sp-${suffix}`;
  };

  const buildResetAccessMessage = (acc: { name: string; email: string; password: string }) =>
    `Olá${acc.name ? `, ${acc.name}` : ""}! Sua nova senha temporária de acesso ao Prospect-On foi gerada:\n\n` +
    `Acesso: https://prospect-on.com/login\n` +
    `E-mail: ${acc.email}\n` +
    `Senha temporária: ${acc.password}\n\n` +
    `Recomendamos alterar sua senha em "Minha conta" após entrar.`;

  const handleResetPassword = async (u: any) => {
    const pwd = newPass.trim();
    if (!pwd || resetSaving) return;
    setResetSaving(true);
    try {
      const res = await api.adminResetPassword(u.id, pwd, resetSendEmail);
      const d = await res.json().catch(() => ({}));
      if (res.ok) {
        const emailSent = Boolean(d.email_sent);
        showNotice(
          emailSent
            ? `Senha de ${u.name || u.email} redefinida e enviada por e-mail!`
            : `Senha de ${u.name || u.email} redefinida com sucesso.`
        );
        setLastResetAccess({
          name: u.name || "",
          email: u.email || "",
          phone: u.phone || "",
          password: pwd,
          emailSent,
        });
        setCopiedResetAccess(false);
        setResetUserId(null);
        setNewPass("");
        loadOverview(true);
      } else {
        setError(d.detail || "Não foi possível redefinir a senha");
      }
    } finally {
      setResetSaving(false);
    }
  };

  const handleExtendDays = async (uid: number, days: number) => {
    const res = await api.adminUpdateUserAccess(uid, { extend_days: days });
    if (res.ok) {
      showNotice(`+${days} dias liberados para o usuário #${uid}`);
      loadOverview();
    }
  };

  const handleToggleBlock = async (u: any) => {
    const res = await api.adminUpdateUserAccess(u.id, { blocked: !u.blocked });
    if (res.ok) {
      showNotice(
        !u.blocked
          ? `Usuário ${u.email} bloqueado`
          : `Usuário ${u.email} desbloqueado`
      );
      loadOverview();
    }
  };

  const handleOpenActivity = async (u: any) => {
    setActivityModal({ open: true, user: u, logs: [], loading: true });
    try {
      const res = await api.adminGetUserActivity(u.id);
      const d = res.ok ? await res.json() : { items: [] };
      setActivityModal({
        open: true,
        user: u,
        logs: d.items || [],
        loading: false,
      });
    } catch {
      setActivityModal({ open: true, user: u, logs: [], loading: false });
    }
  };

  const handleDeleteUser = async (uid: number, email: string) => {
    if (uid === currentUser?.id) return;
    if (!confirm(`Remover o usuário ${email}?`)) return;
    const res = await api.adminDeleteUser(uid);
    if (res.ok) {
      showNotice(`Usuário ${email} removido`);
      loadOverview();
    }
  };

  const handleCreateUser = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!newName.trim() || !newEmail.trim() || !newUserPass.trim()) return;
    setCreating(true);
    setError("");
    try {
      const res = await fetch(`${BACKEND}/api/admin/users`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          "X-User-Id": String(currentUser?.id || ""),
        },
        body: JSON.stringify({
          name: newName.trim(),
          email: newEmail.trim().toLowerCase(),
          password: newUserPass.trim(),
          role: newRole,
          phone: "",
          document: "",
        }),
      });
      if (!res.ok) {
        const err = await res.json().catch(() => ({}));
        throw new Error(err.detail || "Erro ao criar usuário");
      }
      showNotice(`Usuário ${newEmail} criado com sucesso`);
      setNewName("");
      setNewEmail("");
      setNewUserPass("");
      setNewRole("user");
      setShowCreate(false);
      loadOverview();
    } catch (err: any) {
      setError(err.message || "Erro ao criar usuário");
    } finally {
      setCreating(false);
    }
  };

  const exportUsersCsv = () => {
    const users = data?.users || [];
    if (!users.length) return;
    const header =
      "ID;Nome;Email;Plano;Voucher;DiasRestantes;UltimoAcesso;Logins;TrocaSenha;Bloqueado;Buscas;Salvas";
    const rows = users.map(
      (u: any) =>
        `${u.id};"${u.name}";${u.email};${u.plan_tier};${u.voucher_code || ""};${
          u.days_remaining ?? ""
        };${u.last_login_at || ""};${u.login_count || 0};${
          u.password_changed_at || ""
        };${u.blocked ? "SIM" : "NAO"};${u.searches_count};${u.saved_count}`
    );
    const csv = "\ufeff" + [header, ...rows].join("\n");
    const blob = new Blob([csv], { type: "text/csv;charset=utf-8;" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = `prospect-on-usuarios-auditoria-${new Date()
      .toISOString()
      .slice(0, 10)}.csv`;
    a.click();
    URL.revokeObjectURL(url);
  };

  const filteredUsers = (data?.users || []).filter((u: any) => {
    if (!searchFilter.trim()) return true;
    const q = searchFilter.toLowerCase();
    return (
      (u.name || "").toLowerCase().includes(q) ||
      (u.email || "").toLowerCase().includes(q) ||
      (u.voucher_code || "").toLowerCase().includes(q) ||
      (u.company_name || "").toLowerCase().includes(q)
    );
  });

  const vouchers = data?.vouchers || [];
  const recentActivity = data?.recent_activity || [];

  return (
    <div className="max-w-[1440px] w-full min-w-0 mx-auto space-y-6 pb-12 overflow-x-hidden">
      {/* Cabeçalho */}
      <div className="bg-elevated border border-hairline rounded-xl p-4 sm:p-5 flex flex-wrap items-center justify-between gap-4 min-w-0">
        <div>
          <h1 className="text-xl font-semibold text-ink flex items-center gap-2.5">
            <ShieldCheck size={20} strokeWidth={1.5} className="text-brand-ink" />
            <span>Painel administrativo mestre</span>
          </h1>
          <p className="text-xs text-ink-muted mt-1">
            Convites personalizados de 15 dias grátis (planos a partir de R$ 147/mês), auditoria de acessos e saúde da plataforma
          </p>
        </div>

        <div className="flex flex-wrap items-center gap-2">
          <button
            type="button"
            onClick={() => {
              setActiveTab("users");
              setShowCreate((v) => !v);
            }}
            className="h-9 px-3.5 rounded-lg bg-surface hover:bg-canvas border border-hairline text-ink text-xs font-medium inline-flex items-center gap-1.5 cursor-pointer"
          >
            <UserPlus size={15} strokeWidth={1.5} className="text-brand-ink" />
            <span>Novo usuário</span>
          </button>
          <button
            type="button"
            onClick={exportUsersCsv}
            className="h-9 px-3.5 rounded-lg bg-surface hover:bg-canvas border border-hairline text-ink text-xs font-medium inline-flex items-center gap-1.5 cursor-pointer"
          >
            <Download size={15} strokeWidth={1.5} />
            <span>Exportar CSV</span>
          </button>
          <button
            type="button"
            onClick={() => loadOverview(true)}
            className="h-9 px-3.5 rounded-lg bg-brand hover:bg-brand-hover text-white text-xs font-medium inline-flex items-center gap-1.5 cursor-pointer"
          >
            <RefreshCw size={15} strokeWidth={1.5} />
            <span>Atualizar</span>
          </button>
        </div>
      </div>

      {/* Sub-navegação do Painel Admin */}
      <div className="flex items-center gap-2 border-b border-hairline pb-3 overflow-x-auto no-scrollbar">
        {[
          { id: "overview", label: "Visão geral" },
          { id: "infra", label: "Infra & Capacidade (Cloud)" },
          { id: "memory", label: "Memória & Arquitetura" },
          { id: "vouchers", label: `Vouchers 7 dias (${vouchers.length})` },
          { id: "emails", label: "Funil de E-mails (Resend)" },
          {
            id: "users",
            label: `Usuários e auditoria (${data?.users?.length || 0})`,
          },
        ].map((tab) => (
          <button
            key={tab.id}
            type="button"
            onClick={() => setActiveTab(tab.id as AdminTab)}
            className={`h-9 px-3.5 sm:px-4 rounded-lg text-xs font-medium transition-colors cursor-pointer shrink-0 whitespace-nowrap ${
              activeTab === tab.id
                ? "bg-brand text-white"
                : "bg-surface text-ink-secondary hover:text-ink border border-hairline"
            }`}
          >
            {tab.label}
          </button>
        ))}
        <Link
          href="/admin/apresentacoes"
          className="h-9 px-3.5 sm:px-4 rounded-lg text-xs font-semibold transition-colors shrink-0 whitespace-nowrap inline-flex items-center gap-1.5 bg-surface text-brand hover:bg-brand hover:text-white border border-brand/40"
        >
          Apresentações (Prezi Studio) ↗
        </Link>
      </div>

      {msg && (
        <div className="p-3 rounded-lg bg-[var(--status-success-bg)] border border-hairline text-[var(--status-success)] text-xs font-medium flex items-center gap-2">
          <CheckCircle2 size={15} strokeWidth={1.5} />
          <span>{msg}</span>
        </div>
      )}

      {error && (
        <div className="p-3 rounded-lg bg-[var(--status-danger-bg)] border border-hairline text-[var(--status-danger)] text-xs font-medium flex items-center gap-2">
          <AlertTriangle size={15} strokeWidth={1.5} />
          <span>{error}</span>
        </div>
      )}

      {loading && !data ? (
        <div className="py-12 text-center text-xs text-ink-muted">
          Carregando telemetria administrativa...
        </div>
      ) : (
        <>
          {/* ABA 1 — VISÃO GERAL */}
          {activeTab === "overview" && data && (
            <div className="space-y-6">
              {/* Semáforo de Saúde & Segurança em Tempo Real */}
              <AdminHealthTrafficLight />

              <div className="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-6 gap-3">
                <div className="bg-elevated border border-hairline rounded-xl p-4">
                  <p className="text-xs text-ink-muted">Usuários</p>
                  <p className="text-2xl font-semibold text-ink tabular-nums mt-1">
                    {data.stats.total_users}
                  </p>
                </div>
                <div className="bg-elevated border border-hairline rounded-xl p-4">
                  <p className="text-xs text-ink-muted">Vouchers ativos</p>
                  <p className="text-2xl font-semibold text-brand-ink tabular-nums mt-1">
                    {vouchers.filter((v: any) => v.active).length}
                  </p>
                </div>
                <div className="bg-elevated border border-hairline rounded-xl p-4">
                  <p className="text-xs text-ink-muted">Buscas PNCP</p>
                  <p className="text-2xl font-semibold text-ink tabular-nums mt-1">
                    {data.stats.total_searches}
                  </p>
                </div>
                <div className="bg-elevated border border-hairline rounded-xl p-4">
                  <p className="text-xs text-ink-muted">Salvas na planilha</p>
                  <p className="text-2xl font-semibold text-ink tabular-nums mt-1">
                    {data.stats.total_saved}
                  </p>
                </div>
                <div className="bg-elevated border border-hairline rounded-xl p-4">
                  <p className="text-xs text-ink-muted">Dossiês A4</p>
                  <p className="text-2xl font-semibold text-ink tabular-nums mt-1">
                    {data.stats.total_dossiers}
                  </p>
                </div>
                <div className="bg-elevated border border-hairline rounded-xl p-4">
                  <p className="text-xs text-ink-muted">Banco ativo</p>
                  <p className="text-xs font-medium text-[var(--status-success)] mt-1.5">
                    {data.system.database}
                  </p>
                  <p className="text-[11px] text-ink-muted mt-0.5">
                    IA {data.system.deepseek_configured ? "Ativa" : "Fallback"}
                  </p>
                </div>
              </div>

              <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 min-w-0">
                <div className="bg-elevated border border-hairline rounded-xl p-4 sm:p-5 space-y-3 min-w-0">
                  <h2 className="text-sm font-semibold text-ink flex items-center gap-2">
                    <History size={16} strokeWidth={1.5} className="text-brand-ink" />
                    <span>Auditoria recente (acessos, senhas e vouchers)</span>
                  </h2>
                  <div className="divide-y divide-hairline max-h-80 overflow-y-auto">
                    {recentActivity.map((act: any) => (
                      <div
                        key={act.id}
                        className="py-2.5 flex items-start justify-between gap-3 text-xs"
                      >
                        <div className="min-w-0">
                          <p className="font-medium text-ink truncate">
                            {act.user_email || `Usuário #${act.user_id}`}
                          </p>
                          <p className="text-ink-muted truncate">
                            {act.event_type} · {act.details}
                          </p>
                        </div>
                        <span className="text-[11px] font-mono tabular-nums text-ink-muted shrink-0">
                          {formatDateBr(act.created_at)}
                        </span>
                      </div>
                    ))}
                    {recentActivity.length === 0 && (
                      <p className="py-6 text-center text-xs text-ink-muted">
                        Nenhum evento registrado ainda
                      </p>
                    )}
                  </div>
                </div>

                <div className="bg-elevated border border-hairline rounded-xl p-4 sm:p-5 space-y-3 min-w-0">
                  <h2 className="text-sm font-semibold text-ink flex items-center gap-2">
                    <Activity size={16} strokeWidth={1.5} className="text-brand-ink" />
                    <span>Últimas buscas PNCP na plataforma</span>
                  </h2>
                  <div className="divide-y divide-hairline max-h-80 overflow-y-auto">
                    {(data.recent_searches || []).map((s: any) => (
                      <div
                        key={s.id}
                        className="py-2.5 flex items-center justify-between gap-2 text-xs"
                      >
                        <span className="text-ink-secondary truncate">
                          <strong className="font-medium text-ink">
                            {s.query || "Geral"}
                          </strong>{" "}
                          · {s.uf}
                          {s.city ? `/${s.city}` : ""} · por {s.user_email}
                        </span>
                        <span className="px-2 py-0.5 rounded-md bg-surface border border-hairline text-[11px] font-mono tabular-nums text-ink shrink-0">
                          {s.total_found} editais
                        </span>
                      </div>
                    ))}
                  </div>
                </div>
              </div>
            </div>
          )}

          {/* ABA 2 — INFRAESTRUTURA & CAPACIDADE */}
          {activeTab === "infra" && (
            <InfraCapacityPanel
              telemetry={infraData}
              loading={infraLoading}
              onRefresh={() => loadInfra(true)}
            />
          )}

          {/* ABA 2.5 — MEMÓRIA & ARQUITETURA (CODEBASE MEMORY + TURSO) */}
          {activeTab === "memory" && (
            <AdminMemoryGraphPanel
              data={archMemory}
              loading={archMemoryLoading}
              onRefresh={() => loadArchMemory(true)}
            />
          )}

          {/* ABA 3 — VOUCHERS PROMOCIONAIS DE 7 DIAS */}
          {activeTab === "vouchers" && (
            <div className="space-y-6 min-w-0">
              <div className="grid grid-cols-1 lg:grid-cols-12 gap-6 items-start min-w-0">
                {/* Formulário de criação */}
                <form
                  onSubmit={handleCreateVoucher}
                  className="lg:col-span-5 bg-elevated border border-hairline rounded-xl p-4 sm:p-5 space-y-4 min-w-0"
                >
                  <div className="space-y-0.5">
                    <h2 className="text-base font-semibold text-ink flex items-center gap-2">
                      <Ticket size={17} strokeWidth={1.5} className="text-brand-ink" />
                      <span>Criar voucher promocional gratuito</span>
                    </h2>
                    <p className="text-xs text-ink-muted">
                      Gere o convite com branding Prospect-On, baixe a arte ou envie direto pelo WhatsApp
                    </p>
                  </div>

                  <div className="space-y-3">
                    <div className="space-y-1">
                      <label className="text-xs font-medium text-ink-secondary">
                        Nome do convidado / empresa
                      </label>
                      <input
                        value={recipientName}
                        onChange={(e) => setRecipientName(e.target.value)}
                        placeholder="Ex: Construtora Alfa / Carlos"
                        className="w-full h-10 px-3 rounded-lg bg-canvas border border-hairline-strong text-xs text-ink outline-none focus:border-brand"
                      />
                    </div>

                    <div className="space-y-1">
                      <label className="text-xs font-medium text-ink-secondary">
                        Código do voucher
                      </label>
                      <div className="flex gap-2">
                        <input
                          value={voucherCode}
                          onChange={(e) =>
                            setVoucherCode(e.target.value.toUpperCase())
                          }
                          placeholder="PROSPECT-7DIAS (ou gere automático)"
                          className="min-w-0 flex-1 h-10 px-3 rounded-lg bg-canvas border border-hairline-strong text-xs font-mono text-ink outline-none focus:border-brand"
                        />
                        <button
                          type="button"
                          onClick={generateVoucherCode}
                          className="shrink-0 h-10 px-4 rounded-lg bg-surface hover:bg-canvas border border-hairline text-xs font-medium text-ink cursor-pointer"
                        >
                          Gerar
                        </button>
                      </div>
                    </div>

                    <div className="space-y-1">
                      <label className="text-xs font-medium text-ink-secondary">
                        Link base do site (local ou produção)
                      </label>
                      <div className="flex gap-2">
                        <input
                          value={publicSiteUrl}
                          onChange={(e) => {
                            const val = e.target.value;
                            setPublicSiteUrl(val);
                            try {
                              localStorage.setItem("prospect_voucher_site_url", val.trim());
                            } catch {}
                          }}
                          placeholder="http://localhost:3000"
                          className="min-w-0 flex-1 h-9 px-3 rounded-lg bg-canvas border border-hairline-strong text-xs font-mono text-ink outline-none focus:border-brand"
                        />
                        <button
                          type="button"
                          onClick={() => {
                            const orig = window.location.origin;
                            setPublicSiteUrl(orig);
                            try {
                              localStorage.setItem("prospect_voucher_site_url", orig);
                            } catch {}
                          }}
                          className="shrink-0 h-9 px-3 rounded-lg bg-surface hover:bg-canvas border border-hairline text-xs font-medium text-ink cursor-pointer"
                        >
                          Usar atual
                        </button>
                      </div>
                      <p className="text-[10px] font-mono text-ink-muted truncate">
                        Link gerado:{" "}
                        {getVoucherLink(
                          voucherCode.trim().toUpperCase() || "PROSPECT-7DIAS",
                          recipientName.trim()
                        )}
                      </p>
                    </div>

                    <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
                      <div className="space-y-1">
                        <label className="text-xs font-medium text-ink-secondary">
                          Período gratuito
                        </label>
                        <select
                          value={daysValid}
                          onChange={(e) => setDaysValid(e.target.value)}
                          className="w-full h-10 px-3 rounded-lg bg-canvas border border-hairline-strong text-xs text-ink outline-none focus:border-brand"
                        >
                          <option value="7">7 dias gratuitos (Padrão)</option>
                          <option value="15">15 dias gratuitos</option>
                          <option value="30">30 dias gratuitos</option>
                          <option value="90">90 dias gratuitos</option>
                          <option value="365">1 ano (365 dias)</option>
                        </select>
                      </div>

                      <div className="space-y-1">
                        <label className="text-xs font-medium text-ink-secondary">
                          Limite de resgates
                        </label>
                        <select
                          value={maxUses}
                          onChange={(e) => setMaxUses(e.target.value)}
                          className="w-full h-10 px-3 rounded-lg bg-canvas border border-hairline-strong text-xs text-ink outline-none focus:border-brand"
                        >
                          <option value="1">1 empresa / pessoa</option>
                          <option value="3">3 cadastros</option>
                          <option value="5">5 cadastros</option>
                          <option value="10">10 cadastros</option>
                          <option value="50">50 cadastros</option>
                          <option value="9999">Campanha aberta (9999)</option>
                        </select>
                      </div>
                    </div>
                  </div>

                  <div className="space-y-1.5">
                    <div className="flex items-center justify-between gap-2">
                      <label className="text-xs font-medium text-ink-secondary">
                        Copy promocional para licitações
                      </label>
                      <div className="flex gap-1.5">
                        {[0, 1, 2].map((i) => (
                          <button
                            key={i}
                            type="button"
                            onClick={() => {
                              setPromoCopyIdx(i);
                              const d = parseInt(daysValid, 10) || 7;
                              setPromoCopy(buildPromoCopyPresets(d)[i]);
                            }}
                            className={`px-2 py-0.5 rounded border text-[11px] cursor-pointer ${
                              promoCopyIdx === i
                                ? "bg-brand/15 border-brand text-brand-ink font-medium"
                                : "bg-surface border-hairline text-ink-secondary hover:text-ink"
                            }`}
                          >
                            Modelo {i + 1}
                          </button>
                        ))}
                      </div>
                    </div>
                    <textarea
                      rows={3}
                      value={promoCopy}
                      onChange={(e) => {
                        setPromoCopyIdx(null);
                        setPromoCopy(e.target.value);
                      }}
                      className="w-full p-3 rounded-lg bg-canvas border border-hairline-strong text-xs text-ink leading-relaxed outline-none focus:border-brand resize-none"
                    />
                  </div>

                  <div className="flex flex-wrap items-center justify-end gap-2">
                    <button
                      type="submit"
                      disabled={creatingVoucher}
                      className="h-10 px-5 rounded-lg bg-brand hover:bg-brand-hover text-white text-xs font-medium inline-flex items-center gap-2 cursor-pointer disabled:opacity-50"
                    >
                      <Ticket size={15} strokeWidth={1.5} />
                      <span>
                        {creatingVoucher
                          ? "Salvando..."
                          : "Criar e liberar voucher"}
                      </span>
                    </button>
                  </div>
                </form>

                {/* Estúdio do Convite — Preview WhatsApp Quadrado (1:1) / Stories (9:16) */}
                <div className="lg:col-span-7 bg-elevated border border-hairline rounded-xl p-5 space-y-4">
                  <div className="flex flex-wrap items-center justify-between gap-2.5">
                    <div className="flex items-center gap-2">
                      <span className="text-sm font-semibold text-ink">
                        Estúdio do Convite
                      </span>
                      <span className="px-2 py-0.5 rounded-md bg-surface border border-hairline text-[10px] font-mono text-ink-muted">
                        {voucherFormat === "square" ? "1:1 Feed" : "9:16 Stories"} · PNG HD
                      </span>
                    </div>

                    <div className="flex flex-wrap items-center gap-2">
                      {/* Seletor de Formato */}
                      <div className="inline-flex items-center gap-1 p-1 rounded-lg bg-canvas border border-hairline">
                        <button
                          type="button"
                          onClick={() => setVoucherFormat("square")}
                          className={`h-7 px-2.5 rounded-md text-[11px] font-medium transition-colors cursor-pointer ${
                            voucherFormat === "square"
                              ? "bg-brand text-white"
                              : "text-ink-secondary hover:text-ink"
                          }`}
                        >
                          Quadrado 1:1
                        </button>
                        <button
                          type="button"
                          onClick={() => setVoucherFormat("story")}
                          className={`h-7 px-2.5 rounded-md text-[11px] font-medium transition-colors cursor-pointer ${
                            voucherFormat === "story"
                              ? "bg-brand text-white"
                              : "text-ink-secondary hover:text-ink"
                          }`}
                        >
                          Stories 9:16
                        </button>
                      </div>

                      {/* Seletor Claro / Dark VIP */}
                      <div className="inline-flex items-center gap-1 p-1 rounded-lg bg-canvas border border-hairline">
                        <button
                          type="button"
                          onClick={() => setVoucherTheme("light")}
                          className={`h-7 px-2.5 rounded-md text-[11px] font-medium inline-flex items-center gap-1.5 transition-colors cursor-pointer ${
                            voucherTheme === "light"
                              ? "bg-brand text-white"
                              : "text-ink-secondary hover:text-ink"
                          }`}
                        >
                          <Sun size={13} strokeWidth={1.7} />
                          <span>Claro</span>
                        </button>
                        <button
                          type="button"
                          onClick={() => setVoucherTheme("dark")}
                          className={`h-7 px-2.5 rounded-md text-[11px] font-medium inline-flex items-center gap-1.5 transition-colors cursor-pointer ${
                            voucherTheme === "dark"
                              ? "bg-brand text-white"
                              : "text-ink-secondary hover:text-ink"
                          }`}
                        >
                          <Moon size={13} strokeWidth={1.7} />
                          <span>Dark VIP</span>
                        </button>
                      </div>
                    </div>
                  </div>

                  {/* Preview responsivo em tempo real centralizado */}
                  <div
                    ref={previewWrapRef}
                    className="w-full py-3 rounded-2xl bg-canvas border border-hairline flex items-center justify-center overflow-hidden"
                  >
                    <div
                      className="relative overflow-hidden rounded-2xl shadow-xl"
                      style={{
                        width: Math.round(dims.width * previewScale),
                        height: Math.round(dims.height * previewScale),
                      }}
                    >
                      <div
                        style={{
                          width: dims.width,
                          height: dims.height,
                          transform: `scale(${previewScale})`,
                          transformOrigin: "top left",
                        }}
                      >
                        <VoucherCardBanner
                          recipientName={recipientName}
                          voucherCode={voucherCode}
                          daysValid={daysValid}
                          promoCopy={promoCopy}
                          variant={voucherTheme}
                          format={voucherFormat}
                        />
                      </div>
                    </div>
                  </div>

                  {/* Nó off-screen sem scale CSS para captura PNG HD 2x */}
                  <div
                    aria-hidden="true"
                    style={{
                      position: "fixed",
                      left: -10000,
                      top: 0,
                      width: dims.width,
                      height: dims.height,
                      pointerEvents: "none",
                      zIndex: -1,
                    }}
                  >
                    <div
                      ref={voucherCardRef}
                      style={{ width: dims.width, height: dims.height }}
                    >
                      <VoucherCardBanner
                        recipientName={recipientName}
                        voucherCode={voucherCode}
                        daysValid={daysValid}
                        promoCopy={promoCopy}
                        variant={voucherTheme}
                        format={voucherFormat}
                      />
                    </div>
                  </div>

                  <div className="space-y-2">
                    <div className="grid grid-cols-2 sm:grid-cols-4 gap-2">
                      <button
                        type="button"
                        disabled={copyingImage}
                        onClick={handleCopyVoucherImage}
                        className="h-10 px-2.5 rounded-lg bg-surface hover:bg-canvas border border-hairline text-xs font-medium text-ink inline-flex items-center justify-center gap-1.5 cursor-pointer disabled:opacity-60"
                      >
                        <Copy size={14} strokeWidth={1.5} className="text-brand-ink" />
                        <span>
                          {copyingImage ? "Copiando..." : "Copiar imagem"}
                        </span>
                      </button>
                      <button
                        type="button"
                        onClick={handleCopyWhatsAppText}
                        className="h-10 px-2.5 rounded-lg bg-surface hover:bg-canvas border border-hairline text-xs font-medium text-ink inline-flex items-center justify-center gap-1.5 cursor-pointer"
                      >
                        <Copy size={14} strokeWidth={1.5} className="text-ink-muted" />
                        <span>Copiar legenda</span>
                      </button>
                      <button
                        type="button"
                        disabled={downloadingPng}
                        onClick={handleDownloadVoucherPng}
                        className="h-10 px-2.5 rounded-lg bg-surface hover:bg-canvas border border-hairline text-xs font-medium text-ink inline-flex items-center justify-center gap-1.5 cursor-pointer disabled:opacity-60"
                      >
                        <ImageDown size={14} strokeWidth={1.5} className="text-brand-ink" />
                        <span>
                          {downloadingPng ? "Gerando..." : "Baixar PNG"}
                        </span>
                      </button>
                      <button
                        type="button"
                        onClick={() =>
                          handleSendWhatsApp(
                            voucherCode,
                            recipientName.trim(),
                            parseInt(daysValid, 10) || 7,
                            promoCopy.trim()
                          )
                        }
                        className="h-10 px-2.5 rounded-lg bg-[var(--status-success-bg)] hover:opacity-95 border border-hairline text-[var(--status-success)] text-xs font-medium inline-flex items-center justify-center gap-1.5 cursor-pointer"
                      >
                        <Send size={14} strokeWidth={1.5} />
                        <span>WhatsApp Web</span>
                      </button>
                    </div>
                    <p className="text-[11px] text-ink-muted text-center leading-relaxed">
                      No WhatsApp Web: clique em <strong>WhatsApp Web</strong> (a arte já vai copiada), dê <kbd className="px-1 py-0.5 rounded bg-surface border border-hairline font-mono text-[10px]">Ctrl+V</kbd> na conversa para abrir a foto, depois clique em <strong>Copiar legenda</strong> e dê <kbd className="px-1 py-0.5 rounded bg-surface border border-hairline font-mono text-[10px]">Ctrl+V</kbd> em <em>&ldquo;Adicione uma legenda&rdquo;</em> para enviar foto + texto + link em 1 só mensagem.
                    </p>
                  </div>
                </div>
              </div>

              {/* Lista de vouchers cadastrados */}
              <div className="bg-elevated border border-hairline rounded-xl p-5 space-y-4">
                <h2 className="text-sm font-semibold text-ink">
                  Vouchers emitidos ({vouchers.length})
                </h2>

                {vouchers.length === 0 ? (
                  <p className="text-xs text-ink-muted py-6 text-center">
                    Nenhum voucher criado ainda. Gere o primeiro acima para enviar por WhatsApp.
                  </p>
                ) : (
                  <div className="overflow-x-auto">
                    <table className="w-full text-left text-xs">
                      <thead className="border-b border-hairline text-ink-muted">
                        <tr>
                          <th className="py-2.5 pr-4 font-medium">Código</th>
                          <th className="py-2.5 pr-4 font-medium">Convidado</th>
                          <th className="py-2.5 pr-4 font-medium">Período</th>
                          <th className="py-2.5 pr-4 font-medium">Resgates</th>
                          <th className="py-2.5 pr-4 font-medium">Status</th>
                          <th className="py-2.5 text-right font-medium">Ações</th>
                        </tr>
                      </thead>
                      <tbody className="divide-y divide-hairline">
                        {vouchers.map((v: any) => (
                          <tr key={v.code}>
                            <td className="py-3 pr-4 font-mono font-medium text-ink">
                              {v.code}
                            </td>
                            <td className="py-3 pr-4 text-ink-secondary">
                              {v.recipient_name || "Aberto"}
                            </td>
                            <td className="py-3 pr-4 tabular-nums text-ink-secondary">
                              {v.days_valid} dias
                            </td>
                            <td className="py-3 pr-4 font-mono tabular-nums text-ink-secondary">
                              {v.used_count}/{v.max_uses}
                            </td>
                            <td className="py-3 pr-4">
                              <span
                                className={`px-2 py-0.5 rounded-md text-[11px] font-medium ${
                                  v.active
                                    ? "bg-[var(--status-success-bg)] text-[var(--status-success)]"
                                    : "bg-surface text-ink-muted"
                                }`}
                              >
                                {v.active ? "Ativo" : "Pausado"}
                              </span>
                            </td>
                            <td className="py-3 text-right">
                              <div className="inline-flex items-center gap-1.5">
                                <button
                                  type="button"
                                  onClick={() => {
                                    setRecipientName(v.recipient_name || "");
                                    setVoucherCode(v.code || "");
                                    setDaysValid(String(v.days_valid || 7));
                                    if (v.promo_copy) setPromoCopy(v.promo_copy);
                                    previewWrapRef.current?.scrollIntoView({
                                      behavior: "smooth",
                                      block: "center",
                                    });
                                  }}
                                  className="h-8 px-2.5 rounded-lg bg-surface border border-hairline text-[11px] text-ink inline-flex items-center gap-1 cursor-pointer hover:border-brand"
                                  title="Carregar arte no estúdio"
                                >
                                  <ImageDown size={13} strokeWidth={1.5} className="text-brand-ink" />
                                  <span>Arte</span>
                                </button>
                                <button
                                  type="button"
                                  onClick={() =>
                                    handleSendWhatsApp(
                                      v.code,
                                      v.recipient_name,
                                      v.days_valid,
                                      v.promo_copy
                                    )
                                  }
                                  className="h-8 px-2.5 rounded-lg bg-[var(--status-success-bg)] text-[var(--status-success)] text-[11px] font-medium inline-flex items-center gap-1 cursor-pointer"
                                  title="Enviar pelo WhatsApp"
                                >
                                  <Send size={13} strokeWidth={1.5} />
                                  <span>WhatsApp</span>
                                </button>
                                <button
                                  type="button"
                                  onClick={() =>
                                    handleCopyVoucherLink(v.code, v.recipient_name, v.days_valid)
                                  }
                                  className="h-8 px-2.5 rounded-lg bg-surface border border-hairline text-[11px] text-ink inline-flex items-center gap-1 cursor-pointer"
                                >
                                  {copiedCode === v.code ? (
                                    <Check size={13} strokeWidth={1.5} />
                                  ) : (
                                    <Copy size={13} strokeWidth={1.5} />
                                  )}
                                  <span>
                                    {copiedCode === v.code ? "Copiado" : "Link"}
                                  </span>
                                </button>
                                <button
                                  type="button"
                                  onClick={() => handleToggleVoucher(v.code)}
                                  className="h-8 px-2.5 rounded-lg bg-surface border border-hairline text-[11px] text-ink-secondary hover:text-ink cursor-pointer"
                                >
                                  {v.active ? "Pausar" : "Ativar"}
                                </button>
                                <button
                                  type="button"
                                  onClick={() => handleDeleteVoucher(v.code)}
                                  className="p-1.5 rounded-lg text-ink-muted hover:text-[var(--status-danger)] cursor-pointer"
                                  title="Excluir voucher"
                                >
                                  <Trash2 size={14} strokeWidth={1.5} />
                                </button>
                              </div>
                            </td>
                          </tr>
                        ))}
                      </tbody>
                    </table>
                  </div>
                )}
              </div>
            </div>
          )}

          {/* ABA 4 — FUNIL DE E-MAILS (RESEND) */}
          {activeTab === "emails" && (
            <div className="space-y-6 min-w-0">
              <div className="bg-elevated border border-hairline rounded-xl p-4 sm:p-5 flex flex-wrap items-center justify-between gap-3">
                <div className="min-w-0">
                  <h2 className="text-base font-semibold text-ink flex items-center gap-2">
                    <Mail size={18} className="text-brand-ink shrink-0" />
                    <span>Funil de E-mails Automático · Resend ({funnelData?.domain || "prospect-on.com"})</span>
                  </h2>
                  <p className="text-xs text-ink-muted mt-0.5">
                    Remetente: <span className="font-mono text-ink-secondary">{funnelData?.from_email || "contato@prospect-on.com"}</span>
                  </p>
                </div>
                <span
                  className={`px-2.5 py-1 rounded-full text-[11px] font-medium shrink-0 ${
                    funnelData?.resend_configured
                      ? "bg-[var(--status-success-bg)] text-[var(--status-success)]"
                      : "bg-amber-500/15 text-amber-500"
                  }`}
                >
                  {funnelData?.resend_configured ? "RESEND_API_KEY ativa" : "Informe a API Key do Resend para testar"}
                </span>
              </div>

              <div className="grid grid-cols-1 lg:grid-cols-12 gap-6 items-start min-w-0">
                {/* Pipeline em 5 Etapas */}
                <div className="lg:col-span-5 bg-elevated border border-hairline rounded-xl p-4 sm:p-5 space-y-3 min-w-0">
                  <div className="flex items-center justify-between">
                    <h3 className="text-sm font-semibold text-ink">Pipeline do Funil (5 Etapas)</h3>
                    <button
                      type="button"
                      onClick={loadEmailFunnel}
                      className="text-xs text-brand-ink hover:underline cursor-pointer"
                    >
                      {funnelLoading ? "Atualizando..." : "Recarregar"}
                    </button>
                  </div>
                  <div className="space-y-2.5">
                    {(funnelData?.steps || []).map((step: any) => {
                      const active = selectedStepId === step.id;
                      return (
                        <button
                          key={step.id}
                          type="button"
                          onClick={() => handleSelectFunnelStep(step)}
                          className={`w-full text-left p-3.5 rounded-xl border transition-all cursor-pointer ${
                            active
                              ? "border-brand bg-brand/10 shadow-sm"
                              : "border-hairline bg-surface hover:border-hairline-strong"
                          }`}
                        >
                          <div className="flex items-center justify-between gap-2">
                            <span className="text-[10px] font-mono font-semibold uppercase tracking-wider text-brand-ink">
                              Etapa {step.order} · {step.delay_label}
                            </span>
                          </div>
                          <p className="text-xs font-semibold text-ink mt-1">{step.title}</p>
                          <p className="text-[11px] text-ink-muted mt-0.5 line-clamp-2">{step.goal}</p>
                        </button>
                      );
                    })}
                  </div>
                </div>

                {/* Editor de Copy + Disparo de Teste e Lote */}
                <div className="lg:col-span-7 space-y-6 min-w-0">
                  <form
                    onSubmit={handleSendFunnelTest}
                    className="bg-elevated border border-hairline rounded-xl p-4 sm:p-5 space-y-4 min-w-0"
                  >
                    <h3 className="text-sm font-semibold text-ink">
                      Copy do E-mail Selecionado
                    </h3>

                    <div className="space-y-1">
                      <label className="text-xs font-medium text-ink-secondary">Assunto do e-mail</label>
                      <input
                        value={funnelSubject}
                        onChange={(e) => setFunnelSubject(e.target.value)}
                        className="w-full h-10 px-3 rounded-lg bg-canvas border border-hairline-strong text-xs text-ink outline-none focus:border-brand"
                      />
                    </div>

                    <div className="space-y-1">
                      <label className="text-xs font-medium text-ink-secondary">
                        Corpo da mensagem (use <span className="font-mono">{"{{nome}}"}</span> para personalizar)
                      </label>
                      <textarea
                        rows={8}
                        value={funnelBody}
                        onChange={(e) => setFunnelBody(e.target.value)}
                        className="w-full p-3 rounded-lg bg-canvas border border-hairline-strong text-xs text-ink leading-relaxed outline-none focus:border-brand"
                      />
                    </div>

                    {!funnelData?.resend_configured && (
                      <div className="space-y-1">
                        <label className="text-xs font-medium text-amber-500">
                          Resend API Key (re_...) para testar agora
                        </label>
                        <input
                          type="password"
                          value={resendKeyOverride}
                          onChange={(e) => setResendKeyOverride(e.target.value)}
                          placeholder="re_xxxxxxxxxxxxxxxxxxxxxxxx"
                          className="w-full h-10 px-3 rounded-lg bg-canvas border border-amber-500/40 text-xs font-mono text-ink outline-none focus:border-brand"
                        />
                      </div>
                    )}

                    <div className="pt-2 border-t border-hairline grid grid-cols-1 sm:grid-cols-12 gap-2.5 items-center">
                      <input
                        type="email"
                        required
                        value={testEmailTo}
                        onChange={(e) => setTestEmailTo(e.target.value)}
                        placeholder="E-mail de teste"
                        className="sm:col-span-5 h-10 px-3 rounded-lg bg-canvas border border-hairline-strong text-xs text-ink outline-none focus:border-brand"
                      />
                      <button
                        type="submit"
                        disabled={sendingFunnel}
                        className="sm:col-span-4 h-10 px-4 rounded-lg bg-brand hover:bg-brand-hover text-white text-xs font-semibold inline-flex items-center justify-center gap-1.5 cursor-pointer disabled:opacity-60"
                      >
                        <Send size={14} />
                        <span>{sendingFunnel ? "Enviando..." : "Enviar teste"}</span>
                      </button>
                      <button
                        type="button"
                        disabled={sendingFunnel}
                        onClick={handleRunFunnelBatch}
                        className="sm:col-span-3 h-10 px-3 rounded-lg bg-surface hover:bg-canvas border border-hairline-strong text-xs font-medium text-ink cursor-pointer disabled:opacity-60"
                        title="Enviar esta etapa para todos os usuários ativos não-admin"
                      >
                        Disparar base
                      </button>
                    </div>
                  </form>

                  {/* Histórico de Disparos do Funil */}
                  <div className="bg-elevated border border-hairline rounded-xl p-4 sm:p-5 space-y-3 min-w-0">
                    <h3 className="text-sm font-semibold text-ink">Histórico de Disparos (Resend)</h3>
                    <div className="divide-y divide-hairline max-h-60 overflow-y-auto">
                      {(funnelData?.logs || []).map((l: any) => (
                        <div key={l.id} className="py-2.5 flex items-start justify-between gap-3 text-xs">
                          <div className="min-w-0">
                            <p className="font-medium text-ink truncate">{l.user_email}</p>
                            <p className="text-ink-muted truncate">{l.details}</p>
                          </div>
                          <span className="text-[11px] font-mono text-ink-muted shrink-0 tabular-nums">
                            {formatDateBr(l.created_at)}
                          </span>
                        </div>
                      ))}
                      {(funnelData?.logs || []).length === 0 && (
                        <p className="py-4 text-center text-xs text-ink-muted">
                          Nenhum disparo registrado ainda.
                        </p>
                      )}
                    </div>
                  </div>
                </div>
              </div>
            </div>
          )}

          {/* ABA 5 — USUÁRIOS & AUDITORIA COMPLETA */}
          {activeTab === "users" && data && (
            <div className="space-y-6">
              {showCreate && (
                <form
                  onSubmit={handleCreateUser}
                  className="bg-elevated border border-hairline rounded-xl p-5 space-y-4"
                >
                  <h2 className="text-sm font-semibold text-ink">
                    Cadastrar novo usuário manualmente
                  </h2>
                  <div className="grid grid-cols-1 sm:grid-cols-4 gap-3">
                    <input
                      value={newName}
                      onChange={(e) => setNewName(e.target.value)}
                      placeholder="Nome completo"
                      required
                      className="h-10 px-3 rounded-lg bg-canvas border border-hairline-strong text-xs text-ink outline-none focus:border-brand"
                    />
                    <input
                      type="email"
                      value={newEmail}
                      onChange={(e) => setNewEmail(e.target.value)}
                      placeholder="E-mail"
                      required
                      className="h-10 px-3 rounded-lg bg-canvas border border-hairline-strong text-xs text-ink outline-none focus:border-brand"
                    />
                    <input
                      type="password"
                      value={newUserPass}
                      onChange={(e) => setNewUserPass(e.target.value)}
                      placeholder="Senha inicial"
                      required
                      className="h-10 px-3 rounded-lg bg-canvas border border-hairline-strong text-xs text-ink outline-none focus:border-brand"
                    />
                    <select
                      value={newRole}
                      onChange={(e) => setNewRole(e.target.value)}
                      className="h-10 px-3 rounded-lg bg-canvas border border-hairline-strong text-xs text-ink outline-none focus:border-brand"
                    >
                      <option value="user">Usuário comum</option>
                      <option value="admin">Administrador</option>
                    </select>
                  </div>
                  <div className="flex justify-end gap-2">
                    <button
                      type="button"
                      onClick={() => setShowCreate(false)}
                      className="h-9 px-3 rounded-lg bg-surface border border-hairline text-xs text-ink cursor-pointer"
                    >
                      Cancelar
                    </button>
                    <button
                      type="submit"
                      disabled={creating}
                      className="h-9 px-4 rounded-lg bg-brand hover:bg-brand-hover text-white text-xs font-medium cursor-pointer"
                    >
                      {creating ? "Criando..." : "Salvar usuário"}
                    </button>
                  </div>
                </form>
              )}

              <div className="bg-elevated border border-hairline rounded-xl p-4 sm:p-5 space-y-4 min-w-0">
                <div className="flex flex-wrap items-center justify-between gap-3">
                  <h2 className="text-sm font-semibold text-ink">
                    Usuários, vouchers resgatados e auditoria ({filteredUsers.length})
                  </h2>
                  <div className="relative w-full sm:w-auto">
                    <Search
                      size={14}
                      strokeWidth={1.5}
                      className="absolute left-3 top-1/2 -translate-y-1/2 text-ink-muted"
                    />
                    <input
                      value={searchFilter}
                      onChange={(e) => setSearchFilter(e.target.value)}
                      placeholder="Buscar por nome, e-mail ou voucher"
                      className="w-full sm:w-64 h-9 pl-9 pr-3 rounded-lg bg-canvas border border-hairline text-xs text-ink placeholder:text-ink-muted outline-none focus:border-brand"
                    />
                  </div>
                </div>

                {/* Cards responsivos no Mobile (sem vazamento horizontal) */}
                <div className="md:hidden space-y-3">
                  {filteredUsers.map((u: any) => {
                    const isMaster =
                      String(u.email || "").toLowerCase() ===
                      "jonatasprojetos2013@gmail.com";
                    const isAdminRow =
                      isMaster ||
                      ["admin", "master", "superadmin"].includes(
                        String(u.role || "").toLowerCase()
                      );
                    return (
                      <div
                        key={`mob-${u.id}`}
                        className="rounded-xl bg-surface border border-hairline p-4 space-y-3 min-w-0"
                      >
                        <div className="flex items-start justify-between gap-2 min-w-0">
                          <div className="min-w-0">
                            <p className="text-sm font-semibold text-ink truncate">
                              #{u.id} · {u.name}
                            </p>
                            <p className="text-xs text-ink-muted truncate">{u.email}</p>
                          </div>
                          <span className="px-2 py-0.5 rounded-md bg-elevated border border-hairline text-[10px] font-medium text-ink shrink-0">
                            {isAdminRow ? "Administrador" : u.plan_tier || "FREE"}
                          </span>
                        </div>

                        <div className="grid grid-cols-2 gap-2 text-[11px] pt-2 border-t border-hairline">
                          <div>
                            <p className="text-ink-muted">Último acesso</p>
                            <p className="font-medium text-ink tabular-nums">
                              {formatDateBr(u.last_login_at)} ({u.login_count || 0}x)
                            </p>
                          </div>
                          <div>
                            <p className="text-ink-muted">Uso individual</p>
                            <p className="font-medium text-ink tabular-nums">
                              {u.searches_count} buscas · {u.saved_count} salvas
                            </p>
                          </div>
                        </div>

                        <div className="flex flex-wrap items-center gap-1.5 pt-2 border-t border-hairline">
                          <button
                            type="button"
                            onClick={() => handleOpenActivity(u)}
                            className="h-8 px-2.5 rounded-lg bg-elevated border border-hairline text-[11px] font-medium text-ink inline-flex items-center gap-1 cursor-pointer"
                          >
                            <History size={13} strokeWidth={1.5} />
                            <span>Atividade individual</span>
                          </button>
                          {!isMaster && (
                            <>
                              <button
                                type="button"
                                onClick={() => handleExtendDays(u.id, 7)}
                                className="h-8 px-2 rounded-lg bg-elevated border border-hairline text-[11px] text-ink cursor-pointer"
                              >
                                +7d
                              </button>
                              <button
                                type="button"
                                onClick={() => handleToggleBlock(u)}
                                className="h-8 px-2 rounded-lg bg-elevated border border-hairline text-[11px] text-ink-secondary cursor-pointer"
                              >
                                {u.blocked ? "Desbloquear" : "Bloquear"}
                              </button>
                              <button
                                type="button"
                                onClick={() => handleDeleteUser(u.id, u.email)}
                                className="h-8 px-2 rounded-lg text-[var(--status-danger)] bg-[var(--status-danger-bg)] text-[11px] inline-flex items-center gap-1 cursor-pointer"
                              >
                                <Trash2 size={12} />
                                <span>Excluir</span>
                              </button>
                            </>
                          )}
                        </div>
                      </div>
                    );
                  })}
                </div>

                {/* Cartão de acesso temporário recém-gerado (Copiar / WhatsApp) */}
                {lastResetAccess && (
                  <div className="mb-4 p-4 rounded-xl bg-surface border border-brand/40 flex flex-col sm:flex-row sm:items-center justify-between gap-3">
                    <div className="space-y-1 text-xs min-w-0">
                      <p className="font-semibold text-ink">
                        Senha temporária pronta para {lastResetAccess.name || lastResetAccess.email}
                        {lastResetAccess.emailSent && (
                          <span className="ml-2 text-[10px] px-2 py-0.5 rounded-full bg-[var(--status-success-bg)] text-[var(--status-success)] font-medium">
                            Enviada por e-mail
                          </span>
                        )}
                      </p>
                      <p className="text-ink-secondary font-mono text-[11px] break-all">
                        E-mail: <span className="text-ink">{lastResetAccess.email}</span> · Senha:{" "}
                        <span className="text-ink font-bold">{lastResetAccess.password}</span>
                      </p>
                    </div>
                    <div className="flex flex-wrap items-center gap-2 shrink-0">
                      <button
                        type="button"
                        onClick={() => {
                          navigator.clipboard?.writeText(buildResetAccessMessage(lastResetAccess));
                          setCopiedResetAccess(true);
                          setTimeout(() => setCopiedResetAccess(false), 2500);
                        }}
                        className="h-8 px-3 rounded-lg bg-elevated hover:bg-canvas border border-hairline-strong text-xs font-medium text-ink inline-flex items-center gap-1.5 cursor-pointer"
                      >
                        {copiedResetAccess ? <Check size={13} /> : <Copy size={13} />}
                        <span>{copiedResetAccess ? "Copiado!" : "Copiar acesso"}</span>
                      </button>
                      <a
                        href={`https://wa.me/${(lastResetAccess.phone || "").replace(/\D/g, "")}?text=${encodeURIComponent(
                          buildResetAccessMessage(lastResetAccess)
                        )}`}
                        target="_blank"
                        rel="noopener noreferrer"
                        className="h-8 px-3 rounded-lg bg-emerald-600 hover:bg-emerald-700 text-white text-xs font-medium inline-flex items-center gap-1.5"
                      >
                        <Send size={12} />
                        <span>WhatsApp</span>
                      </a>
                      <button
                        type="button"
                        onClick={() => setLastResetAccess(null)}
                        className="h-8 px-2 rounded-lg text-ink-muted hover:text-ink cursor-pointer"
                        title="Fechar"
                      >
                        <X size={14} />
                      </button>
                    </div>
                  </div>
                )}

                {/* Tabela completa no Desktop */}
                <div className="hidden md:block overflow-x-auto">
                  <table className="w-full text-left text-xs">
                    <thead className="border-b border-hairline text-ink-muted">
                      <tr>
                        <th className="py-2.5 pr-4 font-medium">Usuário</th>
                        <th className="py-2.5 pr-4 font-medium">Plano / Voucher</th>
                        <th className="py-2.5 pr-4 font-medium">Último acesso</th>
                        <th className="py-2.5 pr-4 font-medium">Troca de senha</th>
                        <th className="py-2.5 pr-4 font-medium">Uso</th>
                        <th className="py-2.5 text-right font-medium">Ações</th>
                      </tr>
                    </thead>
                    <tbody className="divide-y divide-hairline">
                      {filteredUsers.map((u: any) => {
                        const isMaster =
                          String(u.email || "").toLowerCase() ===
                          "jonatasprojetos2013@gmail.com";
                        const isAdminRow =
                          isMaster ||
                          ["admin", "master", "superadmin"].includes(
                            String(u.role || "").toLowerCase()
                          );
                        return (
                          <tr key={u.id}>
                            <td className="py-3 pr-4">
                              <p className="font-medium text-ink">
                                #{u.id} · {u.name}
                                {u.blocked && (
                                  <span className="ml-2 px-1.5 py-0.5 rounded bg-[var(--status-danger-bg)] text-[var(--status-danger)] text-[10px]">
                                    Bloqueado
                                  </span>
                                )}
                              </p>
                              <p className="text-[11px] text-ink-muted">
                                {u.email}
                              </p>
                            </td>
                            <td className="py-3 pr-4">
                              <p className="font-medium text-ink">
                                {isAdminRow ? "Administrador" : u.plan_tier || "FREE"}
                              </p>
                              {u.voucher_code && (
                                <p className="text-[11px] font-mono text-brand-ink">
                                  {u.voucher_code}
                                  {u.days_remaining !== null &&
                                    ` (${u.days_remaining}d)`}
                                </p>
                              )}
                            </td>
                            <td className="py-3 pr-4 tabular-nums">
                              <p className="text-ink-secondary">
                                {formatDateBr(u.last_login_at)}
                              </p>
                              <p className="text-[11px] text-ink-muted">
                                {u.login_count || 0} login(s)
                              </p>
                            </td>
                            <td className="py-3 pr-4 tabular-nums">
                              {u.password_changed_at ? (
                                <span className="text-[var(--status-success)] text-[11px]">
                                  Alterada em {formatDateBr(u.password_changed_at)}
                                </span>
                              ) : (
                                <span className="text-ink-muted text-[11px]">
                                  Senha original
                                </span>
                              )}
                            </td>
                            <td className="py-3 pr-4 tabular-nums text-[11px] text-ink-secondary">
                              {u.searches_count} buscas · {u.saved_count} salvas
                            </td>
                            <td className="py-3 text-right">
                              <div className="inline-flex flex-wrap justify-end items-center gap-1.5">
                                <button
                                  type="button"
                                  onClick={() => handleOpenActivity(u)}
                                  className="h-8 px-2.5 rounded-lg bg-surface border border-hairline text-[11px] text-ink inline-flex items-center gap-1 cursor-pointer"
                                >
                                  <History size={13} strokeWidth={1.5} />
                                  <span>Histórico</span>
                                </button>
                                {!isMaster && (
                                  <>
                                    <button
                                      type="button"
                                      onClick={() => handleExtendDays(u.id, 7)}
                                      className="h-8 px-2 rounded-lg bg-surface border border-hairline text-[11px] text-ink cursor-pointer"
                                      title="Adicionar 7 dias"
                                    >
                                      +7d
                                    </button>
                                    <button
                                      type="button"
                                      onClick={() => handleToggleBlock(u)}
                                      className="p-1.5 rounded-lg bg-surface border border-hairline text-ink-secondary hover:text-ink cursor-pointer"
                                      title={u.blocked ? "Desbloquear" : "Bloquear"}
                                    >
                                      {u.blocked ? (
                                        <Unlock size={13} strokeWidth={1.5} />
                                      ) : (
                                        <Ban size={13} strokeWidth={1.5} />
                                      )}
                                    </button>
                                  </>
                                )}
                                {resetUserId === u.id ? (
                                  <div className="inline-flex items-center gap-1 bg-surface border border-hairline-strong rounded-lg p-1">
                                    <input
                                      type="text"
                                      value={newPass}
                                      onChange={(e) => setNewPass(e.target.value)}
                                      placeholder="Nova senha"
                                      className="w-28 h-7 px-2 rounded bg-canvas border border-hairline text-xs font-mono text-ink"
                                    />
                                    <button
                                      type="button"
                                      onClick={() => setNewPass(generateTempPassword())}
                                      className="h-7 px-2 rounded bg-elevated hover:bg-canvas border border-hairline text-[10px] font-medium text-ink-secondary hover:text-ink cursor-pointer"
                                      title="Gerar senha temporária segura"
                                    >
                                      Gerar
                                    </button>
                                    <label
                                      className="inline-flex items-center gap-1 px-1 text-[10px] text-ink-secondary cursor-pointer select-none"
                                      title="Enviar senha temporária por e-mail (Resend)"
                                    >
                                      <input
                                        type="checkbox"
                                        checked={resetSendEmail}
                                        onChange={(e) => setResetSendEmail(e.target.checked)}
                                        className="rounded"
                                      />
                                      <span>E-mail</span>
                                    </label>
                                    <button
                                      type="button"
                                      disabled={resetSaving || !newPass.trim()}
                                      onClick={() => handleResetPassword(u)}
                                      className="h-7 px-2.5 rounded bg-brand text-white text-[11px] font-medium cursor-pointer disabled:opacity-50"
                                    >
                                      {resetSaving ? "..." : "Salvar"}
                                    </button>
                                    <button
                                      type="button"
                                      onClick={() => {
                                        setResetUserId(null);
                                        setNewPass("");
                                      }}
                                      className="h-7 px-1.5 rounded text-ink-muted hover:text-ink cursor-pointer"
                                      title="Cancelar"
                                    >
                                      <X size={12} />
                                    </button>
                                  </div>
                                ) : (
                                  <button
                                    type="button"
                                    onClick={() => {
                                      setResetUserId(u.id);
                                      setNewPass(generateTempPassword());
                                      setResetSendEmail(true);
                                    }}
                                    className="p-1.5 rounded-lg bg-surface border border-hairline text-ink-secondary hover:text-ink cursor-pointer"
                                    title="Gerar e enviar nova senha temporária"
                                  >
                                    <KeyRound size={13} strokeWidth={1.5} />
                                  </button>
                                )}
                                {!isMaster && (
                                  <button
                                    type="button"
                                    onClick={() => handleDeleteUser(u.id, u.email)}
                                    className="p-1.5 rounded-lg text-ink-muted hover:text-[var(--status-danger)] cursor-pointer"
                                    title="Remover usuário"
                                  >
                                    <Trash2 size={13} strokeWidth={1.5} />
                                  </button>
                                )}
                              </div>
                            </td>
                          </tr>
                        );
                      })}
                    </tbody>
                  </table>
                </div>
              </div>
            </div>
          )}
        </>
      )}

      {/* Modal de Histórico de Auditoria Individual do Usuário */}
      {activityModal.open && (
        <div className="fixed inset-0 z-[95] bg-black/50 backdrop-blur-sm flex items-center justify-center p-4">
          <div className="w-full max-w-xl max-h-[85vh] flex flex-col bg-elevated border border-hairline rounded-xl p-5 space-y-4">
            <div className="flex items-center justify-between border-b border-hairline pb-3">
              <div>
                <h3 className="text-sm font-semibold text-ink">
                  Histórico de auditoria · {activityModal.user?.name}
                </h3>
                <p className="text-xs text-ink-muted">
                  {activityModal.user?.email}
                </p>
              </div>
              <button
                type="button"
                onClick={() =>
                  setActivityModal({ open: false, user: null, logs: [], loading: false })
                }
                className="p-1.5 text-ink-muted hover:text-ink cursor-pointer"
              >
                <X size={18} strokeWidth={1.5} />
              </button>
            </div>

            {activityModal.loading ? (
              <p className="text-xs text-ink-muted py-6 text-center">
                Carregando histórico...
              </p>
            ) : activityModal.logs.length === 0 ? (
              <p className="text-xs text-ink-muted py-6 text-center">
                Nenhum evento registrado para este usuário ainda.
              </p>
            ) : (
              <div className="divide-y divide-hairline max-h-80 overflow-y-auto">
                {activityModal.logs.map((l: any) => (
                  <div
                    key={l.id}
                    className="py-2.5 flex items-start justify-between gap-3 text-xs"
                  >
                    <div>
                      <p className="font-medium text-ink">{l.event_type}</p>
                      <p className="text-ink-secondary">{l.details}</p>
                    </div>
                    <span className="text-[11px] font-mono tabular-nums text-ink-muted shrink-0">
                      {formatDateBr(l.created_at)}
                    </span>
                  </div>
                ))}
              </div>
            )}
          </div>
        </div>
      )}
    </div>
  );
}
