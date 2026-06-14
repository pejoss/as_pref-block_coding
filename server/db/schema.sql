-- Схема БД PostgreSQL для АС кодирования
-- Применение: psql -U encoding_user -d encoding_db -f schema.sql

BEGIN;

CREATE TABLE IF NOT EXISTS users (
    id            SERIAL PRIMARY KEY,
    login         VARCHAR(100) UNIQUE NOT NULL,
    password_hash VARCHAR(256) NOT NULL,
    role          VARCHAR(20) DEFAULT 'user'
);

CREATE TABLE IF NOT EXISTS logs (
    id        SERIAL PRIMARY KEY,
    user_id   INTEGER REFERENCES users(id) ON DELETE SET NULL,
    action    TEXT NOT NULL,
    time      TIMESTAMP DEFAULT NOW(),
    status    VARCHAR(50)
);

CREATE INDEX IF NOT EXISTS idx_logs_user_id ON logs(user_id);
CREATE INDEX IF NOT EXISTS idx_logs_time ON logs(time DESC);

COMMIT;
