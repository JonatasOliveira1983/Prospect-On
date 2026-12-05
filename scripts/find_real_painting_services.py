import json
import os

candidates = []

for folder in ['backend/scratch', 'scripts', '.']:
    for f in os.listdir(folder):
        if not f.endswith('.json'):
            continue
        p = os.path.join(folder, f)
        try:
            d = json.load(open(p, encoding='utf-8'))
            items = []
            if isinstance(d, list):
                items = d
            elif isinstance(d, dict):
                for k, v in d.items():
                    if isinstance(v, list):
                        items.extend(v)
            for it in items:
                if not isinstance(it, dict):
                    continue
                dt = (it.get('prazoSessao') or it.get('data_sessao') or it.get('data_disputa') or 
                      it.get('dataEncerramentoProposta') or it.get('dataAberturaProposta') or 
                      it.get('data_fim') or it.get('data_fim_recebimento_propostas') or '')
                if not dt or str(dt)[:10] < '2026-11-24':
                    continue
                obj = (it.get('objeto') or it.get('objetoCompra') or it.get('titulo') or '').lower()
                
                # Exclude purely material purchase if no service
                if 'aquisição de materiais' in obj or 'aquisicao de materiais' in obj or 'compra de tintas' in obj or 'aquisicao de tintas' in obj:
                    if not any(k in obj for k in ['serviço', 'servico', 'execução', 'execucao', 'reforma', 'manutenção', 'manutencao', 'mao de obra', 'mão de obra']):
                        continue
                
                # Exclude automotive
                if 'veículo' in obj or 'veiculo' in obj or 'funilaria' in obj or 'automot' in obj or 'frota' in obj:
                    continue

                # Check for painting / predial service
                if any(k in obj for k in ['pintura', 'repintura', 'reforma e pintura', 'conservação predial', 'manutenção predial', 'servicos comuns de engenharia']):
                    candidates.append({
                        'source': f,
                        'cidade': it.get('cidade') or it.get('municipio') or it.get('municipioNome') or '',
                        'orgao': it.get('orgao') or it.get('orgaoCurto') or it.get('razaoSocial') or '',
                        'objeto': obj,
                        'data': str(dt),
                        'valor': it.get('valor') or it.get('valorEstimado') or it.get('valorTotalEstimado') or 0,
                        'raw': it
                    })
        except:
            pass

print(f"Total serviços de pintura futuros encontrados: {len(candidates)}")
seen = set()
unique = []
for c in candidates:
    key = (c['cidade'].lower(), c['data'][:10], c['objeto'][:30])
    if key not in seen:
        seen.add(key)
        unique.append(c)
        print(f"-> [{c['cidade']}] Data: {c['data']} | R$ {c['valor']:,.2f} | Org: {c['orgao'][:35]}")
        print(f"   Obj: {c['objeto'][:110]}")
        print(f"   Fonte: {c['source']}")
        print("-" * 60)

with open('backend/scratch/servicos_pintura_futuros_filtrados.json', 'w', encoding='utf-8') as f:
    json.dump(unique, f, ensure_ascii=False, indent=2)
