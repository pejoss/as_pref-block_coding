# Шаг 5 — интеграция клиента и сервера

## Предварительные условия

1. PostgreSQL запущен, созданы БД и пользователь:

```powershell
psql -U postgres -f server\db\init_database.sql
psql -U encoding_user -d encoding_db -f server\db\init_db.sql
```

2. Зависимости Python (при проблемах с PyPI используйте зеркало):

```powershell
cd server
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt -i https://mirrors.aliyun.com/pypi/simple/ --trusted-host mirrors.aliyun.com
```

3. SSL-сертификаты в `server/` (создаются автоматически скриптом):

- `cert.pem`
- `key.pem`

## 5.1 Запуск сервера (HTTPS)

```powershell
cd server
uvicorn main:app --host 0.0.0.0 --port 8000 --ssl-keyfile key.pem --ssl-certfile cert.pem
```

Или из корня проекта:

```powershell
.\scripts\start_server_ssl.ps1
```

Файл `server/.env` уже настроен на `HOST=0.0.0.0`, `PORT=8000`, SSL и `CLIENT_ORIGIN=https://localhost:8000`.

## 5.2 Клиент

В форме входа укажите адрес:

```text
https://localhost:8000
```

(значение по умолчанию в `UserSession.ServerUrl`)

Клиент игнорирует ошибки самоподписанного сертификата (`ApiService`).

## 5.3 Ручная проверка

1. **Регистрация** → новый логин/пароль  
2. **Вход** → открывается главная форма  
3. **Хаффман**: кодирование текста «Привет» → декодирование (после кодирования таблица сохранена)  
4. **Шеннон-Фано**: то же  
5. **Хэмминг**: кодирование `1011001` → в результате скопировать строку, изменить один бит → декодирование → `had_error = true`

### Автоматическая проверка API

При запущенном сервере:

```powershell
cd server
$env:PYTHONPATH = (Get-Location).Path
python ..\scripts\integration_test.py
```

## 5.4 Проверка logs

```powershell
.\scripts\check_logs.ps1
```

Ожидаемые `action`: `register`, `login`, `encode/huffman`, `decode/huffman`, `encode/shannon`, `decode/shannon`, `encode/hamming`, `decode/hamming` со статусом `success` или `error`.

Также файл `server/logs/server.log`.
