import os
import re
import sys
from fastapi.testclient import TestClient

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))


def test_forgot_and_reset_password_end_to_end(tmp_path, monkeypatch):
    import api as api_mod
    from src.utils.database import Database
    from src.engine import email_funnel_service

    db_file = str(tmp_path / "reset_test.db")
    monkeypatch.setenv("PROSPECTON_DB_PATH", db_file)
    monkeypatch.delenv("TURSO_DATABASE_URL", raising=False)
    monkeypatch.delenv("TURSO_AUTH_TOKEN", raising=False)
    monkeypatch.delenv("DATABASE_URL", raising=False)

    test_db = Database(db_path=db_file)
    monkeypatch.setattr(api_mod, "db", test_db)

    uid = test_db.create_user(
        "cliente@teste.com",
        api_mod._hash_password("SenhaAntiga123"),
        "Cliente Teste",
        "user",
        "11999990000",
        "",
    )
    assert uid

    sent_emails = []

    def _fake_send_email(**kwargs):
        sent_emails.append(kwargs)
        return {"success": True, "resend_id": "re_test_123"}

    monkeypatch.setattr(email_funnel_service, "send_transactional_email", _fake_send_email)

    client = TestClient(api_mod.app)

    # 1. E-mail inexistente retorna sucesso genérico (sem enumerar usuários)
    r_unknown = client.post("/api/auth/forgot-password", json={"email": "naoexiste@teste.com"})
    assert r_unknown.status_code == 200
    assert len(sent_emails) == 0

    # 2. E-mail existente envia código de 6 dígitos
    r_req = client.post("/api/auth/forgot-password", json={"email": "cliente@teste.com"})
    assert r_req.status_code == 200
    assert len(sent_emails) == 1
    m_code = re.search(r"\b(\d{6})\b", sent_emails[0]["body_text"])
    assert m_code is not None
    code = m_code.group(1)

    # 3. Código errado é rejeitado
    r_bad = client.post(
        "/api/auth/reset-password",
        json={"email": "cliente@teste.com", "code": "000000", "new_password": "NovaSenha999"},
    )
    assert r_bad.status_code == 400

    # 4. Código válido redefine a senha
    r_ok = client.post(
        "/api/auth/reset-password",
        json={"email": "cliente@teste.com", "code": code, "new_password": "NovaSenha999"},
    )
    assert r_ok.status_code == 200

    # 5. Reuso do mesmo código falha
    r_reuse = client.post(
        "/api/auth/reset-password",
        json={"email": "cliente@teste.com", "code": code, "new_password": "OutraSenha888"},
    )
    assert r_reuse.status_code == 400

    # 6. Login funciona com a nova senha e falha com a antiga
    r_login_old = client.post(
        "/api/auth/login",
        json={"email": "cliente@teste.com", "password": "SenhaAntiga123"},
    )
    assert r_login_old.status_code == 401

    r_login_new = client.post(
        "/api/auth/login",
        json={"email": "cliente@teste.com", "password": "NovaSenha999"},
    )
    assert r_login_new.status_code == 200


def test_admin_reset_password_with_email(tmp_path, monkeypatch):
    import api as api_mod
    from src.utils.database import Database
    from src.engine import email_funnel_service

    db_file = str(tmp_path / "admin_reset_test.db")
    monkeypatch.setenv("PROSPECTON_DB_PATH", db_file)
    monkeypatch.delenv("TURSO_DATABASE_URL", raising=False)
    monkeypatch.delenv("TURSO_AUTH_TOKEN", raising=False)
    monkeypatch.delenv("DATABASE_URL", raising=False)

    test_db = Database(db_path=db_file)
    monkeypatch.setattr(api_mod, "db", test_db)

    existing_admin = test_db.get_user_by_email("jonatasprojetos2013@gmail.com")
    admin_id = (
        existing_admin["id"]
        if existing_admin
        else test_db.create_user(
            "jonatasprojetos2013@gmail.com",
            api_mod._hash_password("AdminPass123"),
            "Jonatas",
            "admin",
            "",
            "",
        )
    )
    target_id = test_db.create_user(
        "rico@teste.com",
        api_mod._hash_password("OldPass123"),
        "Rico",
        "user",
        "11988887777",
        "",
    )

    sent = []

    def _fake_send(**kwargs):
        sent.append(kwargs)
        return {"success": True, "resend_id": "re_admin_1"}

    monkeypatch.setattr(email_funnel_service, "send_transactional_email", _fake_send)

    client = TestClient(api_mod.app)
    r = client.put(
        f"/api/admin/users/{target_id}/password",
        headers={"X-User-Id": str(admin_id)},
        json={"password": "Pr0sp-Ab12Cd", "send_email": True},
    )
    assert r.status_code == 200
    body = r.json()
    assert body["success"] is True
    assert body["email_sent"] is True
    assert len(sent) == 1
    assert "Pr0sp-Ab12Cd" in sent[0]["body_text"]

    r_login = client.post(
        "/api/auth/login",
        json={"email": "rico@teste.com", "password": "Pr0sp-Ab12Cd"},
    )
    assert r_login.status_code == 200
