-- ============================================================
--  Registrar Document Request System — Database Schema
--  Run this once: mysql -u root -p < schema.sql
-- ============================================================

CREATE DATABASE IF NOT EXISTS registrar_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE registrar_db;

CREATE USER IF NOT EXISTS 'registrar_user'@'localhost' IDENTIFIED BY 'your_password';
GRANT ALL PRIVILEGES ON registrar_db.* TO 'registrar_user'@'localhost';
FLUSH PRIVILEGES;

-- Document types available at the registrar
CREATE TABLE IF NOT EXISTS document_types (
    id         INT AUTO_INCREMENT PRIMARY KEY,
    name       VARCHAR(100) NOT NULL,
    fee        DECIMAL(8,2) NOT NULL DEFAULT 0.00,
    is_active  TINYINT(1)   NOT NULL DEFAULT 1
);

INSERT INTO document_types (name, fee) VALUES
    ('Certified True Copy (CTC) of Grades',        50.00),
    ('Certificate of Enrollment',                   30.00),
    ('Certificate of Graduation',                   50.00),
    ('Transcript of Records (TOR)',                150.00),
    ('Certificate of Good Moral Character',         30.00),
    ('Diploma (Replacement)',                      500.00),
    ('Authentication of Documents',                 50.00),
    ('Certificate of Units Earned',                 50.00);

-- Main request table
CREATE TABLE IF NOT EXISTS requests (
    id          INT AUTO_INCREMENT PRIMARY KEY,
    student_id  VARCHAR(30)  NOT NULL,
    full_name   VARCHAR(150) NOT NULL,
    course      VARCHAR(100) NOT NULL,
    year_level  VARCHAR(20)  NOT NULL,
    contact     VARCHAR(20)  NOT NULL,
    purpose     VARCHAR(255) NOT NULL,
    status      ENUM('Pending','Processing','Ready for Release','Released') NOT NULL DEFAULT 'Pending',
    created_at  DATETIME     NOT NULL
);

-- Line items per request (which docs, how many copies)
CREATE TABLE IF NOT EXISTS request_items (
    id          INT AUTO_INCREMENT PRIMARY KEY,
    request_id  INT NOT NULL,
    doc_type_id INT NOT NULL,
    copies      INT NOT NULL DEFAULT 1,
    FOREIGN KEY (request_id)  REFERENCES requests(id)      ON DELETE CASCADE,
    FOREIGN KEY (doc_type_id) REFERENCES document_types(id) ON DELETE RESTRICT
);

-- Queue assignment
CREATE TABLE IF NOT EXISTS queue (
    id           INT AUTO_INCREMENT PRIMARY KEY,
    request_id   INT NOT NULL UNIQUE,
    queue_number INT NOT NULL,
    created_at   DATETIME NOT NULL,
    FOREIGN KEY (request_id) REFERENCES requests(id) ON DELETE CASCADE
);
