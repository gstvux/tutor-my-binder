# Arquitetura do Sistema: RPA MTG Seller Crawler

## Visão Geral
O sistema é um agente de automação (RPA) projetado para monitorar vendas em plataformas de Magic: The Gathering e atualizar o estoque local de forma síncrona.

## Stack Tecnológica
- **Linguagem**: Python 3.10+
- **RPA/Navegação**: Playwright (para interação com interface web)
- **Banco de Dados**: SQLite (armazenamento local leve e persistente)
- **Configuração**: python-dotenv (gestão de credenciais e inputs)

## Fluxo de Dados
1. **Configuração**: O script carrega as variáveis do arquivo `.env`.
2. **Navegação**: O robô abre o navegador via Playwright e realiza o login.
3. **Extração**: O robô navega até a página de pedidos/vendas recentes e extrai os dados das cartas vendidas.
4. **Processamento**: O sistema verifica se as vendas já foram processadas no banco de dados local.
5. **Atualização**: Para cada nova venda, o sistema subtrai a quantidade correspondente do banco de dados SQLite.
6. **Log**: Todas as ações são registradas para auditoria.

## Organização de Pastas
- `/src/rpa`: Scripts de automação do navegador.
- `/src/db`: Camada de acesso ao banco de dados SQL.
- `/src/utils`: Funções auxiliares (configuração, log, helpers).
- `/database`: Local do arquivo `.db`.
