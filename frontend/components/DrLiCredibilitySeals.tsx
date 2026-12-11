"use client";

import React from "react";
import { ExternalLink, Scale } from "lucide-react";

interface DrLiCredibilitySealsProps {
  compact?: boolean;
}

function SealReceitaSvg({ size = 38 }: { size?: number }) {
  return (
    <svg width={size} height={size} viewBox="0 0 48 48" fill="none" aria-hidden="true" className="shrink-0">
      <defs>
        <linearGradient id="rfbGold" x1="6" y1="4" x2="42" y2="44" gradientUnits="userSpaceOnUse">
          <stop offset="0%" stopColor="#FBBF24" />
          <stop offset="55%" stopColor="#E04400" />
          <stop offset="100%" stopColor="#9A3412" />
        </linearGradient>
      </defs>
      <path
        d="M24 3L41 9.5V23.2C41 34.1 33.7 41.8 24 45C14.3 41.8 7 34.1 7 23.2V9.5L24 3Z"
        fill="#0D1322"
        stroke="url(#rfbGold)"
        strokeWidth="2"
      />
      <path
        d="M24 7L37 12V23C37 31.4 31.3 37.6 24 40.3C16.7 37.6 11 31.4 11 23V12L24 7Z"
        fill="#E04400"
        fillOpacity="0.1"
        stroke="#F59E0B"
        strokeOpacity="0.35"
        strokeWidth="1"
      />
      <rect x="16" y="18" width="3.5" height="10" rx="1" fill="#FBBF24" />
      <rect x="22.25" y="14" width="3.5" height="14" rx="1" fill="#F59E0B" />
      <rect x="28.5" y="16" width="3.5" height="12" rx="1" fill="#E04400" />
      <rect x="14" y="30" width="20" height="5.5" rx="2.75" fill="#E04400" />
      <text x="24" y="34" textAnchor="middle" fill="#FFF7ED" fontSize="4.6" fontWeight="800" fontFamily="system-ui, sans-serif">
        RTC 2027
      </text>
    </svg>
  );
}

function SealReformaSvg({ size = 38 }: { size?: number }) {
  return (
    <svg width={size} height={size} viewBox="0 0 48 48" fill="none" aria-hidden="true" className="shrink-0">
      <defs>
        <linearGradient id="lc214Grad" x1="6" y1="6" x2="42" y2="42" gradientUnits="userSpaceOnUse">
          <stop offset="0%" stopColor="#F59E0B" />
          <stop offset="100%" stopColor="#E04400" />
        </linearGradient>
      </defs>
      <circle cx="24" cy="24" r="20" fill="#0D1322" stroke="url(#lc214Grad)" strokeWidth="2" />
      <circle cx="24" cy="24" r="15.5" stroke="#F59E0B" strokeOpacity="0.4" strokeWidth="1" strokeDasharray="2.5 2.5" />
      <path d="M16 19.5H32M16 24H32" stroke="#FBBF24" strokeWidth="1.6" strokeLinecap="round" opacity="0.55" />
      <rect x="12" y="15.5" width="24" height="8" rx="4" fill="#1A120D" stroke="#F59E0B" strokeWidth="1.2" />
      <text x="24" y="21" textAnchor="middle" fill="#FDE68A" fontSize="5.4" fontWeight="800" fontFamily="system-ui, sans-serif">
        LC 214/25
      </text>
      <text x="24" y="31.5" textAnchor="middle" fill="#F97316" fontSize="5.2" fontWeight="700" fontFamily="system-ui, sans-serif">
        CBS · IBS
      </text>
    </svg>
  );
}

