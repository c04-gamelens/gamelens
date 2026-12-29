from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Protocol
from urllib.parse import urlencode

import httpx
from google.auth import exceptions as google_exceptions
from google.auth.transport import requests as google_requests
from google.oauth2 import id_token as google_id_token


class ServizioEsternoNonDisponibileError(Exception):
    """Eccezione di dominio per errori di rete, timeout o risposte 5xx del provider."""


class CredenzialiOAuthNonValideError(Exception):
    """Eccezione di dominio per code rifiutato/4xx, token non valido o claims incompleti."""


@dataclass(frozen=True)
class IdentitaUtente:
    """Rappresenta l'identità normalizzata restituita dal provider di autenticazione."""

    subject: str
    email: str
    email_verified: bool
    nome: str | None = None
    avatar_url: str | None = None


class IProviderAutenticazione(Protocol):
    """Interfaccia Target (DPD §2.1) per l'integrazione con provider OAuth."""

    def avvia_autenticazione(self, *, state: str | None = None) -> str:
        """Restituisce l'URL di autorizzazione a cui reindirizzare il client."""
        ...

    async def completa_autenticazione(self, code: str) -> IdentitaUtente:
        """Scambia il codice OAuth e restituisce l'identità utente verificata."""
        ...


class GoogleOAuthClient:
    """Adaptee (DPD §2.1): incapsula chiamate HTTP con httpx e verifica ID token."""

    def __init__(
        self,
        *,
        auth_endpoint: str,
        token_endpoint: str,
        client_id: str,
        client_secret: str,
        redirect_uri: str,
        timeout: float = 10.0,
    ) -> None:
        self.auth_endpoint = auth_endpoint
        self.token_endpoint = token_endpoint
        self.client_id = client_id
        self.client_secret = client_secret
        self.redirect_uri = redirect_uri
        self.timeout = timeout

    def build_authorize_url(self, *, state: str | None = None) -> str:
        """Costruisce l'URL completo per l'autorizzazione Google OAuth 2.0."""
        params: dict[str, str] = {
            "client_id": self.client_id,
            "response_type": "code",
            "scope": "openid email profile",
            "redirect_uri": self.redirect_uri,
            "prompt": "select_account",
        }
        if state:
            params["state"] = state
        return f"{self.auth_endpoint}?{urlencode(params)}"

    async def exchange_code(self, code: str) -> dict[str, Any]:
        """Scambia l'authorization code con i token rilasciati da Google."""
        async with httpx.AsyncClient(timeout=self.timeout) as client:
            response = await client.post(
                self.token_endpoint,
                data={
                    "code": code,
                    "client_id": self.client_id,
                    "client_secret": self.client_secret,
                    "redirect_uri": self.redirect_uri,
                    "grant_type": "authorization_code",
                },
            )
            response.raise_for_status()
            data = response.json()
            if not isinstance(data, dict):
                raise ValueError("Risposta token Google non valida")
            return data

    def verify_id_token(self, raw_id_token: str) -> dict[str, Any]:
        """Verifica firma, scadenza e audience dell'ID token tramite google-auth."""
        request = google_requests.Request()
        try:
            claims = google_id_token.verify_oauth2_token(
                raw_id_token,
                request,
                audience=self.client_id,
                clock_skew_in_seconds=10,
            )
        except ValueError as exc:
            print("Verifica ID token fallita:", repr(exc))
            raise
        if not isinstance(claims, dict):
            raise ValueError("Claims ID token non validi")
        return claims


class GoogleAuthAdapter:
    """Adapter (DPD §2.1): adatta GoogleOAuthClient a IProviderAutenticazione."""

    def __init__(self, client: GoogleOAuthClient) -> None:
        self._client = client

    def avvia_autenticazione(self, *, state: str | None = None) -> str:
        return self._client.build_authorize_url(state=state)

    async def completa_autenticazione(self, code: str) -> IdentitaUtente:
        try:
            payload = await self._client.exchange_code(code)
        except httpx.HTTPStatusError as exc:
            status_code = exc.response.status_code
            if 400 <= status_code < 500:
                raise CredenzialiOAuthNonValideError(
                    "Codice di autorizzazione Google rifiutato o scaduto"
                ) from exc
            raise ServizioEsternoNonDisponibileError(
                "Provider Google non disponibile (errore 5xx)"
            ) from exc
        except httpx.HTTPError as exc:
            raise ServizioEsternoNonDisponibileError("Provider Google non raggiungibile") from exc
        except ValueError as exc:
            raise CredenzialiOAuthNonValideError("Risposta token Google non valida") from exc

        raw_id_token = payload.get("id_token")
        if not raw_id_token or not isinstance(raw_id_token, str):
            raise CredenzialiOAuthNonValideError("ID token mancante nella risposta Google")

        try:
            claims = self._client.verify_id_token(raw_id_token)
        except google_exceptions.TransportError as exc:
            raise ServizioEsternoNonDisponibileError("Provider Google non raggiungibile") from exc
        except (ValueError, google_exceptions.GoogleAuthError) as exc:
            raise CredenzialiOAuthNonValideError("ID token Google non valido") from exc

        subject = claims.get("sub")
        email = (claims.get("email") or "").strip().lower()
        if not subject or not email:
            raise CredenzialiOAuthNonValideError("Claims Google incompleti")

        nome_raw = claims.get("name")
        avatar_raw = claims.get("picture")

        return IdentitaUtente(
            subject=str(subject),
            email=email,
            email_verified=bool(claims.get("email_verified", False)),
            nome=str(nome_raw) if nome_raw else None,
            avatar_url=str(avatar_raw) if avatar_raw else None,
        )


class IntegrazioneServiziEsterniService:
    """Client (DPD §2.1): usa esclusivamente l'interfaccia Target IProviderAutenticazione."""

    def __init__(self, provider: IProviderAutenticazione) -> None:
        self._provider = provider

    def avvia_autenticazione(self, *, state: str | None = None) -> str:
        return self._provider.avvia_autenticazione(state=state)

    async def completa_autenticazione(self, code: str) -> IdentitaUtente:
        return await self._provider.completa_autenticazione(code)
