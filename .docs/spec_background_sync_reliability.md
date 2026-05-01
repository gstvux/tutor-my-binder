# Spec de Arquitetura: Sincronização em Background e Confiabilidade de UI

## 1. Instrução de Processamento Assíncrono (Background Task)
O sistema deve operar em duas camadas: uma de persistência imediata e outra de enriquecimento tardio.

**Regra de Gatilho**: A tarefa de background deve ser iniciada no `startup` do servidor e rodar em um loop infinito com `asyncio.sleep` para não bloquear o Event Loop.

**Filtro de Seleção**: O trabalhador deve buscar registros onde `image_url IS NULL`. 

**Proteção de Ciclo (Infinite Loop Guard)**:
- Se a API de terceiros (Scryfall) retornar um resultado vazio ou erro, o campo `image_url` **DEVE** ser atualizado para uma string vazia (`""`) em vez de permanecer `NULL`.
- Objetivo: Garantir que o registro saia da fila de processamento imediato e evitar repetições infinitas no terminal.

## 2. Instrução de Comunicação Real-time (WebSocket)
A interface deve ser reativa a eventos externos sem necessidade de polling.

**Evento de Hot-Reload**: Sempre que um enriquecimento de dados (como o download de uma imagem) for concluído com sucesso, o servidor deve emitir um broadcast via WebSocket com o tipo `hot-reload`.

**Comportamento do Cliente**: O Frontend (Alpine.js) deve escutar o evento `hot-reload` e disparar sua função de `fetchData()` para atualizar a visualização do usuário de forma transparente.

## 3. Instrução de Estética de Terminal (TUI Guidelines)
Logs de processos secundários não devem competir visualmente com os logs principais da aplicação (HTTP/Auth).

**Estilização ANSI**:
- Utilizar cores "Dim" ou "Bright Black" (Código ANSI `\033[90m`).
- Utilizar itálico (Código ANSI `\033[3m`) para denotar processo de fundo.
- Prefixar com ícones ontológicos (Ex: `⚙️`) para rápida identificação visual.

## 4. Guia de Edição para Agentes de Código
Ao modificar o loop de sincronização:
1. **Localizar o Cursor**: Identificar o loop `while True` dentro da `background_image_sync`.
2. **Manter Rate Limit**: Nunca remover o `asyncio.sleep` após chamadas de API externas para evitar bloqueio por IP (Rate Limiting).
3. **Persistência Atômica**: Garantir que cada atualização de banco de dados seja seguida por um `conn.commit()` dentro da transação.
4. **Resiliência**: Envolver o corpo do loop em um `try/except` genérico para que um erro em uma única carta não derrube o serviço de sincronização inteiro.
