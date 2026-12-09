import { ImageResponse } from "next/og";

export async function GET(request: Request) {
  const { searchParams } = new URL(request.url);
  const voucher = (searchParams.get("voucher") || "PROSPECT-7DIAS").toUpperCase().slice(0, 32);
  const convidado = (searchParams.get("convidado") || "Empresa Convidada").slice(0, 40);
  const diasNum = parseInt(searchParams.get("dias") || "7", 10) || 7;
  const headline = diasNum >= 365 ? "1 ANO GRÁTIS" : `${diasNum} DIAS GRÁTIS`;

  return new ImageResponse(
    (
      <div
        style={{
          width: "100%",
          height: "100%",
          display: "flex",
          flexDirection: "column",
          justifyContent: "space-between",
          padding: "48px 60px",
          background: "linear-gradient(135deg, #090B0F 0%, #11141B 60%, #2A0909 100%)",
          color: "#FFFFFF",
          fontFamily: "sans-serif",
        }}
      >
        <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
          <div style={{ display: "flex", fontSize: 34, fontWeight: 900 }}>
            <span style={{ color: "#FFFFFF" }}>Prospect-</span>
            <span style={{ color: "#D00000" }}>On</span>
          </div>
          <div style={{ display: "flex", fontSize: 18, color: "#F87171", letterSpacing: 3 }}>
            INTELIGÊNCIA EM LICITAÇÕES · PNCP
          </div>
        </div>

        <div style={{ display: "flex", flexDirection: "column" }}>
          <div style={{ display: "flex", fontSize: 22, color: "#CBD5E1", letterSpacing: 2 }}>
            {`CONVITE EXCLUSIVO · PARA ${convidado.toUpperCase()}`}
          </div>
          <div style={{ display: "flex", fontSize: 92, fontWeight: 900, marginTop: 10 }}>
            {headline}
          </div>
          <div
            style={{
              display: "flex",
              marginTop: 8,
              fontSize: 44,
              fontWeight: 900,
              color: "#F97316",
            }}
          >
            ACESSO TOTAL IA
          </div>
          <div style={{ display: "flex", marginTop: 12, fontSize: 24, color: "#E2E8F0" }}>
            Oráculo PNCP, Cofre da Laura, Dr. Li Jurídico e Sala de Disputa
          </div>
        </div>

        <div
          style={{
            display: "flex",
            alignItems: "center",
            justifyContent: "space-between",
            padding: "20px 28px",
            borderRadius: 18,
            backgroundColor: "#020617",
            borderLeft: "10px solid #F97316",
          }}
        >
          <div style={{ display: "flex", flexDirection: "column" }}>
            <div style={{ display: "flex", fontSize: 18, color: "#FB923C", letterSpacing: 3 }}>
              CÓDIGO PROMOCIONAL
            </div>
            <div style={{ display: "flex", fontSize: 50, fontWeight: 900, marginTop: 4 }}>
              {voucher}
            </div>
          </div>
          <div
            style={{
              display: "flex",
              padding: "16px 26px",
              borderRadius: 14,
              backgroundColor: "#EA580C",
              fontSize: 26,
              fontWeight: 900,
            }}
          >
            ATIVAR AGORA
          </div>
        </div>
      </div>
    ),
    { width: 1200, height: 630 }
  );
}
