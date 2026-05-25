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
├── client/          # WinForms-клиент (.NET)
├── server/          # Python-сервер (API + алгоритмы + БД)
├── docs/            # Документация по установке и настройке
└── .vscode/         # Настройки VS Code для проекта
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
dotnet build
dotnet run --project EncodingClient
```

### PostgreSQL

См. [docs/SETUP.md](docs/SETUP.md).

## Этапы разработки

1. ✅ Установка и настройка стека, Git, структура `/server` и `/client`
2. (далее по ТЗ) …
