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
    tipo: TipoAccount = Field(
        description="indica se l'account è un account di tipo UTENTE o di tipo AMMINISTRATORE",
        example="UTENTE",
    )
    email: str = Field(
        min_length=3,
        max_length=255,
        description="email dell'account",
        example="example@example.example",
    )

    @field_validator("email")
    @classmethod
    def check_email_format(cls, v: str) -> str:
        value = v.strip()
        if "@" not in value or value.startswith("@") or value.endswith("@"):
            raise ValueError("Email non valida")
        return value


class AccountOutput(AccountInput):
    account_id: int = Field(
        validation_alias=AliasChoices("account_id", "id"),
        description="id dell'account creato ad inserimento dal database",
        example="1234",
    )


# Utente
class UtenteInput(OrmModel):
    account_id: int = Field(description="id dell'account dell`utente", example="1234")
    nickname: str = Field(
        min_length=1,
        max_length=30,
        description="nickname visibile globalmente nella piattaforma",
        example="Esempio",
    )
    biografia: str | None = Field(
        default=None,
        description="biografia dell'utente visibile globalmente nella piattaforma",
        example="Questo è un esempio",
    )
    avatar: str | None = Field(
        default=None,
        description="link di cloudinary all'immagine profilo del account",
        example="cloudinary.com/esempio",
    )
    stato_account: StatoAccount = Field(
        default=StatoAccount.ATTIVO,
        description="indica se l'account è ancora ATTIVO, SOSPESO o sotto SHADOW_BAN",
        example="ATTIVO",
    )


class UtenteOutput(UtenteInput):
    email: str = Field(
        min_length=3,
        max_length=255,
        description="email dell'account",
        example="example@example.example",
    )


# Amministratore
class AmministratoreOutput(OrmModel):
    email: str = Field(
        min_length=3,
        max_length=255,
        description="email dell'account",
        example="example@example.example",
    )
    account_id: int = Field(
        validation_alias=AliasChoices("account_id", "id"),
        description="id dell'account dell'amministratore",
        example="1234",
    )


# Videogioco
class VideogiocoInput(OrmModel):
    igdb_id: int = Field(description="id del igdb del gioco", example="esempio")
    nome: str = Field(max_length=200, description="nome del videogioco", example="esempio the game")
    executables: list[str] | None = Field(
        default_factory=list,
        description="nome/i dell'eseguibile/i del videogioco",
        example="[esempio the game, esempio]",
    )
    cover: str | None = Field(
        default=None, description="id di riferimento per la cover", example="5678"
    )


class VideogiocoOutput(VideogiocoInput):
    pass  # per non usare la stessa classe per I e O


# Cattura
class CatturaInput(OrmModel):
    formato: FormatoImmagine = Field(
        description="formato immagine del post caricato", example="JGP"
    )
    dimensione: int = Field(
        gt=0,
        lt=20_000_000,  # ~20MB
        description="dimensione in bytes della cattura del post caricato",
        example="20000",
    )
    cloudinary_public_id: str = Field(
        description="id pubblico che fornisce cloudinary una volta caricata la cattura",
        example="cloudinary.com/esempio",
    )
    cloudinary_url: str = Field(
        description="url da inviare a cloudinary per richiedere la cattura",
        example="cloudinary.com/esempio",
    )


class CatturaOutput(CatturaInput):
    id: int = Field(
        description="id della cattura creato all'inserimento dei suoi dati nel database",
        example="1234",
    )


# Preferito
class PreferitoInput(OrmModel):
    utente_id: int = Field(
        description="id dell'account che ha messo il preferito al post", example="1234"
    )
    post_id: int = Field(description="id del post che ha ricevuto il preferito", example="1234")


class PreferitoOutput(PreferitoInput):
    data_salvataggio: datetime = Field(
        description="data di salvataggio del preferito, creato all'inserimento dal database",
        example="2004-10-19 10:23:54+02",
    )


# Badge
class BadgeInput(OrmModel):
    utente_id: int = Field(
        description="id dell'account che ha messo il badge al post", example="1234"
    )
    post_id: int = Field(description="id del post che ha ricevuto il badge", example="1234")
    nome: str = Field(max_length=100, description="nome del badge", example="esempio perfetto")
    descrizione: str | None = Field(
        default=None,
        description="descrizione di cosa premia il badge",
        example="premia l'esempio perfetto",
    )
    icona: str | None = Field(
        default=None,
        description="blob dell'icona generato dal db all'inserimento dell'immagine",
        example="adfasd",
    )


class BadgeOutput(BadgeInput):
    id: int = Field(description="id del badge creato ad inserimento dal database", example="1234")


# Post
class PostInput(OrmModel):
    utente_id: int = Field(description="id dell'account che ha pubblicato il post", example="1234")
    videogioco_id: int = Field(description="id del igdb del gioco", example="1234")
    cattura_id: int = Field(description="id della cattura ", example="1234")
    descrizione: str | None = Field(
        default=None,
        description="descrizione del post compilata dall'utente prima della pubblicazione",
        example="questa è la descrizione del mio esempio perfetto",
    )


