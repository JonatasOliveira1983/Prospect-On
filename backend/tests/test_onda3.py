import os
import sys

BACKEND_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if BACKEND_DIR not in sys.path:
    sys.path.insert(0, BACKEND_DIR)

from src.engine.bidding_live_monitor import start_monitor_session, push_monitor_event, get_monitor_state
from src.engine.bid_strategy_engine import calculate_bid_plan


def test_live_monitor_session_and_urgent_alert():
    uid = 9991
    sess = start_monitor_session(uid, "PNCP-LIVE-1", "Prefeitura Teste", "05/2026", "Compras.gov")
    assert sess["status"] == "MONITORANDO"

    evt = push_monitor_event(uid, "PNCP-LIVE-1", "Pregoeiro", "Convocação de anexo para a empresa vencedora")
    assert evt["is_urgent"] is True

    state = get_monitor_state(uid, "PNCP-LIVE-1")
    assert state["urgent_count"] >= 1
    assert len(state["events"]) >= 2


def test_bid_strategy_stop_loss():
    ok_plan = calculate_bid_plan(
        estimated_value=100000.0,
        min_margin_pct=15.0,
        current_best_bid=95000.0,
        decrement_pct=1.0,
        cost_floor=70000.0,
    )
    assert ok_plan["can_bid"] is True
    assert ok_plan["next_bid"] == 94050.0
    assert ok_plan["stop_loss_floor"] == 80500.0

    blocked_plan = calculate_bid_plan(
        estimated_value=100000.0,
        min_margin_pct=15.0,
        current_best_bid=80600.0,
        decrement_pct=1.0,
        cost_floor=70000.0,
    )
    assert blocked_plan["can_bid"] is False
    assert blocked_plan["next_bid"] == 80500.0
    assert "STOP-LOSS" in blocked_plan["reason"]
