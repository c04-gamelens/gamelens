-- Seed DEV 01: account, utenti, amministratori
-- Password di sviluppo per TUTTI gli account: Password123!  (hash bcrypt, costo 12)
-- Idempotente: si puo' rilanciare senza errori.
BEGIN;

INSERT INTO account (email, password_hash, tipo) VALUES
    ('admin1@gamelens.dev','AMMINISTRATORE'),
    ('admin2@gamelens.dev','AMMINISTRATORE'),
    ('mario.rossi@example.com',  'UTENTE'),
    ('giulia.bianchi@example.com', 'UTENTE'),
    ('luca.verdi@example.com',  'UTENTE'),
    ('sara.neri@example.com',   'UTENTE'),
    ('troll.dave@example.com',  'UTENTE'),
    ('spam.bot99@example.com',  'UTENTE')
ON CONFLICT DO NOTHING;

INSERT INTO amministratore (account_id)
SELECT a.id FROM account a
WHERE a.tipo = 'AMMINISTRATORE'
ON CONFLICT DO NOTHING;

INSERT INTO utente (account_id, nickname, biografia, avatar, stato_account)
SELECT a.id, d.nickname, d.biografia, d.avatar, d.stato::stato_account
FROM (VALUES
    ('mario.rossi@example.com',    'mario_rossi',    'Amante degli RPG open world e dei tramonti virtuali.', 'https://res.cloudinary.com/gamelens-dev/image/upload/gamelens/dev/avatar_mario.png', 'ATTIVO'),
    ('giulia.bianchi@example.com', 'giulia_bianchi', 'Metroidvania e indie, sempre a caccia di segreti.',     'https://res.cloudinary.com/gamelens-dev/image/upload/gamelens/dev/avatar_giulia.png', 'ATTIVO'),
    ('luca.verdi@example.com',     'luca_verdi',     'Photo mode addicted.',                                   NULL, 'ATTIVO'),
    ('sara.neri@example.com',      'sara_neri',      'Giochi rilassanti e rompicapi.',                         NULL, 'ATTIVO'),
    ('troll.dave@example.com',     'troll_dave',     NULL,                                                     NULL, 'SHADOW_BAN'),
    ('spam.bot99@example.com',     'spam_bot99',     NULL,                                                     NULL, 'SOSPESO')
) AS d(email, nickname, biografia, avatar, stato)
JOIN account a ON lower(a.email) = lower(d.email)
ON CONFLICT DO NOTHING;

COMMIT;
