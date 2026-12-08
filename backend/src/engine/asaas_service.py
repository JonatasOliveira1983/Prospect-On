"""
Serviço de Integração Asaas v3 (Checkout, Assinaturas Recorrentes, Pix QR Code e Webhook)
Planos oficiais Prospect-On (Cenário A):
- Essencial: R$ 147/mês (Anual: R$ 117/mês = R$ 1.404/ano)
- Profissional: R$ 297/mês (Anual: R$ 247/mês = R$ 2.964/ano)
- Enterprise: R$ 597/mês (Anual: R$ 497/mês = R$ 5.964/ano)
"""

import os
import re
from datetime import datetime, timezone
from typing import Any, Dict, Optional
import httpx

from src.utils.logger import logger

ASAAS_PLANS: Dict[str, Dict[str, Any]] = {
    "essencial": {
        "id": "essencial",
        "name": "Essencial",
        "monthly_price": 147.0,
        "yearly_monthly_equiv": 117.0,
        "yearly_total": 1404.0,
        "max_companies": 1,
        "subtitle": "Para ME e EPP que estão estruturando a participação no PNCP.",
    },
    "profissional": {
        "id": "profissional",
        "name": "Profissional",
        "monthly_price": 297.0,
        "yearly_monthly_equiv": 247.0,
        "yearly_total": 2964.0,
        "max_companies": 5,
        "subtitle": "Para empresas que disputam pregões e dispensas toda semana.",
    },
    "enterprise": {
        "id": "enterprise",
        "name": "Enterprise",
        "monthly_price": 597.0,
        "yearly_monthly_equiv": 497.0,
        "yearly_total": 5964.0,
        "max_companies": 999,
        "subtitle": "Para assessorias de licitação, consórcios e grupos econômicos.",
    },
}


def _asaas_base_url() -> str:
    env = (os.environ.get("ASAAS_ENV") or "production").strip().lower()
    if env == "sandbox":
        return "https://sandbox.asaas.com/api/v3"
    return "https://api.asaas.com/v3"


def _asaas_headers() -> Dict[str, str]:
    api_key = (os.environ.get("ASAAS_API_KEY") or "").strip()
    if not api_key:
        raise RuntimeError("ASAAS_API_KEY não configurada no servidor.")
    return {
        "access_token": api_key,
        "Content-Type": "application/json",
        "User-Agent": "Prospect-On/7.1",
    }


def _clean_digits(val: str) -> str:
    return re.sub(r"\D", "", val or "")


def get_plans_catalog() -> list[Dict[str, Any]]:
    return list(ASAAS_PLANS.values())


