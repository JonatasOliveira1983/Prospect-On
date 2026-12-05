import sys
import os
sys.path.append(os.path.abspath("backend"))

from src.engine.obscura_client import ObscuraClient

obscura = ObscuraClient()

tenders = [
    ('Cidade Ademar', '06108854000172-1-000056/2026'),
    ('Jabaquara Pintura', '46392130000380-1-000018/2026'),
    ('Freguesia', '46392130000895-1-000021/2026'),
    ('TRF3', '05442541000175-1-000042/2026'),
    ('FDE', '57494031000163-1-000088/2026'),
    ('Jabaquara Telecom', '46392130000380-1-000022/2026'),
    ('Parnaiba', '59043513000122-1-000032/2026'),
    ('TRE-SP', '02852264000160-1-000075/2026'),
    ('Barueri', '46523015000135-1-000112/2026'),
    ('Mercado Lapa', '46392130000461-1-000035/2026')
]

for name, num in tenders:
    try:
        url = f"https://pncp.gov.br/api/search/?q={num}&tipos_documento=edital"
        res = obscura.fetch_json(url)
        items = res.get("items", []) if isinstance(res, dict) else []
        if items:
            it = items[0]
            print(f"[{name}] {num} -> Situacao: {it.get('situacao_nome')} | Mod: {it.get('modalidade_licitacao_nome')} | Fim: {it.get('data_fim_recebimento_propostas')}")
        else:
            print(f"[{name}] {num} -> Not found on PNCP search")
    except Exception as e:
        print(f"[{name}] {num} -> Error: {e}")
