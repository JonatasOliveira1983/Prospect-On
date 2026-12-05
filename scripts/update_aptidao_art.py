import json
import os
import re

# 1. Load dados_20_obras.json
with open("dados_20_obras.json", "r", encoding="utf-8") as f:
    obras = json.load(f)

for o in obras:
    if o.get("codigo") == "OP003":
        o["status_aptidao"] = "APTO"
        o["atestadoMetragemMinima"] = "Atendido c/ ART CREA (Item 5.15)"
        o["atestadoStatus"] = "Apto com ART no CREA"
        o["motivo_aptidao"] = "APTO COM ART DO ENGENHEIRO CIVIL: O Item 5.15 do TR exige Responsável Técnico Engenheiro Civil com ART ativa no CREA. Com o Engenheiro da Base Forte emitindo a ART de execução, a empresa atende plenamente ao certame. O atestado da Delva (350 m²) comprova aptidão operacional em pintura e emassamento."
        o["auditoria_ref"] = "Auditado no Edital PE nº 90.019/2026 (93 folhas) e TR (Fls. 37-69). Viabilizado por ART no CREA."
        o["itens"] = [
            ["Item 5.36.5.1", "Pintura Geral em Alvenaria (Tinta Acrílica Premium Acetinado)", "m²", "3.493,00", "Fachada, laterais, fundos, plateia interna e bilheteria (Coral/Suvinil)"],
            ["Item 5.36.5.1", "Pintura em Tinta Esmalte Acetinado à Base de Água", "m²", "208,00", "Portas internas e gradil/portas metálicas (Edital Fl. 45)"],
            ["Item 5.36.5.1", "Fundo Preparador de Alvenaria, Madeira e Drywall", "m²", "199,00", "Alvenaria degradada, madeira e drywall (Edital Fl. 46)"],
            ["Item 5.31.3", "Hidrojateamento Mecânico Profissional de Alta Pressão", "m²", "135,00", "Piso de cimento rústico e escada de acesso (Edital Fl. 42)"],
            ["Item 5.31.8/12", "Remoção e Recomposição de Reboco c/ Argamassa Compatível", "m²", "101,00", "Remoção de reboco solto e chapisco fino (Edital Fl. 43)"],
            ["Item 5.30.6", "Tratamento de Umidade Ascendente por Capilaridade", "m²", "75,50", "Base das alvenarias da plateia do Teatro Cine Santana"],
            ["Item 10.1", "Verniz Marítimo Incolor (Suvinil) em Madeira", "m²", "51,00", "Portas externas frontais em madeira histórica"],
            ["Item 5.31.6", "Recuperação de Drywall do Ciclorama do Palco", "m²", "3,00", "Fundo do palco para projeções cênicas"],
            ["Item 12.2/3", "Limpeza Geral, Descarte Ecológico e Entrega da Obra", "Vb", "1,00", "Desmascaramento e entrega para uso público"]
        ]
        o["cenariosLucro"] = {
            "minimo": { "margem": "20.0% Líquido", "valor": 63690.28 },
            "medio": { "margem": "28.0% Líquido", "valor": 88832.82 },
            "maximo": { "margem": "35.0% Líquido", "valor": 113975.35 }
        }
        o["documentos"] = [
            { "nome": "Atestado de Capacidade Técnica Real (350 m² - Delva Metais)", "tipo": "Dossie", "arquivo": "00_OFICIAL_ATESTADO_CAPACIDADE_TECNICA_350M2.pdf" },
            { "nome": "Dossiê Técnico Base Forte (Escopo & Quantitativos)", "tipo": "Dossie", "arquivo": "03_Dossie_Completo_Base_Forte.pdf" },
            { "nome": "Edital Oficial Cine Santana (93 folhas)", "tipo": "Edital", "arquivo": "02_OFICIAL_01_PE90019_Edital_018_FCCR_2026_Pintura Cine Santana_04-11-2026.pdf.pdf" },
            { "nome": "Planilha A-2 Oficial FCCR", "tipo": "Outro", "arquivo": "02_OFICIAL_02_PLANILHA_A2_OFICIAL_PREENCHIMENTO_FCCR.xlsx" }
        ]

    elif o.get("codigo") == "OP004":
        o["status_aptidao"] = "APTO"
        o["atestadoMetragemMinima"] = "Atendido c/ ART CREA (Item 8.26)"
        o["atestadoStatus"] = "Apto com ART no CREA"
        o["motivo_aptidao"] = "APTO COM ART DO ENGENHEIRO CIVIL: O Item 8.26 do Edital exige Responsável Técnico com registro regular no CREA. Com a emissão da ART pelo Engenheiro Civil da Base Forte, a empresa cumpre a exigência técnica. O atestado da Delva (350 m²) comprova aptidão operacional em pintura interna."
        o["auditoria_ref"] = "Auditado no Caderno Oficial do Pregoeiro nº 81/2026 (Item 8.26). Viabilizado por ART no CREA."
        o["itens"] = [
            ["Item 1.1", "Pintura Látex Acrílica Lavável Premium em Paredes e Tetos", "m²", "2.430,00", "Alojamentos, salas de comando e corredores do quartel"],
            ["Item 1.2", "Tratamento Pontual de Fissuras e Trincas c/ Selante Elastomérico", "m", "180,00", "Alvenarias com recalque térmico"],
            ["Item 1.3", "Pintura em Esmalte Sintético Acetinado sobre Esquadrias Metálicas", "m²", "210,00", "Grades de proteção e portas de segurança"],
            ["Item 1.4", "Aplicação de Fundo Preparador Acrílico de Alta Penetração", "m²", "450,00", "Alvenarias reparadas e reboco novo"],
            ["Item 1.5", "Limpeza Geral e Remoção de Respingos c/ Descarte Licenciado", "Vb", "1,00", "Entrega dos blocos operacionais prontos para uso"]
        ]
        o["cenariosLucro"] = {
            "minimo": { "margem": "22.5% Líquido", "valor": 14834.02 },
            "medio": { "margem": "28.0% Líquido", "valor": 18460.12 },
            "maximo": { "margem": "35.0% Líquido", "valor": 23075.15 }
        }
        o["documentos"] = [
            { "nome": "Atestado de Capacidade Técnica Real (350 m² - Delva Metais)", "tipo": "Dossie", "arquivo": "00_OFICIAL_ATESTADO_CAPACIDADE_TECNICA_350M2.pdf" },
            { "nome": "Dossiê Técnico Base Forte (Escopo & Quantitativos)", "tipo": "Dossie", "arquivo": "03_Dossie_Completo_Base_Forte.pdf" },
            { "nome": "Caderno Oficial do Pregoeiro", "tipo": "Edital", "arquivo": "02_Caderno_Oficial_Edital_e_Anexos_Pregoeiro.pdf" },
            { "nome": "Dossiê Executivo 9 Folhas Auditado", "tipo": "Outro", "arquivo": "01_Dossie_Executivo_9_Folhas_Auditado.pdf" }
        ]

