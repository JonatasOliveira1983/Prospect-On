import sys
import os
import json
from datetime import datetime, timedelta
sys.path.append(os.path.abspath("backend"))

from src.engine.obscura_client import ObscuraClient

obscura = ObscuraClient()

# Hoje é 11/11/2026 (ou no tempo do sistema). Vamos ver a data atual:
now = datetime.now()
print(f"Data local: {now}")

# Vamos consultar a API do PNCP de contratações com propostas abertas
# O endpoint oficial do PNCP para editais com recebimento de proposta aberto:
# https://pncp.gov.br/api/consulta/v1/contratacoes/proposta
# dataInicial e dataFinal referem-se à data de encerramento da proposta

dt_ini = now.strftime("%Y%m%d")
dt_fim = (now + timedelta(days=45)).strftime("%Y%m%d")

print(f"Buscando no PNCP de {dt_ini} até {dt_fim} para UF=SP...")

url = f"https://pncp.gov.br/api/consulta/v1/contratacoes/proposta?dataInicial={dt_ini}&dataFinal={dt_fim}&uf=SP&codigoModalidadeContratacao=6&pagina=1&tamanhoPagina=50"
# modalidade 6 = Pregão Eletrônico, 8 = Dispensa

res = obscura.fetch_json(url)
print("Tipo retorno:", type(res))
if isinstance(res, dict):
    print("Keys:", res.keys())
    data = res.get("data", [])
    print(f"Total retornados na página: {len(data)}")
    for i, it in enumerate(data[:10]):
        print(f"[{i+1}] {it.get('nomeRazaoSocialFornecedor') or it.get('orgaoEntidade', {}).get('razaoSocial')} | Objeto: {it.get('objetoCompra')[:80]}... | Fim: {it.get('dataEncerramentoProposta')} | Mod: {it.get('modalidadeNome')}")
