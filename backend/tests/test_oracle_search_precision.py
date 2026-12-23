import asyncio
from datetime import datetime, timedelta
import pytest

from src.engine import cloud_bidding_service as cbs


def _future_iso(days: int) -> str:
    return (datetime.now() + timedelta(days=days)).strftime("%Y-%m-%dT14:00:00")


def _past_iso(days: int) -> str:
    return (datetime.now() - timedelta(days=days)).strftime("%Y-%m-%dT14:00:00")


def test_v1_fallback_strictly_rejects_unrelated_items(monkeypatch):
    async def _empty_portal(*args, **kwargs):
        return {"items": [], "total": 0}

    async def _mock_v1(client, params):
        return {
            "totalRegistros": 3,
            "data": [
                {
                    "numeroControlePNCP": "SP-CARRO-1",
                    "orgaoEntidade": {"cnpj": "11111111000111", "razaoSocial": "Prefeitura Teste"},
                    "unidadeOrgao": {"ufSigla": "SP", "municipioNome": "São Paulo", "nomeUnidade": "Sec Saúde"},
                    "anoCompra": 2026,
                    "sequencialCompra": 1,
                    "objetoCompra": "CONTRATACAO DE SERVICOS MECANICOS PARA MANUTENCAO DO VEICULO ONIX",
                    "modalidadeNome": "Dispensa de Licitação",
                    "codigoModalidadeContratacao": 8,
                    "valorTotalEstimado": 2345.0,
                    "dataPublicacaoPncp": _past_iso(1),
                    "dataEncerramentoProposta": _future_iso(3),
                },
                {
                    "numeroControlePNCP": "SP-LIXO-2",
                    "orgaoEntidade": {"cnpj": "22222222000122", "razaoSocial": "Prefeitura Lixo"},
                    "unidadeOrgao": {"ufSigla": "SP", "municipioNome": "Iracemápolis", "nomeUnidade": "Obras"},
                    "anoCompra": 2026,
                    "sequencialCompra": 2,
                    "objetoCompra": "COLETA MANUAL E MECANICA DE RESIDUOS SOLIDOS DOMICILIARES",
                    "modalidadeNome": "Dispensa de Licitação",
                    "codigoModalidadeContratacao": 8,
                    "valorTotalEstimado": 90000.0,
                    "dataPublicacaoPncp": _past_iso(1),
                    "dataEncerramentoProposta": _future_iso(4),
                },
                {
                    "numeroControlePNCP": "SP-MKT-3",
                    "orgaoEntidade": {"cnpj": "33333333000133", "razaoSocial": "Câmara Municipal"},
                    "unidadeOrgao": {"ufSigla": "SP", "municipioNome": "Campinas", "nomeUnidade": "Comunicação"},
                    "anoCompra": 2026,
                    "sequencialCompra": 3,
                    "objetoCompra": "CONTRATACAO DE AGENCIA DE MARKETING DIGITAL E GESTAO DE REDES SOCIAIS",
                    "modalidadeNome": "Pregão - Eletrônico",
                    "codigoModalidadeContratacao": 6,
                    "valorTotalEstimado": 85000.0,
                    "dataPublicacaoPncp": _past_iso(1),
                    "dataEncerramentoProposta": _future_iso(5),
                },
            ],
        }

    async def _empty_att(*args, **kwargs):
        return []

    monkeypatch.setattr(cbs, "_query_pncp_search_portal", _empty_portal)
    monkeypatch.setattr(cbs, "_query_pncp_single", _mock_v1)
    monkeypatch.setattr(cbs, "fetch_pncp_attachments", _empty_att)

    res = asyncio.run(
        cbs.search_pncp_cloud(
            keyword="marketing digital",
            uf="SP",
            date_from=datetime.now().strftime("%Y-%m-%d"),
            date_to=(datetime.now() + timedelta(days=20)).strftime("%Y-%m-%d"),
            modalities=["6", "8"],
            limit=5,
            open_only=True,
            related_terms=["redes sociais", "publicidade"],
        )
    )
    assert len(res["items"]) == 1
    assert res["items"][0]["pncp_id"] == "SP-MKT-3"


