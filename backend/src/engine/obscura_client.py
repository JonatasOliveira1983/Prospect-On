"""
Obscura Client — Motor Headless JS Leve em Rust (h4ckf0r0day/obscura, ~30MB RAM).

Usado como motor complementar de renderização JavaScript para portais públicos
que não oferecem API REST JSON aberta (ex.: DOU dinâmico, Sistema S / SEBRAE,
páginas de editais SPA), mantendo PNCP/PCP/Compras.gov.br em HTTP direto.

Suporta Linux (Render Free via binário `no-render`), Windows (local) e macOS,
com fallback automático e seguro quando o binário não estiver presente.
"""

from __future__ import annotations

import asyncio
import json
import os
import shutil
import socket
import subprocess
import sys
import tarfile
import threading
import time
from pathlib import Path
from typing import Any, Dict, Optional

import httpx

from src.utils.logger import logger

OBSCURA_VERSION = os.environ.get("OBSCURA_VERSION", "v0.2.9")
DEFAULT_WIN_OBSCURA_PATH = r"C:\Users\jonat\Desktop\Sistemas 2026\1 - BASE Technológica\tools\obscura\obscura.exe"
LINUX_TMP_BIN = Path("/tmp/obscura_bin/obscura")
LOCAL_BIN_DIR = Path(__file__).resolve().parents[2] / "bin"
CDP_PORT = 9222

_BOOTSTRAP_LOCK = threading.Lock()
_BOOTSTRAP_STARTED = False
_ASYNC_SEMAPHORE: Optional[asyncio.Semaphore] = None


def _get_async_semaphore() -> asyncio.Semaphore:
    global _ASYNC_SEMAPHORE
    if _ASYNC_SEMAPHORE is None:
        # Limita a 2 instâncias simultâneas (~60MB RAM max) para caber no Render Free (512MB)
        _ASYNC_SEMAPHORE = asyncio.Semaphore(2)
    return _ASYNC_SEMAPHORE


def discover_obscura_binary(explicit_path: Optional[str] = None) -> str:
    """Localiza o binário do Obscura em ordem de prioridade (env -> backend/bin -> /tmp -> PATH -> legado)."""
    candidates = []
    if explicit_path:
        candidates.append(explicit_path)
    env_path = (os.environ.get("OBSCURA_BIN_PATH") or "").strip()
    if env_path:
        candidates.append(env_path)

    bin_name = "obscura.exe" if sys.platform == "win32" else "obscura"
    candidates.append(str(LOCAL_BIN_DIR / bin_name))
    if sys.platform.startswith("linux"):
        candidates.append(str(LINUX_TMP_BIN))

    in_path = shutil.which("obscura")
    if in_path:
        candidates.append(in_path)

    if sys.platform == "win32":
        candidates.append(DEFAULT_WIN_OBSCURA_PATH)

    for c in candidates:
        if c and os.path.isfile(c):
            return c
    return ""


def _bootstrap_linux_binary_sync() -> str:
    """Baixa o binário Linux `no-render` (~44MB) em /tmp/obscura_bin no Render se ainda não existir."""
    if not sys.platform.startswith("linux"):
        return ""
    if LINUX_TMP_BIN.is_file():
        return str(LINUX_TMP_BIN)

    import platform
    arch = platform.machine().lower()
    if arch in ("x86_64", "amd64"):
        asset = "obscura-x86_64-linux-no-render.tar.gz"
    elif arch in ("aarch64", "arm64"):
        asset = "obscura-aarch64-linux-no-render.tar.gz"
    else:
        return ""

    url = f"https://github.com/h4ckf0r0day/obscura/releases/download/{OBSCURA_VERSION}/{asset}"
    target_dir = LINUX_TMP_BIN.parent
    tmp_tgz = target_dir / asset
    try:
        target_dir.mkdir(parents=True, exist_ok=True)
        logger.info(f"ObscuraClient: Baixando binário Linux {OBSCURA_VERSION} ({asset})...")
        with httpx.stream("GET", url, follow_redirects=True, timeout=45.0) as resp:
            if resp.status_code != 200:
                logger.warning(f"ObscuraClient: Download HTTP {resp.status_code}")
                return ""
            with open(tmp_tgz, "wb") as f:
                for chunk in resp.iter_bytes(chunk_size=131072):
                    f.write(chunk)
        with tarfile.open(tmp_tgz, "r:gz") as tar:
            for member in tar.getmembers():
                if member.isfile() and os.path.basename(member.name) == "obscura":
                    src = tar.extractfile(member)
                    if src is not None:
                        with open(LINUX_TMP_BIN, "wb") as out_f:
                            shutil.copyfileobj(src, out_f)
                        os.chmod(LINUX_TMP_BIN, 0o755)
                        break
        try:
            tmp_tgz.unlink(missing_ok=True)
        except Exception:
            pass
        if LINUX_TMP_BIN.is_file():
            logger.info(f"ObscuraClient: Binário Linux pronto em {LINUX_TMP_BIN}")
            return str(LINUX_TMP_BIN)
    except Exception as exc:
        logger.warning(f"ObscuraClient: Bootstrap Linux falhou (seguindo em HTTP padrão): {exc}")
    return ""


