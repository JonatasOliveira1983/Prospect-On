import os
import sys
from fastapi.testclient import TestClient

BACKEND_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if BACKEND_DIR not in sys.path:
    sys.path.insert(0, BACKEND_DIR)

import api as backend_api

client = TestClient(backend_api.app)


def test_mcp_viking_rag_v7_endpoints():
    r_health = client.get("/api/health")
    assert r_health.status_code == 200

    r_mcp = client.get("/api/mcp/status")
    assert r_mcp.status_code == 200
    assert r_mcp.json()["version"] == "7.0.0-CLOUD"

    r_tools = client.get("/api/mcp/tools")
    assert r_tools.status_code == 200
    tool_names = [t["name"] for t in r_tools.json()["tools"]]
    assert "check_document_vault" in tool_names
    assert "bid_strategy_simulate" in tool_names
    assert "pncp_price_statistics" in tool_names

    r_rag = client.post("/api/viking/rag/query", json={"query": "Qual o prazo de impugnação na Lei 14.133?", "tier": "L1"})
    assert r_rag.status_code == 200
    uris = [c["uri"] for c in r_rag.json().get("citations", [])]
    assert "viking://resources/normas/lei-14133" in uris


def test_full_v7_api_flow():
    # Registra ou reutiliza usuário de teste
    reg = client.post("/api/auth/register", json={
        "email": "e2e_v7@prospecton.test",
        "password": "test1234",
        "name": "Operador E2E V7",
    })
    if reg.status_code == 200:
        uid = str(reg.json()["user"]["id"])
    else:
        login = client.post("/api/auth/login", json={"email": "e2e_v7@prospecton.test", "password": "test1234"})
        assert login.status_code == 200
        uid = str(login.json()["user"]["id"])

    headers = {"X-User-Id": uid}

    # 1. Cofre de Documentos
    doc_r = client.post("/api/user/documents", headers=headers, json={
        "doc_type": "CND_FEDERAL",
        "title": "CND Federal E2E",
        "expiry_date": "2099-12-31",
    })
    assert doc_r.status_code == 200
    assert doc_r.json()["item"]["validity_status"] == "VALIDO"

    # 2. Salvar oportunidade + mover estágio Kanban + checar Meu Histórico
    save_r = client.post("/api/bidding/saved", headers=headers, json={
        "pncp_id": "E2E-PNCP-999",
        "orgao": "Prefeitura E2E",
        "objeto": "Serviços de engenharia",
        "uf": "SP",
        "estimated_value": 200000.0,
    })
    assert save_r.status_code == 200

    st_r = client.patch("/api/bidding/saved/E2E-PNCP-999/stage", headers=headers, json={
        "pipeline_stage": "EM_DISPUTA",
        "bid_value": 185000.0,
    })
    assert st_r.status_code == 200
    assert st_r.json()["item"]["pipeline_stage"] == "EM_DISPUTA"

    hist_r = client.get("/api/bidding/my-history", headers=headers)
    assert hist_r.status_code == 200
    assert hist_r.json()["by_stage"]["EM_DISPUTA"] >= 1

    # 3. Monitoramento de Chat + Simulação Stop-Loss
    mon_r = client.post("/api/bidding/monitor/start", headers=headers, json={
        "pncp_id": "E2E-PNCP-999",
        "orgao": "Prefeitura E2E",
        "portal": "Compras.gov",
    })
    assert mon_r.status_code == 200

    sim_r = client.post("/api/bidding/dispute/simulate", headers=headers, json={
        "estimated_value": 200000.0,
        "current_best_bid": 190000.0,
        "decrement_pct": 1.0,
        "cost_floor": 140000.0,
    })
    assert sim_r.status_code == 200
    assert sim_r.json()["can_bid"] is True

    # 4. Chat Oráculo (etapa de confirmação) + Batch Planilha
    chat_r = client.post("/api/bidding/chat", headers=headers, json={
        "message": "Quero pintura predial em SP de hoje até o final do mês",
        "confirmed": False,
    })
    assert chat_r.status_code == 200
    assert chat_r.json()["status"] == "awaiting_confirmation"
    assert chat_r.json()["proposed_filters"]["uf"] == "SP"

    batch_r = client.post("/api/bidding/saved/batch", headers=headers, json={
        "opportunities": [
            {"pncp_id": "BATCH-1", "orgao": "Órgão Batch", "objeto": "Pintura", "uf": "SP", "estimated_value": 50000.0}
        ],
        "list_label": "Lista Teste E2E",
    })
    assert batch_r.status_code == 200
    assert batch_r.json()["count"] == 1
