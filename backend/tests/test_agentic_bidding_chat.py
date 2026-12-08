import asyncio
from datetime import datetime, timedelta
import pytest

from src.engine.agentic_bidding_chat import (
    enrich_search_items_with_triage,
    stream_agentic_bidding_chat,
)
from src.utils.database import Database


def _collect_stream(**kwargs):
    async def _run():
        events = []
        async for evt in stream_agentic_bidding_chat(**kwargs):
            events.append(evt)
        return events

    return asyncio.run(_run())


def test_agentic_chat_vault_check_uses_laura_tool():
    docs = [
        {"title": "CND Federal", "doc_type": "CND_FEDERAL", "validity_status": "VALIDO"},
        {"title": "CRF FGTS", "doc_type": "FGTS", "validity_status": "VENCIDO"},
    ]
    events = _collect_stream(
        message="Verificar validade das minhas certidões no Cofre",
        user_documents=docs,
    )
    tool_results = [e for e in events if e.get("type") == "tool_result"]
    done = next(e for e in events if e.get("type") == "done")["payload"]
    assert len(tool_results) == 1
    assert tool_results[0]["tool"]["name"] == "check_document_vault"
    assert done["intent"] == "vault_check"
    assert "CRF FGTS" in done["reply"]


def test_agentic_chat_legal_rag_uses_openviking():
    events = _collect_stream(
        message="Qual o prazo de impugnação na Lei 14.133/2021?",
    )
    tool_results = [e for e in events if e.get("type") == "tool_result"]
    done = next(e for e in events if e.get("type") == "done")["payload"]
    assert any(t["tool"]["name"] == "openviking_read" for t in tool_results)
    assert done["intent"] == "legal_rag"
    assert "164" in done["reply"]


def test_agentic_chat_navigate_intent():
    events = _collect_stream(message="Abrir cofre")
    nav_events = [e for e in events if e.get("type") == "navigate"]
    assert len(nav_events) == 1
    assert nav_events[0]["tab"] == "vault"


def test_triage_computes_art_164_deadline_and_laura_preview():
    future_date = (datetime.now() + timedelta(days=10)).strftime("%d/%m/%Y 09:00")
    items = [
        {
            "pncp_id": "123-2026-1",
            "uf": "SP",
            "objeto": "Pintura predial de fachada",
            "estimated_value": 150000.0,
            "session_date": future_date,
        }
    ]
    enriched = enrich_search_items_with_triage(
        items,
        user_profile={"niche": "pintura predial", "target_ufs": "SP"},
        user_documents=[{"title": "CND Federal", "doc_type": "CND_FEDERAL", "validity_status": "VALIDO"}],
    )
    assert enriched[0]["impugnacao_aberta"] is True
    assert enriched[0]["business_days_to_session"] >= 5
    assert enriched[0]["laya_preview"]["status"] == "APTO"


def test_database_chat_persistence(tmp_path):
    db_file = tmp_path / "test_chat.db"
    db = Database(db_path=str(db_file))
    db.save_bidding_chat_message(999, "user", "Buscar pintura em SP")
    db.save_bidding_chat_message(
        999,
        "assistant",
        "Entendi: pintura em SP. Confirma?",
        meta={"motor": "Oráculo PNCP Agêntico"},
    )
    msgs = db.get_bidding_chat_messages(999)
    assert len(msgs) == 2
    assert msgs[0]["role"] == "user"
    assert msgs[1]["meta"]["motor"] == "Oráculo PNCP Agêntico"
    assert db.clear_bidding_chat_messages(999) is True
    assert db.get_bidding_chat_messages(999) == []


