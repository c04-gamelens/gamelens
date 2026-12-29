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
    """Classe base degli schemi Pydantic costruiti da oggetti ORM.

    Gli schemi di risposta che leggono i dati dai modelli SQLAlchemy la
    estendono, così ereditano la configurazione e si possono creare
    direttamente da un oggetto ORM con `Schema.model_validate(oggetto)`.

    Opzioni di configurazione:
        - `from_attributes=True`: permette di leggere i valori dagli
          attributi di un oggetto (per esempio `utente.nickname`), e non
          solo da un dizionario.
        - `validate_by_name=True`: accetta i dati anche usando il nome del
          campo Python.
        - `validate_by_alias=True`: accetta i dati anche usando l'alias di
          validazione (`validation_alias`), cioè un nome alternativo al
          campo, per esempio `account_id` per il campo `id` di
          `UtenteBreve`.

    Con entrambe le opzioni sui nomi attive, ogni campo con un alias si può
    valorizzare in tutti e due i modi.
    """

    model_config = ConfigDict(
        from_attributes=True,
        validate_by_name=True,
        validate_by_alias=True,  # valida per alias, nome alternativo al campo
    )


# Account
class AccountInput(OrmModel):
    """Dati in ingresso per descrivere un account.

    Contiene i due campi della tabella `account` che l'API riceve dal
    client: il tipo di account e l'email. L'`id` non c'è, perché lo genera
    il database.

    Attributes:
        tipo: Tipo di account, `UTENTE` oppure `AMMINISTRATORE`.
        email: Indirizzo email dell'account, da 3 a 255 caratteri. Prima di
            essere accettata viene ripulita dagli spazi iniziali e finali e
            controllata da `check_email_format`.
    """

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
    """Dati di un account restituiti dall'API.

    Estende `AccountInput` (tipo ed email) aggiungendo l'id generato dal
    database. Si può costruire direttamente da un oggetto ORM `Account` o
    `Utente`, grazie a `from_attributes` ereditato da `OrmModel`.

    Attributes:
        account_id: Identificativo dell'account, assegnato dal database
            all'inserimento. Nella risposta JSON compare con questo nome.
            In ingresso si accetta sia `account_id` sia `id`: il primo è
            l'attributo di `Utente` e `Amministratore`, il secondo quello
            di `Account`, quindi lo schema funziona con tutti e tre.
    """

    account_id: int = Field(
        validation_alias=AliasChoices("account_id", "id"),
        description="id dell'account creato ad inserimento dal database",
        example="1234",
    )


# Utente
class UtenteInput(OrmModel):
    """Dati in ingresso per creare o descrivere il profilo di un utente.

    Contiene i campi della tabella `utente`. A differenza dell'`id` di
    `account`, `account_id` non è generato dal database: è l'id di un
    account già esistente, a cui il profilo viene collegato.

    Attributes:
        account_id: Id dell'account a cui appartiene il profilo.
        nickname: Nome pubblico dell'utente, da 1 a 30 caratteri. Nel
            database è unico senza distinguere maiuscole e minuscole.
        biografia: Testo di presentazione, visibile a tutti. Facoltativo.
        avatar: Link Cloudinary all'immagine del profilo. Facoltativo.
        stato_account: Stato dell'account (`ATTIVO`, `SOSPESO` o
            `SHADOW_BAN`). Di default `ATTIVO`.
    """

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
    """Profilo di un utente restituito dall'API, con la sua email.

    Estende `UtenteInput` (id dell'account, nickname, biografia, avatar e
    stato) aggiungendo l'email, che sta nella tabella `account`. È lo schema
    usato per il profilo dell'utente autenticato, per esempio da
    `get_current_user` e dall'endpoint `me`.

    Attributes:
        email: Indirizzo email dell'account, da 3 a 255 caratteri. A
            differenza di `AccountInput`, qui non c'è il controllo sul
            formato: l'email arriva dal database e viene solo restituita.
    """

    email: str = Field(
        min_length=3,
        max_length=255,
        description="email dell'account",
        example="example@example.example",
    )


