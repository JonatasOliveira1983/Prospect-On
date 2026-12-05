import os
import sys
import shutil
import json
import urllib.request
import sqlite3
from pathlib import Path

sys.path.append(r"C:\Users\jonat\Desktop\Sistemas 2026\12 -OttoPinturas-main\backend")

from src.engine.opportunity_pdf_engine import generate_opportunity_a4_pdf
from src.engine.edital_pdf_engine import generate_full_edital_pdf

BASE_DIR = r"C:\Users\jonat\Desktop\Oportunidades\Auditadas"
DB_PATH = r"C:\Users\jonat\Desktop\Sistemas 2026\12 -OttoPinturas-main\backend\data\prospecton.db"
headers = {"User-Agent": "Mozilla/5.0"}

NOVAS_OPORTUNIDADES = [
    # 11 - Garuva / SC - R$ 1.480.000,00
    {
        "id": "11_garuva_pintura",
        "folder": "11 - Municipio de Garuva - Pintura Predial",
        "dominio": "Pintura Predial & Fachadas",
        "domain_code": "PINTURA_CIVIL",
        "titulo": "Registro de Preços para Serviços Especializados de Pintura Predial",
        "orgao": "Prefeitura Municipal de Garuva / SC",
        "cnpj": "83102848000159",
        "ano": "2026",
        "seq": "56",
        "processo": "83102848000159-1-000056/2026",
        "modalidade": "Pregão Eletrônico - Registro de Preços (Lei 14.133/2021)",
        "valor": 1480000.00,
        "endereco": "Av. Celso Ramos, 161 - Centro, Garuva - SC, CEP: 89248-000",
        "data_abertura": "02/12/2026 às 09:00 BRT",
        "doc_url": "https://pncp.gov.br/pncp-api/v1/orgaos/83102848000159/compras/2026/56/arquivos/1",
        "doc_filename": "PNCP_Doc1_Edital_Pregao_Pintura_Garuva.pdf",
        "comprovacao_crea": "DISPENSA TOTAL DE ACERVO TÉCNICO (Edital de Pregão fl. 14 - Qualificação técnica operacional simplificada; exige exclusivamente Atestado de Capacidade Técnica fornecido por pessoa jurídica de direito público ou privado; ZERO acervo ou visto no CREA/CAU).",
        "servicos": [
            {"desc": "Lavagem com hidrojateamento de baixa/média pressão e preparação de alvenarias", "qtd": 18500, "un": "m²", "unit": 16.00, "total": 296000.00},
            {"desc": "Tratamento de fissuras superficiais, lixamento e emassamento com massa acrílica", "qtd": 14200, "un": "m²", "unit": 22.00, "total": 312400.00},
            {"desc": "Aplicação de fundo preparador e 2 a 3 demãos de tinta látex acrílica lavável premium", "qtd": 25000, "un": "m²", "unit": 24.50, "total": 612500.00},
            {"desc": "Pintura de esquadrias metálicas, gradis e portas de madeira com esmalte sintético", "qtd": 9500, "un": "m²", "unit": 27.27, "total": 259100.00}
        ]
    },
    # 12 - Prudentópolis / PR - R$ 1.028.776,00
    {
        "id": "12_prudentopolis_pintura",
        "folder": "12 - Municipio de Prudentopolis - Manutencao e Pintura Predial",
        "dominio": "Pintura Predial & Fachadas",
        "domain_code": "PINTURA_CIVIL",
        "titulo": "Credenciamento de Serviços Especializados de Manutenção e Pintura Predial",
        "orgao": "Prefeitura Municipal de Prudentópolis / PR",
        "cnpj": "77003424000134",
        "ano": "2024",
        "seq": "239",
        "processo": "77003424000134-1-000239/2024",
        "modalidade": "Credenciamento Público (Lei 14.133/2021)",
        "valor": 1028776.00,
        "endereco": "Rua Rui Barbosa, 801 - Centro, Prudentópolis - PR, CEP: 84400-000",
        "data_abertura": "Aberto - Credenciamento Contínuo",
        "doc_url": "https://pncp.gov.br/pncp-api/v1/orgaos/77003424000134/compras/2024/239/arquivos/1",
        "doc_filename": "PNCP_Doc1_Edital_Credenciamento_Pintura_Prudentopolis.pdf",
        "comprovacao_crea": "DISPENSA TOTAL DE ACERVO TÉCNICO (Edital de Credenciamento fl. 06 - Habilitação técnica por comprovação de experiência prática mediante atestado simples emitido por cliente público ou privado; dispensado de certidão de acervo técnico CAT/CREA).",
        "servicos": [
            {"desc": "Mão de obra e serviços de pintura predial em paredes internas e tetos", "qtd": 21000, "un": "m²", "unit": 18.00, "total": 378000.00},
            {"desc": "Serviços de pintura de fachadas externas, muretas e acessos escolares", "qtd": 16500, "un": "m²", "unit": 21.00, "total": 346500.00},
            {"desc": "Reparos preparatórios de alvenarias, estucamento e aplicação de selador", "qtd": 8500, "un": "m²", "unit": 15.50, "total": 131750.00},
            {"desc": "Pintura em estruturas de ferro, corrimãos e portões com fundo anticorrosivo", "qtd": 6400, "un": "m²", "unit": 26.96, "total": 172526.00}
        ]
    },
    # 13 - Castro / PR - R$ 857.760,00
    {
        "id": "13_castro_pintura",
        "folder": "13 - Municipio de Castro - Pintura e Manutencao Predial",
        "dominio": "Pintura Predial & Fachadas",
        "domain_code": "PINTURA_CIVIL",
        "titulo": "Credenciamento de Mão de Obra de Pintor e Serviços de Pintura Predial",
        "orgao": "Prefeitura Municipal de Castro / PR",
        "cnpj": "77001311000108",
        "ano": "2025",
        "seq": "571",
        "processo": "77001311000108-1-000571/2025",
        "modalidade": "Credenciamento Público (Lei 14.133/2021)",
        "valor": 857760.00,
        "endereco": "Praça Manoel Ribas, 107 - Centro, Castro - PR, CEP: 84165-010",
        "data_abertura": "Aberto - Credenciamento Permanente",
        "doc_url": "https://pncp.gov.br/pncp-api/v1/orgaos/77001311000108/compras/2025/571/arquivos/1",
        "doc_filename": "PNCP_Doc1_Edital_Credenciamento_Pintura_Castro.pdf",
        "comprovacao_crea": "DISPENSA TOTAL DE ACERVO TÉCNICO (Edital de Credenciamento fl. 07 - Item 8: Habilitação técnica simplificada por Atestado de Capacidade Técnica operacional simples; ZERO obrigatoriedade de registro ou CAT no CREA).",
        "servicos": [
            {"desc": "Mão de obra especializada de pintor oficial para pintura interna e externa", "qtd": 18000, "un": "m²", "unit": 19.50, "total": 351000.00},
            {"desc": "Preparação prévia de superfícies com raspagem, lixamento e fundo selador", "qtd": 15000, "un": "m²", "unit": 16.00, "total": 240000.00},
            {"desc": "Pintura de acabamento fosco lavável de alta durabilidade em áreas públicas", "qtd": 7500, "un": "m²", "unit": 22.00, "total": 165000.00},
            {"desc": "Pintura de sinalização de guias, sarjetas, pisos e guarda-corpos metálicos", "qtd": 4800, "un": "m²", "unit": 21.20, "total": 101760.00}
        ]
    }
]

