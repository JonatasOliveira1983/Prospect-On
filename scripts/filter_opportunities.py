import json

with open("scripts/sd_opportunities_raw.json", "r", encoding="utf-8") as f:
    items = json.load(f)

print(f"Total: {len(items)}")

classified = []
for it in items:
    desc = it.get("desc", "")
    desc_l = desc.lower()
    
    # Categorize
    is_telecom = any(k in desc_l for k in ["cabeamento", "rede logica", "fibra", "telecom", "dados"])
    is_eletrica = any(k in desc_l for k in ["eletric", "subestacao", "iluminacao", "transformador", "qgbt", "painel", "spda", "energia"])
    is_demo = any(k in desc_l for k in ["dedicacao exclusiva", "posto", "residente", "mao de obra", "artifice", "oficial de manutencao", "eletricista"])
    
    cat = []
    if is_demo:
        cat.append("MÃO DE OBRA / POSTO RESIDENTE")
    if is_telecom:
        cat.append("TELECOM / REDE LÓGICA")
    if is_eletrica:
        cat.append("ELÉTRICA")
    
    cat_str = " + ".join(cat) if cat else "OUTROS"
    
    classified.append({
        "categoria": cat_str,
        "modalidade": it.get("modalidade"),
        "orgao": it.get("orgao"),
        "municipio": it.get("municipio"),
        "uf": it.get("uf"),
        "valor": it.get("valor"),
        "fim": it.get("fim"),
        "tem_res": it.get("tem_res"),
        "cancelado": it.get("cancelado"),
        "desc": desc,
        "url": it.get("url"),
        "data_pub": it.get("data_pub"),
        "title": it.get("title")
    })

# Save categorized
with open("scripts/sd_opportunities_classified.json", "w", encoding="utf-8") as f:
    json.dump(classified, f, ensure_ascii=False, indent=2)

print(f"Classified {len(classified)} items.")
for i, c in enumerate(classified[:30]):
    print(f"[{i+1}] [{c['categoria']}] {c['modalidade']} - {c['orgao']} ({c['municipio']}/{c['uf']})")
    print(f"    Valor: R$ {c['valor']} | Fim: {c['fim']} | Tem Res: {c['tem_res']}")
    print(f"    Objeto: {c['desc'][:130]}...")
    print(f"    Link: {c['url']}")
    print("-" * 60)
