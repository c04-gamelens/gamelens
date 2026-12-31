import enum
from datetime import datetime, timedelta

from sqlalchemy import (
    BigInteger,
    CheckConstraint,
    DateTime,
    Enum,
    ForeignKey,
    ForeignKeyConstraint,
    Identity,
    Index,
    Interval,
    String,
    Text,
    UniqueConstraint,
    func,
    text,
)
from sqlalchemy.dialects.postgresql import ARRAY
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .database import Base


class TipoAccount(enum.StrEnum):
    """Tipo di un account: persona che usa l'app o amministratore.

    Corrisponde al tipo ENUM `tipo_account` del database. Il valore decide in
    quale tabella sta il profilo dell'account: `utente` per `UTENTE`,
    `amministratore` per `AMMINISTRATORE`.

    Attributes:
        UTENTE: Utente normale, che pubblica e interagisce con i post.
        AMMINISTRATORE: Moderatore, che gestisce ticket e provvedimenti.
    """

    UTENTE = "UTENTE"
    AMMINISTRATORE = "AMMINISTRATORE"


class StatoAccount(enum.StrEnum):
    """Stato di un account utente, deciso dalla moderazione.

    Corrisponde al tipo ENUM `stato_account` del database e si trova nella
    colonna `utente.stato_account`. Di default un utente nuovo è `ATTIVO`.

    Attributes:
        ATTIVO: Account normale, senza restrizioni.
        SOSPESO: Accesso bloccato; `get_current_user` risponde 403.
        SHADOW_BAN: L'utente può continuare a usare l'app, ma i suoi
            contenuti vengono nascosti agli altri. Per l'utente non cambia
            nulla di visibile: `get_current_user` lo tratta come `ATTIVO`.
    """

    ATTIVO = "ATTIVO"
    SOSPESO = "SOSPESO"
    SHADOW_BAN = "SHADOW_BAN"


class TipoProvvedimento(enum.StrEnum):
    """Tipo di sanzione che un amministratore può dare a un utente.

    Corrisponde al tipo ENUM `tipo_provvedimento` del database e si trova
    nella colonna `provvedimento_disciplinare.tipo`.

    Attributes:
        SOSPENSIONE: Blocco temporaneo dell'account, per la durata indicata
            nel provvedimento.
        BAN: Esclusione dell'utente dalla piattaforma.
        SHADOW_BAN: Limitazione nascosta all'utente: continua a usare l'app,
            ma i suoi contenuti non sono visibili agli altri.
    """

    SOSPENSIONE = "SOSPENSIONE"
    BAN = "BAN"
    SHADOW_BAN = "SHADOW_BAN"


class StatoTicket(enum.StrEnum):
    """Stato di avanzamento di un ticket di moderazione.

    Corrisponde al tipo ENUM `stato_ticket` del database e si trova nella
    colonna `ticket.stato`. Ogni ticket nasce `APERTO`.

    Attributes:
        APERTO: Ticket in corso, ancora da esaminare o da chiudere.
        CHIUSO: Ticket concluso, con o senza provvedimento.
    """

    APERTO = "APERTO"
    CHIUSO = "CHIUSO"


class FormatoImmagine(enum.StrEnum):
    """Formato del file di una cattura (screenshot).

    Corrisponde al tipo ENUM `formato_immagine` del database e si trova
    nella colonna `cattura.formato_immagine`. Il valore arriva da Cloudinary
    (campo `format` della risposta di upload), che lo restituisce in
    minuscolo: prima di salvarlo va convertito in maiuscolo.

    Attributes:
        PNG: Immagine PNG, senza perdita di qualità.
        JPG: Immagine JPEG, compressa con perdita.
        WEBP: Immagine WebP, formato moderno più leggero.
    """

    PNG = "PNG"
    JPG = "JPG"
    WEBP = "WEBP"


tipo_account_enum = Enum(TipoAccount, name="tipo_account")
stato_account_enum = Enum(StatoAccount, name="stato_account")
tipo_provvedimento_enum = Enum(TipoProvvedimento, name="tipo_provvedimento")
stato_ticket_enum = Enum(StatoTicket, name="stato_ticket")
formato_immagine_enum = Enum(FormatoImmagine, name="formato_immagine")


