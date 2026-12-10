"""
Turso (LibSQL Cloud) HTTP Pipeline Client para Python.
Permite que o Prospect-On use o mesmo Turso Cloud do 1Convite no Render/produção
via HTTPS, sem dependências de compilação C/Rust, mantendo 100% compatibilidade
com a interface sqlite3 (execute, fetchone, fetchall, context manager).
"""

import os
import threading
import httpx
from typing import Any, List, Optional, Tuple

# Pool HTTP Keep-Alive compartilhado entre todas as conexões Turso (elimina handshakes TLS repetidos)
_HTTP_CLIENT_LOCK = threading.Lock()
_SHARED_HTTP_CLIENT: Optional[httpx.Client] = None


def _get_shared_http_client() -> httpx.Client:
    global _SHARED_HTTP_CLIENT
    if _SHARED_HTTP_CLIENT is None or _SHARED_HTTP_CLIENT.is_closed:
        with _HTTP_CLIENT_LOCK:
            if _SHARED_HTTP_CLIENT is None or _SHARED_HTTP_CLIENT.is_closed:
                _SHARED_HTTP_CLIENT = httpx.Client(
                    timeout=20.0,
                    limits=httpx.Limits(
                        max_keepalive_connections=20,
                        max_connections=40,
                        keepalive_expiry=60.0,
                    ),
                )
    return _SHARED_HTTP_CLIENT


class TursoRow:
    """Compatível com sqlite3.Row: suporta dict(row), row['col'], row[0], len(row) e desempacotamento."""

    def __init__(self, columns: List[str], values: Tuple[Any, ...]):
        self._columns = list(columns)
        self._values = tuple(values)
        self._map = {col: val for col, val in zip(self._columns, self._values)}

    def keys(self) -> List[str]:
        return list(self._columns)

    def get(self, key: str, default: Any = None) -> Any:
        return self._map.get(key, default)

    def __getitem__(self, key: Any) -> Any:
        if isinstance(key, str):
            return self._map[key]
        return self._values[key]

    def __iter__(self):
        return iter(self._values)

    def __len__(self) -> int:
        return len(self._values)

    def __repr__(self) -> str:
        return f"TursoRow({self._map!r})"


class TursoCursor:
    def __init__(
        self,
        rows: Optional[List[Any]] = None,
        lastrowid: Optional[int] = None,
        rowcount: int = 0,
        description: Optional[List[Tuple[Any, ...]]] = None,
    ):
        self._rows = rows or []
        self._idx = 0
        self.lastrowid = lastrowid
        self.rowcount = rowcount
        self.description = description

    def fetchone(self) -> Optional[Any]:
        if self._idx < len(self._rows):
            row = self._rows[self._idx]
            self._idx += 1
            return row
        return None

    def fetchall(self) -> List[Any]:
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
        self._client = _get_shared_http_client()
        self.row_factory: Any = None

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
        return self._parse_result_item(first)

    def _parse_result_item(self, item: dict) -> TursoCursor:
        if item.get("type") == "error":
            err_msg = item.get("error", {}).get("message", "Erro desconhecido no Turso")
            raise RuntimeError(f"Turso SQL Error: {err_msg}")

        res_obj = item.get("response", {}).get("result", {})
        cols = [str(c.get("name") or f"col_{i}") for i, c in enumerate(res_obj.get("cols", []))]
        description = [(name, None, None, None, None, None, None) for name in cols] if cols else None
        raw_rows = res_obj.get("rows", [])
        decoded = [tuple(self._decode_cell(c) for c in r) for r in raw_rows]
        if self.row_factory is not None:
            rows: List[Any] = [TursoRow(cols, r) for r in decoded]
        else:
            rows = decoded
        lastrowid = res_obj.get("last_insert_rowid")
        if lastrowid is not None:
            try:
                lastrowid = int(lastrowid)
            except (TypeError, ValueError):
                pass
        rowcount = int(res_obj.get("affected_row_count", 0) or 0)
        return TursoCursor(rows=rows, lastrowid=lastrowid, rowcount=rowcount, description=description)

    def execute_batch(self, statements: List[Tuple[str, Tuple[Any, ...]]]) -> List[TursoCursor]:
        """Executa múltiplas queries em 1 único round-trip HTTP /v2/pipeline no Turso."""
        if not statements:
            return []
        reqs: List[dict] = []
        for query, params in statements:
            stmt: dict = {"sql": query}
            if params:
                stmt["args"] = [self._encode_arg(p) for p in params]
            reqs.append({"type": "execute", "stmt": stmt})
        reqs.append({"type": "close"})

        resp = self._client.post(self.endpoint, headers=self.headers, json={"requests": reqs})
        resp.raise_for_status()
        data = resp.json()
        results = data.get("results", [])
        out: List[TursoCursor] = []
        for idx in range(len(statements)):
            if idx < len(results):
                out.append(self._parse_result_item(results[idx]))
            else:
                out.append(TursoCursor())
        return out

    def cursor(self) -> "TursoConnection":
        return self

    def commit(self):
        # Cada pipeline HTTP no Turso já é auto-commit
        pass

    def close(self):
        # Mantém o pool HTTP Keep-Alive aberto para reutilização em sub-milissegundos
        pass

    def __enter__(self) -> "TursoConnection":
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.close()


def is_turso_configured() -> bool:
    url = os.environ.get("TURSO_DATABASE_URL", "").strip()
    token = os.environ.get("TURSO_AUTH_TOKEN", "").strip()
    return bool(url and token and not url.startswith("sua_url"))