def create_asaas_subscription_checkout(
    plan_id: str,
    cycle: str,
    billing_type: str,
    name: str,
    email: str,
    cpf_cnpj: str,
    phone: str = "",
) -> Dict[str, Any]:
    plan_key = (plan_id or "").strip().lower()
    if plan_key not in ASAAS_PLANS:
        raise ValueError(f"Plano inválido: {plan_id}")

    plan = ASAAS_PLANS[plan_key]
    cycle_norm = "YEARLY" if (cycle or "").strip().upper() in ("YEARLY", "ANUAL", "ANNUAL") else "MONTHLY"
    value = plan["yearly_total"] if cycle_norm == "YEARLY" else plan["monthly_price"]

    btype = (billing_type or "UNDEFINED").strip().upper()
    if btype not in ("PIX", "CREDIT_CARD", "BOLETO", "UNDEFINED"):
        btype = "UNDEFINED"

    clean_doc = _clean_digits(cpf_cnpj)
    if len(clean_doc) not in (11, 14):
        raise ValueError("Informe um CPF (11 dígitos) ou CNPJ (14 dígitos) válido.")

    clean_phone = _clean_digits(phone)
    clean_email = (email or "").strip().lower()
    clean_name = (name or "").strip() or clean_email.split("@")[0]

    base = _asaas_base_url()
    headers = _asaas_headers()

    with httpx.Client(timeout=25.0) as client:
        # 1. Buscar ou criar cliente no Asaas
        customer_id: Optional[str] = None
        r_find = client.get(f"{base}/customers", params={"cpfCnpj": clean_doc}, headers=headers)
        if r_find.status_code == 200:
            items = r_find.json().get("data") or []
            if items:
                customer_id = items[0].get("id")

        if not customer_id:
            cust_payload: Dict[str, Any] = {
                "name": clean_name,
                "email": clean_email,
                "cpfCnpj": clean_doc,
                "notificationDisabled": False,
            }
            if len(clean_phone) >= 10:
                cust_payload["mobilePhone"] = clean_phone
            r_create = client.post(f"{base}/customers", json=cust_payload, headers=headers)
            if r_create.status_code not in (200, 201):
                err_body = r_create.json() if r_create.headers.get("content-type", "").startswith("application/json") else {"raw": r_create.text}
                err_msg = (err_body.get("errors") or [{}])[0].get("description") if isinstance(err_body, dict) and err_body.get("errors") else str(err_body)
                raise RuntimeError(f"Erro ao cadastrar cliente no Asaas: {err_msg}")
            customer_id = r_create.json().get("id")

        # 2. Criar assinatura recorrente
        today_str = datetime.now(timezone.utc).strftime("%Y-%m-%d")
        cycle_label = "Anual" if cycle_norm == "YEARLY" else "Mensal"
        ext_ref = f"prospecton:{plan_key}:{cycle_norm}:{clean_email}"

        sub_payload = {
            "customer": customer_id,
            "billingType": btype,
            "value": value,
            "nextDueDate": today_str,
            "cycle": cycle_norm,
            "description": f"Prospect-On — Plano {plan['name']} ({cycle_label})",
            "externalReference": ext_ref,
        }
        r_sub = client.post(f"{base}/subscriptions", json=sub_payload, headers=headers)
        if r_sub.status_code not in (200, 201):
            err_body = r_sub.json() if r_sub.headers.get("content-type", "").startswith("application/json") else {"raw": r_sub.text}
            err_msg = (err_body.get("errors") or [{}])[0].get("description") if isinstance(err_body, dict) and err_body.get("errors") else str(err_body)
            raise RuntimeError(f"Erro ao criar assinatura no Asaas: {err_msg}")

        sub_data = r_sub.json()
        sub_id = sub_data.get("id")

        # 3. Buscar a primeira cobrança da assinatura para obter invoiceUrl / Pix QR Code
        payment_id = None
        invoice_url = None
        bank_slip_url = None
        payment_status = "PENDING"
        pix_qr_code = None
        pix_copy_paste = None

        r_pay = client.get(f"{base}/subscriptions/{sub_id}/payments", params={"limit": 1}, headers=headers)
        if r_pay.status_code == 200:
            pays = r_pay.json().get("data") or []
            if pays:
                p0 = pays[0]
                payment_id = p0.get("id")
                invoice_url = p0.get("invoiceUrl")
                bank_slip_url = p0.get("bankSlipUrl")
                payment_status = p0.get("status") or "PENDING"

                if payment_id and btype in ("PIX", "UNDEFINED"):
                    r_pix = client.get(f"{base}/payments/{payment_id}/pixQrCode", headers=headers)
                    if r_pix.status_code == 200:
                        pix_data = r_pix.json()
                        pix_qr_code = pix_data.get("encodedImage")
                        pix_copy_paste = pix_data.get("payload")

        logger.info(
            f"Asaas: Assinatura criada sub={sub_id} pay={payment_id} plan={plan_key} cycle={cycle_norm} value={value}"
        )

        return {
            "success": True,
            "customer_id": customer_id,
            "subscription_id": sub_id,
            "payment_id": payment_id,
            "invoice_url": invoice_url,
            "bank_slip_url": bank_slip_url,
            "pix_qr_code": pix_qr_code,
            "pix_copy_paste": pix_copy_paste,
            "status": payment_status,
            "plan": plan,
            "cycle": cycle_norm,
            "value": value,
            "billing_type": btype,
        }


def get_asaas_payment_status(payment_id: str) -> Dict[str, Any]:
    base = _asaas_base_url()
    headers = _asaas_headers()
    with httpx.Client(timeout=15.0) as client:
        r = client.get(f"{base}/payments/{payment_id}", headers=headers)
        if r.status_code != 200:
            raise RuntimeError(f"Cobrança não encontrada no Asaas (HTTP {r.status_code})")
        p = r.json()
        status = (p.get("status") or "PENDING").upper()
        return {
            "payment_id": p.get("id"),
            "status": status,
            "paid": status in ("RECEIVED", "CONFIRMED", "RECEIVED_IN_CASH"),
            "invoice_url": p.get("invoiceUrl"),
            "value": p.get("value"),
        }
