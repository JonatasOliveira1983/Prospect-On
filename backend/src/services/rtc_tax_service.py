"""
Motor da Calculadora da Reforma Tributária do Consumo (LC nº 214/2025 — CBS, IBS e Imposto Seletivo).
Baseado nas regras oficiais de transição 2026-2033 e classificações tributárias (CST / cClassTrib)
do repositório MIT ReceitaFederal/calculadora-rtc-regime-regular.
"""

import os
from typing import Any, Dict, List


# Cronograma oficial de transição da LC nº 214/2025 (alíquotas de referência)
# Referência oficial estimada pela Receita Federal / Fazenda: CBS ~8,8% | IBS UF ~15,7% | IBS Mun ~2,0% (Total 26,5%)
TRANSITION_SCHEDULE: Dict[int, Dict[str, Any]] = {
    2026: {
        "year": 2026,
        "phase": "Ano-Teste (Alíquota Teste Compensável)",
        "cbs_ref": 0.90,
        "ibs_uf_ref": 0.10,
        "ibs_mun_ref": 0.00,
        "legacy_pis_cofins_weight": 1.0,
        "legacy_icms_iss_weight": 1.0,
        "notes": "Art. 343 LC 214/2025: alíquotas teste de 0,9% (CBS) e 0,1% (IBS), compensáveis com PIS/COFINS.",
    },
    2027: {
        "year": 2027,
        "phase": "CBS Plena + Extinção PIS/COFINS",
        "cbs_ref": 8.80,
        "ibs_uf_ref": 0.05,
        "ibs_mun_ref": 0.05,
        "legacy_pis_cofins_weight": 0.0,
        "legacy_icms_iss_weight": 1.0,
        "notes": "PIS/COFINS extintos; CBS entra em vigor integralmente e IBS permanece em 0,1%.",
    },
    2028: {
        "year": 2028,
        "phase": "CBS Plena + IBS 0,1%",
        "cbs_ref": 8.80,
        "ibs_uf_ref": 0.05,
        "ibs_mun_ref": 0.05,
        "legacy_pis_cofins_weight": 0.0,
        "legacy_icms_iss_weight": 1.0,
        "notes": "Manutenção da CBS plena e preparação para redução gradual de ICMS/ISS.",
    },
    2029: {
        "year": 2029,
        "phase": "Transição IBS 10% (ICMS/ISS -10%)",
        "cbs_ref": 8.80,
        "ibs_uf_ref": 1.57,
        "ibs_mun_ref": 0.20,
        "legacy_pis_cofins_weight": 0.0,
        "legacy_icms_iss_weight": 0.90,
        "notes": "Redução de 10% no ICMS/ISS com entrada proporcional do IBS.",
    },
    2030: {
        "year": 2030,
        "phase": "Transição IBS 20% (ICMS/ISS -20%)",
        "cbs_ref": 8.80,
        "ibs_uf_ref": 3.14,
        "ibs_mun_ref": 0.40,
        "legacy_pis_cofins_weight": 0.0,
        "legacy_icms_iss_weight": 0.80,
        "notes": "Redução de 20% no ICMS/ISS.",
    },
    2031: {
        "year": 2031,
        "phase": "Transição IBS 30% (ICMS/ISS -30%)",
        "cbs_ref": 8.80,
        "ibs_uf_ref": 4.71,
        "ibs_mun_ref": 0.60,
        "legacy_pis_cofins_weight": 0.0,
        "legacy_icms_iss_weight": 0.70,
        "notes": "Redução de 30% no ICMS/ISS.",
    },
    2032: {
        "year": 2032,
        "phase": "Transição IBS 40% (ICMS/ISS -40%)",
        "cbs_ref": 8.80,
        "ibs_uf_ref": 6.28,
        "ibs_mun_ref": 0.80,
        "legacy_pis_cofins_weight": 0.0,
        "legacy_icms_iss_weight": 0.60,
        "notes": "Último ano de convivência com ICMS/ISS.",
    },
    2033: {
        "year": 2033,
        "phase": "Regime Pleno (Extinção Total ICMS/ISS)",
        "cbs_ref": 8.80,
        "ibs_uf_ref": 15.70,
        "ibs_mun_ref": 2.00,
        "legacy_pis_cofins_weight": 0.0,
        "legacy_icms_iss_weight": 0.0,
        "notes": "Vigência integral do IVA Dual (CBS + IBS) sem cumulatividade plena.",
    },
}