def test_priority_uf_and_national_fallback_respects_exact_limit(monkeypatch):
    async def _mock_portal(client, keyword, uf, modality, page, page_size, open_only=False):
        if uf == "SP":
            items = [
                {
                    "numero_controle_pncp": f"SP-MKT-{i}",
                    "orgao_cnpj": f"1000000000010{i}",
                    "ano": 2026,
                    "numero_sequencial": i,
                    "orgao_nome": f"Prefeitura SP {i}",
                    "uf": "SP",
                    "municipio_nome": "São Paulo",
                    "description": f"Serviços de marketing digital e mídias sociais lote {i}",
                    "modalidade_licitacao_nome": "Pregão - Eletrônico",
                    "data_publicacao_pncp": _past_iso(2),
                    "data_fim_vigencia": _future_iso(4 + i),
                }
                for i in range(1, 3)
            ]
            return {"items": items, "total": 2}
        # Nacional traz outros estados + repetidos de SP + 1 item genérico só com "digital" (deve ser rejeitado)
        other_ufs = ["MG", "PR", "SC", "RS", "GO", "BA"]
        items = [
            {
                "numero_controle_pncp": f"NAT-MKT-{idx}",
                "orgao_cnpj": f"2000000000010{idx}",
                "ano": 2026,
                "numero_sequencial": 10 + idx,
                "orgao_nome": f"Prefeitura {u}",
                "uf": u,
                "municipio_nome": "Capital",
                "description": f"Contratação de empresa especializada em marketing digital e redes sociais ({u})",
                "modalidade_licitacao_nome": "Dispensa de Licitação",
                "data_publicacao_pncp": _past_iso(1),
                "data_fim_vigencia": _future_iso(3 + idx),
            }
            for idx, u in enumerate(other_ufs)
        ] + [
            {
                "numero_controle_pncp": "SP-MKT-1",
                "orgao_cnpj": "10000000000101",
                "ano": 2026,
                "numero_sequencial": 1,
                "orgao_nome": "Prefeitura SP 1",
                "uf": "SP",
                "municipio_nome": "São Paulo",
                "description": "Serviços de marketing digital e mídias sociais lote 1",
                "modalidade_licitacao_nome": "Pregão - Eletrônico",
                "data_publicacao_pncp": _past_iso(2),
                "data_fim_vigencia": _future_iso(5),
            },
            {
                "numero_controle_pncp": "RS-SOFTWARE-NOISE",
                "orgao_cnpj": "90000000000199",
                "ano": 2026,
                "numero_sequencial": 99,
                "orgao_nome": "Órgão TI",
                "uf": "RS",
                "municipio_nome": "Porto Alegre",
                "description": "Aquisição de certificado digital e-CPF e licenças de software",
                "modalidade_licitacao_nome": "Pregão - Eletrônico",
                "data_publicacao_pncp": _past_iso(1),
                "data_fim_vigencia": _future_iso(4),
            },
        ]
        return {"items": items, "total": len(items)}

    async def _empty_att(*args, **kwargs):
        return []

    monkeypatch.setattr(cbs, "_query_pncp_search_portal", _mock_portal)
    monkeypatch.setattr(cbs, "fetch_pncp_attachments", _empty_att)

    res = asyncio.run(
        cbs.search_pncp_cloud(
            keyword="marketing digital",
            uf="BRASIL",
            prefer_uf="SP",
            fallback_national=True,
            date_from=datetime.now().strftime("%Y-%m-%d"),
            date_to=(datetime.now() + timedelta(days=25)).strftime("%Y-%m-%d"),
            modalities=["6", "8"],
            limit=5,
            open_only=True,
            related_terms=["redes sociais", "publicidade"],
        )
    )
    assert len(res["items"]) == 5
    assert res["items"][0]["uf"] == "SP"
    assert res["items"][1]["uf"] == "SP"
    assert all(it["pncp_id"] != "RS-SOFTWARE-NOISE" for it in res["items"])
    assert res["meta_summary"]["preferred_count"] == 2
    assert res["meta_summary"]["fallback_count"] == 3


