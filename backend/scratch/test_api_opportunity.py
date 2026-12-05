import urllib.request
import json
import time

time.sleep(2)
url = "http://localhost:8002/api/lead/pncp_pintura_cidade_ademar_01/opportunity"
try:
    with urllib.request.urlopen(url, timeout=10) as res:
        data = json.loads(res.read().decode())
        print("Success:", data.get("success"), flush=True)
        opp = data.get("opportunity", {})
        print("Orgao:", opp.get("orgao_contratante"), flush=True)
        print("Preco:", opp.get("engenharia_financeira_tributos", {}).get("valor_estimado_contrato"), flush=True)
        print("Status prazo:", opp.get("vigencia_prazos", {}).get("status_prazo"), flush=True)
        print("Prazo envio:", opp.get("vigencia_prazos", {}).get("prazo_envio_propostas"), flush=True)
        print("Endereco:", opp.get("escopo_tecnico", {}).get("local_execucao"), flush=True)
except Exception as e:
    print("Erro test api:", e, flush=True)
