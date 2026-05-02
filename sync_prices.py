import asyncio
import os
import sys
from datetime import datetime, timedelta
from dotenv import load_dotenv

# Adiciona o diretório atual ao path para importar os módulos internos
sys.path.append(os.getcwd())

from src.db.database import Database
from src.utils.config import Config
from src.utils.pricing import LigaMagicPricing

load_dotenv()
PRICE_DISCOUNT = float(os.getenv("PRICE_DISCOUNT", "0.10"))
CACHE_HOURS = int(os.getenv("PRICE_CACHE_HOURS", "12"))


async def sync_all_prices(force: bool = False):
    """
    Script para atualizar todos os preços do banco de dados via LigaMagic.
    
    Args:
        force: Se True, ignora o cache de 12h e atualiza tudo.
    """
    db = Database(Config.DB_PATH)
    pricing_service = LigaMagicPricing()
    
    print("\033[94m🚀 [Sync] Iniciando atualização de preços via LigaMagic...\033[0m")
    if force:
        print("\033[93m⚡ [Sync] Modo --force ativo: ignorando cache de 12h\033[0m")

    updated = 0
    failed = 0
    skipped = 0
    
    while True:
        with db._get_connection() as conn:
            cursor = conn.cursor()
            
            if force:
                # Force: busca todas as cartas, priorizando as que nunca foram atualizadas
                cursor.execute("""
                    SELECT id, name_en, edition, is_foil, ligamagic_id
                    FROM inventory 
                    ORDER BY 
                        CASE WHEN price IS NULL OR price = 0 THEN 0 ELSE 1 END,
                        last_price_update ASC NULLS FIRST
                    LIMIT 10
                """)
            else:
                # Normal: respeita cache guard de 12h
                cursor.execute(f"""
                    SELECT id, name_en, edition, is_foil, ligamagic_id
                    FROM inventory 
                    WHERE last_price_update IS NULL 
                       OR last_price_update < datetime('now', '-{CACHE_HOURS} hours')
                    LIMIT 10
                """)
            items = cursor.fetchall()
        
        if not items:
            break

        for item_id, name_en, edition, is_foil, ligamagic_id in items:
            foil_label = "\033[95mFoil\033[0m" if is_foil else "Normal"
            print(f"🔍 [{edition.upper()}] {name_en} ({foil_label})...", end=" ", flush=True)
            
            result = await pricing_service.get_price_data(name_en, edition, bool(is_foil))
            
            if result.price is not None and result.price > 0:
                final_price = pricing_service.calculate_discounted_price(result.price, PRICE_DISCOUNT)
                
                with db._get_connection() as conn:
                    # Atualiza preço + persiste ligamagic_id se descoberto
                    if result.ligamagic_id and not ligamagic_id:
                        conn.execute("""
                            UPDATE inventory 
                            SET price = ?, last_price_update = CURRENT_TIMESTAMP, ligamagic_id = ?
                            WHERE id = ?
                        """, (final_price, result.ligamagic_id, item_id))
                    else:
                        conn.execute("""
                            UPDATE inventory 
                            SET price = ?, last_price_update = CURRENT_TIMESTAMP 
                            WHERE id = ?
                        """, (final_price, item_id))
                    conn.commit()
                
                source_tag = f"\033[36m[{result.source.upper()}]\033[0m"
                id_tag = f" 🔗ID:{result.ligamagic_id}" if result.ligamagic_id and not ligamagic_id else ""
                print(f"\033[92mR$ {result.price:.2f} → R$ {final_price:.2f}\033[0m {source_tag}{id_tag}")
                updated += 1
            else:
                # Marca como atualizado para não travar o loop
                with db._get_connection() as conn:
                    conn.execute("""
                        UPDATE inventory SET last_price_update = CURRENT_TIMESTAMP WHERE id = ?
                    """, (item_id,))
                    # Ainda persiste o ligamagic_id se descoberto
                    if result.ligamagic_id and not ligamagic_id:
                        conn.execute("""
                            UPDATE inventory SET ligamagic_id = ? WHERE id = ?
                        """, (result.ligamagic_id, item_id))
                    conn.commit()
                print(f"\033[91m✗ Não encontrado\033[0m ({result.source})")
                failed += 1

    # Relatório final
    total = updated + failed + skipped
    print(f"\n\033[94m{'═' * 50}\033[0m")
    print(f"\033[94m📊 [Sync] Relatório Final\033[0m")
    print(f"   ✅ Atualizados: \033[92m{updated}\033[0m")
    print(f"   ❌ Sem preço:   \033[91m{failed}\033[0m")
    if total == 0:
        print(f"   💤 Todos os preços estão dentro do cache de {CACHE_HOURS}h")
    print(f"\033[94m{'═' * 50}\033[0m")

    # Stats de ligamagic_id
    with db._get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM inventory WHERE ligamagic_id IS NOT NULL")
        mapped = cursor.fetchone()[0]
        cursor.execute("SELECT COUNT(*) FROM inventory")
        total_cards = cursor.fetchone()[0]
        cursor.execute("SELECT COUNT(*) FROM inventory WHERE price > 0")
        priced = cursor.fetchone()[0]
    
    print(f"   🔗 IDs mapeados: {mapped}/{total_cards}")
    print(f"   💰 Com preço:    {priced}/{total_cards}")


if __name__ == "__main__":
    force = "--force" in sys.argv
    asyncio.run(sync_all_prices(force=force))
