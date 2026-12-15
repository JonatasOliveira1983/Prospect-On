#!/usr/bin/env bash
set -euo pipefail

# Instala o binário headless leve (no-render, ~30MB RAM) do Obscura (h4ckf0r0day/obscura)
# para renderização JS de portais públicos sem API (DOU, Sistema S, etc.) no Linux (Render).
OBSCURA_VERSION="${OBSCURA_VERSION:-v0.2.9}"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
BIN_DIR="${OBSCURA_BIN_DIR:-$SCRIPT_DIR/../bin}"
TARGET_BIN="$BIN_DIR/obscura"

if [ -x "$TARGET_BIN" ]; then
  echo "[Obscura] Binário já instalado em $TARGET_BIN"
  exit 0
fi

ARCH="$(uname -m)"
if [ "$ARCH" = "x86_64" ]; then
  ASSET="obscura-x86_64-linux-no-render.tar.gz"
elif [ "$ARCH" = "aarch64" ] || [ "$ARCH" = "arm64" ]; then
  ASSET="obscura-aarch64-linux-no-render.tar.gz"
else
  echo "[Obscura] Arquitetura não suportada ($ARCH) — seguindo em modo HTTP padrão."
  exit 0
fi

URL="https://github.com/h4ckf0r0day/obscura/releases/download/${OBSCURA_VERSION}/${ASSET}"
mkdir -p "$BIN_DIR"
TMP_TGZ="/tmp/${ASSET}"

echo "[Obscura] Baixando ${URL}..."
if curl -fsSL --max-time 60 "$URL" -o "$TMP_TGZ"; then
  tar -xzf "$TMP_TGZ" -C "$BIN_DIR"
  rm -f "$TMP_TGZ"
  # Localiza o executável extraído caso venha em subpasta
  FOUND_BIN="$(find "$BIN_DIR" -maxdepth 2 -type f -name 'obscura' | head -n 1 || true)"
  if [ -n "$FOUND_BIN" ] && [ "$FOUND_BIN" != "$TARGET_BIN" ]; then
    mv "$FOUND_BIN" "$TARGET_BIN"
  fi
  chmod +x "$TARGET_BIN" || true
  echo "[Obscura] Instalado com sucesso em $TARGET_BIN"
else
  echo "[Obscura] Falha ao baixar binário — seguindo em modo HTTP padrão sem bloquear deploy."
fi
exit 0
