from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from typing import Any

import httpx
from fastapi import FastAPI, HTTPException, Query, Request
from fastapi.middleware.cors import CORSMiddleware

from server.auth import router as auth_router
from server.config import settings
from server.igdb import IgdbClient


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    app.state.igdb = IgdbClient()
    yield
    await app.state.igdb.close()


app = FastAPI(title="Games API", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["*"],
)

app.include_router(auth_router)


@app.get("/api/games/random")
async def random_games(request: Request, limit: int = Query(10, ge=1, le=100)) -> Any:
    try:
        return await request.app.state.igdb.random_games(limit)
    except httpx.HTTPStatusError as exc:
        raise HTTPException(
            status_code=502,
            detail=f"Errore IGDB: {exc.response.status_code}",
        ) from exc
    except httpx.RequestError as exc:
        raise HTTPException(
            status_code=504,
            detail="IGDB non raggiungibile",
        ) from exc
