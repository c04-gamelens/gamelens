-- Seed DEV 03: catture (riferimenti Cloudinary fittizi: cloud name "gamelens-dev")
-- Le catture 13 e 14 non sono pubblicate in nessun post (cattura 0..1 post).
BEGIN;

INSERT INTO cattura (formato_immagine, dimensione, cloudinary_public_id, cloudinary_url, altezza_immagine, larghezza_immagine) VALUES
    ('PNG', 2400000, 'gamelens/dev/cattura_01', 'https://res.cloudinary.com/gamelens-dev/image/upload/gamelens/dev/cattura_01.png',500,500),
    ('PNG', 3100000, 'gamelens/dev/cattura_02', 'https://res.cloudinary.com/gamelens-dev/image/upload/gamelens/dev/cattura_02.png',500,400),
    ('JPG', 850000, 'gamelens/dev/cattura_03', 'https://res.cloudinary.com/gamelens-dev/image/upload/gamelens/dev/cattura_03.jpg',330,400),
    ('WEBP', 640000, 'gamelens/dev/cattura_04', 'https://res.cloudinary.com/gamelens-dev/image/upload/gamelens/dev/cattura_04.webp',222,400),
    ('PNG', 2900000, 'gamelens/dev/cattura_05', 'https://res.cloudinary.com/gamelens-dev/image/upload/gamelens/dev/cattura_05.png',1920,1080),
    ('JPG', 910000, 'gamelens/dev/cattura_06', 'https://res.cloudinary.com/gamelens-dev/image/upload/gamelens/dev/cattura_06.jpg',1080,1920),
    ('WEBP', 520000, 'gamelens/dev/cattura_07', 'https://res.cloudinary.com/gamelens-dev/image/upload/gamelens/dev/cattura_07.webp',543,431),
    ('PNG', 1800000, 'gamelens/dev/cattura_08', 'https://res.cloudinary.com/gamelens-dev/image/upload/gamelens/dev/cattura_08.png',987,134),
    ('JPG', 700000, 'gamelens/dev/cattura_09', 'https://res.cloudinary.com/gamelens-dev/image/upload/gamelens/dev/cattura_09.jpg',1234,286),
    ('JPG', 430000, 'gamelens/dev/cattura_10', 'https://res.cloudinary.com/gamelens-dev/image/upload/gamelens/dev/cattura_10.jpg',1920,1081),
    ('PNG', 3300000, 'gamelens/dev/cattura_11', 'https://res.cloudinary.com/gamelens-dev/image/upload/gamelens/dev/cattura_11.png',542,456),
    ('WEBP', 780000, 'gamelens/dev/cattura_12', 'https://res.cloudinary.com/gamelens-dev/image/upload/gamelens/dev/cattura_12.webp',1234,143),
    ('PNG', 2100000, 'gamelens/dev/cattura_13', 'https://res.cloudinary.com/gamelens-dev/image/upload/gamelens/dev/cattura_13.png',1345,652),
    ('JPG', 990000, 'gamelens/dev/cattura_14', 'https://res.cloudinary.com/gamelens-dev/image/upload/gamelens/dev/cattura_14.jpg',1243,634)
ON CONFLICT DO NOTHING;

COMMIT;
