"""
Suíte rápida e 100% isolada de rede (CI Guard) para blindar o motor de busca
de oportunidades e o contrato do Oráculo contra regressões em produção.
"""

import asyncio
from datetime import datetime, timedelta

from src.engine import cloud_bidding_service as cbs
from src.engine.oracle_brain import ORACLE_TOOLS_SCHEMA


def _future_iso(days: int) -> str:
    return (datetime.now() + timedelta(days=days)).strftime("%Y-%m-%dT14:00:00")


def _past_iso(days: int) -> str:
    return (datetime.now() - timedelta(days=days)).strftime("%Y-%m-%dT14:00:00")


def _isolate_network(monkeypatch, portal_fn):
    async def _empty_att(*args, **kwargs):
        return []

    async def _empty_multi(*args, **kwargs):
        return []

    async def _noop_sem(client, search_term, candidates, max_check=12, **kwargs):
        return candidates

    async def _empty_items_val(*args, **kwargs):
        return {"estimated_value": 0.0, "orcamento_sigiloso": False, "items_count": 0}

    # Evita chamadas reais a PCP / face_detail / cover PDFs durante CI
    import httpx
    orig_get = httpx.AsyncClient.get

    async def _safe_get(self, url, *args, **kwargs):
        url_s = str(url)
        if "portaldecompraspublicas" in url_s or "/api/consulta/v1/orgaos/" in url_s:
            return httpx.Response(200, json={"result": []})
        return await orig_get(self, url, *args, **kwargs)

    monkeypatch.setattr(httpx.AsyncClient, "get", _safe_get)
    monkeypatch.setattr(cbs, "_query_pncp_search_portal", portal_fn)
    monkeypatch.setattr(cbs, "fetch_pncp_attachments", _empty_att)
    monkeypatch.setattr(cbs, "_fetch_pncp_items_value", _empty_items_val)
    monkeypatch.setattr(cbs, "_semantic_filter_candidates", _noop_sem)
    import src.services.multi_portal_radar as mpr
    monkeypatch.setattr(mpr, "fetch_multi_portal_opportunities", _empty_multi)


def test_ci_open_only_without_date_to_keeps_future_bids(monkeypatch):
    async def _mock_portal(client, keyword, uf, modality, page, page_size, open_only=False):
        return {
            "total": 3,
            "items": [
                {
                    "numero_controle_pncp": "PUB-FUT-15D",
                    "orgao_cnpj": "11111111000111",
                    "ano": 2026,
                    "numero_sequencial": 1,
                    "orgao_nome": "Prefeitura Alpha",
                    "uf": "SP",
                    "municipio_nome": "Campinas",
                    "description": "Contratação de serviços de publicidade institucional",
                    "modalidade_licitacao_nome": "Pregão - Eletrônico",
                    "valor_global": 500000.0,
                    "data_publicacao_pncp": _past_iso(2),
                    "data_fim_vigencia": _future_iso(15),
                },
                {
                    "numero_controle_pncp": "PUB-FUT-60D",
                    "orgao_cnpj": "22222222000122",
                    "ano": 2026,
                    "numero_sequencial": 2,
                    "orgao_nome": "Prefeitura Beta",
                    "uf": "RJ",
                    "municipio_nome": "Niterói",
                    "description": "Agência de publicidade e propaganda",
                    "modalidade_licitacao_nome": "Concorrência - Eletrônica",
                    "valor_global": 1200000.0,
                    "data_publicacao_pncp": _past_iso(1),
                    "data_fim_vigencia": _future_iso(60),
                },
                {
                    "numero_controle_pncp": "PUB-EXPIRED",
                    "orgao_cnpj": "33333333000133",
                    "ano": 2026,
                    "numero_sequencial": 3,
                    "orgao_nome": "Prefeitura Encerrada",
                    "uf": "SP",
                    "municipio_nome": "Santos",
                    "description": "Contratação de agência de publicidade e propaganda",
                    "modalidade_licitacao_nome": "Pregão - Eletrônico",
                    "valor_global": 300000.0,
                    "data_publicacao_pncp": _past_iso(20),
                    "data_fim_vigencia": _past_iso(2),
                },
            ],
        }

    _isolate_network(monkeypatch, _mock_portal)
    res = asyncio.run(
        cbs.search_pncp_cloud(
            keyword="agencia de publicidade e propaganda",
            uf="BRASIL",
            open_only=True,
            limit=10,
        )
    )
    ids = {it["pncp_id"] for it in res["items"]}
    assert "PUB-FUT-15D" in ids
    assert "PUB-FUT-60D" in ids
    assert "PUB-EXPIRED" not in ids
    for rec in res["sources_receipt"]:
        assert rec["found"] >= rec["returned"]


