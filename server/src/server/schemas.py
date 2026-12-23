from datetime import datetime
from math import ceil

from pydantic import AliasChoices, BaseModel, ConfigDict, EmailStr, Field, computed_field


class OrmModel(BaseModel):
    model_config = ConfigDict(
        from_attributes=True,
        validate_by_name=True,
        validate_by_alias=True,
    )


# Account
class AccountInput(OrmModel):
    tipo: str
    email: EmailStr


class AccountOutput(AccountInput):
    account_id: int = Field(validation_alias=AliasChoices("account_id", "id"))


# Utente
class UtenteInput(OrmModel):
    account_id: int
    nickname: str = Field(min_length=1, max_length=30)
    biografia: str | None = None
    avatar: str | None = None
    stato_account: str = "ATTIVO"


class UtenteOutput(UtenteInput):
    email: EmailStr


# Amministratore
class AmministratoreOutput(OrmModel):
    email: EmailStr
    account_id: int = Field(validation_alias=AliasChoices("account_id", "id"))


# Videogioco
class VideogiocoIO(OrmModel):
    gioco_id: int
    nome: str
    link_cover: str | None = Field(default=None)
    genere: str
    sviluppatore: str
    anno_uscita: datetime | None = Field(default=None)


# Cattura
class CatturaInput(OrmModel):
    formato: str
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
    nome: str
    descrizione: str | None = Field(default=None)
    icona: str | None = Field(default=None)


class BadgeOutput(BadgeInput):
    id: int


# Post
class PostInput(OrmModel):
    descrizione: str | None = Field(default=None)
    utente_id: int
    videogioco_id: int
    cattura_id: int
    titolo: str
    badge: list[BadgeInput]


class PostOutput(PostInput):
    post_id: int = Field(validation_alias=AliasChoices("post_id", "id"))
    data_pubblicazione: datetime


# Ticket
class TicketInput(OrmModel):
    utente_id: int
    post_id: int
    admin_id: int | None = Field(default=None)
    stato: str = Field(default="Aperto")


class TicketOutput(TicketInput):
    id: int
    data_creazione: datetime


# Segnalazione
class SegnalazioneInput(OrmModel):
    utente_id: int
    post_id: int
    ticket: int | None = Field(default=None)
    motivazione: str


class SegnalazioneOutput(SegnalazioneInput):
    id: int
    data_segnalazione: datetime


# Provvedimento_disciplinare
class ProvvedimentoInput(OrmModel):
    ticket_id: int
    admin_id: int
    utente_id: int
    tipo: str  # TODO da cambiare quando si sa sql alchemy cosa manda
    durata: int  # TODO da cambiare quando si sa sql alchemy cosa prende
    motivazione: str  # TODO da cambiare quando si sa sql alchemy cosa manda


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


# Pagina di risultati
class Pagina[T](OrmModel):
    items: list[T]
    total: int = Field(ge=0)
    page: int = Field(ge=1)
    size: int = Field(ge=1)

    @computed_field
    @property
    def pages(self) -> int:
        return ceil(self.total / self.size)


PaginaPost = Pagina[PostOutput]
PaginaGiochi = Pagina[VideogiocoIO]
PaginaUtenti = Pagina[UtenteOutput]