class Account(Base):
    """Account di accesso all'applicazione, comune a utenti e amministratori.

    Contiene solo i dati di identità (email e tipo). Il profilo vero e
    proprio sta in `Utente` oppure in `Amministratore`, a seconda del valore
    di `tipo`: le due tabelle hanno come chiave primaria l'id di questo
    account. La gestione delle credenziali è affidata a Google, per questo
    non c'è nessuna password.

    Vincoli:
        - `(id, tipo)` è unico: serve come bersaglio della chiave esterna
          composta di `utente` e `amministratore`, così un account non può
          essere di entrambi i tipi.
        - L'email deve contenere una `@` non in prima posizione.

    Attributes:
        id: Identificativo, generato sempre dal database.
        email: Indirizzo email dell'account (massimo 255 caratteri). A
            livello di database è unico senza distinguere maiuscole e
            minuscole, grazie all'indice `ux_account_email`.
        tipo: `UTENTE` oppure `AMMINISTRATORE`.
        utente: Profilo utente collegato, oppure `None` se l'account non è
            di tipo `UTENTE`.
        amministratore: Profilo amministratore collegato, oppure `None` se
            l'account non è di tipo `AMMINISTRATORE`.
        sessioni: Sessioni di login dell'account.

    Le tre relazioni hanno `cascade="all, delete-orphan"` e
    `passive_deletes=True`: cancellando l'account spariscono profilo e
    sessioni, e la cancellazione la esegue il database con `ON DELETE
    CASCADE`, senza caricare le righe in Python.
    """

    __tablename__ = "account"
    __table_args__ = (
        UniqueConstraint("id", "tipo", name="uq_account_id_tipo"),
        CheckConstraint("position('@' IN email) > 1", name="ck_account_email"),
    )

    id: Mapped[int] = mapped_column(BigInteger, Identity(always=True), primary_key=True)
    email: Mapped[str] = mapped_column(String(255), nullable=False)
    tipo: Mapped[TipoAccount] = mapped_column(tipo_account_enum, nullable=False)

    utente: Mapped[Utente | None] = relationship(
        back_populates="account",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )
    amministratore: Mapped[Amministratore | None] = relationship(
        back_populates="account",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )
    # sessioni attive sotto l'account
    sessioni: Mapped[list[Sessione]] = relationship(
        back_populates="account",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )


class Utente(Base):
    """Profilo di un account di tipo `UTENTE`, la persona che usa l'app.

    Estende `Account`: la chiave primaria è l'id dell'account, quindi ogni
    utente corrisponde a esattamente un account. Contiene i dati del profilo
    pubblico e raccoglie tutto ciò che l'utente crea o riceve (post,
    preferiti, badge, segnalazioni, provvedimenti).

    Vincoli:
        - `tipo` può valere solo `'UTENTE'` (`ck_utente_tipo`).
        - La chiave esterna composta `(account_id, tipo)` verso
          `account(id, tipo)` garantisce che l'account collegato sia davvero
          di tipo `UTENTE`. Cancellando l'account sparisce anche l'utente
          (`ON DELETE CASCADE`).
        - Il nickname è unico senza distinguere maiuscole e minuscole
          (indice `ux_utente_nickname`).

    Attributes:
        account_id: Id dell'account collegato, chiave primaria. Non è
            generato qui: va fornito alla creazione.
        tipo: Sempre `UTENTE`. Esiste solo per far funzionare la chiave
            esterna composta, e ha un valore predefinito.
        nickname: Nome pubblico, massimo 30 caratteri.
        biografia: Testo di presentazione, facoltativo.
        avatar: URL o percorso dell'immagine del profilo, facoltativo.
        stato_account: Stato deciso dalla moderazione. Di default `ATTIVO`.
        account: Account di accesso collegato.
        post: Post pubblicati dall'utente.
        preferiti: Post che l'utente ha salvato tra i preferiti.
        badge: Badge assegnati all'utente.
        segnalazioni: Segnalazioni fatte dall'utente verso i post.
        provvedimenti: Provvedimenti disciplinari ricevuti dall'utente.

    Tutte le relazioni verso l'elenco di elementi hanno
    `cascade="all, delete-orphan"` e `passive_deletes=True`: cancellando
    l'utente spariscono anche questi elementi, e la cancellazione la
    esegue il database con `ON DELETE CASCADE`.
    """

    __tablename__ = "utente"
    __table_args__ = (
        CheckConstraint("tipo = 'UTENTE'", name="ck_utente_tipo"),
        ForeignKeyConstraint(
            ["account_id", "tipo"],
            ["account.id", "account.tipo"],
            name="fk_utente_account",
            ondelete="CASCADE",
        ),
    )

    account_id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    tipo: Mapped[TipoAccount] = mapped_column(
        tipo_account_enum,
        nullable=False,
        default=TipoAccount.UTENTE,
        server_default=text("'UTENTE'"),
    )
    nickname: Mapped[str] = mapped_column(String(30), nullable=False)
    biografia: Mapped[str | None] = mapped_column(Text, nullable=True)
    avatar: Mapped[str | None] = mapped_column(Text, nullable=True)
    stato_account: Mapped[StatoAccount] = mapped_column(
        stato_account_enum,
        nullable=False,
        default=StatoAccount.ATTIVO,
        server_default=text("'ATTIVO'"),
    )

    account: Mapped[Account] = relationship(back_populates="utente")
    post: Mapped[list[Post]] = relationship(
        back_populates="utente",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )
    preferiti: Mapped[list[Preferito]] = relationship(
        back_populates="utente",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )
    badge: Mapped[list[Badge]] = relationship(
        back_populates="utente",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )
    segnalazioni: Mapped[list[Segnalazione]] = relationship(
        back_populates="utente",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )
    provvedimenti: Mapped[list[ProvvedimentoDisciplinare]] = relationship(  # ricevuti
        back_populates="utente",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )


