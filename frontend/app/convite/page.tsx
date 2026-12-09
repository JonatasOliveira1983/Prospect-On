import type { Metadata } from "next";
import ConviteClient from "./ConviteClient";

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
  const voucher = first(sp.voucher).toUpperCase() || "PROSPECT-7DIAS";
  const convidado = first(sp.convidado);
  const dias = first(sp.dias) || "7";

  const title = `Convite Prospect-On · ${voucher} (${dias} dias grátis)`;
  const description = `${convidado ? `${convidado}, ` : ""}ative seus ${dias} dias gratuitos no Prospect-On com o código ${voucher}: Oráculo PNCP, Cofre da Laura e Dossiês A4.`;

  const q = new URLSearchParams({
    voucher,
    convidado: convidado || "Empresa Convidada",
    dias,
  });
  const ogImg = `https://prospect-on.com/api/voucher-og?${q.toString()}`;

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

export default function ConvitePage() {
  return <ConviteClient />;
}
