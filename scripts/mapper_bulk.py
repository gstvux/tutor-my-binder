import asyncio
import json
import urllib.request
import os
import sys

# Adiciona o diretório atual ao path
sys.path.append(os.getcwd())

from src.db.database import Database
from src.utils.config import Config

async def map_mtgjson_uuid_bulk():
    db = Database(Config.DB_PATH)
    
    print("\033[94m🚀 [Mapper] Iniciando mapeamento de UUIDs via Scryfall Bulk Data...\033[0m")
    print("⏳ Baixando metadados do Bulk Data (Default Cards)...")
    
    headers = {'User-Agent': 'RPAMtgSellerCrawler/1.0', 'Accept': 'application/json'}
    
    # 1. Obter a URL do Bulk Data mais recente
    req_meta = urllib.request.Request("https://api.scryfall.com/bulk-data/default-cards", headers=headers)
    with urllib.request.urlopen(req_meta) as response:
        bulk_meta = json.loads(response.read())
    download_uri = bulk_meta['download_uri']
    
    # 2. Fazer o download do JSON gigante (cerca de 400MB) na memória ou iterar
    print(f"📥 Baixando dados dos cards de {download_uri} (isso pode levar um minuto)...")
    req_data = urllib.request.Request(download_uri, headers=headers)
    with urllib.request.urlopen(req_data) as response:
        scryfall_cards = json.loads(response.read())
    
    print(f"✅ Download concluído! {len(scryfall_cards)} cartas carregadas na memória.")
    print("⚙️ Criando índice de busca local...")
    
    # 3. Criar um dicionário (hash map) para busca O(1)
    # Chave: "nome_da_carta em ingles minúsculo | código_da_edição minúsculo"
    scryfall_map = {}
    for card in scryfall_cards:
        name = card.get('name', '').lower()
        set_code = card.get('set', '').lower()
        
        # Alguns cards do Scryfall tem nomes duplos "Face A // Face B".
        # O banco pode ter só a Face A, então guardamos as duas formas.
        key_full = f"{name}_{set_code}"
        key_split = f"{name.split(' // ')[0]}_{set_code}"
        
        scryfall_map[key_full] = card.get('id')
        if " // " in name:
            scryfall_map[key_split] = card.get('id')

    # 4. Atualizar o banco de dados local
    print("🔄 Atualizando inventário local...")
    updated = 0
    not_found = 0
    
    with db._get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT id, name_en, edition FROM inventory WHERE mtgjson_uuid IS NULL OR mtgjson_uuid = ''")
        items = cursor.fetchall()
        
        for item_id, name_en, edition in items:
            key = f"{name_en.lower().strip()}_{edition.lower().strip()}"
            
            scryfall_id = scryfall_map.get(key)
            if scryfall_id:
                cursor.execute("UPDATE inventory SET mtgjson_uuid = ? WHERE id = ?", (scryfall_id, item_id))
                updated += 1
                # print(f"✅ Mapeado: {name_en} [{edition}] -> {scryfall_id}")
            else:
                not_found += 1
                # print(f"❌ Não encontrado: {name_en} [{edition}]")
                
        conn.commit()
        
    print(f"\n\033[92m🎉 Mapeamento Concluído!\033[0m")
    print(f"✅ Atualizados: {updated}")
    print(f"❌ Não encontrados: {not_found}")

if __name__ == "__main__":
    asyncio.run(map_mtgjson_uuid_bulk())
