# REST API — схема (Шаг 3)

**Базовый URL:** `http://127.0.0.1:8000`  
**Формат:** JSON (`Content-Type: application/json`)  
**Документация OpenAPI:** `/docs`, `/redoc`

---

## Аутентификация

Эндпоинты `/encode/*` и `/decode/*` требуют заголовок:

```http
Authorization: Bearer <JWT_token>
```

Токен выдаётся при успешном `POST /auth/login`. Срок действия и секрет — в `auth/jwt_handler.py` (переменные окружения на шаге 3).

| Код | Ситуация |
|-----|----------|
| `401 Unauthorized` | Токен отсутствует, просрочен или невалиден |
| `403 Forbidden` | (резерв) недостаточно прав |

Публичные маршруты: `/health`, `/auth/register`, `/auth/login`.

---

## Общие коды ответов

| Код | Описание |
|-----|----------|
| `200` | Успех |
| `400` | Некорректные данные (пустой текст, не бинарная строка для Хэмминга и т.д.) |
| `401` | Не авторизован |
| `409` | Логин уже занят (регистрация) |
| `422` | Ошибка валидации тела запроса |
| `500` | Внутренняя ошибка сервера |

Формат ошибки (FastAPI по умолчанию):

```json
{
  "detail": "Описание ошибки"
}
```

---

## 1. Регистрация

### `POST /auth/register`

Создание учётной записи. **JWT не требуется.**

**Тело запроса:**

| Поле | Тип | Обязательно | Описание |
|------|-----|-------------|----------|
| `login` | string | да | Уникальный логин, 3–64 символа |
| `password` | string | да | Пароль, минимум 6 символов |

```json
{
  "login": "student1",
  "password": "secret123"
}
```

**Ответ `200 OK`:**

```json
{
  "id": 1,
  "login": "student1",
  "message": "registered"
}
```

**Ошибки:** `409` — логин занят; `422` — валидация.

---

## 2. Авторизация

### `POST /auth/login`

Выдача JWT. **JWT не требуется.**

**Тело запроса:**

```json
{
  "login": "student1",
  "password": "secret123"
}
```

**Ответ `200 OK`:**

```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer",
  "expires_in": 3600
}
```

| Поле | Тип | Описание |
|------|-----|----------|
| `access_token` | string | JWT для заголовка `Authorization` |
| `token_type` | string | Всегда `"bearer"` |
| `expires_in` | integer | Время жизни токена в секундах |

**Ошибки:** `401` — неверный логин или пароль.

---

## 3. Кодирование

Все маршруты ниже требуют **`Authorization: Bearer <token>`**.

### 3.1 `POST /encode/huffman`

Префиксное кодирование методом Хаффмана.

**Тело запроса:**

```json
{
  "text": "AABBC"
}
```

| Поле | Тип | Описание |
|------|-----|----------|
| `text` | string | Исходный текст (не пустой) |

**Ответ `200 OK`:**

```json
{
  "encoded": "0010110",
  "table": {
    "A": "0",
    "B": "10",
    "C": "11"
  },
  "stats": {
    "original_length": 5,
    "encoded_length": 7,
    "compression_ratio": 1.4,
    "entropy": 1.52,
    "average_code_length": 1.4
  }
}
```

