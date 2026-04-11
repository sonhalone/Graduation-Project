-- =============================================================
-- F1-Strategy-Sim — Reference Seed Data (2010–2025)
-- Constructors and drivers that have competed in F1 from 2010.
-- Run after tables.sql: psql -U postgres -d f1_strategy -f database/seed_data.sql
-- =============================================================

-- ---- Constructors -------------------------------------------
-- 'Unknown' is a reserved catch-all used by the fetch pipeline when a
-- constructor name cannot be resolved.  It must be seeded first so it
-- always gets a predictable low ID and is never created mid-sync with a
-- large sequence-gap ID.
INSERT INTO constructors (name, short_name, nationality, active) VALUES
    ('Unknown', 'Unknown', NULL, FALSE)
ON CONFLICT (name) DO NOTHING;

INSERT INTO constructors (name, short_name, nationality, active) VALUES
    -- Active 2025
    ('Red Bull Racing',     'Red Bull',     'Austrian',    TRUE),
    ('Mercedes',            'Mercedes',     'German',      TRUE),
    ('Ferrari',             'Ferrari',      'Italian',     TRUE),
    ('McLaren',             'McLaren',      'British',     TRUE),
    ('Aston Martin',        'Aston Martin', 'British',     TRUE),
    ('Alpine',              'Alpine',       'French',      TRUE),
    ('Williams',            'Williams',     'British',     TRUE),
    ('RB',                  'RB',           'Italian',     TRUE),
    ('Kick Sauber',         'Sauber',       'Swiss',       TRUE),
    ('Haas',                'Haas',         'American',    TRUE),
    -- Historical (inactive)
    ('Force India',         'Force India',  'Indian',      FALSE),
    ('Racing Point',        'Racing Point', 'British',     FALSE),
    ('Renault F1',          'Renault',      'French',      FALSE),
    ('Lotus F1',            'Lotus',        'British',     FALSE),
    ('Toro Rosso',          'Toro Rosso',   'Italian',     FALSE),
    ('AlphaTauri',          'AlphaTauri',   'Italian',     FALSE),
    ('Alfa Romeo',          'Alfa Romeo',   'Swiss',       FALSE),
    ('HRT',                 'HRT',          'Spanish',     FALSE),
    ('Marussia',            'Marussia',     'British',     FALSE),
    ('Manor Racing',        'Manor',        'British',     FALSE),
    ('Caterham',            'Caterham',     'British',     FALSE),
    ('Virgin Racing',       'Virgin',       'British',     FALSE),
    ('BMW Sauber',          'BMW Sauber',   'Swiss',       FALSE),
    ('Lotus Racing',        'Lotus Racing', 'British',     FALSE)
ON CONFLICT (name) DO NOTHING;

