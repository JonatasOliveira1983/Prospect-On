import sys
import os
import json

sys.path.append(os.path.abspath("backend"))
from src.engine.obscura_client import ObscuraClient

obs = ObscuraClient()

top_candidates = [
    {"name": "SAP Cabeamento Rede SP", "cnpj": "96291141000180", "ano": "2026", "seq": "7512"},
    {"name": "PMESP 6 BAEP Canil Santo Andre", "cnpj": "46377800000127", "ano": "2026", "seq": "4846"},
    {"name": "Camara Rio Grande da Serra Pintura Predial", "cnpj": "53720785000133", "ano": "2026", "seq": "5"},
    {"name": "SEDUC Osasco 75 Luminarias e Eletrica", "cnpj": "46384111000140", "ano": "2026", "seq": "1291"},
    {"name": "USP Eletrica Termografia e Diagrama SP", "cnpj": "63025530000104", "ano": "2027", "seq": "19"},
    {"name": "IFSP Guarulhos Predial Continuada", "cnpj": "10882594000165", "ano": "2026", "seq": "689"},
    {"name": "SEDUC Mogi das Cruzes Manutencao Eletrica", "cnpj": "46384111000140", "ano": "2026", "seq": "1300"},
    {"name": "SEFAZ SP Pintura Predial", "cnpj": "46377222000129", "ano": "2026", "seq": "402"},
    {"name": "MPU SP Manutencao Eletrica e Predial", "cnpj": "26989715000102", "ano": "2026", "seq": "1354"},
    {"name": "SME SP Manutencao Predial DEMO", "cnpj": "46392114000125", "ano": "2026", "seq": "929"}
]

details = []

for cand in top_candidates:
    url = f"https://pncp.gov.br/api/pncp/v1/orgaos/{cand['cnpj']}/compras/{cand['ano']}/{cand['seq']}"
    data = obs.fetch_json(url)
    if not data or not isinstance(data, dict):
        print(f"Falha ao carregar {cand['name']}")
        continue
    
    url_files = f"https://pncp.gov.br/api/pncp/v1/orgaos/{cand['cnpj']}/compras/{cand['ano']}/{cand['seq']}/arquivos"
    files_data = obs.fetch_json(url_files)
    file_list = files_data if isinstance(files_data, list) else []
    
    cand_info = {
        "tag": cand["name"],
        "cnpj": cand["cnpj"],
        "ano": cand["ano"],
        "seq": cand["seq"],
        "orgao": data.get("orgaoEntidade", {}).get("razaoSocial"),
        "unidade": data.get("unidadeOrgao", {}).get("nomeUnidade"),
        "municipio": data.get("unidadeOrgao", {}).get("municipioNome"),
        "modalidade": data.get("modalidadeNome"),
        "numero": data.get("numeroCompra"),
        "processo": data.get("processo"),
        "data_abertura": data.get("dataAberturaProposta"),
        "data_encerramento": data.get("dataEncerramentoProposta"),
        "data_publicacao": data.get("dataPublicacaoPncp"),
        "valor_estimado": data.get("valorTotalEstimado", 0.0),
        "objeto": data.get("objetoCompra"),
        "link_origem": data.get("linkSistemaOrigem"),
        "link_pncp": f"https://pncp.gov.br/app/editais/{cand['cnpj']}/{cand['ano']}/{cand['seq']}",
        "arquivos": [{"seq": f.get("sequencialDocumento"), "titulo": f.get("titulo"), "tipo": f.get("tipoDocumentoNome"), "url": f.get("url")} for f in file_list]
    }
    details.append(cand_info)
    
    print("="*75)
    print(f"OPORTUNIDADE: {cand_info['tag']}")
    print(f"ÓRGÃO: {cand_info['orgao']} | MUNICÍPIO: {cand_info['municipio']}")
    print(f"MODALIDADE: {cand_info['modalidade']} nº {cand_info['numero']} (Proc: {cand_info['processo']})")
    print(f"ENCERRAMENTO/DISPUTA: {cand_info['data_encerramento']}")
    print(f"VALOR TOTAL ESTIMADO: R$ {cand_info['valor_estimado']:,.2f}")
    print(f"SISTEMA ORIGEM: {cand_info['link_origem']}")
    print(f"TOTAL ARQUIVOS: {len(file_list)}")
    for f in file_list[:4]:
        print(f"   -> [{f.get('sequencialDocumento')}] {f.get('titulo')}")

with open("scripts/top_candidates_audited.json", "w", encoding="utf-8") as f:
    json.dump(details, f, ensure_ascii=False, indent=2)
print("\nAuditoria concluída com sucesso!")
