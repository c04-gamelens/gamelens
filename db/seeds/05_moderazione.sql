-- Seed DEV 05: ticket, segnalazioni, provvedimenti disciplinari
-- Scenari coperti: ticket chiusi con sanzione, ticket aperto assegnato,
-- ticket aperto non assegnato, segnalazione non ancora in un ticket.
BEGIN;

-- Ticket (uno per post al massimo, nei dati di test)
INSERT INTO ticket (post_id, admin_id, data_creazione, stato)
SELECT p.id, ad.account_id, now() - d.fa, d.stato::stato_ticket
FROM (VALUES
    ('gamelens/dev/cattura_09', 'admin1@gamelens.dev', interval '6 days',  'CHIUSO'),
    ('gamelens/dev/cattura_10', 'admin1@gamelens.dev', interval '5 days',  'CHIUSO'),
    ('gamelens/dev/cattura_12', 'admin2@gamelens.dev', interval '1 day',   'APERTO'),
    ('gamelens/dev/cattura_05', NULL,                  interval '2 days',  'APERTO')
) AS d(public_id, admin_email, fa, stato)
JOIN cattura c ON c.cloudinary_public_id = d.public_id
JOIN post    p ON p.cattura_id = c.id
LEFT JOIN account ac ON lower(ac.email) = lower(d.admin_email)
LEFT JOIN amministratore ad ON ad.account_id = ac.id
WHERE NOT EXISTS (SELECT 1 FROM ticket t WHERE t.post_id = p.id);

-- Segnalazioni: il ticket e' quello del post (NULL se il post non ha ticket)
INSERT INTO segnalazione (utente_id, post_id, ticket_id, data_segnalazione, motivazione)
SELECT u.account_id, p.id,
       (SELECT t.id FROM ticket t WHERE t.post_id = p.id ORDER BY t.id LIMIT 1),
       now() - d.fa, d.motivazione
FROM (VALUES
    ('mario_rossi',    'gamelens/dev/cattura_09', interval '6 days',  'Contenuto offensivo.'),
    ('giulia_bianchi', 'gamelens/dev/cattura_09', interval '6 days',  'Linguaggio inappropriato nella descrizione.'),
    ('luca_verdi',     'gamelens/dev/cattura_10', interval '5 days',  'Spam pubblicitario.'),
    ('sara_neri',      'gamelens/dev/cattura_10', interval '5 days',  'Link sospetto nella descrizione.'),
    ('luca_verdi',     'gamelens/dev/cattura_12', interval '1 day',   'Possibile spoiler non segnalato.'),
    ('sara_neri',      'gamelens/dev/cattura_05', interval '2 days',  'Screenshot ritoccato, non e'' una cattura reale.'),
    ('troll_dave',     'gamelens/dev/cattura_07', interval '12 hours','Segnalazione ritorsiva (non ancora in un ticket).')
) AS d(nickname, public_id, fa, motivazione)
JOIN utente  u ON lower(u.nickname) = d.nickname
JOIN cattura c ON c.cloudinary_public_id = d.public_id
JOIN post    p ON p.cattura_id = c.id
WHERE NOT EXISTS (
    SELECT 1 FROM segnalazione s
    WHERE s.utente_id = u.account_id AND s.post_id = p.id AND s.motivazione = d.motivazione
);

-- Provvedimenti: admin e utente derivano dal ticket e dal post
INSERT INTO provvedimento_disciplinare
       (ticket_id, admin_id, utente_id, tipo, durata, motivazione, data_provvedimento)
SELECT t.id, t.admin_id, p.utente_id, d.tipo::tipo_provvedimento, d.durata, d.motivazione, now() - d.fa
FROM (VALUES
    ('gamelens/dev/cattura_09', 'SHADOW_BAN',  interval '30 days', 'Contenuti offensivi ripetuti.',   interval '5 days'),
    ('gamelens/dev/cattura_10', 'SOSPENSIONE', interval '7 days',  'Spam e link pubblicitari.',       interval '4 days')
) AS d(public_id, tipo, durata, motivazione, fa)
JOIN cattura c ON c.cloudinary_public_id = d.public_id
JOIN post    p ON p.cattura_id = c.id
JOIN ticket  t ON t.post_id = p.id
WHERE t.admin_id IS NOT NULL
ON CONFLICT DO NOTHING;

COMMIT;
