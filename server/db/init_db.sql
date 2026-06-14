-- Инициализация схемы БД PostgreSQL
-- Применение: psql -U encoding_user -d encoding_db -f init_db.sql

CREATE TABLE users (
    id            SERIAL PRIMARY KEY,
    login         VARCHAR(100) UNIQUE NOT NULL,
    password_hash VARCHAR(256) NOT NULL,
    role          VARCHAR(20) DEFAULT 'user'
);

CREATE TABLE logs (
    id        SERIAL PRIMARY KEY,
    user_id   INTEGER REFERENCES users(id) ON DELETE SET NULL,
    action    TEXT NOT NULL,
    time      TIMESTAMP DEFAULT NOW(),
    status    VARCHAR(50)
);

CREATE INDEX idx_logs_user_id ON logs(user_id);
CREATE INDEX idx_logs_time ON logs(time DESC);
