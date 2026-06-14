# Реляционная БД PostgreSQL

СУБД: **PostgreSQL 17**  
База: `encoding_db` (настраивается в `DATABASE_URL`)

---

## ER-диаграмма (логическая модель)

```mermaid
erDiagram
    users ||--o logs : "выполняет"

    users {
        serial id PK
        varchar login UK
        varchar password_hash
        varchar role
    }

    logs {
        serial id PK
        int user_id FK
        text action
        timestamp time
        varchar status
    }
```

**Связь:** один пользователь (`users`) — много записей журнала (`logs`).  
`logs.user_id` может быть `NULL` (системные события без привязки к пользователю).

---

## Таблица `users`

Учётные записи для входа и JWT.

| Столбец | Тип | Ограничения | Описание |
|---------|-----|-------------|----------|
| `id` | `SERIAL` | `PRIMARY KEY` | Суррогатный ключ |
| `login` | `VARCHAR(100)` | `UNIQUE NOT NULL` | Логин (совпадает с полем API `login`) |
| `password_hash` | `VARCHAR(256)` | `NOT NULL` | Хеш пароля (bcrypt через `passlib`) |
| `role` | `VARCHAR(20)` | `DEFAULT 'user'` | Роль: `user`, `admin` (расширяемо) |

**Индексы:** уникальный индекс на `login` (создаётся автоматически для `UNIQUE`).

**Пример строки:**

| id | login | password_hash | role |
|----|-------|---------------|------|
| 1 | student1 | $2b$12$... | user |

---

## Таблица `logs`

Журнал действий пользователей в системе (операции API, ошибки).

| Столбец | Тип | Ограничения | Описание |
|---------|-----|-------------|----------|
| `id` | `SERIAL` | `PRIMARY KEY` | Идентификатор записи |
| `user_id` | `INTEGER` | `REFERENCES users(id)` | Кто выполнил действие; `NULL` — без пользователя |
| `action` | `TEXT` | `NOT NULL` | Описание действия, напр. `encode/huffman`, `auth/login` |
| `time` | `TIMESTAMP` | `DEFAULT NOW()` | Время события (сервер БД) |
| `status` | `VARCHAR(50)` | — | Результат: `success`, `error`, `401`, … |

**Внешний ключ:** `user_id` → `users(id)`  
**Рекомендуемое поведение при удалении пользователя:** `ON DELETE SET NULL` (история сохраняется, ссылка обнуляется).

**Индексы (дополнительно):**

- `idx_logs_user_id` — выборка по пользователю
- `idx_logs_time` — сортировка и фильтр по времени

**Примеры `action`:**

| action | status |
|--------|--------|
| `auth/register` | success |
| `auth/login` | success |
| `encode/huffman` | success |
| `decode/hamming` | error |

---

## DDL (создание схемы)

Файл: [server/db/init_db.sql](../server/db/init_db.sql) (основной)  
Альтернатива с `IF NOT EXISTS`: [server/db/schema.sql](../server/db/schema.sql)

```sql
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
```

---

## Инициализация

```powershell
# 1. Создать БД и пользователя (один раз, от суперпользователя postgres)
psql -U postgres -f server/db/init_database.sql

# 2. Применить схему
psql -U encoding_user -d encoding_db -f server/db/init_db.sql

# 3. Или из Python (SQLAlchemy)
cd server
.\.venv\Scripts\Activate.ps1
python -m db.init_db
```

---

## Соответствие ORM

| Таблица | Класс SQLAlchemy | Файл |
|---------|------------------|------|
| `users` | `User` | `server/db/models.py` |
| `logs` | `ActionLog` | `server/db/models.py` |

> Класс назван `ActionLog`, чтобы не путать с пакетом `server/logs/` (файловое логирование).

---

## Использование в приложении

1. **Регистрация** — `INSERT INTO users (login, password_hash)`.
2. **Вход** — `SELECT` по `login`, проверка `password_hash`.
3. **После каждого защищённого API-вызова** — `INSERT INTO logs (user_id, action, status)`.
4. **JWT** — в токене `sub` = `login`; `user_id` для логов берётся из `users.id`.

---

## Ограничения и соглашения

| Правило | Значение |
|---------|----------|
| Длина логина | 3–100 символов (API + БД) |
| Роли | по умолчанию `'user'` |
| Часовой пояс `time` | `TIMESTAMP WITHOUT TIME ZONE`, локаль сервера БД; при необходимости — миграция на `TIMESTAMPTZ` |

Таблица `encoding_history` из раннего каркаса **не используется** — история операций ведётся в `logs`.
