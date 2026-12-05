import json
import re

for json_path in ["dados_20_obras.json", "backend/dados_20_obras.json"]:
    with open(json_path, "r", encoding="utf-8") as f:
        obras = json.load(f)
    for o in obras:
        if o.get("codigo") == "OP003":
            o["prazoSessao"] = "19/11/2026 às 10:00"
            o["atestadoStatus"] = "Apto c/ Risco de Recurso"
            o["atestadoMetragemMinima"] = "Sem % fixo (3.493 m² obra vs 350 m² atestado)"
            o["motivo_aptidao"] = "APTO COM RISCO DE RECURSO POR METRAGEM: O Edital (Item 9.2.4.1) não fixou barreira percentual (ex: 50%), apenas exigiu atestado compatível. A supervisão de Engenheiro Civil com ART (Item 5.15 do TR) é 100% atendida pelo engenheiro da Base Forte. Contudo, como a área da obra é de 3.493 m² e o atestado Delva possui 350 m² (~10%), há risco real de questionamento/recurso por parte do 2º colocado quanto à proporcionalidade quantitativa em patrimônio histórico (COMPHAC)."
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(obras, f, ensure_ascii=False, indent=2)
    print("Updated", json_path)

# Update page.tsx
page_path = "frontend/app/(system)/captacao-oportunidades/page.tsx"
with open(page_path, "r", encoding="utf-8") as f:
    page_content = f.read()

with open("dados_20_obras.json", "r", encoding="utf-8") as f:
    obras = json.load(f)
json_str = json.dumps(obras, ensure_ascii=False, indent=2)

pattern = r"(const OPORTUNIDADES_DATA: OportunidadeObra\[\] = )\[[\s\S]*?\];\n\nexport default function"
replacement = rf"\g<1>{json_str};\n\nexport default function"
new_content = re.sub(pattern, replacement, page_content)

with open(page_path, "w", encoding="utf-8") as f:
    f.write(new_content)
print("Updated page.tsx successfully.")
