import urllib.request
import json
import os

target_ops = [
    {
        'id': '01_penapolis_cadeia',
        'cidade': 'Penápolis',
        'orgao': 'SSP-SP / Cadeia Pública Penápolis',
        'pncp': '46377800000127-1-005343/2025',
        'cnpj': '46377800000127',
        'ano': '2025',
        'seq': '5343',
        'valor': 124000.00,
        'objeto': 'Serviço de manutenção/conservação na pintura da Cadeia Pública de Penápolis'
    },
    {
        'id': '02_penapolis_paco',
        'cidade': 'Penápolis',
        'orgao': 'Prefeitura Municipal de Penápolis',
        'pncp': '49576416000141-1-000072/2026',
        'cnpj': '49576416000141',
        'ano': '2026',
        'seq': '72',
        'valor': 41046.03,
        'objeto': 'Reforma interna, drywall, forro e pintura geral no Paço Municipal de Penápolis'
    },
    {
        'id': '03_glicerio_ubs',
        'cidade': 'Glicério',
        'orgao': 'Prefeitura Municipal de Glicério',
        'pncp': '44441475000199-1-000017/2026',
        'cnpj': '44441475000199',
        'ano': '2026',
        'seq': '17',
        'valor': 29120.13,
        'objeto': 'Pintura interna e externa no antigo prédio da Unidade Básica de Saúde (UBS) de Glicério'
    },
    {
        'id': '04_birigui_bpmi',
        'cidade': 'Birigui',
        'orgao': 'Polícia Militar do Estado de SP (4ª Cia 2º BPMI)',
        'pncp': '46377800000127-1-003173/2026',
        'cnpj': '46377800000127',
        'ano': '2026',
        'seq': '3173',
        'valor': 110159.29,
        'objeto': 'Manutenção e conservação predial e pintura na sede da 4ª Cia do 2º BPMI em Birigui/SP'
    },
    {
        'id': '05_lins_escola',
        'cidade': 'Lins',
        'orgao': 'Prefeitura Municipal de Lins / Sec. Educação',
        'pncp': '44531788000138-1-000214/2025',
        'cnpj': '44531788000138',
        'ano': '2025',
        'seq': '214',
        'valor': 35405.35,
        'objeto': 'Pintura interna de salas, corredores, refeitório e pintura externa da EMEI Prof. Cezário Toshio Maeda'
    }
]

download_dir = r"C:\Users\jonat\Desktop\Oportunidades\Regiao_Penapolis_Avanhandava"
os.makedirs(download_dir, exist_ok=True)

print("Consultando arquivos oficiais no PNCP para as 5 oportunidades selecionadas...")

for op in target_ops:
    op_folder = os.path.join(download_dir, f"{op['id']}")
    os.makedirs(op_folder, exist_ok=True)
    
    url = f"https://pncp.gov.br/api/pncp/v1/orgaos/{op['cnpj']}/compras/{op['ano']}/{op['seq']}/arquivos"
    print(f"\n--- Buscando anexos de {op['id']} ({op['cidade']}) ---")
    print(f"URL: {url}")
    
    try:
        req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
        with urllib.request.urlopen(req, timeout=12) as resp:
            arquivos = json.loads(resp.read().decode('utf-8'))
            print(f"Encontrados {len(arquivos)} arquivos para {op['id']}:")
            for arq in arquivos:
                nome = arq.get('titulo') or arq.get('nome') or 'documento.pdf'
                uri = arq.get('uri') or arq.get('url')
                seq_arq = arq.get('sequencialDocumento')
                print(f"  * [{seq_arq}] {nome} -> {uri}")
                
                # Baixar arquivo se for PDF ou Excel
                if uri:
                    file_path = os.path.join(op_folder, nome)
                    try:
                        down_url = uri if uri.startswith('http') else f"https://pncp.gov.br{uri}"
                        d_req = urllib.request.Request(down_url, headers={'User-Agent': 'Mozilla/5.0'})
                        with urllib.request.urlopen(d_req, timeout=15) as d_resp, open(file_path, 'wb') as out_f:
                            out_f.write(d_resp.read())
                        print(f"    -> Baixado com sucesso: {file_path}")
                    except Exception as de:
                        print(f"    -> Erro ao baixar {nome}: {de}")
    except Exception as e:
        print(f"Erro ao listar arquivos no PNCP para {op['id']}: {e}")
