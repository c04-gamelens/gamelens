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
    """Calcola l'hash SHA-256 di un token di sessione.

    Nel database si salva l'hash e non il token in chiaro, così chi legge il
    database non può usare i token per entrare nelle sessioni attive. Lo
    stesso token produce sempre lo stesso hash, quindi per cercare una
    sessione si calcola l'hash del token ricevuto e lo si confronta con
    quello salvato.

    Args:
        raw_token: Token di sessione in chiaro, come lo riceve il client.

    Returns:
        L'hash in esadecimale, di 64 caratteri (la lunghezza di
        `sessione.token_hash`).
    """
    return hashlib.sha256(raw_token.encode("utf-8")).hexdigest()


def require_session_id(
    session_id: Annotated[str | None, Cookie(alias=SESSION_COOKIE)] = None,
) -> str:
    """Estrae il token di sessione dal cookie, pretendendo che ci sia.

    Pensata come dipendenza di FastAPI con `Depends(require_session_id)`
    per gli endpoint che richiedono un utente loggato. Controlla solo la
    presenza del cookie: non verifica che il token sia valido, scaduto o
    revocato. Questa verifica avviene dopo, per esempio in `get_current_user`.

    Args:
        session_id: Valore del cookie di sessione, letto con il nome
            `SESSION_COOKIE`. Vale `None` se il cookie non è presente.

    Returns:
        Il token di sessione in chiaro, così com'è nel cookie.

    Raises:
        HTTPException: 401 se il cookie di sessione manca.
    """
    if session_id is None:
        raise HTTPException(status_code=401, detail="Non autenticato")
    return session_id


def get_current_user(
    session_id: Annotated[str, Depends(require_session_id)],
    db: Annotated[Session, Depends(get_db)],
) -> UtenteOutput:
    """Restituisce l'utente della sessione corrente, leggendo dal database.

    Pensata come dipendenza di FastAPI con `Depends(get_current_user)`.
    Calcola l'hash del token ricevuto, cerca una sessione valida (non
    revocata e non scaduta) e carica con una sola query i dati di
    `account` e, se esiste, di `utente`.

    Esiti:
        - sessione mancante, scaduta o revocata -> 401
        - account non trovato                   -> 404
        - `stato_account == 'SOSPESO'`          -> 403
        - `ATTIVO` e `SHADOW_BAN`               -> utente restituito

    Se l'account non ha una riga in `utente` (per esempio un amministratore),
    il nickname diventa la parte dell'email prima della `@` e lo stato
    `ATTIVO`.

    Args:
        session_id: Token di sessione letto dal cookie, fornito da
            `require_session_id`. Nel database viene confrontato in forma
            di hash.
        db: Sessione del database, fornita da `get_db`.

    Returns:
        Un `UtenteOutput` con id, email, nickname, biografia, avatar e
        stato dell'account.

    Raises:
        HTTPException: 401 se la sessione non è valida; 404 se l'account
            non esiste; 403 se l'utente è sospeso.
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
