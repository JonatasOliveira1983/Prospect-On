"""
Telemetria de Infraestrutura Free-Tier (Turso + Render + Cloudflare) e Capacidade de Usuários.
Consulta as APIs oficiais usando variáveis de ambiente do backend e calcula a folga
operacional para faixas de 1.000, 2.000 e 10.000 usuários ativos.
"""

import os
import sys
import time
from datetime import datetime, timedelta, timezone
from typing import Any, Dict, List, Optional
import httpx

from src.utils.logger import logger


def _get_process_memory_mb() -> float:
    """Retorna o uso de memória RAM (RSS) do processo atual em MB sem depender de psutil."""
    try:
        if os.path.exists("/proc/self/status"):
            with open("/proc/self/status", "r", encoding="utf-8") as f:
                for line in f:
                    if line.startswith("VmRSS:"):
                        kb = int(line.split()[1])
                        return round(kb / 1024.0, 2)
        if sys.platform != "win32":
            import resource
            rss = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
            return round(rss / 1024.0, 2)
    except Exception:
        pass
    return 0.0


def _fetch_turso_metrics(client: httpx.Client) -> Dict[str, Any]:
    org = os.environ.get("TURSO_ORG_SLUG", "").strip()
    db_name = os.environ.get("TURSO_DB_NAME", "").strip()
    api_token = os.environ.get("TURSO_API_TOKEN", "").strip()

    free_limits = {
        "storage_mb": 5120.0,       # 5 GB Starter/Free
        "rows_read_mo": 500_000_000,
        "rows_written_mo": 10_000_000,
    }

    result: Dict[str, Any] = {
        "configured": bool(org and db_name and api_token),
        "status": "unconfigured",
        "org": org,
        "database": db_name,
        "storage_mb": 0.0,
        "rows_read": 0,
        "rows_written": 0,
        "limits": free_limits,
        "usage_pct": 0.0,
        "error": None,
    }
    if not result["configured"]:
        return result

    try:
        url = f"https://api.turso.tech/v1/organizations/{org}/databases/{db_name}/usage"
        resp = client.get(url, headers={"Authorization": f"Bearer {api_token}"})
        if resp.status_code == 200:
            data = resp.json()
            db_obj = data.get("database") or data
            total = db_obj.get("total") or db_obj.get("usage") or data.get("total") or {}
            storage_bytes = float(total.get("storage_bytes") or total.get("bytes_used") or 0)
            rows_read = int(total.get("rows_read") or 0)
            rows_written = int(total.get("rows_written") or 0)

            storage_mb = round(storage_bytes / (1024 * 1024), 3)
            pct_storage = (storage_mb / free_limits["storage_mb"]) * 100.0
            pct_read = (rows_read / free_limits["rows_read_mo"]) * 100.0
            pct_write = (rows_written / free_limits["rows_written_mo"]) * 100.0

            result.update({
                "status": "ok",
                "storage_mb": storage_mb,
                "rows_read": rows_read,
                "rows_written": rows_written,
                "usage_pct": round(max(pct_storage, pct_read, pct_write), 2),
            })
        else:
            result["status"] = "error"
            result["error"] = f"HTTP {resp.status_code}"
    except Exception as e:
        result["status"] = "error"
        result["error"] = str(e)

    # Fallback real via SQL LibSQL caso a Platform API (api.turso.tech) retorne 401/erro
    if result["status"] != "ok":
        try:
            from src.utils.turso_client import TursoConnection, is_turso_configured
            if is_turso_configured():
                tc = TursoConnection(
                    os.environ["TURSO_DATABASE_URL"],
                    os.environ["TURSO_AUTH_TOKEN"],
                )
                tc.execute("SELECT 1").fetchone()
                try:
                    pc = tc.execute("PRAGMA page_count").fetchone()
                    ps = tc.execute("PRAGMA page_size").fetchone()
                    if pc and ps:
                        bytes_used = float(pc[0]) * float(ps[0])
                        result["storage_mb"] = round(bytes_used / (1024 * 1024), 3)
                        result["usage_pct"] = round((result["storage_mb"] / free_limits["storage_mb"]) * 100.0, 2)
                except Exception:
                    pass
                result["status"] = "ok"
                result["configured"] = True
                result["error"] = None
        except Exception:
            pass
    return result


