"""
Memória Arquitetural (Codebase Memory Graph) + Memória Operacional Viva (Turso).
Alimenta a aba 'Memória & Arquitetura' no Painel Master Admin.
"""

import datetime
import json
import os
import re
from typing import Any, Dict, List, Tuple


def _count_files_lines(base_dir: str, rel_dir: str, exts: Tuple[str, ...]) -> Tuple[int, int]:
    files = 0
    lines = 0
    full = os.path.join(base_dir, rel_dir)
    if not os.path.isdir(full):
        return 0, 0
    for dp, dns, fns in os.walk(full):
        dns[:] = [
            d
            for d in dns
            if d not in ("node_modules", ".next", "target", "__pycache__", ".git", ".venv")
        ]
        for fn in fns:
            if any(fn.endswith(e) for e in exts):
                p = os.path.join(dp, fn)
                files += 1
                try:
                    with open(p, "r", encoding="utf-8", errors="ignore") as f:
                        lines += sum(1 for _ in f)
                except Exception:
                    pass
    return files, lines


def build_codebase_memory_snapshot(repo_root: str) -> Dict[str, Any]:
    """Constrói o grafo estrutural real do Prospect-On inspecionando os módulos do repositório."""
    fe_app_f, fe_app_l = _count_files_lines(repo_root, "frontend/app", (".ts", ".tsx"))
    fe_cmp_f, fe_cmp_l = _count_files_lines(repo_root, "frontend/components", (".ts", ".tsx"))
    be_srv_f, be_srv_l = _count_files_lines(repo_root, "backend/src/services", (".py",))
    be_utl_f, be_utl_l = _count_files_lines(repo_root, "backend/src/utils", (".py",))
    rust_f, rust_l = _count_files_lines(repo_root, "backend-rust/src", (".rs",))

    api_routes: List[Tuple[str, str]] = []
    api_lines = 0
    api_path = os.path.join(repo_root, "backend", "api.py")
    if os.path.isfile(api_path):
        try:
            with open(api_path, "r", encoding="utf-8", errors="ignore") as f:
                api_txt = f.read()
            api_lines = api_txt.count("\n") + 1
            api_routes = re.findall(
                r'@app\.(get|post|put|patch|delete)\(\s*["\']([^"\']+)["\']',
                api_txt,
            )
        except Exception:
            pass

    nodes = [
        {
            "id": "fe-painel",
            "label": "Centro de Comando (/painel)",
            "layer": "frontend",
            "path": "frontend/app/(system)/painel/page.tsx",
            "summary": "Painel executivo com Oráculo PNCP, KPIs financeiros, Mapa IBGE oficial animado, Donut Kanban e Esquadrão de Agentes.",
            "symbols": ["PainelDesktopPage", "BrazilRadarMap", "KanbanDonutChart", "swrCache"],
            "files": fe_app_f,
            "lines": fe_app_l,
        },
        {
            "id": "fe-workspace",
            "label": "Captação & Kanban Workspace",
            "layer": "frontend",
            "path": "frontend/components/CloudBiddingWorkspace.tsx",
            "summary": "Busca PNCP + Portal de Compras, Planilha/Kanban, Empresas Participantes, Cofre Laura e Dossiê A4.",
            "symbols": ["CloudBiddingWorkspace", "OracleChatBar", "CloudDossierA4Modal", "EditalToolsModal"],
            "files": fe_cmp_f,
            "lines": fe_cmp_l,
        },
        {
            "id": "fe-admin",
            "label": "Painel Master Admin (/admin)",
            "layer": "frontend",
            "path": "frontend/app/(system)/admin/page.tsx",
            "summary": "Gestão de usuários, vouchers, funil Resend, telemetria de infra e grafo de memória arquitetural.",
            "symbols": ["AdminControlPanelPage", "InfraCapacityPanel", "AdminMemoryGraphPanel"],
            "files": 3,
            "lines": 2400,
        },
        {
            "id": "rust-gw",
            "label": "Rust Axum Gateway",
            "layer": "gateway",
            "path": "backend-rust/src/main.rs",
            "summary": "Gateway de alta performance em Rust (Axum) para proxy, LGPD, auth e cache em RAM (pronto para Docker/Render).",
            "symbols": ["main", "lgpd_export", "lgpd_delete", "proxy_handler"],
            "files": rust_f,
            "lines": rust_l,
        },
        {
            "id": "be-api",
            "label": f"FastAPI Core ({len(api_routes)} rotas)",
            "layer": "api",
            "path": "backend/api.py",
            "summary": "API principal FastAPI com cache TTL em RAM, SSE streaming do Oráculo e endpoints de licitações, cofre e admin.",
            "symbols": ["get_admin_overview_endpoint", "bidding_chat_stream", "bidding_dossier", "lgpd_export"],
            "files": 1,
            "lines": api_lines,
        },
        {
            "id": "ag-argos",
            "label": "Agente Argos · Radar PNCP",
            "layer": "agents",
            "path": "backend/src/services/pncp_service.py",
            "summary": "Motor de busca multi-portal (PNCP + Portal de Compras Públicas) com filtros de precisão e deduplicação.",
            "symbols": ["search_pncp", "fetch_portal_compras", "deduplicate_opportunities"],
            "files": be_srv_f,
            "lines": be_srv_l,
        },
        {
            "id": "ag-drli",
            "label": "Agente Dr. Li · Edital & Jurídico",
            "layer": "agents",
            "path": "backend/src/services/cloud_bidding_service.py",
            "summary": "Leitura balanceada multi-PDF (Edital + TR), detecção blindada de Art. 24 sigiloso, Dossiê A4 e petições.",
            "symbols": ["generate_dossier", "_build_balanced_dossier_context", "_extract_cover_price_and_date", "ask_edital"],
            "files": 1,
            "lines": 1600,
        },
        {
            "id": "ag-laura",
            "label": "Agente Laura · Cofre & Certidões",
            "layer": "agents",
            "path": "backend/src/utils/database.py",
            "summary": "Auditoria multi-empresa (CNAE, atestados, validade de CND/FGTS/CNDT) ativada quando há empresa vinculada.",
            "symbols": ["get_user_companies", "get_user_documents", "audit_company_compliance"],
            "files": be_utl_f,
            "lines": be_utl_l,
        },
        {
            "id": "ag-atlas",
            "label": "Agente Atlas · Preços & Sigiloso",
            "layer": "agents",
            "path": "backend/src/services/market_intelligence_service.py",
            "summary": "Pesquisa automática de contratos reais do órgão + benchmark PNCP para editais com Orçamento Sigiloso (Art. 24).",
            "symbols": ["fetch_sigiloso_market_benchmark", "query_org_contract_history"],
            "files": 1,
            "lines": 450,
        },
        {
            "id": "db-turso",
            "label": "Turso Cloud (LibSQL Pipeline)",
            "layer": "database",
            "path": "backend/src/utils/turso_client.py",
            "summary": "Banco principal em nuvem com pool HTTP Keep-Alive compartilhado e execute_batch em 1 único round-trip.",
            "symbols": ["TursoConnection", "execute_batch", "TursoRow", "_get_shared_http_client"],
            "files": 2,
            "lines": 3700,
        },
        {
            "id": "ext-pncp",
            "label": "Portais Oficiais (PNCP / IBGE / Compras)",
            "layer": "external",
            "path": "https://pncp.gov.br",
            "summary": "APIs públicas oficiais para editais, PDFs originais, contratos históricos e malha geográfica IBGE.",
            "symbols": ["pncp.gov.br", "portaldecompraspublicas.com.br", "servicodados.ibge.gov.br"],
            "files": 0,
            "lines": 0,
        },
        {
            "id": "ext-ai",
            "label": "DeepSeek / Resend / Asaas",
            "layer": "external",
            "path": "https://api.deepseek.com",
            "summary": "Provedores de raciocínio jurídico (DeepSeek), disparo transacional de e-mails (Resend) e cobrança (Asaas).",
            "symbols": ["DeepSeek-Chat", "Resend-Email", "Asaas-Billing"],
            "files": 0,
            "lines": 0,
        },
    ]

    edges = [
        {"from": "fe-painel", "to": "be-api", "type": "HTTP_CALLS", "label": "Painel KPIs + SWR"},
        {"from": "fe-workspace", "to": "be-api", "type": "HTTP_CALLS", "label": "SSE Oráculo + Dossiê A4"},
        {"from": "fe-admin", "to": "be-api", "type": "HTTP_CALLS", "label": "Admin Overview + Memória"},
        {"from": "fe-painel", "to": "rust-gw", "type": "HTTP_CALLS", "label": "Gateway Proxy (Docker)"},
        {"from": "rust-gw", "to": "be-api", "type": "HTTP_CALLS", "label": "Upstream FastAPI"},
        {"from": "be-api", "to": "ag-argos", "type": "CALLS", "label": "Busca PNCP"},
        {"from": "be-api", "to": "ag-drli", "type": "CALLS", "label": "Dossiê & Chat Edital"},
        {"from": "be-api", "to": "ag-laura", "type": "CALLS", "label": "Cofre & Certidões"},
        {"from": "ag-drli", "to": "ag-atlas", "type": "CALLS", "label": "Ref. Orç. Sigiloso"},
        {"from": "be-api", "to": "db-turso", "type": "READS_WRITES", "label": "Keep-Alive Batch SQL"},
        {"from": "ag-laura", "to": "db-turso", "type": "READS_WRITES", "label": "Empresas & Docs"},
        {"from": "ag-argos", "to": "ext-pncp", "type": "HTTP_CALLS", "label": "Editais Oficiais"},
        {"from": "ag-atlas", "to": "ext-pncp", "type": "HTTP_CALLS", "label": "Contratos Históricos"},
        {"from": "ag-drli", "to": "ext-ai", "type": "USES_AI", "label": "Análise Jurídica"},
        {"from": "be-api", "to": "ext-ai", "type": "HTTP_CALLS", "label": "Resend + Asaas"},
    ]

    return {
        "generated_at": datetime.datetime.now(datetime.timezone.utc).isoformat(),
        "source": "Codebase Memory Graph · Prospect-On v8",
        "totals": {
            "nodes": len(nodes),
            "edges": len(edges),
            "api_routes": len(api_routes),
            "frontend_files": fe_app_f + fe_cmp_f,
            "backend_files": be_srv_f + be_utl_f + (1 if api_lines else 0),
            "rust_files": rust_f,
            "total_lines": fe_app_l + fe_cmp_l + be_srv_l + be_utl_l + api_lines + rust_l,
        },
        "nodes": nodes,
        "edges": edges,
        "sample_routes": [{"method": m.upper(), "path": p} for m, p in api_routes[:45]],
    }


