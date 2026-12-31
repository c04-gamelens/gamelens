BEGIN;

-- ---------------------------------------------------------------------
-- TIPI ENUMERATI
-- ---------------------------------------------------------------------
CREATE TYPE tipo_account        AS ENUM ('UTENTE', 'AMMINISTRATORE');
CREATE TYPE stato_account       AS ENUM ('ATTIVO', 'SOSPESO', 'SHADOW_BAN');
CREATE TYPE tipo_provvedimento  AS ENUM ('SOSPENSIONE', 'BAN', 'SHADOW_BAN');
CREATE TYPE stato_ticket        AS ENUM ('APERTO', 'CHIUSO');
CREATE TYPE formato_immagine    AS ENUM ('PNG', 'JPG', 'WEBP');
-- CREATE TYPE motivazione_segnalazione      AS ENUM (da definire la lista delle motivazioni);

-- ---------------------------------------------------------------------
-- ACCOUNT  (superclasse)  ->  UTENTE / AMMINISTRATORE (sottoclassi)
-- Pattern "class table inheritance": la coppia (id, tipo) e' referenziata
-- dalle sottotabelle, cosi' un account non puo' essere sia Utente sia Admin.
-- ---------------------------------------------------------------------
CREATE TABLE account (
    id             BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    email          VARCHAR(255)  NOT NULL,
    tipo           tipo_account  NOT NULL,
    CONSTRAINT uq_account_id_tipo UNIQUE (id, tipo),
    CONSTRAINT ck_account_email   CHECK (position('@' IN email) > 1)
);
CREATE UNIQUE INDEX ux_account_email ON account (lower(email));

CREATE TABLE utente (
    account_id     BIGINT        PRIMARY KEY,
    tipo           tipo_account  NOT NULL DEFAULT 'UTENTE',
    nickname       VARCHAR(30)   NOT NULL,
    biografia      TEXT,
    avatar         TEXT,                              -- URL / path immagine
    stato_account  stato_account NOT NULL DEFAULT 'ATTIVO',
    CONSTRAINT ck_utente_tipo CHECK (tipo = 'UTENTE'),
    CONSTRAINT fk_utente_account FOREIGN KEY (account_id, tipo)
        REFERENCES account (id, tipo) ON DELETE CASCADE
);
CREATE UNIQUE INDEX ux_utente_nickname ON utente (lower(nickname));

CREATE TABLE amministratore (
    account_id     BIGINT        PRIMARY KEY,
    tipo           tipo_account  NOT NULL DEFAULT 'AMMINISTRATORE',
    CONSTRAINT ck_admin_tipo CHECK (tipo = 'AMMINISTRATORE'),
    CONSTRAINT fk_admin_account FOREIGN KEY (account_id, tipo)
        REFERENCES account (id, tipo) ON DELETE CASCADE
);

-- ---------------------------------------------------------------------
-- VIDEOGIOCO / PAGINA VIDEOGIOCO   (1 - 1)
-- ---------------------------------------------------------------------
CREATE TABLE videogioco (
    igdb_id     BIGINT       PRIMARY KEY,                 -- games.id su IGDB (chiave di sincronizzazione)
    nome        VARCHAR(200) NOT NULL,                    -- cache di games.name
    executables TEXT[]       NOT NULL DEFAULT '{}',       -- dato locale (rilevamento del client), non da IGDB
    cover       VARCHAR(100)                              -- IGDB: cover.image_id
);

-- ---------------------------------------------------------------------
-- CATTURA/AVATAR
-- ---------------------------------------------------------------------
CREATE TABLE cattura (
    id                    BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    formato_immagine      formato_immagine  NOT NULL,                 -- Cloudinary: format (png, jpg, webp)
    dimensione            BIGINT            NOT NULL CHECK (dimensione > 0),  -- Cloudinary: bytes
    cloudinary_public_id  VARCHAR(255)      NOT NULL UNIQUE,          -- Cloudinary: public_id (percorsofile)
    cloudinary_url        TEXT              NOT NULL                  -- Cloudinary: secure_url
    url_miniatura         TEXT                  NULL                  -- url miniatura
    altezza_immagine      INT               NOT NULL CHECK (dimensione > 0),  -- Cloudinary: height
    larghezza_immagine    INT               NOT NULL CHECK (dimensione > 0),  -- Cloudinary: witdh
);
CREATE INDEX ix_cattura ON cattura (id);

-- ---------------------------------------------------------------------
-- POST
-- ---------------------------------------------------------------------
CREATE TABLE post (
    id                 BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    utente_id          BIGINT           NOT NULL
                       REFERENCES utente (account_id) ON DELETE CASCADE,
    videogioco_id      BIGINT           NOT NULL
                       REFERENCES videogioco (igdb_id),
    cattura_id         BIGINT           NOT NULL UNIQUE
                       REFERENCES cattura (id),            -- NO ACTION: controllato a fine statement
    descrizione        TEXT,
    data_pubblicazione TIMESTAMPTZ      NOT NULL DEFAULT now()
);
CREATE INDEX ix_post_utente ON post (utente_id, data_pubblicazione DESC);
CREATE INDEX ix_post_pagina ON post (videogioco_id, data_pubblicazione DESC);