CLASSIFICACOES_RTC: List[Dict[str, Any]] = [
    {
        "code": "PADRAO",
        "cst": "000",
        "cClassTrib": "000001",
        "label": "Tributação Integral Padrão (0% redução)",
        "reduction_pct": 0.0,
        "legal_basis": "Art. 14 da LC nº 214/2025",
        "examples": "Comércio geral, marketing/publicidade, TI, obras comuns, mobiliário e equipamentos.",
    },
    {
        "code": "REDUCAO_30",
        "cst": "200",
        "cClassTrib": "200030",
        "label": "Redução de 30% — Profissões Regulamentadas",
        "reduction_pct": 30.0,
        "legal_basis": "Art. 127 da LC nº 214/2025",
        "examples": "Serviços técnicos de engenharia, arquitetura, contabilidade, administração, auditoria e advocacia.",
    },
    {
        "code": "REDUCAO_60",
        "cst": "200",
        "cClassTrib": "200060",
        "label": "Redução de 60% — Saúde, Educação, Insumos e Cultura",
        "reduction_pct": 60.0,
        "legal_basis": "Arts. 128 a 138 da LC nº 214/2025",
        "examples": "Serviços de saúde, dispositivos médicos, educação, alimentos in natura, insumos agropecuários e transporte coletivo.",
    },
    {
        "code": "ALIQUOTA_ZERO",
        "cst": "200",
        "cClassTrib": "200100",
        "label": "Alíquota Zero (100% redução) — Cesta Básica / Medicamentos SUS",
        "reduction_pct": 100.0,
        "legal_basis": "Arts. 125 e 126 da LC nº 214/2025",
        "examples": "Itens da Cesta Básica Nacional de Alimentos e medicamentos específicos de lista oficial.",
    },
]

# Alíquota modal média de ICMS por UF (usada no comparativo Carga Atual vs. IBS na transição)
UF_ICMS_MODAL: Dict[str, float] = {
    "AC": 19.0, "AL": 19.0, "AP": 18.0, "AM": 20.0, "BA": 20.5, "CE": 20.0,
    "DF": 20.0, "ES": 17.0, "GO": 19.0, "MA": 22.0, "MT": 17.0, "MS": 17.0,
    "MG": 18.0, "PA": 19.0, "PB": 20.0, "PR": 19.5, "PE": 20.5, "PI": 21.0,
    "RJ": 20.0, "RN": 18.0, "RS": 17.0, "RO": 19.5, "RR": 20.0, "SC": 17.0,
    "SP": 18.0, "SE": 19.0, "TO": 20.0,
}

REGIME_CURRENT_RATES: Dict[str, Dict[str, float]] = {
    # Serviços (ISS + PIS/COFINS) e Bens (ICMS + PIS/COFINS) — médias operacionais de licitação
    "SIMPLES_NACIONAL": {"pis_cofins": 0.0, "iss": 6.0, "icms": 6.0, "total_service": 11.5, "total_goods": 9.5},
    "LUCRO_PRESUMIDO": {"pis_cofins": 3.65, "iss": 5.0, "icms": 18.0, "total_service": 8.65, "total_goods": 21.65},
    "LUCRO_REAL": {"pis_cofins": 9.25, "iss": 5.0, "icms": 18.0, "total_service": 14.25, "total_goods": 27.25},
}


def infer_classificacao_from_text(text: str) -> str:
    """Sugere a classificação tributária LC 214/2025 (cClassTrib) a partir do CNAE ou objeto do edital."""
    t = (text or "").lower()
    if any(k in t for k in ("cesta básica", "cesta basica", "medicamento sus", "merenda básica")):
        return "ALIQUOTA_ZERO"
    if any(
        k in t
        for k in (
            "saúde", "saude", "hospital", "médic", "medic", "enferm", "odonto", "laboratór", "laborator",
            "educação", "educacao", "ensino", "escola", "curso", "alimento", "hortifruti", "agropecu",
            "transporte coletivo", "ônibus", "onibus", "cultura", "esporte",
        )
    ):
        return "REDUCAO_60"
    if any(
        k in t
        for k in (
            "engenharia", "arquitetura", "contabilidade", "auditoria", "advocacia", "jurídic", "juridic",
            "consultoria técnica", "administração", "administracao", "perícia", "pericia", "agronomia",
        )
    ):
        return "REDUCAO_30"
    return "PADRAO"


