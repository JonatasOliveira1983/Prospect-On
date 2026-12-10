import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from src.services.legal_knowledge_service import (
    get_article,
    get_relevant_legal_context,
    list_norms,
    search_articles,
)
from src.services.rtc_tax_service import (
    get_rtc_reference_catalog,
    simulate_rtc_bidding,
)


def test_legal_corpus_loaded_with_key_norms():
    info = list_norms()
    assert info["total_articles"] >= 900
    ids = {n["id"] for n in info["norms"]}
    assert "LEI_14133_2021" in ids
    assert "LC_123_2006" in ids
    assert "LC_214_2025" in ids
    assert "LEI_12846_2013" in ids


def test_legal_article_lookup_and_search():
    art124 = get_article("LEI_14133_2021", "124")
    assert art124 is not None
    assert "14.133" in art124["norm_short"]
    assert len(art124["text"]) > 50

    hits = search_articles("sigiloso", norm_id="LEI_14133_2021", limit=5)
    assert len(hits) > 0
    assert any(h["article"] == "24" for h in hits)

    ctx = get_relevant_legal_context("impugnação edital Art. 164", max_articles=3)
    assert "BASE LEGAL OFICIAL VERIFICADA" in ctx
    assert "Art. 164" in ctx


def test_rtc_reference_and_simulation_2026_2027_2033():
    ref = get_rtc_reference_catalog()
    assert len(ref["schedule"]) == 8
    assert len(ref["classifications"]) == 4

    s2026 = simulate_rtc_bidding(valor_operacao=100000, uf_destino="SP", ano=2026, regime_atual="LUCRO_PRESUMIDO")
    assert s2026["breakdown"]["cbs_rate_pct"] == 0.9
    assert s2026["breakdown"]["ibs_uf_rate_pct"] == 0.1

    s2027 = simulate_rtc_bidding(
        valor_operacao=250000,
        uf_destino="SP",
        ano=2027,
        regime_atual="LUCRO_PRESUMIDO",
        tipo_operacao="SERVICO",
        classificacao_rtc="PADRAO",
        creditos_insumos_pct=15.0,
        margem_desejada_pct=15.0,
    )
    assert s2027["comparison"]["rtc_effective_rate_pct"] > s2027["comparison"]["legacy_effective_rate_pct"]
    assert s2027["stop_loss"]["preco_minimo_rtc"] > s2027["stop_loss"]["preco_minimo_atual"]

    s_eng = simulate_rtc_bidding(
        valor_operacao=250000,
        uf_destino="MG",
        ano=2033,
        regime_atual="LUCRO_PRESUMIDO",
        classificacao_rtc="REDUCAO_30",
    )
    assert s_eng["breakdown"]["cbs_rate_pct"] < 8.8
