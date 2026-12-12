"use client";

import React, { useState } from "react";
import { RefreshCw, CheckCircle2 } from "lucide-react";
import { BACKEND } from "../lib/api";

export const APP_VERSION = "9.0.0-CLOUD";

export default function AppVersionButton({
  className = "",
}: {
  className?: string;
}) {
  const [updating, setUpdating] = useState(false);
  const [statusMsg, setStatusMsg] = useState<string | null>(null);

  const handleForceUpdate = async () => {
    if (updating) return;
    setUpdating(true);
    setStatusMsg("Buscando atualização...");

    try {
      // 1. Limpar todos os caches do PWA / Service Worker
      if (typeof window !== "undefined" && "caches" in window) {
        const keys = await caches.keys();
        await Promise.all(keys.map((k) => caches.delete(k)));
      }

      // 2. Forçar ativação ou desregistro dos Service Workers antigos para garantir bundle novo no mobile PWA
      if (typeof navigator !== "undefined" && "serviceWorker" in navigator) {
        const regs = await navigator.serviceWorker.getRegistrations();
        await Promise.all(
          regs.map(async (r) => {
            try {
              r.active?.postMessage({ type: "CLEAR_CACHE" });
              r.waiting?.postMessage({ type: "SKIP_WAITING" });
              await r.update();
              await r.unregister();
            } catch {
              await r.unregister().catch(() => {});
            }
          })
        );
      }

      // 3. Pingar manifest e endpoint de versão do backend com cache-busting
      let remoteVersion = APP_VERSION.replace("-CLOUD", "");
      const [, versionRes] = await Promise.allSettled([
        fetch(`/manifest.json?ts=${Date.now()}`, { cache: "no-store" }),
        fetch(`${BACKEND}/api/system/version?ts=${Date.now()}`, { cache: "no-store" }),
      ]);

      if (versionRes.status === "fulfilled" && versionRes.value.ok) {
        const data = await versionRes.value.json().catch(() => null);
        if (data?.version) {
          remoteVersion = String(data.version);
        }
      }

      setStatusMsg(`Atualizado (v${remoteVersion})`);

      // 4. Recarregar página com cache-busting para aplicar bundle, ícones e cores novas
      setTimeout(() => {
        const url = new URL(window.location.href);
        url.searchParams.set("_v", String(Date.now()));
        window.location.replace(url.toString());
      }, 900);
    } catch {
      setUpdating(false);
      setStatusMsg(null);
      window.location.reload();
    }
  };

  return (
    <button
      type="button"
      onClick={handleForceUpdate}
      disabled={updating}
      className={
        className ||
        "w-full flex items-center justify-between h-9 px-3 rounded-lg text-[13px] text-ink-secondary hover:text-ink hover:bg-elevated/60 font-normal border border-transparent transition-colors cursor-pointer disabled:opacity-60"
      }
      title="Limpar cache e buscar a versão mais recente do sistema"
    >
      <span className="inline-flex items-center gap-2.5 min-w-0">
        {statusMsg && !updating ? (
          <CheckCircle2 size={16} strokeWidth={1.5} className="text-[var(--status-success)] shrink-0" />
        ) : (
          <RefreshCw
            size={16}
            strokeWidth={1.5}
            className={`text-ink-muted shrink-0 ${updating ? "animate-spin text-brand-ink" : ""}`}
          />
        )}
        <span className="truncate">
          {statusMsg || "Atualizar sistema"}
        </span>
      </span>
      <span className="font-mono text-[10px] text-ink-muted shrink-0">
        v{APP_VERSION.replace("-CLOUD", "")}
      </span>
    </button>
  );
}