def test_open_only_rejects_expired_sessions(monkeypatch):
    async def _mock_portal(client, keyword, uf, modality, page, page_size, open_only=False):
        return {
            "items": [
                {
                    "numero_controle_pncp": "EXPIRADA-1",
                    "orgao_cnpj": "11111111000111",
                    "ano": 2026,
                    "numero_sequencial": 1,
                    "orgao_nome": "Prefeitura Expirada",
                    "uf": "SP",
                    "municipio_nome": "Itapetininga",
                    "description": "Serviços de marketing digital",
                    "data_publicacao_pncp": _past_iso(10),
                    "data_fim_vigencia": _past_iso(3),
                },
                {
                    "numero_controle_pncp": "ABERTA-1",
                    "orgao_cnpj": "22222222000122",
                    "ano": 2026,
                    "numero_sequencial": 2,
                    "orgao_nome": "Prefeitura Aberta",
                    "uf": "SP",
                    "municipio_nome": "Sorocaba",
                    "description": "Contratação de marketing digital e social media",
                    "data_publicacao_pncp": _past_iso(5),
                    "data_fim_vigencia": _future_iso(4),
                },
            ],
            "total": 2,
        }

    async def _empty_att(*args, **kwargs):
        return []

    monkeypatch.setattr(cbs, "_query_pncp_search_portal", _mock_portal)
    monkeypatch.setattr(cbs, "fetch_pncp_attachments", _empty_att)

    res = asyncio.run(
        cbs.search_pncp_cloud(
            keyword="marketing digital",
            uf="SP",
            date_from=datetime.now().strftime("%Y-%m-%d"),
            date_to=(datetime.now() + timedelta(days=20)).strftime("%Y-%m-%d"),
            open_only=True,
            limit=5,
        )
    )
    assert [it["pncp_id"] for it in res["items"]] == ["ABERTA-1"]


def test_laura_penalizes_off_niche_items():
    audit = cbs.run_laya_niche_audit(
        opportunity={
            "pncp_id": "X-1",
            "uf": "SP",
            "objeto": "MANUTENCAO MECANICA DO VEICULO ONIX",
            "estimated_value": 2345.0,
        },
        user_profile={"target_ufs": "SP"},
        search_keyword="marketing digital",
        related_terms=["redes sociais", "publicidade"],
    )
    assert audit["score"] < 50
    assert audit["status"] == "FORA_DO_NICHO"



def test_planilha_kanban_separation_and_slash_pncp_id_routes(tmp_path, monkeypatch):
    from fastapi.testclient import TestClient
    import api
    from src.utils.database import Database

    db = Database(db_path=str(tmp_path / "test_planilha_kanban.db"))
    monkeypatch.setattr(api, "db", db)

    user = db.register_user_with_voucher(
        email="planilha@empresa.com.br",
        password="Senha123!",
        name="Empresa Planilha LTDA",
        voucher_code=db.create_voucher(code="PLNTST", recipient_name="Teste")["code"],
    )
    uid = str(user["id"])
    headers = {"x-user-id": uid}
    client = TestClient(api.app)

    slash_id_1 = "46231890000143-1-000704/2026"
    slash_id_2 = "46231890000143-1-000705/2026"

    batch_resp = client.post(
        "/api/bidding/saved/batch",
        headers=headers,
        json={
            "list_label": "Marketing SP",
            "opportunities": [
                {"pncp_id": slash_id_1, "orgao": "Prefeitura Alpha", "objeto": "Marketing Digital"},
                {"pncp_id": slash_id_2, "orgao": "Prefeitura Beta", "objeto": "Redes Sociais"},
            ],
        },
    )
    assert batch_resp.status_code == 200
    assert batch_resp.json()["count"] == 2

    saved_items = db.get_saved_opportunities(user["id"])
    assert len(saved_items) == 2
    assert all(it["pipeline_stage"] == "PLANILHA" for it in saved_items)

    metrics_before = db.get_user_bidding_metrics(user["id"])
    assert metrics_before["total_planilha"] == 2
    assert metrics_before["total_kanban"] == 0

    stage_resp = client.patch(
        "/api/bidding/saved/stage",
        headers=headers,
        json={"pncp_id": slash_id_1, "pipeline_stage": "DOSSIE_GERADO"},
    )
    assert stage_resp.status_code == 200
    assert stage_resp.json()["success"] is True

    metrics_after = db.get_user_bidding_metrics(user["id"])
    assert metrics_after["total_planilha"] == 1
    assert metrics_after["total_kanban"] == 1
    assert metrics_after["by_stage"]["DOSSIE_GERADO"] == 1

    stage_next_resp = client.patch(
        "/api/bidding/saved/stage",
        headers=headers,
        json={"pncp_id": slash_id_1, "pipeline_stage": "ANALISANDO"},
    )
    assert stage_next_resp.status_code == 200
    assert stage_next_resp.json()["success"] is True

    del_resp = client.delete(f"/api/bidding/saved?pncp_id={slash_id_1}", headers=headers)
    assert del_resp.status_code == 200
    assert del_resp.json()["success"] is True
    assert len(db.get_saved_opportunities(user["id"])) == 1

    bulk_del_resp = client.post(
        "/api/bidding/saved/delete-batch",
        headers=headers,
        json={"pncp_ids": [slash_id_2]},
    )
    assert bulk_del_resp.status_code == 200
    assert bulk_del_resp.json()["deleted"] == 1
    assert db.get_saved_opportunities(user["id"]) == []


