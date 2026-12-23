"""
Serviço de Funil de E-mails Transacionais e Nutrição via Resend (prospect-on.com).
Pipeline oficial em 5 etapas (D0, D+1, D+3, D+5, D+7) sem emojis, com HTML responsivo.
"""

import html
import os
from typing import Any, Dict, List, Optional
import httpx

from src.utils.logger import logger

DEFAULT_FROM_EMAIL = "Prospect-On <contato@prospect-on.com>"

EMAIL_FUNNEL_STEPS: List[Dict[str, Any]] = [
    {
        "id": "d0_boas_vindas",
        "order": 1,
        "delay_label": "D0 · Imediato",
        "title": "Boas-vindas & Primeira Busca",
        "goal": "Fazer o usuário ativar a empresa e rodar a 1ª busca no PNCP + Portal de Compras Públicas.",
        "subject": "Seu acesso ao Prospect-On está ativo — comece em 2 minutos",
        "cta_label": "Acessar Captação PNCP + Portal",
        "cta_url": "https://prospect-on.com/captacao-oportunidades",
        "body_text": (
            "Olá, {{nome}}!\n\n"
            "Seu acesso ao Prospect-On já está liberado. A partir de agora você consulta oportunidades reais "
            "no PNCP e no Portal de Compras Públicas conversando diretamente com nossos agentes.\n\n"
            "Por onde começar agora:\n"
            "1. Acesse 'Empresas Participantes' e ative o CNPJ da sua empresa.\n"
            "2. Vá em 'Captação PNCP + Portal' e digite ou dite por voz o objeto e estado desejados.\n"
            "3. Salve as melhores oportunidades na sua Planilha e Kanban.\n\n"
            "Qualquer dúvida, nossa equipe está à disposição."
        ),
    },
    {
        "id": "d1_cofre_laura",
        "order": 2,
        "delay_label": "D+1 · 24 horas",
        "title": "Cofre da Laura & Análise de Edital",
        "goal": "Engajar no upload de certidões/atestados e leitura de edital pelo Dr. Li.",
        "subject": "Evite inabilitação: deixe a Laura cruzar suas certidões com cada edital",
        "cta_label": "Abrir Cofre da Laura",
        "cta_url": "https://prospect-on.com/captacao-oportunidades?tab=vault",
        "body_text": (
            "Olá, {{nome}},\n\n"
            "Grande parte das desclassificações em pregões acontece por certidão vencida ou falta de leitura "
            "atenta de exigências técnicas no Termo de Referência.\n\n"
            "No Prospect-On, você pode:\n"
            "- Subir seus PDFs (Contrato Social, CNDs, Balanço e Atestados) no Cofre da Laura.\n"
            "- Ativar sua empresa para cruzar automaticamente cada oportunidade encontrada.\n"
            "- Usar o 'Pergunte ao Edital' do Dr. Li com citação exata da página.\n\n"
            "Suba seus primeiros documentos hoje e teste o cruzamento automático."
        ),
    },
    {
        "id": "d3_dossie_art164",
        "order": 3,
        "delay_label": "D+3 · 3 dias",
        "title": "Dossiê A4 & Prazos da Lei 14.133",
        "goal": "Mostrar a geração de Dossiê Executivo A4 e alertas de prazo Art. 164.",
        "subject": "Gere Dossiês Executivos A4 completos e controle prazos do Art. 164",
        "cta_label": "Gerar meu primeiro Dossiê A4",
        "cta_url": "https://prospect-on.com/captacao-oportunidades?tab=saved",
        "body_text": (
            "Olá, {{nome}},\n\n"
            "Você já testou gerar um Dossiê Executivo A4 no Prospect-On?\n\n"
            "Com um clique sobre qualquer licitação salva na Planilha e Kanban, o sistema monta um parecer completo "
            "com escopo, itens, exigências de habilitação, distância logística e prazo limite para esclarecimento "
            "ou impugnação conforme o Art. 164 da Lei nº 14.133/2021.\n\n"
            "Acesse sua planilha agora e gere um Dossiê A4 para a próxima disputa da sua empresa."
        ),
    },
    {
        "id": "d5_pre_vencimento",
        "order": 4,
        "delay_label": "D+5 · Faltam 48h",
        "title": "Pré-vencimento do Período Gratuito",
        "goal": "Preparar a conversão apresentando os 3 planos oficiais (R$ 147 / R$ 297 / R$ 597).",
        "subject": "Seu período de teste no Prospect-On entra nos últimos dias",
        "cta_label": "Ver planos e valores",
        "cta_url": "https://prospect-on.com/#planos",
        "body_text": (
            "Olá, {{nome}},\n\n"
            "Seu período promocional no Prospect-On está entrando na reta final.\n\n"
            "Para manter seu histórico no Kanban, seus Dossiês A4 e o Cofre da Laura ativos sem interrupção, "
            "escolha o plano ideal para o porte da sua operação:\n"
            "- Essencial (1 CNPJ): R$ 147/mês (ou R$ 117/mês no anual)\n"
            "- Profissional (até 5 CNPJs): R$ 297/mês (ou R$ 247/mês no anual)\n"
            "- Enterprise (CNPJs ilimitados): R$ 597/mês (ou R$ 497/mês no anual)\n\n"
            "Você pode ativar na hora via Pix, Cartão ou Boleto."
        ),
    },
    {
        "id": "d7_conversao_asaas",
        "order": 5,
        "delay_label": "D+7 · Conversão",
        "title": "Ativação Definitiva (Checkout Asaas)",
        "goal": "Converter o usuário para assinatura paga no checkout Asaas.",
        "subject": "Continue vencendo no PNCP e Portal de Compras — ative sua assinatura",
        "cta_label": "Ativar assinatura agora (Pix / Cartão)",
        "cta_url": "https://prospect-on.com/checkout?plano=profissional&ciclo=MONTHLY",
        "body_text": (
            "Olá, {{nome}},\n\n"
            "Não perca o ritmo das suas prospecções no PNCP e no Portal de Compras Públicas.\n\n"
            "Ative sua assinatura definitiva em menos de 1 minuto pelo nosso checkout seguro (Asaas) "
            "via Pix com liberação instantânea, Cartão de Crédito ou Boleto.\n\n"
            "Seu Cofre da Laura, empresas cadastradas e Kanban continuam exatamente como você deixou."
        ),
    },
]


