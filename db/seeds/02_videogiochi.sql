-- Seed DEV 02: videogiochi (cache minima da IGDB)
-- ATTENZIONE: verifica gli igdb_id su IGDB; lo script di sincronizzazione li sovrascrive.
-- cover = NULL finche' non viene sincronizzato l'image_id da IGDB.
BEGIN;

INSERT INTO videogioco (igdb_id, nome, executables, cover) VALUES
    (1942,   'The Witcher 3: Wild Hunt', ARRAY['redprelauncher.exe'],                    NULL),
    (1877,   'Cyberpunk 2077',           ARRAY['Cyberpunk2077.exe'],                     NULL),
    (119133, 'Elden Ring',               ARRAY['eldenring.exe'],                         NULL),
    (14593,  'Hollow Knight',            ARRAY['hollow_knight.exe'],                     NULL),
    (113112, 'Hades',                    ARRAY['Hades.exe'],                             NULL),
    (121,    'Minecraft',                ARRAY['javaw.exe', 'Minecraft.Windows.exe'],    NULL),
    (17000,  'Stardew Valley',           ARRAY['Stardew Valley.exe'],                    NULL),
    (72,     'Portal 2',                 ARRAY['portal2.exe'],                           NULL)
ON CONFLICT DO NOTHING;

COMMIT;
