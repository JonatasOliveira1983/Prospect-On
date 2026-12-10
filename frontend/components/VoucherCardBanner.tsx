"use client";

import React from "react";
import ProspectLogo from "./ProspectLogo";

export type VoucherBannerTheme = "light" | "dark";
export type VoucherBannerFormat = "square" | "story";

export const VOUCHER_FORMAT_DIMENSIONS: Record<
  VoucherBannerFormat,
  { width: number; height: number }
> = {
  square: { width: 900, height: 900 },
  story: { width: 720, height: 1280 },
};

export interface VoucherCardBannerProps {
  recipientName: string;
  voucherCode: string;
  daysValid: number | string;
  promoCopy: string;
  variant?: VoucherBannerTheme;
  format?: VoucherBannerFormat;
}

export default function VoucherCardBanner({
  recipientName,
  voucherCode,
  daysValid,
  variant = "light",
  format = "square",
}: VoucherCardBannerProps) {
  const isDark = variant === "dark";
  const isStory = format === "story";
  const dims = VOUCHER_FORMAT_DIMENSIONS[format];

  const numericDays = parseInt(String(daysValid), 10) || 15;
  const headlineMain =
    numericDays >= 365 ? "1 ANO GRÁTIS" : `${numericDays} DIAS GRÁTIS`;

  const cleanRecipient = recipientName.trim();
  const displayRecipient = cleanRecipient || "Empresa Convidada";
  const displayRecipientCard =
    displayRecipient.length > 24
      ? `${displayRecipient.slice(0, 23).trim()}…`
      : displayRecipient;

  const displayCode = (voucherCode.trim() || "PROSPECT-15DIAS").toUpperCase();
  const codeFontSizeBase =
    displayCode.length <= 12 ? 44 : displayCode.length <= 17 ? 34 : 28;
  const codeFontSize = isStory ? codeFontSizeBase + 2 : codeFontSizeBase;

  const bgTop = isDark ? "#080B11" : "#FAF8F4";
  const bgBottom = isDark ? "#06080D" : "#0B111E";
  const inkPrimary = isDark ? "#F8FAFC" : "#0F172A";
  const inkSecondary = isDark ? "#CBD5E1" : "#334155";
  const accentOrange = "#F97316";
  const accentOrangeStrong = "#EA580C";
  const imgSrc = isDark ? "/voucher-3d-dark.png" : "/voucher-3d-light.png";
  const sealSize = isStory ? 122 : 112;

  return (
    <div
      style={{
        width: dims.width,
        height: dims.height,
        position: "relative",
        overflow: "hidden",
        borderRadius: 0,
        backgroundColor: bgTop,
        fontFamily: "'Inter', sans-serif",
        userSelect: "none",
        boxSizing: "border-box",
      }}
    >
      {/* CAMADA DE FUNDO 3D RENDERIZADA EM ESTÚDIO */}
      {isStory ? (
        <>
          <img
            src={imgSrc}
            alt=""
            style={{
              position: "absolute",
              left: 0,
              top: 340,
              width: 720,
              height: 720,
              objectFit: "cover",
              zIndex: 1,
              pointerEvents: "none",
            }}
          />
          {/* Transição suave superior da arte 3D para o topo */}
          <div
            style={{
              position: "absolute",
              left: 0,
              right: 0,
              top: 336,
              height: 165,
              background: isDark
                ? "linear-gradient(180deg, #080B11 0%, rgba(8,11,17,0.7) 45%, rgba(8,11,17,0) 100%)"
                : "linear-gradient(180deg, #FAF8F4 0%, rgba(250,248,244,0.75) 45%, rgba(250,248,244,0) 100%)",
              zIndex: 2,
              pointerEvents: "none",
            }}
          />
          {/* Transição suave inferior para a âncora do ticket */}
          <div
            style={{
              position: "absolute",
              left: 0,
              right: 0,
              top: 900,
              height: 170,
              background: isDark
                ? "linear-gradient(0deg, #06080D 0%, rgba(6,8,13,0.75) 45%, rgba(6,8,13,0) 100%)"
                : "linear-gradient(0deg, #0B111E 0%, rgba(11,17,30,0.72) 45%, rgba(11,17,30,0) 100%)",
              zIndex: 2,
              pointerEvents: "none",
            }}
          />
          {/* Base sólida inferior */}
          <div
            style={{
              position: "absolute",
              left: 0,
              right: 0,
              top: 1058,
              bottom: 0,
              backgroundColor: bgBottom,
              zIndex: 2,
              pointerEvents: "none",
            }}
          />
        </>
      ) : (
        <>
          <img
            src={imgSrc}
            alt=""
            style={{
              position: "absolute",
              inset: 0,
              width: 900,
              height: 900,
              objectFit: "cover",
              zIndex: 1,
              pointerEvents: "none",
            }}
          />
          {/* Proteção sutil superior garantindo contraste 100% atrás do título */}
          <div
            style={{
              position: "absolute",
              left: 0,
              right: 0,
              top: 0,
              height: 360,
              background: isDark
                ? "linear-gradient(180deg, #080B11 0%, rgba(8,11,17,0.88) 54%, rgba(8,11,17,0) 100%)"
                : "linear-gradient(180deg, #FAF8F4 0%, rgba(250,248,244,0.88) 54%, rgba(250,248,244,0) 100%)",
              zIndex: 2,
              pointerEvents: "none",
            }}
          />
          {/* Proteção sutil inferior atrás do código promocional */}
          <div
            style={{
              position: "absolute",
              left: 0,
              right: 0,
              bottom: 0,
              height: 175,
              background: isDark
                ? "linear-gradient(0deg, rgba(6,8,13,0.94) 0%, rgba(6,8,13,0.72) 55%, rgba(6,8,13,0) 100%)"
                : "linear-gradient(0deg, rgba(11,17,30,0.92) 0%, rgba(11,17,30,0.68) 55%, rgba(11,17,30,0) 100%)",
              zIndex: 2,
              pointerEvents: "none",
            }}
          />
        </>
      )}

      {/* LOGO NO CANTO SUPERIOR DIREITO */}
      <div
        style={{
          position: "absolute",
          top: isStory ? 26 : 24,
          right: 36,
          zIndex: 25,
          display: "flex",
          flexDirection: "column",
          alignItems: "flex-end",
          gap: 5,
        }}
      >
        <ProspectLogo height={isStory ? 38 : 34} forceTheme={variant} />
        <span
          style={{
            fontSize: 11.5,
            fontWeight: 800,
            letterSpacing: "0.1em",
            color: isDark ? "#F87171" : "#D00000",
            textTransform: "uppercase",
            lineHeight: 1.15,
          }}
        >
          PNCP + PORTAL DE COMPRAS
        </span>
      </div>

      {/* ZONA DE TIPOGRAFIA SUPERIOR */}
      <div
        style={{
          position: "relative",
          zIndex: 20,
          padding: isStory ? "42px 44px 0" : "34px 44px 0",
          display: "flex",
          flexDirection: "column",
          alignItems: "flex-start",
        }}
      >
        {/* Eyebrow */}
        <div style={{ display: "flex", alignItems: "center", gap: 12 }}>
          <span
            style={{
              fontSize: 13.5,
              fontWeight: 800,
              letterSpacing: "0.18em",
              color: inkPrimary,
              textTransform: "uppercase",
              lineHeight: 1.2,
            }}
          >
            CONVITE PERSONALIZADO · PLANOS A PARTIR DE R$ 147/MÊS
          </span>
          <div
            style={{
              height: 2,
              width: isStory ? 96 : 128,
              background:
                "linear-gradient(90deg, #F97316 0%, rgba(249,115,22,0) 100%)",
            }}
          />
        </div>

        {/* Tag Nominal da Empresa Convidada */}
        <div
          style={{
            marginTop: isStory ? 22 : 14,
            display: "inline-flex",
            alignItems: "center",
            gap: 10,
            padding: "8px 18px",
            borderRadius: 999,
            backgroundColor: isDark ? "rgba(255,255,255,0.12)" : "#F1F5F9",
            border: isDark
              ? "1px solid rgba(255,255,255,0.22)"
              : "1px solid rgba(15,23,42,0.16)",
            maxWidth: isStory ? 640 : 540,
          }}
        >
          <span
            style={{
              width: 10,
              height: 10,
              borderRadius: "50%",
              backgroundColor: accentOrange,
              flexShrink: 0,
            }}
          />
          <span
            style={{
              fontSize: isStory ? 20 : 18,
              fontWeight: 800,
              letterSpacing: "0.05em",
              color: isDark ? "#F8FAFC" : "#0F172A",
              textTransform: "uppercase",
              lineHeight: 1.2,
              whiteSpace: "nowrap",
              overflow: "hidden",
              textOverflow: "ellipsis",
            }}
          >
            PARA · {displayRecipient.toUpperCase()}
          </span>
        </div>

        {/* Manchete Gigante Condensada (lineHeight 1.16 + marginTop maior evita sobreposição no html2canvas) */}
        <div
          style={{
            marginTop: isStory ? 22 : 14,
            fontFamily: "'Barlow Condensed', 'Inter', sans-serif",
            fontWeight: 900,
            fontSize: isStory ? 98 : 86,
            lineHeight: 1.16,
            letterSpacing: "-0.015em",
            color: inkPrimary,
            textTransform: "uppercase",
          }}
        >
          {headlineMain}
        </div>

        {/* Segunda Linha em Pílula Vibrante */}
        <div
          style={{
            marginTop: isStory ? 22 : 18,
            display: "inline-block",
            padding: isStory ? "9px 24px" : "7px 20px",
            borderRadius: 13,
            background: isDark
              ? "linear-gradient(90deg, rgba(234,88,12,0.34) 0%, rgba(249,115,22,0.5) 55%, rgba(234,88,12,0.3) 100%)"
              : "linear-gradient(90deg, #FFEDD5 0%, #FED7AA 55%, #FFEDD5 100%)",
            border: isDark
              ? "1px solid rgba(251,146,60,0.62)"
              : "1px solid rgba(249,115,22,0.34)",
            boxShadow: isDark
              ? "0 8px 22px rgba(234,88,12,0.22)"
              : "0 6px 18px rgba(249,115,22,0.12)",
          }}
        >
          <span
            style={{
              fontFamily: "'Barlow Condensed', 'Inter', sans-serif",
              fontWeight: 900,
              fontSize: isStory ? 52 : 46,
              lineHeight: 1.06,
              color: isDark ? "#FFEDD5" : accentOrangeStrong,
              textTransform: "uppercase",
              display: "block",
            }}
          >
            ACESSO TOTAL IA
          </span>
        </div>

        {/* Subtítulo limpo */}
        <div
          style={{
            marginTop: isStory ? 18 : 14,
            fontSize: isStory ? 22 : 20,
            fontWeight: 700,
            lineHeight: 1.3,
            color: inkSecondary,
            letterSpacing: "-0.015em",
          }}
        >
          Oráculo PNCP + Portal de Compras, Cofre da Laura e Kanban
        </div>
      </div>

      {/* PÍLULA AO VIVO PERSONALIZADA ACIMA DO PALCO 3D */}
      <div
        style={{
          position: "absolute",
          top: isStory ? 465 : 378,
          right: 40,
          zIndex: 18,
          display: "inline-flex",
          alignItems: "center",
          gap: 8,
          padding: "7px 14px",
          borderRadius: 999,
          backgroundColor: "rgba(15,23,42,0.9)",
          border: "1px solid rgba(249,115,22,0.45)",
          boxShadow: "0 10px 26px rgba(2,6,23,0.35)",
          maxWidth: 380,
        }}
      >
        <span
          style={{
            width: 8,
            height: 8,
            borderRadius: "50%",
            backgroundColor: "#22C55E",
            flexShrink: 0,
          }}
        />
        <span
          style={{
            fontSize: 11,
            fontWeight: 700,
            color: "#F8FAFC",
            letterSpacing: "0.04em",
            lineHeight: 1.1,
            whiteSpace: "nowrap",
            overflow: "hidden",
            textOverflow: "ellipsis",
          }}
        >
          PNCP AO VIVO · {displayRecipientCard.toUpperCase()}
        </span>
      </div>

      {/* SELO CIRCULAR FLUTUANTE NO CANTO INFERIOR ESQUERDO DA CENA 3D */}
      <div
        style={{
          position: "absolute",
          left: 40,
          bottom: isStory ? 178 : 146,
          width: sealSize,
          height: sealSize,
          borderRadius: "50%",
          zIndex: 18,
          background: isDark
            ? "radial-gradient(circle at 30% 25%, #F97316 0%, #EA580C 60%, #9A3412 100%)"
            : "radial-gradient(circle at 30% 25%, #1E293B 0%, #0F172A 68%, #020617 100%)",
          border: isDark ? "3px solid #FDBA74" : "3px solid #F97316",
          boxShadow: isDark
            ? "0 14px 30px rgba(0,0,0,0.6), 0 0 22px rgba(249,115,22,0.35)"
            : "0 14px 28px rgba(15,23,42,0.42), 0 0 0 4px rgba(249,115,22,0.18)",
          display: "flex",
          flexDirection: "column",
          alignItems: "center",
          justifyContent: "center",
          textAlign: "center",
          padding: 8,
          boxSizing: "border-box",
        }}
      >
        <svg
          width={sealSize - 6}
          height={sealSize - 6}
          viewBox="0 0 126 126"
          fill="none"
          style={{ position: "absolute", inset: 0, pointerEvents: "none" }}
          aria-hidden="true"
        >
          <path
            d="M 24 38 A 48 48 0 0 1 102 38"
            stroke={isDark ? "#FFF7ED" : "#FB923C"}
            strokeWidth="1.2"
            strokeOpacity="0.65"
            strokeLinecap="round"
          />
          <path
            d="M 102 88 A 48 48 0 0 1 24 88"
            stroke={isDark ? "#FFF7ED" : "#FB923C"}
            strokeWidth="1.2"
            strokeOpacity="0.65"
            strokeLinecap="round"
          />
        </svg>

        <span
          style={{
            fontSize: 10,
            fontWeight: 600,
            color: isDark ? "#FFF7ED" : "#E2E8F0",
            lineHeight: 1.2,
          }}
        >
          Convite para
        </span>
        <span
          style={{
            fontSize: 14,
            fontWeight: 900,
            color: isDark ? "#FEF08A" : "#FB923C",
            lineHeight: 1.15,
            marginTop: 2,
          }}
        >
          empresas
        </span>
        <span
          style={{
            fontSize: 13.5,
            fontWeight: 800,
            color: "#FFFFFF",
            lineHeight: 1.15,
          }}
        >
          selecionadas
        </span>
      </div>

      {/* RODAPÉ HERO: CÓDIGO PROMOCIONAL GIGANTE + CHAMADA PARA LINK */}
      <div
        style={{
          position: "absolute",
          left: 40,
          right: 40,
          bottom: isStory ? 38 : 28,
          zIndex: 25,
          padding: isStory ? "18px 24px" : "15px 22px",
          borderRadius: 18,
          backgroundColor: "#0F172A",
          border: isDark
            ? "1.5px solid rgba(251,146,60,0.65)"
            : "1.5px solid rgba(255,255,255,0.16)",
          borderLeft: "7px solid #F97316",
          boxShadow: "0 18px 42px rgba(2,6,23,0.58)",
          display: "flex",
          alignItems: "center",
          justifyContent: "space-between",
          gap: 16,
          boxSizing: "border-box",
        }}
      >
        <div
          style={{
            display: "flex",
            flexDirection: "column",
            gap: 4,
            minWidth: 0,
          }}
        >
          <span
            style={{
              fontSize: 11,
              fontWeight: 800,
              letterSpacing: "0.16em",
              color: "#FB923C",
              textTransform: "uppercase",
              lineHeight: 1.15,
            }}
          >
            CÓDIGO PROMOCIONAL
          </span>
          <span
            style={{
              fontFamily: "'JetBrains Mono', monospace",
              fontSize: codeFontSize,
              fontWeight: 700,
              letterSpacing: "0.04em",
              color: "#FFFFFF",
              lineHeight: 1.1,
              whiteSpace: "nowrap",
            }}
          >
            {displayCode}
          </span>
        </div>

        <div
          style={{
            padding: "12px 18px",
            borderRadius: 12,
            background: "linear-gradient(90deg, #F97316 0%, #EA580C 100%)",
            boxShadow: "0 8px 20px rgba(234,88,12,0.38)",
            flexShrink: 0,
          }}
        >
          <span
            style={{
              fontSize: 14,
              fontWeight: 800,
              letterSpacing: "0.03em",
              color: "#FFFFFF",
              lineHeight: 1.1,
              whiteSpace: "nowrap",
            }}
          >
            ATIVAR NO LINK ↓
          </span>
        </div>
      </div>
    </div>
  );
}
