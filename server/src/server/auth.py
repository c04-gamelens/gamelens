import hashlib
import secrets
from datetime import UTC, datetime, timedelta
from typing import Annotated, Literal
from urllib.parse import urlencode

import httpx
from fastapi import APIRouter, Depends, Header, HTTPException, Query, Request, Response, status
from fastapi.responses import RedirectResponse
from google.auth.transport import requests as google_requests
from google.oauth2 import id_token as google_id_token
from sqlalchemy import func, select, update
from sqlalchemy.orm import Session

from .config import settings
from .database import get_db
from .dependencies import SESSION_COOKIE, get_current_user, hash_session_token, require_session_id
from .models import Account, Sessione, TipoAccount, Utente
from .schemas import ErrorOutput, UtenteOutput

router = APIRouter(prefix="/api/auth", tags=["auth"])

GOOGLE_AUTH_ENDPOINT = "https://accounts.google.com/o/oauth2/v2/auth"
GOOGLE_TOKEN_ENDPOINT = "https://oauth2.googleapis.com/token"
STATE_COOKIE = "gamelens_oauth_state"


def _hash_oauth_state(raw_state: str) -> str:
    """Calcola l'hash SHA-256 del parametro `state` OAuth.

    Serve per confrontare in modo sicuro il valore ricevuto nel cookie con
    quello restituito da Google durante il callback.
    """
    return hashlib.sha256(raw_state.encode("utf-8")).hexdigest()


def _sanitize_redirect_to(redirect_to: str) -> str:
    """Garantisce che il redirect post-login resti su un percorso interno.

    Blocca URL assoluti o protocol-relative (`//`) per evitare open redirect.
    """
    if redirect_to.startswith("/") and not redirect_to.startswith("//"):
        return redirect_to
    return "/"


@router.get(
    "/google/login",
    summary="Avvia il login/registrazione con Google",
    description=(
        "sia per la registrazione e sia per l'autenticazione con Google "
        "i due flussi coincidono, l'account viene creato al primo accesso. "
        "Risponde con un redirect 302 verso Google."
    ),
    status_code=302,
    response_class=RedirectResponse,
    responses={
        302: {
            "description": "Redirect verso la pagina di autenticazione Google",
            "headers": {"Location": {"schema": {"type": "string"}}},
        },
    },
)
def google_login(
    client: Annotated[
        Literal["web", "desktop"],
        Query(description="Chi avvia il login. 'desktop' = client desktop"),
    ] = "web",
    redirect_to: Annotated[
        str,
        Query(
            max_length=200,
            pattern=r"^/([^/\\\s]\S*)?$",
            description="Percorso interno a cui tornare dopo il login (deve iniziare con '/').",
        ),
    ] = "/",
) -> RedirectResponse:
    """Avvia il login con Google.

    Genera uno `state` casuale anti-CSRF, lo salva in un cookie `HttpOnly`
    insieme a `client` e `redirect_to` e reindirizza il browser alla pagina
    di autenticazione di Google (risposta 302).

    Args:
        client: Tipo di client che avvia il login, `web` o `desktop`.
            Il default è `web`.
        redirect_to: Percorso interno dell'applicazione a cui tornare dopo il
            login. Deve iniziare con `/` (non sono ammesse URL esterne né
            `//`, per evitare open redirect) e avere al massimo 200 caratteri.
            Il default è `/`.

    Returns:
        Una `RedirectResponse` con status 302 verso l'endpoint OAuth di
        Google.
    """
    safe_redirect = _sanitize_redirect_to(redirect_to)
    raw_state = secrets.token_urlsafe(32)

    params = {
        "client_id": settings.google_client_id,
        "response_type": "code",
        "scope": "openid email profile",
        "redirect_uri": settings.google_redirect_uri,
        "state": raw_state,
        "prompt": "select_account",
    }

    response = RedirectResponse(f"{GOOGLE_AUTH_ENDPOINT}?{urlencode(params)}", status_code=302)
    # cookie temporaneo per validare state e contesto al callback
    response.set_cookie(
        key=STATE_COOKIE,
        value=f"{_hash_oauth_state(raw_state)}:{client}:{safe_redirect}",
        httponly=True,
        samesite="lax",
        path="/api/auth/google",
        max_age=300,
    )
    return response