def test_extract_cover_price_and_date_patterns():
    cover_text = (
        "AVISO DE DISPENSA ELETRÔNICA Nº 012/2026\n"
        "Data da Sessão: 18/12/2026 às 09:00\n"
        "Valor Global Estimado: R$ 145.320,50\n"
    )
    parsed = cbs._extract_cover_price_and_date(cover_text)
    assert parsed["estimated_value"] == pytest.approx(145320.50)
    assert parsed["orcamento_sigiloso"] is False
    assert "18/12/2026" in parsed["session_date"]
    assert "09:00" in parsed["session_date"]

    sigiloso_text = (
        "PREGÃO ELETRÔNICO Nº 044/2026\n"
        "Abertura das Propostas: 22/12/2026 as 10h30\n"
        "O valor estimado possui orçamento sigiloso nos termos da Lei 14.133/2021.\n"
    )
    parsed_sig = cbs._extract_cover_price_and_date(sigiloso_text)
    assert parsed_sig["orcamento_sigiloso"] is True
    assert parsed_sig["estimated_value"] == 0.0
    assert "22/12/2026" in parsed_sig["session_date"]



def test_legacy_dossier_row_migration_promotes_to_dossie_gerado(tmp_path):
    from src.utils.database import Database

    db_file = str(tmp_path / "test_migration.db")
    db1 = Database(db_path=db_file)
    user = db1.register_user_with_voucher(
        email="mig@empresa.com.br",
        password="Senha123!",
        name="Empresa Migração",
        voucher_code=db1.create_voucher(code="MIGTST", recipient_name="Mig")["code"],
    )
    uid = user["id"]
    # Simula registro legado com dossie gerado mas ainda na coluna ANALISANDO
    db1.save_opportunity(
        uid,
        {
            "pncp_id": "11111111000111-1-000001/2026",
            "orgao": "Prefeitura Legado",
            "objeto": "Serviço Teste",
            "dossier": {"identificacao": {"orgao": "Prefeitura Legado"}},
            "pipeline_stage": "ANALISANDO",
        },
    )
    assert db1.get_saved_opportunity_by_id(uid, "11111111000111-1-000001/2026")["pipeline_stage"] == "ANALISANDO"

    # Ao reinicializar o Database (_init_db), a migração promove para DOSSIE_GERADO
    db2 = Database(db_path=db_file)
    migrated = db2.get_saved_opportunity_by_id(uid, "11111111000111-1-000001/2026")
    assert migrated["pipeline_stage"] == "DOSSIE_GERADO"


