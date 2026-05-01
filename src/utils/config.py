import os
from dotenv import load_dotenv

# Carrega as variáveis do arquivo .env
load_dotenv()

class Config:
    PLATFORM_USER = os.getenv("PLATFORM_USER")
    PLATFORM_PASSWORD = os.getenv("PLATFORM_PASSWORD")
    DB_PATH = os.getenv("DB_PATH", "database/estoque.db")
    
    CHECK_INTERVAL_SECONDS = int(os.getenv("CHECK_INTERVAL_SECONDS", "3600"))
    MIN_PRICE_THRESHOLD = float(os.getenv("MIN_PRICE_THRESHOLD", "0.50"))
    TARGET_STORE_URL = os.getenv("TARGET_STORE_URL")

    @classmethod
    def validate(cls):
        """Valida se as configurações críticas foram preenchidas."""
        missing = []
        if not cls.PLATFORM_USER or cls.PLATFORM_USER == "seu_usuario_aqui":
            missing.append("PLATFORM_USER")
        if not cls.PLATFORM_PASSWORD or cls.PLATFORM_PASSWORD == "sua_senha_aqui":
            missing.append("PLATFORM_PASSWORD")
        
        if missing:
            raise ValueError(f"As seguintes variáveis de ambiente precisam ser configuradas no .env: {', '.join(missing)}")
