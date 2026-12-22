from datetime import datetime

from pydantic import AliasChoices, BaseModel, ConfigDict, Field


class ORMModel(BaseModel):
    model_config = ConfigDict(from_attributes=True)


# Account
class AccountInput(BaseModel):
    tipo: str
    email: str


class AccountOutput(ORMModel, AccountInput):
    account_id: int = Field(validation_alias=AliasChoices("account_id", "id"))


# Utente
class UtenteInput(BaseModel):
    account_id: int
    nickname: str = Field(min_length=1, max_length=30)
    biografia: str | None = None
    avatar: str | None = None
    stato_account: str = "ATTIVO"


class UtenteOutput(ORMModel, UtenteInput):
    email: str | None = None


# Amministratore
class AmministratoreOutput(ORMModel):
    account_id: int = Field(validation_alias=AliasChoices("account_id", "id"))
    email: str | None = None


# Videogioco
class VideogiocoIO(ORMModel):
    id: int
    nome: str
    cover: str | None = None
    genere: str
    sviluppatore: str


# Cattura
class CatturaInput(BaseModel):
    formato: str
    dimensione: int = Field(gt=0, lt=20_000_000)
    cloudinary_public_id: str
    cloudinary_url: str


class CatturaOutput(ORMModel, CatturaInput):
    id: int | str


# Post
class PostInput(BaseModel):
    descrizione: str | None = None
    utente_id: int
    videogioco_id: int
    cattura_id: int


class PostOutput(ORMModel, PostInput):
    post_id: int = Field(validation_alias=AliasChoices("post_id", "id"))
    data_pubblicazione: datetime


# Preferito
class PreferitoInput(BaseModel):
    utente_id: int
    post_id: int


class PreferitoOutput(ORMModel, PreferitoInput):
    data_salvataggio: datetime


# Badge
class BadgeInput(BaseModel):
    utente_id: int
    post_id: int
    nome: str
    descrizione: str | None = None
    icona: str


class BadgeOutput(ORMModel, BadgeInput):
    id: int


# Ticket
class TicketInput(BaseModel):
    utente_id: int
    post_id: int
    admin_id: int | None = None
    stato: str = "Aperto"


class TicketOutput(ORMModel, TicketInput):
    id: int
    data_creazione: datetime


# Segnalazione
class SegnalazioneInput(BaseModel):
    utente_id: int
    post_id: int
    ticket_id: int | None = None
    motivazione: str


class SegnalazioneOutput(ORMModel, SegnalazioneInput):
    id: int
    data_segnalazione: datetime


# Provvedimento disciplinare
class ProvvedimentoInput(BaseModel):
    ticket_id: int
    admin_id: int
    utente_id: int
    tipo: str
    durata: int
    motivazione: str


class ProvvedimentoOutput(ORMModel, ProvvedimentoInput):
    id: int
    data_provvedimento: datetime


class ErrorOut(BaseModel):
    """Corpo degli errori applicativi (401, 403, 404)."""

    detail: str
