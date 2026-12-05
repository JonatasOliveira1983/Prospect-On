import requests

leads = [
    "licitacao_pncp_exercito_2bpe",
    "licitacao_pncp_unifesp_90054",
    "licitacao_pncp_aeronautica_gapsp",
    "licitacao_pncp_osasco_ubs"
]

for lid in leads:
    res = requests.get(f"http://127.0.0.1:8002/api/lead/{lid}/edital/packet", timeout=30)
    print(f"Lead {lid} -> Status: {res.status_code}")
