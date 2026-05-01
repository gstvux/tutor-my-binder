# Spec de Engenharia de Dados: Fluxo de Importação e Integridade

## 1. Instrução de Ingestão de Dados (CSV Importer)
O sistema deve ser capaz de processar exportações nativas da Ligamagic sem necessidade de pré-edição manual.

**Encoding e Parsing**:
- Utilizar `latin1` como encoding padrão para leitura via Pandas.
- Mapeamento Mandatório:
    - `Card (EN)` -> `name_en`
    - `Card (PT)` -> `name_pt`
    - `Edicao (Sigla)` -> `edition`
    - `Quantidade` -> `quantity` (casting para `int`)

**Política de Idempotência (De-duplication)**:
- A unicidade de um item no inventário é definida pela tríade: `(name_en, edition, is_foil)`.
- **Ação em Conflito**: Se o item já existir, o sistema deve realizar um `UPDATE` apenas nos campos voláteis (`quantity`, `price`). Metadados fixos e URLs de imagem devem ser preservados.

## 2. Instrução de Normalização e Busca (Data Sanitization)
Para garantir a busca inteligente, os dados devem ser normalizados no momento da escrita.

**Normalização Unicode**:
- Todo nome (EN e PT) deve gerar uma versão normalizada (`name_en_norm`, `name_pt_norm`).
- Algoritmo: Decomposição NFD + Filtro de Mn (Mark, Nonspacing) + Lowercase.
- Objetivo: Tornar a busca imune a acentos, cedilhas e variações de caixa.

## 3. Instrução de Evolução de Esquema (Auto-Migration)
O banco de dados deve ser capaz de evoluir sem perda de dados.

**Regra de Inicialização**:
- Nunca utilizar `DROP TABLE` em ambientes de produção/uso.
- Utilizar `PRAGMA table_info` para inspecionar a estrutura atual.
- **Migração Dinâmica**: Adicionar colunas faltantes via `ALTER TABLE inventory ADD COLUMN ...` durante a inicialização da classe `Database`.

## 4. Guia de Execução para Agentes de Código
1. **Edição do Importer**: Ao alterar o mapeamento de colunas, sempre verificar se o campo existe no CSV original da Ligamagic para evitar `KeyError`.
2. **Novas Colunas**: Se uma nova métrica for necessária (ex: Preço Médio), adicione-a primeiro na lógica de `ALTER TABLE` no `database.py`.
3. **Escopo de Transação**: Sempre utilizar `with db._get_connection()` para garantir que conexões sejam fechadas corretamente em caso de erro no loop de importação.