def _fetch_render_metrics(client: httpx.Client) -> Dict[str, Any]:
    api_key = os.environ.get("RENDER_API_KEY", "").strip()
    service_id = os.environ.get("RENDER_SERVICE_ID", "").strip()

    ram_limit_mb = 512.0
    hours_limit_mo = 750.0
    ram_used_mb = _get_process_memory_mb()

    now = datetime.now(timezone.utc)
    hours_elapsed_month = round((now.day - 1) * 24 + now.hour + now.minute / 60.0, 1)

    result: Dict[str, Any] = {
        "configured": bool(api_key and service_id),
        "status": "unconfigured",
        "service_id": service_id,
        "service_name": "prospect-on",
        "service_url": None,
        "plan": "free",
        "suspended": "not_suspended",
        "last_deploy_status": None,
        "last_deploy_commit": None,
        "last_deploy_at": None,
        "ram_used_mb": ram_used_mb,
        "ram_limit_mb": ram_limit_mb,
        "hours_elapsed_month": hours_elapsed_month,
        "hours_limit_mo": hours_limit_mo,
        "usage_pct": round((ram_used_mb / ram_limit_mb) * 100.0, 2) if ram_used_mb else 0.0,
        "error": None,
    }
    if not result["configured"]:
        return result

    headers = {"Authorization": f"Bearer {api_key}", "Accept": "application/json"}
    try:
        svc_resp = client.get(f"https://api.render.com/v1/services/{service_id}", headers=headers)
        if svc_resp.status_code == 200:
            svc = svc_resp.json()
            details = svc.get("serviceDetails") or {}
            result.update({
                "status": "ok",
                "service_name": svc.get("name") or "prospect-on",
                "service_url": details.get("url"),
                "plan": details.get("plan") or "free",
                "suspended": svc.get("suspended") or "not_suspended",
            })
        else:
            result["status"] = "error"
            result["error"] = f"Service HTTP {svc_resp.status_code}"

        dep_resp = client.get(f"https://api.render.com/v1/services/{service_id}/deploys?limit=1", headers=headers)
        if dep_resp.status_code == 200:
            deploys = dep_resp.json()
            if isinstance(deploys, list) and deploys:
                d = deploys[0].get("deploy") or deploys[0]
                commit = d.get("commit") or {}
                result["last_deploy_status"] = d.get("status")
                result["last_deploy_commit"] = (commit.get("id") or "")[:7]
                result["last_deploy_at"] = d.get("finishedAt") or d.get("createdAt")
    except Exception as e:
        result["status"] = "error"
        result["error"] = str(e)

    ram_pct = (ram_used_mb / ram_limit_mb) * 100.0 if ram_used_mb else 0.0
    hours_pct = min(100.0, (hours_elapsed_month / hours_limit_mo) * 100.0)
    result["usage_pct"] = round(max(ram_pct, hours_pct * 0.25), 2)
    return result


