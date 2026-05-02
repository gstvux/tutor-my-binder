import sqlite3
import os
from datetime import datetime

class Database:
    def __init__(self, db_path):
        self.db_path = db_path
        self._create_tables()

    def _get_connection(self):
        return sqlite3.connect(self.db_path)

    def _create_tables(self):
        with self._get_connection() as conn:
            cursor = conn.cursor()
            
            # Tabela de Inventário/Estoque
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS inventory (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name_en TEXT,
                    name_pt TEXT,
                    edition TEXT,
                    is_foil BOOLEAN DEFAULT 0,
                    language TEXT,
                    condition TEXT,
                    quantity INTEGER DEFAULT 0,
                    price REAL,
                    image_url TEXT
                )
            ''')
            
            # Migração: Adicionar colunas de normalização se não existirem
            cursor.execute("PRAGMA table_info(inventory)")
            columns = [column[1] for column in cursor.fetchall()]
            
            if 'name_en_norm' not in columns:
                print("Migração: Adicionando coluna name_en_norm...")
                cursor.execute("ALTER TABLE inventory ADD COLUMN name_en_norm TEXT")
            
            if 'name_pt_norm' not in columns:
                print("Migração: Adicionando coluna name_pt_norm...")
                cursor.execute("ALTER TABLE inventory ADD COLUMN name_pt_norm TEXT")
            
            if 'last_price_update' not in columns:
                print("Migração: Adicionando coluna last_price_update...")
                cursor.execute("ALTER TABLE inventory ADD COLUMN last_price_update DATETIME")
            
            if 'ligamagic_id' not in columns:
                print("Migração: Adicionando coluna ligamagic_id...")
                cursor.execute("ALTER TABLE inventory ADD COLUMN ligamagic_id INTEGER")
            
            conn.commit()

            # Tabela de Vendas (Pedidos)
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS sales (
                    platform_order_id TEXT PRIMARY KEY,
                    sale_date DATETIME DEFAULT CURRENT_TIMESTAMP,
                    total_value REAL,
                    status TEXT
                )
            ''')

            # Itens de cada venda
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS sale_items (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    order_id TEXT,
                    inventory_id INTEGER,
                    quantity INTEGER,
                    FOREIGN KEY(order_id) REFERENCES sales(platform_order_id),
                    FOREIGN KEY(inventory_id) REFERENCES inventory(id)
                )
            ''')
            conn.commit()

    def subtract_stock(self, inventory_id, quantity):
        """Subtrai a quantidade do estoque para um item específico."""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                "UPDATE inventory SET quantity = quantity - ? WHERE id = ? AND quantity >= ?",
                (quantity, inventory_id, quantity)
            )
            if cursor.rowcount == 0:
                print(f"Aviso: Não foi possível subtrair {quantity} do item {inventory_id}. Estoque insuficiente ou ID não encontrado.")
            conn.commit()

    def add_sale(self, order_id, total_value, status, items):
        """
        Registra uma venda e seus itens, atualizando o estoque.
        'items' deve ser uma lista de dicionários: [{'inventory_id': 1, 'quantity': 2}]
        """
        with self._get_connection() as conn:
            cursor = conn.cursor()
            try:
                cursor.execute(
                    "INSERT INTO sales (platform_order_id, total_value, status) VALUES (?, ?, ?)",
                    (order_id, total_value, status)
                )
                
                for item in items:
                    cursor.execute(
                        "INSERT INTO sale_items (order_id, inventory_id, quantity) VALUES (?, ?, ?)",
                        (order_id, item['inventory_id'], item['quantity'])
                    )
                    # Chama a função de subtração dentro da mesma transação
                    cursor.execute(
                        "UPDATE inventory SET quantity = quantity - ? WHERE id = ? AND quantity >= ?",
                        (item['quantity'], item['inventory_id'], item['quantity'])
                    )
                
                conn.commit()
                return True
            except sqlite3.IntegrityError:
                # Pedido já existe
                return False
            except Exception as e:
                conn.rollback()
                print(f"Erro ao registrar venda: {e}")
                return False

    def get_inventory(self):
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM inventory")
            return cursor.fetchall()