def test_ci_open_only_respects_explicit_date_to(monkeypatch):
    async def _mock_portal(client, keyword, uf, modality, page, page_size, open_only=False):
        return {
            "total": 2,
            "items": [
                {
                    "numero_controle_pncp": "IN-WINDOW",
                    "orgao_cnpj": "11111111000111",
                    "ano": 2026,
                    "numero_sequencial": 1,
                    "orgao_nome": "Prefeitura A",
                    "uf": "SP",
                    "municipio_nome": "São Paulo",
                    "description": "Serviços de pintura predial",
                    "valor_global": 150000.0,
                    "data_publicacao_pncp": _past_iso(1),
                    "data_fim_vigencia": _future_iso(10),
                },
                {
                    "numero_controle_pncp": "AFTER-WINDOW",
                    "orgao_cnpj": "22222222000122",
                    "ano": 2026,
                    "numero_sequencial": 2,
                    "orgao_nome": "Prefeitura B",
                    "uf": "SP",
                    "municipio_nome": "São Paulo",
                    "description": "Serviços de pintura predial",
                    "valor_global": 150000.0,
                    "data_publicacao_pncp": _past_iso(1),
                    "data_fim_vigencia": _future_iso(45),
                },
            ],
        }

    _isolate_network(monkeypatch, _mock_portal)
    dt_limit = (datetime.now() + timedelta(days=20)).strftime("%Y-%m-%d")
    res = asyncio.run(
        cbs.search_pncp_cloud(
            keyword="pintura predial",
            uf="SP",
            date_to=dt_limit,
            open_only=True,
            limit=10,
        )
    )
    ids = [it["pncp_id"] for it in res["items"]]
    assert ids == ["IN-WINDOW"]


def test_ci_pncp_portal_uses_relevance_sort_for_keywords(monkeypatch):
    captured = []

    class _FakeResp:
        status_code = 200

        def json(self):
            return {"items": [], "total": 0}

    class _FakeClient:
        async def get(self, url, params=None, headers=None, timeout=None):
            captured.append(dict(params or {}))
            return _FakeResp()

    asyncio.run(cbs._query_pncp_search_portal(_FakeClient(), "publicidade", "BRASIL", "", 1, 25, open_only=True))
    asyncio.run(cbs._query_pncp_search_portal(_FakeClient(), "", "BRASIL", "", 1, 25, open_only=True))

    assert captured[0]["ordenacao"] == "relevancia"
    assert captured[0]["status"] == "recebendo_proposta"
    assert captured[1]["ordenacao"] == "-data"


def test_ci_relevance_matcher_rejects_off_niche_noise():
    score_fn, _ = cbs._build_relevance_matcher("marketing digital", ["publicidade"])
    assert score_fn("Locação de tendas e banheiros químicos para evento") == 0
    assert score_fn("Telefonia corporativa PABX e VoIP em nuvem") == 0
    assert score_fn("Contratação de agência de marketing digital e redes sociais") > 0