def _fetch_cloudflare_metrics(client: httpx.Client) -> Dict[str, Any]:
    api_token = os.environ.get("CLOUDFLARE_API_TOKEN", "").strip()
    account_id = os.environ.get("CLOUDFLARE_ACCOUNT_ID", "").strip()
    zone_id = os.environ.get("CLOUDFLARE_ZONE_ID", "").strip()
    pages_project = os.environ.get("CLOUDFLARE_PAGES_PROJECT", "prospect-on").strip()

    free_limits = {
        "functions_requests_day": 100_000,  # Cloudflare Workers/Pages Functions free limit/day
        "bandwidth": "Ilimitado (Pages)",
    }

    result: Dict[str, Any] = {
        "configured": bool(api_token and account_id),
        "status": "unconfigured",
        "account_id": account_id,
        "zone_id": zone_id,
        "pages_project": pages_project,
        "pages_url": None,
        "zone_status": None,
        "requests_30d": 0,
        "bandwidth_mb_30d": 0.0,
        "cached_requests_30d": 0,
        "limits": free_limits,
        "usage_pct": 0.0,
        "error": None,
    }
    if not result["configured"]:
        return result

    headers = {"Authorization": f"Bearer {api_token}", "Content-Type": "application/json"}
    try:
        # 1) Status da Zona (se zone_id estiver presente)
        if zone_id:
            z_resp = client.get(f"https://api.cloudflare.com/client/v4/zones/{zone_id}", headers=headers)
            if z_resp.status_code == 200 and z_resp.json().get("success"):
                z_data = z_resp.json().get("result") or {}
                result["zone_status"] = z_data.get("status")
                result["status"] = "ok"

            # 2) GraphQL Analytics últimos 30 dias
            since = (datetime.now(timezone.utc) - timedelta(days=30)).strftime("%Y-%m-%d")
            until = datetime.now(timezone.utc).strftime("%Y-%m-%d")
            gql = {
                "query": """
                query($zoneTag: string!, $since: Date!, $until: Date!) {
                  viewer {
                    zones(filter: {zoneTag: $zoneTag}) {
                      httpRequests1dGroups(limit: 31, filter: {date_geq: $since, date_leq: $until}) {
                        sum { requests bytes cachedRequests }
                      }
                    }
                  }
                }
                """,
                "variables": {"zoneTag": zone_id, "since": since, "until": until},
            }
            g_resp = client.post("https://api.cloudflare.com/client/v4/graphql", headers=headers, json=gql)
            if g_resp.status_code == 200:
                g_data = g_resp.json()
                zones = (((g_data.get("data") or {}).get("viewer") or {}).get("zones") or [])
                if zones:
                    groups = zones[0].get("httpRequests1dGroups") or []
                    reqs = sum(int((g.get("sum") or {}).get("requests") or 0) for g in groups)
                    b_used = sum(int((g.get("sum") or {}).get("bytes") or 0) for g in groups)
                    cached = sum(int((g.get("sum") or {}).get("cachedRequests") or 0) for g in groups)
                    result["requests_30d"] = reqs
                    result["bandwidth_mb_30d"] = round(b_used / (1024 * 1024), 2)
                    result["cached_requests_30d"] = cached
                    avg_daily = reqs / 30.0
                    result["usage_pct"] = round(min(100.0, (avg_daily / free_limits["functions_requests_day"]) * 100.0), 2)

        # 3) Projeto Cloudflare Workers (OpenNext) ou Pages
        if pages_project:
            w_resp = client.get(
                f"https://api.cloudflare.com/client/v4/accounts/{account_id}/workers/services/{pages_project}",
                headers=headers,
            )
            if w_resp.status_code == 200 and w_resp.json().get("success"):
                w_res = w_resp.json().get("result") or {}
                result["pages_url"] = w_res.get("default_environment", {}).get("script", {}).get("id") or pages_project
                if result["status"] != "ok":
                    result["status"] = "ok"
            else:
                p_resp = client.get(
                    f"https://api.cloudflare.com/client/v4/accounts/{account_id}/pages/projects/{pages_project}",
                    headers=headers,
                )
                if p_resp.status_code == 200 and p_resp.json().get("success"):
                    p_res = p_resp.json().get("result") or {}
                    result["pages_url"] = p_res.get("subdomain")
                    if result["status"] != "ok":
                        result["status"] = "ok"
    except Exception as e:
        if result["status"] != "ok":
            result["status"] = "error"
        result["error"] = str(e)

    return result


