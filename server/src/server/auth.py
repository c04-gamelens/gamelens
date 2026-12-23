from typing import Annotated, Literal

from fastapi import APIRouter, Depends, Header, HTTPException, Query, Response
from fastapi.responses import RedirectResponse
from sqlalchemy import text
from sqlalchemy.orm import Session

from .config import settings
from .database import get_db
from .dependencies import SESSION_COOKIE, get_current_user, hash_session_token, require_session_id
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
        "GL-RF-GAP-01 (registrazione) e GL-RF-GAP-02 (autenticazione): con Google "
        "i due flussi coincidono, al primo accesso l'account viene creato. "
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
        Query(description="Chi avvia il login. 'desktop' = client Tauri (GL-RF-GAP-05)."),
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
    return user


@router.post(
    "/logout",
    summary="Disconnette l'utente",
    description="GL-RF-GAP-06: invalida la sessione e cancella il cookie.",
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
    if origin is not None and origin not in settings.cors_origins:
        raise HTTPException(status_code=403, detail="Origine non consentita")

    token_hash = hash_session_token(session_id)
    db.execute(
        text(
            """
            UPDATE sessione
            SET revoked_at = now()
            WHERE token_hash = :token_hash
              AND revoked_at IS NULL
            """
        ),
        {"token_hash": token_hash},
    )
    db.commit()

    response = Response(status_code=204)
    response.delete_cookie(SESSION_COOKIE, path="/")
    return response