-- ---- Drivers ------------------------------------------------
-- constructor_id left NULL; data sync assigns per-race team.
-- active = FALSE for drivers who retired before 2025.
INSERT INTO drivers (driver_code, full_name, nationality, date_of_birth, active) VALUES
    -- 2025 grid
    ('VER', 'Max Verstappen',         'Dutch',       '1997-09-30', TRUE),
    ('NOR', 'Lando Norris',           'British',     '1999-11-13', TRUE),
    ('LEC', 'Charles Leclerc',        'Monégasque',  '1997-10-16', TRUE),
    ('PIA', 'Oscar Piastri',          'Australian',  '2001-04-06', TRUE),
    ('SAI', 'Carlos Sainz',           'Spanish',     '1994-09-01', TRUE),
    ('RUS', 'George Russell',         'British',     '1998-02-15', TRUE),
    ('ANT', 'Andrea Kimi Antonelli',  'Italian',     '2006-08-25', TRUE),
    ('ALO', 'Fernando Alonso',        'Spanish',     '1981-07-29', TRUE),
    ('STR', 'Lance Stroll',           'Canadian',    '1998-10-29', TRUE),
    ('GAS', 'Pierre Gasly',           'French',      '1996-02-07', TRUE),
    ('OCO', 'Esteban Ocon',           'French',      '1996-09-17', TRUE),
    ('DOO', 'Jack Doohan',            'Australian',  '2003-01-20', TRUE),
    ('ALB', 'Alexander Albon',        'Thai',        '1996-03-23', TRUE),
    ('SAR', 'Logan Sargeant',          'American',    '2000-12-31', FALSE),
    ('TSU', 'Yuki Tsunoda',           'Japanese',    '2000-05-11', TRUE),
    ('LAW', 'Liam Lawson',            'New Zealander','2002-02-11', TRUE),
    ('HAD', 'Isack Hadjar',           'French',      '2004-02-28', TRUE),
    ('BEA', 'Oliver Bearman',         'British',     '2005-05-08', TRUE),
    ('BOR', 'Gabriel Bortoleto',      'Brazilian',   '2004-10-14', TRUE),
    ('HUL', 'Nico Hülkenberg',        'German',      '1987-08-19', TRUE),
    ('MAG', 'Kevin Magnussen',        'Danish',      '1992-10-05', TRUE),
    -- Active in 2024 / recent
    ('HAM', 'Lewis Hamilton',         'British',     '1985-01-07', TRUE),
    ('PER', 'Sergio Perez',           'Mexican',     '1990-01-26', FALSE),
    ('BOT', 'Valtteri Bottas',        'Finnish',     '1989-08-28', FALSE),
    ('ZHO', 'Zhou Guanyu',            'Chinese',     '1999-05-30', FALSE),
    ('RIC', 'Daniel Ricciardo',       'Australian',  '1989-07-01', FALSE),
    ('DEV', 'Nyck de Vries',          'Dutch',       '1995-02-06', FALSE),
    -- Retired 2021–2023
    ('VET', 'Sebastian Vettel',       'German',      '1987-07-03', FALSE),
    ('RAI', 'Kimi Räikkönen',         'Finnish',     '1979-10-17', FALSE),
    ('KVY', 'Daniil Kvyat',           'Russian',     '1994-04-26', FALSE),
    ('GRO', 'Romain Grosjean',        'French',      '1986-04-17', FALSE),
    -- Retired 2016–2020
    ('ROS', 'Nico Rosberg',           'German',      '1985-06-27', FALSE),
    ('BUT', 'Jenson Button',          'British',     '1980-01-19', FALSE),
    ('MAS', 'Felipe Massa',           'Brazilian',   '1981-04-25', FALSE),
    ('PAL', 'Jolyon Palmer',          'British',     '1991-01-20', FALSE),
    ('VAN', 'Stoffel Vandoorne',      'Belgian',     '1992-03-26', FALSE),
    ('ERI', 'Marcus Ericsson',        'Swedish',     '1990-09-02', FALSE),
    ('WEH', 'Pascal Wehrlein',        'German',      '1994-10-18', FALSE),
    ('HAR', 'Brendon Hartley',        'New Zealander','1989-11-10', FALSE),
    ('SIR', 'Lance Sirotkin',         'Russian',     '1995-08-19', FALSE),
    -- Retired before 2016
    ('WEB', 'Mark Webber',            'Australian',  '1976-08-27', FALSE),
    ('MSC', 'Michael Schumacher',     'German',      '1969-01-03', FALSE),
    ('BAR', 'Rubens Barrichello',     'Brazilian',   '1972-05-23', FALSE),
    ('KUB', 'Robert Kubica',          'Polish',      '1984-12-07', FALSE),
    ('HEI', 'Nick Heidfeld',          'German',      '1977-05-10', FALSE),
    ('PET', 'Vitaly Petrov',          'Russian',     '1984-09-08', FALSE),
    ('KOV', 'Heikki Kovalainen',      'Finnish',     '1981-10-19', FALSE),
    ('TRU', 'Jarno Trulli',           'Italian',     '1974-07-13', FALSE),
    ('GLO', 'Timo Glock',             'German',      '1982-03-18', FALSE),
    ('SUT', 'Adrian Sutil',           'German',      '1983-01-11', FALSE),
    ('MAL', 'Pastor Maldonado',       'Venezuelan',  '1985-03-09', FALSE),
    ('PIC', 'Charles Pic',            'French',      '1990-02-15', FALSE),
    ('DIR', 'Paul di Resta',          'British',     '1986-04-16', FALSE),
    ('SEN', 'Bruno Senna',            'Brazilian',   '1983-10-15', FALSE),
    ('LIU', 'Vitantonio Liuzzi',      'Italian',     '1980-08-06', FALSE),
    ('NAK', 'Kamui Kobayashi',        'Japanese',    '1986-09-13', FALSE),
    ('DLR', 'Pedro de la Rosa',       'Spanish',     '1971-02-24', FALSE),
    ('KAR', 'Narain Karthikeyan',     'Indian',      '1977-01-14', FALSE),
    ('JEV', 'Jean-Eric Vergne',        'French',      '1990-04-25', FALSE),
    ('GIO', 'Antonio Giovinazzi',     'Italian',     '1993-12-14', FALSE)
ON CONFLICT (driver_code) DO NOTHING;

-- ---- Reset sequences to match actual row counts ----------------
-- Prevents large ID gaps caused by ON CONFLICT consuming sequence values
-- during upserts in the data sync pipeline.
SELECT setval('constructors_id_seq', (SELECT MAX(id) FROM constructors));
SELECT setval('drivers_id_seq',      (SELECT MAX(id) FROM drivers));