class Amministratore(Base):
    """Profilo di un account di tipo `AMMINISTRATORE`, il moderatore.

    Estende `Account`: la chiave primaria è l'id dell'account, quindi ogni
    amministratore corrisponde a esattamente un account. Non ha dati di
    profilo propri: serve a collegare l'account ai ticket che gestisce e ai
    provvedimenti disciplinari che emette.

    Vincoli:
        - `tipo` può valere solo `'AMMINISTRATORE'` (`ck_admin_tipo`).
        - La chiave esterna composta `(account_id, tipo)` verso
          `account(id, tipo)` garantisce che l'account collegato sia davvero
          di tipo `AMMINISTRATORE`. Cancellando l'account sparisce anche
          l'amministratore (`ON DELETE CASCADE`).

    Attributes:
        account_id: Id dell'account collegato, chiave primaria. Non è
            generato qui: va fornito alla creazione.
        tipo: Sempre `AMMINISTRATORE`. Esiste solo per far funzionare la
            chiave esterna composta, e ha un valore predefinito.
        account: Account di accesso collegato.
        ticket: Ticket presi in carico dall'amministratore.
        provvedimenti: Provvedimenti disciplinari emessi dall'amministratore.

    Le relazioni `ticket` e `provvedimenti` non hanno cascade, e questo è
    voluto:
        - cancellando l'amministratore, i suoi ticket restano e il campo
          `admin_id` torna a `NULL` (`ON DELETE SET NULL`);
        - un amministratore che ha emesso provvedimenti non si può
          cancellare (`ON DELETE RESTRICT`), per proteggere lo storico.
    """

    __tablename__ = "amministratore"
    __table_args__ = (
        CheckConstraint("tipo = 'AMMINISTRATORE'", name="ck_admin_tipo"),
        ForeignKeyConstraint(
            ["account_id", "tipo"],
            ["account.id", "account.tipo"],
            name="fk_admin_account",
            ondelete="CASCADE",
        ),
    )

    account_id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    tipo: Mapped[TipoAccount] = mapped_column(
        tipo_account_enum,
        nullable=False,
        default=TipoAccount.AMMINISTRATORE,
        server_default=text("'AMMINISTRATORE'"),
    )

    account: Mapped[Account] = relationship(back_populates="amministratore")
    # ticket presi in carico
    ticket: Mapped[list[Ticket]] = relationship(back_populates="admin")
    # provvedimenti emessi
    provvedimenti: Mapped[list[ProvvedimentoDisciplinare]] = relationship(back_populates="admin")