def get_rtc_reference_catalog() -> Dict[str, Any]:
    return {
        "source": "ReceitaFederal/calculadora-rtc-regime-regular (MIT) + LC nº 214/2025",
        "source_repo_url": "https://github.com/ReceitaFederal/calculadora-rtc-regime-regular",
        "legal_basis_url": "https://www.planalto.gov.br/ccivil_03/leis/lcp/lcp214.htm",
        "disclaimer": "Cálculos baseados nas regras públicas da LC nº 214/2025 e no repositório aberto da Receita Federal (MIT). Ferramenta de apoio gerencial — não substitui escrituração fiscal oficial.",
        "official_api_hook_configured": bool(os.getenv("RTC_OFFICIAL_API_URL", "").strip()),
        "schedule": list(TRANSITION_SCHEDULE.values()),
        "classifications": CLASSIFICACOES_RTC,
        "uf_icms_modal": UF_ICMS_MODAL,
    }


def simulate_rtc_bidding(
    valor_operacao: float,
    uf_destino: str = "SP",
    ano: int = 2027,
    regime_atual: str = "LUCRO_PRESUMIDO",
    tipo_operacao: str = "SERVICO",  # SERVICO | MERCADORIA
    classificacao_rtc: str = "PADRAO",
    creditos_insumos_pct: float = 15.0,
    imposto_seletivo_pct: float = 0.0,
    custo_direto: float = 0.0,
    margem_desejada_pct: float = 15.0,
) -> Dict[str, Any]:
    """
    Simula a tributação na Reforma Tributária (CBS/IBS/IS), compara com a carga atual
    e calcula o Preço Mínimo de Lance (Stop-Loss Tributário) para licitações.
    """
    valor = max(0.0, float(valor_operacao or 0.0))
    uf = (uf_destino or "SP").strip().upper()
    if uf not in UF_ICMS_MODAL:
        uf = "SP"
    year_clamped = min(2033, max(2026, int(ano or 2027)))
    sched = TRANSITION_SCHEDULE[year_clamped]

    cls_obj = next(
        (c for c in CLASSIFICACOES_RTC if c["code"] == (classificacao_rtc or "PADRAO").upper()),
        CLASSIFICACOES_RTC[0],
    )
    red_factor = 1.0 - (cls_obj["reduction_pct"] / 100.0)

    # Alíquotas nominais do IVA Dual no ano selecionado
    cbs_rate = round(sched["cbs_ref"] * red_factor, 3)
    ibs_uf_rate = round(sched["ibs_uf_ref"] * red_factor, 3)
    ibs_mun_rate = round(sched["ibs_mun_ref"] * red_factor, 3)
    is_rate = max(0.0, min(50.0, float(imposto_seletivo_pct or 0.0)))

    # Regime atual (antes da reforma) para comparativo
    reg_key = (regime_atual or "LUCRO_PRESUMIDO").upper()
    if reg_key not in REGIME_CURRENT_RATES:
        reg_key = "LUCRO_PRESUMIDO"
    is_goods = (tipo_operacao or "SERVICO").upper() == "MERCADORIA"

    if reg_key == "SIMPLES_NACIONAL":
        legacy_pis_cofins = 0.0
        legacy_icms_iss = 9.5 if is_goods else 11.5
    else:
        legacy_pis_cofins = REGIME_CURRENT_RATES[reg_key]["pis_cofins"]
        legacy_icms_iss = UF_ICMS_MODAL[uf] if is_goods else 5.0

    # Créditos de insumos (não-cumulatividade plena do IVA Dual)
    cred_pct = max(0.0, min(80.0, float(creditos_insumos_pct or 0.0))) / 100.0
    if reg_key == "LUCRO_REAL":
        legacy_credit_factor = cred_pct * (0.75 if is_goods else 0.35)
    elif reg_key == "LUCRO_PRESUMIDO":
        legacy_credit_factor = cred_pct * (0.50 if is_goods else 0.0)
    else:
        legacy_credit_factor = 0.0

    legacy_effective_rate = round(
        (legacy_pis_cofins + legacy_icms_iss) * (1.0 - legacy_credit_factor), 2
    )

    # Carga residual durante a transição
    residual_legacy_rate = round(
        (
            legacy_pis_cofins * sched["legacy_pis_cofins_weight"]
            + legacy_icms_iss * sched["legacy_icms_iss_weight"]
        )
        * (1.0 - legacy_credit_factor),
        2,
    )

    # No IVA Dual (LC 214), não-cumulatividade é plena sobre insumos tributados (exceto Simples por dentro)
    iva_nominal_rate = cbs_rate + ibs_uf_rate + ibs_mun_rate
    iva_credit_discount = cred_pct if reg_key != "SIMPLES_NACIONAL" else 0.0
    iva_effective_rate = round(iva_nominal_rate * (1.0 - iva_credit_discount), 2)

    # Pela LC nº 214/2025 (Art. 41), empresas no Simples Nacional recolhem CBS/IBS POR DENTRO do DAS
    # (mantendo a carga unificada do DAS, sem somar CBS/IBS por fora).
    # Em 2026 (ano teste), CBS/IBS 1% são compensáveis com PIS/COFINS no Lucro Presumido/Real.
    if reg_key == "SIMPLES_NACIONAL":
        total_rtc_effective_rate = round(legacy_effective_rate + is_rate, 2)
        cbs_rate = 0.0
        ibs_uf_rate = 0.0
        ibs_mun_rate = 0.0
    elif year_clamped == 2026:
        total_rtc_effective_rate = round(legacy_effective_rate + is_rate, 2)
    else:
        total_rtc_effective_rate = round(residual_legacy_rate + iva_effective_rate + is_rate, 2)

    # Valores em reais sobre o valor da operação
    cbs_val = round(valor * (cbs_rate / 100.0), 2)
    ibs_uf_val = round(valor * (ibs_uf_rate / 100.0), 2)
    ibs_mun_val = round(valor * (ibs_mun_rate / 100.0), 2)
    is_val = round(valor * (is_rate / 100.0), 2)
    creditos_val = round((cbs_val + ibs_uf_val + ibs_mun_val) * iva_credit_discount, 2)

    legacy_tax_val = round(valor * (legacy_effective_rate / 100.0), 2)
    rtc_total_tax_val = round(valor * (total_rtc_effective_rate / 100.0), 2)
    delta_tax_val = round(rtc_total_tax_val - legacy_tax_val, 2)
    delta_rate_pp = round(total_rtc_effective_rate - legacy_effective_rate, 2)

    # Cálculo de Stop-Loss (Preço Mínimo de Lance)
    base_cost = float(custo_direto or 0.0)
    if base_cost <= 0 and valor > 0:
        # Assume custo implícito de (1 - imposto_atual - margem) se não informado
        base_cost = round(valor * max(0.4, 1.0 - (legacy_effective_rate + margem_desejada_pct) / 100.0), 2)

    m_pct = max(0.0, min(60.0, float(margem_desejada_pct or 15.0)))
    denom_legacy = max(0.15, 1.0 - (legacy_effective_rate + m_pct) / 100.0)
    denom_rtc = max(0.15, 1.0 - (total_rtc_effective_rate + m_pct) / 100.0)

    stop_loss_legacy = round(base_cost / denom_legacy, 2)
    stop_loss_rtc = round(base_cost / denom_rtc, 2)
    reequilibrio_pct = (
        round(((stop_loss_rtc - stop_loss_legacy) / stop_loss_legacy) * 100.0, 2)
        if stop_loss_legacy > 0
        else 0.0
    )

    if reg_key == "SIMPLES_NACIONAL":
        alerta = (
            f"Simples Nacional (recolhimento por dentro do DAS — Art. 41 LC 214/2025): em {year_clamped} sua carga "
            f"própria mantém a faixa unificada ({total_rtc_effective_rate:.2f}%), sem acréscimo de CBS/IBS por fora."
        )
        risco = "FAVORAVEL"
    elif delta_rate_pp > 1.5:
        alerta = (
            f"Atenção: aumento estimado de +{delta_rate_pp:.2f} p.p. na carga tributária em {year_clamped}. "
            f"Ajuste o Stop-Loss em +{reequilibrio_pct:.2f}% ou avalie pedido de Reequilíbrio (Art. 124 Lei 14.133)."
        )
        risco = "ALTO"
    elif delta_rate_pp > 0:
        alerta = (
            f"Impacto moderado (+{delta_rate_pp:.2f} p.p.) em {year_clamped}. "
            "Considere a diferença na composição do BDI."
        )
        risco = "MODERADO"
    else:
        alerta = (
            f"Cenário favorável ({delta_rate_pp:.2f} p.p.) em {year_clamped} com aproveitamento de créditos de insumos."
        )
        risco = "FAVORAVEL"

    # Comparativo rápido entre regimes para o mesmo cenário
    regime_comparison: List[Dict[str, Any]] = []
    for rk, rlabel in [
        ("SIMPLES_NACIONAL", "Simples Nacional (DAS por dentro)"),
        ("LUCRO_PRESUMIDO", "Lucro Presumido"),
        ("LUCRO_REAL", "Lucro Real"),
    ]:
        if rk == "SIMPLES_NACIONAL":
            r_pis = 0.0
            r_icms_iss = 9.5 if is_goods else 11.5
            r_cred_leg = 0.0
            r_cred_iva = 0.0
            r_leg_eff = round(r_icms_iss, 2)
            r_rtc_eff = round(r_leg_eff + is_rate, 2)
        else:
            r_pis = REGIME_CURRENT_RATES[rk]["pis_cofins"]
            r_icms_iss = UF_ICMS_MODAL[uf] if is_goods else 5.0
            r_cred_leg = cred_pct * (0.75 if (rk == "LUCRO_REAL" and is_goods) else 0.35 if rk == "LUCRO_REAL" else 0.50 if is_goods else 0.0)
            r_cred_iva = cred_pct
            r_leg_eff = round((r_pis + r_icms_iss) * (1.0 - r_cred_leg), 2)
            r_res_leg = round((r_pis * sched["legacy_pis_cofins_weight"] + r_icms_iss * sched["legacy_icms_iss_weight"]) * (1.0 - r_cred_leg), 2)
            r_iva_eff = round(iva_nominal_rate * (1.0 - r_cred_iva), 2)
            r_rtc_eff = round(r_leg_eff + is_rate, 2) if year_clamped == 2026 else round(r_res_leg + r_iva_eff + is_rate, 2)
        r_denom = max(0.15, 1.0 - (r_rtc_eff + m_pct) / 100.0)
        regime_comparison.append(
            {
                "regime": rk,
                "label": rlabel,
                "legacy_rate_pct": r_leg_eff,
                "rtc_rate_pct": r_rtc_eff,
                "delta_pp": round(r_rtc_eff - r_leg_eff, 2),
                "stop_loss_rtc": round(base_cost / r_denom, 2),
                "is_selected": rk == reg_key,
            }
        )

    # Mudanças explícitas de 2027 (o que sai, o que entra, o que fica)
    changes_2027 = {
        "sai": [
            {
                "tributo": "PIS / COFINS",
                "status": "EXTINTO EM 2027" if year_clamped >= 2027 else "VIGENTE EM 2026",
                "detalhe": (
                    f"Alíquota anterior ({legacy_pis_cofins:.2f}%) deixa de existir a partir de 01/01/2027."
                    if year_clamped >= 2027
                    else "Mantido em 2026 com compensação da alíquota-teste de 1%."
                ),
            }
        ],
        "entra": [
            {
                "tributo": "CBS (Federal)",
                "aliquota_pct": cbs_rate,
                "valor": cbs_val,
                "detalhe": "Contribuição sobre Bens e Serviços entra com alíquota cheia em 2027 (substituindo PIS/COFINS).",
            },
            {
                "tributo": "IBS (Estadual + Municipal)",
                "aliquota_pct": round(ibs_uf_rate + ibs_mun_rate, 3),
                "valor": round(ibs_uf_val + ibs_mun_val, 2),
                "detalhe": "Em 2027–2028 entra como alíquota-teste (0,10% total: 0,05% UF + 0,05% Mun); sobe gradualmente de 2029 a 2033.",
            },
            {
                "tributo": "Crédito Pleno + Split Payment",
                "aliquota_pct": round(iva_credit_discount * 100.0, 1),
                "valor": -creditos_val,
                "detalhe": "Não-cumulatividade ampla sobre insumos tributados (exceto Simples por dentro) e retenção automática na liquidação financeira.",
            },
        ],
        "permanece": [
            {
                "tributo": "ICMS" if is_goods else "ISS",
                "peso_pct": round(sched["legacy_icms_iss_weight"] * 100.0, 0),
                "detalhe": (
                    "Mantido 100% em 2027 e 2028; redução gradual de 10% ao ano entre 2029 e 2032 até extinção em 2033."
                    if year_clamped in (2027, 2028)
                    else f"Peso residual de {sched['legacy_icms_iss_weight']*100:.0f}% no exercício de {year_clamped}."
                ),
            }
        ],
    }

    # Insights executivos práticos para licitações
    insights: List[str] = []
    if delta_rate_pp > 0:
        insights.append(
            f"Seu lance mínimo seguro (Stop-Loss) sobe de R$ {stop_loss_legacy:,.2f} para R$ {stop_loss_rtc:,.2f} (+{reequilibrio_pct:.2f}%) para preservar {m_pct:.0f}% de margem."
        )
        insights.append(
            f"Em contratos já assinados com execução em {year_clamped}, esse aumento de +{delta_rate_pp:.2f} p.p. fundamenta pedido de Reequilíbrio Econômico-Financeiro (Arts. 124 e 134 da Lei 14.133/2021)."
        )
    else:
        insights.append(
            f"Com {round(cred_pct * 100, 1)}% de créditos de insumos, a não-cumulatividade plena reduz sua carga em {abs(delta_rate_pp):.2f} p.p. — você ganha margem competitiva no pregão."
        )
    best_regime = min(regime_comparison, key=lambda x: x["rtc_rate_pct"])
    if best_regime["regime"] != reg_key:
        insights.append(
            f"Comparativo de regime: para este perfil de operação em {year_clamped}, o {best_regime['label']} apresenta menor carga estimada ({best_regime['rtc_rate_pct']:.2f}% vs. {total_rtc_effective_rate:.2f}%)."
        )
    else:
        insights.append(
            f"Seu regime atual ({best_regime['label']}) já é o mais eficiente tributariamente para esta operação em {year_clamped}."
        )
    if cls_obj["reduction_pct"] > 0:
        insights.append(
            f"Benefício LC 214/2025 aplicado: {cls_obj['label']} ({cls_obj['legal_basis']})."
        )

    return {
        "inputs": {
            "valor_operacao": valor,
            "uf_destino": uf,
            "ano": year_clamped,
            "regime_atual": reg_key,
            "tipo_operacao": "MERCADORIA" if is_goods else "SERVICO",
            "classificacao_rtc": cls_obj,
            "creditos_insumos_pct": round(cred_pct * 100.0, 1),
            "custo_direto": base_cost,
            "margem_desejada_pct": m_pct,
        },
        "transition_phase": sched,
        "breakdown": {
            "cbs_rate_pct": cbs_rate,
            "cbs_value": cbs_val,
            "ibs_uf_rate_pct": ibs_uf_rate,
            "ibs_uf_value": ibs_uf_val,
            "ibs_mun_rate_pct": ibs_mun_rate,
            "ibs_mun_value": ibs_mun_val,
            "is_rate_pct": is_rate,
            "is_value": is_val,
            "creditos_iva_value": creditos_val,
            "residual_legacy_rate_pct": residual_legacy_rate,
            "legacy_pis_cofins_rate_pct": legacy_pis_cofins,
            "legacy_icms_iss_rate_pct": legacy_icms_iss,
        },
        "comparison": {
            "legacy_effective_rate_pct": legacy_effective_rate,
            "legacy_tax_value": legacy_tax_val,
            "rtc_effective_rate_pct": total_rtc_effective_rate,
            "rtc_tax_value": rtc_total_tax_val,
            "delta_rate_pp": delta_rate_pp,
            "delta_tax_value": delta_tax_val,
        },
        "stop_loss": {
            "preco_minimo_atual": stop_loss_legacy,
            "preco_minimo_rtc": stop_loss_rtc,
            "reequilibrio_necessario_pct": reequilibrio_pct,
            "reequilibrio_necessario_valor": round(stop_loss_rtc - stop_loss_legacy, 2),
        },
        "changes_2027": changes_2027,
        "regime_comparison": regime_comparison,
        "insights": insights,
        "risk_level": risco,
        "alert_message": alerta,
        "source_reference": "LC nº 214/2025 · Metodologia ReceitaFederal/calculadora-rtc-regime-regular (MIT)",
        "source_repo_url": "https://github.com/ReceitaFederal/calculadora-rtc-regime-regular",
        "disclaimer": "Simulação baseada em regras públicas da LC nº 214/2025 e metodologia aberta da Receita Federal (MIT). Não substitui escrituração fiscal oficial.",
    }
