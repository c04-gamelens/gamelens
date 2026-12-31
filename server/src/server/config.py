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
        google_client_id: Client ID OAuth 2.0 di Google Cloud
            (`GOOGLE_CLIENT_ID`). Obbligatoria.
        google_client_secret: Client secret OAuth 2.0 di Google Cloud
            (`GOOGLE_CLIENT_SECRET`). Obbligatoria, va tenuta riservata.
        google_redirect_uri: URI di callback registrato su Google Cloud
            (`GOOGLE_REDIRECT_URI`). Obbligatoria.
        google_auth_endpoint: Endpoint di autorizzazione OAuth 2.0 di Google
            (`GOOGLE_AUTH_ENDPOINT`). Default ufficiale Google.
        google_token_endpoint: Endpoint di scambio token OAuth 2.0 di Google
            (`GOOGLE_TOKEN_ENDPOINT`). Default ufficiale Google.
        session_cookie_name: Nome del cookie di sessione
            (`SESSION_COOKIE_NAME`). Default `"gamelens_session"`.
        session_ttl_seconds: Durata della sessione in secondi
            (`SESSION_TTL_SECONDS`). Default `604800` (7 giorni).
        cors_origins: Origini autorizzate a chiamare l'API dal browser
            (`CORS_ORIGINS`). Si indicano separate da virgole; spazi,
            slash finali e voci vuote vengono normalizzati. Se la variabile
            non è definita vale `["http://localhost:5173"]`.
    """

    database_url: str = _require("DATABASE_URL")
    twitch_client_id: str = _require("IGDB_CLIENT_ID")
    twitch_client_secret: str = _require("IGDB_CLIENT_SECRET")

    cloudinary_cloud_name: str = _require("CLOUDINARY_CLOUD_NAME")
    cloudinary_api_key: str = _require("CLOUDINARY_API_KEY")
    cloudinary_api_secret: str = _require("CLOUDINARY_API_SECRET")

    # credenziali OAuth 2.0 per login e registrazione con Google
    google_client_id: str = _require("GOOGLE_CLIENT_ID")
    google_client_secret: str = _require("GOOGLE_CLIENT_SECRET")
    google_redirect_uri: str = _require("GOOGLE_REDIRECT_URI")

    # endpoint OAuth 2.0 Google (sovrascrivibili via env se necessario)
    google_auth_endpoint: str = (
        os.getenv("GOOGLE_AUTH_ENDPOINT", "https://accounts.google.com/o/oauth2/v2/auth").strip()
        or "https://accounts.google.com/o/oauth2/v2/auth"
    )
    google_token_endpoint: str = (
        os.getenv("GOOGLE_TOKEN_ENDPOINT", "https://oauth2.googleapis.com/token").strip()
        or "https://oauth2.googleapis.com/token"
    )

    # parametri di sessione e cookie
    session_cookie_name: str = (
        os.getenv("SESSION_COOKIE_NAME", "gamelens_session").strip() or "gamelens_session"
    )
    session_ttl_seconds: int = int(os.getenv("SESSION_TTL_SECONDS", "604800"))

    cors_origins: list[str] = [
        o.strip().rstrip("/")
        for o in os.getenv("CORS_ORIGINS", "http://localhost:5173").split(",")
        if o.strip()
    ]


settings = Settings()
