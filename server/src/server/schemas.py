from datetime import datetime, timedelta
from math import ceil

from pydantic import (
    AliasChoices,
    BaseModel,
    ConfigDict,
    Field,
    computed_field,
    field_validator,
)

from .models import FormatoImmagine, StatoAccount, StatoTicket, TipoAccount, TipoProvvedimento


class OrmModel(BaseModel):
    model_config = ConfigDict(
        from_attributes=True,
        validate_by_name=True,
        validate_by_alias=True,  # valida per alias, nome alternativo al campo
    )


# Account
class AccountInput(OrmModel):
    tipo: TipoAccount
    email: str = Field(min_length=3, max_length=255)

    @field_validator("email")
    @classmethod
    def check_email_format(cls, v: str) -> str:
        value = v.strip()
        if "@" not in value or value.startswith("@") or value.endswith("@"):
            raise ValueError("Email non valida")
        return value


class AccountOutput(AccountInput):
    account_id: int = Field(validation_alias=AliasChoices("account_id", "id"))


# Utente
class UtenteInput(OrmModel):
    account_id: int
    nickname: str = Field(min_length=1, max_length=30)
    biografia: str | None = None
    avatar: str | None = None
    stato_account: StatoAccount = Field(default=StatoAccount.ATTIVO)


class UtenteOutput(UtenteInput):
    email: str


# Amministratore
class AmministratoreOutput(OrmModel):
    email: str
    account_id: int = Field(validation_alias=AliasChoices("account_id", "id"))


# Videogioco
class VideogiocoInput(OrmModel):
    igdb_id: int
    nome: str = Field(max_length=200)
    executables: list[str] = Field(default_factory=list)
    cover: str | None = Field(default=None)


class VideogiocoOutput(VideogiocoInput):
    pass  # per non usare la stessa classe per I e O


# Cattura
class CatturaInput(OrmModel):
    formato: FormatoImmagine
    dimensione: int = Field(gt=0, lt=20_000_000)  # ~20MB
    cloudinary_public_id: str  # percorso file cloudinary
    cloudinary_url: str  # url da invia, preso dalla risposta cloudinary


class CatturaOutput(CatturaInput):
    id: int


# Preferito
class PreferitoInput(OrmModel):
    utente_id: int
    post_id: int


class PreferitoOutput(PreferitoInput):
    data_salvataggio: datetime


# Badge
class BadgeInput(OrmModel):
    utente_id: int
    post_id: int
    nome: str = Field(max_length=100)
    descrizione: str | None = Field(default=None)
    icona: str | None = Field(default=None)


class BadgeOutput(BadgeInput):
    id: int


# Post
class PostInput(OrmModel):
    utente_id: int
    videogioco_id: int
    cattura_id: int
    descrizione: str | None = Field(default=None)


class PostOutput(PostInput):
    post_id: int = Field(validation_alias=AliasChoices("post_id", "id"))
    data_pubblicazione: datetime


# Ticket
class TicketInput(OrmModel):
    utente_id: int
    post_id: int
    admin_id: int | None = Field(default=None)
    stato: StatoTicket = Field(default=StatoTicket.APERTO)


class TicketOutput(TicketInput):
    id: int
    data_creazione: datetime


# Segnalazione
class SegnalazioneInput(OrmModel):
    utente_id: int
    post_id: int
    ticket_id: int | None = Field(default=None)
    motivazione: str


class SegnalazioneOutput(SegnalazioneInput):
    id: int
    data_segnalazione: datetime


# Provvedimento disciplinare
class ProvvedimentoInput(OrmModel):
    ticket_id: int
    admin_id: int
    utente_id: int
    tipo: TipoProvvedimento
    durata: timedelta | None = None
    motivazione: str


class ProvvedimentoOutput(ProvvedimentoInput):
    id: int
    data_provvedimento: datetime


# Statistiche
class StatistichePiattaformaOutput(OrmModel):
    totale_post: int = 0
    totale_utenti: int = 0
    totale_giochi: int = 0


# Errore
class ErrorOutput(OrmModel):
    dettagli: str
    codice: str = Field(examples=["post_non_trovato_esempio"])
    messaggio: str = Field(examples=["Il post richiesto non esiste./esempio"])


# Pagina dei risultati
class Pagina[T](OrmModel):
    items: list[T]  # elementi pagina corrente
    # numero totale di elementi che soddisfano la ricerca su tutte le pagine
    total: int = Field(ge=0)
    page: int = Field(ge=1)  # numero pagina corrente
    size: int = Field(ge=1)  # dimensione richiesta della pagina, quanti elementi al massimo ci sono

    @computed_field
    @property
    # calcola il numero di pagine, per mandare al client il numero di pagine che deve renderizzare
    def pages(self) -> int:
        return ceil(self.total / self.size)


PaginaPost = Pagina[PostOutput]
PaginaGiochi = Pagina[VideogiocoOutput]
PaginaUtenti = Pagina[UtenteOutput]