@router.get(
    "/google/callback",
    summary="Completa il login/registrazione con Google",
    description=(
        "Valida lo `state`, scambia il codice autorizzativo con Google, "
        "verifica l'ID token, crea o recupera l'account (`UTENTE`), apre una "
        "sessione sul database e imposta il cookie di sessione."
    ),
    status_code=302,
    response_class=RedirectResponse,
    responses={
        302: {
            "description": "Redirect verso il percorso interno richiesto dopo il login",
            "headers": {"Location": {"schema": {"type": "string"}}},
        },
        400: {"model": ErrorOutput, "description": "Parametri di callback non validi"},
        401: {
            "model": ErrorOutput,
            "description": "State non valido o token Google non verificato",
        },
    },
)
def google_callback(
    request: Request,
    db: Annotated[Session, Depends(get_db)],
    code: str | None = None,
    state: str | None = None,
    error: str | None = None,
) -> RedirectResponse:
    """Completa il flusso OAuth 2.0 con Google e crea la sessione.

    Args:
        request: Richiesta HTTP corrente, usata per leggere il cookie di
            stato OAuth.
        db: Sessione del database, fornita da `get_db`.
        code: Codice di autorizzazione restituito da Google.
        state: Token anti-CSRF restituito da Google.
        error: Eventuale errore OAuth restituito da Google.

    Returns:
        Una `RedirectResponse` con status 302 verso `redirect_to` e cookie
        di sessione impostato.

    Raises:
        HTTPException: 400 se mancano parametri obbligatori o Google ha
            restituito un errore; 401 se `state`, scambio codice o `id_token`
            non sono validi.
    """
    if error or not code or not state:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail="Callback OAuth non valido"
        )

    raw_state_cookie = request.cookies.get(STATE_COOKIE)
    if not raw_state_cookie:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Stato OAuth mancante o scaduto",
        )

    try:
        expected_state_hash, client, redirect_to = raw_state_cookie.split(":", 2)
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Stato OAuth non valido",
        ) from exc

    if not secrets.compare_digest(_hash_oauth_state(state), expected_state_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="State OAuth non corrispondente",
        )

    # scambio authorization code -> token Google
    try:
        token_resp = httpx.post(
            GOOGLE_TOKEN_ENDPOINT,
            data={
                "code": code,
                "client_id": settings.google_client_id,
                "client_secret": settings.google_client_secret,
                "redirect_uri": settings.google_redirect_uri,
                "grant_type": "authorization_code",
            },
            timeout=10.0,
        )
    except httpx.HTTPError as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Errore durante lo scambio codice OAuth",
        ) from exc

    if token_resp.status_code != 200:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Scambio codice OAuth fallito",
        )

    raw_id_token = token_resp.json().get("id_token")
    if not raw_id_token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="ID token mancante",
        )

    try:
        claims = google_id_token.verify_oauth2_token(
            raw_id_token,
            google_requests.Request(),
            audience=settings.google_client_id,
        )
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token Google non valido o scaduto",
        ) from exc

    email = (claims.get("email") or "").strip().lower()
    if not email or not claims.get("email_verified"):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Email Google non verificata",
        )

    # lookup case-insensitive per evitare account duplicati
    account = db.execute(
        select(Account).where(func.lower(Account.email) == email)
    ).scalar_one_or_none()

    if account is None:
        # la registrazione via OAuth crea sempre e solo profili UTENTE
        account = Account(email=email, tipo=TipoAccount.UTENTE)
        db.add(account)
        db.flush()

        base_nick = (claims.get("name") or email.split("@")[0]).strip()
        base_nick = "".join(ch for ch in base_nick if ch.isalnum() or ch in ("_", "-")) or "user"
        nickname = f"{base_nick[:20]}_{account.id}"[:30]

        utente = Utente(
            account_id=account.id,
            tipo=TipoAccount.UTENTE,
            nickname=nickname,
            avatar=claims.get("picture"),
        )
        db.add(utente)

    raw_session_token = secrets.token_urlsafe(32)
    expires_at = datetime.now(UTC) + timedelta(seconds=settings.session_ttl_seconds)

    sessione = Sessione(
        token_hash=hash_session_token(raw_session_token),
        account_id=account.id,
        client=client if client in ("web", "desktop") else "web",
        expires_at=expires_at,
    )
    db.add(sessione)
    db.commit()

    safe_redirect = _sanitize_redirect_to(redirect_to)
    response = RedirectResponse(safe_redirect, status_code=302)
    response.delete_cookie(STATE_COOKIE, path="/api/auth/google")
    response.set_cookie(
        key=SESSION_COOKIE,
        value=raw_session_token,
        httponly=True,
        samesite="lax",
        path="/",
        max_age=settings.session_ttl_seconds,
    )
    return response


