import { NextRequest, NextResponse } from "next/server";
import fs from "fs";
import path from "path";

// Diretório base das oportunidades de obras
const BASE_OPORTUNIDADES_DIR = path.resolve("C:/Users/jonat/Desktop/Oportunidades");

export async function GET(request: NextRequest) {
  try {
    const { searchParams } = new URL(request.url);
    const subfolder = searchParams.get("folder");
    const filename = searchParams.get("file");

    if (!subfolder || !filename) {
      return NextResponse.json(
        { error: "Parâmetros 'folder' e 'file' são obrigatórios" },
        { status: 400 }
      );
    }

    // Prevenção de path traversal
    const safeSubfolder = path.normalize(subfolder).replace(/^(\.\.[\/\\])+/, "");
    const safeFilename = path.normalize(filename).replace(/^(\.\.[\/\\])+/, "");

    const targetPath = path.join(BASE_OPORTUNIDADES_DIR, safeSubfolder, safeFilename);

    // Valida se o arquivo continua dentro da pasta permitida
    if (!targetPath.startsWith(BASE_OPORTUNIDADES_DIR)) {
      return NextResponse.json({ error: "Acesso negado" }, { status: 403 });
    }

    if (!fs.existsSync(targetPath)) {
      return NextResponse.json(
        { error: `Arquivo não encontrado: ${safeFilename}` },
        { status: 404 }
      );
    }

    const stat = fs.statSync(targetPath);
    const fileBuffer = fs.readFileSync(targetPath);

    // Determina content-type
    const ext = path.extname(targetPath).toLowerCase();
    let contentType = "application/octet-stream";
    if (ext === ".pdf") contentType = "application/pdf";
    else if (ext === ".md" || ext === ".txt") contentType = "text/plain; charset=utf-8";
    else if (ext === ".xlsx" || ext === ".xls") contentType = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet";

    const response = new NextResponse(fileBuffer, {
      status: 200,
      headers: {
        "Content-Type": contentType,
        "Content-Length": stat.size.toString(),
        "Content-Disposition": `inline; filename="${encodeURIComponent(path.basename(targetPath))}"`,
        "Cache-Control": "no-store, no-cache, must-revalidate, proxy-revalidate, max-age=0",
        "Pragma": "no-cache",
        "Expires": "0",
      },
    });

    return response;
  } catch (error: any) {
    console.error("Erro ao servir documento:", error);
    return NextResponse.json(
      { error: "Erro interno ao processar o arquivo", details: error.message },
      { status: 500 }
    );
  }
}
