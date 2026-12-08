"""
Hermes Jurídico (equivalente Dr. Licita) — Geração de Petições Administrativas
para Licitações Públicas (Lei nº 14.133/2021) baseadas nos dados oficiais do edital.
"""

import os
from datetime import datetime
from typing import Any, Dict
import httpx

from src.engine.cloud_bidding_service import DEEPSEEK_API_URL, _extract_pdf_text_in_memory, _strip_accents
from src.utils.logger import logger

PETITION_TEMPLATES = {
    "esclarecimento": {
        "titulo": "PEDIDO DE ESCLARECIMENTO AO EDITAL",
        "fundamento_padrao": "Art. 164 da Lei nº 14.133/2021 (prazo de até 3 dias úteis anteriores à data de abertura do certame)",
        "pedido_padrao": "Requer-se ao(à) Ilmo(a). Pregoeiro(a) / Agente de Contratação que preste os devidos esclarecimentos formais sobre o ponto acima indicado, publicando a resposta no portal oficial para ciência de todos os licitantes.",
    },
    "impugnacao": {
        "titulo": "IMPUGNAÇÃO AO EDITAL DE LICITAÇÃO",
        "fundamento_padrao": "Art. 164 da Lei nº 14.133/2021, Art. 5º e Art. 9º (princípios da legalidade, isonomia e competitividade)",
        "pedido_padrao": "Diante do exposto, requer-se o recebimento e provimento da presente Impugnação para retificar a cláusula editalícia apontada, republicando-se o Edital com reabertura do prazo legal, caso a alteração afete a formulação das propostas (Art. 55, § 1º, da Lei nº 14.133/2021).",
    },
    "recurso": {
        "titulo": "RAZÕES DE RECURSO ADMINISTRATIVO",
        "fundamento_padrao": "Art. 165, inciso I, da Lei nº 14.133/2021 (prazo de 3 dias úteis contado da data de intimação ou de lavratura da ata)",
        "pedido_padrao": "Ante o exposto, requer-se a reconsideração da decisão recorrida pelo(a) Agente de Contratação ou, subsidiariamente, a remessa à Autoridade Superior para integral provimento do presente Recurso Administrativo.",
    },
}


