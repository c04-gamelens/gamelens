-- Seed DEV 03: catture (riferimenti Cloudinary fittizi: cloud name "gamelens-dev")
-- Le catture 13 e 14 non sono pubblicate in nessun post (cattura 0..1 post).
BEGIN;

INSERT INTO cattura (formato_immagine, dimensione, cloudinary_public_id, cloudinary_url) VALUES
    ('PNG', 2400000, 'gamelens/dev/cattura_01', 'https://res.cloudinary.com/gamelens-dev/image/upload/gamelens/dev/cattura_01.png'),
    ('PNG', 3100000, 'gamelens/dev/cattura_02', 'https://res.cloudinary.com/gamelens-dev/image/upload/gamelens/dev/cattura_02.png'),
    ('JPG', 850000, 'gamelens/dev/cattura_03', 'https://res.cloudinary.com/gamelens-dev/image/upload/gamelens/dev/cattura_03.jpg'),
    ('WEBP', 640000, 'gamelens/dev/cattura_04', 'https://res.cloudinary.com/gamelens-dev/image/upload/gamelens/dev/cattura_04.webp'),
    ('PNG', 2900000, 'gamelens/dev/cattura_05', 'https://res.cloudinary.com/gamelens-dev/image/upload/gamelens/dev/cattura_05.png'),
    ('JPG', 910000, 'gamelens/dev/cattura_06', 'https://res.cloudinary.com/gamelens-dev/image/upload/gamelens/dev/cattura_06.jpg'),
    ('WEBP', 520000, 'gamelens/dev/cattura_07', 'https://res.cloudinary.com/gamelens-dev/image/upload/gamelens/dev/cattura_07.webp'),
    ('PNG', 1800000, 'gamelens/dev/cattura_08', 'https://res.cloudinary.com/gamelens-dev/image/upload/gamelens/dev/cattura_08.png'),
    ('JPG', 700000, 'gamelens/dev/cattura_09', 'https://res.cloudinary.com/gamelens-dev/image/upload/gamelens/dev/cattura_09.jpg'),
    ('JPG', 430000, 'gamelens/dev/cattura_10', 'https://res.cloudinary.com/gamelens-dev/image/upload/gamelens/dev/cattura_10.jpg'),
    ('PNG', 3300000, 'gamelens/dev/cattura_11', 'https://res.cloudinary.com/gamelens-dev/image/upload/gamelens/dev/cattura_11.png'),
    ('WEBP', 780000, 'gamelens/dev/cattura_12', 'https://res.cloudinary.com/gamelens-dev/image/upload/gamelens/dev/cattura_12.webp'),
    ('PNG', 2100000, 'gamelens/dev/cattura_13', 'https://res.cloudinary.com/gamelens-dev/image/upload/gamelens/dev/cattura_13.png'),
    ('JPG', 990000, 'gamelens/dev/cattura_14', 'https://res.cloudinary.com/gamelens-dev/image/upload/gamelens/dev/cattura_14.jpg')
ON CONFLICT DO NOTHING;

COMMIT;