| Поле | Тип | Описание |
|------|-----|----------|
| `encoded` | string | Битовая строка результата |
| `table` | object | Кодовая таблица: символ → код (биты) |
| `stats` | object | Статистика (см. [EncodingStats](#encodingstats)) |

---

### 3.2 `POST /encode/shannon`

Префиксное кодирование Шеннона–Фано.

**Тело запроса:** как у `/encode/huffman` — `{ "text": "..." }`.

**Ответ `200 OK`:** та же структура — `{ "encoded", "table", "stats" }`.

---

### 3.3 `POST /encode/hamming`

Блочное кодирование Хэмминга (данные — **битовая строка**).

**Тело запроса:**

```json
{
  "bits": "1011001"
}
```

| Поле | Тип | Описание |
|------|-----|----------|
| `bits` | string | Только символы `0` и `1`, не пустая |

**Ответ `200 OK`:**

```json
{
  "encoded": "10110010110"
}
```

| Поле | Тип | Описание |
|------|-----|----------|
| `encoded` | string | Закодированная битовая последовательность (с проверочными битами) |

---

## 4. Декодирование

Все маршруты требуют **`Authorization: Bearer <token>`**.

### 4.1 `POST /decode/huffman`

**Тело запроса:**

```json
{
  "encoded": "0010110",
  "table": {
    "A": "0",
    "B": "10",
    "C": "11"
  }
}
```

**Ответ `200 OK`:**

```json
{
  "text": "AABBC"
}
```

---

### 4.2 `POST /decode/shannon`

**Тело и ответ** — аналогично `/decode/huffman`.

---

### 4.3 `POST /decode/hamming`

Декодирование с обнаружением и исправлением ошибки.

**Тело запроса:**

```json
{
  "encoded": "10110010110"
}
```

**Ответ `200 OK`:**

```json
{
  "corrected": "1011001",
  "had_error": true
}
```

| Поле | Тип | Описание |
|------|-----|----------|
| `corrected` | string | Восстановленные информационные биты |
| `had_error` | boolean | `true`, если при декодировании была исправлена ошибка |

---

## Вспомогательные типы

### EncodingStats

Используется в ответах `/encode/huffman` и `/encode/shannon`.

| Поле | Тип | Описание |
|------|-----|----------|
| `original_length` | integer | Длина исходного текста (символы) |
| `encoded_length` | integer | Длина закодированной битовой строки |
| `compression_ratio` | float | `encoded_length / (original_length × 8)` или отношение бит к битам |
| `entropy` | float | Энтропия источника (бит/символ), опционально |
| `average_code_length` | float | Средняя длина кода (бит/символ) |

### CodeTable

`Record<string, string>` — ключ: символ (один Unicode-символ), значение: строка из `0` и `1`.

---

## Сводная таблица эндпоинтов

| Метод | Путь | Auth | Тело запроса | Ответ |
|-------|------|------|--------------|-------|
| POST | `/auth/register` | — | `{ login, password }` | `{ id, login, message }` |
| POST | `/auth/login` | — | `{ login, password }` | `{ access_token, token_type, expires_in }` |
| POST | `/encode/huffman` | JWT | `{ text }` | `{ encoded, table, stats }` |
| POST | `/encode/shannon` | JWT | `{ text }` | `{ encoded, table, stats }` |
| POST | `/encode/hamming` | JWT | `{ bits }` | `{ encoded }` |
| POST | `/decode/huffman` | JWT | `{ encoded, table }` | `{ text }` |
| POST | `/decode/shannon` | JWT | `{ encoded, table }` | `{ text }` |
| POST | `/decode/hamming` | JWT | `{ encoded }` | `{ corrected, had_error }` |
| GET | `/health` | — | — | `{ status }` |

---

## Пример последовательности вызовов

```http
POST /auth/register
Content-Type: application/json

{"login":"user1","password":"pass1234"}
```

```http
POST /auth/login
Content-Type: application/json

{"login":"user1","password":"pass1234"}
```

```http
POST /encode/huffman
Authorization: Bearer eyJ...
Content-Type: application/json

{"text":"hello"}
```

```http
POST /decode/huffman
Authorization: Bearer eyJ...
Content-Type: application/json

{"encoded":"...","table":{"h":"00","e":"01",...}}
```

---

## Реализация (Шаг 3)

| Компонент | Файл |
|-----------|------|
| Pydantic-схемы | `server/api/schemas.py` |
| Маршруты (заглушки) | `server/api/routes.py` |
| Проверка JWT | `server/api/deps.py` |
| Алгоритмы | `server/algorithms/*.py` |
