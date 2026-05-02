import json
import os
import sys

# Adiciona o diretório atual ao path para importação
sys.path.append(os.getcwd())

from src.db.database import Database
from src.utils.config import Config

def export_inventory():
    db = Database(Config.DB_PATH)
    
    print("\033[94m📦 [Export] Extraindo inventário do SQLite...\033[0m")
    
    with db._get_connection() as conn:
        conn.row_factory = lambda cursor, row: {col[0]: row[idx] for idx, col in enumerate(cursor.description)}
        cursor = conn.cursor()
        
        # Seleciona todos os itens que têm preço para ir para o frontend
        # Ou todos se preferir, mas vamos focar em exibir o que pode ser vendido
        cursor.execute("""
            SELECT id, name_en, name_pt, edition, is_foil, language, condition, quantity, price, image_url
            FROM inventory
            WHERE price IS NOT NULL AND price > 0
            ORDER BY name_en ASC
        """)
        items = cursor.fetchall()

    if not items:
        print("\033[93m⚠️ Nenhum item com preço encontrado no inventário.\033[0m")
        return

    # Caminho de saída: na pasta public do novo front-end
    output_dir = os.path.join(os.getcwd(), "web", "public")
    os.makedirs(output_dir, exist_ok=True)
    output_path = os.path.join(output_dir, "data.json")

    with open(output_path, "w", encoding="utf-8") as f:
        json.dump({"items": items, "total": len(items)}, f, ensure_ascii=False, indent=2)

    print(f"\033[92m✅ Exportado com sucesso!\033[0m")
    print(f"Total de {len(items)} cartas salvas em {output_path}")

if __name__ == "__main__":
    export_inventory()
