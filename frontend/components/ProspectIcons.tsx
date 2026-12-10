"use client";

import React from "react";

interface IconProps {
  size?: number;
  className?: string;
}

export function IconRadarPncp({ size = 28, className = "" }: IconProps) {
  return (
    <svg width={size} height={size} viewBox="0 0 36 36" fill="none" className={className}>
      <rect width="36" height="36" rx="10" fill="#E8450E" fillOpacity="0.12" />
      <circle cx="18" cy="18" r="9.5" stroke="#E8450E" strokeWidth="2" />
      <circle cx="18" cy="18" r="4.5" stroke="#0B1A33" className="dark:stroke-white" strokeWidth="2" />
      <path d="M18 18 L25 11" stroke="#E8450E" strokeWidth="2.2" strokeLinecap="round" />
      <circle cx="25" cy="11" r="2" fill="#E8450E" />
    </svg>
  );
}

export function IconCofreLaura({ size = 28, className = "" }: IconProps) {
  return (
    <svg width={size} height={size} viewBox="0 0 36 36" fill="none" className={className}>
      <rect width="36" height="36" rx="10" fill="#0B1A33" fillOpacity="0.1" />
      <path
        d="M18 7 L27 11 V18.5 C27 23.8 23.2 27.6 18 29 C12.8 27.6 9 23.8 9 18.5 V11 L18 7 Z"
        stroke="#0B1A33"
        className="dark:stroke-white"
        strokeWidth="2"
        strokeLinejoin="round"
      />
      <path d="M14.5 18.2 L17 20.8 L22 15.5" stroke="#E8450E" strokeWidth="2.2" strokeLinecap="round" strokeLinejoin="round" />
    </svg>
  );
}

export function IconDrLi({ size = 28, className = "" }: IconProps) {
  return (
    <svg width={size} height={size} viewBox="0 0 36 36" fill="none" className={className}>
      <rect width="36" height="36" rx="10" fill="#10B981" fillOpacity="0.14" />
      <rect x="10" y="8" width="16" height="20" rx="3" stroke="#0B1A33" className="dark:stroke-white" strokeWidth="2" />
      <path d="M14 14 H22 M14 18.5 H22 M14 23 H18.5" stroke="#E8450E" strokeWidth="2" strokeLinecap="round" />
    </svg>
  );
}

export function IconKanban({ size = 28, className = "" }: IconProps) {
  return (
    <svg width={size} height={size} viewBox="0 0 36 36" fill="none" className={className}>
      <rect width="36" height="36" rx="10" fill="#3B82F6" fillOpacity="0.12" />
      <rect x="8.5" y="10" width="5.5" height="16" rx="1.8" fill="#0B1A33" className="dark:fill-white" />
      <rect x="15.5" y="10" width="5.5" height="11" rx="1.8" fill="#E8450E" />
      <rect x="22.5" y="10" width="5.5" height="14" rx="1.8" fill="#0B1A33" fillOpacity="0.45" className="dark:fill-white/60" />
    </svg>
  );
}

export function IconBoletim({ size = 28, className = "" }: IconProps) {
  return (
    <svg width={size} height={size} viewBox="0 0 36 36" fill="none" className={className}>
      <rect width="36" height="36" rx="10" fill="#F59E0B" fillOpacity="0.14" />
      <path d="M18 8.5 C13.8 8.5 11 11.5 11 15.5 V21 L9 24 H27 L25 21 V15.5 C25 11.5 22.2 8.5 18 8.5 Z" stroke="#0B1A33" className="dark:stroke-white" strokeWidth="2" strokeLinejoin="round" />
      <circle cx="24.5" cy="11" r="3.5" fill="#E8450E" />
    </svg>
  );
}

export function IconDisputa({ size = 28, className = "" }: IconProps) {
  return (
    <svg width={size} height={size} viewBox="0 0 36 36" fill="none" className={className}>
      <rect width="36" height="36" rx="10" fill="#DC2626" fillOpacity="0.14" />
      <path d="M10 24 L16 17 L20 20.5 L26 12" stroke="#E8450E" strokeWidth="2.4" strokeLinecap="round" strokeLinejoin="round" />
      <circle cx="26" cy="12" r="2.2" fill="#0B1A33" className="dark:fill-white" />
    </svg>
  );
}

export function IconMercado({ size = 28, className = "" }: IconProps) {
  return (
    <svg width={size} height={size} viewBox="0 0 36 36" fill="none" className={className}>
      <rect width="36" height="36" rx="10" fill="#6366F1" fillOpacity="0.14" />
      <rect x="9" y="19" width="4" height="8" rx="1.2" fill="#0B1A33" className="dark:fill-white" />
      <rect x="16" y="14" width="4" height="13" rx="1.2" fill="#E8450E" />
      <rect x="23" y="9.5" width="4" height="17.5" rx="1.2" fill="#0B1A33" className="dark:fill-white" />
    </svg>
  );
}
