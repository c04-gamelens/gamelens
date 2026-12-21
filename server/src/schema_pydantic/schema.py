from pydantic import BaseModel, EmailStr, Field


# Account
class AccountInput(BaseModel):
    tipo: str  # TipoAccount
    email: EmailStr  # preso da google


class AccountOutput(AccountInput):
    account_id: int  # generato dal db


# Utente
class UtenteInput(BaseModel):
    account_id: int  # generato dal db
    nickname: str = Field(min_length=1, max_lenght=30)
    biografia: str | None = Field(default=None)
    avatar: str | None = Field(default=None)
    stato_account: str = Field(default="ATTIVO")


class UtenteOutput(UtenteInput):
    email: EmailStr  # in caso mi servisse


# Amministratore
class AmministratoreOutput(BaseModel):
    email: EmailStr  # in caso mi servisse
    account_id: int


# Videogioco
class VideogiocoIO(BaseModel):
    id: int  # TODO definire meglio il nome in base alla decisione su cosa usare
    nome: str
    cover: str  # TODO da campire il formato ?link? e se puo' essere vuoto
    # TODO definire se lasciarli oppure no
    executable: str = Field(default="{}")
    genere: str
    sviluppatore: str


# Cattura
class CatturaInput(BaseModel):
    formato: str
    dimensione: int = Field(lt=20_000_000)  # 20MB
    cloudinary_public_id: str  # percorso file cloudinary
    cloudinary_url: str  # url da invia, preso dalla risposta cloudinary


class CatturaOutput(CatturaInput):
    id: str  # generato dal db


# Post
class PostInput(BaseModel):
    descrizione: str | None = Field(default=None)
    utente_id: int
    videogioco_id: int
    cattura_id: int


class PostOutput(PostInput):
    post_id: int  # generato dal db
    data_pubblicazione: int  # TODO da cambiare quando si sa sql alchemy cosa manda


# Preferito
class PreferitoInput(BaseModel):
    utente_id: int
    post_id: int


class PreferitoOutput(PreferitoInput):
    data_salvataggio: int  # TODO da cambiare quando si sa sql alchemy cosa manda


# Badge
class BadgeInput(BaseModel):
    utente_id: int
    post_id: int
    nome: str
    descrizione: str | None = Field(default=None)
    icona: str  # link a cloudinary


class BadgeOutput(BadgeInput):
    id: int  # generato dal db


# Ticket
class TicketInput(BaseModel):
    utente_id: int
    post_id: int
    admin_id: int | None = Field(default=None)
    stato: str = Field(default="Aperto")


class TicketOutput(TicketInput):
    id: int  # generato dal db
    data_creazione: int  # TODO da cambiare quando si sa sql alchemy cosa manda

    # Segnalazione


class SegnalazioneInput(BaseModel):
    utente_id: int
    post_id: int
    ticket: int | None = Field(default=None)
    motivazione: str


class SegnalazioneOutput(SegnalazioneInput):
    id: int  # generato dal db
    data_segnalazione: int  # TODO da cambiare quando si sa sql alchemy cosa manda


# Provvedimento_disciplinare
class ProvvedimentoInput(BaseModel):
    ticket_id: int
    admin_id: int
    utente_id: int
    tipo: str  # TODO da cambiare quando si sa sql alchemy cosa manda
    durata: int  # TODO da cambiare quando si sa sql alchemy cosa prende
    motivazione: str  # TODO da cambiare quando si sa sql alchemy cosa manda


class ProvvedimentoOutput(ProvvedimentoInput):
    id: int  # generato da db
    data_provvedimento: int  # TODO da cambiare quando si sa sql alchemy cosa manda