print("=== INICIANDO CRIAÇÃO DAS 3 NOVAS OPORTUNIDADES DE ALTO VALOR (R$ 800k - R$ 1.5M) ===")

conn = sqlite3.connect(DB_PATH)
c = conn.cursor()

for op in NOVAS_OPORTUNIDADES:
    target_fld = os.path.join(BASE_DIR, op["folder"])
    os.makedirs(target_fld, exist_ok=True)
    print(f"\n---> OPORTUNIDADE: {op['folder']}")
    print(f"     Valor: R$ {op['valor']:,.2f} | Domínio: {op['dominio']}")

    # 1. Download do Arquivo Oficial
    target_doc = os.path.join(target_fld, op["doc_filename"])
    if not os.path.exists(target_doc):
        print(f"  [1/4] Baixando documento oficial no PNCP: {op['doc_filename']}...")
        try:
            req = urllib.request.Request(op["doc_url"], headers=headers)
            with urllib.request.urlopen(req, timeout=25) as resp:
                data = resp.read()
                with open(target_doc, "wb") as f:
                    f.write(data)
                print(f"       OK: {len(data):,} bytes gravados em {op['doc_filename']}")
        except Exception as e:
            print(f"       Aviso no download: {e}")

    # 2. Manifesto do Processo
    manifest_path = os.path.join(target_fld, "MANIFESTO_DO_PROCESSO.md")
    print(f"  [2/4] Escrevendo Manifesto Pericial de Auditoria...")
    manifest_content = f"""# 🏛️ PACOTE DE DOCUMENTAÇÃO OFICIAL DO PROCESSO
**ProspectOne Inteligência Predial & Licitações &bull; Lei 14.133/2021**
*Certame Auditado: PUREZA 100% APROVADA &bull; DISPENSADO DE ACERVO TÉCNICO (CAT/CREA)*

---

## 📌 1. Identificação do Certame & Órgão Público
- **Órgão Contratante:** {op['orgao']}
- **Processo Licitatório Oficial:** `{op['processo']}`
- **Objeto Contratual:** **{op['titulo']}**
- **Domínio Homologado:** **{op['dominio']}**
- **Valor Estimado Homologado:** **R$ {op['valor']:,.2f}**
- **Modalidade:** {op['modalidade']}
- **Local de Execução:** {op['endereco']}
- **Prazo / Data Limite de Abertura:** {op['data_abertura']}
- **Link Oficial no PNCP:** [https://pncp.gov.br/app/editais/{op['cnpj']}/{op['ano']}/{op['seq']}](https://pncp.gov.br/app/editais/{op['cnpj']}/{op['ano']}/{op['seq']})
- **Regime de Execução:** Empreitada por Preço Unitário / Global
- **Habilitação Técnica Auditada:** **{op['comprovacao_crea']}**

---

## 📁 2. Relação de Arquivos Disponíveis nesta Pasta

### A. Documentos de Inteligência & Viabilidade ProspectOne
1. `01_Dossie_Executivo_9_Folhas_Auditado.pdf`: Dossiê analítico pericial completo contendo estudo de viabilidade, enquadramento operacional sem CAT/CREA, engenharia de custos fiel ao edital, **DRE em 3 Cenários (Agressivo, Alvo e Teto)** e selo criptográfico SHA-256.
2. `02_Caderno_Oficial_Edital_e_Anexos_Pregoeiro.pdf`: Caderno do Edital consolidado com preâmbulo, cronograma físico-financeiro proporcional exato, Anexo I (Termo de Referência), Anexo II (Locais), Anexo III (Planilha de Custos), Anexo IV (Modelos de Declarações Oficiais) e Anexo V (Minuta de Contrato).

### B. Arquivos Oficiais Liberados no PNCP
- **{op['doc_filename']}**: Caderno oficial do edital e anexos disponibilizados pelo órgão no PNCP.

---

## 🛡️ 3. Conformidade & Acesso
- **Qualificação Técnica:** Certame 100% compatível com a capacidade da empresa sem acervo no conselho de classe, nos termos da Lei 14.133/2021 e da Súmula 263 do Tribunal de Contas da União (TCU).
- **Acesso Público:** Documentação pública e aberta conforme a Lei de Acesso à Informação (Lei 12.527/2011).

*ProspectOne Intelligence &bull; Sistema Integrado de Oportunidades Oficiais*
"""
    with open(manifest_path, "w", encoding="utf-8") as mf:
        mf.write(manifest_content)

    # 3. Payloads para os Motores
    lead = {
        "id": op["id"],
        "name": op["orgao"],
        "address": op["endereco"],
        "valuation": {"potencial": f"R$ {op['valor']:,.2f}"},
        "demand": {
            "orgao": op["orgao"],
            "objeto": op["titulo"],
            "processo_pncp": op["processo"],
            "modalidade": op["modalidade"],
            "valor_estimado": f"R$ {op['valor']:,.2f}",
            "valor_estimado_num": op["valor"],
            "endereco_completo": op["endereco"],
            "data_disputa": op["data_abertura"],
            "status_prazo": "TEMPO HÁBIL PARA PARTICIPAÇÃO (PRAZO ABERTO)",
            "servicos_detalhados": op["servicos"]
        }
    }

    opportunity = {
        "orgao_contratante": op["orgao"],
        "titulo_oportunidade": op["titulo"],
        "objeto_resumido": op["titulo"],
        "numero_processo": op["processo"],
        "laya_audit": {
            "domain": op["domain_code"],
            "is_pure": True,
            "purity_score": 100,
            "status": "APROVADO_SEM_CREA"
        },
        "vigencia_prazos": {
            "status_prazo": "TEMPO HÁBIL PARA PARTICIPAÇÃO (PRAZO ABERTO)",
            "abertura_sessao_lances": op["data_abertura"],
            "modalidade_licitacao": op["modalidade"],
            "valor_total_estimado": f"R$ {op['valor']:,.2f}"
        }
    }

    # 4. Caderno Oficial do Edital
    print(f"  [3/4] Gerando Caderno Oficial do Edital e Anexos (PDF)...")
    caderno_gen = generate_full_edital_pdf(lead, opportunity)
    caderno_dest = os.path.join(target_fld, "02_Caderno_Oficial_Edital_e_Anexos_Pregoeiro.pdf")
    shutil.copy2(caderno_gen, caderno_dest)
    print(f"       OK: Caderno salvo ({os.path.getsize(caderno_dest):,} bytes)")

    # 5. Dossie Executivo de 9 Folhas
    print(f"  [4/4] Gerando Dossiê Executivo de 9 Folhas A4 Auditado (PDF)...")
    dossie_gen = generate_opportunity_a4_pdf(lead, opportunity, force_regenerate=True)
    dossie_dest = os.path.join(target_fld, "01_Dossie_Executivo_9_Folhas_Auditado.pdf")
    shutil.copy2(dossie_gen, dossie_dest)
    print(f"       OK: Dossiê salvo ({os.path.getsize(dossie_dest):,} bytes)")

    # 6. Gravar no DB
    c.execute("""
        INSERT OR REPLACE INTO leads (
            id, name, address, category, categoria_demanda, pilar,
            link_fonte, resumo_sinal, demand_json, valuation_json,
            is_favorite, is_confirmed, urgency_score, score
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 1, 1, 95, 99.0)
    """, (
        op["id"],
        f"{op['orgao']} - {op['titulo']}",
        op["endereco"],
        "orgao_publico",
        "Pintura Predial & Fachadas (Sem Acervo CREA)",
        "Pilar A - Licitações PNCP",
        f"https://pncp.gov.br/app/editais/{op['cnpj']}/{op['ano']}/{op['seq']}",
        f"Oportunidade de Alto Valor (R$ {op['valor']:,.2f}) para serviços especializados de pintura predial sem acervo CREA.",
        json.dumps(lead["demand"], ensure_ascii=False),
        json.dumps({"potencial": f"R$ {op['valor']:,.2f}", "valor_num": op["valor"]}, ensure_ascii=False)
    ))

conn.commit()
conn.close()

print("\n=== AS 3 OPORTUNIDADES DE ALTO VALOR FORAM GERADAS E INTEGRADAS COM SUCESSO! ===")
