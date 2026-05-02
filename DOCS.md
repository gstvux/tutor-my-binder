# 📚 Documentação do Projeto

Esta página serve como índice para toda a documentação técnica do **RPA MTG Seller Crawler**.

## 🏗️ Core & Arquitetura
- **[Arquitetura do Sistema](./.docs/arquitetura.md)**: Visão geral da estrutura híbrida, fluxo de dados e decisões de design.
- **[Modelo de Domínio](./.docs/modelo_dominio.md)**: Definição das entidades do banco de dados e lógica de negócio.
- **[Setup & Deploy](./.docs/setup_deploy.md)**: Instruções detalhadas para ambiente de desenvolvimento e produção.

## ⚙️ Funcionalidades & Specs
- **[Orquestração de Preços](./.docs/spec_price_orchestration.md)**: Detalhes sobre o algoritmo de precificação, busca na LigaMagic e cache.
- **[Sincronização em Background](./.docs/background_sync.md)**: Funcionamento dos workers que atualizam imagens e preços sem bloquear a UI.
- **[Confiabilidade do Sync](./.docs/spec_background_sync_reliability.md)**: Estratégias de retry, tratamento de erros e resiliência do crawler.
- **[Importação de Dados](./.docs/spec_data_engineering_import.md)**: Como o sistema processa arquivos CSV de estoque e sincroniza com o banco local.
- **[Busca Reativa](./.docs/spec_reactive_search.md)**: Implementação da busca inteligente com normalização de strings.

## 🎨 Interface & UX
- **[Diretrizes de UI](./.docs/ui_guidelines.md)**: Padrões de design, cores, tipografia e heurísticas de usabilidade aplicadas no dashboard.

### Scripts Utilitários
- `python scripts/export_to_next.py`: Exporta o inventário precificado para `web/public/data.json`.
- `python scripts/mapper_bulk.py`: Tenta encontrar IDs da LigaMagic para cartas sem mapeamento.

---

## 🛠️ Guia Rápido de Comandos

### Iniciar o Projeto
```bash
# Terminal 1: Backend
python main.py

# Terminal 2: Frontend
cd web && npm run dev
```

### Manutenção de Preços
```bash
# Atualizar preços (respeitando cache de 12h)
python sync_prices.py

# Forçar atualização total
python sync_prices.py --force
```

### Instalação de Dependências
```bash
# Python
pip install -r requirements.txt
playwright install chromium

# Node.js
cd web && npm install
```
