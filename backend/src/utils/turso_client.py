"""
Turso (LibSQL Cloud) HTTP Pipeline Client para Python.
Permite que o Prospect-On use o mesmo Turso Cloud do 1Convite no Render/produção
via HTTPS, sem dependências de compilação C/Rust, mantendo 100% compatibilidade
com a interface sqlite3 (execute, fetchone, fetchall, context manager).
"""

import os
import httpx
from typing import Any, List, Optional, Tuple


class TursoCursor:
    def __init__(self, rows: List[Tuple[Any, ...]] = None, lastrowid: Optional[int] = None, rowcount: int = 0):
        self._rows = rows or []
        self._idx = 0
        self.lastrowid = lastrowid
        self.rowcount = rowcount

    def fetchone(self) -> Optional[Tuple[Any, ...]]:
        if self._idx < len(self._rows):
            row = self._rows[self._idx]
            self._idx += 1
            return row
        return None

    def fetchall(self) -> List[Tuple[Any, ...]]:
        res = self._rows[self._idx:]
        self._idx = len(self._rows)
        return res


class TursoConnection:
    def __init__(self, url: str, auth_token: str):
        http_url = url.strip()
        if http_url.startswith("libsql://"):
            http_url = "https://" + http_url[len("libsql://"):]
        self.endpoint = http_url.rstrip("/") + "/v2/pipeline"
        self.headers = {
            "Authorization": f"Bearer {auth_token.strip()}",
            "Content-Type": "application/json",
        }
        self._client = httpx.Client(timeout=20.0)

    def _encode_arg(self, val: Any) -> dict:
        if val is None:
            return {"type": "null"}
        if isinstance(val, bool):
            return {"type": "integer", "value": "1" if val else "0"}
        if isinstance(val, int):
            return {"type": "integer", "value": str(val)}
        if isinstance(val, float):
            return {"type": "float", "value": val}
        return {"type": "text", "value": str(val)}

    def _decode_cell(self, cell: dict) -> Any:
        t = cell.get("type")
        if t == "null":
            return None
        if t == "integer":
            return int(cell.get("value", 0))
        if t == "float":
            return float(cell.get("value", 0.0))
        return cell.get("value")

    def execute(self, query: str, params: Tuple[Any, ...] = ()) -> TursoCursor:
        stmt: dict = {"sql": query}
        if params:
            stmt["args"] = [self._encode_arg(p) for p in params]

        payload = {
            "requests": [
                {"type": "execute", "stmt": stmt},
                {"type": "close"},
            ]
        }
        resp = self._client.post(self.endpoint, headers=self.headers, json=payload)
        resp.raise_for_status()
        data = resp.json()

        results = data.get("results", [])
        if not results:
            return TursoCursor()

        first = results[0]
        if first.get("type") == "error":
            err_msg = first.get("error", {}).get("message", "Erro desconhecido no Turso")
            raise RuntimeError(f"Turso SQL Error: {err_msg}")

        res_obj = first.get("response", {}).get("result", {})
        raw_rows = res_obj.get("rows", [])
        rows = [tuple(self._decode_cell(c) for c in r) for r in raw_rows]
        lastrowid = res_obj.get("last_insert_rowid")
        if lastrowid is not None:
            try:
                lastrowid = int(lastrowid)
            except (TypeError, ValueError):
                pass
        rowcount = int(res_obj.get("affected_row_count", 0) or 0)
        return TursoCursor(rows=rows, lastrowid=lastrowid, rowcount=rowcount)

    def cursor(self) -> "TursoConnection":
        return self

    def commit(self):
        # Cada pipeline HTTP no Turso já é auto-commit
        pass

    def close(self):
        self._client.close()

    def __enter__(self) -> "TursoConnection":
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.close()


def is_turso_configured() -> bool:
    url = os.environ.get("TURSO_DATABASE_URL", "").strip()
    token = os.environ.get("TURSO_AUTH_TOKEN", "").strip()
    return bool(url and token and not url.startswith("sua_url"))