class Videogioco(Base):
    """Videogioco a cui si collegano i post, con i dati presi da IGDB.

    Ogni riga corrisponde a un gioco e funziona anche da pagina del gioco:
    tutti i post pubblicati su quel gioco puntano a questa riga. I dati
    (nome, cover) vengono copiati da IGDB, mentre `executables` è un dato
    locale che non esiste su IGDB.

    Attributes:
        igdb_id: Identificativo del gioco su IGDB, usato come chiave
            primaria. Non è generato dal database: va fornito alla
            creazione ed è anche la chiave per sincronizzare i dati con
            IGDB.
        nome: Nome del gioco (massimo 200 caratteri), copiato da IGDB.
        executables: Nomi dei possibili file eseguibili del gioco (per
            esempio `"game.exe"`). Il client li usa per capire a quale
            gioco appartiene uno screenshot. Array PostgreSQL, vuoto di
            default.
        cover: Riferimento alla copertina (massimo 100 caratteri). Può
            essere l'`image_id` di IGDB o un URL completo; `None` se il
            gioco non ha una cover.
        posts: Post pubblicati su questo gioco.

    La relazione `posts` non ha cascade: la chiave esterna `post.videogioco_id`
    non ha `ON DELETE`, quindi un gioco con dei post non si può cancellare.
    """

    __tablename__ = "videogioco"

    igdb_id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    nome: Mapped[str] = mapped_column(String(200), nullable=False)
    # nomi dei possibili eseguibili
    executables: Mapped[list[str]] = mapped_column(
        ARRAY(String), nullable=False, server_default="{}"
    )
    cover: Mapped[str | None] = mapped_column(String(100), nullable=True)

    posts: Mapped[list[Post]] = relationship(back_populates="videogioco")


class Cattura(Base):
    """Immagine (screenshot) caricata su Cloudinary e usata da un post.

    La tabella non contiene il file ma solo i dati che servono a ritrovarlo
    e mostrarlo: formato, dimensione, identificativo e URL su Cloudinary.
    Ogni cattura è usata al massimo da un post.

    Vincoli:
        - `dimensione` deve essere maggiore di zero (`ck_cattura_dimensione`).
        - `cloudinary_public_id` è unico: lo stesso file non può comparire
          in due catture.

    Attributes:
        id: Identificativo, generato sempre dal database.
        formato_immagine: Formato del file (`PNG`, `JPG` o `WEBP`).
        dimensione: Dimensione del file in byte.
        cloudinary_public_id: Identificativo del file su Cloudinary
            (campo `public_id`), utile per cancellarlo o trasformarlo.
        cloudinary_url: URL pubblico del file (campo `secure_url`).
        post: Post che usa questa cattura, oppure `None` se non è ancora
            collegata a nessun post.

    La relazione `post` è uno-a-uno: la chiave esterna sta in
    `post.cattura_id`, ed è unica. Non c'è cascade, quindi cancellare un
    post non cancella la cattura: la riga (e il file su Cloudinary)
    restano da eliminare a parte. Al contrario, una cattura usata da un
    post non si può cancellare.
    """

    __tablename__ = "cattura"
    __table_args__ = (CheckConstraint("dimensione > 0", name="ck_cattura_dimensione"),)

    id: Mapped[int] = mapped_column(BigInteger, Identity(always=True), primary_key=True)
    formato_immagine: Mapped[FormatoImmagine] = mapped_column(formato_immagine_enum, nullable=False)
    # dimensione in byte
    dimensione: Mapped[int] = mapped_column(BigInteger, nullable=False)
    cloudinary_public_id: Mapped[str] = mapped_column(String(255), nullable=False, unique=True)
    cloudinary_url: Mapped[str] = mapped_column(Text, nullable=False)
    url_miniatura: Mapped[str] = mapped_column(Text, nullable=False)
    altezza_immagine: Mapped[int] = mapped_column(BigInteger, nullable=False)
    larghezza_immagine: Mapped[int] = mapped_column(BigInteger, nullable=False)

    post: Mapped[Post | None] = relationship(back_populates="cattura")