def get_funnel_steps() -> List[Dict[str, Any]]:
    return [dict(s) for s in EMAIL_FUNNEL_STEPS]


def render_funnel_html(
    subject: str,
    body_text: str,
    recipient_name: str = "",
    cta_label: str = "Acessar Prospect-On",
    cta_url: str = "https://prospect-on.com/captacao-oportunidades",
) -> str:
    clean_name = (recipient_name or "Parceiro(a)").strip()
    rendered_body = body_text.replace("{{nome}}", clean_name)
    paragraphs = [
        f"<p style='margin:0 0 14px 0;color:#CBD5E1;font-size:14px;line-height:1.65;'>{html.escape(line)}</p>"
        if line.strip()
        else ""
        for line in rendered_body.split("\n")
    ]
    body_html = "\n".join(p for p in paragraphs if p)

    return f"""<!doctype html>
<html lang="pt-BR">
<head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"></head>
<body style="margin:0;padding:24px 12px;background-color:#090B0F;font-family:Inter,Arial,sans-serif;">
  <table role="presentation" width="100%" cellspacing="0" cellpadding="0" style="max-width:600px;margin:0 auto;background-color:#11141B;border:1px solid rgba(255,255,255,0.12);border-radius:16px;overflow:hidden;">
    <tr>
      <td style="padding:22px 28px;border-bottom:1px solid rgba(255,255,255,0.08);background-color:#0E1016;">
        <table role="presentation" cellspacing="0" cellpadding="0">
          <tr>
            <td style="vertical-align:middle;">
              <span style="font-size:24px;font-weight:800;letter-spacing:-0.03em;color:#FFFFFF;line-height:1;font-family:Inter,Arial,sans-serif;">Prospect-</span>
            </td>
            <td style="vertical-align:middle;padding-left:2px;">
              <img src="https://prospect-on.com/icon-192x192.png?v=2" width="42" height="42" alt="On" style="display:block;border-radius:10px;" />
            </td>
          </tr>
        </table>
        <div style="font-size:10px;letter-spacing:0.12em;text-transform:uppercase;color:#94A3B8;margin-top:6px;">
          PNCP + Portal de Compras Públicas
        </div>
      </td>
    </tr>
    <tr>
      <td style="padding:28px;">
        <h1 style="margin:0 0 18px 0;font-size:19px;font-weight:700;color:#FFFFFF;line-height:1.35;">
          {html.escape(subject)}
        </h1>
        {body_html}
        <div style="margin-top:26px;">
          <a href="{html.escape(cta_url)}" style="display:inline-block;padding:12px 24px;background-color:#D00000;color:#FFFFFF;text-decoration:none;border-radius:10px;font-size:13px;font-weight:700;">
            {html.escape(cta_label)}
          </a>
        </div>
      </td>
    </tr>
    <tr>
      <td style="padding:18px 28px;border-top:1px solid rgba(255,255,255,0.08);background-color:#0B0D12;font-size:11px;color:#64748B;line-height:1.5;">
        Prospect-On · Inteligência em Licitações (Lei nº 14.133/2021) · LGPD
      </td>
    </tr>
  </table>
</body>
</html>"""


