"""
Serviço compartilhado de Raio-X & Auditoria Real da Empresa Participante (Cofre da Laura + Dr. Li).
Usado tanto pelo endpoint REST `/api/user/companies/{company_id}/readiness-report`
quanto pela tool `consultar_raio_x_empresa` do Cérebro Agêntico do Oráculo.
"""

from __future__ import annotations

import re
import unicodedata
from datetime import datetime
from typing import Any, Dict, List, Optional, Tuple

import httpx

from src.services.rtc_tax_service import infer_classificacao_from_text, simulate_rtc_bidding
from src.utils.logger import logger

REGIME_LABELS: Dict[str, str] = {
    "SIMPLES_NACIONAL": "Simples Nacional",
    "LUCRO_PRESUMIDO": "Lucro Presumido",
    "LUCRO_REAL": "Lucro Real",
}


def _norm(s: str) -> str:
    raw = unicodedata.normalize("NFKD", s or "")
    return "".join(ch for ch in raw if not unicodedata.combining(ch)).lower()


def _extract_after_label(text: str, patterns: List[str]) -> str:
    for pat in patterns:
        m = re.search(pat, text, flags=re.IGNORECASE | re.MULTILINE)
        if m:
            val = re.sub(r"\s+", " ", (m.group(1) or "")).strip(" :;-")
            if val and len(val) <= 140:
                return val
    return ""


def _detect_doc_tags(d: Dict[str, Any]) -> List[str]:
    raw_type = (d.get("doc_type") or "").strip().upper()
    title_n = _norm(f"{d.get('title') or ''} {d.get('file_name') or ''}")
    body_n = _norm(d.get("extracted_text") or "")
    hay = f"{title_n}\n{body_n}"
    tags: List[str] = []

    is_summary_doc = any(
        k in title_n
        for k in ("ficha cadastral", "dossie executivo", "dossie de habilitacao", "declaracao unificada")
    )
    if is_summary_doc:
        if "declaracao" in title_n:
            return ["DECLARACAO"]
        return ["FICHA_RESUMO"]

    if any(k in hay for k in ("regularidade do empregador", "fgts", "crf - fgts", "crf/fgts", "caixa economica federal")):
        tags.append("FGTS")
    if any(k in hay for k in ("cndt", "debitos trabalhistas", "justica do trabalho", "tribunal superior do trabalho")):
        tags.append("CNDT")
    if any(k in title_n for k in ("atestado", "capacidade tecnica", "acervo")) or raw_type == "ATESTADO_TECNICO":
        tags.append("ATESTADO_TECNICO")
    if any(k in title_n for k in ("contrato social", "cartao cnpj")) or raw_type in ("CONTRATO_SOCIAL", "CNPJ"):
        tags.append("CONTRATO_SOCIAL")
    if any(k in title_n for k in ("cnd estadual", "debitos estaduais", "inscricao estadual", "cadesp")) or raw_type in ("CND_ESTADUAL", "INSCRICAO_ESTADUAL"):
        tags.append("CND_ESTADUAL")
    if any(k in title_n for k in ("cnd municipal", "debitos municipais", "inscricao municipal", "ccm")) or raw_type in ("CND_MUNICIPAL", "INSCRICAO_MUNICIPAL"):
        tags.append("CND_MUNICIPAL")
    if any(k in hay for k in ("receita federal", "pgfn", "tributos federais", "divida ativa da uniao")) or (
        raw_type == "CND_FEDERAL" and "FGTS" not in tags and "CNDT" not in tags
    ):
        tags.append("CND_FEDERAL")
    if any(k in title_n for k in ("balanco", "patrimonial")) or raw_type == "BALANCO":
        tags.append("BALANCO")
    if any(k in title_n for k in ("alvara", "licenca de funcionamento")) or raw_type == "ALVARA":
        tags.append("ALVARA")
    if any(k in title_n for k in ("declaracao",)) or raw_type.startswith("DECL"):
        tags.append("DECLARACAO")
    if not tags:
        tags.append(raw_type or "OUTRO")
    return tags