class Post(Base):
    """Pubblicazione di uno screenshot da parte di un utente, su un gioco.

    È l'elemento centrale dell'app: collega un autore (`Utente`), un
    `Videogioco` e una `Cattura` (l'immagine). Intorno al post ruotano i
    preferiti, i badge e la moderazione (segnalazioni e ticket).

    Attributes:
        id: Identificativo, generato sempre dal database.
        utente_id: Autore del post. Cancellando l'utente spariscono i suoi
            post (`ON DELETE CASCADE`).
        videogioco_id: Gioco a cui si riferisce il post. Non ha `ON
            DELETE`: un gioco con dei post non si può cancellare.
        cattura_id: Immagine del post. È unica: una cattura appartiene al
            massimo a un post. Non ha `ON DELETE`: una cattura usata da un
            post non si può cancellare.
        descrizione: Testo che accompagna il post, facoltativo.
        data_pubblicazione: Data e ora di pubblicazione, impostate dal
            database all'inserimento.
        utente: Autore del post.
        videogioco: Gioco del post.
        cattura: Immagine del post.
        preferiti: Salvataggi del post tra i preferiti degli utenti.
        badge: Badge assegnati in relazione a questo post.
        ticket: Ticket di moderazione aperti su questo post.
        segnalazioni: Segnalazioni fatte dagli utenti su questo post.

    Le relazioni `preferiti`, `badge`, `ticket` e `segnalazioni` hanno
    `cascade="all, delete-orphan"` e `passive_deletes=True`: cancellando il
    post spariscono anche questi elementi, e la cancellazione la esegue il
    database con `ON DELETE CASCADE`.
    """

    __tablename__ = "post"

    id: Mapped[int] = mapped_column(BigInteger, Identity(always=True), primary_key=True)

    # post dipende dall'utente che pubblica
    utente_id: Mapped[int] = mapped_column(
        BigInteger,
        ForeignKey("utente.account_id", ondelete="CASCADE"),
        nullable=False,
    )
    videogioco_id: Mapped[int] = mapped_column(
        BigInteger,
        ForeignKey("videogioco.igdb_id"),
        nullable=False,
    )
    cattura_id: Mapped[int] = mapped_column(
        BigInteger,
        ForeignKey("cattura.id"),
        nullable=False,
        unique=True,
    )
    descrizione: Mapped[str | None] = mapped_column(Text, nullable=True)

    data_pubblicazione: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )

    utente: Mapped[Utente] = relationship(back_populates="post")
    videogioco: Mapped[Videogioco] = relationship(back_populates="posts")
    cattura: Mapped[Cattura] = relationship(back_populates="post")

    # elementi che dipengono dal post

    preferiti: Mapped[list[Preferito]] = relationship(
        back_populates="post",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )
    badge: Mapped[list[Badge]] = relationship(
        back_populates="post",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )
    ticket: Mapped[list[Ticket]] = relationship(
        back_populates="post",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )
    segnalazioni: Mapped[list[Segnalazione]] = relationship(
        back_populates="post",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )


class Preferito(Base):
    """Post salvato tra i preferiti da un utente.

    È la tabella di associazione tra `Utente` e `Post` (relazione molti-a-
    molti). Ha un modello a sé, e non una semplice tabella di collegamento,
    perché oltre alle due chiavi contiene anche la data del salvataggio.

    La chiave primaria è composta da `(utente_id, post_id)`: lo stesso
    utente non può salvare due volte lo stesso post.

    Attributes:
        utente_id: Utente che ha salvato il post. Cancellando l'utente
            spariscono i suoi preferiti (`ON DELETE CASCADE`).
        post_id: Post salvato. Cancellando il post spariscono i preferiti
            che lo riguardano (`ON DELETE CASCADE`).
        data_salvataggio: Data e ora del salvataggio, impostate dal
            database all'inserimento.
        utente: Utente che ha salvato il post.
        post: Post salvato.
    """

    __tablename__ = "preferito"

    utente_id: Mapped[int] = mapped_column(
        BigInteger,
        ForeignKey("utente.account_id", ondelete="CASCADE"),
        primary_key=True,
    )
    post_id: Mapped[int] = mapped_column(
        BigInteger,
        ForeignKey("post.id", ondelete="CASCADE"),
        primary_key=True,
    )
    data_salvataggio: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )

    utente: Mapped[Utente] = relationship(back_populates="preferiti")
    post: Mapped[Post] = relationship(back_populates="preferiti")


