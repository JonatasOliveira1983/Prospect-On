"use client";

import React, { Suspense, useEffect, useState } from "react";
import Link from "next/link";
import { useSearchParams } from "next/navigation";
import {
  ArrowRight,
  CheckCircle2,
  ChevronDown,
  Lock,
  Mail,
  Phone,
  ShieldCheck,
  Ticket,
  User,
} from "lucide-react";
import { api, BACKEND } from "../../lib/api";
import ProspectLogo from "../../components/ProspectLogo";
import ProspectLoader from "../../components/ProspectLoader";

const LOGIN_SLIDES = [
  "/login-slide-1.jpg",
  "/login-slide-2.jpg",
  "/login-slide-3.jpg",
];

function LoginContent() {
  const searchParams = useSearchParams();

  const paramVoucher = (searchParams.get("voucher") || "").trim().toUpperCase();
  const paramGuest = (searchParams.get("convidado") || "").trim();
  const paramMode = (searchParams.get("mode") || "").trim().toLowerCase();

  const initialVoucher = Boolean(
    paramVoucher || paramMode === "voucher" || paramMode === "register"
  );

  const [isVoucherMode, setIsVoucherMode] = useState(initialVoucher);
  const [isExpanded, setIsExpanded] = useState(initialVoucher);
  const [voucherCode, setVoucherCode] = useState(paramVoucher);
  const [voucherInfo, setVoucherInfo] = useState<any>(null);
  const [checkingVoucher, setCheckingVoucher] = useState(false);

  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [name, setName] = useState(paramGuest);
  const [phone, setPhone] = useState("");
  const [error, setError] = useState("");
  const [infoNotice, setInfoNotice] = useState("");
  const [loading, setLoading] = useState(false);
  const [loadingLabel, setLoadingLabel] = useState("Validando acesso...");
  const [savedUser, setSavedUser] = useState<any>(null);
  const [bgIndex, setBgIndex] = useState(0);

  // Fluxo "Esqueci minha senha" (código de 6 dígitos por e-mail via Resend)
  const [forgotStep, setForgotStep] = useState<"none" | "request" | "verify">("none");
  const [resetCode, setResetCode] = useState("");
  const [resetNewPass, setResetNewPass] = useState("");
  const [forgotLoading, setForgotLoading] = useState(false);

  // Pré-aquece o backend em nuvem (Render) assim que a tela de login abre,
  // evitando travamentos por cold-start na hora em que o usuário clica em Entrar.
  useEffect(() => {
    const controller = new AbortController();
    const timer = window.setTimeout(() => controller.abort(), 20000);
    fetch(`${BACKEND}/api/system/health`, {
      cache: "no-store",
      signal: controller.signal,
    }).catch(() => {});
    return () => {
      window.clearTimeout(timer);
      controller.abort();
    };
  }, []);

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
      setError(
        "Informe o código do voucher promocional para ativar os 7 dias gratuitos"
      );
      return;
    }

    setLoading(true);
    setLoadingLabel("Validando acesso...");
    setError("");

    const slowTimer = window.setTimeout(() => {
      setLoadingLabel("Acordando servidor em nuvem...");
    }, 4000);

    try {
      const apiPath = isVoucherMode ? "/api/auth/register" : "/api/auth/login";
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

      const attemptRequest = async (url: string, timeoutMs: number) => {
        const controller = new AbortController();
        const tid = window.setTimeout(() => controller.abort(), timeoutMs);
        try {
          return await fetch(url, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify(payload),
            signal: controller.signal,
          });
        } finally {
          window.clearTimeout(tid);
        }
      };

      const endpoints = [`${BACKEND}${apiPath}`, apiPath];
      let res: Response | null = null;
      let lastErr: unknown = null;

      for (let attempt = 0; attempt < 2; attempt++) {
        const targetUrl = endpoints[Math.min(attempt, endpoints.length - 1)];
        try {
          if (attempt > 0) {
            setLoadingLabel("Reconectando ao servidor...");
          }
          const candidate = await attemptRequest(targetUrl, attempt === 0 ? 25000 : 30000);
          // Retenta automaticamente se o Render estiver acordando (502/503/504)
          if (attempt === 0 && (candidate.status === 502 || candidate.status === 503 || candidate.status === 504)) {
            await new Promise((r) => window.setTimeout(r, 2500));
            continue;
          }
          res = candidate;
          break;
        } catch (err) {
          lastErr = err;
          if (attempt === 0) {
            await new Promise((r) => window.setTimeout(r, 1500));
          }
        }
      }

      if (!res) {
        const isAbort =
          lastErr instanceof Error && lastErr.name === "AbortError";
        throw new Error(
          isAbort
            ? "O servidor demorou para responder (inicializando na nuvem). Clique em Entrar novamente."
            : "Não foi possível conectar ao servidor agora. Tente novamente em instantes."
        );
      }

      const data = await res.json().catch(() => ({}));
      if (!res.ok) {
        throw new Error(
          data.detail ||
            (res.status >= 500
              ? "Servidor inicializando na nuvem. Tente novamente em alguns segundos."
              : isVoucherMode
              ? "Não foi possível ativar o voucher"
              : "E-mail ou senha incorretos")
        );
      }

      if (data.success && data.user) {
        setLoadingLabel("Acesso liberado! Abrindo painel...");
        if (data.token) {
          localStorage.setItem("authToken", data.token);
        }
        localStorage.setItem("currentUser", JSON.stringify(data.user));
        window.location.href = "/painel";
      } else {
        throw new Error("Resposta inválida do servidor");
      }
    } catch (err: any) {
      setError(err?.message || "Sem conexão com o servidor");
      setLoading(false);
      setLoadingLabel("Validando acesso...");
    } finally {
      window.clearTimeout(slowTimer);
    }
  };

  const handleRequestResetCode = async (e: React.FormEvent) => {
    e.preventDefault();
    const cleanEmail = email.trim().toLowerCase();
    if (!cleanEmail || !cleanEmail.includes("@")) {
      setError("Informe um e-mail válido para receber o código.");
      return;
    }
    setForgotLoading(true);
    setError("");
    setInfoNotice("");
    try {
      const res = await api.forgotPassword(cleanEmail);
      const data = await res.json().catch(() => ({}));
      if (!res.ok) {
        throw new Error(data.detail || "Não foi possível enviar o código agora.");
      }
      setInfoNotice(
        data.message ||
          "Se o e-mail estiver cadastrado, enviamos um código de 6 dígitos válido por 15 minutos."
      );
      setForgotStep("verify");
    } catch (err: any) {
      setError(err?.message || "Erro ao solicitar redefinição de senha.");
    } finally {
      setForgotLoading(false);
    }
  };

  const handleConfirmResetPassword = async (e: React.FormEvent) => {
    e.preventDefault();
    const cleanEmail = email.trim().toLowerCase();
    const cleanCode = resetCode.replace(/\D/g, "");
    const cleanNew = resetNewPass.trim();
    if (cleanCode.length !== 6) {
      setError("Digite o código de 6 dígitos enviado para seu e-mail.");
      return;
    }
    if (cleanNew.length < 6) {
      setError("A nova senha deve ter pelo menos 6 caracteres.");
      return;
    }
    setForgotLoading(true);
    setError("");
    setInfoNotice("");
    try {
      const res = await api.resetPassword(cleanEmail, cleanCode, cleanNew);
      const data = await res.json().catch(() => ({}));
      if (!res.ok) {
        throw new Error(data.detail || "Código inválido ou expirado.");
      }
      setPassword("");
      setResetCode("");
      setResetNewPass("");
      setForgotStep("none");
      setInfoNotice("Senha redefinida com sucesso! Entre agora com sua nova senha.");
    } catch (err: any) {
      setError(err?.message || "Não foi possível redefinir sua senha.");
    } finally {
      setForgotLoading(false);
    }
  };

  const openLoginExpanded = () => {
    setIsVoucherMode(false);
    setForgotStep("none");
    setError("");
    setInfoNotice("");
    setIsExpanded(true);
  };

  const openVoucherExpanded = () => {
    setIsVoucherMode(true);
    setForgotStep("none");
    setError("");
    setInfoNotice("");
    setIsExpanded(true);
  };

  return (
    <div className="relative min-h-screen bg-[#090B0F] text-white flex flex-col justify-between overflow-hidden">
      {/* Carrossel Full-Bleed (Mulher sorrindo, Homem sorrindo, Os dois juntos) */}
      <div
        aria-hidden="true"
        className="pointer-events-none select-none absolute inset-0 z-0"
      >
        {LOGIN_SLIDES.map((src, idx) => (
          <img
            key={src}
            src={src}
            alt=""
            className={`absolute inset-0 w-full h-full object-cover object-[50%_18%] transition-opacity duration-1000 ease-in-out ${
              idx === bgIndex ? "opacity-100" : "opacity-0"
            }`}
          />
        ))}
        {/* Gradiente editorial estilo C6 Bank: centro limpo, topo e base suaves para contraste */}
        <div className="absolute inset-0 bg-gradient-to-b from-black/60 via-black/10 to-black/80" />
      </div>

      {/* Topo minimalista transparente com logo centralizada (estilo C6 Bank) */}
      <header className="relative z-10 w-full pt-6 pb-3 px-6">
        <div className="max-w-6xl mx-auto flex items-center justify-between">
          <div className="w-20 hidden sm:block" />
          <Link
            href="/"
            className="inline-flex flex-col items-center gap-1 mx-auto sm:mx-0"
          >
            <ProspectLogo height={30} forceTheme="dark" />
            <span className="text-[11px] tracking-wide text-white/80 font-normal">
              PNCP + Portal de Compras Públicas
            </span>
          </Link>
          <div className="w-20 hidden sm:flex justify-end">
            <Link
              href="/#planos"
              className="text-xs font-medium text-white/85 hover:text-white transition-colors"
            >
              Ver planos
            </Link>
          </div>
        </div>
      </header>

      {/* Espaço central livre para exibir a foto + Dock flutuante expansível na base */}
      <main className="relative z-10 flex-1 flex flex-col justify-end items-center px-4 pb-5 pt-28">
        <div className="w-full max-w-md space-y-3">
          {/* Banner de Voucher validado */}
          {voucherInfo?.valid && (
            <div className="rounded-2xl bg-[#11141B]/88 backdrop-blur-2xl border border-brand/50 p-4 space-y-1.5 shadow-2xl">
              <div className="flex items-center justify-between gap-2">
                <span className="inline-flex items-center gap-1.5 text-xs font-medium text-brand">
                  <Ticket size={15} strokeWidth={1.5} />
                  Convite promocional confirmado
                </span>
                <span className="px-2 py-0.5 rounded bg-emerald-500/20 text-emerald-300 text-[11px] font-medium tabular-nums">
                  {voucherInfo.days_valid} dias gratuitos
                </span>
              </div>
              <p className="text-xs text-white font-medium">
                {voucherInfo.recipient_name
                  ? `Liberado para ${voucherInfo.recipient_name}`
                  : `Código ${voucherInfo.code} pronto para ativação`}
              </p>
              {voucherInfo.promo_copy && (
                <p className="text-[11px] text-white/75 leading-relaxed">
                  {voucherInfo.promo_copy}
                </p>
              )}
            </div>
          )}

          {/* Dock Flutuante Estilo C6 Bank (Compacto -> Expande ao clicar) */}
          <div className="bg-[#11141B]/84 backdrop-blur-2xl border border-white/15 rounded-3xl p-5 sm:p-6 shadow-2xl transition-all duration-300">
            {!isExpanded ? (
              <div className="space-y-4">
                <div className="flex items-center justify-between gap-3">
                  <div className="min-w-0">
                    <p className="text-base font-semibold text-white truncate">
                      {savedUser
                        ? `Olá, ${savedUser.name || savedUser.email}`
                        : "Acesse o Prospect-On"}
                    </p>
                    <p className="text-xs text-white/70 truncate">
                      {savedUser
                        ? savedUser.email
                        : "Do edital ao lance vencedor com IA"}
                    </p>
                  </div>

                  {/* Indicadores sutis do carrossel */}
                  <div className="flex items-center gap-1.5 shrink-0">
                    {LOGIN_SLIDES.map((_, i) => (
                      <button
                        key={i}
                        type="button"
                        onClick={() => setBgIndex(i)}
                        aria-label={`Slide ${i + 1}`}
                        className={`h-1.5 rounded-full transition-all cursor-pointer ${
                          i === bgIndex
                            ? "w-5 bg-brand"
                            : "w-1.5 bg-white/35 hover:bg-white/60"
                        }`}
                      />
                    ))}
                  </div>
                </div>

                {savedUser ? (
                  <div className="space-y-2.5">
                    <button
                      type="button"
                      onClick={() => {
                        window.location.href = "/captacao-oportunidades";
                      }}
                      className="w-full h-12 rounded-xl bg-brand hover:bg-brand-hover text-white text-sm font-semibold inline-flex items-center justify-center gap-2 cursor-pointer transition-colors shadow-lg"
                    >
                      <span>Acessar conta</span>
                      <ArrowRight size={16} strokeWidth={1.75} />
                    </button>
                    <button
                      type="button"
                      onClick={() => {
                        localStorage.removeItem("currentUser");
                        setSavedUser(null);
                        openLoginExpanded();
                      }}
                      className="w-full h-11 rounded-xl bg-white/10 hover:bg-white/15 border border-white/15 text-white text-xs font-medium inline-flex items-center justify-center gap-2 cursor-pointer transition-colors"
                    >
                      <span>Entrar com outra conta ou voucher</span>
                    </button>
                  </div>
                ) : (
                  <div className="space-y-2.5">
                    <button
                      type="button"
                      onClick={openLoginExpanded}
                      className="w-full h-12 rounded-xl bg-brand hover:bg-brand-hover text-white text-sm font-semibold inline-flex items-center justify-center gap-2 cursor-pointer transition-colors shadow-lg"
                    >
                      <span>Acessar conta</span>
                      <ArrowRight size={16} strokeWidth={1.75} />
                    </button>

                    <button
                      type="button"
                      onClick={openVoucherExpanded}
                      className="w-full h-11 rounded-xl bg-white/10 hover:bg-white/15 border border-white/15 text-white text-xs font-medium inline-flex items-center justify-center gap-2 cursor-pointer transition-colors"
                    >
                      <Ticket size={14} strokeWidth={1.5} className="text-brand" />
                      <span>Ativar voucher de 7 dias gratuitos</span>
                    </button>
                  </div>
                )}
              </div>
            ) : (
              <div className="space-y-4">
                {/* Cabeçalho do modo expandido com botão de recolher */}
                <div className="flex items-start justify-between gap-2">
                  <div>
                    <h1 className="text-lg font-semibold text-white tracking-tight">
                      {isVoucherMode
                        ? "Ativar voucher de 7 dias"
                        : "Acessar o Prospect-On"}
                    </h1>
                    <p className="text-xs text-white/70">
                      {isVoucherMode
                        ? "Crie seu acesso com o código recebido"
                        : "Informe seu e-mail e senha cadastrados"}
                    </p>
                  </div>
                  <button
                    type="button"
                    onClick={() => setIsExpanded(false)}
                    className="h-8 px-2.5 rounded-lg bg-white/10 hover:bg-white/15 text-white/85 hover:text-white text-xs inline-flex items-center gap-1 cursor-pointer shrink-0 transition-colors"
                    title="Recolher para ver a foto"
                  >
                    <ChevronDown size={15} />
                    <span>Recolher</span>
                  </button>
                </div>

                {/* Alternância Entrar / Voucher */}
                <div className="grid grid-cols-2 rounded-xl bg-white/8 p-1 border border-white/10">
                  <button
                    type="button"
                    onClick={() => {
                      setIsVoucherMode(false);
                      setError("");
                    }}
                    className={`h-8 rounded-lg text-xs font-medium transition-colors cursor-pointer ${
                      !isVoucherMode
                        ? "bg-white text-zinc-900 shadow-sm"
                        : "text-white/75 hover:text-white"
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
                    className={`h-8 rounded-lg text-xs font-medium transition-colors cursor-pointer ${
                      isVoucherMode
                        ? "bg-white text-zinc-900 shadow-sm"
                        : "text-white/75 hover:text-white"
                    }`}
                  >
                    Tenho um voucher
                  </button>
                </div>

                {error && (
                  <div className="p-3 rounded-xl bg-rose-500/20 border border-rose-400/40 text-rose-100 text-xs font-medium text-center">
                    {error}
                  </div>
                )}

                <form onSubmit={handleSubmit} className="space-y-3">
                  {isVoucherMode && (
                    <>
                      <div className="space-y-1">
                        <label className="text-xs font-medium text-white/85">
                          Código do voucher / cupom
                        </label>
                        <div className="flex gap-2">
                          <div className="relative flex-1">
                            <Ticket
                              size={15}
                              strokeWidth={1.5}
                              className="absolute left-3 top-1/2 -translate-y-1/2 text-white/55"
                            />
                            <input
                              type="text"
                              value={voucherCode}
                              onChange={(e) =>
                                setVoucherCode(e.target.value.toUpperCase())
                              }
                              placeholder="EX: PROSPECT-7DIAS"
                              required
                              className="w-full h-10 pl-9 pr-3 rounded-xl bg-white/10 border border-white/20 text-xs font-mono text-white placeholder:text-white/45 outline-none focus:border-brand"
                            />
                          </div>
                          <button
                            type="button"
                            onClick={handleCheckVoucherManual}
                            disabled={checkingVoucher || !voucherCode.trim()}
                            className="h-10 px-3 rounded-xl bg-white/12 hover:bg-white/20 border border-white/20 text-xs font-medium text-white cursor-pointer disabled:opacity-50"
                          >
                            {checkingVoucher ? "..." : "Validar"}
                          </button>
                        </div>
                      </div>

                      <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
                        <div className="space-y-1">
                          <label className="text-xs font-medium text-white/85">
                            Seu nome ou empresa
                          </label>
                          <div className="relative">
                            <User
                              size={15}
                              strokeWidth={1.5}
                              className="absolute left-3 top-1/2 -translate-y-1/2 text-white/55"
                            />
                            <input
                              type="text"
                              value={name}
                              onChange={(e) => setName(e.target.value)}
                              placeholder="Razão social ou nome"
                              required
                              className="w-full h-10 pl-9 pr-3 rounded-xl bg-white/10 border border-white/20 text-xs text-white placeholder:text-white/45 outline-none focus:border-brand"
                            />
                          </div>
                        </div>

                        <div className="space-y-1">
                          <label className="text-xs font-medium text-white/85">
                            WhatsApp
                          </label>
                          <div className="relative">
                            <Phone
                              size={15}
                              strokeWidth={1.5}
                              className="absolute left-3 top-1/2 -translate-y-1/2 text-white/55"
                            />
                            <input
                              type="text"
                              value={phone}
                              onChange={(e) => setPhone(e.target.value)}
                              placeholder="(11) 99999-9999"
                              className="w-full h-10 pl-9 pr-3 rounded-xl bg-white/10 border border-white/20 text-xs text-white placeholder:text-white/45 outline-none focus:border-brand tabular-nums"
                            />
                          </div>
                        </div>
                      </div>
                    </>
                  )}

                  <div className="space-y-1">
                    <label className="text-xs font-medium text-white/85">
                      E-mail
                    </label>
                    <div className="relative">
                      <Mail
                        size={15}
                        strokeWidth={1.5}
                        className="absolute left-3 top-1/2 -translate-y-1/2 text-white/55"
                      />
                      <input
                        type="email"
                        value={email}
                        onChange={(e) => setEmail(e.target.value)}
                        placeholder="seu@email.com"
                        required
                        className="w-full h-10 pl-9 pr-3 rounded-xl bg-white/10 border border-white/20 text-sm text-white placeholder:text-white/45 outline-none focus:border-brand"
                      />
                    </div>
                  </div>

                  {infoNotice && (
                    <div className="p-2.5 rounded-xl bg-emerald-500/15 border border-emerald-400/35 text-emerald-200 text-xs leading-relaxed">
                      {infoNotice}
                    </div>
                  )}

                  {forgotStep === "none" ? (
                    <>
                      <div className="space-y-1">
                        <div className="flex items-center justify-between">
                          <label className="text-xs font-medium text-white/85">
                            Senha
                          </label>
                          {!isVoucherMode && (
                            <button
                              type="button"
                              onClick={() => {
                                setForgotStep("request");
                                setError("");
                                setInfoNotice("");
                              }}
                              className="text-[11px] font-medium text-white/70 hover:text-white underline underline-offset-2 cursor-pointer"
                            >
                              Esqueci minha senha
                            </button>
                          )}
                        </div>
                        <div className="relative">
                          <Lock
                            size={15}
                            strokeWidth={1.5}
                            className="absolute left-3 top-1/2 -translate-y-1/2 text-white/55"
                          />
                          <input
                            type="password"
                            value={password}
                            onChange={(e) => setPassword(e.target.value)}
                            placeholder="••••••••"
                            required
                            className="w-full h-10 pl-9 pr-3 rounded-xl bg-white/10 border border-white/20 text-sm text-white placeholder:text-white/45 outline-none focus:border-brand"
                          />
                        </div>
                      </div>

                      <button
                        type="submit"
                        disabled={loading}
                        className="w-full h-11 rounded-xl bg-brand hover:bg-brand-hover text-white text-sm font-semibold inline-flex items-center justify-center gap-2 cursor-pointer disabled:opacity-50 transition-colors shadow-lg"
                      >
                        <span>
                          {loading
                            ? loadingLabel
                            : isVoucherMode
                            ? "Ativar voucher e entrar"
                            : "Entrar no sistema"}
                        </span>
                        <ArrowRight size={15} strokeWidth={1.75} />
                      </button>
                    </>
                  ) : forgotStep === "request" ? (
                    <div className="space-y-3 pt-1">
                      <p className="text-xs text-white/75 leading-relaxed">
                        Enviaremos um código de 6 dígitos para o e-mail informado acima para você criar uma nova senha.
                      </p>
                      <button
                        type="button"
                        onClick={handleRequestResetCode}
                        disabled={forgotLoading}
                        className="w-full h-11 rounded-xl bg-brand hover:bg-brand-hover text-white text-sm font-semibold inline-flex items-center justify-center gap-2 cursor-pointer disabled:opacity-50 transition-colors shadow-lg"
                      >
                        <span>{forgotLoading ? "Enviando código..." : "Enviar código por e-mail"}</span>
                        <ArrowRight size={15} strokeWidth={1.75} />
                      </button>
                      <button
                        type="button"
                        onClick={() => {
                          setForgotStep("none");
                          setError("");
                          setInfoNotice("");
                        }}
                        className="w-full text-center text-xs text-white/70 hover:text-white cursor-pointer"
                      >
                        Voltar para o login
                      </button>
                    </div>
                  ) : (
                    <div className="space-y-3 pt-1">
                      <div className="space-y-1">
                        <label className="text-xs font-medium text-white/85">
                          Código de 6 dígitos (recebido no e-mail)
                        </label>
                        <input
                          type="text"
                          inputMode="numeric"
                          maxLength={6}
                          value={resetCode}
                          onChange={(e) => setResetCode(e.target.value.replace(/\D/g, "").slice(0, 6))}
                          placeholder="000000"
                          className="w-full h-10 px-3 rounded-xl bg-white/10 border border-white/20 text-sm font-mono tracking-widest text-white placeholder:text-white/45 outline-none focus:border-brand"
                        />
                      </div>
                      <div className="space-y-1">
                        <label className="text-xs font-medium text-white/85">
                          Nova senha (mín. 6 caracteres)
                        </label>
                        <div className="relative">
                          <Lock
                            size={15}
                            strokeWidth={1.5}
                            className="absolute left-3 top-1/2 -translate-y-1/2 text-white/55"
                          />
                          <input
                            type="password"
                            value={resetNewPass}
                            onChange={(e) => setResetNewPass(e.target.value)}
                            placeholder="Crie sua nova senha"
                            className="w-full h-10 pl-9 pr-3 rounded-xl bg-white/10 border border-white/20 text-sm text-white placeholder:text-white/45 outline-none focus:border-brand"
                          />
                        </div>
                      </div>
                      <button
                        type="button"
                        onClick={handleConfirmResetPassword}
                        disabled={forgotLoading}
                        className="w-full h-11 rounded-xl bg-brand hover:bg-brand-hover text-white text-sm font-semibold inline-flex items-center justify-center gap-2 cursor-pointer disabled:opacity-50 transition-colors shadow-lg"
                      >
                        <span>{forgotLoading ? "Salvando nova senha..." : "Redefinir senha"}</span>
                        <ArrowRight size={15} strokeWidth={1.75} />
                      </button>
                      <button
                        type="button"
                        onClick={() => {
                          setForgotStep("none");
                          setError("");
                          setInfoNotice("");
                        }}
                        className="w-full text-center text-xs text-white/70 hover:text-white cursor-pointer"
                      >
                        Voltar para o login
                      </button>
                    </div>
                  )}
                </form>

                <div className="pt-2.5 border-t border-white/10 text-center">
                  <Link
                    href="/#planos"
                    className="inline-flex items-center gap-1.5 text-xs font-medium text-white/80 hover:text-white transition-colors"
                  >
                    <CheckCircle2 size={14} strokeWidth={1.5} className="text-brand" />
                    <span>Conhecer os planos e contratar acesso</span>
                  </Link>
                </div>
              </div>
            )}
          </div>
        </div>
      </main>

      {/* Rodapé discreto e legível sobre o gradiente escuro da base */}
      <footer className="relative z-10 py-3 px-6 text-[11px] text-white/75">
        <div className="max-w-6xl mx-auto flex flex-col sm:flex-row items-center justify-between gap-2">
          <span>
            © {new Date().getFullYear()} Prospect-On · Lei nº 13.709/2018 (LGPD)
          </span>
          <div className="flex items-center gap-5">
            <Link
              href="/politica-privacidade"
              className="hover:text-white transition-colors"
            >
              Política de privacidade
            </Link>
            <Link
              href="/termos-uso"
              className="hover:text-white transition-colors"
            >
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
        <ProspectLoader
          label="Carregando acesso seguro"
          sublabel="Prospect-On · Inteligência em Licitações"
        />
      }
    >
      <LoginContent />
    </Suspense>
  );
}
