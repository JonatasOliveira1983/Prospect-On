import os
import shutil
import json
import re

BASE_DIR = r"C:\Users\jonat\Desktop\Oportunidades"
TEMP_DIR = r"C:\Users\jonat\Desktop\Oportunidades_TEMP_4_OBRAS"

# Fontes das 4 oportunidades
SOURCES = {
    "01 - FCCR Sao Jose dos Campos - Pintura Cine Santana": [
        r"C:\Users\jonat\Desktop\Oportunidades\Base_Forte\OBRAS\01 - FCCR Sao Jose dos Campos - Pintura Cine Santana"
    ],
    "02 - Camara Rio Grande da Serra - Pintura e Manutencao de Fachada": [
        r"C:\Users\jonat\Desktop\Oportunidades\Base_Forte\OBRAS\03 - Camara Rio Grande da Serra - Pintura e Manutencao de Fachada",
        r"C:\Users\jonat\Desktop\Oportunidades\Auditadas\PINTURA\02 - Camara Rio Grande da Serra - Pintura Predial e Manutencao"
    ],
    "03 - Camara Municipal de Potim - Revitalizacao Plenario": [
        r"C:\Users\jonat\Desktop\Oportunidades\Base_Forte\OBRAS\11 - CDP Potim - Manutencao Predial e Pintura Pavilhoes Administrativos"
    ],
    "04 - SSP SP - Pintura Predial Interna 40 BPMI": [
        r"C:\Users\jonat\Desktop\Oportunidades\Base_Forte\OBRAS\OP011 - SSP SP - Pintura Predial Interna 40 BPMI",
        r"C:\Users\jonat\Desktop\Oportunidades\Auditadas\PINTURA\01 - SSP SP - Pintura Predial Interna 40 BPMI"
    ]
}

# 1. Criar pasta temporária limpa
if os.path.exists(TEMP_DIR):
    shutil.rmtree(TEMP_DIR)
os.makedirs(TEMP_DIR, exist_ok=True)

# 2. Copiar todos os arquivos para a pasta temporária das 4 obras
for target_name, src_dirs in SOURCES.items():
    target_folder = os.path.join(TEMP_DIR, target_name)
    os.makedirs(target_folder, exist_ok=True)
    for src in src_dirs:
        if os.path.exists(src):
            for item in os.listdir(src):
                s_item = os.path.join(src, item)
                d_item = os.path.join(target_folder, item)
                if os.path.isfile(s_item):
                    shutil.copy2(s_item, d_item)
                elif os.path.isdir(s_item):
                    if not os.path.exists(d_item):
                        shutil.copytree(s_item, d_item)
    print(f"Preparada: {target_name} ({len(os.listdir(target_folder))} itens)")

# 3. Limpar a pasta C:\Users\jonat\Desktop\Oportunidades
print("Limpando C:\\Users\\jonat\\Desktop\\Oportunidades...")
for item in os.listdir(BASE_DIR):
    item_path = os.path.join(BASE_DIR, item)
    try:
        if os.path.isfile(item_path):
            os.remove(item_path)
        elif os.path.isdir(item_path):
            shutil.rmtree(item_path)
    except Exception as e:
        print(f"Erro ao remover {item}: {e}")

# 4. Mover as 4 pastas limpas para C:\Users\jonat\Desktop\Oportunidades
for target_name in SOURCES.keys():
    src_folder = os.path.join(TEMP_DIR, target_name)
    dest_folder = os.path.join(BASE_DIR, target_name)
    shutil.move(src_folder, dest_folder)
    print(f"Movida com sucesso para Desktop\\Oportunidades: {target_name}")

# Remover pasta temporária
if os.path.exists(TEMP_DIR):
    shutil.rmtree(TEMP_DIR)

print("Estrutura física finalizada com sucesso!")