def test_ask_edital_in_memory_reads_multiple_attachments(monkeypatch):
    monkeypatch.delenv("DEEPSEEK_API_KEY", raising=False)

    async def _mock_extract(url, max_pages=25, timeout=22.0):
        if "edital" in url:
            return {"ok": True, "source_url": url, "pages": [{"page": 1, "text": "Edital de licitacao padrao"}]}
        if "tr" in url:
            return {"ok": True, "source_url": url, "pages": [{"page": 4, "text": "Prazo de entrega de 15 dias uteis."}]}
        return {"ok": False, "source_url": url, "pages": []}

    monkeypatch.setattr(cbs, "_extract_pdf_text_in_memory", _mock_extract)

    res = asyncio.run(
        cbs.ask_edital_in_memory(
            opportunity={
                "orgao": "Câmara Teste",
                "edital_number": "01/2026",
                "objeto": "Marketing Digital",
                "edital_links": [
                    {"titulo": "Edital.pdf", "tipo": "Edital", "url": "https://pncp.gov.br/edital.pdf"},
                    {"titulo": "TR_Anexo.pdf", "tipo": "Termo de Referencia", "url": "https://pncp.gov.br/tr.pdf"},
                ],
                "dossier": {"hermes": {"resumo_executivo": "Campanha digital 12 meses"}},
            },
            question="Qual o prazo de entrega?",
        )
    )
    assert len(res["files_read"]) == 2
    assert "TR_Anexo.pdf" in res["files_read"]
    assert "15 dias uteis" in res["answer"]



def test_user_company_logo_and_default_profile_sync(tmp_path):
    from src.utils.database import Database

    db = Database(db_path=str(tmp_path / "test_companies_logo.db"))
    user = db.register_user_with_voucher(
        email="baseforte@empresa.com.br",
        password="Senha123!",
        name="Base Forte Engenharia",
        voucher_code=db.create_voucher(code="BF1234", recipient_name="Base Forte")["code"],
    )
    uid = user["id"]
    logo_sample = "data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mP8z8BQDwAEhQGAhKmMIQAAAABJRU5ErkJggg=="

    c1 = db.upsert_user_company(
        uid,
        {
            "cnpj": "12345678000190",
            "razao_social": "BASE FORTE CONSTRUTORA LTDA",
            "nome_fantasia": "BASE FORTE",
            "uf": "SP",
            "city": "Monções",
            "niche": "Construção e Manutenção",
            "logo_data": logo_sample,
            "is_default": True,
        },
    )
    assert c1["nome_fantasia"] == "BASE FORTE"
    assert c1["logo_data"] == logo_sample
    assert db.get_user_profile_settings(uid)["company_name"] == "BASE FORTE"

    c2 = db.upsert_user_company(
        uid,
        {
            "cnpj": "98765432000100",
            "razao_social": "SEGUNDA EMPRESA DIGITAL LTDA",
            "nome_fantasia": "DIGITAL PRO",
            "uf": "MG",
            "niche": "Marketing Digital",
            "is_default": False,
        },
    )
    db.set_default_user_company(uid, c2["id"])
    assert db.get_user_profile_settings(uid)["company_name"] == "DIGITAL PRO"
    listed = db.get_user_companies(uid)
    assert any(x["id"] == c1["id"] and x["logo_data"] == logo_sample for x in listed)



