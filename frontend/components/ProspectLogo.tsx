"use client";

import React, { useId } from "react";

interface ProspectLogoProps {
  className?: string;
  height?: number;
  variant?: "full" | "icon" | "tile";
  forceTheme?: "light" | "dark";
}

function OnSwitchGlyph({ gradId }: { gradId: string }) {
  return (
    <>
      <rect x="0" y="0" width="104" height="60" rx="30" fill={`url(#${gradId})`} />
      <rect
        x="1"
        y="1"
        width="102"
        height="58"
        rx="29"
        fill="none"
        stroke="#FFFFFF"
        strokeOpacity="0.22"
        strokeWidth="1.5"
      />
      {/* Pino circular branco com ícone Power vermelho */}
      <circle cx="30" cy="30" r="23" fill="#FFFFFF" />
      <path
        d="M36.8 23.4 A10 10 0 1 1 23.2 23.4"
        stroke="#D00000"
        strokeWidth="4.5"
        strokeLinecap="round"
        fill="none"
      />
      <line
        x1="30"
        y1="16.8"
        x2="30"
        y2="27.6"
        stroke="#D00000"
        strokeWidth="4.5"
        strokeLinecap="round"
      />
      {/* Letra n geométrica próxima ao O */}
      <path
        d="M59 44.5 V19.5 H65.6 V23.4 C67.5 20.5 70.7 18.8 74.6 18.8 C80.8 18.8 84.6 23.1 84.6 30.2 V44.5 H77.4 V31.1 C77.4 26.8 75.4 24.8 72.1 24.8 C68.3 24.8 66 27.2 66 31.5 V44.5 H59 Z"
        fill="#FFFFFF"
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
  const uid = useId().replace(/:/g, "");
  const gradId = `prospect-on-pill-${uid}`;

  const showLight = forceTheme !== "dark";
  const showDark = forceTheme !== "light";
  const lightClass = forceTheme === "light" ? "" : "dark:hidden";
  const darkClass = forceTheme === "dark" ? "" : "hidden dark:inline";

  if (variant === "tile") {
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
        <defs>
          <linearGradient id={gradId} x1="0" y1="0" x2="1" y2="1">
            <stop offset="0%" stopColor="#EF3333" />
            <stop offset="100%" stopColor="#B80000" />
          </linearGradient>
        </defs>
        <rect x="0" y="0" width="128" height="128" rx="28" fill="#0B0C10" />
        <rect
          x="1.5"
          y="1.5"
          width="125"
          height="125"
          rx="26.5"
          fill="none"
          stroke="#FFFFFF"
          strokeOpacity="0.12"
          strokeWidth="2"
        />
        <g transform="translate(12, 34)">
          <OnSwitchGlyph gradId={gradId} />
        </g>
      </svg>
    );
  }

  if (variant === "icon") {
    return (
      <svg
        xmlns="http://www.w3.org/2000/svg"
        viewBox="0 0 104 60"
        fill="none"
        style={{ height, width: "auto" }}
        className={`shrink-0 select-none ${className}`}
        role="img"
        aria-label="Prospect-On"
      >
        <defs>
          <linearGradient id={gradId} x1="0" y1="0" x2="1" y2="1">
            <stop offset="0%" stopColor="#EF3333" />
            <stop offset="100%" stopColor="#B80000" />
          </linearGradient>
        </defs>
        <OnSwitchGlyph gradId={gradId} />
      </svg>
    );
  }

  return (
    <svg
      xmlns="http://www.w3.org/2000/svg"
      viewBox="0 0 374 88"
      fill="none"
      style={{ height, width: "auto" }}
      className={`shrink-0 select-none ${className}`}
      role="img"
      aria-label="Prospect-On"
    >
      <defs>
        <linearGradient id={gradId} x1="0" y1="0" x2="1" y2="1">
          <stop offset="0%" stopColor="#EF3333" />
          <stop offset="100%" stopColor="#B80000" />
        </linearGradient>
      </defs>

      {/* Modo Claro & PDFs: Prospect em grafite escuro + botão Switch ON vermelho */}
      {showLight && (
        <g className={lightClass}>
          <text
            x="2"
            y="64"
            fontFamily="'Plus Jakarta Sans', 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif"
            fontWeight="800"
            fontSize="58"
            letterSpacing="-2.2"
            fill="#141416"
          >
            Prospect
          </text>
          <g transform="translate(262, 14)">
            <OnSwitchGlyph gradId={gradId} />
          </g>
        </g>
      )}

      {/* Modo Escuro: Prospect em branco puro + botão Switch ON vermelho */}
      {showDark && (
        <g className={darkClass}>
          <text
            x="2"
            y="64"
            fontFamily="'Plus Jakarta Sans', 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif"
            fontWeight="800"
            fontSize="58"
            letterSpacing="-2.2"
            fill="#FFFFFF"
          >
            Prospect
          </text>
          <g transform="translate(262, 14)">
            <OnSwitchGlyph gradId={gradId} />
          </g>
        </g>
      )}
    </svg>
  );
}
