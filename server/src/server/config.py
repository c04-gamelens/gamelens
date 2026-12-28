import os

from dotenv import load_dotenv

load_dotenv()


def _require(name: str) -> str:
    """Legge una variabile d'ambiente obbligatoria.

    Args:
        name: Nome della variabile d'ambiente da leggere.

    Returns:
        Il valore della variabile, come stringa non vuota.

    Raises:
        RuntimeError: Se la variabile non è definita o è vuota.
    """
    value = os.getenv(name)
    if not value:
        raise RuntimeError(f"Variabile d'ambiente mancante: {name}")
    return value


class Settings:
    """Configurazione dell'applicazione, letta dalle variabili d'ambiente.

    I valori vengono letti una sola volta, quando il modulo viene importato.
    Se una variabile obbligatoria manca, l'importazione fallisce con un
    `RuntimeError` e l'applicazione non parte.

    Attributes:
        database_url: URL di connessione al database (`DATABASE_URL`). Obbligatoria.
        twitch_client_id: Client ID dell'app Twitch usata per autenticarsi
            alle API di IGDB (`IGDB_CLIENT_ID`). Obbligatoria.
        twitch_client_secret: Client secret della stessa app Twitch
            (`IGDB_CLIENT_SECRET`). Obbligatoria, va tenuta riservata.
        cloudinary_cloud_name: nome del cloud di cloudinary. Obbligatoria
        cloudinary_api_key: API Key di cloudinary Obbligatoria.
        twitch_client_secret: API secret di cloudinary. Obbligatoria
        cors_origins: Origini autorizzate a chiamare l'API dal browser
            (`CORS_ORIGINS`). Si indicano separate da virgole; gli spazi
            e le voci vuote vengono ignorati. Se la variabile non è
            definita vale `["http://localhost:5173"]`.
    """

    database_url: str = _require("DATABASE_URL")
    twitch_client_id: str = _require("IGDB_CLIENT_ID")
    twitch_client_secret: str = _require("IGDB_CLIENT_SECRET")
    cloudinary_cloud_name: str = _require("CLOUDINARY_CLOUD_NAME")
    cloudinary_api_key: str = _require("CLOUDINARY_API_KEY")
    cloudinary_api_secret: str = _require("CLOUDINARY_API_SECRET")

    cors_origins: list[str] = [
        o.strip()
        for o in os.getenv("CORS_ORIGINS", "http://localhost:5173").split(",")
        if o.strip()
    ]


settings = Settings()
