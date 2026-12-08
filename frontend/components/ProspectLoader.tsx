"use client";

import React from "react";
import ProspectLogo from "./ProspectLogo";

export default function ProspectLoader({
  label = "Carregando Prospect-On",
  sublabel = "Preparando inteligência em licitações",
  fullScreen = true,
}: {
  label?: string;
  sublabel?: string;
  fullScreen?: boolean;
}) {
  return (
    <div
      className={`${
        fullScreen ? "min-h-screen w-full" : "min-h-[320px] w-full"
      } bg-canvas text-ink flex flex-col items-center justify-center px-6 select-none`}
    >
      <div className="flex flex-col items-center gap-6">
        {/* Ícone orbital animado da marca Prospect-On */}
        <div className="relative w-24 h-24 flex items-center justify-center">
          {/* Halo suave pulsante */}
          <div className="absolute inset-0 rounded-full bg-brand/15 blur-xl animate-pulse" />
          {/* Anel externo giratório */}
          <svg
            className="absolute inset-0 w-24 h-24 animate-spin"
            style={{ animationDuration: "2.4s" }}
            viewBox="0 0 96 96"
            fill="none"
          >
            <circle
              cx="48"
              cy="48"
              r="43"
              stroke="currentColor"
              className="text-hairline"
              strokeWidth="2"
            />
            <path
              d="M48 5 A43 43 0 0 1 91 48"
              stroke="#D00000"
              strokeWidth="3"
              strokeLinecap="round"
            />
          </svg>
          {/* Anel interno contra-rotativo */}
          <svg
            className="absolute inset-2.5 w-[76px] h-[76px] animate-spin"
            style={{ animationDuration: "3.6s", animationDirection: "reverse" }}
            viewBox="0 0 76 76"
            fill="none"
          >
            <path
              d="M38 4 A34 34 0 0 0 10 57"
              stroke="#D00000"
              strokeOpacity="0.45"
              strokeWidth="2"
              strokeLinecap="round"
            />
          </svg>
          {/* Emblema central Prospect-On */}
          <div className="relative z-10 w-14 h-14 rounded-2xl bg-elevated border border-hairline shadow-lg flex items-center justify-center">
            <ProspectLogo variant="icon" height={34} />
          </div>
        </div>

        {/* Logomarca completa + barra luminosa */}
        <div className="flex flex-col items-center gap-3 text-center">
          <ProspectLogo height={28} />
          <div className="w-44 h-1 rounded-full bg-surface border border-hairline overflow-hidden">
            <div
              className="h-full w-1/2 rounded-full bg-gradient-to-r from-brand/40 via-brand to-brand/40 animate-pulse"
              style={{
                animation: "prospectSlide 1.3s ease-in-out infinite",
              }}
            />
          </div>
          <div className="space-y-0.5">
            <p className="text-xs font-medium text-ink">{label}</p>
            {sublabel && (
              <p className="text-[11px] text-ink-muted">{sublabel}</p>
            )}
          </div>
        </div>
      </div>

      <style jsx>{`
        @keyframes prospectSlide {
          0% {
            transform: translateX(-100%);
          }
          50% {
            transform: translateX(100%);
          }
          100% {
            transform: translateX(220%);
          }
        }
      `}</style>
    </div>
  );
}