def _extract_real_expiry(d: Dict[str, Any], today) -> Tuple[str, str, Optional[int]]:
    manual = (d.get("expiry_date") or "").strip()
    date_str = manual
    source = "Informada"
    if not date_str:
        txt = d.get("extracted_text") or ""
        range_patterns = [
            r"(?:validade|vig[êe]ncia|per[íi]odo)[^\n]{0,40}?\d{2}/\d{2}/\d{4}\s*(?:a|at[ée]|-)\s*(\d{2}/\d{2}/\d{4})",
            r"de\s+\d{2}/\d{2}/\d{4}\s+(?:a|at[ée])\s+(\d{2}/\d{2}/\d{4})",
        ]
        for pat in range_patterns:
            m = re.search(pat, txt, flags=re.IGNORECASE)
            if m:
                date_str = m.group(1)
                source = "Aferida pela Laura"
                break
    if not date_str:
        txt = d.get("extracted_text") or ""
        single_patterns = [
            r"(?:v[áa]lida?\s+at[ée]|validade\s*[:\-]?\s*|vencimento\s*[:\-]?\s*|expira\s+em\s*[:\-]?\s*|data\s+de\s+validade\s*[:\-]?\s*)(\d{2}/\d{2}/\d{4})",
        ]
        for pat in single_patterns:
            m = re.search(pat, txt, flags=re.IGNORECASE)
            if m:
                date_str = m.group(1)
                source = "Aferida pela Laura"
                break
    if not date_str:
        return ("Sem validade no documento", "SEM_VALIDADE", None)
    parsed = None
    for fmt in ("%Y-%m-%d", "%d/%m/%Y"):
        try:
            parsed = datetime.strptime(date_str[:10], fmt).date()
            break
        except Exception:
            continue
    if not parsed:
        return (date_str, "VALID", None)
    days_left = (parsed - today).days
    br_date = parsed.strftime("%d/%m/%Y")
    if days_left < 0:
        return (f"Vencida em {br_date} ({source})", "EXPIRED", days_left)
    if days_left <= 30:
        return (f"Vence em {br_date} ({days_left}d · {source})", "EXPIRING_SOON", days_left)
    return (f"Válida até {br_date} ({source})", "VALID", days_left)


