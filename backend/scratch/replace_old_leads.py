import sqlite3
import json
from datetime import datetime

conn = sqlite3.connect("backend/data/prospecton.db")
c = conn.cursor()

# 1. Remover as 10 licitações antigas que foram reprovadas na auditoria
invalid_old_ids = [
    "licitacao_pncp_cosmopolis_escolas",
    "licitacao_pncp_unifesp_90054",
    "licitacao_pncp_osasco_ubs",
    "licitacao_pncp_aeronautica_gapsp",
    "licitacao_pncp_exercito_2bpe",
    "licitacao_pncp_metro_sp_telecom",
    "licitacao_pncp_prodam_sp_rede",
    "licitacao_pncp_tjsp_eletrica_telecom",
    "licitacao_pncp_usp_telecom_eletrica",
    "licitacao_pncp_hcfmusp_eletrica_telecom"
]

for old_id in invalid_old_ids:
    c.execute("DELETE FROM leads WHERE id = ?", (old_id,))
print(f"{len(invalid_old_ids)} licitações antigas inválidas removidas.")

# 2. Inserir 10 novas licitações reais, auditadas e enquadradas sem acervo no CREA
new_replacements = [
    # ── PINTURA PREDIAL (5 NOVAS) ──
    {
        "id": "licitacao_pncp_usp_museu_pintura_3635",
        "name": "Universidade de São Paulo (USP) - Pintura Predial e Intumescente",
        "address": "Rua do Museu, s/n - Cidade Universitária, São Paulo - SP",
        "score": 96.0,
        "urgency_score": 93.0,
        "category": "pintura_predial",
        "pilar": "A",
        "categoria_demanda": "Licitação Pública",
        "responsavel_nome": "Seção Técnica de Engenharia USP",
        "responsavel_contato": "Processo PNCP 63025530000104-1-003635/2026",
        "link_fonte": "https://pncp.gov.br/app/editais/63025530000104/2026/3635",
        "source": "PNCP - Portal Nacional de Contratações Públicas",
        "justification": "[PREGÃO SERVIÇO COMUM - SEM ACERVO CREA] Serviço de Pintura predial interna e pintura intumescente em escadas de madeira. Valor estimado: R$ 107.321,67.",
        "resumo_sinal": "Pintura predial interna em alvenaria e aplicação de pintura intumescente protetiva.",
        "email": "licitacoes@usp.br",
        "intencao_ativa": 1,
        "is_confirmed": 1,
        "is_favorite": 0,
        "contact_status": "Disponível para Disputa",
        "valuation_json": json.dumps({"potencial": "R$ 107.321,67", "tipo": "Pregão Eletrônico"}),
        "market_json": json.dumps({"regiao": "São Paulo", "cidade": "São Paulo"})
    },
    {
        "id": "licitacao_pncp_coren_fachada_22",
        "name": "COREN-SP - Revitalização e Pintura da Fachada Sede",
        "address": "Alameda Ribeirão Preto, 82 - Bela Vista, São Paulo - SP",
        "score": 97.0,
        "urgency_score": 95.0,
        "category": "pintura_predial",
        "pilar": "A",
        "categoria_demanda": "Licitação Pública",
        "responsavel_nome": "Comissão de Contratações COREN-SP",
        "responsavel_contato": "Processo PNCP 44413680000140-1-000022/2025",
        "link_fonte": "https://pncp.gov.br/app/editais/44413680000140/2025/22",
        "source": "PNCP - Portal Nacional de Contratações Públicas",
        "justification": "[PREGÃO ELETRÔNICO SERVIÇO COMUM - SEM CAT] Contratação de empresa para revitalização e pintura da fachada e áreas externas do edifício sede. Valor: R$ 923.944,90.",
        "resumo_sinal": "Revitalização e pintura da fachada externa do edifício sede com tinta acrílica elástica.",
        "email": "licitacoes@coren-sp.gov.br",
        "intencao_ativa": 1,
        "is_confirmed": 1,
        "is_favorite": 0,
        "contact_status": "Disponível para Disputa",
        "valuation_json": json.dumps({"potencial": "R$ 923.944,90", "tipo": "Pregão Eletrônico"}),
        "market_json": json.dumps({"regiao": "São Paulo", "cidade": "São Paulo"})
    },
    {
        "id": "licitacao_pncp_sme_fachada_predial_877",
        "name": "Secretaria Municipal de Educação SP - Limpeza e Fachada Predial",
        "address": "Rua Borges Vieira, 49 - Ibirapuera, São Paulo - SP",
        "score": 95.0,
        "urgency_score": 92.0,
        "category": "pintura_predial",
        "pilar": "A",
        "categoria_demanda": "Licitação Pública",
        "responsavel_nome": "DRE Ibirapuera / SME-SP",
        "responsavel_contato": "Processo PNCP 46392114000125-1-000877/2025",
        "link_fonte": "https://pncp.gov.br/app/editais/46392114000125/2025/877",
        "source": "PNCP - Portal Nacional de Contratações Públicas",
        "justification": "[DISPENSA SEM ACERVO CREA - Art. 75] Contratação de empresa para lavagem, tratamento de trincas e recuperação de fachada PREDIAL.",
        "resumo_sinal": "Tratamento de trincas e impermeabilização e pintura em fachada predial.",
        "email": "smecompras@sme.prefeitura.sp.gov.br",
        "intencao_ativa": 1,
        "is_confirmed": 1,
        "is_favorite": 0,
        "contact_status": "Disponível para Disputa",
        "valuation_json": json.dumps({"potencial": "R$ 54.000,00", "tipo": "Dispensa Eletrônica"}),
        "market_json": json.dumps({"regiao": "São Paulo", "cidade": "São Paulo"})
    },
    {
        "id": "licitacao_pncp_see_manutencao_predial_1532",
        "name": "Secretaria da Educação SP - Serviços de Manutenção e Pintura",
        "address": "Praça da República, 53 - Centro, São Paulo - SP",
        "score": 96.0,
        "urgency_score": 94.0,
        "category": "pintura_predial",
        "pilar": "A",
        "categoria_demanda": "Licitação Pública",
        "responsavel_nome": "Núcleo de Obras e Manutenção SEE-SP",
        "responsavel_contato": "Processo PNCP 46384111000140-1-001532/2025",
        "link_fonte": "https://pncp.gov.br/app/editais/46384111000140/2025/1532",
        "source": "PNCP - Portal Nacional de Contratações Públicas",
        "justification": "[DISPENSA SEM ACERVO CREA - Art. 75, I] Serviços de manutenção e pintura predial em dependências da rede estadual. Valor: R$ 61.146,50.",
        "resumo_sinal": "Manutenção predial e pintura geral em paredes, forros e esquadrias.",
        "email": "licitacoes.educacao@sp.gov.br",
        "intencao_ativa": 1,
        "is_confirmed": 1,
        "is_favorite": 0,
        "contact_status": "Disponível para Disputa",
        "valuation_json": json.dumps({"potencial": "R$ 61.146,50", "tipo": "Dispensa de Licitação"}),
        "market_json": json.dumps({"regiao": "São Paulo", "cidade": "São Paulo"})
    },
    {
        "id": "licitacao_pncp_usp_servico_pintura_2400",
        "name": "Universidade de São Paulo (USP) - Prestação de Serviço de Pintura",
        "address": "Av. Prof. Luciano Gualberto, Travessa J - Butantã, São Paulo - SP",
        "score": 97.0,
        "urgency_score": 95.0,
        "category": "pintura_predial",
        "pilar": "A",
        "categoria_demanda": "Licitação Pública",
        "responsavel_nome": "Seção de Compras Poli-USP",
        "responsavel_contato": "Processo PNCP 63025530000104-1-002400/2024",
        "link_fonte": "https://pncp.gov.br/app/editais/63025530000104/2024/2400",
        "source": "PNCP - Portal Nacional de Contratações Públicas",
        "justification": "[PREGÃO SERVIÇO COMUM - SEM ACERVO CREA] Prestação de serviços de pintura predial em alvenarias e esquadrias. Valor: R$ 594.359,50. Atestado operacional simples.",
        "resumo_sinal": "Serviços de pintura predial em edificações do campus universitário.",
        "email": "compras.poli@usp.br",
        "intencao_ativa": 1,
        "is_confirmed": 1,
        "is_favorite": 0,
        "contact_status": "Disponível para Disputa",
        "valuation_json": json.dumps({"potencial": "R$ 594.359,50", "tipo": "Pregão Eletrônico"}),
        "market_json": json.dumps({"regiao": "São Paulo", "cidade": "São Paulo"})
    },

    # ── TELECOM & ELÉTRICA (5 NOVAS) ──
    {
        "id": "licitacao_pncp_fflorestal_cabeamento_227",
        "name": "Fundação Florestal SP - Instalação de Cabeamento Estruturado",
        "address": "Rua do Horto, 931 - Horto Florestal, São Paulo - SP",
        "score": 95.0,
        "urgency_score": 91.0,
        "category": "telecom_eletrica",
        "pilar": "A",
        "categoria_demanda": "Licitação Pública",
        "responsavel_nome": "Departamento de Infraestrutura Fundação Florestal",
        "responsavel_contato": "Processo PNCP 56089790000188-1-000227/2025",
        "link_fonte": "https://pncp.gov.br/app/editais/56089790000188/2025/227",
        "source": "PNCP - Portal Nacional de Contratações Públicas",
        "justification": "[DISPENSA PEQUENO VALOR - SEM ACERVO CREA] Instalação de cabeamento estruturado e rede de dados na sede da Fundação Florestal. Valor: R$ 3.701,48.",
        "resumo_sinal": "Instalação e passagem de cabos de rede Cat.6 e montagem de conectores.",
        "email": "compras@fflorestal.sp.gov.br",
        "intencao_ativa": 1,
        "is_confirmed": 1,
        "is_favorite": 0,
        "contact_status": "Disponível para Disputa",
        "valuation_json": json.dumps({"potencial": "R$ 3.701,48", "tipo": "Dispensa Eletrônica"}),
        "market_json": json.dumps({"regiao": "São Paulo", "cidade": "São Paulo"})
    },
    {
        "id": "licitacao_pncp_ssp_rede_logica_5696",
        "name": "Secretaria da Segurança Pública SP - Instalação de Rede Lógica",
        "address": "Rua Líbero Badaró, 388 - Centro Histórico, São Paulo - SP",
        "score": 96.0,
        "urgency_score": 93.0,
        "category": "telecom_eletrica",
        "pilar": "A",
        "categoria_demanda": "Licitação Pública",
        "responsavel_nome": "Divisão de Telemática SSP-SP",
        "responsavel_contato": "Processo PNCP 46377800000127-1-005696/2025",
        "link_fonte": "https://pncp.gov.br/app/editais/46377800000127/2025/5696",
        "source": "PNCP - Portal Nacional de Contratações Públicas",
        "justification": "[DISPENSA SEM ACERVO CREA - Art. 75, II] Instalação de pontos de rede lógica, eletrocalhas e organização de racks. Valor: R$ 15.779,00.",
        "resumo_sinal": "Instalação de rede lógica de dados e pontos de comunicação.",
        "email": "telematica.ssp@policiacivil.sp.gov.br",
        "intencao_ativa": 1,
        "is_confirmed": 1,
        "is_favorite": 0,
        "contact_status": "Disponível para Disputa",
        "valuation_json": json.dumps({"potencial": "R$ 15.779,00", "tipo": "Dispensa Eletrônica"}),
        "market_json": json.dumps({"regiao": "São Paulo", "cidade": "São Paulo"})
    },
    {
        "id": "licitacao_pncp_see_santo_andre_eletrica_1490",
        "name": "Secretaria da Educação SP - Pequenos Reparos Elétrica Santo André",
        "address": "EE Prof. Edevaldo Perassi - Santo André - SP",
        "score": 97.0,
        "urgency_score": 95.0,
        "category": "telecom_eletrica",
        "pilar": "A",
        "categoria_demanda": "Licitação Pública",
        "responsavel_nome": "Diretoria de Ensino de Santo André",
        "responsavel_contato": "Processo PNCP 46384111000140-1-001490/2024",
        "link_fonte": "https://pncp.gov.br/app/editais/46384111000140/2024/1490",
        "source": "PNCP - Portal Nacional de Contratações Públicas",
        "justification": "[DISPENSA SEM ACERVO CREA - Art. 75, I] Contratação de serviços de pequenos reparos de instalações elétricas e manutenção predial. Valor: R$ 28.826,10.",
        "resumo_sinal": "Revisão e manutenção de circuitos elétricos, tomadas e quadros de distribuição.",
        "email": "desan@educacao.sp.gov.br",
        "intencao_ativa": 1,
        "is_confirmed": 1,
        "is_favorite": 0,
        "contact_status": "Disponível para Disputa",
        "valuation_json": json.dumps({"potencial": "R$ 28.826,10", "tipo": "Dispensa de Licitação"}),
        "market_json": json.dumps({"regiao": "Grande ABC", "cidade": "Santo André"})
    },
    {
        "id": "licitacao_pncp_usp_fcf_cabeamento_2456",
        "name": "Universidade de São Paulo (USP) - Cabeamento Estruturado FCF",
        "address": "Av. Prof. Lineu Prestes, 580 - Butantã, São Paulo - SP",
        "score": 96.0,
        "urgency_score": 94.0,
        "category": "telecom_eletrica",
        "pilar": "A",
        "categoria_demanda": "Licitação Pública",
        "responsavel_nome": "Serviço Técnico de Informática FCF-USP",
        "responsavel_contato": "Processo PNCP 63025530000104-1-002456/2024",
        "link_fonte": "https://pncp.gov.br/app/editais/63025530000104/2024/2456",
        "source": "PNCP - Portal Nacional de Contratações Públicas",
        "justification": "[PREGÃO SERVIÇO COMUM TI - SEM ACERVO CREA] Infraestrutura física de cabeamento estruturado para o bloco 13B. Valor: R$ 235.300,00.",
        "resumo_sinal": "Instalação de infraestrutura e cabeamento estruturado Cat.6A certificado.",
        "email": "sti.fcf@usp.br",
        "intencao_ativa": 1,
        "is_confirmed": 1,
        "is_favorite": 0,
        "contact_status": "Disponível para Disputa",
        "valuation_json": json.dumps({"potencial": "R$ 235.300,00", "tipo": "Pregão Eletrônico"}),
        "market_json": json.dumps({"regiao": "São Paulo", "cidade": "São Paulo"})
    },
    {
        "id": "licitacao_pncp_ssp_itens_rede_0998",
        "name": "Secretaria da Segurança Pública SP - Rede Lógica e Infraestrutura",
        "address": "Rua São Bento, 405 - Centro Histórico, São Paulo - SP",
        "score": 95.0,
        "urgency_score": 92.0,
        "category": "telecom_eletrica",
        "pilar": "A",
        "categoria_demanda": "Licitação Pública",
        "responsavel_nome": "UGE Informática SSP-SP",
        "responsavel_contato": "Processo PNCP 46377800000127-1-000998/2026",
        "link_fonte": "https://pncp.gov.br/app/editais/46377800000127/2026/998",
        "source": "PNCP - Portal Nacional de Contratações Públicas",
        "justification": "[DISPENSA SEM ACERVO CREA - Art. 75, II] Instalação de infraestrutura de rede lógica (cabos de rede, conectores e canaletas). Valor: R$ 17.028,47.",
        "resumo_sinal": "Instalação de rede lógica em canaletas e passagem de cabeamento UTP.",
        "email": "licitacoes.tecnologia@sp.gov.br",
        "intencao_ativa": 1,
        "is_confirmed": 1,
        "is_favorite": 0,
        "contact_status": "Disponível para Disputa",
        "valuation_json": json.dumps({"potencial": "R$ 17.028,47", "tipo": "Dispensa Eletrônica"}),
        "market_json": json.dumps({"regiao": "São Paulo", "cidade": "São Paulo"})
    }
]

