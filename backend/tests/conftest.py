import os
import shutil
import tempfile
from pathlib import Path

# Garante que a suíte nunca grave no banco real ou em bancos cloud.
# O conftest é carregado pelo pytest antes dos módulos de teste importarem a API.
_TEST_DB_DIR = Path(tempfile.mkdtemp(prefix="prospecton-tests-"))
os.environ["PROSPECTON_DB_PATH"] = str(_TEST_DB_DIR / "prospecton.db")
os.environ.pop("DATABASE_URL", None)
os.environ["TURSO_DATABASE_URL"] = ""
os.environ["TURSO_AUTH_TOKEN"] = ""


def pytest_sessionfinish(session, exitstatus):
    shutil.rmtree(_TEST_DB_DIR, ignore_errors=True)
