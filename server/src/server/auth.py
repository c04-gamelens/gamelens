from typing import Annotated, Literal

from fastapi import APIRouter, Depends, Header, HTTPException, Query, Response
from fastapi.responses import RedirectResponse
from sqlalchemy import func, update
from sqlalchemy.orm import Session

from .config import settings
from .database import get_db
from .dependencies import SESSION_COOKIE, get_current_user, hash_session_token, require_session_id
from .models import Sessione
from .schemas import ErrorOutput, UtenteOutput

router = APIRouter(prefix="/api/auth", tags=["auth"])

FIXED_GOOGLE_AUTH_URL = (
    "https://accounts.google.com/o/oauth2/v2/auth"
    "?client_id=PLACEHOLDER&response_type=code&scope=openid%20email%20profile"
    "&redirect_uri=http%3A%2F%2Flocalhost%3A8000%2Fapi%2Fauth%2Fgoogle%2Fcallback"
    "&state=FIXED_STATE"
)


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
    Reindirizza il browser alla pagina di autenticazione di Google
    (risposta 302).

    Args:
        client: Tipo di client che avvia il login, `web` o `desktop`.
            Il default è `web`.
        redirect_to: Percorso interno dell'applicazione a cui tornare dopo il
            login. Deve iniziare con `/` (non sono ammesse URL esterne né
            `//`, per evitare open redirect) e avere al massimo 200 caratteri.
            Il default è `/`.

    Returns:
        Una `RedirectResponse` con status 302 verso `FIXED_GOOGLE_AUTH_URL`.
    """
    return RedirectResponse(FIXED_GOOGLE_AUTH_URL, status_code=302)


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
    if origin is not None and origin not in settings.cors_origins:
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