async def build_company_readiness_report(
    db: Any,
    user_id: int,
    comp: Dict[str, Any],
    docs: Optional[List[Dict[str, Any]]] = None,
) -> Dict[str, Any]:
    """Audita a empresa participante com dados reais do Cofre da Laura + Receita Federal."""
    comp = dict(comp)
    docs_list = docs if docs is not None else (db.get_user_documents(user_id, company_id=comp["id"]) or [])

    regime = (comp.get("tax_regime") or "").strip().upper()
    regime_source = "Informado no Cadastro" if regime in REGIME_LABELS else ""

    if regime not in REGIME_LABELS:
        for d in docs_list:
            txt_n = _norm(d.get("extracted_text") or "")
            if not txt_n:
                continue
            if "simples nacional" in txt_n or "optante pelo simples" in txt_n:
                regime = "SIMPLES_NACIONAL"
                regime_source = f"Aferido pela Laura ({d.get('title') or d.get('file_name') or 'Documento'})"
                break
            if "lucro presumido" in txt_n:
                regime = "LUCRO_PRESUMIDO"
                regime_source = f"Aferido pela Laura ({d.get('title') or d.get('file_name') or 'Documento'})"
                break
            if "lucro real" in txt_n:
                regime = "LUCRO_REAL"
                regime_source = f"Aferido pela Laura ({d.get('title') or d.get('file_name') or 'Documento'})"
                break

    if regime not in REGIME_LABELS:
        clean_cnpj = re.sub(r"\D", "", comp.get("cnpj") or "")
        if len(clean_cnpj) == 14:
            try:
                async with httpx.AsyncClient(timeout=6.0) as client:
                    resp = await client.get(f"https://brasilapi.com.br/api/cnpj/v1/{clean_cnpj}")
                if resp.status_code == 200 and resp.json().get("opcao_pelo_simples") is True:
                    regime = "SIMPLES_NACIONAL"
                    regime_source = "Aferido via Receita Federal (BrasilAPI)"
            except Exception:
                pass

    if regime in REGIME_LABELS and not (comp.get("tax_regime") or "").strip() and db is not None:
        try:
            comp_update = dict(comp)
            comp_update["tax_regime"] = regime
            db.upsert_user_company(user_id, comp_update)
            comp["tax_regime"] = regime
        except Exception as e:
            logger.warning(f"Readiness: erro ao persistir regime aferido: {e}")

    regime_label = REGIME_LABELS.get(regime, "NÃO INFORMADO (confirmar Presumido ou Real no cadastro)")
    all_extracted = "\n".join((d.get("extracted_text") or "") for d in docs_list if d.get("extracted_text"))

    extracted_facts = {
        "inscricao_estadual": _extract_after_label(
            all_extracted,
            [r"INSCRI[ÇC][ÃA]O\s+ESTADUAL(?:\s*\(CADESP\))?\s*[:\n]+\s*([0-9.\-/]+)", r"CADESP\s*[:\n]+\s*([0-9.\-/]+)"],
        ),
        "inscricao_municipal": _extract_after_label(
            all_extracted,
            [r"INSCRI[ÇC][ÃA]O\s+MUNICIPAL(?:\s*\(CCM\))?\s*[:\n]+\s*([0-9.\-/]+)", r"CCM\s*[:\n]+\s*([0-9.\-/]+)"],
        ),
        "nire": _extract_after_label(all_extracted, [r"NIRE(?:\s*\(JUCESP\))?\s*[:\n]+\s*([0-9.\-/]+)"]),
        "capital_social": _extract_after_label(
            all_extracted, [r"CAPITAL\s+SOCIAL(?:\s+SUBSCRITO|\s+INTEGRALIZADO)?\s*[:\n]+\s*(R\$\s*[0-9.,]+)"]
        ),
        "indices_solvencia": _extract_after_label(all_extracted, [r"[ÍI]NDICES?\s+DE\s+SOLV[ÊE]NCIA\s*[:\n]+\s*([^\n]{4,80})"]),
        "administrador": _extract_after_label(all_extracted, [r"ADMINISTRADOR(?:\s+RESPONS[ÁA]VEL)?\s*[:\n]+\s*([^\n]{3,80})"]),
        "endereco_completo": _extract_after_label(all_extracted, [r"^ENDERE[ÇC]O\s+DA\s+SEDE\s*[:\n]+\s*([^\n]{6,120})"]),
    }

    today = datetime.now().date()
    vault_inventory = []
    docs_by_eff: Dict[str, List[Dict[str, Any]]] = {}
    for d in docs_list:
        tags = _detect_doc_tags(d)
        eff_type = tags[0]
        exp_display, exp_status, days_left = _extract_real_expiry(d, today)
        ext = (d.get("extracted_text") or "").strip()
        excerpt = re.sub(r"\s+", " ", ext)[:240] if ext else ""
        item = {
            "id": d.get("id"),
            "title": d.get("title") or d.get("file_name") or eff_type,
            "file_name": d.get("file_name") or "",
            "doc_type": d.get("doc_type") or "OUTRO",
            "effective_type": eff_type,
            "matched_tags": tags,
            "expiry_display": exp_display,
            "validity_status": exp_status,
            "days_to_expiry": days_left,
            "has_extracted_text": bool(ext),
            "excerpt": excerpt,
        }
        vault_inventory.append(item)
        for tg in tags:
            docs_by_eff.setdefault(tg, []).append(item)

    core_checklist = [
        ("CONTRATO_SOCIAL", "Contrato Social / Cartão CNPJ", "Art. 66 · Habilitação Jurídica"),
        ("CND_FEDERAL", "CND Federal / PGFN", "Art. 68, III · Regularidade Fiscal Federal"),
        ("FGTS", "CRF / FGTS (Regularidade do Empregador)", "Art. 68, IV · Regularidade FGTS"),
        ("CNDT", "CNDT (Certidão Negativa Trabalhista)", "Art. 68, V · Regularidade Trabalhista"),
        ("CND_ESTADUAL", "Regularidade / Inscrição Estadual", "Art. 68, II/III · Fazenda Estadual"),
        ("CND_MUNICIPAL", "Regularidade / Inscrição Municipal", "Art. 68, II/III · Fazenda Municipal"),
        ("BALANCO", "Balanço Patrimonial / Qualif. Econômica", "Art. 69 · Qualificação Econômico-Financeira"),
        ("ATESTADO_TECNICO", "Atestado de Capacidade Técnica / CAT", "Art. 67 · Qualificação Técnica"),
    ]

    checklist_items = []
    ok_count = 0
    expired_count = 0
    missing_labels = []
    for code, label, legal_ref in core_checklist:
        matched = docs_by_eff.get(code, [])
        if not matched:
            checklist_items.append({
                "code": code,
                "label": label,
                "legal_ref": legal_ref,
                "status": "PENDENTE",
                "validity_display": "Não anexado",
                "matched_doc_title": "—",
                "detail": "Suba o PDF no Cofre da Laura para auditoria automática.",
            })
            missing_labels.append(label)
        else:
            expired_doc = next((m for m in matched if m["validity_status"] == "EXPIRED"), None)
            expiring_doc = next((m for m in matched if m["validity_status"] == "EXPIRING_SOON"), None)
            dated_doc = next((m for m in matched if m["validity_status"] == "VALID"), None)
            if expired_doc:
                primary = expired_doc
                expired_count += 1
                st = "VENCIDO"
            elif expiring_doc:
                primary = expiring_doc
                ok_count += 1
                st = "VENCENDO"
            elif dated_doc:
                primary = dated_doc
                ok_count += 1
                st = "OK"
            else:
                primary = matched[0]
                ok_count += 1
                st = "OK"
            checklist_items.append({
                "code": code,
                "label": label,
                "legal_ref": legal_ref,
                "status": st,
                "validity_display": primary["expiry_display"],
                "matched_doc_title": primary["title"],
                "detail": f"{len(matched)} documento(s) localizado(s) no Cofre",
            })

    atestados = docs_by_eff.get("ATESTADO_TECNICO", [])
    has_atestado = len(atestados) > 0
    total_core = len(core_checklist)
    regime_ok = regime in REGIME_LABELS
    score = int(round(((ok_count + (1 if regime_ok else 0)) / (total_core + 1)) * 100))

    if score >= 85 and expired_count == 0 and regime_ok:
        verdict = "APTA PARA LICITAR — Perfil tributário e documentação principal regularizados."
    elif score >= 50:
        verdict = "PARCIALMENTE APTA — Regularize os itens pendentes/vencidos antes do próximo pregão."
    else:
        verdict = "CADASTRO INCOMPLETO — Confirme o Regime Tributário e complete as certidões no Cofre da Laura."

    porte_str = (comp.get("porte") or "").strip()
    is_me_epp = any(k in porte_str.upper() for k in ("MICRO", "PEQUENO", "ME", "EPP"))
    cnae_full = f"{comp.get('cnae_principal') or ''} {comp.get('niche') or ''}".strip()
    cls_code = infer_classificacao_from_text(cnae_full)
    uf_clean = (comp.get("uf") or "SP").strip().upper()
    if len(uf_clean) != 2:
        uf_clean = "SP"
    eff_regime = regime if regime in REGIME_LABELS else "LUCRO_PRESUMIDO"
    margin_val = float(comp.get("min_margin") or 15.0)

    sim_2026 = simulate_rtc_bidding(100000.0, uf_clean, 2026, eff_regime, "SERVICO", cls_code, 15.0, 0.0, 0.0, margin_val)
    sim_2027 = simulate_rtc_bidding(100000.0, uf_clean, 2027, eff_regime, "SERVICO", cls_code, 15.0, 0.0, 0.0, margin_val)
    sim_2033 = simulate_rtc_bidding(100000.0, uf_clean, 2033, eff_regime, "SERVICO", cls_code, 15.0, 0.0, 0.0, margin_val)

    cls_obj = sim_2027["inputs"]["classificacao_rtc"]
    comp_27 = sim_2027["comparison"]

    action_plan = []
    if not regime_ok:
        action_plan.append("Confirmar o Regime Tributário (Lucro Presumido ou Lucro Real) na aba Identidade.")
    if expired_count > 0:
        expired_names = [c["label"] + " (" + c["validity_display"] + ")" for c in checklist_items if c["status"] == "VENCIDO"]
        action_plan.append(f"Renovar imediatamente: {', '.join(expired_names)}.")
    for ml in missing_labels:
        action_plan.append(f"Anexar no Cofre da Laura: {ml}.")
    if not action_plan:
        action_plan.append("Manter o monitoramento mensal das validades das certidões e simular cada edital na Calculadora 2027 · Dr. Li.")

    brand = (comp.get("nome_fantasia") or comp.get("razao_social") or "Empresa").strip()
    data_hoje = datetime.now().strftime("%d/%m/%Y")
    report_title = f"Raio-X Completo da Empresa Participante · {brand}"

    return {
        "company": comp,
        "extracted_facts": extracted_facts,
        "generated_at": data_hoje,
        "report_title": report_title,
        "summary": {
            "score": score,
            "verdict": verdict,
            "regime": regime,
            "regime_label": regime_label,
            "regime_source": regime_source,
            "is_me_epp": is_me_epp,
            "docs_total": len(docs_list),
            "core_ok": ok_count,
            "core_total": total_core,
            "expired_count": expired_count,
            "has_atestado": has_atestado,
            "atestados_count": len(atestados),
            "missing_labels": missing_labels,
            "delta_2027_pp": comp_27["delta_rate_pp"],
        },
        "checklist": checklist_items,
        "vault_inventory": vault_inventory,
        "atestados": atestados,
        "tax_projection": {
            "classification": cls_obj,
            "uf": uf_clean,
            "legacy_rate_pct": comp_27["legacy_effective_rate_pct"],
            "years": [
                {"year": 2026, "phase": sim_2026["transition_phase"]["phase"], "rate_pct": sim_2026["comparison"]["rtc_effective_rate_pct"], "delta_pp": sim_2026["comparison"]["delta_rate_pp"]},
                {"year": 2027, "phase": sim_2027["transition_phase"]["phase"], "rate_pct": sim_2027["comparison"]["rtc_effective_rate_pct"], "delta_pp": sim_2027["comparison"]["delta_rate_pp"]},
                {"year": 2033, "phase": sim_2033["transition_phase"]["phase"], "rate_pct": sim_2033["comparison"]["rtc_effective_rate_pct"], "delta_pp": sim_2033["comparison"]["delta_rate_pp"]},
            ],
            "regime_comparison": sim_2027.get("regime_comparison") or [],
        },
        "action_plan": action_plan,
    }