# Amministratore
class AmministratoreOutput(OrmModel):
    """Dati di un amministratore restituiti dall'API.

    Contiene solo l'identità dell'amministratore: l'id dell'account e
    l'email. Non ha dati di profilo come nickname o avatar, perché la tabella
    `amministratore` non li prevede. Si può costruire da un oggetto ORM
    `Amministratore`, grazie a `from_attributes` ereditato da `OrmModel`.

    Attributes:
        email: Indirizzo email dell'account, da 3 a 255 caratteri. Sta nella
            tabella `account`, non in `amministratore`.
        account_id: Id dell'account dell'amministratore. In ingresso si
            accetta sia `account_id` sia `id`, quindi lo schema funziona
            anche se costruito da un oggetto `Account`.
    """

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
    """Dati in ingresso per creare o descrivere un videogioco.

    Contiene i campi della tabella `videogioco`. I valori vengono dal
    database locale e, più avanti, saranno importati da IGDB.

    Attributes:
        igdb_id: Identificativo del gioco su IGDB. Non è generato dal
            database: va fornito, ed è la chiave primaria.
        nome: Nome del videogioco, massimo 200 caratteri.
        executables: Nomi dei file eseguibili del gioco, usati dal client
            per riconoscerlo. Di default una lista vuota.
        cover: Riferimento alla copertina (massimo 100 caratteri nel
            database). Può essere l'`image_id` di IGDB o un URL completo.
            Facoltativo.
    """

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
    """Dati di un videogioco restituiti dall'API.

    Ha gli stessi campi di `VideogiocoInput` (`igdb_id`, `nome`,
    `executables`, `cover`) e non ne aggiunge altri. Esiste come classe
    separata per tenere distinti lo schema di ingresso e quello di uscita:
    se un domani le risposte dovessero avere campi diversi dagli input (per
    esempio un `cover_url` calcolato), basterà modificare solo questa
    classe senza toccare quella di ingresso.

    Si può costruire direttamente da un oggetto ORM `Videogioco`, grazie a
    `from_attributes` ereditato da `OrmModel`.
    """

    pass  # per non usare la stessa classe per I e O


