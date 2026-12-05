import { NextRequest, NextResponse } from "next/server";
import fs from "fs";
import path from "path";

const BASE_DIR = path.resolve("C:/Users/jonat/Desktop/Oportunidades/Base_Forte");

export async function GET(request: NextRequest) {
  try {
    const { searchParams } = new URL(request.url);
    const format = searchParams.get("format") || "csv";

    let targetFile = "";
    let contentType = "";
    let downloadFilename = "";

    if (format === "pdf") {
      targetFile = path.join(BASE_DIR, "PLANILHA_CAPTACAO_OPORTUNIDADES_BASE_FORTE_2026.pdf");
      contentType = "application/pdf";
      downloadFilename = "PLANILHA_CAPTACAO_OPORTUNIDADES_BASE_FORTE_2026.pdf";
    } else {
      targetFile = path.join(BASE_DIR, "PLANILHA_CAPTACAO_OPORTUNIDADES_BASE_FORTE_2026.csv");
      contentType = "text/csv; charset=utf-8";
      downloadFilename = "PLANILHA_CAPTACAO_OPORTUNIDADES_BASE_FORTE_2026.csv";
    }

    if (!fs.existsSync(targetFile)) {
      return NextResponse.json({ error: "Arquivo não encontrado no servidor" }, { status: 404 });
    }

    const fileBuffer = fs.readFileSync(targetFile);

    return new NextResponse(fileBuffer, {
      status: 200,
      headers: {
        "Content-Type": contentType,
        "Content-Disposition": `attachment; filename="${downloadFilename}"`,
        "Cache-Control": "no-cache",
      },
    });
  } catch (error: any) {
    console.error("Erro ao exportar arquivo:", error);
    return NextResponse.json({ error: "Erro interno ao processar download", details: error.message }, { status: 500 });
  }
}
