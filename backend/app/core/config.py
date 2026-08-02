import os
from typing import List

class Settings:
    PROJECT_NAME: str = "DataSage AI API"
    VERSION: str = "1.0.0"
    MAX_UPLOAD_MB: int = int(os.getenv("MAX_UPLOAD_MB", "25"))
    MAX_ROWS: int = int(os.getenv("MAX_ROWS", "100000"))
    FRONTEND_ORIGINS_RAW: str = os.getenv("FRONTEND_ORIGINS", "http://localhost:3000,http://127.0.0.1:3000")
    LLM_PROVIDER: str = os.getenv("LLM_PROVIDER", "gemini")
    GEMINI_API_KEY: str = os.getenv("GEMINI_API_KEY", "")

    @property
    def cors_origins(self) -> List[str]:
        if not self.FRONTEND_ORIGINS_RAW:
            return ["http://localhost:3000"]
        return [origin.strip() for origin in self.FRONTEND_ORIGINS_RAW.split(",") if origin.strip()]

settings = Settings()