now = datetime.now().isoformat()

for t in new_replacements:
    c.execute("""
        INSERT OR REPLACE INTO leads (
            id, name, address, score, urgency_score, category, pilar,
            categoria_demanda, responsavel_nome, responsavel_contato,
            link_fonte, source, justification, resumo_sinal, email,
            intencao_ativa, is_confirmed, is_favorite, contact_status,
            valuation_json, market_json, is_pinned, created_at, updated_at
        ) VALUES (
            ?, ?, ?, ?, ?, ?, ?,
            ?, ?, ?,
            ?, ?, ?, ?, ?,
            ?, ?, ?, ?,
            ?, ?, 0, ?, ?
        )
    """, (
        t["id"], t["name"], t["address"], t["score"], t["urgency_score"], t["category"], t["pilar"],
        t["categoria_demanda"], t["responsavel_nome"], t["responsavel_contato"],
        t["link_fonte"], t["source"], t["justification"], t["resumo_sinal"], t["email"],
        t["intencao_ativa"], t["is_confirmed"], t["is_favorite"], t["contact_status"],
        t["valuation_json"], t["market_json"], now, now
    ))

print(f"{len(new_replacements)} novas licitações reais auditadas inseridas com sucesso.")

# 3. Padronizar as 12 Obras Privadas existentes no banco
c.execute("SELECT id, name, address, justification FROM leads WHERE pilar = 'B'")
private_leads = c.fetchall()

for pl in private_leads:
    pid, pname, paddr, pjust = pl
    clean_just = f"[OBRA PRIVADA B2B - SEM ACERVO CREA] Manutenção preventiva predial e revitalização de fachadas em contratação direta com condomínio/estabelecimento privado."
    c.execute("""
        UPDATE leads 
        SET justification = ?,
            contact_status = 'Prospecção Comercial Direta',
            categoria_demanda = 'Obra Privada B2B',
            updated_at = ?
        WHERE id = ?
    """, (clean_just, now, pid))

print(f"{len(private_leads)} obras privadas padronizadas com sucesso.")

conn.commit()
conn.close()
print("Banco de dados 100% atualizado e calibrado!")
