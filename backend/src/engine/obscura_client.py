"""
Obscura Client — Motor Oficial de Automação, Scraping Stealth e CDP em Rust.

Regra Fundamental: Ativo em todo o sistema a todo momento.
Utiliza o binário nativo obscura.exe da Base Tecnológica para contornar
Cloudflare, Akamai e proteções anti-bot, extraindo dados factuais sem mocks.
"""

import os
import sys
import subprocess
import json
import time
import socket
from typing import Optional, Dict, Any, List
from src.utils.logger import logger

DEFAULT_OBSCURA_PATH = r"C:\Users\jonat\Desktop\Sistemas 2026\1 - BASE Technológica\tools\obscura\obscura.exe"
CDP_PORT = 9222

class ObscuraClient:
    _instance = None
    _cdp_process = None

    def __new__(cls, *args, **kwargs):
        if not cls._instance:
            cls._instance = super(ObscuraClient, cls).__new__(cls)
        return cls._instance

    def __init__(self, binary_path: str = DEFAULT_OBSCURA_PATH, port: int = CDP_PORT):
        self.binary_path = binary_path
        self.port = port
        if not os.path.exists(self.binary_path):
            logger.warning(f"ObscuraClient: Binário não encontrado em {self.binary_path}")

    def is_available(self) -> bool:
        return os.path.exists(self.binary_path)

    def is_cdp_running(self) -> bool:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.settimeout(0.5)
            return s.connect_ex(('127.0.0.1', self.port)) == 0

    def start_cdp_server(self) -> bool:
        if self.is_cdp_running():
            return True
        if not self.is_available():
            logger.error("ObscuraClient: Impossível iniciar CDP. Binário ausente.")
            return False

        cmd = [
            self.binary_path,
            "serve",
            "--port", str(self.port),
            "--stealth",
            "--allow-private-network"
        ]
        try:
            ObscuraClient._cdp_process = subprocess.Popen(
                cmd,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                creationflags=subprocess.CREATE_NO_WINDOW if sys.platform == "win32" else 0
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

    def fetch(self, url: str, dump_type: str = "text", timeout: int = 30, wait: Optional[int] = 2) -> str:
        """
        Executa um fetch stealth usando o motor Obscura em Rust.
        dump_type: 'text' | 'markdown' | 'html' | 'links' | 'original'
        """
        if not self.is_available():
            raise FileNotFoundError(f"Obscura binary not found: {self.binary_path}")

        cmd = [
            self.binary_path,
            "fetch",
            url,
            "--stealth",
            "--allow-private-network",
            "--dump", dump_type,
            "--timeout", str(timeout)
        ]
        if wait:
            cmd.extend(["--wait", str(wait)])

        try:
            logger.debug(f"Obscura: Executando fetch stealth ({dump_type}) -> {url[:80]}...")
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                timeout=timeout + 10
            )
            return result.stdout
        except subprocess.TimeoutExpired:
            logger.error(f"ObscuraClient: Timeout ao acessar {url}")
            return ""
        except Exception as e:
            logger.error(f"ObscuraClient: Erro ao executar fetch: {e}")
            return ""

    def fetch_json(self, url: str, timeout: int = 30) -> Optional[Any]:
        """Extrai payload JSON bruto usando bypass de TLS do Obscura."""
        raw = self.fetch(url, dump_type="original", timeout=timeout, wait=None)
        if not raw:
            return None
        try:
            return json.loads(raw)
        except Exception:
            try:
                # Caso haja headers antes do body
                idx = raw.find("{")
                idx_arr = raw.find("[")
                start = min(i for i in [idx, idx_arr] if i >= 0) if (idx >= 0 or idx_arr >= 0) else -1
                if start >= 0:
                    return json.loads(raw[start:])
            except Exception as e:
                logger.error(f"ObscuraClient: Falha ao decodificar JSON de {url}: {e}")
        return None

    def fetch_markdown(self, url: str, timeout: int = 30) -> str:
        return self.fetch(url, dump_type="markdown", timeout=timeout)

    def fetch_html(self, url: str, timeout: int = 30) -> str:
        return self.fetch(url, dump_type="html", timeout=timeout)
