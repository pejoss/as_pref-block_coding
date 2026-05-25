# Сервер (Python 3.12)

REST API для префиксного кодирования (Хаффман, Шеннон–Фано) и блочного кодирования (Хэмминг).

## Запуск (после настройки окружения)

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
copy .env.example .env
# отредактируйте .env
python -m app.main
```

Проверка версии Python в venv:

```powershell
python --version
```
