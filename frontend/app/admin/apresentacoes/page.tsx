"use client";

import React, { useEffect, useState } from "react";
import Link from "next/link";
import { ShieldAlert, ArrowLeft, Loader2 } from "lucide-react";
import PreziStudioCanvas from "../../../components/PreziStudioCanvas";

export default function AdminPresentationsStudioPage() {
  const [status, setStatus] = useState<"checking" | "allowed" | "denied">("checking");

  useEffect(() => {
    try {
      const raw = localStorage.getItem("currentUser");
      const user = raw ? JSON.parse(raw) : null;
      const role = String(user?.role || "").toLowerCase();
      if (user && (role === "admin" || role === "master" || role === "superadmin")) {
        setStatus("allowed");
      } else {
        setStatus("denied");
      }
    } catch {
      setStatus("denied");
    }
  }, []);

  if (status === "checking") {
    return (
      <div className="h-screen w-screen flex items-center justify-center bg-white text-slate-700 gap-2.5">
        <Loader2 size={20} className="animate-spin text-[#EF3333]" />
        <span className="text-sm font-medium">Validando acesso administrativo...</span>
      </div>
    );
  }

  if (status === "denied") {
    return (
      <div className="h-screen w-screen flex items-center justify-center bg-slate-50 p-6">
        <div className="max-w-md w-full rounded-2xl bg-white border border-slate-200 shadow-lg p-8 text-center space-y-4">
          <div className="w-12 h-12 rounded-2xl bg-red-50 text-[#EF3333] mx-auto flex items-center justify-center">
            <ShieldAlert size={24} />
          </div>
          <h1 className="text-lg font-black text-slate-900">Acesso Restrito ao Administrador</h1>
          <p className="text-sm text-slate-600">
            O Prezi Studio é exclusivo para administradores autenticados do Prospect-On.
          </p>
          <div className="pt-2 flex items-center justify-center gap-3">
            <Link
              href="/admin"
              className="h-9 px-4 rounded-lg bg-[#EF3333] hover:bg-[#DC2626] text-white text-xs font-bold inline-flex items-center gap-1.5"
            >
              <ArrowLeft size={14} />
              Ir para o Painel Admin
            </Link>
          </div>
        </div>
      </div>
    );
  }

  return <PreziStudioCanvas />;
}
