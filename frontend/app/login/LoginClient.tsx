"use client";

import React, { Suspense, useEffect, useState } from "react";
import Link from "next/link";
import { useSearchParams } from "next/navigation";
import {
  ArrowRight,
  CheckCircle2,
  Lock,
  Mail,
  Phone,
  ShieldCheck,
  Sun,
  Moon,
  Ticket,
  User,
} from "lucide-react";
import { api, BACKEND } from "../../lib/api";
import ProspectLogo from "../../components/ProspectLogo";
import { useTheme } from "../../components/ThemeProvider";

function LoginContent() {
  const searchParams = useSearchParams();
  const { theme, toggleTheme, mounted } = useTheme();

  const paramVoucher = (searchParams.get("voucher") || "").trim().toUpperCase();
  const paramGuest = (searchParams.get("convidado") || "").trim();
  const paramMode = (searchParams.get("mode") || "").trim().toLowerCase();

  const [isVoucherMode, setIsVoucherMode] = useState(
    Boolean(paramVoucher || paramMode === "voucher" || paramMode === "register")
  );
  const [voucherCode, setVoucherCode] = useState(paramVoucher);
  const [voucherInfo, setVoucherInfo] = useState<any>(null);
  const [checkingVoucher, setCheckingVoucher] = useState(false);

  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [name, setName] = useState(paramGuest);
  const [phone, setPhone] = useState("");
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);
  const [savedUser, setSavedUser] = useState<any>(null);
  const [bgIndex, setBgIndex] = useState(0);

  const LOGIN_SLIDES = [
    "/login-slide-1.jpg",
    "/login-slide-2.jpg",
    "/login-slide-3.jpg",
  ];

  useEffect(() => {
    const timer = setInterval(() => {
      setBgIndex((prev) => (prev + 1) % LOGIN_SLIDES.length);
    }, 6000);
    return () => clearInterval(timer);
  }, []);

  useEffect(() => {
    try {
      const userJson = localStorage.getItem("currentUser");
      if (userJson) setSavedUser(JSON.parse(userJson));
    } catch {}
  }, []);

  useEffect(() => {
    if (!paramVoucher) return;
    setCheckingVoucher(true);
    api
      .validateVoucher(paramVoucher)
      .then((r) => (r.ok ? r.json() : null))
      .then((d) => {
        if (d) {
          setVoucherInfo(d);
          if (d.recipient_name && !name) setName(d.recipient_name);
        }
      })
      .catch(() => {})
      .finally(() => setCheckingVoucher(false));
  }, [paramVoucher]);

  const handleCheckVoucherManual = async () => {
    const clean = voucherCode.trim().toUpperCase();
    if (!clean) return;
    setCheckingVoucher(true);
    setError("");
    try {
      const res = await api.validateVoucher(clean);
      if (res.ok) {
        const d = await res.json();
        setVoucherInfo(d);
        if (!d.valid) setError(d.reason || "Voucher inválido");
      }
    } finally {
      setCheckingVoucher(false);
    }
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    const cleanEmail = email.trim().toLowerCase();
    const cleanPass = password.trim();

    if (!cleanEmail || !cleanPass) {
      setError("Preencha e-mail e senha para continuar");
      return;
    }

    if (isVoucherMode && !voucherCode.trim()) {
      setError("Informe o código do voucher promocional para ativar os 7 dias gratuitos");
      return;
    }

    setLoading(true);
    setError("");
    try {
      const endpoint = isVoucherMode
        ? `${BACKEND}/api/auth/register`
        : `${BACKEND}/api/auth/login`;
      const payload = isVoucherMode
        ? {
            email: cleanEmail,
            password: cleanPass,
            name: name.trim() || cleanEmail.split("@")[0],
            phone: phone.trim(),
            document: "",
            voucher_code: voucherCode.trim().toUpperCase(),
          }
        : { email: cleanEmail, password: cleanPass };

      const res = await fetch(endpoint, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
      });

      if (!res.ok) {
        const errData = await res.json().catch(() => ({}));
        throw new Error(
          errData.detail ||
            (isVoucherMode
              ? "Não foi possível ativar este voucher"
              : "E-mail ou senha incorretos")
        );
      }

      const data = await res.json();
      if (data.success && data.user) {
        localStorage.setItem("currentUser", JSON.stringify(data.user));
        window.location.href = "/captacao-oportunidades";
      } else {
        throw new Error("Resposta inválida do servidor");
      }
    } catch (err: any) {
      setError(err?.message || "Sem conexão com o servidor");
      setLoading(false);
    }
  };

  return (
    <div className="relative min-h-screen bg-canvas text-ink flex flex-col justify-between overflow-hidden">
      {/* Carrossel de fundo (3 variações editoriais centradas para mobile e desktop) */}
      <div aria-hidden="true" className="pointer-events-none select-none absolute inset-0 z-0">
        {LOGIN_SLIDES.map((src, idx) => (
          <img
            key={src}
            src={src}
            alt=""
            className={`absolute inset-0 w-full h-full object-cover object-[50%_15%] sm:object-[50%_20%] transition-opacity duration-1000 ease-in-out ${
              idx === bgIndex ? "opacity-100" : "opacity-0"
            }`}
          />
        ))}
        {/* Gradiente elegante: preserva a modelo e o pôr do sol no topo e garante contraste na base */}
        <div className="absolute inset-0 bg-gradient-to-b from-black/15 via-black/30 to-black/75 dark:from-black/30 dark:via-black/50 dark:to-black/85" />
      </div>

      {/* Header */}
      <header className="relative z-10 w-full border-b border-black/10 dark:border-white/10 bg-white/95 dark:bg-[#0B0D12]/90 backdrop-blur-md">
        <div className="max-w-6xl mx-auto px-6 h-16 flex items-center justify-between gap-4">
          <Link href="/" className="inline-flex items-center">
            <ProspectLogo height={28} />
          </Link>

          <div className="flex items-center gap-3">
            <Link
              href="/#planos"
              className="text-xs font-medium text-ink-secondary hover:text-ink transition-colors"
            >
              Ver planos
            </Link>
            <button
              type="button"
              onClick={toggleTheme}
              className="h-9 px-3 rounded-lg bg-surface border border-hairline text-ink-secondary hover:text-ink text-xs font-medium inline-flex items-center gap-1.5 cursor-pointer"
              aria-label={theme === "dark" ? "Ativar modo claro" : "Ativar modo escuro"}
            >
              {mounted && theme === "dark" ? (
                <Sun size={15} strokeWidth={1.5} />
              ) : (
                <Moon size={15} strokeWidth={1.5} />
              )}
              <span className="hidden sm:inline">
                {mounted && theme === "dark" ? "Modo claro" : "Modo escuro"}
              </span>
            </button>
          </div>
        </div>
      </header>

      {/* Main Card — no mobile abre janela superior para exibir a modelo e o pôr do sol */}
      <main className="relative z-10 flex-1 flex items-end sm:items-center justify-center px-4 pt-48 sm:pt-10 pb-6 sm:pb-10">
        <div className="w-full max-w-md space-y-4">
          {/* Banner de Voucher validado */}
          {voucherInfo?.valid && (
            <div className="rounded-xl bg-white/95 dark:bg-[#111318]/92 backdrop-blur-xl border border-brand/40 p-4 space-y-1.5 shadow-lg">
              <div className="flex items-center justify-between gap-2">
                <span className="inline-flex items-center gap-1.5 text-xs font-medium text-brand-ink">
                  <Ticket size={15} strokeWidth={1.5} />
                  Convite promocional confirmado
                </span>
                <span className="px-2 py-0.5 rounded bg-[var(--status-success-bg)] text-[var(--status-success)] text-[11px] font-medium tabular-nums">
                  {voucherInfo.days_valid} dias gratuitos
                </span>
              </div>
              <p className="text-xs text-ink font-medium">
                {voucherInfo.recipient_name
                  ? `Liberado para ${voucherInfo.recipient_name}`
                  : `Código ${voucherInfo.code} pronto para ativação`}
              </p>
              {voucherInfo.promo_copy && (
                <p className="text-[11px] text-ink-secondary leading-relaxed">
                  {voucherInfo.promo_copy}
                </p>
              )}
            </div>
          )}

          <div className="bg-white/95 dark:bg-[#111318]/92 backdrop-blur-xl border border-black/10 dark:border-white/15 rounded-2xl p-6 sm:p-8 shadow-2xl space-y-5">
            <div className="space-y-1">
              <h1 className="text-xl font-semibold text-ink tracking-tight">
                {savedUser
                  ? "Continuar sessão ativa"
                  : isVoucherMode
                  ? "Ativar voucher de 7 dias gratuitos"
                  : "Acessar o Prospect-On"}
              </h1>
              <p className="text-xs text-ink-muted">
                {isVoucherMode
                  ? "Crie seu acesso com o código promocional recebido pelo WhatsApp"
                  : "Entre com sua conta ou ative seu cupom de acesso"}
              </p>
            </div>

            {savedUser ? (
              <div className="space-y-4">
                <div className="p-3.5 rounded-lg bg-surface border border-hairline flex items-center gap-3">
                  <div className="w-9 h-9 rounded-full bg-brand text-white flex items-center justify-center text-xs font-medium">
                    {(savedUser.name || "U").slice(0, 2).toUpperCase()}
                  </div>
                  <div className="flex-1 min-w-0">
                    <p className="text-xs font-medium text-ink truncate">
                      {savedUser.name}
                    </p>
                    <p className="text-[11px] text-ink-muted truncate">
                      {savedUser.email}
                    </p>
                  </div>
                  <ShieldCheck
                    size={16}
                    strokeWidth={1.5}
                    className="text-[var(--status-success)] shrink-0"
                  />
                </div>

                <button
                  type="button"
                  onClick={() => {
                    window.location.href = "/captacao-oportunidades";
                  }}
                  className="w-full h-10 rounded-lg bg-brand hover:bg-brand-hover text-white text-xs font-medium inline-flex items-center justify-center gap-2 cursor-pointer"
                >
                  <span>Entrar no painel</span>
                  <ArrowRight size={15} strokeWidth={1.5} />
                </button>

                <button
                  type="button"
                  onClick={() => {
                    localStorage.removeItem("currentUser");
                    setSavedUser(null);
                  }}
                  className="w-full text-xs text-ink-muted hover:text-ink text-center cursor-pointer"
                >
                  Entrar com outra conta ou ativar outro voucher
                </button>
              </div>
            ) : (
              <>
                <div className="grid grid-cols-2 rounded-lg bg-surface p-1 border border-hairline">
                  <button
                    type="button"
                    onClick={() => {
                      setIsVoucherMode(false);
                      setError("");
                    }}
                    className={`h-8 rounded-md text-xs font-medium transition-colors cursor-pointer ${
                      !isVoucherMode
                        ? "bg-elevated text-ink shadow-sm border border-hairline"
                        : "text-ink-muted hover:text-ink"
                    }`}
                  >
                    Entrar na conta
                  </button>
                  <button
                    type="button"
                    onClick={() => {
                      setIsVoucherMode(true);
                      setError("");
                    }}
                    className={`h-8 rounded-md text-xs font-medium transition-colors cursor-pointer ${
                      isVoucherMode
                        ? "bg-elevated text-ink shadow-sm border border-hairline"
                        : "text-ink-muted hover:text-ink"
                    }`}
                  >
                    Tenho um voucher
                  </button>
                </div>

                {error && (
                  <div className="p-3 rounded-lg bg-[var(--status-danger-bg)] border border-[var(--status-danger)]/30 text-[var(--status-danger)] text-xs font-medium text-center">
                    {error}
                  </div>
                )}

                <form onSubmit={handleSubmit} className="space-y-3.5">
                  {isVoucherMode && (
                    <>
                      <div className="space-y-1">
                        <label className="text-xs font-medium text-ink-secondary">
                          Código do voucher / cupom
                        </label>
                        <div className="flex gap-2">
                          <div className="relative flex-1">
                            <Ticket
                              size={15}
                              strokeWidth={1.5}
                              className="absolute left-3 top-1/2 -translate-y-1/2 text-ink-muted"
                            />
                            <input
                              type="text"
                              value={voucherCode}
                              onChange={(e) =>
                                setVoucherCode(e.target.value.toUpperCase())
                              }
                              placeholder="EX: PROSPECT-7DIAS"
                              required
                              className="w-full h-10 pl-9 pr-3 rounded-lg bg-canvas border border-hairline-strong text-xs font-mono text-ink placeholder:text-ink-muted outline-none focus:border-brand"
                            />
                          </div>
                          <button
                            type="button"
                            onClick={handleCheckVoucherManual}
                            disabled={checkingVoucher || !voucherCode.trim()}
                            className="h-10 px-3 rounded-lg bg-surface hover:bg-canvas border border-hairline text-xs font-medium text-ink cursor-pointer disabled:opacity-50"
                          >
                            {checkingVoucher ? "..." : "Validar"}
                          </button>
                        </div>
                      </div>

                      <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
                        <div className="space-y-1">
                          <label className="text-xs font-medium text-ink-secondary">
                            Seu nome ou empresa
                          </label>
                          <div className="relative">
                            <User
                              size={15}
                              strokeWidth={1.5}
                              className="absolute left-3 top-1/2 -translate-y-1/2 text-ink-muted"
                            />
                            <input
                              type="text"
                              value={name}
                              onChange={(e) => setName(e.target.value)}
                              placeholder="Razão social ou nome"
                              required
                              className="w-full h-10 pl-9 pr-3 rounded-lg bg-canvas border border-hairline-strong text-xs text-ink placeholder:text-ink-muted outline-none focus:border-brand"
                            />
                          </div>
                        </div>

                        <div className="space-y-1">
                          <label className="text-xs font-medium text-ink-secondary">
                            WhatsApp
                          </label>
                          <div className="relative">
                            <Phone
                              size={15}
                              strokeWidth={1.5}
                              className="absolute left-3 top-1/2 -translate-y-1/2 text-ink-muted"
                            />
                            <input
                              type="text"
                              value={phone}
                              onChange={(e) => setPhone(e.target.value)}
                              placeholder="(11) 99999-9999"
                              className="w-full h-10 pl-9 pr-3 rounded-lg bg-canvas border border-hairline-strong text-xs text-ink placeholder:text-ink-muted outline-none focus:border-brand tabular-nums"
                            />
                          </div>
                        </div>
                      </div>
                    </>
                  )}

                  <div className="space-y-1">
                    <label className="text-xs font-medium text-ink-secondary">
                      E-mail
                    </label>
                    <div className="relative">
                      <Mail
                        size={15}
                        strokeWidth={1.5}
                        className="absolute left-3 top-1/2 -translate-y-1/2 text-ink-muted"
                      />
                      <input
                        type="email"
                        value={email}
                        onChange={(e) => setEmail(e.target.value)}
                        placeholder="seu@email.com"
                        required
                        className="w-full h-10 pl-9 pr-3 rounded-lg bg-canvas border border-hairline-strong text-sm text-ink placeholder:text-ink-muted outline-none focus:border-brand"
                      />
                    </div>
                  </div>

                  <div className="space-y-1">
                    <label className="text-xs font-medium text-ink-secondary">
                      Senha
                    </label>
                    <div className="relative">
                      <Lock
                        size={15}
                        strokeWidth={1.5}
                        className="absolute left-3 top-1/2 -translate-y-1/2 text-ink-muted"
                      />
                      <input
                        type="password"
                        value={password}
                        onChange={(e) => setPassword(e.target.value)}
                        placeholder="••••••••"
                        required
                        className="w-full h-10 pl-9 pr-3 rounded-lg bg-canvas border border-hairline-strong text-sm text-ink placeholder:text-ink-muted outline-none focus:border-brand"
                      />
                    </div>
                  </div>

                  <button
                    type="submit"
                    disabled={loading}
                    className="w-full h-10 rounded-lg bg-brand hover:bg-brand-hover text-white text-xs font-medium inline-flex items-center justify-center gap-2 cursor-pointer disabled:opacity-50 transition-colors"
                  >
                    <span>
                      {loading
                        ? "Validando acesso..."
                        : isVoucherMode
                        ? "Ativar voucher e entrar"
                        : "Entrar no sistema"}
                    </span>
                    <ArrowRight size={15} strokeWidth={1.5} />
                  </button>
                </form>

                {/* Direcionamento direto para compra/planos na Landing Page */}
                <div className="pt-3 border-t border-hairline text-center space-y-2">
                  <p className="text-xs text-ink-muted">
                    Ainda não tem voucher promocional?
                  </p>
                  <Link
                    href="/#planos"
                    className="w-full h-9 rounded-lg bg-surface hover:bg-canvas border border-hairline text-xs font-medium text-ink inline-flex items-center justify-center gap-1.5 transition-colors"
                  >
                    <CheckCircle2
                      size={14}
                      strokeWidth={1.5}
                      className="text-brand-ink"
                    />
                    <span>Conhecer os planos e contratar acesso</span>
                  </Link>
                </div>
              </>
            )}
          </div>
        </div>
      </main>

      <footer className="relative z-10 border-t border-black/10 dark:border-white/10 bg-white/95 dark:bg-[#0B0D12]/92 backdrop-blur-md py-3.5 px-6 text-xs text-ink-secondary">
        <div className="max-w-6xl mx-auto flex flex-col sm:flex-row items-center justify-between gap-3">
          <span>© {new Date().getFullYear()} Prospect-On · Lei nº 13.709/2018 (LGPD)</span>
          <div className="flex items-center gap-5">
            <Link href="/politica-privacidade" className="hover:text-ink">
              Política de privacidade
            </Link>
            <Link href="/termos-uso" className="hover:text-ink">
              Termos de uso
            </Link>
          </div>
        </div>
      </footer>
    </div>
  );
}

export default function LoginClient() {
  return (
    <Suspense
      fallback={
        <div className="min-h-screen bg-canvas flex items-center justify-center text-xs text-ink-muted">
          Carregando acesso...
        </div>
      }
    >
      <LoginContent />
    </Suspense>
  );
}