class PostOutput(PostInput):
    post_id: int = Field(
        validation_alias=AliasChoices("post_id", "id"),
        description="id del post creato ad inserimento dal database",
        example="1234",
    )
    data_pubblicazione: datetime = Field(
        description="data di creazione del post, creato all'inserimento dal database",
        example="2004-10-19 10:23:54+02",
    )


# Ticket
class TicketInput(OrmModel):
    utente_id: int = Field(
        description="id dell'account del post che ha ricevuto il ticket", example="1234"
    )
    post_id: int = Field(description="id del post che ha ricevuto il ticket", example="1234")
    admin_id: int | None = Field(
        default=None,
        description="id dell'amministratore che ha preso in carica il ticket",
        example="1234",
    )
    stato: StatoTicket = Field(
        default=StatoTicket.APERTO,
        description="indica se il ticket è APERTO o CHIUSO",
        example="APERTO",
    )


class TicketOutput(TicketInput):
    id: int = Field(description="id del ticket creato ad inserimento dal database", example="1234")
    data_creazione: datetime = Field(
        description="data di creazione del ticket, creato all'inserimento dal database",
        example="2004-10-19 10:23:54+02",
    )


# Segnalazione
class SegnalazioneInput(OrmModel):
    utente_id: int = Field(
        description="id dell'account che ha creato la segnalazione", example="1234"
    )
    post_id: int = Field(description="id del post che ha ricevuto la segnalazione", example="1234")
    ticket_id: int | None = Field(
        default=None,
        description="id del ticket quando viene creato a seguito delle segnalazioni",
        example="1234",
    )
    motivazione: str = Field(  # TODO definire come vogliamo il formato della segnalazione
        description="motivazione della segnalazione", example="viola le regole"
    )


class SegnalazioneOutput(SegnalazioneInput):
    id: int = Field(
        description="id della segnalazione creato ad inserimento dal database", example="1234"
    )
    data_segnalazione: datetime = Field(
        description="data di creazione della segnalazione, creato all'inserimento dal database",
        example="2004-10-19 10:23:54+02",
    )


# Provvedimento disciplinare
class ProvvedimentoInput(OrmModel):
    ticket_id: int = Field(
        description="id del ticket usato come tramite per il provvedimento", example="1234"
    )
    admin_id: int = Field(
        description="id dell'amministratore che ha chiuso il ticket", example="1234"
    )
    utente_id: int = Field(
        description="id dell'account che ha ricevuto il provvedimento", example="1234"
    )
    tipo: TipoProvvedimento = Field(
        description="indica se l'account ha ricevuto una SOSPENSIONE, BAN o SHADOW_BAN ",
        example="SOSPENSIONE",
    )
    durata: timedelta | None = Field(
        default=None,
        description="tempo mancante alla fine del provvedimento (sospensione o shadow_ban)",
        example="1 hour",
    )
    motivazione: str = Field(description="", example="")


class ProvvedimentoOutput(ProvvedimentoInput):
    id: int = Field(
        description="id del provvedimento creato ad inserimento dal database", example="1234"
    )
    data_provvedimento: datetime = Field(
        description="data di creazione della segnalazione, creato all'inserimento dal database",
        example="2004-10-19 10:23:54+02",
    )


# Statistiche
class StatistichePiattaformaOutput(OrmModel):
    totale_post: int = Field(
        default=0, description="numero totale di post caricati sulla piattaforma", example="7"
    )
    totale_utenti: int = Field(
        default=0, description="numero totale di utenti registrati alla piattoforma", example="6"
    )
    totale_giochi: int = Field(
        default=0,
        description="numero totale di pagine dedicate ai singoli videogiochi",
        example="9",
    )


# Errore
class ErrorOutput(OrmModel):
    dettagli: str = Field(description="dettagli dell'errore", example="errore dell'esempio")
    codice: str = Field(description="codice dell'errore", examples=["post_non_trovato_esempio"])
    messaggio: str = Field(
        description="messaggio di errore", examples=["Il post richiesto non esiste./esempio"]
    )


# Pagina dei risultati
class Pagina[T](OrmModel):
    items: list[T] = Field(description=" elementi pagina corrente", example="[[Post1],[Post2]]")

    total: int = Field(
        ge=0,
        description="numero totale di elementi che soddisfano la ricerca su tutte le pagine",
        example="2",
    )
    page: int = Field(ge=1, description="numero pagina corrente", example="2")
    size: int = Field(
        ge=1,
        description="dimensione richiesta della pagina, quanti elementi al massimo ci sono",
        example="4",
    )

    @computed_field
    @property
    # calcola il numero di pagine, per mandare al client il numero di pagine che deve renderizzare
    def pages(self) -> int:
        return ceil(self.total / self.size)


PaginaPost = Pagina[PostOutput]
PaginaGiochi = Pagina[VideogiocoOutput]
PaginaUtenti = Pagina[UtenteOutput]
