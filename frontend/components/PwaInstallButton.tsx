"use client";

import React, { useEffect, useState } from "react";
import { Download, CheckCircle2, Smartphone, X } from "lucide-react";

interface BeforeInstallPromptEvent extends Event {
  prompt: () => Promise<void>;
  userChoice: Promise<{ outcome: "accepted" | "dismissed"; platform: string }>;
}

export default function PwaInstallButton({
  className = "",
  onAction,
}: {
  className?: string;
  onAction?: () => void;
}) {
  const [deferredPrompt, setDeferredPrompt] = useState<BeforeInstallPromptEvent | null>(null);
  const [isInstalled, setIsInstalled] = useState(false);
  const [showGuide, setShowGuide] = useState(false);
  const [isIos, setIsIos] = useState(false);

  useEffect(() => {
    if (typeof window === "undefined") return;

    const standalone =
      window.matchMedia?.("(display-mode: standalone)")?.matches ||
      (window.navigator as any)?.standalone === true;
    setIsInstalled(Boolean(standalone));
    setIsIos(/iphone|ipad|ipod/i.test(window.navigator.userAgent));

    if ("serviceWorker" in navigator) {
      navigator.serviceWorker.register("/sw.js").catch(() => {});
    }

    // Recupera o evento capturado globalmente no <head> antes do drawer abrir
    const globalPrompt = (window as any).__pwaInstallPrompt as BeforeInstallPromptEvent | null;
    if (globalPrompt) {
      setDeferredPrompt(globalPrompt);
    }

    const onBeforeInstall = (e: Event) => {
      e.preventDefault();
      (window as any).__pwaInstallPrompt = e;
      setDeferredPrompt(e as BeforeInstallPromptEvent);
    };
    const onPromptReady = () => {
      const p = (window as any).__pwaInstallPrompt as BeforeInstallPromptEvent | null;
      if (p) setDeferredPrompt(p);
    };
    const onInstalled = () => {
      setIsInstalled(true);
      setDeferredPrompt(null);
      (window as any).__pwaInstallPrompt = null;
      setShowGuide(false);
    };

    window.addEventListener("beforeinstallprompt", onBeforeInstall);
    window.addEventListener("pwapromptready", onPromptReady);
    window.addEventListener("appinstalled", onInstalled);
    return () => {
      window.removeEventListener("beforeinstallprompt", onBeforeInstall);
      window.removeEventListener("pwapromptready", onPromptReady);
      window.removeEventListener("appinstalled", onInstalled);
    };
  }, []);

  const handleInstallClick = async () => {
    const promptEvt =
      deferredPrompt || ((window as any).__pwaInstallPrompt as BeforeInstallPromptEvent | null);
    if (promptEvt) {
      await promptEvt.prompt();
      const choice = await promptEvt.userChoice;
      if (choice.outcome === "accepted") {
        setIsInstalled(true);
      }
      setDeferredPrompt(null);
      (window as any).__pwaInstallPrompt = null;
      onAction?.();
      return;
    }
    setShowGuide(true);
  };

  return (
    <>
      <button
        type="button"
        onClick={handleInstallClick}
        className={
          className ||
          "w-full flex items-center justify-between h-9 px-3 rounded-lg text-[13px] text-ink-secondary hover:text-ink hover:bg-elevated/60 font-normal border border-transparent transition-colors cursor-pointer"
        }
        title={isInstalled ? "Aplicativo instalado" : "Instalar Prospect-On no celular ou computador"}
      >
        <span className="inline-flex items-center gap-2.5 min-w-0">
          {isInstalled ? (
            <CheckCircle2 size={16} strokeWidth={1.5} className="text-[var(--status-success)] shrink-0" />
          ) : (
            <Download size={16} strokeWidth={1.5} className="text-brand-ink shrink-0" />
          )}
          <span className="truncate">
            {isInstalled ? "App instalado" : "Baixar aplicativo"}
          </span>
        </span>
      </button>

      {showGuide && (
        <div
          className="fixed inset-0 z-[120] bg-black/60 backdrop-blur-sm flex items-center justify-center p-4"
          onClick={() => setShowGuide(false)}
        >
          <div
            className="w-full max-w-sm rounded-2xl bg-elevated border border-hairline p-5 shadow-2xl space-y-4 text-ink"
            onClick={(e) => e.stopPropagation()}
          >
            <div className="flex items-start justify-between gap-2">
              <div className="flex items-center gap-2.5">
                <div className="w-9 h-9 rounded-xl bg-brand/15 text-brand-ink flex items-center justify-center shrink-0">
                  <Smartphone size={18} />
                </div>
                <div>
                  <h3 className="text-sm font-semibold text-ink">
                    {isInstalled ? "Prospect-On já instalado" : "Instalar Prospect-On"}
                  </h3>
                  <p className="text-[11px] text-ink-muted">
                    Acesso rápido em tela cheia com ícone na tela inicial
                  </p>
                </div>
              </div>
              <button
                type="button"
                onClick={() => setShowGuide(false)}
                className="w-7 h-7 rounded-lg text-ink-muted hover:text-ink hover:bg-surface inline-flex items-center justify-center cursor-pointer"
                aria-label="Fechar"
              >
                <X size={16} />
              </button>
            </div>

            {isInstalled ? (
              <p className="text-xs text-ink-secondary leading-relaxed">
                Você já está usando o aplicativo Prospect-On instalado neste dispositivo.
              </p>
            ) : isIos ? (
              <ol className="text-xs text-ink-secondary space-y-2 list-decimal pl-4 leading-relaxed">
                <li>
                  Toque no ícone de <strong>Compartilhar</strong> (quadrado com seta para cima) na barra do Safari.
                </li>
                <li>
                  Role para baixo e toque em <strong>Adicionar à Tela de Início</strong>.
                </li>
                <li>
                  Toque em <strong>Adicionar</strong> no canto superior direito.
                </li>
              </ol>
            ) : (
              <ol className="text-xs text-ink-secondary space-y-2 list-decimal pl-4 leading-relaxed">
                <li>
                  No Chrome ou Edge, clique no ícone <strong>Instalar</strong> na barra de endereço (ou no menu <strong>⋮</strong>).
                </li>
                <li>
                  Selecione <strong>Instalar aplicativo / Adicionar à tela inicial</strong>.
                </li>
                <li>
                  O ícone oficial do <strong>Prospect-On</strong> aparecerá imediatamente na sua tela inicial.
                </li>
              </ol>
            )}

            <button
              type="button"
              onClick={() => setShowGuide(false)}
              className="w-full h-9 rounded-lg bg-brand hover:bg-brand-hover text-white text-xs font-semibold cursor-pointer transition-colors"
            >
              Entendi
            </button>
          </div>
        </div>
      )}
    </>
  );
}
