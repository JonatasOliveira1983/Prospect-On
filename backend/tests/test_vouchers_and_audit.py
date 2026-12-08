from datetime import datetime, timedelta
from src.utils.database import Database


def test_voucher_lifecycle_validation_and_limits(tmp_path):
    db = Database(db_path=str(tmp_path / "test_vouchers.db"))

    created = db.create_voucher(
        code="promo-7d",
        recipient_name="Empresa Teste",
        days_valid=7,
        max_uses=1,
        promo_copy="Teste 7 dias PNCP",
    )
    assert created["code"] == "PROMO-7D"
    assert created["days_valid"] == 7
    assert created["max_uses"] == 1

    valid_res = db.validate_voucher("promo-7d")
    assert valid_res["valid"] is True
    assert valid_res["voucher"]["code"] == "PROMO-7D"

    toggled = db.toggle_voucher_status("PROMO-7D")
    assert toggled is not None
    assert toggled["active"] in (0, False)

    paused_res = db.validate_voucher("PROMO-7D")
    assert paused_res["valid"] is False

    # Re-enable and exhaust uses via registration
    db.toggle_voucher_status("PROMO-7D")
    reg = db.register_user_with_voucher(
        email="licitante@empresa.com.br",
        password="Senha123!",
        name="Empresa Teste LTDA",
        voucher_code="PROMO-7D",
    )
    assert reg["plan_tier"] == "TRIAL_VOUCHER"
    assert reg["voucher_code"] == "PROMO-7D"
    assert reg["trial_expires_at"]

    expires_dt = datetime.fromisoformat(reg["trial_expires_at"])
    remaining = expires_dt - datetime.now()
    assert timedelta(days=6) <= remaining <= timedelta(days=7, minutes=5)

    exhausted_res = db.validate_voucher("PROMO-7D")
    assert exhausted_res["valid"] is False

    # Verify deletion
    assert db.delete_voucher("PROMO-7D") is True
    assert db.get_voucher("PROMO-7D") is None


def test_user_audit_telemetry_access_and_admin_overview(tmp_path):
    db = Database(db_path=str(tmp_path / "test_audit.db"))

    db.create_voucher(
        code="VIP7",
        recipient_name="Construtora Alpha",
        days_valid=7,
        max_uses=2,
    )
    user = db.register_user_with_voucher(
        email="alpha@construtora.com.br",
        password="InitialPassword1!",
        name="Construtora Alpha",
        phone="11999990000",
        document="12.345.678/0001-90",
        voucher_code="VIP7",
    )
    user_id = user["id"]

    # Record logins
    db.record_user_login(user_id=user_id, user_email=user["email"])
    db.record_user_login(user_id=user_id, user_email=user["email"])

    # Update profile with a new password
    updated = db.update_user_profile(
        user_id=user_id,
        name="Construtora Alpha SA",
        phone="11988887777",
        document="12.345.678/0001-90",
        password="NewPassword2!",
    )
    assert updated is True

    # Extend access by 7 days and block user
    extended = db.admin_update_user_access(user_id=user_id, extend_days=7)
    assert extended is not None
    blocked = db.admin_update_user_access(user_id=user_id, blocked=True)
    assert blocked is not None
    assert blocked["blocked"] in (1, True)

    logs = db.get_user_activity_logs(user_id=user_id, limit=20)
    actions = [entry["event_type"] for entry in logs]
    assert "PASSWORD_CHANGED" in actions

    overview = db.get_admin_overview()
    assert "vouchers" in overview
    assert "recent_activity" in overview
    target = next(u for u in overview["users"] if u["id"] == user_id)
    assert target["voucher_code"] == "VIP7"
    assert target["plan_tier"] == "TRIAL_VOUCHER"
    assert target["login_count"] == 3
    assert target["last_login_at"]
    assert target["password_changed_at"]
    assert target["blocked"] in (1, True)
    assert target["days_remaining"] >= 13