class Badge(Base):
    """Badge, cioè un riconoscimento assegnato a un utente per un suo post.

    Ogni badge è legato sia all'utente che lo riceve sia al post per cui è
    stato assegnato. Contiene i dati da mostrare (nome, descrizione, icona).

    Attributes:
        id: Identificativo, generato sempre dal database.
        utente_id: Utente a cui è assegnato il badge. Cancellando l'utente
            spariscono i suoi badge (`ON DELETE CASCADE`).
        post_id: Post in relazione al quale è stato assegnato. Cancellando
            il post spariscono i badge collegati (`ON DELETE CASCADE`).
        nome: Nome del badge (massimo 100 caratteri).
        descrizione: Spiegazione del badge, facoltativa.
        icona: URL o percorso dell'immagine del badge, facoltativo.
        utente: Utente che ha ricevuto il badge.
        post: Post per cui è stato assegnato.
    """

    __tablename__ = "badge"

    id: Mapped[int] = mapped_column(BigInteger, Identity(always=True), primary_key=True)
    utente_id: Mapped[int] = mapped_column(
        BigInteger,
        ForeignKey("utente.account_id", ondelete="CASCADE"),
        nullable=False,
    )
    post_id: Mapped[int] = mapped_column(
        BigInteger,
        ForeignKey("post.id", ondelete="CASCADE"),
        nullable=False,
    )
    nome: Mapped[str] = mapped_column(String(100), nullable=False)
    descrizione: Mapped[str | None] = mapped_column(Text, nullable=True)
    # url o percorso
    icona: Mapped[str | None] = mapped_column(Text, nullable=True)

    utente: Mapped[Utente] = relationship(back_populates="badge")
    post: Mapped[Post] = relationship(back_populates="badge")


class Ticket(Base):
    """Pratica di moderazione aperta su un post.

    Raggruppa le segnalazioni fatte dagli utenti su uno stesso post e viene
    presa in carico da un amministratore, che può chiuderla con o senza un
    provvedimento disciplinare.

    Attributes:
        id: Identificativo, generato sempre dal database.
        post_id: Post oggetto del ticket. Cancellando il post spariscono i
            suoi ticket (`ON DELETE CASCADE`).
        admin_id: Amministratore che ha preso in carico il ticket. `None`
            finché non viene assegnato; torna a `None` se l'amministratore
            viene cancellato (`ON DELETE SET NULL`).
        data_creazione: Data e ora di creazione, impostate dal database.
        stato: Stato del ticket (`APERTO` o `CHIUSO`). Ogni ticket nasce
            `APERTO`.
        post: Post oggetto del ticket.
        admin: Amministratore assegnato, oppure `None`.
        segnalazioni: Segnalazioni raggruppate in questo ticket.
        provvedimento: Provvedimento disciplinare nato dal ticket, oppure
            `None` se non ce n'è.

    Le relazioni `segnalazioni` e `provvedimento` non hanno cascade:
        - cancellando il ticket, le segnalazioni restano e il loro
          `ticket_id` torna a `None` (`ON DELETE SET NULL`);
        - un ticket che ha generato un provvedimento non si può cancellare,
          perché `provvedimento_disciplinare.ticket_id` non ha `ON DELETE`.
    """

    __tablename__ = "ticket"

    id: Mapped[int] = mapped_column(BigInteger, Identity(always=True), primary_key=True)

    post_id: Mapped[int] = mapped_column(
        BigInteger,
        ForeignKey("post.id", ondelete="CASCADE"),
        nullable=False,
    )
    # assegnato quando viene preso in carico
    admin_id: Mapped[int | None] = mapped_column(
        BigInteger,
        ForeignKey("amministratore.account_id", ondelete="SET NULL"),
        nullable=True,
    )
    data_creazione: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )
    stato: Mapped[StatoTicket] = mapped_column(
        stato_ticket_enum,
        nullable=False,
        default=StatoTicket.APERTO,
        server_default=text("'APERTO'"),
    )

    post: Mapped[Post] = relationship(back_populates="ticket")
    admin: Mapped[Amministratore | None] = relationship(back_populates="ticket")
    segnalazioni: Mapped[list[Segnalazione]] = relationship(back_populates="ticket")
    provvedimento: Mapped[ProvvedimentoDisciplinare | None] = relationship(back_populates="ticket")


