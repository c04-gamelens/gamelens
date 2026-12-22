import hashlib
from typing import Annotated

from fastapi import Cookie, Depends, HTTPException
from sqlalchemy import text
from sqlalchemy.orm import Session

from .database import get_db
from .schemas import UtenteOutput

SESSION_COOKIE = "gamelens_session"


def hash_session_token(raw_token: str) -> str:
    return hashlib.sha256(raw_token.encode("utf-8")).hexdigest()


def require_session_id(
    session_id: Annotated[str | None, Cookie(alias=SESSION_COOKIE)] = None,
) -> str:
    """401 se il cookie di sessione manca."""
    if session_id is None:
        raise HTTPException(status_code=401, detail="Non autenticato")
    return session_id


def get_current_user(
    session_id: Annotated[str, Depends(require_session_id)],
    db: Annotated[Session, Depends(get_db)],
) -> UtenteOutput:
    """Restituisce l'utente della sessione leggendo dal database.
    - sessione mancante / scaduta / revocata -> 401
    - account eliminato o ban permanente     -> 404
    - utente.stato_account == 'SOSPESO'      -> 403
    - 'ATTIVO' e 'SHADOW_BAN'                -> 200
    """
    token_hash = hash_session_token(session_id)

    row = (
        db.execute(
            text(
                """
            SELECT
                a.id,
                a.email,
                a.tipo,
                u.nickname,
                u.biografia,
                u.avatar,
                u.stato_account
            FROM sessione s
            LEFT JOIN account a ON a.id = s.account_id
            LEFT JOIN utente u ON u.account_id = a.id
            WHERE s.token_hash = :token_hash
              AND s.revoked_at IS NULL
              AND s.expires_at > now()
            """
            ),
            {"token_hash": token_hash},
        )
        .mappings()
        .first()
    )

    if row is None:
        raise HTTPException(status_code=401, detail="Sessione non valida o scaduta")

    if row["id"] is None:
        raise HTTPException(status_code=404, detail="Account non trovato")

    if row["tipo"] == "UTENTE" and row["stato_account"] == "SOSPESO":
        raise HTTPException(status_code=403, detail="Account sospeso o bannato")

    nickname = row["nickname"] if row["nickname"] is not None else row["email"].split("@")[0]
    stato_account = row["stato_account"] if row["stato_account"] is not None else "ATTIVO"

    return UtenteOutput(
        account_id=row["id"],
        email=row["email"],
        nickname=nickname,
        biografia=row["biografia"],
        avatar=row["avatar"],
        stato_account=stato_account,
    )
