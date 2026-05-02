# 🃏 RPA MTG Seller Crawler

> Automação robusta para precificação e gerenciamento de inventário de Magic: The Gathering.

Este projeto é um sistema híbrido de RPA (Robotic Process Automation) e Dashboard Web projetado para vendedores de MTG. Ele sincroniza preços automaticamente com a LigaMagic, busca imagens no Scryfall e oferece uma interface moderna para controle de estoque.

---

## 🏗️ Arquitetura do Sistema

O projeto é dividido em duas camadas principais:

1.  **Backend (Python/FastAPI):** Orchestrador RPA responsável por:
    *   Scraping headless da LigaMagic (via Playwright).
    *   Sincronização de metadados com Scryfall API.
    *   Algoritmos de precificação dinâmica com suporte a descontos.
    *   Banco de dados local SQLite otimizado para busca inteligente.
    *   Servidor WebSocket para atualizações em tempo real.

2.  **Frontend (Next.js 15+):** Dashboard administrativo com:
    *   Interface reativa e de alta performance.
    *   Busca inteligente com normalização de nomes (EN/PT).
    *   Visualização de inventário com feedback em tempo real (Hot-reload).
    *   Design baseado em heurísticas cognitivas (Anchoring & Discounting).

---

## 🚀 Tecnologias

### Backend
- **Python 3.10+**
- **FastAPI** (API & WebSockets)
- **Playwright** (Navegação Automática/Headless)
- **SQLAlchemy/SQLite** (Persistência)
- **Pandas** (Processamento de dados)
- **BeautifulSoup4** (Parsing HTML)

### Frontend
- **Next.js 15 (App Router)**
- **React 19**
- **Tailwind CSS 4**
- **TypeScript**
- **Lucide React** (Icons)

---

## 🛠️ Instalação e Configuração

### Pré-requisitos
- Python 3.10 ou superior
- Node.js 20 ou superior
- Playwright Browser Binaries

### Configuração do Ambiente

1. **Clone o repositório:**
   ```bash
   git clone https://github.com/usuario/rpa-mtg-seller-crawler.git
   cd rpa-mtg-seller-crawler
   ```

2. **Backend Setup:**
   ```bash
   # Criar ambiente virtual
   python -m venv venv
   source venv/bin/activate  # Linux/macOS
   # venv\Scripts\activate   # Windows

   # Instalar dependências
   pip install -r requirements.txt

   # Instalar browsers do Playwright
   playwright install chromium
   ```

3. **Frontend Setup:**
   ```bash
   cd web
   npm install
   ```

4. **Variáveis de Ambiente:**
   Copie o arquivo `.env.example` para `.env` e ajuste as configurações conforme necessário:
   ```bash
   cp .env.example .env
   ```

---

## ⌨️ Comandos Disponíveis (Tasks)

### Backend & RPA
| Comando | Descrição |
| :--- | :--- |
| `python main.py` | Inicia o servidor FastAPI e os workers de sincronização em background. |
| `python sync_prices.py` | Executa o script de sincronização de preços para todo o inventário. |
| `python sync_prices.py --force` | Força a atualização de preços ignorando o cache de 12h. |
| `pytest` | Executa a suíte de testes unitários. |

### Frontend
| Comando | Descrição |
| :--- | :--- |
| `npm run dev` | Inicia o servidor de desenvolvimento do Next.js (em `http://localhost:3000`). |
| `npm run build` | Gera o build de produção do frontend. |
| `npm run start` | Inicia o servidor de produção do Next.js. |

### Scripts Utilitários
| Comando | Descrição |
| :--- | :--- |
| `python scripts/export_to_next.py` | Exporta o inventário precificado para um arquivo JSON consumível pelo frontend. |
| `python scripts/mapper_bulk.py` | Executa o mapeamento em massa de cartas para IDs da LigaMagic. |

---

## 📂 Estrutura do Projeto

```text
.
├── .docs/              # Documentação técnica detalhada
├── database/           # Arquivos do banco de dados SQLite
├── scripts/            # Scripts utilitários e de migração
├── src/
│   ├── db/             # Camada de persistência (Modelos e DB)
│   ├── rpa/            # Lógica de scraping e automação
│   ├── templates/      # Templates Jinja2 (legado/fallback)
│   └── utils/          # Helpers (Pricing, Scryfall, Config)
├── web/                # Aplicação Frontend (Next.js)
├── main.py             # Entry point do servidor backend
├── sync_prices.py      # Script CLI para sincronização de massa
└── requirements.txt    # Dependências Python
```

---

## 📖 Documentação Detalhada

Para mais detalhes sobre o funcionamento interno, consulte os documentos na pasta [`.docs`](./.docs):

- [Arquitetura do Sistema](./.docs/arquitetura.md)
- [Sincronização em Background](./.docs/background_sync.md)
- [Modelo de Domínio](./.docs/modelo_dominio.md)
- [Orquestração de Preços](./.docs/spec_price_orchestration.md)
- [Busca Reativa](./.docs/spec_reactive_search.md)

---

## 🤝 Contribuição

1. Faça um Fork do projeto.
2. Crie uma branch para sua feature (`git checkout -b feature/nova-feature`).
3. Commit suas mudanças (`git commit -m 'Add: nova feature'`).
4. Push para a branch (`git push origin feature/nova-feature`).
5. Abra um Pull Request.

---

Developed by [Gstv](https://github.com/gstv)