def send_funnel_email(
    step_id: str,
    to_email: str,
    recipient_name: str = "",
    custom_subject: Optional[str] = None,
    custom_body: Optional[str] = None,
    api_key_override: Optional[str] = None,
) -> Dict[str, Any]:
    api_key = (api_key_override or os.environ.get("RESEND_API_KEY") or "").strip()
    if not api_key:
        raise RuntimeError(
            "RESEND_API_KEY não configurada no Render. Gere uma API Key no painel do Resend e informe abaixo ou nas variáveis do Render."
        )

    step = next((s for s in EMAIL_FUNNEL_STEPS if s["id"] == step_id), EMAIL_FUNNEL_STEPS[0])
    subject = (custom_subject or step["subject"]).strip()
    body_text = (custom_body or step["body_text"]).strip()
    clean_name = (recipient_name or to_email.split("@")[0]).strip()
    plain_text = body_text.replace("{{nome}}", clean_name)

    html_content = render_funnel_html(
        subject=subject,
        body_text=body_text,
        recipient_name=clean_name,
        cta_label=step["cta_label"],
        cta_url=step["cta_url"],
    )

    from_email = (os.environ.get("RESEND_FROM_EMAIL") or DEFAULT_FROM_EMAIL).strip()

    with httpx.Client(timeout=20.0) as client:
        resp = client.post(
            "https://api.resend.com/emails",
            headers={
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json",
            },
            json={
                "from": from_email,
                "to": [to_email.strip().lower()],
                "subject": subject,
                "html": html_content,
                "text": plain_text,
            },
        )
        data = resp.json() if resp.headers.get("content-type", "").startswith("application/json") else {"raw": resp.text}
        if resp.status_code not in (200, 201):
            err_msg = data.get("message") or data.get("error") or str(data)
            raise RuntimeError(f"Resend HTTP {resp.status_code}: {err_msg}")

        logger.info(f"Resend: E-mail '{step['id']}' enviado para {to_email} (id={data.get('id')})")
        return {
            "success": True,
            "resend_id": data.get("id"),
            "step_id": step["id"],
            "to": to_email.strip().lower(),
            "subject": subject,
        }


def send_transactional_email(
    to_email: str,
    subject: str,
    body_text: str,
    recipient_name: str = "",
    cta_label: str = "Acessar Prospect-On",
    cta_url: str = "https://prospect-on.com/login",
    api_key_override: Optional[str] = None,
) -> Dict[str, Any]:
    """Envia e-mail transacional (redefinição de senha, acesso temporário, etc.) via Resend."""
    api_key = (api_key_override or os.environ.get("RESEND_API_KEY") or "").strip()
    if not api_key:
        raise RuntimeError("RESEND_API_KEY não configurada no servidor.")

    clean_to = (to_email or "").strip().lower()
    clean_name = (recipient_name or clean_to.split("@")[0]).strip()
    plain_text = body_text.replace("{{nome}}", clean_name)
    html_content = render_funnel_html(
        subject=subject,
        body_text=body_text,
        recipient_name=clean_name,
        cta_label=cta_label,
        cta_url=cta_url,
    )
    from_email = (os.environ.get("RESEND_FROM_EMAIL") or DEFAULT_FROM_EMAIL).strip()

    with httpx.Client(timeout=20.0) as client:
        resp = client.post(
            "https://api.resend.com/emails",
            headers={
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json",
            },
            json={
                "from": from_email,
                "to": [clean_to],
                "subject": subject,
                "html": html_content,
                "text": plain_text,
            },
        )
        data = (
            resp.json()
            if resp.headers.get("content-type", "").startswith("application/json")
            else {"raw": resp.text}
        )
        if resp.status_code not in (200, 201):
            err_msg = data.get("message") or data.get("error") or str(data)
            raise RuntimeError(f"Resend HTTP {resp.status_code}: {err_msg}")

        logger.info(f"Resend: E-mail transacional '{subject}' enviado para {clean_to} (id={data.get('id')})")
        return {
            "success": True,
            "resend_id": data.get("id"),
            "to": clean_to,
            "subject": subject,
        }
