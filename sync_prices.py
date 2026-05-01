import asyncio
import os
import sys
from dotenv import load_dotenv

# Adiciona o diretório atual ao path para importar os módulos internos
sys.path.append(os.getcwd())

from src.db.database import Database
from src.utils.config import Config
from src.utils.pricing import LigaMagicPricing

load_dotenv()
PRICE_DISCOUNT = float(os.getenv("PRICE_DISCOUNT", "0.10"))

async def sync_all_prices():
    """
    Script para rodar localmente e atualizar todos os preços do banco de dados.
    Ideal para rodar antes de fazer deploy para a Vercel.
    """
    db = Database(Config.DB_PATH)
    pricing_service = LigaMagicPricing()
    
    print("\033[94m🚀 [Sync] Iniciando atualização de preços via LigaMagic...\033[0m")
    
    while True:
        with db._get_connection() as conn:
            cursor = conn.cursor()
            # Busca cartas que precisam de atualização (há mais de 24h ou nunca atualizadas)
            cursor.execute("""
                SELECT id, name_en, is_foil 
                FROM inventory 
                WHERE last_price_update IS NULL OR last_price_update < datetime('now', '-1 day')
                LIMIT 10
            """)
            items = cursor.fetchall()
        
        if not items:
            print("\033[92m✅ [Sync] Todos os preços estão atualizados!\033[0m")
            break

        for item_id, name_en, is_foil in items:
            print(f"🔍 Buscando: {name_en} ({'Foil' if is_foil else 'Normal'})...", end=" ", flush=True)
            
            raw_price = await pricing_service.get_lowest_price(name_en, bool(is_foil))
            
            if raw_price is not None:
                final_price = pricing_service.calculate_discounted_price(raw_price, PRICE_DISCOUNT)
                
                with db._get_connection() as conn:
                    conn.execute("""
                        UPDATE inventory 
                        SET price = ?, last_price_update = CURRENT_TIMESTAMP 
                        WHERE id = ?
                    """, (final_price, item_id))
                    conn.commit()
                print(f"\033[92mR$ {final_price}\033[0m")
            else:
                # Se falhar, marcamos como atualizado para não travar o loop, mas com aviso
                with db._get_connection() as conn:
                    conn.execute("UPDATE inventory SET last_price_update = CURRENT_TIMESTAMP WHERE id = ?", (item_id,))
                    conn.commit()
                print("\033[91mNão encontrado\033[0m")
            
            # Pequeno delay para evitar blacklist na LigaMagic
            await asyncio.sleep(1.5)

if __name__ == "__main__":
    asyncio.run(sync_all_prices())