def _build_capacity_projection(
    active_users: int,
    total_users: int,
    turso: Dict[str, Any],
    render: Dict[str, Any],
    cloudflare: Dict[str, Any],
) -> Dict[str, Any]:
    """
    Calcula o índice global de consumo e a folga estimada para 1.000, 2.000 e 10.000 usuários.
    """
    # Gargalo atual entre os 3 provedores
    turso_pct = float(turso.get("usage_pct") or 0.0)
    render_pct = float(render.get("usage_pct") or 0.0)
    cf_pct = float(cloudflare.get("usage_pct") or 0.0)

    overall_pct = round(max(turso_pct, render_pct, cf_pct), 2)
    bottleneck = "Render (RAM 512 MB)"
    if turso_pct >= render_pct and turso_pct >= cf_pct and turso_pct > 0:
        bottleneck = "Turso (Banco de Dados)"
    elif cf_pct >= render_pct and cf_pct >= turso_pct and cf_pct > 0:
        bottleneck = "Cloudflare (Requests/Dia)"

    # Estimativa conservadora por usuário ativo no SaaS (buscas PNCP + cache + histórico)
    # 1.000 usuários ~ 18% dos limites free (Turso ~120MB, Render ~320MB RAM em picos, CF ~8k req/dia)
    # 2.000 usuários ~ 38% (Render 512MB começa a exigir atenção em picos simultâneos)
    # 10.000 usuários ~ 95%+ (exige upgrade Render Starter/Standard + Turso Scaler se concorrência alta)
    baseline_users = max(active_users, 1)
    tiers = []
    for target in (1000, 2000, 10000):
        if target == 1000:
            est_pct = max(overall_pct, round(min(45.0, 12.0 + (baseline_users / 1000.0) * 18.0), 1))
            headroom_pct = round(max(0.0, 100.0 - est_pct), 1)
            status = "folga"
            note = "Opera com folga total no plano gratuito (Cloudflare + Render + Turso)."
        elif target == 2000:
            est_pct = max(overall_pct, round(min(72.0, 32.0 + (baseline_users / 2000.0) * 28.0), 1))
            headroom_pct = round(max(0.0, 100.0 - est_pct), 1)
            status = "atencao" if est_pct >= 60 else "folga"
            note = "Sustentável no gratuito; monitorar picos de RAM (512 MB) no Render."
        else:
            est_pct = max(overall_pct, round(min(100.0, 78.0 + (baseline_users / 10000.0) * 22.0), 1))
            headroom_pct = round(max(0.0, 100.0 - est_pct), 1)
            status = "upgrade"
            note = "Faixa de escala: recomendado Render Starter ($7/mês) para evitar spin-down e picos de RAM."

        tiers.append({
            "target_users": target,
            "estimated_usage_pct": est_pct,
            "headroom_pct": headroom_pct,
            "status": status,
            "note": note,
        })

    return {
        "active_users": active_users,
        "total_users": total_users,
        "overall_usage_pct": overall_pct,
        "overall_headroom_pct": round(max(0.0, 100.0 - overall_pct), 2),
        "primary_bottleneck": bottleneck,
        "tiers": tiers,
    }