def test_ci_oracle_search_tool_contract_exposes_all_filters():
    tool = next(
        (t for t in ORACLE_TOOLS_SCHEMA if t.get("function", {}).get("name") == "buscar_oportunidades_multi_portal"),
        None,
    )
    assert tool is not None
    props = tool["function"]["parameters"]["properties"]
    expected = {
        "keyword",
        "related_terms",
        "uf",
        "prefer_uf",
        "fallback_national",
        "city",
        "date_from",
        "date_to",
        "modality",
        "min_value",
        "max_value",
        "limit",
        "por_portal",
        "open_only",
    }
    missing = expected - set(props.keys())
    assert not missing, f"Parâmetros faltando na tool do Oráculo: {missing}"


def test_ci_dou_falls_back_to_obscura_js_when_static_html_empty(monkeypatch):
    import httpx
    from src.engine.obscura_client import ObscuraClient
    from src.services import multi_portal_radar as mpr

    class _EmptyHttpClient:
        async def get(self, *args, **kwargs):
            return httpx.Response(200, text="<html><body>JS Shell sem jsonArray</body></html>")

    async def _fake_obscura_fetch(self, url, dump_type="html", timeout=12, wait=2):
        return (
            '<div class="resultados">'
            '<a href="/web/dou/-/aviso-de-licitacao-sebrae-pintura-predial-123">'
            'AVISO DE LICITACAO SEBRAE - Servicos de pintura predial'
            '</a></div>'
        )

    monkeypatch.setattr(ObscuraClient, "is_available", lambda self: True)
    monkeypatch.setattr(ObscuraClient, "fetch_async", _fake_obscura_fetch)

    items = asyncio.run(mpr._fetch_dou_sistema_s_estatais(_EmptyHttpClient(), "pintura", "BRASIL"))
    assert len(items) == 1
    assert items[0]["pncp_id"].startswith("DOU3-")
    assert "SEBRAE" in items[0]["source_portal"]
    assert "in.gov.br/web/dou/-/" in items[0]["link_sistema_origem"]


def test_ci_post_enrichment_min_value_and_cross_portal_dedup(monkeypatch):
    """Garante filtro min_value pós-enriquecimento e deduplicação PNCP × PCP sem CNPJ."""
    async def _mock_portal(client, keyword, uf, modality, page, page_size, open_only=False):
        return {
            "total": 2,
            "items": [
                {
                    "numero_controle_pncp": "MT-PUB-PNCP",
                    "orgao_cnpj": "03238920000105",
                    "ano": 2026,
                    "numero_sequencial": 1,
                    "orgao_nome": "MUNICIPIO DE NOVA SANTA HELENA",
                    "uf": "MT",
                    "municipio_nome": "Nova Santa Helena",
                    "description": "[Portal de Compras Públicas] - Contratação de agência de publicidade e propaganda",
                    "valor_global": None,  # descoberto no enriquecimento como 1.500.000
                    "data_publicacao_pncp": _past_iso(1),
                    "data_fim_vigencia": _future_iso(15),
                },
                {
                    "numero_controle_pncp": "MT-PUB-SMALL",
                    "orgao_cnpj": "99999999000199",
                    "ano": 2026,
                    "numero_sequencial": 2,
                    "orgao_nome": "Prefeitura Pequena",
                    "uf": "MT",
                    "municipio_nome": "Cuiabá",
                    "description": "Contratação de agência de publicidade e propaganda",
                    "valor_global": None,  # descoberto no enriquecimento como 200.000 (< 1M)
                    "data_publicacao_pncp": _past_iso(1),
                    "data_fim_vigencia": _future_iso(15),
                },
            ],
        }

    _isolate_network(monkeypatch, _mock_portal)

    async def _mock_items_val(client, cnpj, ano, seq):
        if cnpj == "03238920000105":
            return {"estimated_value": 1500000.0, "orcamento_sigiloso": False, "items_count": 1}
        if cnpj == "99999999000199":
            return {"estimated_value": 200000.0, "orcamento_sigiloso": False, "items_count": 1}
        return {"estimated_value": 0.0, "orcamento_sigiloso": False, "items_count": 0}

    monkeypatch.setattr(cbs, "_fetch_pncp_items_value", _mock_items_val)

    # Também injeta o mesmo edital de Nova Santa Helena via PCP (sem CNPJ e valor 0)
    import httpx
    orig_get = httpx.AsyncClient.get

    async def _with_pcp_dup(self, url, *args, **kwargs):
        if "portaldecompraspublicas" in str(url):
            return httpx.Response(
                200,
                json={
                    "result": [
                        {
                            "codigoLicitacao": 999,
                            "numero": "01/2026",
                            "resumo": "Contratação de agência de publicidade e propaganda",
                            "razaoSocial": "Prefeitura Municipal de Nova Santa Helena",
                            "unidadeCompradora": {"uf": "MT", "cidade": "Nova Santa Helena"},
                            "dataHoraPublicacao": _past_iso(1),
                            "dataHoraFinalPropostas": _future_iso(15),
                        }
                    ],
                    "nextPage": False,
                },
            )
        return await orig_get(self, url, *args, **kwargs)

    monkeypatch.setattr(httpx.AsyncClient, "get", _with_pcp_dup)

    res = asyncio.run(
        cbs.search_pncp_cloud(
            keyword="publicidade",
            uf="MT",
            open_only=True,
            min_value=1_000_000.0,
            limit=10,
        )
    )
    ids = [it["pncp_id"] for it in res["items"]]
    assert ids == ["MT-PUB-PNCP"]
    assert res["items"][0]["estimated_value"] == 1500000.0