def test_marketing_digital_rejects_event_tents_and_voip_telecom():
    score_fn, _ = cbs._build_relevance_matcher(
        "marketing digital",
        ["comunicacao", "eventos", "divulgacao", "redes sociais", "publicidade institucional"],
    )
    porto_ferreira_obj = (
        "Serviço de Organização, realização e fornecimento de estrutura para o Evento (Dia do Saci), "
        "fornecimento de 04 tendas 8x8; 04 banheiros químicos; 40 metros de gradil de contenção."
    )
    fieb_voip_obj = (
        "Contratação de serviço continuado de solução de comunicação unificada Omnichannel em nuvem "
        "(UCaaS/CCaaS), telefonia corporativa em nuvem e portabilidade numérica."
    )
    pirajui_obj = (
        "PRESTAÇÃO DE SERVIÇOS DE COMUNICAÇÃO E PUBLICIDADE INSTITUCIONAL com gestão de redes sociais."
    )

    assert score_fn(porto_ferreira_obj) == 0
    assert score_fn(fieb_voip_obj) == 0
    assert score_fn(pirajui_obj) >= 6

    audit_porto = cbs.run_laya_niche_audit(
        opportunity={"pncp_id": "PF-1", "uf": "SP", "objeto": porto_ferreira_obj, "estimated_value": 30475.0},
        user_profile={"target_ufs": "SP"},
        search_keyword="marketing digital",
        related_terms=["comunicacao", "eventos", "divulgacao", "redes sociais"],
    )
    audit_fieb = cbs.run_laya_niche_audit(
        opportunity={"pncp_id": "FIEB-1", "uf": "SP", "objeto": fieb_voip_obj, "estimated_value": 3655188.0},
        user_profile={"target_ufs": "SP"},
        search_keyword="marketing digital",
        related_terms=["comunicacao", "eventos", "divulgacao", "redes sociais"],
    )
    assert audit_porto["status"] == "FORA_DO_NICHO"
    assert audit_fieb["status"] == "FORA_DO_NICHO"



def test_search_deduplicates_duplicate_pncp_publications(monkeypatch):
    async def _mock_portal(client, keyword, uf, modality, page, page_size, open_only=False):
        return {
            "items": [
                {
                    "numero_controle_pncp": "88888888000188-1-000021/2026",
                    "orgao_cnpj": "88888888000188",
                    "ano": 2026,
                    "numero_sequencial": 21,
                    "numero": "21",
                    "orgao_nome": "VIAMAO CAMARA MUNICIPAL",
                    "uf": "RS",
                    "municipio_nome": "Viamão",
                    "description": "Contratação de empresa especializada para o fornecimento de licença de software aplicativo Canva Pro para redes sociais.",
                    "modalidade_licitacao_nome": "Dispensa",
                    "valor_global": 441.61,
                    "data_publicacao_pncp": _past_iso(2),
                    "data_fim_vigencia": _future_iso(4),
                },
                {
                    "numero_controle_pncp": "88888888000188-1-000363/2026",
                    "orgao_cnpj": "88888888000188",
                    "ano": 2026,
                    "numero_sequencial": 363,
                    "numero": "363",
                    "orgao_nome": "VIAMAO CAMARA MUNICIPAL",
                    "uf": "RS",
                    "municipio_nome": "Viamão",
                    "description": "Contratação de empresa especializada para o fornecimento de licença de software aplicativo Canva Pro para redes sociais.",
                    "modalidade_licitacao_nome": "Dispensa",
                    "valor_global": 441.61,
                    "data_publicacao_pncp": _past_iso(2),
                    "data_fim_vigencia": _future_iso(4),
                },
            ],
            "total": 2,
        }

    async def _empty_att(*args, **kwargs):
        return []

    async def _empty_multi(*args, **kwargs):
        return []

    import httpx
    from src.services import multi_portal_radar as mpr

    async def _empty_get(self, url, *args, **kwargs):
        return httpx.Response(200, json={"result": []})

    monkeypatch.setattr(cbs, "_query_pncp_search_portal", _mock_portal)
    monkeypatch.setattr(cbs, "fetch_pncp_attachments", _empty_att)
    monkeypatch.setattr(mpr, "fetch_multi_portal_opportunities", _empty_multi)
    monkeypatch.setattr(httpx.AsyncClient, "get", _empty_get)
    monkeypatch.delenv("DEEPSEEK_API_KEY", raising=False)

    res = asyncio.run(
        cbs.search_pncp_cloud(
            keyword="marketing digital",
            related_terms=["redes sociais"],
            uf="BRASIL",
            date_from=datetime.now().strftime("%Y-%m-%d"),
            date_to=(datetime.now() + timedelta(days=20)).strftime("%Y-%m-%d"),
            modalities=["8"],
            limit=5,
            open_only=True,
        )
    )
    assert len(res["items"]) == 1



