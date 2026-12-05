# -*- coding: utf-8 -*-
import json

with open('dados_20_obras.json', 'r', encoding='utf-8') as f:
    obras = json.load(f)

page_p = r'frontend/app/(system)/captacao-oportunidades/page.tsx'
with open(page_p, 'r', encoding='utf-8') as f:
    text = f.read()

start_marker = "const OPORTUNIDADES_DATA: OportunidadeObra[] = ["
end_marker = "export default function CaptacaoOportunidades() {"

if end_marker not in text:
    end_marker = "function CaptacaoOportunidades() {"

start_idx = text.find(start_marker)
end_idx = text.find(end_marker)

if start_idx == -1 or end_idx == -1:
    print("Markers not found!")
    exit(1)

json_str = json.dumps(obras, ensure_ascii=False, indent=2)

new_text = text[:start_idx] + f"const OPORTUNIDADES_DATA: OportunidadeObra[] = {json_str};\n\n" + text[end_idx:]

with open(page_p, 'w', encoding='utf-8') as f:
    f.write(new_text)

print("page.tsx atualizado com sucesso!")
