import random
import time
from typing import Any, Literal, cast, overload

import httpx

from .config import settings

TOKEN_URL = "https://id.twitch.tv/oauth2/token"
IGDB_URL = "https://api.igdb.com/v4"

# Filtro: solo giochi "reali", con copertina e almeno un minimo di voti
BASE_FILTER = "cover != null & rating_count > 10 & version_parent = null"
FIELDS = {
    "name,summary,"
    "rating,"
    "first_release_date,"
    "cover.url,"
    "genres.name,"
    "platforms.name,"
    "involved_companies.developer"
}

POOL_SIZE = 500  # massimo consentito da IGDB per richiesta
MAX_OFFSET = 5000  # limite di offset di IGDB: verifica sulla documentazione


class IgdbClient:
    """Client asincrono per le API di IGDB.

    Gestisce l'autenticazione tramite Twitch (flusso OAuth `client_credentials`)
    e invia le richieste a IGDB con `httpx`. Il token di accesso viene
    mantenuto in memoria e rinnovato solo quando sta per scadere.

    Le credenziali (`twitch_client_id`, `twitch_client_secret`) vengono lette
    da `settings`. L'istanza va chiusa con `close()` quando non serve più
    (per esempio allo shutdown dell'applicazione).

    Attributes:
        _http: Client HTTP asincrono condiviso da tutte le richieste, con
            timeout di 10 secondi.
        _token: Token di accesso corrente, o `None` se non ancora richiesto.
        _expires_at: Istante di scadenza del token, come timestamp Unix.
    """

    def __init__(self) -> None:
        """Crea il client HTTP e inizializza lo stato del token (assente)."""
        self._http = httpx.AsyncClient(timeout=10)
        self._token: str | None = None
        self._expires_at: float = 0

    async def close(self) -> None:
        """Chiude il client HTTP e libera le connessioni aperte."""
        await self._http.aclose()

    async def _get_token(self) -> str:
        """Restituisce un token di accesso valido per le API di IGDB.

        Se il token in memoria è ancora valido per almeno 60 secondi lo
        riusa, altrimenti ne richiede uno nuovo a Twitch e lo memorizza.

        Returns:
            Il token di accesso (`access_token`).

        Raises:
            httpx.HTTPStatusError: Se Twitch risponde con un errore
                (per esempio credenziali non valide).
        """
        if self._token and time.time() < self._expires_at - 60:
            return self._token
        response = await self._http.post(
            TOKEN_URL,
            params={
                "client_id": settings.twitch_client_id,
                "client_secret": settings.twitch_client_secret,
                "grant_type": "client_credentials",
            },
        )
        response.raise_for_status()
        data = response.json()
        self._token = str(data["access_token"])
        self._expires_at = time.time() + data["expires_in"]
        return str(self._token)

    @overload
    async def _post(self, endpoint: Literal["games/count"], body: str) -> dict[str, int]: ...

    @overload
    async def _post(self, endpoint: Literal["games"], body: str) -> list[dict[str, Any]]: ...

    async def _post(self, endpoint: str, body: str) -> dict[str, int] | list[dict[str, Any]]:
        """Invia una richiesta POST a un endpoint di IGDB.

        Ottiene il token (rinnovandolo se serve) e aggiunge le intestazioni
        richieste da IGDB (`Client-ID` e `Authorization`).

        Args:
            endpoint: Endpoint di IGDB, senza `/` iniziale, per esempio
                `"games"` o `"games/count"`.
            body: Query nel linguaggio Apicalypse di IGDB, inviata come
                corpo della richiesta (per esempio `"fields name; limit 10;"`).

        Returns:
            Il JSON della risposta: un dizionario per `games/count`
            (per esempio `{"count": 1234}`), una lista di dizionari per
            `games`.

        Raises:
            httpx.HTTPStatusError: Se IGDB risponde con un errore HTTP.
        """
        token = await self._get_token()
        response = await self._http.post(
            f"{IGDB_URL}/{endpoint}",
            content=body,
            headers={
                "Client-ID": settings.twitch_client_id,
                "Authorization": f"Bearer {token}",
                "Accept": "application/json",
            },
        )
        response.raise_for_status()
        return cast(dict[str, int] | list[dict[str, Any]], response.json())

    async def random_games(self, limit: int) -> list[dict[str, Any]]:
        """Restituisce una selezione casuale di giochi da IGDB.

        Procede in tre passi: conta i giochi che rispettano `BASE_FILTER`,
        scarica un blocco di `POOL_SIZE` giochi a partire da un offset
        casuale e ne estrae `limit` a caso. In questo modo basta una sola
        richiesta di giochi invece di scaricarli tutti.

        Args:
            limit: Numero di giochi da restituire. Se il blocco scaricato
                ne contiene meno, vengono restituiti tutti quelli
                disponibili.

        Returns:
            Una lista di dizionari, uno per gioco, con i campi richiesti in
            `FIELDS`. Lista vuota se nessun gioco rispetta il filtro.

        Raises:
            httpx.HTTPStatusError: Se IGDB o Twitch rispondono con un errore.
        """
        # 1) quanti giochi rispettano il filtro
        count = (await self._post("games/count", f"where {BASE_FILTER};"))["count"]
        if count == 0:
            return []

        # 2) un blocco di giochi a offset casuale
        reachable = min(count, MAX_OFFSET + POOL_SIZE)
        offset = random.randint(0, max(0, reachable - POOL_SIZE))
        pool = await self._post(
            "games",
            f"fields {FIELDS}; where {BASE_FILTER}; "
            f"sort id asc; limit {POOL_SIZE}; offset {offset};",
        )

        # 3) estrazione casuale dal blocco
        return random.sample(pool, k=min(limit, len(pool)))
