# -*- coding: utf-8 -*-
import os
import sys
import json
import time
from datetime import datetime
from dotenv import load_dotenv

load_dotenv('backend/.env')
load_dotenv('.env')

from src.utils.logger import logger
from src.utils.database import Database
from src.utils.apify_client import ApifyClient

REGIONS_LITORAL_EXPANDED = [
    {"name": "Bertioga - SP", "location": "Bertioga, SP, Brasil"},
    {"name": "Itanhaem - SP", "location": "Itanhaem, SP, Brasil"},
    {"name": "Peruibe - SP", "location": "Peruibe, SP, Brasil"},
    {"name": "Ilha Comprida - SP", "location": "Ilha Comprida, SP, Brasil"},
    {"name": "Caraguatatuba - SP", "location": "Caraguatatuba, SP, Brasil"},
    {"name": "Ubatuba - SP", "location": "Ubatuba, SP, Brasil"},
    {"name": "Sao Sebastiao - SP", "location": "Sao Sebastiao, SP, Brasil"},
    {"name": "Ilhabela - SP", "location": "Ilhabela, SP, Brasil"},
]

EXPANDED_CATEGORIES = {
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
    print("=" * 65)
    print("  EXTRACAO EXPANDIDA - LITORAL NORTE & SUL (BERTIOGA, PERUIBE, ETC)")
    print("=" * 65)
    
    token = os.getenv("APIFY_API_TOKEN")
    if not token:
        print("ERRO: APIFY_API_TOKEN nao encontrado no backend/.env")
        return
    
    db = Database()
    client = ApifyClient(token=token)
    
    # 1. Carregar nomes existentes para anti-duplicacao rigorosa
    existing_leads = db.get_all_leads()
    seen_names = set()
    for l in existing_leads:
        name = l.get("name")
        if name:
            seen_names.add(name.lower().strip())
            
    print(f"Base local atual: {len(existing_leads)} leads cadastrados.")
    print(f"Total de cidades alvo: {len(REGIONS_LITORAL_EXPANDED)}")
    print(f"Termos especializados por cidade: {len(EXPANDED_CATEGORIES)}")
    print(f"Iniciando raspagem com anti-duplicata e enriquecimento...\n")
    
    total_imported = 0
    total_skipped_dup = 0
    total_skipped_no_contact = 0
    total_raw = 0
    
    start_time = time.time()
    
    for r_idx, region in enumerate(REGIONS_LITORAL_EXPANDED, 1):
        region_name = region["name"]
        region_location = region["location"]
        print(f"\n==========================================")
        print(f"[{r_idx}/{len(REGIONS_LITORAL_EXPANDED)}] Processando: {region_name}")
        print(f"==========================================")
        
        reg_imported = 0
        
        for c_idx, (cat_key, cat_cfg) in enumerate(EXPANDED_CATEGORIES.items(), 1):
            search_query = cat_cfg["search"]
            category = cat_cfg["category"]
            print(f"  > [{c_idx}/{len(EXPANDED_CATEGORIES)}] '{search_query}'...")
            
            try:
                raw_results = client.run_google_maps_search(
                    search=search_query,
                    location=region_location,
                    max_results=60,
                    include_emails=True
                )
            except Exception as ex:
                print(f"    ! Erro na busca: {ex}")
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
                
                # Salvar no banco de dados local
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
    
    print("\n" + "=" * 65)
    print("  EXTRACAO EXPANDIDA CONCLUIDA COM SUCESSO!")
    print("=" * 65)
    print(f"Tempo total: {elapsed} segundos")
    print(f"Lugares brutos processados: {total_raw}")
    print(f"Novos leads unicos salvos: {total_imported}")
    print(f"Duplicados ignorados: {total_skipped_dup}")
    print(f"Ignorados por falta de contato: {total_skipped_no_contact}")
    print(f"Total geral de leads no CRM: {len(db.get_all_leads())}")
    print("=" * 65)

if __name__ == "__main__":
    main()