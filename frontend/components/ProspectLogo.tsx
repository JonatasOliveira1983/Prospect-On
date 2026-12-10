"use client";

import React from "react";

interface ProspectLogoProps {
  className?: string;
  height?: number;
  variant?: "full" | "icon";
  forceTheme?: "light" | "dark";
}

function PowerOnGlyph({
  powerColor,
  nColor,
}: {
  powerColor: string;
  nColor: string;
}) {
  return (
    <>
      {/* Símbolo O (Power) centralizado à esquerda */}
      <path
        d="M52.5 46.5 A24 24 0 1 1 25.5 46.5"
        stroke={powerColor}
        strokeWidth="10.5"
        strokeLinecap="round"
        fill="none"
      />
      <line
        x1="39"
        y1="30"
        x2="39"
        y2="56"
        stroke={powerColor}
        strokeWidth="10.5"
        strokeLinecap="round"
      />
      {/* Letra n geométrica separada com espaçamento nítido */}
      <path
        d="M75 91 V50 H85.5 V56.2 C88.3 51.8 93.1 49.2 98.8 49.2 C108.5 49.2 114 55.6 114 66.5 V91 H103.2 V67.8 C103.2 61.2 100.1 58.2 94.9 58.2 C89.2 58.2 85.8 61.9 85.8 68.4 V91 H75 Z"
        fill={nColor}
      />
    </>
  );
}

export default function ProspectLogo({
  className = "",
  height = 30,
  variant = "full",
  forceTheme,
}: ProspectLogoProps) {
  const showLight = forceTheme !== "dark";
  const showDark = forceTheme !== "light";
  const lightClass = forceTheme === "light" ? "" : "dark:hidden";
  const darkClass = forceTheme === "dark" ? "" : "hidden dark:inline";

  if (variant === "icon") {
    return (
      <svg
        xmlns="http://www.w3.org/2000/svg"
        viewBox="0 0 128 128"
        fill="none"
        style={{ height, width: height }}
        className={`shrink-0 select-none ${className}`}
        role="img"
        aria-label="Prospect-On"
      >
        {/* Modo Claro: fundo limpo, O Power laranja-avermelhado (#E8450E) + n azul-marinho (#0B1A33) */}
        {showLight && (
          <g className={lightClass}>
            <PowerOnGlyph powerColor="#E8450E" nColor="#0B1A33" />
          </g>
        )}

        {/* Modo Escuro: 100% branco monocromático */}
        {showDark && (
          <g className={darkClass}>
            <PowerOnGlyph powerColor="#FFFFFF" nColor="#FFFFFF" />
          </g>
        )}
      </svg>
    );
  }

  return (
    <svg
      xmlns="http://www.w3.org/2000/svg"
      viewBox="0 0 520 112"
      fill="none"
      style={{ height, width: "auto" }}
      className={`shrink-0 select-none ${className}`}
      role="img"
      aria-label="Prospect-On"
    >
      {/* Modo Claro & PDFs: Prospect- e n em azul-marinho (#0B1A33) + O Power em laranja-avermelhado (#E8450E) */}
      {showLight && (
        <g className={lightClass}>
          <text
            x="6"
            y="84"
            fontFamily="Inter, Poppins, 'Segoe UI', Arial, sans-serif"
            fontWeight="800"
            fontSize="74"
            letterSpacing="-2"
            fill="#0B1A33"
          >
            Prospect-
          </text>
          <g transform="translate(358, -5)">
            <PowerOnGlyph powerColor="#E8450E" nColor="#0B1A33" />
          </g>
        </g>
      )}

      {/* Modo Escuro: Logomarca 100% branca monocromática */}
      {showDark && (
        <g className={darkClass}>
          <text
            x="6"
            y="84"
            fontFamily="Inter, Poppins, 'Segoe UI', Arial, sans-serif"
            fontWeight="800"
            fontSize="74"
            letterSpacing="-2"
            fill="#FFFFFF"
          >
            Prospect-
          </text>
          <g transform="translate(358, -5)">
            <PowerOnGlyph powerColor="#FFFFFF" nColor="#FFFFFF" />
          </g>
        </g>
      )}
    </svg>
  );
}