# Save to dados_20_obras.json
with open("dados_20_obras.json", "w", encoding="utf-8") as f:
    json.dump(obras, f, ensure_ascii=False, indent=2)

with open("backend/dados_20_obras.json", "w", encoding="utf-8") as f:
    json.dump(obras, f, ensure_ascii=False, indent=2)

print("Saved dados_20_obras.json and backend/dados_20_obras.json successfully.")

# Now update frontend/app/(system)/captacao-oportunidades/page.tsx
page_path = "frontend/app/(system)/captacao-oportunidades/page.tsx"
with open(page_path, "r", encoding="utf-8") as f:
    page_content = f.read()

# Replace OPORTUNIDADES_DATA in page_content
json_str = json.dumps(obras, ensure_ascii=False, indent=2)
# The array begins after "const OPORTUNIDADES_DATA: OportunidadeObra[] = " and ends before "\n\nexport default function"
pattern = r"(const OPORTUNIDADES_DATA: OportunidadeObra\[\] = )\[[\s\S]*?\];\n\nexport default function"
replacement = rf"\g<1>{json_str};\n\nexport default function"

new_content = re.sub(pattern, replacement, page_content)

# Update tab labels in page_content
new_content = new_content.replace(
    "100% Aptas para Disputa (2)",
    "Aptas para Disputa (4)"
)
new_content = new_content.replace(
    "Descartadas pelo Escritório (11)",
    "Descartadas pelo Escritório (9)"
)

with open(page_path, "w", encoding="utf-8") as f:
    f.write(new_content)

print("Updated page.tsx successfully.")
