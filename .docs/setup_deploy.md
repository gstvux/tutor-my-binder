# Setup e Implantação

Instruções para configurar e rodar o robô localmente.

## Pré-requisitos
- Python 3.10 ou superior.
- Pip (gerenciador de pacotes).

## Instalação

1. **Clonar o repositório** (ou acessar a pasta do projeto).
2. **Criar um ambiente virtual**:
   ```bash
   python -m venv venv
   source venv/bin/activate  # Linux/macOS
   # ou
   .\venv\Scripts\activate  # Windows
   ```
3. **Instalar dependências**:
   ```bash
   pip install -r requirements.txt
   ```
4. **Instalar navegadores do Playwright**:
   ```bash
   playwright install chromium
   ```

## Configuração do .env

Renomeie o arquivo `.env.example` para `.env` e preencha os campos:
- `PLATFORM_USER`: Seu e-mail ou login da plataforma.
- `PLATFORM_PASSWORD`: Sua senha.
- `TARGET_STORE_URL`: O link para a sua loja ou painel de administrador.

## Execução

Para rodar o processo de sincronização:
```bash
python main.py
```

## Segurança
- O arquivo `.env` nunca deve ser enviado para o repositório Git.
- O banco de dados `database/*.db` também está ignorado por padrão para evitar conflitos de dados locais em ambientes de desenvolvimento diferentes.
 stone
