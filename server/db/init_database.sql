-- Создание БД и пользователя (выполнить от имени postgres)
-- psql -U postgres -f init_database.sql

CREATE USER encoding_user WITH PASSWORD 'encoding_pass';
CREATE DATABASE encoding_db OWNER encoding_user;
GRANT ALL PRIVILEGES ON DATABASE encoding_db TO encoding_user;
