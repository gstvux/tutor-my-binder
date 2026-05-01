import pandas as pd
from src.db.database import Database
from src.utils.config import Config
from src.utils.notifications import notifier
import requests
import os
import unicodedata

def normalize_string(s: str) -> str:
    """Remove acentos, converte para minúsculo e limpa espaços."""
    if not s or pd.isna(s): return ""
    # Decompõe caracteres Unicode (NFD) e filtra diacríticos
    normalized = unicodedata.normalize('NFD', str(s))
    return "".join(c for c in normalized if unicodedata.category(c) != 'Mn').lower().strip()

def import_csv(file_path):
    """
    Importa um arquivo CSV para o banco de dados SQLite.
    Espera colunas como: nome, edicao, quantidade, preco, etc.
    """
    db = Database(Config.DB_PATH)
    
    try:
        df = pd.read_csv(file_path, encoding='latin1')
        total_rows = len(df)
        print(f"Lendo {total_rows} linhas do arquivo {file_path}...")
        
        for index, row in df.iterrows():
            name_en = row.get('Card (EN)')
            name_pt = row.get('Card (PT)')
            
            # Sanitização (Normalização)
            name_en_norm = normalize_string(name_en)
            name_pt_norm = normalize_string(name_pt)

            edition_sigla = row.get('Edicao (Sigla)', '')
            quantity = int(row.get('Quantidade', 0))
            price = 0.0 
            language = row.get('Idioma (BR EN DE ES FR IT JP KO RU TW)', 'EN')
            extras = str(row.get('Extras', ''))
            is_foil = 'Foil' in extras
            condition = row.get('Qualidade (M NM SP MP HP D)', 'NM')

            with db._get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute("SELECT id FROM inventory WHERE name_en = ? AND edition = ? AND is_foil = ?", 
                             (name_en, edition_sigla, 1 if is_foil else 0))
                exists = cursor.fetchone()
                
                if exists:
                    # Se o preço no CSV for 0, não sobrescrevemos o preço atual do banco
                    if price > 0:
                        cursor.execute("UPDATE inventory SET quantity = ?, price = ?, name_pt = ?, name_en_norm = ?, name_pt_norm = ? WHERE id = ?", 
                                     (quantity, price, name_pt, name_en_norm, name_pt_norm, exists[0]))
                    else:
                        cursor.execute("UPDATE inventory SET quantity = ?, name_pt = ?, name_en_norm = ?, name_pt_norm = ? WHERE id = ?", 
                                     (quantity, name_pt, name_en_norm, name_pt_norm, exists[0]))
                else:
                    cursor.execute('''
                        INSERT INTO inventory (name_en, name_pt, name_en_norm, name_pt_norm, edition, is_foil, language, condition, quantity, price)
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    ''', (name_en, name_pt, name_en_norm, name_pt_norm, edition_sigla, 1 if is_foil else 0, language, condition, quantity, price))
                conn.commit()
            
            # Envia progresso para o servidor
            try:
                percentage = int(((index + 1) / total_rows) * 100)
                requests.post("http://localhost:8000/api/import-progress", json={
                    "percentage": percentage,
                    "status": f"Importando: {name}"
                }, timeout=0.1)
            except:
                pass # Silencioso se o servidor estiver offline
                
        print("Importação concluída com sucesso!")
        # Notifica conclusão para recarregar a Grid
        try:
            requests.post("http://localhost:8000/api/import-progress", json={"percentage": 100, "status": "Concluído"}, timeout=0.1)
        except:
            pass
        
    except Exception as e:
        print(f"Erro na importação: {e}")

if __name__ == "__main__":
    # Exemplo de uso: python -m src.utils.importer caminho/para/seu/arquivo.csv
    import sys
    if len(sys.argv) > 1:
        import_csv(sys.argv[1])
    else:
        print("Por favor, forneça o caminho do arquivo CSV.")
