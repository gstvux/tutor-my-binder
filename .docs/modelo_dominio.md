# Modelo de Domínio e Dados

Este documento descreve as entidades principais do sistema e a estrutura das tabelas no SQLite.

## Entidades

### 1. Carta (Stock)
Representa o inventário físico disponível para venda.
- **ID**: Identificador único.
- **Nome**: Nome da carta (ex: "Black Lotus").
- **Edição**: Set/Expansão (ex: "Alpha").
- **Foil**: Booleano indicando se é brilhante.
- **Idioma**: Idioma da carta (PT, EN, etc).
- **Qualidade**: Estado de conservação (NM, SP, MP, etc).
- **Quantidade**: Total disponível no estoque.
- **Preço**: Preço unitário atual.

### 2. Venda (Sale)
Registro de uma transação concluída na plataforma.
- **ID_Plataforma**: ID do pedido gerado pelo site.
- **Data_Venda**: Timestamp da transação.
- **Status**: Status do pedido (Aguardando Pagamento, Enviado, etc).
- **Valor_Total**: Valor bruto da venda.

### 3. Item_Venda
Detalhes de quais cartas compuseram uma venda específica.
- **ID_Venda**: Referência à venda.
- **ID_Carta**: Referência ao estoque.
- **Quantidade**: Quantidade vendida.

## Estrutura de Tabelas (SQL)

```sql
CREATE TABLE inventory (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    edition TEXT,
    is_foil BOOLEAN DEFAULT 0,
    language TEXT,
    condition TEXT,
    quantity INTEGER DEFAULT 0,
    price REAL
);

CREATE TABLE sales (
    platform_order_id TEXT PRIMARY KEY,
    sale_date DATETIME DEFAULT CURRENT_TIMESTAMP,
    total_value REAL,
    status TEXT
);

CREATE TABLE sale_items (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    order_id TEXT,
    inventory_id INTEGER,
    quantity INTEGER,
    FOREIGN KEY(order_id) REFERENCES sales(platform_order_id),
    FOREIGN KEY(inventory_id) REFERENCES inventory(id)
);
```