class Segnalazione(Base):
    """Segnalazione di un post fatta da un utente.

    È il punto di partenza della moderazione: un utente segnala un post che
    ritiene inappropriato, spiegandone il motivo. Più segnalazioni sullo
    stesso post possono essere raggruppate in un unico `Ticket`, che un
    amministratore prende in carico.

    Attributes:
        id: Identificativo, generato sempre dal database.
        utente_id: Utente che ha fatto la segnalazione. Cancellando
            l'utente spariscono le sue segnalazioni (`ON DELETE CASCADE`).
        post_id: Post segnalato. Cancellando il post spariscono le
            segnalazioni che lo riguardano (`ON DELETE CASCADE`).
        ticket_id: Ticket in cui la segnalazione è stata raggruppata.
            `None` finché non è stata presa in esame; torna a `None` se il
            ticket viene cancellato (`ON DELETE SET NULL`).
        data_segnalazione: Data e ora della segnalazione, impostate dal
            database.
        motivazione: Testo con cui l'utente spiega perché segnala il post.
        utente: Utente che ha segnalato.
        post: Post segnalato.
        ticket: Ticket collegato, oppure `None`.
    """

    __tablename__ = "segnalazione"

    id: Mapped[int] = mapped_column(BigInteger, Identity(always=True), primary_key=True)

    # id dell'utente di chi segnala
    utente_id: Mapped[int] = mapped_column(
        BigInteger,
        ForeignKey("utente.account_id", ondelete="CASCADE"),
        nullable=False,
    )
    post_id: Mapped[int] = mapped_column(
        BigInteger,
        ForeignKey("post.id", ondelete="CASCADE"),
        nullable=False,
    )
    # null finche' non e' presa in esame
    ticket_id: Mapped[int | None] = mapped_column(
        BigInteger,
        ForeignKey("ticket.id", ondelete="SET NULL"),
        nullable=True,
    )
    data_segnalazione: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )

    motivazione: Mapped[str] = mapped_column(Text, nullable=False)

    utente: Mapped[Utente] = relationship(back_populates="segnalazioni")
    post: Mapped[Post] = relationship(back_populates="segnalazioni")
    ticket: Mapped[Ticket | None] = relationship(back_populates="segnalazioni")


class ProvvedimentoDisciplinare(Base):
    """Sanzione data a un utente da un amministratore, a seguito di un ticket.

    Chiude il percorso di moderazione: un utente segnala un post, la
    segnalazione confluisce in un `Ticket`, e l'amministratore che lo gestisce
    può emettere un provvedimento contro l'autore.

    Vincoli:
        - `durata` deve essere maggiore di zero (`ck_prov_durata`).
        - `ticket_id` è unico: un ticket genera al massimo un provvedimento.

    Attributes:
        id: Identificativo, generato sempre dal database.
        ticket_id: Ticket da cui nasce il provvedimento. Non ha `ON
            DELETE`: finché esiste il provvedimento il ticket non si può
            cancellare, così lo storico resta protetto.
        admin_id: Amministratore che ha emesso il provvedimento
            (`ON DELETE RESTRICT`): non si può cancellare un amministratore
            che ne ha emessi.
        utente_id: Utente sanzionato. Cancellando l'utente spariscono i
            suoi provvedimenti (`ON DELETE CASCADE`).
        tipo: Tipo di sanzione (`SOSPENSIONE`, `BAN` o `SHADOW_BAN`).
        durata: Durata della sanzione, come intervallo di tempo.
        motivazione: Testo con cui l'amministratore spiega la decisione.
        data_provvedimento: Data e ora di emissione, impostate dal database.
        ticket: Ticket di origine.
        admin: Amministratore che ha emesso il provvedimento.
        utente: Utente che ha ricevuto il provvedimento.
    """

    __tablename__ = "provvedimento_disciplinare"

    __table_args__ = (CheckConstraint("durata > INTERVAL '0'", name="ck_prov_durata"),)

    id: Mapped[int] = mapped_column(BigInteger, Identity(always=True), primary_key=True)
    ticket_id: Mapped[int] = mapped_column(
        BigInteger,
        ForeignKey("ticket.id"),
        nullable=False,
        unique=True,  # un ticket massimo un provvedimento
    )
    admin_id: Mapped[int] = mapped_column(
        BigInteger,
        ForeignKey("amministratore.account_id", ondelete="RESTRICT"),
        nullable=False,
    )
    utente_id: Mapped[int] = mapped_column(
        BigInteger,
        ForeignKey("utente.account_id", ondelete="CASCADE"),
        nullable=False,
    )

    tipo: Mapped[TipoProvvedimento] = mapped_column(tipo_provvedimento_enum, nullable=False)

    durata: Mapped[timedelta] = mapped_column(Interval, nullable=False)

    motivazione: Mapped[str] = mapped_column(Text, nullable=False)

    data_provvedimento: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )

    ticket: Mapped[Ticket] = relationship(back_populates="provvedimento")
    admin: Mapped[Amministratore] = relationship(back_populates="provvedimenti")
    utente: Mapped[Utente] = relationship(back_populates="provvedimenti")


