-- Seed DEV 04: post, preferiti, badge
-- I post si agganciano alle catture tramite cloudinary_public_id (chiave naturale).
BEGIN;

INSERT INTO post (utente_id, videogioco_id, cattura_id, descrizione, data_pubblicazione)
SELECT u.account_id, d.igdb_id, c.id, d.descrizione, now() - d.fa
FROM (VALUES
    ('mario_rossi',    1942,   'gamelens/dev/cattura_01', 'Tramonto sulle paludi di Velen.',                   interval '20 days'),
    ('mario_rossi',    119133, 'gamelens/dev/cattura_02', 'Primo incontro con Margit, ci ho messo 2 ore.',     interval '18 days'),
    ('giulia_bianchi', 14593,  'gamelens/dev/cattura_03', 'Città delle Lacrime, atmosfera incredibile.',      interval '16 days'),
    ('giulia_bianchi', 113112,  'gamelens/dev/cattura_04', 'Run perfetta contro Megera.',                      interval '14 days'),
    ('luca_verdi',     1877,   'gamelens/dev/cattura_05', 'Night City al neon, photo mode al massimo.',       interval '12 days'),
    ('luca_verdi',     121,    'gamelens/dev/cattura_06', 'Castello medievale costruito in 3 settimane.',     interval '10 days'),
    ('sara_neri',      17000,  'gamelens/dev/cattura_07', 'La mia fattoria in primavera.',                    interval '9 days'),
    ('sara_neri',      72,     'gamelens/dev/cattura_08', 'Camera test 14: soluzione trovata!',               interval '8 days'),
    ('troll_dave',     119133, 'gamelens/dev/cattura_09', '[DATI DI TEST] Post con contenuto offensivo.',     interval '7 days'),
    ('spam_bot99',     121,    'gamelens/dev/cattura_10', '[DATI DI TEST] Spam: compra follower su ...',      interval '6 days'),
    ('mario_rossi',    1877,   'gamelens/dev/cattura_11', 'Viaggio in moto nelle Badlands.',                  interval '3 days'),
    ('giulia_bianchi', 119133, 'gamelens/dev/cattura_12', 'Boss finale sconfitto al primo tentativo (quasi).', interval '1 day')
) AS d(nickname, igdb_id, public_id, descrizione, fa)
JOIN utente  u ON lower(u.nickname) = d.nickname
JOIN cattura c ON c.cloudinary_public_id = d.public_id
ON CONFLICT DO NOTHING;

INSERT INTO preferito (utente_id, post_id, data_salvataggio)
SELECT u.account_id, p.id, now() - d.fa
FROM (VALUES
    ('mario_rossi',    'gamelens/dev/cattura_03', interval '15 days'),
    ('mario_rossi',    'gamelens/dev/cattura_04', interval '13 days'),
    ('mario_rossi',    'gamelens/dev/cattura_07', interval '8 days'),
    ('giulia_bianchi', 'gamelens/dev/cattura_01', interval '19 days'),
    ('giulia_bianchi', 'gamelens/dev/cattura_05', interval '11 days'),
    ('giulia_bianchi', 'gamelens/dev/cattura_08', interval '7 days'),
    ('luca_verdi',     'gamelens/dev/cattura_02', interval '17 days'),
    ('luca_verdi',     'gamelens/dev/cattura_12', interval '1 day'),
    ('sara_neri',      'gamelens/dev/cattura_01', interval '18 days'),
    ('sara_neri',      'gamelens/dev/cattura_03', interval '15 days'),
    ('sara_neri',      'gamelens/dev/cattura_06', interval '9 days')
) AS d(nickname, public_id, fa)
JOIN utente  u ON lower(u.nickname) = d.nickname
JOIN cattura c ON c.cloudinary_public_id = d.public_id
JOIN post    p ON p.cattura_id = c.id
ON CONFLICT DO NOTHING;

INSERT INTO badge (utente_id, post_id, nome, descrizione, icona)
SELECT u.account_id, p.id, d.nome, d.descrizione, d.icona
FROM (VALUES
    ('luca_verdi',     'gamelens/dev/cattura_01', 'Scatto epico',        'Assegnato agli screenshot più spettacolari.', 'badge_epic.svg'),
    ('sara_neri',      'gamelens/dev/cattura_03', 'Paesaggio da sogno',  'Per le inquadrature panoramiche.',            'badge_landscape.svg'),
    ('mario_rossi',    'gamelens/dev/cattura_04', 'Colpo di classe',     'Per le imprese di abilità.',                  'badge_skill.svg'),
    ('giulia_bianchi', 'gamelens/dev/cattura_05', 'Neon perfetto',       'Per le scene notturne più suggestive.',       'badge_neon.svg'),
    ('mario_rossi',    'gamelens/dev/cattura_07', 'Relax totale',        'Per i giochi più rilassanti.',                'badge_chill.svg'),
    ('luca_verdi',     'gamelens/dev/cattura_08', 'Mente brillante',     'Per le soluzioni ai rompicapi.',              'badge_puzzle.svg')
) AS d(nickname, public_id, nome, descrizione, icona)
JOIN utente  u ON lower(u.nickname) = d.nickname
JOIN cattura c ON c.cloudinary_public_id = d.public_id
JOIN post    p ON p.cattura_id = c.id
WHERE NOT EXISTS (
    SELECT 1 FROM badge b
    WHERE b.utente_id = u.account_id AND b.post_id = p.id AND b.nome = d.nome
);

COMMIT;
