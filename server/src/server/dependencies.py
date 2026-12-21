from typing import Annotated
from uuid import UUID

from fastapi import Cookie, Depends, HTTPException

from .schemas import UserOut

SESSION_COOKIE = "gamelens_session"

# Dati fissi dello scheletro: verranno sostituiti dalla lettura da database.
FIXED_USER = UserOut(
    id=UUID("3f2b8c1e-5d4a-4e7b-9c10-0a1b2c3d4e5f"),
    email="demo@gamelens.example",
    nickname="gamelens_demo",
    bio="Profilo di prova dello scheletro di autenticazione.",
    avatar_url=None,
    role="user",
)


def require_session_id(
    session_id: Annotated[str | None, Cookie(alias=SESSION_COOKIE)] = None,
) -> str:
    """401 se il cookie di sessione manca."""
    if session_id is None:
        raise HTTPException(status_code=401, detail="Non autenticato")
    return session_id


def get_current_user(
    session_id: Annotated[str, Depends(require_session_id)],
) -> UserOut:
    """Restituisce l'utente della sessione.

    Scheletro: il valore del cookie simula i casi di errore, così il frontend
    può testarli senza database.
      - "banned"  -> 403 (GL-RF-SMC-05: il ban blocca l'accesso)
      - "deleted" -> 404 (GL-RF-GAP-08: account eliminato, sessione orfana)
      - altro     -> utente fisso
    """
    if session_id == "banned":
        raise HTTPException(status_code=403, detail="Account sospeso o bannato")
    if session_id == "deleted":
        raise HTTPException(status_code=404, detail="Account non trovato")
    return FIXED_USER
