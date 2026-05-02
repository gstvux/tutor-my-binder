from fastapi import FastAPI, Request, WebSocket, WebSocketDisconnect, Query
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from src.db.database import Database
from src.utils.config import Config
from src.utils.notifications import notifier
from src.utils.scryfall import ScryfallAPI
from src.utils.pricing import LigaMagicPricing
from dotenv import load_dotenv
import uvicorn
import json
import asyncio
import unicodedata
import os

# Carrega configurações do .env
load_dotenv()
PRICE_DISCOUNT = float(os.getenv("PRICE_DISCOUNT", "0.10"))

def normalize_string(s: str) -> str:
    """Remove acentos, converte para minúsculo e limpa espaços."""
    if not s: return ""
    normalized = unicodedata.normalize('NFD', str(s))
    return "".join(c for c in normalized if unicodedata.category(c) != 'Mn').lower().strip()

app = FastAPI(title="RPA MTG Seller Crawler")
db = Database(Config.DB_PATH)
templates = Jinja2Templates(directory="src/templates")
pricing_service = LigaMagicPricing()

async def background_pricing_sync():
    """Tarefa que busca preços na LigaMagic e aplica o algoritmo de desconto."""
    while True:
        try:
            with db._get_connection() as conn:
                cursor = conn.cursor()
                # Busca itens que não foram atualizados nas últimas 12h
                cursor.execute("""
                    SELECT id, name_en, edition, is_foil, ligamagic_id
                    FROM inventory 
                    WHERE last_price_update IS NULL OR last_price_update < datetime('now', '-12 hours')
                    LIMIT 5
                """)
                items = cursor.fetchall()
            
            if not items:
                await asyncio.sleep(60)
                continue

            for item_id, name_en, edition, is_foil, existing_lm_id in items:
                print(f"\033[36m\033[3m   💰 [Pricing Sync] {name_en} ({edition})...\033[0m")
                result = await pricing_service.get_price_data(name_en, edition or "", bool(is_foil))
                
                if result.price is not None and result.price > 0:
                    final_price = pricing_service.calculate_discounted_price(result.price, PRICE_DISCOUNT)
                    
                    with db._get_connection() as conn:
                        if result.ligamagic_id and not existing_lm_id:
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
                    
                    await notifier.broadcast({
                        "type": "hot-reload", 
                        "card": name_en,
                        "price": final_price,
                        "status": f"Preço de {name_en} atualizado para R$ {final_price}"
                    })
                else:
                    # Marca como atualizado para não tentar de novo imediatamente
                    with db._get_connection() as conn:
                        conn.execute("UPDATE inventory SET last_price_update = CURRENT_TIMESTAMP WHERE id = ?", (item_id,))
                        if result.ligamagic_id and not existing_lm_id:
                            conn.execute("UPDATE inventory SET ligamagic_id = ? WHERE id = ?", (result.ligamagic_id, item_id))
                        conn.commit()
                
                await asyncio.sleep(2) # Respeito ao servidor da LigaMagic
        
        except Exception as e:
            print(f"Erro no pricing sync: {e}")
            await asyncio.sleep(10)

async def background_image_sync():
    """Tarefa que roda em segundo plano buscando fotos faltantes."""
    while True:
        try:
            with db._get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute("SELECT id, name_en, edition FROM inventory WHERE image_url IS NULL LIMIT 10")
                items = cursor.fetchall()
            
            if not items:
                await asyncio.sleep(10)
                continue

            for item_id, name_en, edition in items:
                print(f"\033[90m\033[3m   ⚙️  [Background Sync] Buscando imagem: {name_en}...\033[0m")
                image_url = ScryfallAPI.get_card_image(name_en, edition)
                final_url = image_url if image_url else ""
                
                with db._get_connection() as conn:
                    conn.execute("UPDATE inventory SET image_url = ? WHERE id = ?", (final_url, item_id))
                    conn.commit()
                
                if image_url:
                    await notifier.broadcast({"type": "hot-reload", "status": f"Foto de {name_en} carregada"})
                
                await asyncio.sleep(0.1)
        
        except Exception as e:
            print(f"Erro no background sync: {e}")
            await asyncio.sleep(5)

