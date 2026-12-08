"""
Bidding Live Monitor (Onda 3) — Monitoramento leve de sessões e alertas de chat do pregão.
Compatível com Render Free (sem Playwright em produção); recebe eventos públicos ou via Conector Chrome.
"""

from datetime import datetime
from typing import Any, Dict, List, Optional

# Armazenamento em memória por usuário (leve e rápido para sessões ativas)
_MONITOR_SESSIONS: Dict[int, Dict[str, Dict[str, Any]]] = {}
_MONITOR_EVENTS: Dict[int, List[Dict[str, Any]]] = {}

URGENT_KEYWORDS = [
    "convoc", "anexo", "habilit", "lance", "desempate", "intencao", "intenção",
    "recurso", "prazo", "suspens", "reabertura", "chat", "manifest",
]


def start_monitor_session(
    user_id: int,
    pncp_id: str,
    orgao: str = "",
    edital_number: str = "",
    portal: str = "Compras.gov / PNCP",
) -> Dict[str, Any]:
    sessions = _MONITOR_SESSIONS.setdefault(user_id, {})
    session = {
        "pncp_id": pncp_id,
        "orgao": orgao,
        "edital_number": edital_number,
        "portal": portal,
        "status": "MONITORANDO",
        "started_at": datetime.now().isoformat(),
    }
    sessions[pncp_id] = session
    push_monitor_event(
        user_id=user_id,
        pncp_id=pncp_id,
        sender="Sistema Prospect-On",
        message=f"Monitoramento iniciado para {orgao or pncp_id} ({portal}).",
        is_urgent=False,
    )
    return session


def push_monitor_event(
    user_id: int,
    pncp_id: str,
    sender: str,
    message: str,
    is_urgent: Optional[bool] = None,
) -> Dict[str, Any]:
    events = _MONITOR_EVENTS.setdefault(user_id, [])
    msg_lower = (message or "").lower()
    urgent_flag = is_urgent if is_urgent is not None else any(k in msg_lower for k in URGENT_KEYWORDS)

    evt = {
        "id": len(events) + 1,
        "pncp_id": pncp_id,
        "sender": sender or "Pregoeiro",
        "message": message,
        "is_urgent": bool(urgent_flag),
        "timestamp": datetime.now().strftime("%d/%m/%Y %H:%M:%S"),
    }
    events.insert(0, evt)
    if len(events) > 100:
        del events[100:]
    return evt


def get_monitor_state(user_id: int, pncp_id: Optional[str] = None) -> Dict[str, Any]:
    sessions = list((_MONITOR_SESSIONS.get(user_id) or {}).values())
    events = _MONITOR_EVENTS.get(user_id) or []
    if pncp_id:
        events = [e for e in events if e.get("pncp_id") == pncp_id]
    return {
        "active_sessions": sessions,
        "events": events[:50],
        "urgent_count": sum(1 for e in events if e.get("is_urgent")),
    }
