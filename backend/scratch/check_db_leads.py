# -*- coding: utf-8 -*-
import sqlite3
import json
from pathlib import Path

db_path = Path("backend/data/prospecton.db")
if not db_path.exists():
    print("Banco não encontrado")
    exit(0)

conn = sqlite3.connect(str(db_path))
cursor = conn.cursor()
cursor.execute("SELECT id, name, address, pilar, category, resumo_sinal, demand_json FROM leads WHERE pilar = 'A'")
rows = cursor.fetchall()
print(f"Total leads Pilar A no banco: {len(rows)}")

for r in rows:
    lead_id, name, addr, pilar, cat, resumo, d_raw = r
    d = json.loads(d_raw) if d_raw else {}
    dt = d.get('data_abertura') or d.get('data_disputa') or d.get('data_fim_recebimento_propostas') or ''
    valor = d.get('valor_total') or d.get('valor_total_estimado') or 0
    print(f"\nID: {lead_id} | Nome: {name}")
    print(f"Endereço: {addr}")
    print(f"Data: {dt} | Valor: {valor}")
    print(f"Resumo: {resumo[:120] if resumo else ''}")
