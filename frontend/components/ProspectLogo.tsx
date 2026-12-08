"use client";

import React, { useId } from "react";

interface ProspectLogoProps {
  className?: string;
  height?: number;
  variant?: "full" | "icon";
  forceTheme?: "light" | "dark";
}

export default function ProspectLogo({
  className = "",
  height = 30,
  variant = "full",
  forceTheme,
}: ProspectLogoProps) {
  const uid = useId().replace(/:/g, "");
  const showLight = forceTheme !== "dark";
  const showDark = forceTheme !== "light";
  const lightClass = forceTheme === "light" ? "" : "dark:hidden";
  const darkClass = forceTheme === "dark" ? "" : "hidden dark:inline";
  const maskIconId = `pon-icon-mask-${uid}`;
  const maskFullId = `pon-full-mask-${uid}`;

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
        {/* Modo Claro: Quadrado arredondado vermelho (#D00000) com Power + círculo N branco */}
        {showLight && (
          <g className={lightClass}>
            <rect x="4" y="4" width="120" height="120" rx="14" fill="#D00000" />
            <path
              d="M40.5 41.5 A36 36 0 1 0 87.5 41.5"
              stroke="#FFFFFF"
              strokeWidth="14"
              strokeLinecap="round"
              fill="none"
            />
            <line
              x1="64"
              y1="22"
              x2="64"
              y2="57"
              stroke="#FFFFFF"
              strokeWidth="14"
              strokeLinecap="round"
            />
            <circle cx="102" cy="102" r="14.5" fill="#FFFFFF" />
            <text
              x="102"
              y="108.5"
              textAnchor="middle"
              fontFamily="Arial Black, Inter, Helvetica, sans-serif"
              fontWeight="900"
              fontSize="18.5"
              fill="#D00000"
            >
              N
            </text>
          </g>
        )}

        {/* Modo Escuro: 100% branco monocromático com recorte nítido */}
        {showDark && (
          <g className={darkClass}>
            <defs>
              <mask id={maskIconId}>
                <rect x="4" y="4" width="120" height="120" rx="14" fill="#FFFFFF" />
                <path
                  d="M40.5 41.5 A36 36 0 1 0 87.5 41.5"
                  stroke="#000000"
                  strokeWidth="14"
                  strokeLinecap="round"
                  fill="none"
                />
                <line
                  x1="64"
                  y1="22"
                  x2="64"
                  y2="57"
                  stroke="#000000"
                  strokeWidth="14"
                  strokeLinecap="round"
                />
                <circle cx="102" cy="102" r="14.5" fill="#000000" />
              </mask>
            </defs>
            <rect
              x="4"
              y="4"
              width="120"
              height="120"
              rx="14"
              fill="#FFFFFF"
              mask={`url(#${maskIconId})`}
            />
            <text
              x="102"
              y="108.5"
              textAnchor="middle"
              fontFamily="Arial Black, Inter, Helvetica, sans-serif"
              fontWeight="900"
              fontSize="18.5"
              fill="#FFFFFF"
            >
              N
            </text>
          </g>
        )}
      </svg>
    );
  }

  return (
    <svg
      xmlns="http://www.w3.org/2000/svg"
      viewBox="0 0 600 144"
      fill="none"
      style={{ height, width: "auto" }}
      className={`shrink-0 select-none ${className}`}
      role="img"
      aria-label="Prospect-On"
    >
      {/* Modo Claro: Prospect- em azul marinho (#041B52) + Ícone vermelho oficial (#D00000) */}
      {showLight && (
        <g className={lightClass}>
          <text
            x="8"
            y="102"
            fontFamily="Arial Black, Inter, Helvetica, sans-serif"
            fontWeight="900"
            fontSize="86"
            letterSpacing="-2.5"
            fill="#041B52"
          >
            Prospect-
          </text>
          <g transform="translate(454, 10)">
            <rect x="0" y="0" width="124" height="124" rx="14" fill="#D00000" />
            <path
              d="M37 39 A36 36 0 1 0 87 39"
              stroke="#FFFFFF"
              strokeWidth="14"
              strokeLinecap="round"
              fill="none"
            />
            <line
              x1="62"
              y1="19"
              x2="62"
              y2="55"
              stroke="#FFFFFF"
              strokeWidth="14"
              strokeLinecap="round"
            />
            <circle cx="101" cy="101" r="14.5" fill="#FFFFFF" />
            <text
              x="101"
              y="107.5"
              textAnchor="middle"
              fontFamily="Arial Black, Inter, Helvetica, sans-serif"
              fontWeight="900"
              fontSize="18.5"
              fill="#D00000"
            >
              N
            </text>
          </g>
        </g>
      )}

      {/* Modo Escuro: Logomarca 100% branca monocromática */}
      {showDark && (
        <g className={darkClass}>
          <defs>
            <mask id={maskFullId}>
              <rect x="0" y="0" width="124" height="124" rx="14" fill="#FFFFFF" />
              <path
                d="M37 39 A36 36 0 1 0 87 39"
                stroke="#000000"
                strokeWidth="14"
                strokeLinecap="round"
                fill="none"
              />
              <line
                x1="62"
                y1="19"
                x2="62"
                y2="55"
                stroke="#000000"
                strokeWidth="14"
                strokeLinecap="round"
              />
              <circle cx="101" cy="101" r="14.5" fill="#000000" />
            </mask>
          </defs>
          <text
            x="8"
            y="102"
            fontFamily="Arial Black, Inter, Helvetica, sans-serif"
            fontWeight="900"
            fontSize="86"
            letterSpacing="-2.5"
            fill="#FFFFFF"
          >
            Prospect-
          </text>
          <g transform="translate(454, 10)">
            <rect
              x="0"
              y="0"
              width="124"
              height="124"
              rx="14"
              fill="#FFFFFF"
              mask={`url(#${maskFullId})`}
            />
            <text
              x="101"
              y="107.5"
              textAnchor="middle"
              fontFamily="Arial Black, Inter, Helvetica, sans-serif"
              fontWeight="900"
              fontSize="18.5"
              fill="#FFFFFF"
            >
              N
            </text>
          </g>
        </g>
      )}
    </svg>
  );
}
