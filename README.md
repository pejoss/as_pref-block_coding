# Клиент-серверная АС: префиксное и блочное кодирование

Автоматизированная система для кодирования и декодирования текста:
- **Хаффман** и **Шеннон–Фано** (префиксное кодирование)
- **Хэмминг** (блочное кодирование)

## Стек технологий

| Компонент | Технология | Версия |
|-----------|------------|--------|
| Сервер | Python | 3.12 |
| Клиент | .NET Windows Forms | SDK 9.x |
| СУБД | PostgreSQL | 17 |
| IDE | Visual Studio Code | — |

## Структура репозитория

```
/
├── server/
│   ├── main.py
│   ├── requirements.txt
│   ├── algorithms/      # huffman, shannon_fano, hamming
│   ├── api/             # routes, schemas
│   ├── auth/            # jwt_handler, password_hash
│   ├── db/              # models, database
│   └── logs/            # logger
├── client/
│   ├── CodingApp.sln
│   └── CodingApp/
│       ├── Forms/       # Login, Register, Main
│       ├── Services/    # ApiService
│       └── Models/      # UserSession
├── docs/
└── .vscode/
```

## Быстрый старт (после установки стека)

### Сервер

```powershell
cd server
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### Клиент

```powershell
cd client
dotnet build CodingApp.sln
dotnet run --project CodingApp\CodingApp.csproj
```

### Сборка .exe (развёртывание)

```powershell
.\scripts\build_all.ps1
```

См. [docs/DEPLOYMENT.md](docs/DEPLOYMENT.md).

## Документация

- **Развёртывание (.exe):** [docs/DEPLOYMENT.md](docs/DEPLOYMENT.md)
- REST API: [docs/API.md](docs/API.md)
- БД PostgreSQL: [docs/DATABASE.md](docs/DATABASE.md)
- Интеграция: [docs/INTEGRATION.md](docs/INTEGRATION.md)
- Установка стека: [docs/SETUP.md](docs/SETUP.md)

## Этапы разработки

1. ✅ Установка и настройка стека, Git, структура `/server` и `/client`
2. UML, проектирование API
3. Реализация REST API и алгоритмов
