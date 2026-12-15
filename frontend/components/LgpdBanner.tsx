"use client";

import React, { useEffect, useState } from "react";
import Link from "next/link";

const CONSENT_KEY = "prospect_lgpd_consent";

export default function LgpdBanner() {
  const [visible, setVisible] = useState(false);

  useEffect(() => {
    try {
      const saved = localStorage.getItem(CONSENT_KEY);
      if (saved !== "accepted") setVisible(true);
    } catch {
      setVisible(true);
    }
  }, []);

  if (!visible) return null;

  const handleAccept = () => {
    try {
      localStorage.setItem(CONSENT_KEY, "accepted");
    } catch {}
    setVisible(false);
  };

  return (
    <div
      role="dialog"
      aria-label="Aviso de Privacidade e LGPD"
      className="fixed bottom-4 left-1/2 -translate-x-1/2 w-[calc(100%-24px)] max-w-3xl z-50 rounded-xl bg-white/[0.97] dark:bg-[#0B0E14]/[0.97] backdrop-blur-xl border border-slate-200 dark:border-white/15 p-4 shadow-[0_12px_40px_rgba(0,0,0,0.45)] flex flex-col sm:flex-row sm:items-center justify-between gap-3"
    >
      <p className="text-xs text-ink-secondary leading-relaxed">
        Utilizamos armazenamento local essencial para manter sua sessão, preferências de tema e
        segurança em conformidade com a{" "}
        <strong className="font-medium text-ink">LGPD (Lei nº 13.709/2018)</strong>. Consulte nossa{" "}
        <Link href="/politica-privacidade" className="text-brand-ink underline">
          Política de Privacidade
        </Link>{" "}
        e{" "}
        <Link href="/termos-uso" className="text-brand-ink underline">
          Termos de Uso
        </Link>
        .
      </p>

      <button
        type="button"
        onClick={handleAccept}
        className="h-9 px-4 rounded-lg bg-brand hover:bg-brand-hover text-white text-xs font-medium shrink-0 cursor-pointer transition-colors"
      >
        Entendi e concordo
      </button>
    </div>
  );
}
