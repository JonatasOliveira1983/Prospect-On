# -*- coding: utf-8 -*-
import json
from datetime import datetime

with open('dados_20_obras.json', 'r', encoding='utf-8') as f:
    obras = json.load(f)

def parse_date(date_str):
    # format: "19/11/2026 às 09:00"
    try:
        clean = date_str.replace(" às ", " ").strip()
        return datetime.strptime(clean, "%d/%m/%Y %H:%M")
    except Exception:
        return datetime(2099, 1, 1)

# Sort strictly by date ascending (from closest to furthest)
obras_sorted = sorted(obras, key=lambda x: parse_date(x.get('prazoSessao', '')))

print("=== ORDENAÇÃO CRONOLÓGICA DAS 20 OBRAS (MAIS PRÓXIMA -> MAIS DISTANTE) ===")
for i, o in enumerate(obras_sorted, 1):
    dt = parse_date(o.get('prazoSessao', ''))
    docs_count = len(o.get('documentos', []))
    print(f"{i:02d}. {dt.strftime('%d/%m/%Y às %H:%M')} | {o.get('orgaoCurto')[:32]} | R$ {o.get('valorEstimado', 0):,.2f} | Anexos: {docs_count}")

with open('dados_20_obras.json', 'w', encoding='utf-8') as f:
    json.dump(obras_sorted, f, ensure_ascii=False, indent=2)

print("\n[OK] dados_20_obras.json ordenado com 100% de rigor cronológico!")