-- ---------------------------------------------------------------------
-- PREFERITO  (Utente N - M Post)
-- ---------------------------------------------------------------------
CREATE TABLE preferito (
    utente_id        BIGINT      NOT NULL REFERENCES utente (account_id) ON DELETE CASCADE,
    post_id          BIGINT      NOT NULL REFERENCES post (id)           ON DELETE CASCADE,
    data_salvataggio TIMESTAMPTZ NOT NULL DEFAULT now(),
    PRIMARY KEY (utente_id, post_id)
);
CREATE INDEX ix_preferito_post ON preferito (post_id);

-- ---------------------------------------------------------------------
-- BADGE  (assegnato da un Utente a un Post, come da diagramma)
-- ---------------------------------------------------------------------
CREATE TABLE badge (
    id           BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    utente_id    BIGINT       NOT NULL REFERENCES utente (account_id) ON DELETE CASCADE,
    post_id      BIGINT       NOT NULL REFERENCES post (id)           ON DELETE CASCADE,
    nome         VARCHAR(100) NOT NULL,
    descrizione  TEXT,
    icona        TEXT
);
CREATE INDEX ix_badge_utente ON badge (utente_id);
CREATE INDEX ix_badge_post   ON badge (post_id);

-- ---------------------------------------------------------------------
-- TICKET
-- ---------------------------------------------------------------------
CREATE TABLE ticket (
    id             BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    post_id        BIGINT        NOT NULL REFERENCES post (id) ON DELETE CASCADE,
    admin_id       BIGINT        REFERENCES amministratore (account_id) ON DELETE SET NULL,
    data_creazione TIMESTAMPTZ   NOT NULL DEFAULT now(),
    stato          stato_ticket  NOT NULL DEFAULT 'APERTO'
);
CREATE INDEX ix_ticket_post  ON ticket (post_id);
CREATE INDEX ix_ticket_admin ON ticket (admin_id);

-- ---------------------------------------------------------------------
-- SEGNALAZIONE  (Utente segnala un Post; 0..1 Ticket, un Ticket ne contiene 1..*)
-- ---------------------------------------------------------------------
CREATE TABLE segnalazione (
    id                 BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    utente_id          BIGINT      NOT NULL REFERENCES utente (account_id) ON DELETE CASCADE,
    post_id            BIGINT      NOT NULL REFERENCES post (id)           ON DELETE CASCADE,
    ticket_id          BIGINT      REFERENCES ticket (id) ON DELETE SET NULL,
    data_segnalazione  TIMESTAMPTZ NOT NULL DEFAULT now(),
    motivazione        TEXT        NOT NULL
);
CREATE INDEX ix_segn_utente ON segnalazione (utente_id);
CREATE INDEX ix_segn_post   ON segnalazione (post_id);
CREATE INDEX ix_segn_ticket ON segnalazione (ticket_id);

-- ---------------------------------------------------------------------
-- PROVVEDIMENTO DISCIPLINARE
-- Emesso da 1 Admin, ricevuto da 1 Utente (composizione), originato da 1 Ticket
-- ---------------------------------------------------------------------
CREATE TABLE provvedimento_disciplinare (
    id                 BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    ticket_id          BIGINT              NOT NULL UNIQUE
                       REFERENCES ticket (id),            -- NO ACTION: storico protetto
    admin_id           BIGINT              NOT NULL
                       REFERENCES amministratore (account_id) ON DELETE RESTRICT,
    utente_id          BIGINT              NOT NULL
                       REFERENCES utente (account_id) ON DELETE CASCADE,
    tipo               tipo_provvedimento  NOT NULL,
    durata             INTERVAL            NOT NULL,
    motivazione        TEXT                NOT NULL,
    data_provvedimento TIMESTAMPTZ         NOT NULL DEFAULT now(),
    CONSTRAINT ck_prov_durata CHECK (durata > INTERVAL '0')
);
CREATE INDEX ix_prov_utente ON provvedimento_disciplinare (utente_id);
CREATE INDEX ix_prov_admin  ON provvedimento_disciplinare (admin_id);

-- ---------------------------------------------------------------------
-- SESSIONE  (cookie gamelens_session / client web e desktop)
-- ---------------------------------------------------------------------
CREATE TABLE sessione (
    token_hash  VARCHAR(64)  PRIMARY KEY,  -- SHA-256 hex del cookie gamelens_session
    account_id  BIGINT       NOT NULL
                REFERENCES account (id) ON DELETE CASCADE,
    client      VARCHAR(16)  NOT NULL DEFAULT 'web',
    created_at  TIMESTAMPTZ  NOT NULL DEFAULT now(),
    expires_at  TIMESTAMPTZ  NOT NULL,
    revoked_at  TIMESTAMPTZ,
    CONSTRAINT ck_sessione_client CHECK (client IN ('web', 'desktop'))
);
CREATE INDEX ix_sessione_account ON sessione (account_id);
CREATE INDEX ix_sessione_expires ON sessione (expires_at);

COMMIT;
