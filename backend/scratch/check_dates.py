# -*- coding: utf-8 -*-
import sys
import os
from pathlib import Path
import json
from datetime import datetime

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.engine.obscura_client import ObscuraClient

obscura = ObscuraClient()
now_iso = "2026-11-16T08:00:00"
now_date = "2026-11-16"

print(f"Data de Referência Atual: {now_date}")

# Checar arquivo anterior
with open(Path(__file__).resolve().parent / "top10_licitacoes_pintura_sp_abc.json", "r", encoding="utf-8") as f:
    items = json.load(f)

print("\n--- CHECAGEM DAS 10 LISTADAS ANTERIORMENTE ---")
validas_futuras = []
encerradas = []

for i, it in enumerate(items[:10], 1):
    dt = it.get('data_disputa') or ""
    dt_prefix = dt[:10]
    
    if dt_prefix >= now_date:
        validas_futuras.append(it)
        status = f"✅ DENTRO DO PRAZO (Disputa em {dt})"
    else:
        encerradas.append(it)
        status = f"❌ ENCERRADA / PRAZO PASSADO (Foi em {dt})"
    print(f"[{i}] {it.get('orgao')} | {it.get('municipio')} -> {status}")

print(f"\nTotal no prazo futuro: {len(validas_futuras)} | Encerradas: {len(encerradas)}")
