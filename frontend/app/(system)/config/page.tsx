"use client";

import React from "react";
import Link from "next/link";
import {
  Settings,
  BookOpen,
  Sun,
  Moon,
  Monitor,
  Smartphone,
  ArrowRight,
  Download,
  RefreshCw,
} from "lucide-react";
import { useTheme } from "../../../components/ThemeProvider";
import PwaInstallButton from "../../../components/PwaInstallButton";
import AppVersionButton, { APP_VERSION } from "../../../components/AppVersionButton";

export default function ConfigPage() {
  const { theme, toggleTheme, mounted } = useTheme();
  const [viewMode, setViewMode] = React.useState<"desktop" | "app">("desktop");

  React.useEffect(() => {
    const sync = () => {
      setViewMode(localStorage.getItem("viewMode") === "app" ? "app" : "desktop");
    };
    sync();
    window.addEventListener("viewmodechange", sync);
    return () => window.removeEventListener("viewmodechange", sync);
  }, []);

  const toggleViewMode = (mode: "desktop" | "app") => {
    setViewMode(mode);
    localStorage.setItem("viewMode", mode);
    window.dispatchEvent(new Event("viewmodechange"));
  };

  return (
    <div className="max-w-3xl mx-auto w-full space-y-6 pb-12">
      <div className="bg-elevated border border-hairline rounded-2xl p-5 sm:p-6 flex items-center justify-between gap-4">
        <div>
          <h1 className="text-lg sm:text-xl font-semibold text-ink flex items-center gap-2.5">
            <Settings size={20} strokeWidth={1.5} className="text-brand-ink shrink-0" />
            <span>Configurações do Sistema</span>
          </h1>
          <p className="text-xs text-ink-muted mt-1">
            Aparência, modo de exibição, aplicativo, manual dos agentes e atualizações.
          </p>
        </div>
        <span className="px-2.5 py-1 rounded-md bg-surface border border-hairline font-mono text-[11px] text-ink-secondary shrink-0">
          v{APP_VERSION.replace("-CLOUD", "")}
        </span>
      </div>

      <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
        {/* Aparência (Modo Claro / Escuro) */}
        <div className="bg-elevated border border-hairline rounded-xl p-5 flex flex-col justify-between gap-4">
          <div className="space-y-1">
            <h2 className="text-sm font-semibold text-ink flex items-center gap-2">
              {mounted && theme === "dark" ? (
                <Sun size={16} className="text-brand-ink" />
              ) : (
                <Moon size={16} className="text-brand-ink" />
              )}
              <span>Aparência</span>
            </h2>
            <p className="text-xs text-ink-muted">
              Alterne entre tema escuro e tema claro.
            </p>
          </div>
          <button
            type="button"
            onClick={toggleTheme}
            className="w-full h-10 px-4 rounded-lg bg-surface hover:bg-canvas border border-hairline-strong text-xs font-medium text-ink inline-flex items-center justify-between cursor-pointer transition-colors"
          >
            <span>{mounted && theme === "dark" ? "Ativar modo claro" : "Ativar modo escuro"}</span>
            <span className="font-mono text-[11px] text-ink-muted">
              {mounted && theme === "dark" ? "Escuro ativo" : "Claro ativo"}
            </span>
          </button>
        </div>

        {/* Modo de Exibição (Desktop / Aplicativo) */}
        <div className="bg-elevated border border-hairline rounded-xl p-5 flex flex-col justify-between gap-4">
          <div className="space-y-1">
            <h2 className="text-sm font-semibold text-ink flex items-center gap-2">
              {viewMode === "app" ? (
                <Monitor size={16} className="text-brand-ink" />
              ) : (
                <Smartphone size={16} className="text-brand-ink" />
              )}
              <span>Modo de exibição</span>
            </h2>
            <p className="text-xs text-ink-muted">
              Escolha entre layout completo de desktop ou compacto de aplicativo.
            </p>
          </div>
          <button
            type="button"
            onClick={() => toggleViewMode(viewMode === "app" ? "desktop" : "app")}
            className="w-full h-10 px-4 rounded-lg bg-surface hover:bg-canvas border border-hairline-strong text-xs font-medium text-ink inline-flex items-center justify-between cursor-pointer transition-colors"
          >
            <span>{viewMode === "app" ? "Alternar para Modo desktop" : "Alternar para Modo aplicativo"}</span>
            <span className="font-mono text-[11px] text-ink-muted">
              {viewMode === "app" ? "App" : "Desktop"}
            </span>
          </button>
        </div>

        {/* Baixar Aplicativo */}
        <div className="bg-elevated border border-hairline rounded-xl p-5 flex flex-col justify-between gap-4">
          <div className="space-y-1">
            <h2 className="text-sm font-semibold text-ink flex items-center gap-2">
              <Download size={16} className="text-brand-ink" />
              <span>Aplicativo no dispositivo</span>
            </h2>
            <p className="text-xs text-ink-muted">
              Instale o Prospect-On na tela inicial do celular ou computador.
            </p>
          </div>
          <PwaInstallButton className="w-full h-10 px-4 rounded-lg bg-surface hover:bg-canvas border border-hairline-strong text-xs font-medium text-ink inline-flex items-center justify-between cursor-pointer transition-colors" />
        </div>

        {/* Versão e Atualização do Sistema */}
        <div className="bg-elevated border border-hairline rounded-xl p-5 flex flex-col justify-between gap-4">
          <div className="space-y-1">
            <h2 className="text-sm font-semibold text-ink flex items-center gap-2">
              <RefreshCw size={16} className="text-brand-ink" />
              <span>Versão e atualização</span>
            </h2>
            <p className="text-xs text-ink-muted">
              Limpe o cache local e force a busca da versão mais recente.
            </p>
          </div>
          <AppVersionButton className="w-full h-10 px-4 rounded-lg bg-surface hover:bg-canvas border border-hairline-strong text-xs font-medium text-ink inline-flex items-center justify-between cursor-pointer transition-colors" />
        </div>
      </div>

      {/* Manual e Agentes */}
      <div className="bg-elevated border border-hairline rounded-xl p-5 flex flex-wrap items-center justify-between gap-4">
        <div className="flex items-start gap-3">
          <div className="w-10 h-10 rounded-lg bg-surface border border-hairline flex items-center justify-center shrink-0">
            <BookOpen size={18} className="text-brand-ink" />
          </div>
          <div>
            <h2 className="text-sm font-semibold text-ink">Manual e Agentes</h2>
            <p className="text-xs text-ink-muted mt-0.5">
              Veja como funcionam Argos, Laura, Dr. Li e as boas práticas no PNCP.
            </p>
          </div>
        </div>
        <Link
          href="/manual"
          className="h-10 px-4 rounded-lg bg-brand hover:bg-brand-hover text-white text-xs font-medium inline-flex items-center gap-2 shrink-0 transition-colors"
        >
          <span>Abrir manual</span>
          <ArrowRight size={14} />
        </Link>
      </div>
    </div>
  );
}