def test_ci_min_value_enriches_larger_pool_before_slicing_limit(monkeypatch):
    """Quando o usuário pede limit=2 acima de 1M, deve enriquecer pool maior antes de fatiar."""
    async def _mock_portal(client, keyword, uf, modality, page, page_size, open_only=False):
        return {
            "total": 5,
            "items": [
                {
                    "numero_controle_pncp": f"SP-TEL-{i}",
                    "orgao_cnpj": f"1000000000010{i}",
                    "ano": 2026,
                    "numero_sequencial": i,
                    "orgao_nome": f"Prefeitura SP {i}",
                    "uf": "SP",
                    "municipio_nome": "São Paulo",
                    "description": f"Serviços de telecomunicações e infraestrutura lote {i}",
                    "valor_global": None,
                    "data_publicacao_pncp": _past_iso(1),
                    "data_fim_vigencia": _future_iso(10 + i),
                }
                for i in range(1, 6)
            ],
        }

    _isolate_network(monkeypatch, _mock_portal)

    async def _mock_items_val(client, cnpj, ano, seq):
        # Primeiros 3 itens abaixo de 1M; itens 4 e 5 acima de 1M
        val = 250_000.0 if int(seq) <= 3 else 1_800_000.0 + int(seq) * 100_000.0
        return {"estimated_value": val, "orcamento_sigiloso": False, "items_count": 1}

    monkeypatch.setattr(cbs, "_fetch_pncp_items_value", _mock_items_val)

    res = asyncio.run(
        cbs.search_pncp_cloud(
            keyword="telecomunicações",
            uf="SP",
            open_only=True,
            min_value=1_000_000.0,
            limit=2,
        )
    )
    ids = [it["pncp_id"] for it in res["items"]]
    assert ids == ["SP-TEL-4", "SP-TEL-5"]
    assert all(it["estimated_value"] >= 1_000_000.0 for it in res["items"])


def test_ci_oracle_exposes_on_demand_dossier_tool_for_sigilosas():
    tool = next(
        (t for t in ORACLE_TOOLS_SCHEMA if t.get("function", {}).get("name") == "gerar_dossie_oportunidade"),
        None,
    )
    assert tool is not None
    props = tool["function"]["parameters"]["properties"]
    assert "indices" in props
    assert "apenas_sigilosas" in props




