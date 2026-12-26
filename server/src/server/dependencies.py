import hashlib
from typing import Annotated

from fastapi import Cookie, Depends, HTTPException
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from .database import get_db
from .models import Account, Sessione, Utente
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
    stmt = (
        select(
            Account.id,
            Account.email,
            Account.tipo,
            Utente.nickname,
            Utente.biografia,
            Utente.avatar,
            Utente.stato_account,
        )
        .select_from(Sessione)
        .outerjoin(Account, Account.id == Sessione.account_id)
        .outerjoin(Utente, Utente.account_id == Account.id)
        .where(
            Sessione.token_hash == token_hash,
            Sessione.revoked_at.is_(None),
            Sessione.expires_at > func.now(),
        )
    )

    row = db.execute(stmt).mappings().first()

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
