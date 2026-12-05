import json
import re

# 1. Update route.ts
route_path = "frontend/app/api/documentos-oportunidade/route.ts"
with open(route_path, "r", encoding="utf-8") as f:
    route_code = f.read()

route_code = route_code.replace(
    'const BASE_OPORTUNIDADES_DIR = path.resolve("C:/Users/jonat/Desktop/Oportunidades/Base_Forte/OBRAS");',
    'const BASE_OPORTUNIDADES_DIR = path.resolve("C:/Users/jonat/Desktop/Oportunidades");'
)

with open(route_path, "w", encoding="utf-8") as f:
    f.write(route_code)
print("Updated route.ts successfully.")

# 2. Filter and update dados_20_obras.json and backend/dados_20_obras.json
with open("dados_20_obras.json", "r", encoding="utf-8") as f:
    obras = json.load(f)

obras_4 = [o for o in obras if o.get("codigo") in ["OP003", "OP001", "OP002", "OP004"]]

folder_map = {
    "OP003": "01 - FCCR Sao Jose dos Campos - Pintura Cine Santana",
    "OP001": "02 - Camara Rio Grande da Serra - Pintura e Manutencao de Fachada",
    "OP002": "03 - Camara Municipal de Potim - Revitalizacao Plenario",
    "OP004": "04 - SSP SP - Pintura Predial Interna 40 BPMI"
}

# Sort by date: OP003 (19/11), OP001 (23/11), OP002 (25/11), OP004 (26/11)
ordem = ["OP003", "OP001", "OP002", "OP004"]
obras_4.sort(key=lambda x: ordem.index(x.get("codigo", "")))

for o in obras_4:
    cod = o.get("codigo")
    if cod in folder_map:
        o["pasta"] = folder_map[cod]

# Save to dados_20_obras.json and backend/dados_20_obras.json
with open("dados_20_obras.json", "w", encoding="utf-8") as f:
    json.dump(obras_4, f, ensure_ascii=False, indent=2)

with open("backend/dados_20_obras.json", "w", encoding="utf-8") as f:
    json.dump(obras_4, f, ensure_ascii=False, indent=2)

print("Saved 4 obras to dados_20_obras.json and backend/dados_20_obras.json.")

# 3. Update page.tsx
page_path = "frontend/app/(system)/captacao-oportunidades/page.tsx"
with open(page_path, "r", encoding="utf-8") as f:
    page_content = f.read()

json_str = json.dumps(obras_4, ensure_ascii=False, indent=2)
pattern = r"(const OPORTUNIDADES_DATA: OportunidadeObra\[\] = )\[[\s\S]*?\];\n\nexport default function"
replacement = rf"\g<1>{json_str};\n\nexport default function"
new_content = re.sub(pattern, replacement, page_content)

new_content = new_content.replace(
    "Todas Auditadas (13)",
    "Todas Auditadas (4)"
)
new_content = new_content.replace(
    "Descartadas pelo Escritório (9)",
    "Descartadas pelo Escritório (0)"
)

with open(page_path, "w", encoding="utf-8") as f:
    f.write(new_content)

print("Updated page.tsx successfully.")
