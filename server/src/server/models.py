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
    UTENTE = "UTENTE"
    AMMINISTRATORE = "AMMINISTRATORE"


class StatoAccount(enum.StrEnum):
    ATTIVO = "ATTIVO"
    SOSPESO = "SOSPESO"
    SHADOW_BAN = "SHADOW_BAN"


class TipoProvvedimento(enum.StrEnum):
    SOSPENSIONE = "SOSPENSIONE"
    BAN = "BAN"
    SHADOW_BAN = "SHADOW_BAN"


class StatoTicket(enum.StrEnum):
    APERTO = "APERTO"
    CHIUSO = "CHIUSO"


class FormatoImmagine(enum.StrEnum):
    PNG = "PNG"
    JPG = "JPG"
    WEBP = "WEBP"


tipo_account_enum = Enum(TipoAccount, name="tipo_account")
stato_account_enum = Enum(StatoAccount, name="stato_account")
tipo_provvedimento_enum = Enum(TipoProvvedimento, name="tipo_provvedimento")
stato_ticket_enum = Enum(StatoTicket, name="stato_ticket")
formato_immagine_enum = Enum(FormatoImmagine, name="formato_immagine")


class Account(Base):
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
    __tablename__ = "cattura"
    __table_args__ = (CheckConstraint("dimensione > 0", name="ck_cattura_dimensione"),)

    id: Mapped[int] = mapped_column(BigInteger, Identity(always=True), primary_key=True)
    formato_immagine: Mapped[FormatoImmagine] = mapped_column(formato_immagine_enum, nullable=False)
    # dimensione in byte
    dimensione: Mapped[int] = mapped_column(BigInteger, nullable=False)
    cloudinary_public_id: Mapped[str] = mapped_column(String(255), nullable=False, unique=True)
    cloudinary_url: Mapped[str] = mapped_column(Text, nullable=False)

    post: Mapped[Post | None] = relationship(back_populates="cattura")


class Post(Base):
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
