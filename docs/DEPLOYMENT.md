# Развёртывание приложения (сборка .exe)

Инструкция по сборке, установке и запуску **EncodingServer.exe** (сервер) и **CodingApp.exe** (клиент) на Windows.

---

## 1. Требования

| Компонент | Версия | Назначение |
|-----------|--------|------------|
| Windows | 10/11 x64 | ОС |
| PostgreSQL | 15+ (рекомендуется 17) | БД для сервера |
| .NET SDK | 9.x | Только для **сборки** клиента |
| Python | 3.12 | Только для **сборки** сервера |

На целевой машине (без исходников) достаточно:
- **PostgreSQL**
- папки `dist/server` и `dist/client` с `.exe`

---

## 2. Сборка .exe из исходников

Из корня репозитория:

```powershell
# Один раз: зависимости сервера
cd server
python -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt -i https://mirrors.aliyun.com/pypi/simple/ --trusted-host mirrors.aliyun.com

# Сборка обоих проектов
cd ..
.\scripts\build_all.ps1
```

Или по отдельности:

```powershell
.\scripts\build_client.ps1   # dist\client\CodingApp.exe
.\scripts\build_server.ps1   # dist\server\EncodingServer.exe
```

### Результат сборки

```
dist/
├── client/
│   └── CodingApp.exe          # WinForms-клиент (~70–100 МБ, self-contained)
└── server/
    ├── EncodingServer.exe     # FastAPI-сервер (~50–80 МБ)
    ├── .env                   # конфигурация (создаётся из .env.example)
    ├── .env.example
    ├── cert.pem, key.pem      # SSL (если openssl доступен при сборке)
    ├── db/init_db.sql
    └── logs/                  # журнал server.log
```

---

## 3. Подготовка PostgreSQL

```powershell
.\scripts\setup_postgres.ps1 -PostgresPassword <пароль_postgres>
```

Или вручную:

```sql
CREATE USER encoding_user WITH PASSWORD 'encoding_pass';
CREATE DATABASE encoding_db OWNER encoding_user;
```

Применить схему:

```powershell
psql -U encoding_user -d encoding_db -f dist\server\db\init_db.sql
```

---

## 4. Настройка сервера

Отредактируйте `dist\server\.env`:

```env
DATABASE_URL=postgresql+asyncpg://encoding_user:encoding_pass@localhost:5432/encoding_db
JWT_SECRET=замените-на-длинный-секрет
HOST=0.0.0.0
PORT=8000
CLIENT_ORIGIN=https://localhost:8000
SSL_CERTFILE=cert.pem
SSL_KEYFILE=key.pem
```

### SSL-сертификат (если нет cert.pem / key.pem)

```powershell
cd dist\server
"C:\Program Files\Git\usr\bin\openssl.exe" req -x509 -newkey rsa:2048 `
  -keyout key.pem -out cert.pem -days 365 -nodes -subj "/CN=localhost"
```

---

## 5. Запуск

**Терминал 1 — сервер:**

```powershell
cd dist\server
.\EncodingServer.exe
```

API: `https://localhost:8000`  
Документация: `https://localhost:8000/docs`

**Терминал 2 — клиент:**

```powershell
cd dist\client
.\CodingApp.exe
```

В форме входа укажите адрес: **`https://localhost:8000`**

---

## 6. Проверка работы

1. Зарегистрируйте пользователя → войдите.
2. Проверьте кодирование: Хаффман, Шеннон–Фано, Хэмминг.
3. Проверьте логи:

```powershell
.\scripts\check_logs.ps1
# или
Get-Content dist\server\logs\server.log -Tail 20
```

Автотест API (при запущенном сервере):

```powershell
cd server
$env:PYTHONPATH = (Get-Location).Path
python ..\scripts\integration_test.py
```

---

## 7. Развёртывание на другом ПК

1. Скопируйте папки `dist\server` и `dist\client`.
2. Установите PostgreSQL, создайте БД (раздел 3).
3. Настройте `dist\server\.env` (хост БД, пароли, JWT).
4. Сгенерируйте или скопируйте `cert.pem` / `key.pem`.
5. Запустите `EncodingServer.exe`, затем `CodingApp.exe`.
6. В брандмауэре Windows разрешите входящие подключения на порт **8000**, если клиент на другом компьютере.

Для удалённого клиента в `.env` сервера укажите:

```env
CLIENT_ORIGIN=https://<IP_сервера>:8000
```

В клиенте адрес: `https://<IP_сервера>:8000`

---

## 8. Устранение неполадок

| Проблема | Решение |
|----------|---------|
| Сервер не стартует | Проверьте `DATABASE_URL`, доступность PostgreSQL |
| Ошибка SSL | Убедитесь, что `cert.pem` и `key.pem` лежат рядом с `.exe` |
| Клиент не подключается | Адрес `https://...`, сервер запущен, порт 8000 открыт |
| `pip install` не работает | Используйте зеркало PyPI (см. раздел 2) |
| Пустые logs | Папка `logs` должна существовать рядом с `EncodingServer.exe` |

---

## 9. Связанные документы

- [SETUP.md](SETUP.md) — установка стека для разработки
- [API.md](API.md) — REST API
- [DATABASE.md](DATABASE.md) — схема БД
- [INTEGRATION.md](INTEGRATION.md) — интеграционное тестирование
