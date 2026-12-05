import json

with open('dados_20_obras.json', 'r', encoding='utf-8') as f:
    audited_data = json.load(f)

json_str = json.dumps(audited_data, ensure_ascii=False, indent=2)

with open('frontend/app/(system)/captacao-oportunidades/page.tsx', 'r', encoding='utf-8') as f:
    content = f.read()

# 1. Update OportunidadeObra interface
interface_target = """interface OportunidadeObra {
  id: string;"""

interface_replacement = """interface OportunidadeObra {
  id: string;
  codigo?: string;
  status_aptidao?: "APTO" | "INAPTO";
  motivo_aptidao?: string;
  auditoria_ref?: string;
  arquivo_edital_principal?: string;
  itens?: any[];"""

if interface_target in content:
    content = content.replace(interface_target, interface_replacement, 1)

# 2. Replace OPORTUNIDADES_DATA block
start_marker = "const OPORTUNIDADES_DATA: OportunidadeObra[] = ["
end_marker = "];\n\nexport default function CaptacaoOportunidades()"

s_pos = content.find(start_marker)
e_pos = content.find(end_marker)

if s_pos != -1 and e_pos != -1:
    new_data_block = f"const OPORTUNIDADES_DATA: OportunidadeObra[] = {json_str}"
    content = content[:s_pos] + new_data_block + content[e_pos:]
    print("Replaced OPORTUNIDADES_DATA successfully!")
else:
    print("Could not find OPORTUNIDADES_DATA markers!")

with open('frontend/app/(system)/captacao-oportunidades/page.tsx', 'w', encoding='utf-8') as f:
    f.write(content)

print("Updated page.tsx with clean audited data!")
