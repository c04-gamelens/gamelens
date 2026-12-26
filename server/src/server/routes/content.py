from typing import Annotated

from fastapi import APIRouter, Depends, Query
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from server.database import get_db
from server.models import Post, Utente, Videogioco
from server.schemas import (
    PaginaGiochi,
    PaginaPost,
    StatistichePiattaformaOutput,
)

router = APIRouter(prefix="/api", tags=["content"])

DbSession = Annotated[Session, Depends(get_db)]


@router.get(
    "/posts",
    response_model=PaginaPost,
    summary="Elenco post paginato (GL-RF-NP-01)",
)
def get_posts(
    db: DbSession,
    page: Annotated[int, Query(ge=1, description="Numero di pagina (1-based)")] = 1,
    size: Annotated[int, Query(ge=1, le=100, description="Elementi per pagina")] = 20,
) -> PaginaPost:
    """Restituisce un elenco paginato dei post, dal più recente.

    Conta tutti i post presenti, poi carica solo quelli della pagina
    richiesta. L'ordine è per data di pubblicazione decrescente e, a parità
    di data, per `id` decrescente: così l'ordinamento è stabile e un post non
    può comparire in due pagine diverse né saltare tra una pagina e l'altra.

    Args:
        db: Sessione del database.
        page: Numero della pagina richiesta, a partire da 1. Default 1.
        size: Numero di post per pagina, da 1 a 100. Default 20.

    Returns:
        Una `PaginaPost` con i post della pagina (`items`), il totale dei
        post (`total`) e i valori di `page` e `size` ricevuti. Se la pagina
        richiesta è oltre l'ultima, `items` è una lista vuota.
    """
    total = db.scalar(select(func.count()).select_from(Post)) or 0
    offset = (page - 1) * size

    stmt = (
        select(Post)
        .order_by(Post.data_pubblicazione.desc(), Post.id.desc())
        .offset(offset)
        .limit(size)
    )
    items = list(db.scalars(stmt).all())

    return PaginaPost(items=items, total=total, page=page, size=size)


@router.get(
    "/games",
    response_model=PaginaGiochi,
    summary="restituisce l'elenco paginato dei videogiochi",
)
def get_games(
    db: DbSession,
    page: Annotated[int, Query(ge=1, description="Numero di pagina (1-based)")] = 1,
    size: Annotated[int, Query(ge=1, le=100, description="Elementi per pagina")] = 20,
) -> PaginaGiochi:
    """Restituisce un elenco paginato dei videogiochi, in ordine alfabetico.

    Conta tutti i giochi presenti, poi carica solo quelli della pagina
    richiesta. L'ordine è per nome crescente e, a parità di nome, per
    `igdb_id` crescente: così l'ordinamento è stabile e un gioco non può
    comparire in due pagine diverse né saltare tra una pagina e l'altra.

    Args:
        db: Sessione del database.
        page: Numero della pagina richiesta, a partire da 1. Default 1.
        size: Numero di giochi per pagina, da 1 a 100. Default 20.

    Returns:
        Una `PaginaGiochi` con i giochi della pagina (`items`), il totale
        dei giochi (`total`) e i valori di `page` e `size` ricevuti. Se la
        pagina richiesta è oltre l'ultima, `items` è una lista vuota.
    """
    total = db.scalar(select(func.count()).select_from(Videogioco)) or 0
    offset = (page - 1) * size

    stmt = (
        select(Videogioco)
        .order_by(Videogioco.nome.asc(), Videogioco.igdb_id.asc())
        .offset(offset)
        .limit(size)
    )
    items = list(db.scalars(stmt).all())

    return PaginaGiochi(items=items, total=total, page=page, size=size)


@router.get(
    "/stats",
    response_model=StatistichePiattaformaOutput,
    summary="restituisce le statistiche aggregate della piattaforma",
)
def get_stats(db: DbSession) -> StatistichePiattaformaOutput:
    """Calcola le statistiche generali della piattaforma.

    Conta quante righe ci sono nelle tabelle `post`, `utente` e
    `videogioco`, con tre query `COUNT` separate.

    Args:
        db: Sessione del database.

    Returns:
        Uno `StatistichePiattaformaOutput` con il numero totale di post,
        di utenti e di giochi. Se una tabella è vuota il valore è 0.
    """
    totale_post = db.scalar(select(func.count()).select_from(Post)) or 0
    totale_utenti = db.scalar(select(func.count()).select_from(Utente)) or 0
    totale_giochi = db.scalar(select(func.count()).select_from(Videogioco)) or 0

    return StatistichePiattaformaOutput(
        totale_post=totale_post,
        totale_utenti=totale_utenti,
        totale_giochi=totale_giochi,
    )
