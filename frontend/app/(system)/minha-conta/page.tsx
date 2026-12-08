"use client";

import { useState, useEffect } from "react";
import Link from "next/link";
import {
  User,
  Lock,
  Mail,
  Phone,
  FileText,
  CheckCircle,
  AlertCircle,
  ShieldCheck,
  Upload,
} from "lucide-react";
import { BACKEND } from "../../../lib/api";

const ADMIN_EMAIL = "jonatasprojetos2013@gmail.com";

export default function MinhaContaPage() {
  const [currentUser, setCurrentUser] = useState<any>(null);
  const [avatarUrl, setAvatarUrl] = useState("");
  const [name, setName] = useState("");
  const [email, setEmail] = useState("");
  const [phone, setPhone] = useState("");
  const [document, setDocument] = useState("");
  const [password, setPassword] = useState("");
  const [confirmPassword, setConfirmPassword] = useState("");

  const [loading, setLoading] = useState(false);
  const [successMsg, setSuccessMsg] = useState("");
  const [errorMsg, setErrorMsg] = useState("");

  useEffect(() => {
    const userJson = localStorage.getItem("currentUser");
    if (userJson) {
      const user = JSON.parse(userJson);
      setCurrentUser(user);
      const emailKey = String(user?.email || "").trim().toLowerCase();
      const savedAvatar = emailKey
        ? localStorage.getItem(`userAvatar:${emailKey}`)
        : "";
      setAvatarUrl(
        user.avatar_url || user.picture || user.photo_url || savedAvatar || ""
      );
      setName(user.name || "");
      setEmail(user.email || "");
      setPhone(user.phone || "");
      setDocument(user.document || "");
    }
  }, []);

  const handleAvatarFile = (file?: File) => {
    if (!file) return;
    const reader = new FileReader();
    reader.onload = () => {
      const result = typeof reader.result === "string" ? reader.result : "";
      if (!result) return;
      setAvatarUrl(result);
      const emailKey = String(currentUser?.email || email || "")
        .trim()
        .toLowerCase();
      if (emailKey) {
        localStorage.setItem(`userAvatar:${emailKey}`, result);
      }
      try {
        const updated = { ...currentUser, avatar_url: result };
        localStorage.setItem("currentUser", JSON.stringify(updated));
        setCurrentUser(updated);
      } catch {}
      window.dispatchEvent(new Event("userprofilechange"));
    };
    reader.readAsDataURL(file);
  };

  const handleRemoveAvatar = () => {
    setAvatarUrl("");
    const emailKey = String(currentUser?.email || email || "")
      .trim()
      .toLowerCase();
    if (emailKey) {
      localStorage.removeItem(`userAvatar:${emailKey}`);
    }
    try {
      const updated = { ...currentUser };
      delete updated.avatar_url;
      localStorage.setItem("currentUser", JSON.stringify(updated));
      setCurrentUser(updated);
    } catch {}
    window.dispatchEvent(new Event("userprofilechange"));
  };

  const handleUpdateProfile = async (e: React.FormEvent) => {
    e.preventDefault();
    setErrorMsg("");
    setSuccessMsg("");

    if (!name.trim()) {
      setErrorMsg("O nome é obrigatório");
      return;
    }

    if (password && password !== confirmPassword) {
      setErrorMsg("As senhas não coincidem");
      return;
    }

    setLoading(true);
    try {
      const res = await fetch(`${BACKEND}/api/users/profile`, {
        method: "PUT",
        headers: {
          "Content-Type": "application/json",
          "X-User-Id": currentUser.id.toString(),
        },
        body: JSON.stringify({
          name: name.trim(),
          phone: phone.trim(),
          document: document.trim(),
          password: password ? password.trim() : null,
        }),
      });

      if (!res.ok) {
        const errData = await res.json().catch(() => ({}));
        throw new Error(errData.detail || "Erro ao atualizar o cadastro");
      }

      const data = await res.json();
      if (data.success && data.user) {
        const updatedUser = avatarUrl
          ? { ...data.user, avatar_url: avatarUrl }
          : data.user;
        localStorage.setItem("currentUser", JSON.stringify(updatedUser));
        window.dispatchEvent(new Event("userprofilechange"));
        setCurrentUser(updatedUser);
        setPassword("");
        setConfirmPassword("");
        setSuccessMsg("Cadastro pessoal atualizado com sucesso");
        setTimeout(() => setSuccessMsg(""), 4000);
      }
    } catch (err: any) {
      console.error(err);
      setErrorMsg(err.message || "Falha ao conectar com o servidor");
    } finally {
      setLoading(false);
    }
  };

  if (!currentUser) return null;

  const isAdmin =
    String(email || "").trim().toLowerCase() === ADMIN_EMAIL;

  return (
    <div className="max-w-5xl mx-auto space-y-6 pb-12">
      {/* Cabeçalho */}
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-3">
        <div>
          <h1 className="text-2xl font-semibold text-ink tracking-tight flex items-center gap-2.5">
            <User size={20} strokeWidth={1.5} className="text-brand-ink" />
            <span>Minha conta</span>
          </h1>
          <p className="text-xs text-ink-muted mt-1">
            Dados pessoais, foto de perfil e credenciais de acesso
          </p>
        </div>

        <Link
          href="/captacao-oportunidades?tab=vault"
          className="h-9 px-3.5 rounded-lg bg-surface hover:bg-elevated border border-hairline text-xs font-medium text-ink-secondary hover:text-ink inline-flex items-center gap-2 transition-colors self-start sm:self-auto"
        >
          <ShieldCheck size={15} strokeWidth={1.5} className="text-brand-ink" />
          <span>Empresas e certidões no Cofre da Laura</span>
        </Link>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-3 gap-6 items-start">
        {/* Resumo do usuário */}
        <div className="bg-elevated border border-hairline rounded-xl p-6 flex flex-col items-center text-center space-y-4">
          {avatarUrl ? (
            <img
              src={avatarUrl}
              alt={name || "Avatar"}
              className="w-20 h-20 rounded-full object-cover border border-hairline"
            />
          ) : (
            <div className="w-20 h-20 rounded-full bg-surface border border-hairline flex items-center justify-center text-ink text-2xl font-medium">
              {(name || email || "U").slice(0, 2).toUpperCase()}
            </div>
          )}

          <div className="space-y-1">
            <h2 className="text-base font-semibold text-ink leading-tight">
              {name || "Usuário"}
            </h2>
            <p className="text-xs text-ink-muted">
              {isAdmin ? "Administrador" : "Usuário"}
            </p>
          </div>

          <div className="w-full border-t border-hairline pt-4 text-xs text-ink-secondary text-left space-y-2.5">
            <p className="flex items-center gap-2">
              <Mail size={14} strokeWidth={1.5} className="text-ink-muted shrink-0" />
              <span className="truncate">{email}</span>
            </p>
            {phone && (
              <p className="flex items-center gap-2">
                <Phone size={14} strokeWidth={1.5} className="text-ink-muted shrink-0" />
                <span className="tabular-nums">{phone}</span>
              </p>
            )}
            {document && (
              <p className="flex items-center gap-2">
                <FileText size={14} strokeWidth={1.5} className="text-ink-muted shrink-0" />
                <span className="tabular-nums">{document}</span>
              </p>
            )}
          </div>
        </div>

        {/* Formulário pessoal */}
        <div className="md:col-span-2 bg-elevated border border-hairline rounded-xl p-6">
          <form onSubmit={handleUpdateProfile} className="space-y-6">
            <h2 className="text-base font-semibold text-ink pb-3 border-b border-hairline">
              Dados pessoais e foto
            </h2>

            {/* Upload de foto (desktop/celular; futuro login Google herda automaticamente) */}
            <div className="flex flex-wrap items-center gap-4">
              {avatarUrl ? (
                <img
                  src={avatarUrl}
                  alt={name || "Avatar"}
                  className="w-14 h-14 rounded-full object-cover border border-hairline shrink-0"
                />
              ) : (
                <div className="w-14 h-14 rounded-full bg-surface border border-hairline flex items-center justify-center text-sm font-medium text-ink shrink-0">
                  {(name || email || "US").slice(0, 2).toUpperCase()}
                </div>
              )}

              <div className="space-y-1.5">
                <div className="flex flex-wrap items-center gap-2">
                  <label className="h-9 px-3.5 rounded-lg bg-surface hover:bg-canvas border border-hairline text-xs font-medium text-ink inline-flex items-center gap-2 cursor-pointer transition-colors">
                    <Upload size={14} strokeWidth={1.5} className="text-ink-muted" />
                    <span>Enviar foto do dispositivo</span>
                    <input
                      type="file"
                      accept="image/*"
                      className="hidden"
                      onChange={(e) => handleAvatarFile(e.target.files?.[0])}
                    />
                  </label>
                  {avatarUrl && (
                    <button
                      type="button"
                      onClick={handleRemoveAvatar}
                      className="h-9 px-3 rounded-lg text-xs text-ink-muted hover:text-ink cursor-pointer"
                    >
                      Remover foto
                    </button>
                  )}
                </div>
                <p className="text-[11px] text-ink-muted">
                  Aceita imagens do computador ou celular (JPG, PNG, WebP)
                </p>
              </div>
            </div>

            {successMsg && (
              <div className="flex items-center gap-2.5 p-3 bg-[var(--status-success-bg)] border border-hairline text-[var(--status-success)] rounded-lg text-xs font-medium">
                <CheckCircle size={15} strokeWidth={1.5} />
                <span>{successMsg}</span>
              </div>
            )}
            {errorMsg && (
              <div className="flex items-center gap-2.5 p-3 bg-[var(--status-danger-bg)] border border-hairline text-[var(--status-danger)] rounded-lg text-xs font-medium">
                <AlertCircle size={15} strokeWidth={1.5} />
                <span>{errorMsg}</span>
              </div>
            )}

            <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
              <div className="space-y-1.5">
                <label className="text-xs font-medium text-ink-secondary">
                  Nome completo
                </label>
                <div className="relative">
                  <User
                    className="absolute left-3.5 top-1/2 -translate-y-1/2 text-ink-muted"
                    size={16}
                    strokeWidth={1.5}
                  />
                  <input
                    type="text"
                    value={name}
                    onChange={(e) => setName(e.target.value)}
                    className="w-full h-10 bg-canvas border border-hairline-strong rounded-lg pl-10 pr-3 text-sm text-ink placeholder:text-ink-muted focus:border-brand outline-none"
                    placeholder="Seu nome"
                  />
                </div>
              </div>

              <div className="space-y-1.5">
                <label className="text-xs font-medium text-ink-secondary">
                  E-mail de acesso
                </label>
                <div className="relative">
                  <Mail
                    className="absolute left-3.5 top-1/2 -translate-y-1/2 text-ink-muted"
                    size={16}
                    strokeWidth={1.5}
                  />
                  <input
                    type="email"
                    value={email}
                    disabled
                    className="w-full h-10 bg-surface border border-hairline rounded-lg pl-10 pr-3 text-sm text-ink-muted outline-none cursor-not-allowed"
                  />
                </div>
              </div>

              <div className="space-y-1.5">
                <label className="text-xs font-medium text-ink-secondary">
                  Telefone / WhatsApp
                </label>
                <div className="relative">
                  <Phone
                    className="absolute left-3.5 top-1/2 -translate-y-1/2 text-ink-muted"
                    size={16}
                    strokeWidth={1.5}
                  />
                  <input
                    type="text"
                    value={phone}
                    onChange={(e) => setPhone(e.target.value)}
                    className="w-full h-10 bg-canvas border border-hairline-strong rounded-lg pl-10 pr-3 text-sm text-ink placeholder:text-ink-muted focus:border-brand outline-none tabular-nums"
                    placeholder="(11) 99999-9999"
                  />
                </div>
              </div>

              <div className="space-y-1.5">
                <label className="text-xs font-medium text-ink-secondary">
                  CPF
                </label>
                <div className="relative">
                  <FileText
                    className="absolute left-3.5 top-1/2 -translate-y-1/2 text-ink-muted"
                    size={16}
                    strokeWidth={1.5}
                  />
                  <input
                    type="text"
                    value={document}
                    onChange={(e) => setDocument(e.target.value)}
                    className="w-full h-10 bg-canvas border border-hairline-strong rounded-lg pl-10 pr-3 text-sm text-ink placeholder:text-ink-muted focus:border-brand outline-none tabular-nums"
                    placeholder="000.000.000-00"
                  />
                </div>
              </div>
            </div>

            <div className="pt-4 border-t border-hairline space-y-4">
              <h3 className="text-sm font-medium text-ink">
                Alterar senha de acesso
              </h3>

              <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
                <div className="space-y-1.5">
                  <label className="text-xs font-medium text-ink-secondary">
                    Nova senha
                  </label>
                  <div className="relative">
                    <Lock
                      className="absolute left-3.5 top-1/2 -translate-y-1/2 text-ink-muted"
                      size={16}
                      strokeWidth={1.5}
                    />
                    <input
                      type="password"
                      value={password}
                      onChange={(e) => setPassword(e.target.value)}
                      className="w-full h-10 bg-canvas border border-hairline-strong rounded-lg pl-10 pr-3 text-sm text-ink placeholder:text-ink-muted focus:border-brand outline-none"
                      placeholder="Deixe em branco para manter"
                    />
                  </div>
                </div>

                <div className="space-y-1.5">
                  <label className="text-xs font-medium text-ink-secondary">
                    Confirmar nova senha
                  </label>
                  <div className="relative">
                    <Lock
                      className="absolute left-3.5 top-1/2 -translate-y-1/2 text-ink-muted"
                      size={16}
                      strokeWidth={1.5}
                    />
                    <input
                      type="password"
                      value={confirmPassword}
                      onChange={(e) => setConfirmPassword(e.target.value)}
                      className="w-full h-10 bg-canvas border border-hairline-strong rounded-lg pl-10 pr-3 text-sm text-ink placeholder:text-ink-muted focus:border-brand outline-none"
                      placeholder="Repita a nova senha"
                    />
                  </div>
                </div>
              </div>
            </div>

            <div className="pt-2 flex justify-end">
              <button
                type="submit"
                disabled={loading}
                className="h-10 px-6 rounded-lg bg-brand hover:bg-brand-hover text-white font-medium text-xs transition-colors disabled:opacity-50 cursor-pointer"
              >
                {loading ? "Salvando..." : "Salvar cadastro"}
              </button>
            </div>
          </form>
        </div>
      </div>
    </div>
  );
}