function SealBaseLegalSvg({ size = 38 }: { size?: number }) {
  return (
    <svg width={size} height={size} viewBox="0 0 48 48" fill="none" aria-hidden="true" className="shrink-0">
      <defs>
        <linearGradient id="leiGrad" x1="8" y1="4" x2="40" y2="44" gradientUnits="userSpaceOnUse">
          <stop offset="0%" stopColor="#34D399" />
          <stop offset="50%" stopColor="#F59E0B" />
          <stop offset="100%" stopColor="#D97706" />
        </linearGradient>
      </defs>
      <rect x="5" y="5" width="38" height="38" rx="11" fill="#0D1322" stroke="url(#leiGrad)" strokeWidth="2" />
      {/* Balança minimalista */}
      <line x1="24" y1="12" x2="24" y2="29" stroke="#FBBF24" strokeWidth="1.8" strokeLinecap="round" />
      <line x1="14" y1="16" x2="34" y2="16" stroke="#FBBF24" strokeWidth="1.6" strokeLinecap="round" />
      <path d="M14 16L11 23H17L14 16Z" fill="#F59E0B" fillOpacity="0.25" stroke="#FBBF24" strokeWidth="1.2" />
      <path d="M34 16L31 23H37L34 16Z" fill="#F59E0B" fillOpacity="0.25" stroke="#FBBF24" strokeWidth="1.2" />
      <rect x="17" y="29" width="14" height="2.4" rx="1.2" fill="#F59E0B" />
      <text x="24" y="38" textAnchor="middle" fill="#A7F3D0" fontSize="4.8" fontWeight="800" fontFamily="system-ui, sans-serif">
        LEI 14.133
      </text>
    </svg>
  );
}

const SEALS = [
  {
    id: "rfb",
    title: "Metodologia Receita Federal",
    subtitle: "Repositório aberto MIT · RTC 2027",
    href: "https://github.com/ReceitaFederal/calculadora-rtc-regime-regular",
    BadgeSvg: SealReceitaSvg,
  },
  {
    id: "lc214",
    title: "Reforma Tributária · LC 214/2025",
    subtitle: "Regras vigentes CBS, IBS & Transição",
    href: "https://www.planalto.gov.br/ccivil_03/leis/lcp/lcp214.htm",
    BadgeSvg: SealReformaSvg,
  },
  {
    id: "lei14133",
    title: "Base Legal · Lei 14.133/2021",
    subtitle: "944 artigos oficiais · Planalto",
    href: "https://www.planalto.gov.br/ccivil_03/_ato2019-2022/2021/lei/l14133.htm",
    BadgeSvg: SealBaseLegalSvg,
  },
];

export default function DrLiCredibilitySeals({ compact = false }: DrLiCredibilitySealsProps) {
  if (compact) {
    return (
      <div className="flex flex-wrap items-center gap-2">
        {SEALS.map(({ id, title, subtitle, href, BadgeSvg }) => (
          <a
            key={id}
            href={href}
            target="_blank"
            rel="noopener noreferrer"
            className="inline-flex items-center gap-1.5 pl-1 pr-2.5 py-0.5 rounded-full border border-white/10 bg-white/[0.04] hover:bg-white/[0.08] text-[11px] text-slate-200 transition-colors"
            title={`${title} — ${subtitle}`}
          >
            <BadgeSvg size={20} />
            <span className="font-medium">{title}</span>
            <ExternalLink size={10} className="text-slate-400" />
          </a>
        ))}
      </div>
    );
  }

  return (
    <div className="rounded-2xl border border-hairline bg-elevated/80 p-4 space-y-3">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <div className="inline-flex items-center gap-2 text-xs font-semibold text-ink">
          <Scale size={14} className="text-amber-400" />
          <span>Selos de Base Verificada · Fontes Públicas Oficiais (2027)</span>
        </div>
        <span className="text-[11px] text-ink-muted">
          Informações verídicas e atualizadas · Ferramenta privada de apoio gerencial
        </span>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-3 gap-2.5">
        {SEALS.map(({ id, title, subtitle, href, BadgeSvg }) => (
          <a
            key={id}
            href={href}
            target="_blank"
            rel="noopener noreferrer"
            className="group rounded-xl border border-hairline bg-surface hover:border-amber-500/45 p-3 flex items-center gap-3 transition-colors"
          >
            <BadgeSvg size={42} />
            <div className="min-w-0 flex-1">
              <div className="flex items-center gap-1.5">
                <p className="text-xs font-semibold text-ink truncate">{title}</p>
                <ExternalLink
                  size={11}
                  className="text-ink-muted group-hover:text-amber-400 shrink-0 transition-colors"
                />
              </div>
              <p className="text-[11px] text-ink-muted truncate">{subtitle}</p>
            </div>
          </a>
        ))}
      </div>
    </div>
  );
}
