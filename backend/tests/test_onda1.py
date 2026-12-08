import os
import sys
import asyncio
import tempfile
import pytest

BACKEND_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if BACKEND_DIR not in sys.path:
    sys.path.insert(0, BACKEND_DIR)

from src.utils.database import Database
from src.engine.cloud_bidding_service import run_laya_niche_audit, ask_edital_in_memory
from src.engine.legal_petitions_engine import generate_legal_petition


def test_database_documents_and_pipeline(tmp_path):
    db_file = str(tmp_path / "test_onda1.db")
    db = Database(db_path=db_file)
    user = db.register_user("onda1@test.com", "123456", "Empresa Teste")
    uid = user["id"]

    # 1. Cofre de documentos
    doc_ok = db.upsert_user_document(uid, {
        "doc_type": "CND_FEDERAL",
        "title": "CND Federal Teste",
        "expiry_date": "2099-12-31",
    })
    assert doc_ok["validity_status"] == "VALIDO"

    doc_exp = db.upsert_user_document(uid, {
        "doc_type": "FGTS",
        "title": "CRF FGTS Vencido",
        "expiry_date": "2020-01-01",
    })
    assert doc_exp["validity_status"] == "VENCIDO"

    docs = db.get_user_documents(uid)
    assert len(docs) == 2

    # 2. Pipeline Kanban e Métricas
    db.save_opportunity(uid, {
        "pncp_id": "PNCP-001",
        "orgao": "Prefeitura Teste",
        "objeto": "Pintura predial",
        "uf": "SP",
        "estimated_value": 100000.0,
    })
    updated = db.update_saved_opportunity_stage(uid, "PNCP-001", "GANHA", bid_value=92000.0, outcome_notes="Vencemos")
    assert updated["pipeline_stage"] == "GANHA"
    assert updated["bid_value"] == 92000.0

    metrics = db.get_user_bidding_metrics(uid)
    assert metrics["total_saved"] == 1
    assert metrics["by_stage"]["GANHA"] == 1
    assert metrics["win_rate_pct"] == 100.0
    assert metrics["total_won_value"] == 92000.0

    # 3. Laya cruzando cofre
    audit = run_laya_niche_audit(
        {"pncp_id": "PNCP-001", "uf": "SP", "objeto": "Pintura predial", "estimated_value": 100000.0},
        {"niche": "pintura", "target_ufs": "SP"},
        pdf_text="Exige CND Federal, FGTS e CNDT.",
        user_documents=docs,
    )
    assert audit["document_checklist"]["total_required"] >= 3
    assert audit["document_checklist"]["valid_count"] == 1
    assert any("CRF / FGTS" in m for m in audit["document_checklist"]["missing_or_expired"])


def test_legal_petition_and_ask_edital_fallback():
    opp = {
        "pncp_id": "PNCP-002",
        "orgao": "Câmara Municipal de Teste",
        "edital_number": "01/2026",
        "process_number": "100/2026",
        "objeto": "Contratação de serviços de pintura",
        "city": "São Paulo",
    }
    profile = {"company_name": "Base Forte LTDA", "cnpj": "12.345.678/0001-99"}

    res_pet = asyncio.run(
        generate_legal_petition(opp, profile, "impugnacao", "Exigência restritiva de marca única")
    )
    assert res_pet["petition_type"] == "impugnacao"
    assert "IMPUGNAÇÃO" in res_pet["title"]
    assert "14.133/2021" in res_pet["content"]

    res_ask = asyncio.run(ask_edital_in_memory(opp, "Qual o prazo de entrega?"))
    assert "answer" in res_ask
    assert res_ask["answer"]