def start_linux_bootstrap_background() -> None:
    """Inicia download não-bloqueante do binário Obscura no Linux (Render) em thread daemon."""
    global _BOOTSTRAP_STARTED
    if not sys.platform.startswith("linux"):
        return
    if os.environ.get("ENABLE_OBSCURA", "true").strip().lower() in ("0", "false", "no"):
        return
    if discover_obscura_binary():
        return
    with _BOOTSTRAP_LOCK:
        if _BOOTSTRAP_STARTED:
            return
        _BOOTSTRAP_STARTED = True
        t = threading.Thread(target=_bootstrap_linux_binary_sync, name="obscura-bootstrap", daemon=True)
        t.start()


class ObscuraClient:
    _instance = None
    _cdp_process = None

    def __new__(cls, *args, **kwargs):
        if not cls._instance:
            cls._instance = super(ObscuraClient, cls).__new__(cls)
        return cls._instance

    def __init__(self, binary_path: Optional[str] = None, port: int = CDP_PORT):
        self._explicit_path = binary_path
        self.binary_path = discover_obscura_binary(binary_path)
        self.port = port

    def resolve_binary(self) -> str:
        if self.binary_path and os.path.isfile(self.binary_path):
            return self.binary_path
        self.binary_path = discover_obscura_binary(self._explicit_path)
        return self.binary_path

    def is_available(self) -> bool:
        return bool(self.resolve_binary())

    def get_status(self) -> Dict[str, Any]:
        bin_path = self.resolve_binary()
        return {
            "available": bool(bin_path),
            "binary_path": bin_path or "",
            "platform": sys.platform,
            "version_target": OBSCURA_VERSION,
            "bootstrap_started": _BOOTSTRAP_STARTED,
        }

    def is_cdp_running(self) -> bool:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.settimeout(0.5)
            return s.connect_ex(("127.0.0.1", self.port)) == 0

    def start_cdp_server(self) -> bool:
        if self.is_cdp_running():
            return True
        bin_path = self.resolve_binary()
        if not bin_path:
            logger.error("ObscuraClient: Impossível iniciar CDP. Binário ausente.")
            return False

        cmd = [bin_path, "serve", "--port", str(self.port)]
        try:
            ObscuraClient._cdp_process = subprocess.Popen(
                cmd,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                creationflags=subprocess.CREATE_NO_WINDOW if sys.platform == "win32" else 0,
            )
            for _ in range(10):
                time.sleep(0.3)
                if self.is_cdp_running():
                    logger.info(f"ObscuraClient: CDP Server ativo em http://127.0.0.1:{self.port}")
                    return True
            return self.is_cdp_running()
        except Exception as e:
            logger.error(f"ObscuraClient: Erro ao iniciar CDP server: {e}")
            return False

    def fetch(self, url: str, dump_type: str = "text", timeout: int = 20, wait: Optional[int] = 2) -> str:
        """Executa fetch síncrono renderizando JS via Obscura Rust."""
        bin_path = self.resolve_binary()
        if not bin_path:
            return ""

        cmd = [bin_path, "fetch", url, "--dump", dump_type, "--timeout", str(timeout)]
        if wait:
            cmd.extend(["--wait", str(wait)])

        try:
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                timeout=timeout + 5,
            )
            return result.stdout or ""
        except subprocess.TimeoutExpired:
            logger.warning(f"ObscuraClient: Timeout ao acessar {url[:90]}")
            return ""
        except Exception as e:
            logger.warning(f"ObscuraClient: Erro ao executar fetch: {e}")
            return ""

    async def fetch_async(
        self,
        url: str,
        dump_type: str = "html",
        timeout: int = 12,
        wait: Optional[int] = 2,
    ) -> str:
        """Executa renderização JS assíncrona via Obscura sem travar o event loop do FastAPI."""
        bin_path = self.resolve_binary()
        if not bin_path:
            return ""

        cmd = [bin_path, "fetch", url, "--dump", dump_type, "--timeout", str(timeout)]
        if wait:
            cmd.extend(["--wait", str(wait)])

        sem = _get_async_semaphore()
        async with sem:
            proc = None
            try:
                proc = await asyncio.create_subprocess_exec(
                    *cmd,
                    stdout=asyncio.subprocess.PIPE,
                    stderr=asyncio.subprocess.PIPE,
                )
                stdout_b, _ = await asyncio.wait_for(proc.communicate(), timeout=timeout + 4)
                return (stdout_b or b"").decode("utf-8", errors="replace")
            except asyncio.TimeoutError:
                if proc is not None:
                    try:
                        proc.kill()
                    except Exception:
                        pass
                logger.warning(f"ObscuraClient async timeout ({timeout}s) -> {url[:90]}")
                return ""
            except Exception as exc:
                logger.warning(f"ObscuraClient async erro -> {exc}")
                return ""

    def fetch_json(self, url: str, timeout: int = 20) -> Optional[Any]:
        raw = self.fetch(url, dump_type="original", timeout=timeout, wait=None)
        if not raw:
            return None
        try:
            return json.loads(raw)
        except Exception:
            idx = raw.find("{")
            idx_arr = raw.find("[")
            start = min(i for i in [idx, idx_arr] if i >= 0) if (idx >= 0 or idx_arr >= 0) else -1
            if start >= 0:
                try:
                    return json.loads(raw[start:])
                except Exception:
                    return None
        return None

    def fetch_markdown(self, url: str, timeout: int = 20) -> str:
        return self.fetch(url, dump_type="markdown", timeout=timeout)

    def fetch_html(self, url: str, timeout: int = 20) -> str:
        return self.fetch(url, dump_type="html", timeout=timeout)
