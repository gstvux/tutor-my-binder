# Sincronização de Imagens em Background

Este projeto utiliza uma arquitetura de carregamento assíncrono para garantir que o dashboard permaneça rápido e responsivo, mesmo durante grandes importações.

## Como funciona

1.  **Importação Rápida**: O script `src.utils.importer` foca apenas em salvar os metadados das cartas (nomes, edição, quantidade) no banco de dados SQLite. Ele ignora a busca de imagens para ser instantâneo.
2.  **Trabalhador Silencioso**: Ao iniciar o servidor (`main.py`), uma tarefa de segundo plano (`background_image_sync`) é iniciada automaticamente.
3.  **Busca Gradual**: Esta tarefa identifica cartas que possuem `image_url` nula e busca as URLs na API do Scryfall, respeitando os limites de taxa (rate limiting).
4.  **Atualização em Tempo Real**: Assim que uma imagem é encontrada e salva no banco, o servidor envia uma notificação via **WebSocket** (`hot-reload`) para o frontend, que recarrega a grid automaticamente para exibir a nova imagem.

## Logs e Monitoramento

Por padrão, os logs dessa sincronização foram desativados para manter o terminal limpo. Para reativá-los para fins de debug, localize a função `background_image_sync` no arquivo `main.py` e descomente os comandos de `print`.
