"""
Bid Strategy Engine (Onda 3) — Motor de Regras para Assistente e Robô de Lances.
Garante proteção de Stop-Loss baseada na margem mínima configurada pelo usuário.
"""

from typing import Any, Dict


def calculate_bid_plan(
    estimated_value: float,
    min_margin_pct: float = 15.0,
    current_best_bid: float = 0.0,
    decrement_pct: float = 0.5,
    decrement_fixed: float = 0.0,
    cost_floor: float = 0.0,
    mode: str = "ASSISTIDO",
) -> Dict[str, Any]:
    est = max(0.0, float(estimated_value or 0.0))
    margin = max(0.0, min(80.0, float(min_margin_pct or 15.0)))

    # Piso de Stop-Loss: se custo direto não foi informado, estima piso preservando a margem sobre referência
    if cost_floor and cost_floor > 0:
        stop_loss = round(float(cost_floor) * (1.0 + margin / 100.0), 2)
    elif est > 0:
        stop_loss = round(est * (1.0 - max(0.05, (30.0 - margin) / 100.0)), 2)
        if stop_loss <= 0:
            stop_loss = round(est * 0.70, 2)
    else:
        stop_loss = 0.0

    reference = float(current_best_bid) if current_best_bid and current_best_bid > 0 else est
    if reference <= 0:
        return {
            "can_bid": False,
            "next_bid": 0.0,
            "stop_loss_floor": stop_loss,
            "mode": mode,
            "reason": "Informe o valor de referência ou o melhor lance atual para calcular.",
        }

    step = float(decrement_fixed) if decrement_fixed and decrement_fixed > 0 else round(reference * (float(decrement_pct or 0.5) / 100.0), 2)
    step = max(0.01, step)
    candidate = round(reference - step, 2)

    if stop_loss > 0 and candidate < stop_loss:
        return {
            "can_bid": False,
            "next_bid": stop_loss,
            "stop_loss_floor": stop_loss,
            "decrement_applied": step,
            "mode": mode,
            "reason": f"TRAVA STOP-LOSS ATIVADA: lance calculado (R$ {candidate:,.2f}) ficaria abaixo do piso seguro (R$ {stop_loss:,.2f}).",
        }

    discount_pct = round(((est - candidate) / est) * 100, 2) if est > 0 else 0.0
    return {
        "can_bid": True,
        "next_bid": candidate,
        "stop_loss_floor": stop_loss,
        "decrement_applied": step,
        "discount_vs_estimated_pct": discount_pct,
        "mode": mode,
        "reason": f"Lance recomendado ({mode}): R$ {candidate:,.2f} (acima do stop-loss de R$ {stop_loss:,.2f}).",
    }