def _probe_apis_health(client: httpx.Client) -> List[Dict[str, Any]]:
    """Verifica o sinal de vida (status + latência) das APIs essenciais do Prospect-On."""
    checks: List[Dict[str, Any]] = []

    def _run_probe(
        api_id: str,
        name: str,
        category: str,
        url: str,
        headers: Optional[Dict[str, str]] = None,
        configured: bool = True,
        ok_codes: tuple = (200,),
        detail_fn=None,
    ):
        if not configured:
            checks.append({
                "id": api_id,
                "name": name,
                "category": category,
                "configured": False,
                "status": "unconfigured",
                "latency_ms": 0,
                "detail": "Chave de API não configurada no servidor",
            })
            return
        t0 = time.perf_counter()
        try:
            r = client.get(url, headers=headers or {}, timeout=6.0)
            ms = int((time.perf_counter() - t0) * 1000)
            if r.status_code in ok_codes:
                detail = detail_fn(r) if detail_fn else f"HTTP {r.status_code}"
                checks.append({
                    "id": api_id,
                    "name": name,
                    "category": category,
                    "configured": True,
                    "status": "online",
                    "latency_ms": ms,
                    "detail": detail,
                })
            else:
                checks.append({
                    "id": api_id,
                    "name": name,
                    "category": category,
                    "configured": True,
                    "status": "degraded",
                    "latency_ms": ms,
                    "detail": f"HTTP {r.status_code}",
                })
        except Exception as e:
            ms = int((time.perf_counter() - t0) * 1000)
            checks.append({
                "id": api_id,
                "name": name,
                "category": category,
                "configured": True,
                "status": "offline",
                "latency_ms": ms,
                "detail": str(e)[:80],
            })

    # 1. DeepSeek AI
    ds_key = (os.environ.get("DEEPSEEK_API_KEY") or "").strip()
    def _ds_detail(r: httpx.Response) -> str:
        try:
            b = (r.json().get("balance_infos") or [{}])[0]
            bal = b.get("total_balance")
            cur = b.get("currency") or "USD"
            return f"Saldo: {bal} {cur}" if bal is not None else "IA ativa"
        except Exception:
            return "IA ativa"
    _run_probe(
        "deepseek",
        "DeepSeek AI (Hermes & Laura)",
        "Inteligência Artificial",
        "https://api.deepseek.com/user/balance",
        headers={"Authorization": f"Bearer {ds_key}"},
        configured=bool(ds_key),
        detail_fn=_ds_detail,
    )

    # 2. PNCP Oficial (usa /api/search/ com fallback para /api/consulta/v1 e timeout 12s)
    today_ymd = datetime.now(timezone.utc).strftime("%Y%m%d")
    t0_pncp = time.perf_counter()
    pncp_ok = False
    pncp_detail = ""
    for pncp_url in (
        "https://pncp.gov.br/api/search/?tipos_documento=edital&status=recebendo_proposta&ordenacao=-data&pagina=1&tam_pagina=1",
        f"https://pncp.gov.br/api/consulta/v1/contratacoes/publicacao?dataInicial={today_ymd}&dataFinal={today_ymd}&codigoModalidadeContratacao=6&pagina=1&tamanhoPagina=1",
    ):
        try:
            rp = client.get(
                pncp_url,
                headers={"User-Agent": "Prospect-On/7.1", "Accept": "application/json"},
                timeout=12.0,
            )
            if rp.status_code in (200, 204):
                pncp_ok = True
                pncp_detail = "API oficial de editais ativa"
                break
            pncp_detail = f"HTTP {rp.status_code}"
        except Exception as pe:
            pncp_detail = str(pe)[:70]
    pncp_ms = int((time.perf_counter() - t0_pncp) * 1000)
    checks.append({
        "id": "pncp",
        "name": "PNCP Oficial (pncp.gov.br)",
        "category": "Fontes de Licitações",
        "configured": True,
        "status": "online" if pncp_ok else "degraded",
        "latency_ms": pncp_ms,
        "detail": pncp_detail or "Instabilidade momentânea no gov.br",
    })

    # 3. Portal de Compras Públicas
    _run_probe(
        "portal_compras",
        "Portal de Compras Públicas",
        "Fontes de Licitações",
        "https://compras.api.portaldecompraspublicas.com.br/v2/licitacao/processos?pagina=1",
        detail_fn=lambda r: f"{(r.json() or {}).get('total', 0)} processos indexados",
    )

    # 4. BrasilAPI (Consulta CNPJ)
    _run_probe(
        "brasilapi",
        "BrasilAPI (Consulta CNPJ)",
        "Enriquecimento Cadastral",
        "https://brasilapi.com.br/api/cnpj/v1/66646535000142",
        detail_fn=lambda r: "Receita Federal OK",
    )

    # 5. Asaas Pagamentos
    asaas_key = (os.environ.get("ASAAS_API_KEY") or "").strip()
    asaas_env = (os.environ.get("ASAAS_ENV") or "production").strip().lower()
    asaas_url = "https://sandbox.asaas.com/api/v3/myAccount" if asaas_env == "sandbox" else "https://api.asaas.com/v3/myAccount"
    _run_probe(
        "asaas",
        "Asaas Pagamentos (Checkout)",
        "Pagamentos & Assinaturas",
        asaas_url,
        headers={"access_token": asaas_key, "User-Agent": "Prospect-On/7.1"},
        configured=bool(asaas_key),
        detail_fn=lambda r: f"Conta: {(r.json() or {}).get('name') or 'Ativa'}",
    )

    # 6. Resend (Funil de E-mails)
    resend_key = (os.environ.get("RESEND_API_KEY") or "").strip()
    _run_probe(
        "resend",
        "Resend (Funil de E-mails)",
        "Mensageria & E-mail",
        "https://api.resend.com/domains",
        headers={"Authorization": f"Bearer {resend_key}"},
        configured=bool(resend_key),
        detail_fn=lambda r: f"{len((r.json() or {}).get('data') or [])} domínio(s) ativo(s)",
    )

    return checks


def collect_infra_telemetry(db_overview: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    """Coleta telemetria consolidada dos 3 serviços e retorna JSON pronto para o /admin."""
    users_summary = (db_overview or {}).get("stats") or (db_overview or {}).get("summary") or {}
    users_list = (db_overview or {}).get("users") or []
    total_users = int(users_summary.get("total_users") or len(users_list) or 0)
    active_users = int(
        users_summary.get("active_users")
        or sum(1 for u in users_list if not u.get("blocked"))
        or total_users
    )

    with httpx.Client(timeout=8.0) as client:
        turso = _fetch_turso_metrics(client)
        render = _fetch_render_metrics(client)
        cloudflare = _fetch_cloudflare_metrics(client)
        apis_health = _probe_apis_health(client)

    capacity = _build_capacity_projection(active_users, total_users, turso, render, cloudflare)

    return {
        "collected_at": datetime.now(timezone.utc).isoformat(),
        "capacity": capacity,
        "services": {
            "turso": turso,
            "render": render,
            "cloudflare": cloudflare,
        },
        "apis_health": apis_health,
    }
