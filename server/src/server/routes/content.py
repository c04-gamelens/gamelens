from typing import Annotated, Any

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from server.database import get_db
from server.models import Post, Utente, Videogioco
from server.schemas import (
    ErrorOutput,
    PaginaGiochi,
    PaginaPost,
    StatistichePiattaformaOutput,
)

router = APIRouter(prefix="/api", tags=["content"])

ERROR_RESPONSES: dict[int | str, dict[str, Any]] = {
    status.HTTP_401_UNAUTHORIZED: {"model": ErrorOutput, "description": "Non autenticato"},
    status.HTTP_403_FORBIDDEN: {"model": ErrorOutput, "description": "Non autorizzato"},
    status.HTTP_404_NOT_FOUND: {"model": ErrorOutput, "description": "Risorsa non trovata"},
}

DbSession = Annotated[Session, Depends(get_db)]


@router.get(
    "/posts",
    response_model=PaginaPost,
    responses=ERROR_RESPONSES,
    summary="Elenco post paginato (GL-RF-NP-01)",
)
def get_posts(
    db: DbSession,
    page: Annotated[int, Query(ge=1, description="Numero di pagina (1-based)")] = 1,
    size: Annotated[int, Query(ge=1, le=100, description="Elementi per pagina")] = 20,
) -> PaginaPost:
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
    responses=ERROR_RESPONSES,
    summary="Elenco videogiochi paginato (GL-RF-NP-11)",
)
def get_games(
    db: DbSession,
    page: Annotated[int, Query(ge=1, description="Numero di pagina (1-based)")] = 1,
    size: Annotated[int, Query(ge=1, le=100, description="Elementi per pagina")] = 20,
) -> PaginaGiochi:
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
    responses=ERROR_RESPONSES,
    summary="Statistiche aggregate della piattaforma (GL-RF-NP-09)",
)
def get_stats(db: DbSession) -> StatistichePiattaformaOutput:
    totale_post = db.scalar(select(func.count()).select_from(Post)) or 0
    totale_utenti = db.scalar(select(func.count()).select_from(Utente)) or 0
    totale_giochi = db.scalar(select(func.count()).select_from(Videogioco)) or 0

    return StatistichePiattaformaOutput(
        totale_post=totale_post,
        totale_utenti=totale_utenti,
        totale_giochi=totale_giochi,
    )
