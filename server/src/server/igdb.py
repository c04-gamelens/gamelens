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
    def __init__(self) -> None:
        self._http = httpx.AsyncClient(timeout=10)
        self._token: str | None = None
        self._expires_at: float = 0

    async def close(self) -> None:
        await self._http.aclose()

    async def _get_token(self) -> str:
        # Riusa il token finché non sta per scadere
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