def test_extract_pdf_in_memory_unpacks_zip_archive(monkeypatch):
    import io
    import zipfile
    import httpx
    from pypdf import PdfWriter

    # Cria PDF mínimo válido com uma página
    writer = PdfWriter()
    writer.add_blank_page(width=595, height=842)
    pdf_buf = io.BytesIO()
    writer.write(pdf_buf)

    zip_buf = io.BytesIO()
    with zipfile.ZipFile(zip_buf, "w") as zf:
        zf.writestr("Edital_03_2026.pdf", pdf_buf.getvalue())
    zip_bytes = zip_buf.getvalue()

    class _FakeResp:
        status_code = 200
        headers = {"content-type": "application/zip"}
        content = zip_bytes

    class _FakeClient:
        def __init__(self, *a, **kw):
            pass

        async def __aenter__(self):
            return self

        async def __aexit__(self, *a):
            return False

        async def get(self, url, **kw):
            return _FakeResp()

    monkeypatch.setattr(httpx, "AsyncClient", _FakeClient)
    monkeypatch.setattr(
        cbs,
        "_extract_pages_from_pdf_bytes",
        lambda raw, rem: ([{"page": 1, "text": "Edital 03/2026 - Valor Total Estimado: R$ 89.500,00"}], 1),
    )

    res = asyncio.run(cbs._extract_pdf_text_in_memory("https://pncp.gov.br/arquivos/1.zip", max_pages=5))
    assert res["ok"] is True
    assert "89.500,00" in res["full_text"]
    assert len(res["inner_files"]) == 1
    assert "Edital_03_2026.pdf" in res["inner_files"][0]


def test_cover_sigiloso_negation_not_false_positive():
    neg_text = (
        "PREGÃO ELETRÔNICO Nº 10/2026\n"
        "2.5. O orçamento estimado não terá caráter sigiloso neste certame.\n"
        "O valor final mínimo parametrizado pelo licitante possuirá caráter sigiloso até o encerramento dos lances.\n"
    )
    parsed_neg = cbs._extract_cover_price_and_date(neg_text)
    assert parsed_neg["orcamento_sigiloso"] is False

    pos_text = (
        "TERMO DE REFERÊNCIA\n"
        "VALOR\nVALOR TOTAL\nsigiloso\n"
        "2.5. O orçamento estimado da contratação terá caráter sigiloso, nos termos do art. 24 da Lei 14.133/2021.\n"
    )
    parsed_pos = cbs._extract_cover_price_and_date(pos_text)
    assert parsed_pos["orcamento_sigiloso"] is True


def test_balanced_dossier_context_includes_tr_after_long_edital():
    all_pages = [
        {"file": "Edital_50_pags.pdf", "page": i, "text": f"Cláusula padrão do edital página {i} " * 40}
        for i in range(1, 36)
    ] + [
        {"file": "Termo_de_Referencia.pdf", "page": 1, "text": "VALOR TOTAL: sigiloso. Escopo de Mídias Sociais por 12 meses."},
        {"file": "Termo_de_Referencia.pdf", "page": 2, "text": "2.5. O orçamento estimado terá caráter sigiloso (art. 24). Exigência presencial na Câmara."},
    ]
    ctx = cbs._build_balanced_dossier_context(all_pages, max_chars=12000)
    assert "Edital_50_pags.pdf" in ctx
    assert "Termo_de_Referencia.pdf" in ctx
    assert "art. 24" in ctx


def test_extract_market_query_from_objeto():
    from src.engine.market_intelligence_service import _extract_market_query_from_objeto

    objeto = (
        "[LICITANET] - PRESTAÇÃO DE SERVIÇOS DE ASSESSORIA E CONSULTORIA EM MARKETING PARA GERENCIAMENTO, "
        "MONITORAMENTO E ENGAJAMENTO DAS MÍDIAS SOCIAIS INSTITUCIONAIS DA CÂMARA MUNICIPAL DE SANTANA DO ACARAÚ, "
        "VIDEOGRAFIA E FOTOGRAFIA DE INTERESSE DO LEGISLATIVO MUNICIPAL, CONFORME TERMO DE REFERÊNCIA."
    )
    q = _extract_market_query_from_objeto(objeto)
    assert "licitanet" not in q
    assert "prestacao" not in q
    assert "marketing" in q
    assert len(q.split()) <= 4


