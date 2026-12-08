import type { Metadata } from "next";
import LoginClient from "./LoginClient";

type SearchParams = Promise<Record<string, string | string[] | undefined>>;

function first(v: string | string[] | undefined): string {
  if (Array.isArray(v)) return (v[0] || "").trim();
  return (v || "").trim();
}

export async function generateMetadata({
  searchParams,
}: {
  searchParams: SearchParams;
}): Promise<Metadata> {
  const sp = await searchParams;
  const voucher = first(sp.voucher).toUpperCase();
  const convidado = first(sp.convidado);

  const title = voucher
    ? `Convite exclusivo Prospect-On · ${voucher}`
    : "Acessar o Prospect-On";
  const description = voucher
    ? `${convidado ? `${convidado}, ` : ""}ative seu acesso gratuito ao Prospect-On com o código ${voucher}: Oráculo PNCP, Cofre da Laura, Dr. Li Jurídico e Sala de Disputa.`
    : "Inteligência em licitações públicas (PNCP) com IA.";

  const q = new URLSearchParams({
    voucher: voucher || "PROSPECT-7DIAS",
    convidado: convidado || "Empresa Convidada",
  });
  const ogImg = `/api/voucher-og?${q.toString()}`;

  return {
    title,
    description,
    openGraph: {
      title,
      description,
      images: [{ url: ogImg, width: 1200, height: 630 }],
    },
    twitter: {
      card: "summary_large_image",
      title,
      description,
      images: [ogImg],
    },
  };
}

export default function LoginPage() {
  return <LoginClient />;
}