# Cattura
class CatturaInput(OrmModel):
    """Dati in ingresso che descrivono una cattura (screenshot) già caricata.

    Contiene i campi della tabella `cattura`. L'`id` non c'è, perché lo
    genera il database. I valori derivano dalla risposta di Cloudinary dopo
    il caricamento del file.

    Attributes:
        formato: Formato del file (`PNG`, `JPG` o `WEBP`).
        dimensione: Dimensione del file in byte, maggiore di 0 e minore di
            20.000.000 (circa 20 MB). Il limite superiore è solo di questo
            schema: nel database c'è soltanto il controllo `> 0`.
        cloudinary_public_id: Identificativo del file su Cloudinary
            (`public_id`), unico nel database.
        cloudinary_url: URL pubblico del file su Cloudinary (`secure_url`).
    """

    formato: FormatoImmagine = Field(
        description="formato immagine del post caricato", example="JGP"
    )
    dimensione: int = Field(
        gt=0,
        lt=1024 * 1024 * 20,  # 20MB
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
    """Dati di una cattura restituiti dall'API.

    Estende `CatturaInput` (formato, dimensione, `public_id` e URL di
    Cloudinary) aggiungendo l'id generato dal database. Si può costruire da
    un oggetto ORM `Cattura`, grazie a `from_attributes` ereditato da
    `OrmModel`.

    Attributes:
        id: Identificativo della cattura, assegnato dal database
            all'inserimento.
    """

    id: int = Field(
        description="id della cattura creato all'inserimento dei suoi dati nel database",
        example="1234",
    )


# Preferito
class PreferitoInput(OrmModel):
    """Dati in ingresso per salvare un post tra i preferiti.

    Contiene le due chiavi della tabella `preferito`. La data di salvataggio
    non c'è, perché la imposta il database all'inserimento.

    Attributes:
        utente_id: Id dell'utente (cioè del suo account) che salva il post.
        post_id: Id del post che viene salvato.
    """

    utente_id: int = Field(
        description="id dell'account che ha messo il preferito al post", example="1234"
    )
    post_id: int = Field(description="id del post che ha ricevuto il preferito", example="1234")


class PreferitoOutput(PreferitoInput):
    """Preferito restituito dall'API.

    Estende `PreferitoInput` (utente e post) aggiungendo la data in cui il
    post è stato salvato. Si può costruire da un oggetto ORM `Preferito`,
    grazie a `from_attributes` ereditato da `OrmModel`.

    Attributes:
        data_salvataggio: Data e ora del salvataggio, impostate dal database
            all'inserimento. Nella risposta JSON compare in formato ISO 8601
            con il fuso orario.
    """

    data_salvataggio: datetime = Field(
        description="data di salvataggio del preferito, creato all'inserimento dal database",
        example="2004-10-19 10:23:54+02",
    )


# Badge
class BadgeInput(OrmModel):
    """Dati in ingresso per assegnare un badge a un post.

    Contiene i campi della tabella `badge`. L'`id` non c'è, perché lo genera
    il database.

    Attributes:
        utente_id: Id dell'utente (cioè del suo account) che assegna il
            badge al post.
        post_id: Id del post che riceve il badge.
        nome: Nome del badge, massimo 100 caratteri.
        descrizione: Spiegazione di cosa premia il badge. Facoltativa.
        icona: Icona del badge, come testo (URL o percorso). Facoltativa.
    """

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
    """Badge restituito dall'API.

    Estende `BadgeInput` (utente, post, nome, descrizione e icona)
    aggiungendo l'id generato dal database. Si può costruire da un oggetto
    ORM `Badge`, grazie a `from_attributes` ereditato da `OrmModel`.

    Attributes:
        id: Identificativo del badge, assegnato dal database
            all'inserimento.
    """

    id: int = Field(description="id del badge creato ad inserimento dal database", example="1234")


# Post
class PostInput(OrmModel):
    """Dati in ingresso per pubblicare un post.

    Contiene i campi della tabella `post` che l'API riceve dal client. L'`id`
    e la data di pubblicazione non ci sono, perché li imposta il database
    all'inserimento.

    Attributes:
        utente_id: Id dell'utente (cioè del suo account) che pubblica il
            post.
        videogioco_id: Id IGDB del gioco a cui si riferisce il post. Deve
            esistere in `videogioco`.
        cattura_id: Id della cattura (l'immagine) del post. Deve esistere
            in `cattura` e non essere già usato da un altro post.
        descrizione: Testo che accompagna il post, scritto dall'utente.
            Facoltativo.
    """

    utente_id: int = Field(description="id dell'account che ha pubblicato il post", example="1234")
    videogioco_id: int = Field(description="id del igdb del gioco", example="1234")
    cattura_id: int = Field(description="id della cattura ", example="1234")
    descrizione: str | None = Field(
        default=None,
        description="descrizione del post compilata dall'utente prima della pubblicazione",
        example="questa è la descrizione del mio esempio perfetto",
    )


class PostOutput(PostInput):
    """Post restituito dall'API, in forma piatta (solo id).

    Estende `PostInput` (utente, gioco, cattura e descrizione) aggiungendo
    l'id del post e la data di pubblicazione, che vengono generati dal
    database. Si può costruire da un oggetto ORM `Post`, grazie a
    `from_attributes` ereditato da `OrmModel`.

    Lo schema non contiene gli oggetti collegati: autore, gioco e cattura
    compaiono solo come id (`utente_id`, `videogioco_id`, `cattura_id`).

    Attributes:
        post_id: Identificativo del post, assegnato dal database
            all'inserimento. Nella risposta JSON compare con questo nome. In
            ingresso si accetta sia `post_id` sia `id`: il secondo è il nome
            dell'attributo del modello ORM `Post`.
        data_pubblicazione: Data e ora di pubblicazione, impostate dal
            database all'inserimento. Nella risposta JSON compaiono in
            formato ISO 8601 con il fuso orario.
    """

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
    """Dati in ingresso per creare o descrivere un ticket di moderazione.

    Descrive una pratica di moderazione aperta su un post. L'`id` e la data
    di creazione non ci sono, perché li imposta il database all'inserimento.

    Attributes:
        utente_id: Id dell'account autore del post che ha ricevuto il
            ticket.
        post_id: Id del post oggetto del ticket.
        admin_id: Id dell'amministratore che ha preso in carico il ticket.
            `None` finché non viene assegnato.
        stato: Stato del ticket (`APERTO` o `CHIUSO`). Di default `APERTO`.
    """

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
    """Ticket di moderazione restituito dall'API.

    Estende `TicketInput` (utente, post, amministratore e stato)
    aggiungendo l'id e la data di creazione, che vengono generati dal
    database. Si può costruire da un oggetto ORM `Ticket`, grazie a
    `from_attributes` ereditato da `OrmModel`.

    Attributes:
        id: Identificativo del ticket, assegnato dal database
            all'inserimento.
        data_creazione: Data e ora di creazione, impostate dal database
            all'inserimento. Nella risposta JSON compaiono in formato ISO
            8601 con il fuso orario.
    """

    id: int = Field(description="id del ticket creato ad inserimento dal database", example="1234")
    data_creazione: datetime = Field(
        description="data di creazione del ticket, creato all'inserimento dal database",
        example="2004-10-19 10:23:54+02",
    )


# Segnalazione
class SegnalazioneInput(OrmModel):
    """Dati in ingresso per segnalare un post.

    Contiene i campi della tabella `segnalazione`. L'`id` e la data della
    segnalazione non ci sono, perché li imposta il database all'inserimento.

    Attributes:
        utente_id: Id dell'utente (cioè del suo account) che fa la
            segnalazione.
        post_id: Id del post segnalato.
        ticket_id: Id del ticket in cui la segnalazione viene raggruppata.
            `None` finché la segnalazione non è stata presa in esame.
        motivazione: Testo con cui l'utente spiega perché segnala il post.
    """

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
    """Segnalazione restituita dall'API.

    Estende `SegnalazioneInput` (utente, post, ticket e motivazione)
    aggiungendo l'id e la data della segnalazione, che vengono generati dal
    database. Si può costruire da un oggetto ORM `Segnalazione`, grazie a
    `from_attributes` ereditato da `OrmModel`.

    Attributes:
        id: Identificativo della segnalazione, assegnato dal database
            all'inserimento.
        data_segnalazione: Data e ora della segnalazione, impostate dal
            database all'inserimento. Nella risposta JSON compaiono in
            formato ISO 8601 con il fuso orario.
    """

    id: int = Field(
        description="id della segnalazione creato ad inserimento dal database", example="1234"
    )
    data_segnalazione: datetime = Field(
        description="data di creazione della segnalazione, creato all'inserimento dal database",
        example="2004-10-19 10:23:54+02",
    )


# Provvedimento disciplinare
class ProvvedimentoInput(OrmModel):
    """Dati in ingresso per emettere un provvedimento disciplinare.

    Contiene i campi della tabella `provvedimento_disciplinare`. L'`id` e la
    data del provvedimento non ci sono, perché li imposta il database
    all'inserimento.

    Attributes:
        ticket_id: Id del ticket da cui nasce il provvedimento. Un ticket
            può generarne al massimo uno.
        admin_id: Id dell'amministratore che emette il provvedimento.
        utente_id: Id dell'utente (cioè del suo account) che riceve il
            provvedimento.
        tipo: Tipo di sanzione (`SOSPENSIONE`, `BAN` o `SHADOW_BAN`).
        durata: Durata della sanzione, come intervallo di tempo. Nello
            schema è facoltativa, ma nel database è obbligatoria e maggiore
            di zero.
        motivazione: Testo con cui l'amministratore spiega la decisione.
    """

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
    """Provvedimento disciplinare restituito dall'API.

    Estende `ProvvedimentoInput` (ticket, amministratore, utente, tipo,
    durata e motivazione) aggiungendo l'id e la data di emissione, che
    vengono generati dal database. Si può costruire da un oggetto ORM
    `ProvvedimentoDisciplinare`, grazie a `from_attributes` ereditato da
    `OrmModel`.

    Attributes:
        id: Identificativo del provvedimento, assegnato dal database
            all'inserimento.
        data_provvedimento: Data e ora di emissione, impostate dal database
            all'inserimento. Nella risposta JSON compaiono in formato ISO
            8601 con il fuso orario.
    """

    id: int = Field(
        description="id del provvedimento creato ad inserimento dal database", example="1234"
    )
    data_provvedimento: datetime = Field(
        description="data di creazione della segnalazione, creato all'inserimento dal database",
        example="2004-10-19 10:23:54+02",
    )


# Statistiche
class StatistichePiattaformaOutput(OrmModel):
    """Statistiche generali sulla piattaforma, restituite dall'API.

    Contiene tre contatori globali, calcolati con una `COUNT` sulle tabelle
    `post`, `utente` e `videogioco` (vedi `get_stats`). Non corrisponde a una
    tabella: i valori non sono salvati ma ricavati a ogni richiesta.

    Attributes:
        totale_post: Numero totale di post pubblicati. Di default 0.
        totale_utenti: Numero totale di utenti registrati. Di default 0.
        totale_giochi: Numero totale di videogiochi, cioè di pagine
            dedicate ai singoli giochi. Di default 0.
    """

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
    """Corpo di una risposta di errore restituita dall'API.

    Ha una forma fissa, così il client sa sempre come leggere un errore. È
    adatta a essere indicata nelle risposte documentate di FastAPI, per
    esempio con `responses={404: {"model": ErrorOutput}}`.

    Attributes:
        dettagli: Informazioni aggiuntive sull'errore, come testo.
        codice: Codice breve e stabile che identifica il tipo di errore
            (per esempio `post_non_trovato`), pensato per essere letto dal
            codice del client e non da una persona.
        messaggio: Messaggio leggibile che spiega l'errore.
    """

    dettagli: str = Field(description="dettagli dell'errore", example="errore dell'esempio")
    codice: str = Field(description="codice dell'errore", examples=["post_non_trovato_esempio"])
    messaggio: str = Field(
        description="messaggio di errore", examples=["Il post richiesto non esiste./esempio"]
    )


# Pagina dei risultati
class Pagina[T](OrmModel):
    """Pagina di risultati di un elenco, generica sul tipo degli elementi.

    Restituisce una porzione di risultati insieme alle informazioni che
    servono al client per scorrere le altre pagine. `T` è il tipo degli
    elementi: `Pagina[PostOut]` contiene post, `Pagina[GiocoOut]` giochi, e
    così via, senza una classe per ogni tipo. Gli alias come `PaginaPost` e
    `PaginaGiochi` sono già pronti per essere usati come tipo di risposta
    degli endpoint.

    Attributes:
        items: Elementi della pagina corrente.
        total: Numero totale di elementi che soddisfano la ricerca, su tutte
            le pagine (non solo quelli in `items`). Non può essere negativo.
        page: Numero della pagina corrente, a partire da 1.
        size: Dimensione richiesta della pagina, cioè quanti elementi può
            contenere al massimo. Nell'ultima pagina `items` può averne di
            meno. Almeno 1.
        pages: Numero totale di pagine (vedi la proprietà `pages`). Non va
            passato: viene calcolato.
    """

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
