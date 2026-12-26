from collections.abc import Generator

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

from .config import settings

engine = create_engine(settings.database_url, echo=False, pool_pre_ping=True)
SessionLocal: sessionmaker[Session] = sessionmaker(bind=engine, autoflush=False)


class Base(DeclarativeBase):
    """Classe base di tutti i modelli ORM.

    Ogni modello (`Account`, `Utente`, `Post`, ...) la estende. SQLAlchemy
    raccoglie in `Base.metadata` le definizioni di tutte le tabelle, che
    servono a creare lo schema (`Base.metadata.create_all(...)`) e a
    strumenti come Alembic.

    Non definisce colonne né configurazioni proprie.
    """

    pass


def get_db() -> Generator[Session]:
    """Fornisce una sessione di database per una singola richiesta.

    Pensata per essere usata come dipendenza di FastAPI con `Depends(get_db)`.
    Apre una sessione, la passa all'endpoint e, a risposta conclusa (anche se
    l'endpoint solleva un'eccezione), la chiude e restituisce la connessione
    al pool.

    La funzione non fa `commit` né `rollback`: le modifiche vanno confermate
    esplicitamente nell'endpoint con `db.commit()`. Una transazione non
    confermata viene annullata alla chiusura della sessione.

    Yields:
        Una `Session` SQLAlchemy, creata da `SessionLocal`.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