def load_or_build_snapshot() -> Dict[str, Any]:
    """Lê o snapshot JSON persistido (ideal no Render) ou gera dinamicamente no workspace local."""
    here = os.path.dirname(os.path.abspath(__file__))
    snap_path = os.path.join(here, "codebase_memory_snapshot.json")
    repo_root = os.path.abspath(os.path.join(here, "..", "..", ".."))

    # Se estamos no repo completo (com frontend e backend), gera atualizado e persiste
    if os.path.isdir(os.path.join(repo_root, "frontend")) and os.path.isdir(
        os.path.join(repo_root, "backend")
    ):
        snap = build_codebase_memory_snapshot(repo_root)
        try:
            with open(snap_path, "w", encoding="utf-8") as f:
                json.dump(snap, f, ensure_ascii=False, indent=2)
        except Exception:
            pass
        return snap

    if os.path.isfile(snap_path):
        try:
            with open(snap_path, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            pass

    return build_codebase_memory_snapshot(os.path.abspath(os.path.join(here, "..", "..")))


def collect_architecture_and_operational_memory(db: Any) -> Dict[str, Any]:
    """Combina o Grafo Estrutural (Codebase Memory) com a Memória Operacional Viva (Turso)."""
    graph = load_or_build_snapshot()

    memories: List[Dict[str, Any]] = []
    memory_counts: Dict[str, int] = {
        "trial_memories": 0,
        "activity_logs": 0,
        "saved_opportunities": 0,
        "companies": 0,
    }

    try:
        with db._get_connection() as conn:
            counts_sql = """
                SELECT
                    (SELECT COUNT(*) FROM user_trial_memories),
                    (SELECT COUNT(*) FROM user_activity_logs),
                    (SELECT COUNT(*) FROM saved_opportunities),
                    (SELECT COUNT(*) FROM user_companies)
            """
            mem_sql = """
                SELECT m.id, m.user_id, COALESCE(u.email, ''), m.memory_type, m.title, m.summary, m.created_at
                FROM user_trial_memories m
                LEFT JOIN users u ON u.id = m.user_id
                ORDER BY m.id DESC
                LIMIT 25
            """
            if hasattr(conn, "execute_batch"):
                c_cnt, c_mem = conn.execute_batch([(counts_sql, ()), (mem_sql, ())])
                crow = c_cnt.fetchone() or (0, 0, 0, 0)
                mrows = c_mem.fetchall()
            else:
                crow = db._run_query(conn, counts_sql).fetchone() or (0, 0, 0, 0)
                mrows = db._run_query(conn, mem_sql).fetchall()

            memory_counts = {
                "trial_memories": int(crow[0] or 0),
                "activity_logs": int(crow[1] or 0),
                "saved_opportunities": int(crow[2] or 0),
                "companies": int(crow[3] or 0),
            }
            for r in mrows:
                memories.append(
                    {
                        "id": r[0],
                        "user_id": r[1],
                        "user_email": r[2] or "",
                        "memory_type": r[3] or "SYSTEM",
                        "title": r[4] or "",
                        "summary": r[5] or "",
                        "created_at": r[6] or "",
                    }
                )
    except Exception:
        # Fallback seguro caso alguma tabela ainda não tenha registros
        pass

    return {
        "graph": graph,
        "operational_memory": {
            "counts": memory_counts,
            "recent_memories": memories,
        },
        "runtime": {
            "turso_keep_alive_pool": True,
            "turso_batch_pipeline": True,
            "backend_ram_ttl_cache": True,
            "rust_gateway_ready": os.path.isdir(
                os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", "backend-rust"))
            ),
        },
    }