async def generate_legal_petition(
    opportunity: Dict[str, Any],
    user_profile: Dict[str, Any],
    petition_type: str,
    contested_point: str,
    legal_basis: str = "",
) -> Dict[str, Any]:
    ptype = (petition_type or "esclarecimento").lower().strip()
    if ptype not in PETITION_TEMPLATES:
        ptype = "esclarecimento"
    meta = PETITION_TEMPLATES[ptype]

    orgao = opportunity.get("orgao") or "ÓRGÃO PÚBLICO LICITANTE"
    edital = opportunity.get("edital_number") or "NÃO INFORMADO NO DOCUMENTO OFICIAL"
    processo = opportunity.get("process_number") or "NÃO INFORMADO NO DOCUMENTO OFICIAL"
    objeto = opportunity.get("objeto") or "NÃO INFORMADO NO DOCUMENTO OFICIAL"
    company = user_profile.get("company_name") or "EMPRESA LICITANTE"
    cnpj = user_profile.get("cnpj") or "CNPJ NÃO INFORMADO"

    # Tenta ler trecho real do PDF em memória para embasar a minuta
    pdf_excerpt = ""
    source_url = ""
    attachments = opportunity.get("edital_links") or []
    if attachments:
        preferred = sorted(
            attachments,
            key=lambda a: (
                0 if any(k in _strip_accents(a.get("titulo", "") + " " + a.get("tipo", "")) for k in ["edital", "aviso", "termo de referencia", "tr"]) else 1
            ),
        )
        res = await _extract_pdf_text_in_memory(preferred[0].get("url", ""), max_pages=12)
        if res.get("ok"):
            pdf_excerpt = res.get("full_text", "")[:7000]
            source_url = res.get("source_url", "")

    today_br = datetime.now().strftime("%d/%m/%Y")
    basis_final = (legal_basis or "").strip() or meta["fundamento_padrao"]

    fallback_text = (
        f"AO(À) ILMO(A). SR(A). AGENTE DE CONTRATAÇÃO / PREGOEIRO(A) DO(A) {orgao.upper()}\n\n"
        f"Ref.: {meta['titulo']}\n"
        f"Edital nº: {edital} | Processo Administrativo nº: {processo}\n"
        f"Objeto: {objeto}\n\n"
        f"A empresa {company}, inscrita no CNPJ sob o nº {cnpj}, pessoa jurídica de direito privado interessada no certame em epígrafe, "
        f"vem, respeitosamente, à presença de Vossa Senhoria, com fulcro no {basis_final}, apresentar o presente {meta['titulo']}, pelos fatos e fundamentos a seguir expostos:\n\n"
        f"1. SÍNTESE DOS FATOS E DO PONTO QUESTIONADO\n"
        f"{contested_point.strip() or 'Ponto específico do instrumento convocatório a ser detalhado.'}\n\n"
        f"2. FUNDAMENTAÇÃO JURÍDICA (LEI Nº 14.133/2021)\n"
        f"Nos termos da Lei nº 14.133/2021 ({basis_final}), a Administração Pública deve observar estritamente os princípios da legalidade, impessoalidade, publicidade, vinculação ao edital, julgamento objetivo e ampla competitividade, sendo vedadas exigências impertinentes ou irrelevantes para o específico objeto do contrato (Art. 9º, I, 'a').\n\n"
        f"3. DOS PEDIDOS\n"
        f"{meta['pedido_padrao']}\n\n"
        f"Nestes termos, pede e espera deferimento.\n\n"
        f"Local e Data: {opportunity.get('city') or 'Brasil'}, {today_br}.\n\n"
        f"____________________________________________________\n"
        f"{company}\n"
        f"CNPJ: {cnpj}\n"
    )

    api_key = os.getenv("DEEPSEEK_API_KEY", "").strip()
    if api_key and "sua_chave" not in api_key.lower():
        prompt = (
            f"Você é o Dr. Li (Oráculo PNCP), advogado especialista em licitações públicas (Lei nº 14.133/2021).\n"
            f"Redija uma peça formal e técnica de {meta['titulo']}.\n"
            f"REGRAS: Use apenas os dados reais fornecidos abaixo. Não invente cláusulas nem datas inexistentes.\n"
            f"Órgão: {orgao} | Edital: {edital} | Processo: {processo}\n"
            f"Objeto: {objeto}\n"
            f"Licitante: {company} | CNPJ: {cnpj}\n"
            f"Ponto contestado/questionado: {contested_point}\n"
            f"Base legal indicada: {basis_final}\n"
            f"Trecho do Edital PDF (se disponível):\n{pdf_excerpt[:5000]}\n"
        )
        try:
            async with httpx.AsyncClient(timeout=25.0) as client:
                resp = await client.post(
                    DEEPSEEK_API_URL,
                    headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"},
                    json={
                        "model": "deepseek-chat",
                        "messages": [{"role": "user", "content": prompt}],
                        "temperature": 0.2,
                    },
                )
                if resp.status_code == 200:
                    draft = resp.json()["choices"][0]["message"]["content"].strip()
                    if draft:
                        return {
                            "petition_type": ptype,
                            "title": meta["titulo"],
                            "legal_basis": basis_final,
                            "content": draft,
                            "source_url": source_url,
                            "generated_at": today_br,
                            "motor": "Dr. Li Jurídico DeepSeek + Lei 14.133/2021",
                        }
        except Exception as e:
            logger.warning(f"Hermes Jurídico DeepSeek fallback: {e}")

    return {
        "petition_type": ptype,
        "title": meta["titulo"],
        "legal_basis": basis_final,
        "content": fallback_text,
        "source_url": source_url,
        "generated_at": today_br,
        "motor": "Dr. Li Jurídico Determinístico (Lei 14.133/2021)",
    }