def test_dossier_skips_laura_audit_without_linked_company(monkeypatch):
    async def _mock_hermes(*args, **kwargs):
        return {
            "resumo_executivo": "Resumo oficial de teste",
            "requisitos_habilitacao": ["Item 1"],
            "escopo_servicos": ["Serviço 1"],
            "lista_materiais": [],
            "estrategia_lances": "Estratégia teste",
            "cenarios_lance": {},
            "motor": "Dr. Li Factual",
        }

    monkeypatch.setattr(cbs, "_run_hermes_analysis", _mock_hermes)

    opp = {
        "pncp_id": "99999999000199-1-000001/2026",
        "orgao": "Prefeitura Teste",
        "uf": "SP",
        "city": "Campinas",
        "objeto": "Prestação de serviços de marketing digital",
        "estimated_value": 50000.0,
        "edital_links": [],
    }
    dossier = asyncio.run(
        cbs.generate_cloud_dossier(
            opp,
            {"has_company": False, "company_name": "", "niche": ""},
            user_documents=[],
        )
    )
    assert dossier["empresa_usuaria"]["linked"] is False
    assert dossier["empresa_usuaria"]["company_name"] == ""
    assert dossier["laya"]["active"] is False
    assert dossier["laya"]["status"] == ""
    assert dossier["laya"]["score"] == 0
    assert dossier["laya"]["document_checklist"]["items"] == []


def test_open_only_without_date_to_keeps_future_closing_bids(monkeypatch):
    """Regressão do bug de produção: open_only=True sem date_to não pode derrubar licitações futuras."""
    async def _mock_portal(client, keyword, uf, modality, page, page_size, open_only=False):
        return {
            "total": 2,
            "items": [
                {
                    "numero_controle_pncp": "PUB-FUT-1",
                    "orgao_cnpj": "11111111000111",
                    "ano": 2026,
                    "numero_sequencial": 10,
                    "orgao_nome": "Prefeitura Exemplo",
                    "uf": "SP",
                    "municipio_nome": "Campinas",
                    "description": "Contratação de serviços de publicidade institucional",
                    "modalidade_licitacao_nome": "Pregão - Eletrônico",
                    "data_publicacao_pncp": _past_iso(2),
                    "data_fim_vigencia": _future_iso(15),
                },
                {
                    "numero_controle_pncp": "PUB-PAST-2",
                    "orgao_cnpj": "22222222000122",
                    "ano": 2026,
                    "numero_sequencial": 11,
                    "orgao_nome": "Prefeitura Encerrada",
                    "uf": "SP",
                    "municipio_nome": "Campinas",
                    "description": "Contratação de agência de publicidade e propaganda",
                    "modalidade_licitacao_nome": "Pregão - Eletrônico",
                    "data_publicacao_pncp": _past_iso(20),
                    "data_fim_vigencia": _past_iso(2),
                },
            ],
        }

    async def _empty_att(*args, **kwargs):
        return []

    async def _empty_multi(*args, **kwargs):
        return []

    monkeypatch.setattr(cbs, "_query_pncp_search_portal", _mock_portal)
    monkeypatch.setattr(cbs, "fetch_pncp_attachments", _empty_att)
    monkeypatch.setattr(cbs, "_semantic_filter_candidates", lambda c, s, items, max_check=12, **kw: asyncio.sleep(0, result=items))
    import src.services.multi_portal_radar as mpr
    monkeypatch.setattr(mpr, "fetch_multi_portal_opportunities", _empty_multi)

    res = asyncio.run(
        cbs.search_pncp_cloud(
            keyword="agencia de publicidade e propaganda",
            uf="BRASIL",
            open_only=True,
            limit=10,
        )
    )
    ids = [it["pncp_id"] for it in res["items"]]
    assert "PUB-FUT-1" in ids
    assert "PUB-PAST-2" not in ids
    for rec in res["sources_receipt"]:
        assert rec["found"] >= rec["returned"]