@router.get(
    "/me",
    summary="Utente corrente",
    description=(
        "Il frontend lo chiama all'avvio per sapere se c'è una sessione valida: "
        "200 = loggato, 401 = visitatore."
    ),
    response_model=UtenteOutput,
    responses={
        401: {"model": ErrorOutput, "description": "Nessuna sessione valida (visitatore)"},
        403: {"model": ErrorOutput, "description": "Account sospeso o bannato"},
        404: {"model": ErrorOutput, "description": "Account della sessione non più esistente"},
    },
)
def me(user: Annotated[UtenteOutput, Depends(get_current_user)]) -> UtenteOutput:
    """Restituisce il profilo dell'utente autenticato.

    L'utente viene ricavato da `get_current_user`, che verifica la sessione
    della richiesta (per esempio dal token). Se l'autenticazione fallisce,
    la dipendenza solleva l'errore (tipicamente 401) e questa funzione non
    viene eseguita.

    Args:
        user: Utente corrente, già autenticato, fornito da `get_current_user`.

    Returns:
        Lo stesso `UtenteOutput` ricevuto, serializzato come risposta JSON.
    """
    return user


@router.post(
    "/logout",
    summary="Disconnette l'utente",
    description="invalida la sessione e cancella il cookie.",
    status_code=204,
    responses={
        401: {"model": ErrorOutput, "description": "Nessuna sessione da chiudere"},
        403: {"model": ErrorOutput, "description": "Origine della richiesta non consentita (CSRF)"},
    },
)
def logout(
    session_id: Annotated[str, Depends(require_session_id)],
    db: Annotated[Session, Depends(get_db)],
    origin: Annotated[str | None, Header()] = None,
) -> Response:
    """Chiude la sessione corrente dell'utente (logout).

    Controlla l'intestazione `Origin` della richiesta, revoca la sessione nel
    database impostando `revoked_at` e cancella il cookie di sessione dal
    browser. L'operazione è idempotente: se la sessione risulta già revocata
    o non esiste, non cambia nulla e la risposta è comunque 204.

    Args:
        session_id: Token di sessione ricevuto dal client, fornito da
            `require_session_id`. Nel database viene confrontato in forma
            di hash.
        db: Sessione del database, fornita da `get_db`.
        origin: Valore dell'intestazione `Origin`, se presente. Se è
            indicata, deve essere una delle origini consentite in
            `settings.cors_origins`. Serve come protezione contro richieste
            di logout partite da siti terzi.

    Returns:
        Una `Response` con status 204 (nessun contenuto) che elimina il
        cookie `SESSION_COOKIE`.

    Raises:
        HTTPException: 403 se l'origine è presente ma non consentita.
    """
    normalized_origin = origin.rstrip("/") if origin is not None else None
    if normalized_origin is not None and normalized_origin not in settings.cors_origins:
        raise HTTPException(status_code=403, detail="Origine non consentita")

    token_hash = hash_session_token(session_id)

    stmt = (
        update(Sessione)
        .where(
            Sessione.token_hash == token_hash,
            Sessione.revoked_at.is_(None),
        )
        .values(revoked_at=func.now())
    )

    db.execute(stmt)
    db.commit()
    response = Response(status_code=204)
    response.delete_cookie(SESSION_COOKIE, path="/")
    return response
