import json
import re

with open("backend/scratch/pncp_expanded_pool.json", "r", encoding="utf-8") as f:
    pool = json.load(f)

print(f"Total na base expandida: {len(pool)}")

GRANDE_SP_MUNICIPIOS = {
    'sao paulo', 'são paulo', 'guarulhos', 'sao bernardo do campo', 'são bernardo do campo',
    'santo andre', 'santo andré', 'osasco', 'sao caetano do sul', 'são caetano do sul',
    'diadema', 'maua', 'mauá', 'barueri', 'santana de parnaiba', 'santana de parnaíba',
    'cotia', 'taboao da serra', 'taboão da serra', 'embu das artes', 'itapecerica da serra',
    'mogi das cruzes', 'suzano', 'poa', 'poá', 'ferraz de vasconcelos', 'itaquaquecetuba',
    'ribeirao pires', 'ribeirão pires', 'rio grande da serra', 'carapicuiba', 'carapicuíba',
    'itapevi', 'jandira', 'franco da rocha', 'caieiras', 'cajamar', 'aruja', 'arujá',
    'atibaia', 'jundiai', 'jundiaí', 'santos', 'guaruja', 'guarujá', 'cubatao', 'cubatão'
}

pintura_cands = []
telecom_cands = []

for it in pool:
    obj = (it.get("objetoCompra") or "").lower()
    orgao = (it.get("orgaoEntidade", {}).get("razaoSocial") or "").lower()
    mun = (it.get("orgaoEntidade", {}).get("municipioNome") or "").lower()
    val = it.get("valorTotalEstimado") or 0
    fim = it.get("dataEncerramentoProposta") or ""
    
    # Checar se eh futuro (> 12/11/2026)
    if not fim or fim[:10] <= "2026-11-12":
        continue
        
    # Checar se eh Grande SP / ABC / Capital
    is_sp_reg = any(m in mun for m in GRANDE_SP_MUNICIPIOS) or any(m in orgao for m in GRANDE_SP_MUNICIPIOS)
    # Também incluir órgãos estaduais/federais sediados em SP Capital (ex: TRF3, USP, SSP, Secretarias, etc.)
    if any(k in orgao for k in ['tribunal', 'usp', 'secretaria', 'fundação', 'subprefeitura', 'pmesp', 'policia']):
        is_sp_reg = True
        
    if not is_sp_reg:
        continue
        
    # Veto ruído óbvio
    if any(k in obj for k in ['veículo', 'veiculo', 'merenda', 'médico', 'medicamento', 'combustível', 'alimento', 'uniforme', 'lixo']):
        continue

    # Pintura
    if any(k in obj for k in ['pintura', 'fachada', 'impermeabiliz']):
        pintura_cands.append({
            "pncp_id": it.get("numeroControlePNCP"),
            "orgao": it.get("orgaoEntidade", {}).get("razaoSocial"),
            "municipio": it.get("orgaoEntidade", {}).get("municipioNome") or "São Paulo",
            "valor": val,
            "fim": fim,
            "obj": it.get("objetoCompra"),
            "modalidade": it.get("modalidadeNome")
        })
        
    # Telecom / Elétrica
    if any(k in obj for k in ['cabeamento', 'fibra', 'rede lógica', 'rede logica', 'telecom', 'telefonia', 'elétrica', 'eletrica', 'subestação', 'nobreak', 'switch', 'cftv']):
        telecom_cands.append({
            "pncp_id": it.get("numeroControlePNCP"),
            "orgao": it.get("orgaoEntidade", {}).get("razaoSocial"),
            "municipio": it.get("orgaoEntidade", {}).get("municipioNome") or "São Paulo",
            "valor": val,
            "fim": fim,
            "obj": it.get("objetoCompra"),
            "modalidade": it.get("modalidadeNome")
        })

print(f"\nTotal Pintura elegíveis (Grande SP + Futuro): {len(pintura_cands)}")
for p in pintura_cands:
    print(f"  R$ {p['valor']:11,.2f} | Fim: {p['fim']} | Mun: {p['municipio']} | ID: {p['pncp_id']}")
    print(f"    Org: {p['orgao'][:40]} | Obj: {p['obj'][:65]}")

print(f"\nTotal Telecom/Elétrica elegíveis (Grande SP + Futuro): {len(telecom_cands)}")
for t in telecom_cands:
    print(f"  R$ {t['valor']:11,.2f} | Fim: {t['fim']} | Mun: {t['municipio']} | ID: {t['pncp_id']}")
    print(f"    Org: {t['orgao'][:40]} | Obj: {t['obj'][:65]}")

with open("backend/scratch/filtered_sp_candidates.json", "w", encoding="utf-8") as f:
    json.dump({"pintura": pintura_cands, "telecom": telecom_cands}, f, ensure_ascii=False, indent=2)
