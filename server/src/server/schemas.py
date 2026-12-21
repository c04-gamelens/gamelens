from typing import Literal
from uuid import UUID

from pydantic import BaseModel


class UserOut(BaseModel):
    """Utente autenticato (campi dal RAD: GL-RF-GAP-04 profilo pubblico)."""

    id: UUID
    email: str
    nickname: str
    bio: str | None = None
    avatar_url: str | None = None
    role: Literal["user", "admin"]


class ErrorOut(BaseModel):
    """Corpo degli errori applicativi (401, 403, 404)."""

    detail: str
