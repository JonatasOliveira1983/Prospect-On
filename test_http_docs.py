import urllib.request
import urllib.parse
import json

with open('backend/dados_20_obras.json', encoding='utf-8') as f:
    data = json.load(f)

print('=== TESTE DE HTTP 200 PARA TODOS OS 20 EDITAIS / DOSSIÊS ===')
all_ok = True
for d in data:
    pasta = d['pasta']
    for doc in d['documentos']:
        arq = doc['arquivo']
        url = f"http://localhost:3000/api/documentos-oportunidade?folder={urllib.parse.quote(pasta)}&file={urllib.parse.quote(arq)}"
        req = urllib.request.Request(url, method='HEAD')
        try:
            with urllib.request.urlopen(req) as resp:
                if resp.status != 200:
                    print(f"ERRO: {d['codigo']} {arq} -> Status {resp.status}")
                    all_ok = False
        except Exception as e:
            print(f"ERRO: {d['codigo']} {arq} -> {e}")
            all_ok = False

if all_ok:
    print('SUCESSO TOTAL: 100% dos links de documentos retornam HTTP 200 OK!')
