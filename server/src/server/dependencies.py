import hashlib
from functools import cache
from typing import Annotated

from fastapi import Cookie, Depends, HTTPException, status
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from .auth_provider import (
    GoogleAuthAdapter,
    GoogleOAuthClient,
    IntegrazioneServiziEsterniService,
    IProviderAutenticazione,
)
from .cloudinary.cloudinary_adapter import CloudinaryAdapter
from .cloudinary.cloudinary_service import ServizioImmagini
from .config import settings
from .database import get_db
from .models import Account, Sessione, StatoAccount, TipoAccount, Utente
from .schemas import UtenteOutput

SESSION_COOKIE = settings.session_cookie_name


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
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Non autenticato")
    return session_id


def _get_active_session_account(
    session_id: str,
    db: Session,
) -> tuple[Account, Utente | None]:
    """Recupera account e profilo utente (se presente) per una sessione valida.

    Controlla che la sessione esista tramite `token_hash`, non sia revocata
    (`revoked_at IS NULL`) e non sia scaduta (`expires_at > func.now()`).
    """
    token_hash = hash_session_token(session_id)
    stmt = (
        select(Account, Utente)
        .join(Sessione, Sessione.account_id == Account.id)
        .outerjoin(Utente, Utente.account_id == Account.id)
        .where(
            Sessione.token_hash == token_hash,
            Sessione.revoked_at.is_(None),
            Sessione.expires_at > func.now(),
        )
    )

    row = db.execute(stmt).first()
    if row is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Sessione non valida o scaduta",
        )

    account, utente = row
    return account, utente


def _ensure_account_not_suspended(account: Account, utente: Utente | None) -> None:
    """Blocca l'accesso se un profilo `UTENTE` risulta in stato `SOSPESO`.

    Il controllo si applica solo agli account di tipo `UTENTE` con profilo
    presente, lasciando invariati gli altri stati (es. `ATTIVO`, `SHADOW_BAN`).
    """
    if (
        account.tipo == TipoAccount.UTENTE
        and utente is not None
        and utente.stato_account == StatoAccount.SOSPESO
    ):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Account sospeso o bannato",
        )


def get_current_account(
    session_id: Annotated[str, Depends(require_session_id)],
    db: Annotated[Session, Depends(get_db)],
) -> Account:
    """Restituisce l'`Account` autenticato della sessione corrente.

    Pensata come dipendenza di FastAPI per i controlli di ruolo o le
    operazioni trasversali tra `UTENTE` e `AMMINISTRATORE`.

    Esiti:
    - sessione mancante, scaduta o revocata -> 401
    - account sospeso (`UTENTE` + `SOSPESO`) -> 403
    - altrimenti -> `Account` restituito

    Args:
        session_id: Token di sessione letto dal cookie, fornito da
            `require_session_id`.
        db: Sessione del database, fornita da `get_db`.

    Returns:
        L'istanza `Account` collegata alla sessione attiva.

    Raises:
        HTTPException: 401 se la sessione non è valida; 403 se l'account
            utente è sospeso.
    """
    account, utente = _get_active_session_account(session_id, db)
    _ensure_account_not_suspended(account, utente)
    return account


def require_admin(
    account: Annotated[Account, Depends(get_current_account)],
) -> Account:
    """Verifica che la sessione corrente appartenga a un amministratore.

    Da usare con `Depends(require_admin)` sugli endpoint riservati alla
    moderazione o alla gestione di sistema.

    Args:
        account: Account già autenticato, fornito da `get_current_account`.

    Returns:
        L'istanza `Account` con `tipo == TipoAccount.AMMINISTRATORE`.

    Raises:
        HTTPException: 403 se l'account non è un amministratore.
    """
    if account.tipo != TipoAccount.AMMINISTRATORE:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Accesso riservato agli amministratori",
        )
    return account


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
        HTTPException: 401 se la sessione non è valida; 403 se l'utente è
            sospeso.
    """
    account, utente = _get_active_session_account(session_id, db)
    _ensure_account_not_suspended(account, utente)

    # fallback per account senza riga in utente (es. amministratore)
    nickname = utente.nickname if utente is not None else account.email.split("@")[0]
    biografia = utente.biografia if utente is not None else None
    avatar = utente.avatar if utente is not None else None
    stato_account = utente.stato_account if utente is not None else StatoAccount.ATTIVO

    return UtenteOutput(
        account_id=account.id,
        email=account.email,
        nickname=nickname,
        biografia=biografia,
        avatar=avatar,
        stato_account=stato_account,
    )


# ---------------------------------------------------------------------------
# Pattern Adapter (DPD §2.1) - Integrazione provider OAuth esterno
# ---------------------------------------------------------------------------


def get_provider_autenticazione() -> IProviderAutenticazione:
    """Istanzia l'adapter Google OAuth (Target `IProviderAutenticazione`).

    Incapsula la costruzione dell'Adaptee (`GoogleOAuthClient`) a partire da
    `settings`, così le route e i servizi non dipendono da `httpx` o
    `google-auth`.
    """
    client = GoogleOAuthClient(
        auth_endpoint=settings.google_auth_endpoint,
        token_endpoint=settings.google_token_endpoint,
        client_id=settings.google_client_id,
        client_secret=settings.google_client_secret,
        redirect_uri=settings.google_redirect_uri,
    )
    return GoogleAuthAdapter(client=client)


def get_integrazione_servizi_esterni(
    provider: Annotated[
        IProviderAutenticazione,
        Depends(get_provider_autenticazione),
    ],
) -> IntegrazioneServiziEsterniService:
    """Fornisce il Client dei servizi esterni tramite interfaccia Target.

    Nei test è possibile sostituire questa dipendenza (o
    `get_provider_autenticazione`) con `app.dependency_overrides[...]`.
    """
    return IntegrazioneServiziEsterniService(provider=provider)


# ---------------------------------------------------------------------
# FACTORY (per Depends)
# ---------------------------------------------------------------------
@cache
def get_servizio_immagini() -> ServizioImmagini:
    """Restituisce l'istanza condivisa del servizio, con l'adapter Cloudinary.

    Creata una volta sola con le credenziali di `settings`. Si usa come
    dipendenza FastAPI: `Depends(get_servizio_immagini)`. Nei test si
    sostituisce con `app.dependency_overrides`, restituendo un
    `ServizioImmagini(ArchivioInMemoria())`.
    """
    return ServizioImmagini(
        CloudinaryAdapter(
            cloud_name=settings.cloudinary_cloud_name,
            api_key=settings.cloudinary_api_key,
            api_secret=settings.cloudinary_api_secret,
        )
    )
