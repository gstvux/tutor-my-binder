from fastapi import FastAPI, Request, WebSocket, WebSocketDisconnect, Query
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from src.db.database import Database
from src.utils.config import Config
from src.utils.notifications import notifier
from src.utils.scryfall import ScryfallAPI
import uvicorn
import json
import asyncio
import unicodedata

def normalize_string(s: str) -> str:
    """Remove acentos, converte para minúsculo e limpa espaços."""
    if not s: return ""
    normalized = unicodedata.normalize('NFD', str(s))
    return "".join(c for c in normalized if unicodedata.category(c) != 'Mn').lower().strip()

app = FastAPI(title="RPA MTG Seller Crawler")
# ... (rest of the setup)
db = Database(Config.DB_PATH)
templates = Jinja2Templates(directory="src/templates")

async def background_image_sync():
    """Tarefa que roda em segundo plano buscando fotos faltantes."""
    while True:
        try:
            with db._get_connection() as conn:
                cursor = conn.cursor()
                # Busca itens que não têm imagem
                cursor.execute("SELECT id, name_en, edition FROM inventory WHERE image_url IS NULL LIMIT 10")
                items = cursor.fetchall()
            
            if not items:
                await asyncio.sleep(10) # Nada para sincronizar, espera um pouco
                continue

            for item_id, name_en, edition in items:
                # Log estilizado (Cinza e Itálico) para comunicar processo em background
                print(f"\033[90m\033[3m   ⚙️  [Background Sync] Buscando imagem: {name_en}...\033[0m")
                image_url = ScryfallAPI.get_card_image(name_en, edition)
                
                # Mesmo que não encontre (None), atualizamos para "" para evitar loop infinito
                final_url = image_url if image_url else ""
                
                with db._get_connection() as conn:
                    conn.execute("UPDATE inventory SET image_url = ? WHERE id = ?", (final_url, item_id))
                    conn.commit()
                
                if image_url:
                    # Notifica o front apenas se encontrou algo novo
                    await notifier.broadcast({"type": "hot-reload", "status": f"Foto de {name_en} carregada"})
                
                await asyncio.sleep(0.1) # Respeita taxa da API
        
        except Exception as e:
            print(f"Erro no background sync: {e}")
            await asyncio.sleep(5)

async def heal_database():
    """Garante que todos os registros tenham nomes normalizados para a busca inteligente."""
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
    await heal_database() # Auto-cura na inicialização
    asyncio.create_task(background_image_sync())

@app.get("/", response_class=HTMLResponse)
async def read_root(request: Request):
    return templates.TemplateResponse(request, "index.html", {
        "context": "context-estoque"
    })

# API para busca e paginação reativa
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
        
        # 1. Normalização (Sanitization) do termo do usuário
        q_norm = normalize_string(q)
        
        # 2. Instrução de Comportamento (Zero-State)
        # Se vazio após normalização, retorna tudo sem filtro complexo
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

        # 3. Instrução de Refinamento (Prefix Priority)
        # Prioriza quem começa com o termo (Peso 1), depois quem apenas contém (Peso 2)
        valid_columns = ["id", "name_en", "name_pt", "edition", "quantity", "price"]
        if sort_by not in valid_columns: sort_by = "name_en"
        if order.lower() not in ["asc", "desc"]: order = "desc"

        # Heurística de Peso: startsWith tem prioridade sobre includes
        prefix_match = f"{q_norm}%"
        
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
        
        # Parâmetros para a query final
        if not q_norm:
            # Sem busca, apenas ordena e pagina
            final_params = [limit, offset]
            # Simplifica a query para sem busca
            query = f"""
                SELECT id, name_en, name_pt, edition, is_foil, language, condition, quantity, price, image_url 
                FROM inventory 
                ORDER BY {sort_by} {order}
                LIMIT ? OFFSET ?
            """
        else:
            final_params = [search_query, search_query, prefix_match, prefix_match, limit, offset]

        cursor.execute(query, final_params)
        items = [dict(zip([column[0] for column in cursor.description], row)) for row in cursor.fetchall()]
        
    return {
        "items": items,
        "total": total,
        "page": page,
        "total_pages": (total + limit - 1) // limit
    }

# Endpoint para o Importador notificar o progresso
@app.post("/api/import-progress")
async def update_progress(data: dict):
    await notifier.broadcast({
        "type": "progress",
        "percentage": data.get("percentage", 0),
        "status": data.get("status", "importando...")
    })
    return {"status": "ok"}

# WebSocket para Hot Reload e Progresso
@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await notifier.connect(websocket)
    try:
        while True:
            await websocket.receive_text() # Mantém a conexão viva
    except WebSocketDisconnect:
        notifier.disconnect(websocket)

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
