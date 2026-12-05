# -*- coding: utf-8 -*-
import os
import sys
import json
import time
from datetime import datetime
from dotenv import load_dotenv

load_dotenv(os.path.join(os.path.dirname(os.path.abspath(__file__)), '.env'))
load_dotenv('.env')

from src.utils.logger import logger
from src.utils.database import Database
from src.utils.apify_client import ApifyClient

SUPER_REGIONS = [
    {"name": "Sao Jose dos Campos - SP", "location": "Sao Jose dos Campos, SP, Brasil", "macro": "Vale do Paraiba"},
    {"name": "Taubate - SP", "location": "Taubate, SP, Brasil", "macro": "Vale do Paraiba"},
    {"name": "Guaruja - SP", "location": "Guaruja, SP, Brasil", "macro": "Litoral Sul & Baixada"},
    {"name": "Santos - SP", "location": "Santos, SP, Brasil", "macro": "Litoral Sul & Baixada"},
    {"name": "Praia Grande - SP", "location": "Praia Grande, SP, Brasil", "macro": "Litoral Sul & Baixada"},
    {"name": "Jacarei - SP", "location": "Jacarei, SP, Brasil", "macro": "Vale do Paraiba"},
    {"name": "Campos do Jordao - SP", "location": "Campos do Jordao, SP, Brasil", "macro": "Serra da Mantiqueira"},
    {"name": "Paraty - RJ", "location": "Paraty, RJ, Brasil", "macro": "Costa Verde"}
]

TARGET_CATEGORIES = {
    "administradoras": {
        "search": "administradora de condominios",
        "category": "sindico_administradora"
    },
    "gestao_condominial": {
        "search": "gestao condominial assessoria",
        "category": "sindico_administradora"
    },
    "sindicos": {
        "search": "sindico profissional condominio",
        "category": "sindico_administradora"
    },
    "edificios_residenciais": {
        "search": "edificio residencial condominio",
        "category": "sindico_administradora"
    },
    "condominios_comerciais": {
        "search": "condominio comercial predio",
        "category": "grande_porte"
    },
    "condominios_fechados": {
        "search": "condominio fechado residencial",
        "category": "sindico_administradora"
    },
    "facilities": {
        "search": "facilities manutencao predial empresa",
        "category": "grande_porte"
    }
}

def main():
    print("=" * 70)
    print("  SUPER EXTRACAO APIFY - VALE DO PARAIBA, BAIXADA SANTISTA & SERRA")
    print("=" * 70)
    
    token = os.getenv("APIFY_API_TOKEN")
    if not token:
        print("ERRO: APIFY_API_TOKEN nao encontrado no backend/.env")
        return
    
    db = Database()
    client = ApifyClient(token=token)
    
    existing_leads = db.get_all_leads()
    seen_names = set()
    for l in existing_leads:
        name = l.get("name")
        if name:
            seen_names.add(name.lower().strip())
            
    print(f"Base local inicial: {len(existing_leads)} leads cadastrados.")
    print(f"Total de cidades no roteiro: {len(SUPER_REGIONS)}")
    print(f"Categorias por cidade: {len(TARGET_CATEGORIES)}")
    print(f"Iniciando mineracao em massa com enriquecimento e anti-duplicata...\n")
    
    total_imported = 0
    total_skipped_dup = 0
    total_skipped_no_contact = 0
    total_raw = 0
    
    start_time = time.time()
    
    for r_idx, region in enumerate(SUPER_REGIONS, 1):
        region_name = region["name"]
        region_location = region["location"]
        print(f"\n=======================================================")
        print(f"[{r_idx}/{len(SUPER_REGIONS)}] Cidade Alvo: {region_name}")
        print(f"=======================================================")
        
        reg_imported = 0
        
        for c_idx, (cat_key, cat_cfg) in enumerate(TARGET_CATEGORIES.items(), 1):
            search_query = cat_cfg["search"]
            category = cat_cfg["category"]
            print(f"  > [{c_idx}/{len(TARGET_CATEGORIES)}] Buscando '{search_query}'...")
            
            try:
                raw_results = client.run_google_maps_search(
                    search=search_query,
                    location=region_location,
                    max_results=60,
                    include_emails=True
                )
            except Exception as ex:
                print(f"    ! Alerta na busca: {ex}")
                if "402" in str(ex) or "exceed" in str(ex):
                    print("    ! Limite de cota atingido na conta.")
                    break
                continue
                
            total_raw += len(raw_results)
            
            new_in_cat = 0
            dup_in_cat = 0
            no_contact_in_cat = 0
            
            for item in raw_results:
                normalized = client.normalize_lead(
                    item,
                    category=category,
                    region=region_name
                )
                
                if not normalized:
                    no_contact_in_cat += 1
                    total_skipped_no_contact += 1
                    continue
                    
                norm_name = normalized["name"].lower().strip()
                if norm_name in seen_names:
                    dup_in_cat += 1
                    total_skipped_dup += 1
                    continue
                    
                seen_names.add(norm_name)
                
                try:
                    db.upsert_lead(normalized)
                    new_in_cat += 1
                    reg_imported += 1
                    total_imported += 1
                except Exception as save_err:
                    print(f"    ! Falha ao salvar lead '{normalized['name']}': {save_err}")
                    
            print(f"    -> {len(raw_results)} encontrados | +{new_in_cat} salvos | {dup_in_cat} duplicados | {no_contact_in_cat} s/ contato")
            
        print(f">> Total novos leads salvos em {region_name}: +{reg_imported}")
            
    elapsed = round(time.time() - start_time, 1)
    
    print("\n" + "=" * 70)
    print("  SUPER EXTRACAO CONCLUIDA COM SUCESSO!")
    print("=" * 70)
    print(f"Tempo total: {elapsed} segundos")
    print(f"Lugares brutos processados: {total_raw}")
    print(f"Novos leads qualificados salvos: {total_imported}")
    print(f"Duplicados ignorados: {total_skipped_dup}")
    print(f"Ignorados por falta de contato: {total_skipped_no_contact}")
    print(f"Total geral atualizado no CRM: {len(db.get_all_leads())}")
    print("=" * 70)

if __name__ == "__main__":
    main()