def test_database_multi_company_and_extracted_docs(tmp_path):
    db_file = tmp_path / "test_vault.db"
    db = Database(db_path=str(db_file))

    c1 = db.upsert_user_company(
        77,
        {
            "cnpj": "12345678000199",
            "razao_social": "Base Forte Pinturas Ltda",
            "porte": "ME",
            "cnae_principal": "4330-4/04 - Serviços de pintura de edifícios",
            "uf": "SP",
            "city": "Monções",
            "niche": "pintura predial",
            "min_margin": 18.0,
        },
    )
    assert c1["is_default"] is True

    c2 = db.upsert_user_company(
        77,
        {
            "cnpj": "98765432000100",
            "razao_social": "Solar Engenharia SA",
            "porte": "EPP",
            "uf": "PR",
            "niche": "energia solar",
            "is_default": False,
        },
    )
    assert len(db.get_user_companies(77)) == 2
    assert db.get_active_user_company(77)["id"] == c1["id"]

    db.set_default_user_company(77, c2["id"])
    assert db.get_active_user_company(77)["id"] == c2["id"]

    doc = db.upsert_user_document(
        77,
        {
            "company_id": c2["id"],
            "doc_type": "CND_FEDERAL",
            "title": "CND Federal Solar",
            "file_name": "cnd_solar.pdf",
            "file_path": "/tmp/cnd_solar.pdf",
            "mime_type": "application/pdf",
            "extracted_text": "Certidão Negativa de Débitos válida.",
        },
    )
    assert doc["company_id"] == c2["id"]
    assert doc["has_extracted_text"] is True
    assert db.delete_user_company(77, c1["id"]) is True


def test_agentic_chat_participate_and_move_kanban(tmp_path):
    db_file = tmp_path / "test_mcp_flow.db"
    db = Database(db_path=str(db_file))

    comp = db.upsert_user_company(
        88,
        {
            "cnpj": "12345678000199",
            "razao_social": "Base Forte Pinturas Ltda",
            "porte": "ME",
            "uf": "SP",
            "niche": "pintura predial",
            "min_margin": 15.0,
        },
    )
    docs = [
        db.upsert_user_document(
            88,
            {
                "company_id": comp["id"],
                "doc_type": "CND_FEDERAL",
                "title": "CND Federal",
                "expiry_date": (datetime.now() + timedelta(days=30)).strftime("%Y-%m-%d"),
            },
        ),
        db.upsert_user_document(
            88,
            {
                "company_id": comp["id"],
                "doc_type": "FGTS",
                "title": "CRF FGTS",
                "expiry_date": (datetime.now() + timedelta(days=30)).strftime("%Y-%m-%d"),
            },
        ),
        db.upsert_user_document(
            88,
            {
                "company_id": comp["id"],
                "doc_type": "CNDT",
                "title": "CNDT Trabalhista",
                "expiry_date": (datetime.now() + timedelta(days=30)).strftime("%Y-%m-%d"),
            },
        ),
        db.upsert_user_document(
            88,
            {
                "company_id": comp["id"],
                "doc_type": "CND_MUNICIPAL",
                "title": "CND Municipal",
                "expiry_date": (datetime.now() + timedelta(days=30)).strftime("%Y-%m-%d"),
            },
        ),
    ]
    active_results = [
        {
            "pncp_id": "PNCP-2026-001",
            "orgao": "Prefeitura de Monções",
            "objeto": "Serviços de pintura predial de escola municipal",
            "uf": "SP",
            "city": "Monções",
            "edital_number": "12/2026",
            "estimated_value": 200000.0,
        }
    ]

    events = _collect_stream(
        message="Quero participar da oportunidade 1",
        user_id=88,
        db=db,
        companies=[comp],
        user_documents=docs,
        active_results=active_results,
    )
    assert any(e.get("type") == "kanban_updated" for e in events)
    assert any(e.get("type") == "dispute_prepared" for e in events)
    done = next(e for e in events if e.get("type") == "done")["payload"]
    assert done["intent"] == "participate_opportunity"
    assert done["kanban_updated"] is True
    assert done["dispute_prepared"]["pncp_id"] == "PNCP-2026-001"

    saved_list = db.get_saved_opportunities(88)
    assert len(saved_list) == 1
    assert saved_list[0]["pipeline_stage"] == "HABILITACAO_OK"

    move_events = _collect_stream(
        message="Move o edital 1 para Proposta Enviada por R$ 185.000",
        user_id=88,
        db=db,
        companies=[comp],
        user_documents=docs,
        saved_opportunities=saved_list,
    )
    assert any(e.get("type") == "kanban_updated" for e in move_events)
    saved_after = db.get_saved_opportunities(88)
    assert saved_after[0]["pipeline_stage"] == "PROPOSTA_ENVIADA"
    assert saved_after[0]["bid_value"] == 185000.0
