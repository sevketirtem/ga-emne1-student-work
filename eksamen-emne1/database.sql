-- database.sql : Dyrepensjonat (animal hotel)
-- Re-runnable: creates the database if it does not exist, drops the tables
-- (child tables first), creates them again and inserts sample data.

CREATE DATABASE IF NOT EXISTS dyrepensjonat
    DEFAULT CHARACTER SET utf8mb4
    DEFAULT COLLATE utf8mb4_unicode_ci;

USE dyrepensjonat;

-- Drop order: tables with foreign keys first, referenced tables last.
DROP TABLE IF EXISTS stays;
DROP TABLE IF EXISTS pets;
DROP TABLE IF EXISTS rooms;
DROP TABLE IF EXISTS owners;

-- Create order: referenced tables first, tables with foreign keys last.
CREATE TABLE owners (
    owner_id INT NOT NULL AUTO_INCREMENT,
    name VARCHAR(100) NOT NULL,
    phone VARCHAR(20) NOT NULL,
    email VARCHAR(120) NOT NULL,
    PRIMARY KEY (owner_id),
    UNIQUE KEY uq_owners_email (email)
) ENGINE=InnoDB;

CREATE TABLE rooms (
    room_id INT NOT NULL AUTO_INCREMENT,
    room_number VARCHAR(10) NOT NULL,
    room_type VARCHAR(40) NOT NULL,
    daily_rate DECIMAL(8,2) NOT NULL,
    PRIMARY KEY (room_id),
    UNIQUE KEY uq_rooms_room_number (room_number),
    CONSTRAINT chk_rooms_daily_rate CHECK (daily_rate >= 0)
) ENGINE=InnoDB;

CREATE TABLE pets (
    pet_id INT NOT NULL AUTO_INCREMENT,
    owner_id INT NOT NULL,
    name VARCHAR(80) NOT NULL,
    species VARCHAR(40) NOT NULL,
    breed VARCHAR(80) NOT NULL,
    PRIMARY KEY (pet_id),
    CONSTRAINT fk_pets_owner FOREIGN KEY (owner_id)
        REFERENCES owners (owner_id)
        ON DELETE RESTRICT ON UPDATE RESTRICT
) ENGINE=InnoDB;

CREATE TABLE stays (
    stay_id INT NOT NULL AUTO_INCREMENT,
    pet_id INT NOT NULL,
    room_id INT NOT NULL,
    check_in DATE NOT NULL,
    check_out DATE NOT NULL,
    PRIMARY KEY (stay_id),
    CONSTRAINT fk_stays_pet FOREIGN KEY (pet_id)
        REFERENCES pets (pet_id)
        ON DELETE RESTRICT ON UPDATE RESTRICT,
    CONSTRAINT fk_stays_room FOREIGN KEY (room_id)
        REFERENCES rooms (room_id)
        ON DELETE RESTRICT ON UPDATE RESTRICT,
    CONSTRAINT chk_stays_dates CHECK (check_out >= check_in)
) ENGINE=InnoDB;

-- Sample data (IDs 1..n because the tables were just recreated).
INSERT INTO owners (name, phone, email) VALUES
    ('Kari Hansen', '+47 912 34 567', 'kari.hansen@example.com'),
    ('Ola Nordmann', '+47 923 45 678', 'ola.nordmann@example.com'),
    ('Ingrid Berg', '+47 934 56 789', 'ingrid.berg@example.com'),
    ('Magnus Dahl', '+47 945 67 890', 'magnus.dahl@example.com'),
    ('Silje Lund', '+47 956 78 901', 'silje.lund@example.com'),
    ('Erik Solberg', '+47 967 89 012', 'erik.solberg@example.com');

INSERT INTO rooms (room_number, room_type, daily_rate) VALUES
    ('A1', 'Dog room, small', 350.00),
    ('A2', 'Dog room, small', 350.00),
    ('B1', 'Dog room, large', 450.00),
    ('B2', 'Dog room, large', 450.00),
    ('C1', 'Cat room', 250.00),
    ('C2', 'Cat room', 250.00);

INSERT INTO pets (owner_id, name, species, breed) VALUES
    (1, 'Bella', 'Dog', 'Labrador Retriever'),
    (1, 'Simba', 'Cat', 'Norwegian Forest Cat'),
    (2, 'Max', 'Dog', 'German Shepherd'),
    (3, 'Luna', 'Cat', 'Siamese'),
    (3, 'Charlie', 'Dog', 'Cavalier King Charles Spaniel'),
    (4, 'Molly', 'Dog', 'Border Collie'),
    (5, 'Oscar', 'Cat', 'Maine Coon'),
    (6, 'Daisy', 'Dog', 'Jack Russell Terrier');

-- No room is used by two pets on the same date (check_in and check_out included).
INSERT INTO stays (pet_id, room_id, check_in, check_out) VALUES
    (5, 1, '2026-11-02', '2026-11-06'),
    (8, 1, '2026-11-10', '2026-11-14'),
    (8, 1, '2026-12-20', '2026-12-27'),
    (6, 2, '2026-11-20', '2026-11-25'),
    (1, 3, '2026-11-15', '2026-11-22'),
    (3, 3, '2026-12-05', '2026-12-12'),
    (3, 4, '2026-11-01', '2026-11-08'),
    (1, 4, '2026-12-22', '2026-12-30'),
    (2, 5, '2026-11-18', '2026-11-21'),
    (4, 5, '2026-12-06', '2026-12-10'),
    (7, 6, '2026-12-01', '2026-12-09'),
    (2, 6, '2026-12-15', '2026-12-18');
