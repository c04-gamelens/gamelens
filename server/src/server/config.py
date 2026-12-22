import os

from dotenv import load_dotenv

load_dotenv()


def _require(name: str) -> str:
    value = os.getenv(name)
    if not value:
        raise RuntimeError(f"Variabile d'ambiente mancante: {name}")
    return value


class Settings:
    database_url: str = _require("DATABASE_URL")
    twitch_client_id: str = _require("IGDB_CLIENT_ID")
    twitch_client_secret: str = _require("IGDB_CLIENT_SECRET")
    cors_origins: list[str] = [
        o.strip()
        for o in os.getenv("CORS_ORIGINS", "http://localhost:5173").split(",")
        if o.strip()
    ]


settings = Settings()
