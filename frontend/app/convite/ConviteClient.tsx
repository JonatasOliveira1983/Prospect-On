"use client";

import React, { Suspense, useEffect, useRef, useState } from "react";
import Link from "next/link";
import { useSearchParams } from "next/navigation";
import {
  ArrowRight,
  CheckCircle2,
  Lock,
  Mail,
  ShieldCheck,
  Ticket,
} from "lucide-react";
import ProspectLogo from "../../components/ProspectLogo";
import ProspectLoader from "../../components/ProspectLoader";
import VoucherCardBanner from "../../components/VoucherCardBanner";
import { api, BACKEND } from "../../lib/api";

function ConviteContent() {
  const searchParams = useSearchParams();
  const paramCode = (searchParams.get("voucher") || "PROSPECT-7DIAS")
    .trim()
    .toUpperCase();
  const paramGuest = (searchParams.get("convidado") || "").trim();
  const paramDays = parseInt(searchParams.get("dias") || "7", 10) || 7;

  const [voucherCode] = useState(paramCode);
  const [voucherInfo, setVoucherInfo] = useState<any>(null);
  const [validating, setValidating] = useState(true);

  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState("");
  const previewWrapRef = useRef<HTMLDivElement>(null);
  const [cardScale, setCardScale] = useState(0.42);

  useEffect(() => {
    const el = previewWrapRef.current;
    if (!el) return;
    const update = () => {
      if (el.clientWidth > 0) setCardScale(el.clientWidth / 900);
    };
    update();
    const ro = new ResizeObserver(update);
    ro.observe(el);
    return () => ro.disconnect();
  }, []);

  useEffect(() => {
    if (!paramCode) {
      setValidating(false);
      return;
    }
    setValidating(true);
    api
      .validateVoucher(paramCode)
      .then((r) => (r.ok ? r.json() : null))
      .then((d) => {
        if (d) setVoucherInfo(d);
      })
      .catch(() => {})
      .finally(() => setValidating(false));
  }, [paramCode]);

  const recipientDisplay =
    (voucherInfo?.recipient_name || paramGuest || "").trim();
  const daysValid = Number(voucherInfo?.days_valid || paramDays || 7);

  const handleActivate = async (e: React.FormEvent) => {
    e.preventDefault();
    const cleanEmail = email.trim().toLowerCase();
    const cleanPass = password.trim();
    const cleanCode = voucherCode.trim().toUpperCase();

    if (!cleanEmail || !cleanEmail.includes("@")) {
      setError("Informe um e-mail válido para criar seu acesso.");
      return;
    }
    if (cleanPass.length < 3) {
      setError("Crie uma senha com pelo menos 3 caracteres.");
      return;
    }

    setSubmitting(true);
    setError("");
    try {
      const res = await fetch(`${BACKEND}/api/auth/register`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          email: cleanEmail,
          password: cleanPass,
          name: recipientDisplay || cleanEmail.split("@")[0],
          phone: "",
          document: "",
          voucher_code: cleanCode,
        }),
      });
      const data = await res.json().catch(() => ({}));
      if (!res.ok) {
        throw new Error(data.detail || "Não foi possível ativar o convite.");
      }

      if (data.success && data.user) {
        localStorage.setItem("currentUser", JSON.stringify(data.user));
        window.location.href = "/captacao-oportunidades";
      } else {
        throw new Error("Resposta inválida do servidor.");
      }
    } catch (err: any) {
      setError(err?.message || "Erro de conexão ao ativar seu convite.");
      setSubmitting(false);
    }
  };

  return (
    <div className="min-h-screen bg-[#090B0F] text-white flex flex-col">
      <header className="border-b border-white/10 bg-[#090B0F]/90 backdrop-blur-md">
        <div className="max-w-5xl mx-auto px-4 sm:px-6 h-16 flex items-center justify-between gap-4">
          <Link href="/" className="inline-flex items-center">
            <ProspectLogo height={26} forceTheme="dark" />
          </Link>
          <Link
            href="/login"
            className="h-9 px-3.5 rounded-lg bg-white/10 hover:bg-white/15 border border-white/15 text-xs font-medium text-white inline-flex items-center transition-colors"
          >
            Já tenho conta
          </Link>
        </div>
      </header>

      <main className="flex-1 max-w-5xl w-full mx-auto px-4 sm:px-6 py-8 sm:py-12 grid grid-cols-1 lg:grid-cols-12 gap-8 items-center">
        {/* Coluna 1: Arte Oficial do Voucher (escala responsiva, zero emojis, apenas SVG) */}
        <div className="lg:col-span-6 flex justify-center">
          <div
            ref={previewWrapRef}
            className="w-full max-w-[420px] aspect-square rounded-2xl overflow-hidden border border-white/15 shadow-2xl relative bg-[#111318]"
          >
            <div
              className="origin-top-left"
              style={{
                width: 900,
                height: 900,
                transform: `scale(${cardScale})`,
              }}
            >
              <VoucherCardBanner
                voucherCode={voucherCode}
                recipientName={recipientDisplay}
                daysValid={daysValid}
                promoCopy={voucherInfo?.promo_copy || ""}
                variant="dark"
                format="square"
              />
            </div>
          </div>
        </div>

        {/* Coluna 2: Ativação direta com E-mail e Senha */}
        <div className="lg:col-span-6">
          <div className="bg-[#11141B] border border-white/15 rounded-2xl p-6 sm:p-8 shadow-2xl space-y-5">
            <div className="space-y-2">
              <div className="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-md bg-brand/15 text-brand text-xs font-semibold">
                <Ticket size={14} strokeWidth={1.75} />
                <span>Convite exclusivo · {daysValid} dias gratuitos</span>
              </div>
              <h1 className="text-xl sm:text-2xl font-semibold text-white tracking-tight">
                {recipientDisplay
                  ? `Olá, ${recipientDisplay}`
                  : "Ative seu acesso ao Prospect-On"}
              </h1>
              <p className="text-xs text-white/70 leading-relaxed">
                Seu código já está aplicado abaixo. Informe seu e-mail e crie sua senha para entrar imediatamente no sistema.
              </p>
            </div>

            <div className="p-3 rounded-xl bg-white/5 border border-white/10 flex items-center justify-between gap-3">
              <div className="min-w-0">
                <p className="text-[11px] text-white/60">Código do voucher</p>
                <p className="text-sm font-mono font-semibold text-white truncate">
                  {voucherCode}
                </p>
              </div>
              {validating ? (
                <span className="text-[11px] text-white/60">Validando...</span>
              ) : voucherInfo?.valid === false ? (
                <span className="px-2 py-1 rounded bg-rose-500/20 text-rose-300 text-[11px] font-medium">
                  {voucherInfo.reason || "Indisponível"}
                </span>
              ) : (
                <span className="inline-flex items-center gap-1 px-2.5 py-1 rounded-md bg-emerald-500/20 text-emerald-300 text-[11px] font-medium shrink-0">
                  <CheckCircle2 size={13} strokeWidth={1.75} />
                  <span>Liberado</span>
                </span>
              )}
            </div>

            {error && (
              <div className="p-3 rounded-xl bg-rose-500/20 border border-rose-400/40 text-rose-100 text-xs font-medium">
                {error}
              </div>
            )}

            <form onSubmit={handleActivate} className="space-y-4">
              <div className="space-y-1">
                <label className="text-xs font-medium text-white/85">
                  Seu melhor e-mail
                </label>
                <div className="relative">
                  <Mail
                    size={15}
                    strokeWidth={1.5}
                    className="absolute left-3 top-1/2 -translate-y-1/2 text-white/55"
                  />
                  <input
                    type="email"
                    required
                    value={email}
                    onChange={(e) => setEmail(e.target.value)}
                    placeholder="voce@suaempresa.com.br"
                    className="w-full h-11 pl-9 pr-3 rounded-xl bg-white/10 border border-white/20 text-sm text-white placeholder:text-white/45 outline-none focus:border-brand"
                  />
                </div>
              </div>

              <div className="space-y-1">
                <label className="text-xs font-medium text-white/85">
                  Crie sua senha de acesso
                </label>
                <div className="relative">
                  <Lock
                    size={15}
                    strokeWidth={1.5}
                    className="absolute left-3 top-1/2 -translate-y-1/2 text-white/55"
                  />
                  <input
                    type="password"
                    required
                    value={password}
                    onChange={(e) => setPassword(e.target.value)}
                    placeholder="••••••••"
                    className="w-full h-11 pl-9 pr-3 rounded-xl bg-white/10 border border-white/20 text-sm text-white placeholder:text-white/45 outline-none focus:border-brand"
                  />
                </div>
              </div>

              <button
                type="submit"
                disabled={submitting || voucherInfo?.valid === false}
                className="w-full h-11 rounded-xl bg-brand hover:bg-brand-hover text-white text-sm font-semibold inline-flex items-center justify-center gap-2 cursor-pointer disabled:opacity-50 transition-colors shadow-lg"
              >
                <span>
                  {submitting
                    ? "Ativando acesso..."
                    : "Ativar convite e entrar no sistema"}
                </span>
                <ArrowRight size={16} strokeWidth={1.75} />
              </button>
            </form>

            <div className="pt-3 border-t border-white/10 flex items-center justify-between gap-2 text-[11px] text-white/60">
              <span className="inline-flex items-center gap-1.5">
                <ShieldCheck size={14} className="text-emerald-400" />
                <span>Acesso imediato · Sem cartão</span>
              </span>
              <Link href="/login" className="text-white/85 hover:text-white underline">
                Entrar com conta existente
              </Link>
            </div>
          </div>
        </div>
      </main>
    </div>
  );
}

export default function ConviteClient() {
  return (
    <Suspense
      fallback={
        <ProspectLoader
          label="Carregando seu convite"
          sublabel="Validando código promocional Prospect-On"
        />
      }
    >
      <ConviteContent />
    </Suspense>
  );
}
