# Сервер (Python 3.12)

REST API для префиксного кодирования (Хаффман, Шеннон–Фано) и блочного кодирования (Хэмминг).

## Запуск (после настройки окружения)

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
copy .env.example .env
# задайте DATABASE_URL (postgresql+asyncpg://...) и JWT_SECRET

# БД — см. docs/DATABASE.md
psql -U postgres -f db/init_database.sql
psql -U encoding_user -d encoding_db -f db/init_db.sql
# или: python -m db.init_db

python main.py
# API: http://127.0.0.1:8000/docs
```

Переменные окружения: `DATABASE_URL`, `JWT_SECRET`, `CLIENT_ORIGIN`, опционально `SSL_CERTFILE`, `SSL_KEYFILE`, `FORCE_HTTPS`.

Проверка версии Python в venv:

```powershell
python --version
```