async def heal_database():
    """Garante que todos os registros tenham nomes normalizados."""
    print("\033[94m⚙️  [Database] Verificando integridade da busca inteligente...\033[0m")
    with db._get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT id, name_en, name_pt FROM inventory WHERE name_en_norm IS NULL OR name_pt_norm IS NULL")
        rows = cursor.fetchall()
        
        if rows:
            print(f"\033[94m⚙️  [Database] Normalizando {len(rows)} registros antigos...\033[0m")
            for row_id, n_en, n_pt in rows:
                norm_en = normalize_string(n_en)
                norm_pt = normalize_string(n_pt)
                cursor.execute("UPDATE inventory SET name_en_norm = ?, name_pt_norm = ? WHERE id = ?", 
                             (norm_en, norm_pt, row_id))
            conn.commit()
            print("\033[92m✅ [Database] Busca inteligente sincronizada!\033[0m")
        else:
            print("\033[92m✅ [Database] Dados de busca estão íntegros.\033[0m")

@app.on_event("startup")
async def startup_event():
    await heal_database()
    asyncio.create_task(background_image_sync())
    asyncio.create_task(background_pricing_sync())

@app.get("/", response_class=HTMLResponse)
async def read_root(request: Request):
    return templates.TemplateResponse(request, "index.html", {
        "context": "context-estoque"
    })

@app.get("/api/inventory")
async def get_inventory(
    q: str = "", 
    page: int = 1, 
    limit: int = 20, 
    sort_by: str = "id", 
    order: str = "desc"
):
    offset = (page - 1) * limit
    
    with db._get_connection() as conn:
        cursor = conn.cursor()
        q_norm = normalize_string(q)
        
        if not q_norm:
            cursor.execute("SELECT COUNT(*) FROM inventory")
            total = cursor.fetchone()[0]
            search_query = "%"
            where_clause = "1=1"
            params = []
        else:
            search_query = f"%{q_norm}%"
            where_clause = "(name_en_norm LIKE ? OR name_pt_norm LIKE ?)"
            params = [search_query, search_query]
            cursor.execute(f"SELECT COUNT(*) FROM inventory WHERE {where_clause}", params)
            total = cursor.fetchone()[0]

        valid_columns = ["id", "name_en", "name_pt", "edition", "quantity", "price"]
        if sort_by not in valid_columns: sort_by = "name_en"
        if order.lower() not in ["asc", "desc"]: order = "desc"

        prefix_match = f"{q_norm}%"
        
        if not q_norm:
            query = f"""
                SELECT id, name_en, name_pt, edition, is_foil, language, condition, quantity, price, image_url 
                FROM inventory 
                ORDER BY {sort_by} {order}
                LIMIT ? OFFSET ?
            """
            final_params = [limit, offset]
        else:
            query = f"""
                SELECT id, name_en, name_pt, edition, is_foil, language, condition, quantity, price, image_url 
                FROM inventory 
                WHERE {where_clause}
                ORDER BY 
                    CASE 
                        WHEN name_en_norm LIKE ? OR name_pt_norm LIKE ? THEN 1 
                        ELSE 2 
                    END,
                    {sort_by} {order}
                LIMIT ? OFFSET ?
            """
            final_params = [search_query, search_query, prefix_match, prefix_match, limit, offset]

        cursor.execute(query, final_params)
        items = [dict(zip([column[0] for column in cursor.description], row)) for row in cursor.fetchall()]
        
    return {
        "items": items,
        "total": total,
        "page": page,
        "total_pages": (total + limit - 1) // limit
    }

@app.post("/api/import-progress")
async def update_progress(data: dict):
    await notifier.broadcast({
        "type": "progress",
        "percentage": data.get("percentage", 0),
        "status": data.get("status", "importando...")
    })
    return {"status": "ok"}

@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await notifier.connect(websocket)
    try:
        while True:
            await websocket.receive_text()
    except WebSocketDisconnect:
        notifier.disconnect(websocket)

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
