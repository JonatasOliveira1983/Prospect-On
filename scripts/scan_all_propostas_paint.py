import json

data = json.load(open('backend/scratch/all_pncp_propostas_sp.json', encoding='utf-8'))
print(f"Total no arquivo all_pncp_propostas_sp.json: {len(data)}")

for item in data:
    txt = json.dumps(item, ensure_ascii=False).lower()
    if any(k in txt for k in ['pintur', 'reform', 'predial', 'alvenaria', 'conservacao']):
        # check if it's service
        if not any(k in txt for k in ['veicul', 'auto', 'médico', 'medico', 'merenda']):
            print("---")
            print("Data:", item.get('data_fim_recebimento_propostas') or item.get('dataAberturaProposta') or item.get('data_sessao'))
            print("Orgao:", item.get('orgao_nome') or item.get('nome_orgao'))
            print("Mun:", item.get('municipio_nome') or item.get('cidade'))
            print("Obj:", str(item.get('objeto') or item.get('objetoCompra'))[:120])
            print("Val:", item.get('valor_global') or item.get('valorTotalEstimado'))
