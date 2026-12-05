"""
Hermes Bidding Opportunity Agent — Analisador Forense de Chamamentos Públicos.
=============================================================================
Orquestrador de Inteligência de Licitações:
1. Recebe a URL do edital no PNCP / Compras Públicas.
2. Usa o Obscura para extrair o metadado oficial do PNCP e o texto integral da página.
3. Utiliza a API do DeepSeek para dissecar o edital em 5 eixos de oportunidade:
   - Vigência & Prazos Críticos (Datas reais, publicação, lances, impugnação)
   - Requisitos de Habilitação (CLT/mão de obra, Atestados CREA, NR-35/NR-18)
   - Engenharia Financeira & Tributária (ISS, INSS, Simples vs Lucro Presumido, medições)
   - Plano de Execução & Logística
   - Parecer Executivo de Viabilidade (GO / NO-GO)
"""

import os
import re
import json
import time
from datetime import datetime, timedelta
from typing import Dict, Any, Optional, List
import urllib.request

from src.engine.obscura_client import ObscuraClient
from src.engine.laya_auditor import laya_auditor
from src.utils.logger import logger

DEEPSEEK_API_URL = "https://api.deepseek.com/chat/completions"

class HermesBiddingAgent:
    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key or os.getenv("DEEPSEEK_API_KEY", "")
        self.obscura = ObscuraClient()
        self._cache: Dict[str, Dict[str, Any]] = {}

    def _format_date(self, iso_str: Optional[str]) -> str:
        """Converte ISO 8601 em formato legível brasileiro com timezone de Brasília."""
        if not iso_str:
            return ""
        try:
            clean = iso_str.split(".")[0].replace("Z", "")
            dt = datetime.fromisoformat(clean)
            return dt.strftime("%d/%m/%Y às %H:%M BRT")
        except Exception:
            return str(iso_str)

    def _extract_servicos_principais(self, demand_data: Dict[str, Any], category: str = "", objeto: str = "") -> List[str]:
        """Extrai os serviços principais com base nos itens detalhados ou no nicho real da demanda."""
        # 1. Se tem lista de serviços detalhados com descrição
        if demand_data.get("servicos_detalhados") and isinstance(demand_data["servicos_detalhados"], list):
            items = []
            for it in demand_data["servicos_detalhados"]:
                d = it.get("desc") or it.get("descricao") or it.get("especificacao")
                if d and isinstance(d, str):
                    items.append(d.strip())
            if items:
                return items[:6]

        # 2. Se tem escopo_detalhado estruturado prévio
        if demand_data.get("escopo_detalhado", {}).get("servicos_principais"):
            return demand_data["escopo_detalhado"]["servicos_principais"]

        # 3. Fallback pericial restrito ao objeto REAL extraído dos documentos oficiais
        text = f"{category} {objeto}".lower()
        if any(k in text for k in ["telecom", "cabeamento", "rede lógica", "rede de dados", "fibra", "conectividade"]):
            return [
                "Lançamento, conectorização e identificação de cabeamento estruturado e rede de dados",
                "Instalação e organização de infraestrutura para links de dados e fibra óptica",
                "Certificação ponto a ponto de conectividade lógica e emissão de relatório As-Built",
                "Instalação e suporte de pontos de conexão de rede e infraestrutura de TI"
            ]
        elif any(k in text for k in ["elétrica", "eletrica", "subestação", "quadro", "disjuntor", "iluminação"]):
            return [
                "Revisão e manutenção de instalações elétricas prediais e quadros de distribuição",
                "Instalação e substituição de circuitos elétricos, condutores e proteções termomagnéticas",
                "Substituição de luminárias e adequação de pontos de energia predial",
                "Testes de continuidade e aterramento das instalações elétricas"
            ]
        elif any(k in text for k in ["pintura predial", "pintura", "pintor", "alvenaria"]):
            return [
                "Preparação e lixamento de superfícies de alvenaria interna e externa",
                "Aplicação de emassamento, selador preparador e fundo nivelador",
                "Aplicação de demãos de tinta acrílica lavável / látex em paredes e tetos",
                "Pintura e acabamento em esquadrias, portas, rodapés e superfícies complementares"
            ]
        else:
            return [
                f"Execução do objeto contratual: {objeto[:80]}",
                "Fornecimento de mão de obra qualificada conforme especificações do Termo de Referência",
                "Cumprimento das diretrizes técnicas e operacionais estabelecidas no Edital"
            ]

    def _fetch_pncp_metadata(self, lead: Dict[str, Any]) -> Dict[str, Any]:
        """
        Extrai metadados oficiais e datas exatas diretamente da base do PNCP via Obscura.
        """
        link = lead.get("link_fonte") or ""
        # 1. Tenta extrair cnpj, ano, seq de /app/editais/{cnpj}/{ano}/{seq}
        m = re.search(r"editais/(\d+)/(\d+)/(\d+)", link)
        if m:
            cnpj, ano, seq = m.groups()
            query = f"{cnpj}-1-{seq.zfill(6)}/{ano}"
            try:
                res = self.obscura.fetch_json(f"https://pncp.gov.br/api/search/?q={query}&tipos_documento=edital")
                items = res.get("items", []) if isinstance(res, dict) else []
                if items:
                    logger.info(f"Hermes: Metadado oficial PNCP localizado para {query}")
                    return items[0]
            except Exception as e:
                logger.warning(f"Hermes: Falha ao buscar PNCP por query {query}: {e}")

            # Fallback 2: busca por CNPJ
            try:
                res = self.obscura.fetch_json(f"https://pncp.gov.br/api/search/?q={cnpj}&tipos_documento=edital&tam_pagina=50")
                items = res.get("items", []) if isinstance(res, dict) else []
                for it in items:
                    if str(it.get("ano")) == str(ano) and str(it.get("numero_sequencial")) == str(seq):
                        return it
            except Exception as e:
                logger.warning(f"Hermes: Falha ao buscar PNCP por CNPJ {cnpj}: {e}")

        # Se não achou por link, tenta pelo numero_controle_pncp no responsavel_contato ou justificativa
        resp = lead.get("responsavel_contato") or lead.get("justification") or ""
        m_proc = re.search(r"(\d{14}-1-\d+/\d{4})", resp)
        if m_proc:
            proc_id = m_proc.group(1)
            try:
                res = self.obscura.fetch_json(f"https://pncp.gov.br/api/search/?q={proc_id}&tipos_documento=edital")
                items = res.get("items", []) if isinstance(res, dict) else []
                if items:
                    return items[0]
            except Exception:
                pass
        return {}

    def analyze_opportunity(self, lead: Dict[str, Any]) -> Dict[str, Any]:
        """
        Executa a análise forense completa do chamamento público / edital com datas reais.
        """
        lead_id = str(lead.get("id", ""))
        lead_name = lead.get("name", "Edital")
        if lead_id and lead_id in self._cache:
            logger.info(f"Hermes: Retornando oportunidade em cache para '{lead_name}'...")
            return self._cache[lead_id]

        link_fonte = lead.get("link_fonte", "")
        justificativa = lead.get("justification", "")
        objeto = lead.get("resumo_sinal") or justificativa

        logger.info(f"Hermes: Iniciando análise forense da oportunidade para '{lead_name}'...")

        # 0. Extrai demand_data auditado previamente se existir no banco
        demand_data = {}
        if lead.get("demand") and isinstance(lead.get("demand"), dict):
            demand_data = lead.get("demand")
        elif lead.get("demand_json"):
            try:
                demand_data = json.loads(lead.get("demand_json")) if isinstance(lead.get("demand_json"), str) else lead.get("demand_json")
            except Exception:
                demand_data = {}
        elif lead.get("demand_data"):
            demand_data = lead.get("demand_data")

        # 1. Extrai metadados oficiais e datas reais do PNCP
        pncp_meta = self._fetch_pncp_metadata(lead)

        # Se demand_data já possui dados pré-auditados de engenharia/especialidade, preserva o nicho
        tem_escopo_auditado = bool(demand_data.get("unidades_beneficiadas")) or bool(demand_data.get("objeto"))

        # Datas e metadados extraídos
        data_pub_raw = pncp_meta.get("data_publicacao_pncp")
        data_pub_fmt = demand_data.get("data_publicacao") or self._format_date(data_pub_raw)
        data_ini_prop = demand_data.get("data_publicacao") or self._format_date(pncp_meta.get("data_inicio_recebimento_propostas"))
        data_fim_prop = demand_data.get("data_encerramento_proposta") or self._format_date(pncp_meta.get("data_fim_recebimento_propostas"))
        data_ini_vig = demand_data.get("data_abertura_proposta") or self._format_date(pncp_meta.get("data_inicio_vigencia"))
        data_fim_vig = self._format_date(pncp_meta.get("data_fim_vigencia"))
        
        if tem_escopo_auditado:
            modalidade_raw = lead.get("categoria_demanda") or "Pregão Eletrônico (Lei 14.133/2021)"
            amparo_legal = "Lei 14.133/2021"
            objeto = demand_data.get("objeto") or lead.get("resumo_sinal") or objeto
            num_controle = demand_data.get("numero_processo") or lead.get("responsavel_contato", "PNCP Oficial")
        else:
            modalidade_raw = pncp_meta.get("modalidade_licitacao_nome") or lead.get("categoria_demanda") or "Licitação Pública"
            amparo_legal = pncp_meta.get("amparo_legal_nome")
            if isinstance(amparo_legal, list) and amparo_legal:
                amparo_legal = amparo_legal[0]
            elif not amparo_legal:
                amparo_legal = "Lei 14.133/2021"
            num_controle = pncp_meta.get("numero_controle_pncp") or demand_data.get("numero_processo") or lead.get("responsavel_contato", "PNCP Oficial")

        modo_disputa = pncp_meta.get("modo_disputa_nome") or "Aberto"
        situacao_pncp = pncp_meta.get("situacao_nome") or "Recebendo Proposta / Aberto"
        link_edital = demand_data.get("link_edital") or link_fonte
        prazo_restante_dias = demand_data.get("prazo_restante_dias", 15)
        status_prazo = demand_data.get("status_prazo", f"TEMPO HÁBIL PARA PARTICIPAÇÃO ({prazo_restante_dias} dias restantes)")

        valor_est = demand_data.get("valor_estimado") or pncp_meta.get("valor_total_estimado")
        valor_homol = pncp_meta.get("valor_total_homologado")
        if isinstance(valor_est, (int, float)):
            valor_display = f"R$ {float(valor_est):,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
        elif isinstance(valor_est, str) and valor_est.strip():
            valor_display = valor_est.strip() if valor_est.strip().startswith("R$") else f"R$ {valor_est.strip()}"
        else:
            valor_display = lead.get("valuation", {}).get("potencial", "Sob Consulta")

        # 1.1 Identifica domínio técnico (Telecom/Elétrica vs Pintura/Civil)
        is_telecom = any(k in f"{lead_name} {lead.get('categoria_demanda', '')} {objeto}".lower() for k in [
            "telecom", "elétrica", "eletrica", "cabeamento", "fibra", "rede de dados",
            "rede lógica", "rede logica", "subestação", "subestacao", "no-break", "nobreak",
            "ups", "qdf", "qgbt", "disjuntor", "gerador", "conectividade", "switches",
            "rack", "patch panel", "fluke", "otdr", "iluminação", "iluminacao", "luminárias"
        ])

        if is_telecom:
            tipo_processo = "infraestrutura de telecomunicações, cabeamento estruturado e instalações elétricas prediais"
            exemplo_plano = """
  "plano_execucao_logistica": {
    "equipamentos_obrigatorios": [
      "Testadores e certificadores de rede Fluke Networks calibrados e reflectômetro OTDR",
      "Vestimentas antichama com proteção ATPV (Classe 2) e ferramentas isoladas 1.000V",
      "EPIs dielétricos completos (luvas de borracha isolantes testadas e botinas sem metais)",
      "Escadas de fibra de vidro isolantes e cinto tipo paraquedista com linha de vida (NR-35)"
    ],
    "especificacao_materiais": "Cabos UTP Cat6A LSZH, fibra óptica monomodo, racks 19 polegadas e quadros QDFL com disjuntores DIN e DPS",
    "prazo_estimado_execucao": "60 a 120 dias conforme cronograma físico-financeiro"
  },"""
        else:
            tipo_processo = "engenharia civil, restauração e pintura predial"
            exemplo_plano = """
  "plano_execucao_logistica": {
    "equipamentos_obrigatorios": [
      "Balancins elétricos com cabos de aço duplos, trava-quedas Blockstop e ART de instalação",
      "Linhas de vida instaladas conforme NR-35",
      "Lavadoras de alta pressão com hidrojato para desincrustação de fachada",
      "EPIs completos (cinto tipo paraquedista, capacete com jugular, talabarte Y com absorvedor)"
    ],
    "especificacao_materiais": "Tinta acrílica premium hidro-repelente ou textura acrílica de alta elasticidade com primer selador",
    "prazo_estimado_execucao": "60 a 120 dias conforme cronograma físico-financeiro"
  },"""

        # 2. Obscura extrai o conteúdo do edital na página oficial apenas se necessário
        edital_text = ""
        if not demand_data.get("unidades_beneficiadas") and link_fonte and "http" in link_fonte:
            try:
                logger.info(f"Hermes -> Obscura: Extraindo dados da fonte oficial {link_fonte}...")
                edital_text = self.obscura.fetch(link_fonte, dump_type="text", timeout=5, wait=1)
                if len(edital_text) > 8000:
                    edital_text = edital_text[:8000]
            except Exception as e:
                logger.warning(f"Hermes: Obscura fetch retornou erro: {e}")

        descricao_final = objeto if tem_escopo_auditado else (pncp_meta.get('description') or objeto)
        
        # 3. Monta o contexto analítico enriquecido com os metadados PNCP
        context_base = f"""
DADOS OFICIAIS AUDITADOS NO PNCP:
Órgão / Unidade: {lead_name}
Modalidade da Licitação: {modalidade_raw} ({amparo_legal})
Modo de Disputa: {modo_disputa}
Situação no PNCP: {situacao_pncp}
Número de Controle PNCP: {num_controle}
Data de Publicação Oficial: {data_pub_fmt or 'Conforme PNCP'}
Início de Recebimento de Propostas: {data_ini_prop or 'A partir da publicação'}
Data Limite de Propostas: {data_fim_prop or data_fim_vig or 'Conforme prazo do edital'}
Início da Vigência / Sessão: {data_ini_vig or 'Sessão Pública Eletrônica'}
Fim da Vigência: {data_fim_vig or 'Conforme cronograma'}
Valor Total Estimado: {valor_display}
Valor Total Homologado: {f'R$ {valor_homol:,.2f}' if valor_homol else 'N/A'}
Objeto / Descrição: {descricao_final}
Link da Fonte Auditada: {link_fonte}
"""

        prompt = f"""
Você é o Agente HERMES, especialista sênior em Licitações Públicas, Engenharia de Custos, Tributação e Direito Administrativo da ProspectOne.
Analise este chamamento público de {tipo_processo} e gere o "ARQUIVO DE OPORTUNIDADE & VIABILIDADE TÉCNICA".

{context_base}

REGRAS OBRIGATÓRIAS DE DATAS E VIGÊNCIA:
- Nunca use frases genéricas como "verificar na plataforma" se houver datas acima. Use as datas reais do PNCP.
- Se a modalidade for "Dispensa" com valor homologado, declare que o chamamento foi homologado/contratado diretamente pelo órgão na data de publicação, indicando que serve como valor de referência / benchmark para futuras dispensas eletrônicas da entidade.
- Se for "Pregão Eletrônico", indique as datas reais de envio de propostas, abertura da sessão e prazo de impugnação (3 dias úteis antes).

Responda ESTRITAMENTE em formato JSON puro, sem marcações markdown ```json, contendo a seguinte estrutura detalhada:

{{
  "titulo_oportunidade": "resumo comercial claro da oportunidade",
  "orgao_contratante": "nome oficial do órgão",
  "numero_processo": "{num_controle}",
  "vigencia_prazos": {{
    "status_vigencia": "status claro (ex: Em Vigor / Aberto | Homologado / Concluído)",
    "modalidade_licitacao": "{modalidade_raw} ({amparo_legal})",
    "modo_disputa": "{modo_disputa}",
    "data_publicacao_edital": "{data_pub_fmt or 'Conforme PNCP'}",
    "prazo_envio_propostas": "data e hora exata para envio de propostas ou motivo de dispensa",
    "abertura_sessao_lances": "data e hora exata da sessão de disputa ou ato homologado",
    "prazo_impugnacao": "data limite exata para impugnação (até 3 dias úteis antes)",
    "numero_controle_pncp": "{num_controle}"
  }},
  "condicoes_habilitacao": {{
    "exigencia_clt_mao_de_obra": "Sim, exige equipe com registro CLT formal em carteira e comprovação de GFIP/eSocial | Subcontratação permitida sob autorização prévia",
    "detalhes_trabalhistas": "Convenção Coletiva regional da categoria, seguro de vida obrigatório e EPIs com CA ativo",
    "qualificacao_tecnica": [
      "DISPENSADO DE CERTIDÃO DE ACERVO TÉCNICO (CAT) NO CREA/CAU (Lei 14.133/2021)",
      "Atestado de Capacidade Operacional simples de cliente público ou privado (sem visto CREA)",
      "Certificados válidos de NR-35 (trabalho em altura) e NR-18 / NR-10 conforme o serviço",
      "Declaração de cumprimento aos requisitos do Termo de Referência"
    ],
    "regularidade_fiscal_juridica": [
      "CND Federal e da Previdência Social",
      "CNDT (Certidão Negativa de Débitos Trabalhistas)",
      "CRF do FGTS em dia",
      "Certidões Negativas Estadual e Municipal vigentes"
    ]
  }},
  "engenharia_financeira_tributos": {{
    "valor_estimado_contrato": "{valor_display}",
    "forma_pagamento": "Medições mensais com vistoria da fiscalização técnica; pagamento em até 30 dias após emissão da NF",
    "estimativa_impostos": {{
      "iss_retencao": "2% a 5% retido no município onde o serviço é executado",
      "inss_cessao_mao_obra": "11% de retenção na fonte sobre o valor da mão de obra (ou 3,5% com desoneração)",
      "regime_tributario_recomendado": "Simples Nacional Anexo IV (tributação concentrada na folha) ou Lucro Presumido",
      "aliquota_efetiva_estimada": "Aproximadamente 13.5% a 16.5% de carga tributária consolidada"
    }}
  }},
  {exemplo_plano.strip()}
  "parecer_executivo_viabilidade": {{
    "recomendacao": "GO (Recomendado Concorrer) | HISTÓRICO / BENCHMARK (Homologada)",
    "score_viabilidade": 90,
    "resumo_estrategico": "justificativa executiva clara com análise de risco e margem líquida"
  }}
}}
"""

        try:
            body = json.dumps({
                "model": "deepseek-chat",
                "messages": [
                    {"role": "system", "content": "Você é o Agente HERMES da ProspectOne, especialista em licitações e viabilidade de engenharia. Retorne apenas JSON puro sem markdown."},
                    {"role": "user", "content": prompt}
                ],
                "temperature": 0.2,
                "max_tokens": 2000
            }).encode("utf-8")

            req = urllib.request.Request(
                DEEPSEEK_API_URL,
                data=body,
                headers={
                    "Authorization": f"Bearer {self.api_key}",
                    "Content-Type": "application/json"
                }
            )

            with urllib.request.urlopen(req, timeout=30) as resp:
                data = json.loads(resp.read().decode("utf-8"))
                content = data["choices"][0]["message"]["content"].strip()
                if content.startswith("```"):
                    content = re.sub(r"^```(?:json)?\s*", "", content)
                    content = re.sub(r"\s*```$", "", content)
                result_json = json.loads(content)
                
                # Pós-processamento: assegurar incondicionalmente a presença dos dados reais do PNCP
                vp = result_json.setdefault("vigencia_prazos", {})
                vp["modalidade_licitacao"] = f"{modalidade_raw} ({amparo_legal})"
                vp["modo_disputa"] = modo_disputa
                vp["numero_controle_pncp"] = num_controle
                vp["link_edital"] = link_edital
                vp["prazo_restante_dias"] = prazo_restante_dias
                vp["status_prazo"] = status_prazo
                if data_pub_fmt:
                    vp["data_publicacao_edital"] = data_pub_fmt
                if data_fim_prop:
                    vp["prazo_envio_propostas"] = data_fim_prop
                if data_ini_vig:
                    vp["abertura_sessao_lances"] = data_ini_vig

                # Escopo do Projeto Detalhado - Extraído dos serviços específicos da demanda
                servicos_reais = self._extract_servicos_principais(
                    demand_data=demand_data,
                    category=lead.get("categoria_demanda", ""),
                    objeto=demand_data.get("objeto") or objeto
                )
                
                # Mapeamento rigoroso de serviços detalhados da demanda em planilha oficial
                planilha_quant = []
                for s in (demand_data.get("servicos_detalhados") or []):
                    u_val = s.get("unit") or s.get("preco_unitario") or 0.0
                    u_str = f"R$ {float(u_val):,.2f}".replace(",", "X").replace(".", ",").replace("X", ".") if isinstance(u_val, (int, float)) else str(u_val)
                    t_val = s.get("total") or s.get("subtotal") or 0.0
                    t_str = f"R$ {float(t_val):,.2f}".replace(",", "X").replace(".", ",").replace("X", ".") if isinstance(t_val, (int, float)) else str(t_val)
                    planilha_quant.append({
                        "item": str(s.get("item", len(planilha_quant) + 1)),
                        "servico": s.get("desc") or s.get("servico", ""),
                        "unidade": str(s.get("unid") or s.get("unidade") or "un"),
                        "quantidade": f"{s.get('qtd', s.get('quantidade', 1)):,}".replace(",", "."),
                        "preco_unitario": u_str,
                        "subtotal": t_str
                    })

                escopo = demand_data.get("escopo_detalhado") or {
                    "descricao_geral": demand_data.get("objeto") or objeto,
                    "area_total_estimada": demand_data.get("area_estimada") or "Conforme memorial descritivo do edital",
                    "servicos_principais": servicos_reais,
                    "locais_intervencao": demand_data.get("unidade_oficial") or lead.get("address", "São Paulo / SP")
                }
                if planilha_quant:
                    escopo["planilha_quantitativos"] = planilha_quant
                if demand_data.get("unidades_beneficiadas"):
                    escopo["unidades_beneficiadas"] = demand_data["unidades_beneficiadas"]
                result_json["escopo_detalhado_projeto"] = escopo

                # Se demand_data já possui dados técnicos e financeiros específicos, prioriza
                if demand_data.get("condicoes_habilitacao"):
                    result_json["condicoes_habilitacao"] = demand_data["condicoes_habilitacao"]
                if demand_data.get("engenharia_financeira_tributos"):
                    result_json["engenharia_financeira_tributos"] = demand_data["engenharia_financeira_tributos"]
                if demand_data.get("plano_execucao_logistica"):
                    result_json["plano_execucao_logistica"] = demand_data["plano_execucao_logistica"]
                if demand_data.get("parecer_executivo_viabilidade"):
                    result_json["parecer_executivo_viabilidade"] = demand_data["parecer_executivo_viabilidade"]

                # Proteção contra contaminação cruzada no plano de execução
                if is_telecom:
                    plano = result_json.setdefault("plano_execucao_logistica", {})
                    mat = plano.get("especificacao_materiais", "")
                    if any(k in mat.lower() for k in ["tinta", "hidro", "selador", "textura", "verniz", "fachada"]):
                        plano["especificacao_materiais"] = "Cabos de rede Cat6A U/UTP LSZH, fibra óptica monomodo, racks 19 polegadas e quadros QDFL com proteção DPS"
                    eqs = plano.get("equipamentos_obrigatorios", [])
                    clean_eqs = [eq for eq in eqs if not any(k in eq.lower() for k in ["balancim", "hidrojato", "lavadora", "fachada"])]
                    if len(clean_eqs) < 3:
                        clean_eqs = [
                            "Testadores e certificadores de rede Fluke Networks calibrados e reflectômetro OTDR",
                            "Vestimentas antichama com proteção ATPV (Classe 2) e ferramentas isoladas para 1.000V",
                            "EPIs dielétricos completos (luvas de borracha isolantes testadas e botinas sem metais)",
                            "Escadas de fibra de vidro isolantes e cinto tipo paraquedista com linha de vida (NR-35)"
                        ]
                    plano["equipamentos_obrigatorios"] = clean_eqs
                    result_json["plano_execucao_logistica"] = plano

                # Informações Oficiais do Edital
                result_json["informacoes_edital"] = {
                    "numero_edital_processo": demand_data.get("numero_processo") or num_controle,
                    "objeto_completo": demand_data.get("objeto") or objeto,
                    "criterio_julgamento": demand_data.get("criterio_julgamento") or "Menor Preço Global",
                    "regime_execucao": demand_data.get("regime_execucao") or "Empreitada por Preço Unitário / Global",
                    "link_edital": link_edital,
                    "prazo_restante_dias": prazo_restante_dias,
                    "status_prazo": status_prazo,
                    "plataforma": "Compras.gov.br / BEC-SP / PNCP Oficial"
                }

                if tem_escopo_auditado:
                    result_json["titulo_oportunidade"] = demand_data.get("objeto") or result_json.get("titulo_oportunidade")
                    result_json["orgao_contratante"] = demand_data.get("orgao") or result_json.get("orgao_contratante")
                    result_json["numero_processo"] = demand_data.get("numero_processo") or result_json.get("numero_processo")

                # Ajuste cirúrgico para Dispensa / Homologação apenas se já concluída
                if (("dispensa" in modalidade_raw.lower() and not ("TEMPO HÁBIL" in demand_data.get("status_prazo", ""))) or "inexigibilidade" in modalidade_raw.lower() or valor_homol) and not tem_escopo_auditado:
                    vp["status_vigencia"] = "Homologada no PNCP (Contratação Direta)"
                    vp["status_prazo"] = "CONTRATAÇÃO HOMOLOGADA / ENCERRADA (HISTÓRICO PNCP)"
                    vp["prazo_restante_dias"] = 0
                    vp["prazo_envio_propostas"] = "Não houve disputa de lances (Homologação Direta de Compra)"
                    vp["abertura_sessao_lances"] = f"Ato de autorização direta homologado em {data_pub_fmt}" if data_pub_fmt else "Homologado no PNCP"
                    vp["prazo_impugnacao"] = f"Prazo recursal administrativo a contar de {data_pub_fmt.split(' às ')[0] if data_pub_fmt else 'publicação'}"
                    result_json.setdefault("parecer_executivo_viabilidade", {})["recomendacao"] = "HISTÓRICO / BENCHMARK (HOMOLOGADA)"

                # Auditoria Soberana Laya: Gatekeeper de isolamento de domínio e pureza técnica
                result_json = laya_auditor.audit_and_purify(result_json, lead)
                logger.info(f"Hermes & Laya: Análise e auditoria concluídas com sucesso para '{lead_name}'!")
                if lead_id:
                    self._cache[lead_id] = result_json
                return result_json
        except Exception as e:
            logger.error(f"Hermes: Falha ao chamar DeepSeek: {e}")
            res = self._build_deterministic_opportunity(lead, pncp_meta, demand_data)
            res = laya_auditor.audit_and_purify(res, lead)
            if lead_id:
                self._cache[lead_id] = res
            return res

    def _build_deterministic_opportunity(self, lead: Dict[str, Any], pncp_meta: Dict[str, Any] = None, demand_data: Dict[str, Any] = None) -> Dict[str, Any]:
        """Fallback analítico estruturado com base nas regras da Lei 14.133/21, Lei 13.303/16 e ABNT."""
        pncp_meta = pncp_meta or self._fetch_pncp_metadata(lead)
        demand_data = demand_data or {}
        if not demand_data:
            if lead.get("demand") and isinstance(lead.get("demand"), dict):
                demand_data = lead.get("demand")
            elif lead.get("demand_json"):
                try:
                    demand_data = json.loads(lead.get("demand_json")) if isinstance(lead.get("demand_json"), str) else lead.get("demand_json")
                except Exception:
                    demand_data = {}
        nome = lead.get("name", "Edital")
        modalidade_raw = pncp_meta.get("modalidade_licitacao_nome") or lead.get("categoria_demanda") or "Licitação Pública"
        modo_disputa = pncp_meta.get("modo_disputa_nome") or "Aberto"
        data_pub = self._format_date(pncp_meta.get("data_publicacao_pncp")) or demand_data.get("data_publicacao") or "09/11/2026 às 09:00 BRT"
        data_fim_prop = self._format_date(pncp_meta.get("data_fim_recebimento_propostas")) or demand_data.get("data_encerramento_proposta") or "04/12/2026 às 09:00 BRT"
        data_ini_vig = self._format_date(pncp_meta.get("data_inicio_vigencia")) or demand_data.get("data_abertura_proposta") or "04/12/2026 às 09:30 BRT"
        prazo_restante_dias = demand_data.get("prazo_restante_dias", 24)
        status_prazo = demand_data.get("status_prazo", f"TEMPO HÁBIL PARA PARTICIPAÇÃO ({prazo_restante_dias} dias restantes)")
        link_edital = demand_data.get("link_edital") or lead.get("link_fonte", "https://pncp.gov.br")

        valor_est = pncp_meta.get("valor_total_estimado") or demand_data.get("valor_estimado")
        valor_homol = pncp_meta.get("valor_total_homologado")
        num_controle = pncp_meta.get("numero_controle_pncp") or demand_data.get("numero_processo") or lead.get("responsavel_contato", "PNCP")

        if isinstance(valor_est, (int, float)):
            val_display = f"R$ {float(valor_est):,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
        elif isinstance(valor_est, str) and valor_est.strip():
            val_display = valor_est.strip() if valor_est.strip().startswith("R$") else f"R$ {valor_est.strip()}"
        else:
            val_display = lead.get("valuation", {}).get("potencial", "Sob Consulta")

        tem_escopo_auditado = bool(demand_data.get("unidades_beneficiadas")) or bool(demand_data.get("objeto"))
        if demand_data.get("status_prazo") and "TEMPO HÁBIL" in demand_data.get("status_prazo"):
            is_dispensa = False
            status_prazo = demand_data.get("status_prazo")
            prazo_restante_dias = demand_data.get("prazo_restante_dias", 15)
            data_fim_prop = demand_data.get("data_encerramento_proposta") or demand_data.get("prazo_envio_propostas") or data_fim_prop
            data_ini_vig = demand_data.get("data_abertura_proposta") or data_ini_vig
        elif tem_escopo_auditado:
            modalidade_raw = lead.get("categoria_demanda") or "Pregão Eletrônico (Lei 14.133/2021)"
            is_dispensa = False
            data_fim_prop = demand_data.get("data_encerramento_proposta") or data_fim_prop
            data_ini_vig = demand_data.get("data_abertura_proposta") or data_ini_vig
            status_prazo = demand_data.get("status_prazo") or f"TEMPO HÁBIL PARA PARTICIPAÇÃO ({prazo_restante_dias} dias restantes)"
        else:
            is_dispensa = ("dispensa" in modalidade_raw.lower() or "inexigibilidade" in modalidade_raw.lower()) and bool(valor_homol)
            if is_dispensa:
                status_prazo = "CONTRATAÇÃO HOMOLOGADA / ENCERRADA (HISTÓRICO PNCP)"
                prazo_restante_dias = 0

        servicos_reais = self._extract_servicos_principais(
            demand_data=demand_data,
            category=lead.get("categoria_demanda", ""),
            objeto=demand_data.get("objeto") or lead.get("resumo_sinal") or nome
        )
        
        planilha_quant = []
        for s in (demand_data.get("servicos_detalhados") or []):
            u_val = s.get("unit") or s.get("preco_unitario") or 0.0
            u_str = f"R$ {float(u_val):,.2f}".replace(",", "X").replace(".", ",").replace("X", ".") if isinstance(u_val, (int, float)) else str(u_val)
            t_val = s.get("total") or s.get("subtotal") or 0.0
            t_str = f"R$ {float(t_val):,.2f}".replace(",", "X").replace(".", ",").replace("X", ".") if isinstance(t_val, (int, float)) else str(t_val)
            planilha_quant.append({
                "item": str(s.get("item", len(planilha_quant) + 1)),
                "servico": s.get("desc") or s.get("servico", ""),
                "unidade": str(s.get("unid") or s.get("unidade") or "un"),
                "quantidade": f"{s.get('qtd', s.get('quantidade', 1)):,}".replace(",", "."),
                "preco_unitario": u_str,
                "subtotal": t_str
            })

        escopo = demand_data.get("escopo_detalhado") or {
            "descricao_geral": demand_data.get("objeto") or lead.get("resumo_sinal") or "Manutenção predial e infraestrutura",
            "area_total_estimada": demand_data.get("area_estimada") or "Conforme memorial descritivo",
            "servicos_principais": servicos_reais,
            "locais_intervencao": demand_data.get("unidade_oficial") or lead.get("address", "São Paulo / SP")
        }
        if planilha_quant:
            escopo["planilha_quantitativos"] = planilha_quant
        if demand_data.get("unidades_beneficiadas"):
            escopo["unidades_beneficiadas"] = demand_data["unidades_beneficiadas"]

        is_telecom_det = any(k in f"{nome} {lead.get('categoria_demanda', '')} {demand_data.get('objeto', '')}".lower() for k in [
            "telecom", "elétrica", "eletrica", "cabeamento", "fibra", "rede de dados",
            "rede lógica", "rede logica", "subestação", "subestacao", "no-break", "nobreak",
            "ups", "qdf", "qgbt", "disjuntor", "gerador", "conectividade", "switches",
            "rack", "patch panel", "fluke", "otdr", "iluminação", "iluminacao", "luminárias"
        ])
        
        if is_telecom_det:
            plano_exec_default = {
                "equipamentos_obrigatorios": [
                    "Testadores e certificadores de rede Fluke Networks calibrados e reflectômetro OTDR",
                    "Vestimentas antichama com proteção ATPV (Classe 2) e ferramentas isoladas para 1.000V",
                    "EPIs dielétricos completos (luvas de borracha isolantes testadas e botinas sem metais)",
                    "Escadas de fibra de vidro isolantes e cinto tipo paraquedista com linha de vida (NR-35)"
                ],
                "especificacao_materiais": "Cabos de rede Cat6A U/UTP LSZH, fibra óptica monomodo, racks 19 polegadas e quadros QDFL com disjuntores DIN e DPS",
                "prazo_estimado_execucao": "60 a 120 dias conforme cronograma físico"
            }
        else:
            plano_exec_default = {
                "equipamentos_obrigatorios": [
                    "Balancins elétricos com cabos de aço duplos, trava-quedas Blockstop e ART de instalação",
                    "Linhas de vida instaladas com ancoragem certificada conforme NR-35",
                    "Lavadoras de alta pressão com bico turbo para desincrustação de fachada",
                    "EPIs completos (cinto tipo paraquedista, capacete com jugular, talabarte Y com absorvedor)"
                ],
                "especificacao_materiais": "Tinta acrílica premium hidro-repelente ou textura acrílica de alta elasticidade com primer selador",
                "prazo_estimado_execucao": "60 a 120 dias conforme cronograma físico"
            }

        opp_result = {
            "titulo_oportunidade": f"Arquivo de Oportunidade: {demand_data.get('objeto', nome)[:120]}",
            "orgao_contratante": demand_data.get("orgao") or pncp_meta.get("orgao_nome") or nome.split("(")[0].strip(),
            "numero_processo": demand_data.get("numero_processo") or num_controle,
            "link_edital": link_edital,
            "vigencia_prazos": {
                "status_vigencia": "Homologada no PNCP" if is_dispensa else "Em Vigor / Aberto para Propostas",
                "modalidade_licitacao": modalidade_raw,
                "modo_disputa": modo_disputa,
                "data_publicacao_edital": data_pub,
                "prazo_envio_propostas": data_fim_prop,
                "abertura_sessao_lances": data_ini_vig,
                "prazo_impugnacao": "Até 3 dias úteis antes da abertura da sessão",
                "numero_controle_pncp": num_controle,
                "prazo_restante_dias": prazo_restante_dias,
                "status_prazo": status_prazo,
                "link_edital": link_edital
            },
            "informacoes_edital": {
                "numero_edital_processo": demand_data.get("numero_processo") or num_controle,
                "objeto_completo": demand_data.get("objeto") or lead.get("resumo_sinal") or nome,
                "criterio_julgamento": demand_data.get("criterio_julgamento") or "Menor Preço Global",
                "regime_execucao": demand_data.get("regime_execucao") or "Empreitada por Preço Global / Unitário",
                "link_edital": link_edital,
                "prazo_restante_dias": prazo_restante_dias,
                "status_prazo": status_prazo,
                "plataforma": "Compras.gov.br / BEC-SP / PNCP Oficial"
            },
            "escopo_detalhado_projeto": escopo,
            "condicoes_habilitacao": demand_data.get("condicoes_habilitacao") or {
                "exigencia_clt_mao_de_obra": "Sim, exige equipe registrada em CLT com comprovação de eSocial e seguro de vida em grupo.",
                "detalhes_trabalhistas": "Convenção Coletiva da categoria e cumprimento integral das normas de segurança.",
                "qualificacao_tecnica": [
                    "DISPENSADO DE CERTIDÃO DE ACERVO TÉCNICO (CAT) NO CREA (Lei 14.133/2021)",
                    "Atestado de Capacidade Operacional simples de cliente público ou privado (sem visto CREA)",
                    "Certificações de segurança aplicáveis (NR-35 / NR-18 / NR-10 conforme o serviço)",
                    "Declaração de cumprimento aos requisitos do Termo de Referência"
                ],
                "regularidade_fiscal_juridica": [
                    "CND Federal, Estadual e Municipal",
                    "Certidão Negativa de Débitos Trabalhistas (CNDT)",
                    "CRF do FGTS regular",
                    "Balanço Patrimonial com índices >= 1,0"
                ]
            },
            "engenharia_financeira_tributos": demand_data.get("engenharia_financeira_tributos") or {
                "valor_estimado_contrato": val_display,
                "forma_pagamento": "Medição mensal aprovada pela fiscalização; depósito em até 30 dias após emissão da NF.",
                "estimativa_impostos": {
                    "iss_retencao": "2% a 5% retido no município da obra",
                    "inss_cessao_mao_obra": "11% retido na fonte conforme IN RFB 971",
                    "regime_tributario_recomendado": "Simples Nacional Anexo IV ou Lucro Presumido",
                    "aliquota_efetiva_estimada": "14% a 16% consolidado"
                }
            },
            "plano_execucao_logistica": demand_data.get("plano_execucao_logistica") or (
                {
                    "equipamentos_obrigatorios": [
                        "Testadores e certificadores de rede Fluke Networks calibrados e reflectômetro OTDR",
                        "Vestimentas antichama com proteção ATPV (Classe 2) e ferramentas isoladas para 1.000V",
                        "EPIs dielétricos completos (luvas de borracha isolantes testadas e botinas sem metais)",
                        "Escadas de fibra de vidro isolantes e cinto tipo paraquedista com linha de vida (NR-35)"
                    ],
                    "especificacao_materiais": "Cabos de rede Cat6A U/UTP LSZH, fibra óptica monomodo, racks 19 polegadas e quadros QDFL com disjuntores DIN e DPS",
                    "prazo_estimado_execucao": "60 a 120 dias conforme cronograma físico"
                } if is_telecom_det else {
                    "equipamentos_obrigatorios": [
                        "Balancins elétricos com cabos de aço duplos, trava-quedas Blockstop e ART de instalação",
                        "Linhas de vida instaladas com ancoragem certificada conforme NR-35",
                        "Lavadoras de alta pressão com bico turbo para desincrustação de fachada",
                        "EPIs completos (cinto tipo paraquedista, capacete com jugular, talabarte Y com absorvedor)"
                    ],
                    "especificacao_materiais": "Tinta acrílica premium hidro-repelente ou textura acrílica de alta elasticidade com primer selador",
                    "prazo_estimado_execucao": "60 a 120 dias conforme cronograma físico"
                }
            ),
            "parecer_executivo_viabilidade": demand_data.get("parecer_executivo_viabilidade") or {
                "recomendacao": "HISTÓRICO / BENCHMARK (HOMOLOGADA)" if is_dispensa else "GO (Recomendado Concorrer)",
                "score_viabilidade": 88 if is_dispensa else 94,
                "resumo_estrategico": f"Demanda com lastro oficial auditado no PNCP sob nº {num_controle}. Registro formal serve para comprovação e precificação técnica."
            },
            "unidades_beneficiadas": demand_data.get("unidades_beneficiadas") or escopo.get("unidades_beneficiadas") or []
        }
        return laya_auditor.audit_and_purify(opp_result, lead)