class Sessione(Base):
    """Sessione di login di un account, aperta da web o da client desktop.

    Ogni volta che un utente accede si crea una riga. Un account può avere
    più sessioni contemporanee (per esempio una sul web e una sul desktop).
    Una sessione è valida finché non è scaduta e non è stata revocata.

    Il token di sessione non è salvato in chiaro: la chiave primaria è il
    suo hash (SHA-256, 64 caratteri in esadecimale), così chi legge il
    database non può usare i token per entrare. Per cercare una sessione si
    calcola l'hash del token ricevuto e lo si confronta con questa colonna
    (vedi `hash_session_token`).

    Vincoli:
        - `client` può valere solo `'web'` o `'desktop'`
          (`ck_sessione_client`).

    Attributes:
        token_hash: Hash del token di sessione, chiave primaria.
        account_id: Account proprietario della sessione. Cancellando
            l'account spariscono le sue sessioni (`ON DELETE CASCADE`).
        client: Tipo di client da cui è stata aperta la sessione, `web` o
            `desktop`. Di default `web`.
        created_at: Data e ora di apertura, impostate dal database.
        expires_at: Data e ora di scadenza, da impostare all'apertura.
        revoked_at: `None` finché la sessione non è stata revocata;
            altrimenti la data e ora del logout o della revoca manuale.
        account: Account proprietario della sessione.
    """

    __tablename__ = "sessione"
    # sessione puo' essere solo sul web o sul client desktop
    __table_args__ = (CheckConstraint("client IN ('web', 'desktop')", name="ck_sessione_client"),)

    token_hash: Mapped[str] = mapped_column(String(64), primary_key=True)

    # account della sessione
    account_id: Mapped[int] = mapped_column(
        BigInteger,
        ForeignKey("account.id", ondelete="CASCADE"),
        nullable=False,
    )

    # tipo di client e' stato aperta la sessione
    client: Mapped[str] = mapped_column(
        String(16),
        nullable=False,
        default="web",
        server_default=text("'web'"),
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )

    # scadenza sessione da imposta all'apertura
    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)

    # null sessione non revocata; altri valori logout/revoca manuale
    revoked_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    account: Mapped[Account] = relationship(back_populates="sessioni")


Index("ux_account_email", func.lower(Account.email), unique=True)
Index("ux_utente_nickname", func.lower(Utente.nickname), unique=True)
Index("ix_cattura", Cattura.id)
Index("ix_post_utente", Post.utente_id, Post.data_pubblicazione.desc())
Index("ix_post_pagina", Post.videogioco_id, Post.data_pubblicazione.desc())
Index("ix_preferito_post", Preferito.post_id)
Index("ix_badge_utente", Badge.utente_id)
Index("ix_badge_post", Badge.post_id)
Index("ix_ticket_post", Ticket.post_id)
Index("ix_ticket_admin", Ticket.admin_id)
Index("ix_segn_utente", Segnalazione.utente_id)
Index("ix_segn_post", Segnalazione.post_id)
Index("ix_segn_ticket", Segnalazione.ticket_id)
Index("ix_prov_utente", ProvvedimentoDisciplinare.utente_id)
Index("ix_prov_admin", ProvvedimentoDisciplinare.admin_id)
Index("ix_sessione_account", Sessione.account_id)
Index("ix_sessione_expires", Sessione.expires_at)
