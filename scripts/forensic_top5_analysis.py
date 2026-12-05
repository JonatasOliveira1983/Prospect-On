import os
import sys
import json
import re

base_dir = r"C:\Users\jonat\Desktop\SD Infinity\Oportunidades"

folders = [
    ("08", "08 - SAP SP - Cabeamento Estruturado"),
    ("09", "09 - PMESP Santo Andre - Manutencao Predial Canil BAEP"),
    ("10", "10 - Camara Rio Grande da Serra - Pintura e Impermeabilizacao"),
    ("11", "11 - SEDUC Osasco - Instalacao Luminarias e Eletrica"),
    ("12", "12 - USP SP - Diagnostico Eletrico e Termografia")
]

detailed_reports = {}

for fid, fld in folders:
    txt_path = os.path.join(base_dir, fld, "parsed_full_text.txt")
    if not os.path.exists(txt_path):
        continue
    with open(txt_path, "r", encoding="utf-8") as f:
        text = f.read()
        
    print(f"\n=======================================================")
    print(f"ANÁLISE FORENSE: {fld}")
    print(f"=======================================================")
    
    # 1. Edital / Processo / Órgão
    edital_m = re.findall(r'(?:PREG[ÃA]O\s+ELETR[ÔO]NICO|AVISO\s+DE\s+CONTRATA[ÇC][ÃA]O\s+DIRETA|DISPENSA)[^\n]{1,80}', text, re.IGNORECASE)
    proc_m = re.findall(r'(?:Processo|Proc\.)\s*(?:SEI|n[ºo°])?\s*[:\s]*([0-9\.\-\/]+)', text, re.IGNORECASE)
    
    # 2. Sessão / Data / Horário
    data_sessao = re.findall(r'.{0,60}(?:sess[ãa]o\s+p[úu]blica|abertura\s+das\s+propostas|disputa|encerramento).{0,100}', text, re.IGNORECASE)
    
    # 3. Valor Estimado
    valores = re.findall(r'.{0,60}(?:valor\s+total\s+estimado|or[çc]amento\s+estimado|valor\s+global|estimado\s+em\s+R\$|R\$\s*[\d\.,]+).{0,60}', text, re.IGNORECASE)
    
    # 4. Qualificação Técnica (Atestado, CREA, CFT, ART/CAT)
    qual_tec = re.findall(r'.{0,100}(?:capacidade\s+t[eé]cnico-operacional|capacidade\s+t[eé]cnico-profissional|registro\s+no\s+CREA|registro\s+no\s+CFT|acervo\s+t[eé]cnico|atestado.{1,40}compat[ií]vel).{0,150}', text, re.IGNORECASE)
    
    # 5. Qualificação Econômico-Financeira (Balanço, Capital, Índices)
    qual_fin = re.findall(r'.{0,100}(?:balan[çc]o\s+patrimonial|capital\s+social|patrim[ôo]nio\s+l[íi]quido|LG\s*>=|LC\s*>=|fal[êe]ncia).{0,150}', text, re.IGNORECASE)
    
    # 6. Local de Execução
    local_exec = re.findall(r'.{0,80}(?:local\s+de\s+execu[çc][ãa]o|endere[çc]o|sede|unidade|rua|avenida).{0,120}', text, re.IGNORECASE)
    
    detailed_reports[fid] = {
        "folder": fld,
        "edital_mentions": edital_m[:4],
        "proc_mentions": proc_m[:4],
        "sessao_snippets": data_sessao[:5],
        "valor_snippets": valores[:5],
        "qual_tec_snippets": qual_tec[:6],
        "qual_fin_snippets": qual_fin[:6],
        "local_snippets": local_exec[:4]
    }
    
    print(f"Edital: {edital_m[:2]}")
    print(f"Processo: {proc_m[:2]}")
    print(f"Sessão: {data_sessao[:2]}")
    print(f"Valores: {valores[:2]}")
    print(f"Técnica: {qual_tec[:2]}")
    print(f"Financeira: {qual_fin[:2]}")

with open("scripts/forensic_dissected_top5.json", "w", encoding="utf-8") as rf:
    json.dump(detailed_reports, rf, ensure_ascii=False, indent=2)

print("\nRelatório preliminar de dissecação salvo em scripts/forensic_dissected_top5.json")
