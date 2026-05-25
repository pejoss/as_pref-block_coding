# Установка и настройка стека (шаг 1)

## 1. Python 3.12

Установка (Windows):

```powershell
winget install Python.Python.3.12 --accept-package-agreements
```

Проверка:

```powershell
py -3.12 --version
# Python 3.12.x
```

При установке отметьте **«Add python.exe to PATH»**.

Виртуальное окружение сервера:

```powershell
cd server
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python --version
```

## 2. Visual Studio Code

```powershell
winget install Microsoft.VisualStudioCode
```

Рекомендуемые расширения (устанавливаются из `.vscode/extensions.json` при открытии папки):

- Python
- C# Dev Kit
- PostgreSQL (опционально)

Откройте корень репозитория: **File → Open Folder** → `CS_code`.

## 3. PostgreSQL 17

Уже установлен или через winget:

```powershell
winget install PostgreSQL.PostgreSQL.17
```

Добавьте в PATH (если `psql` не находится):

```
C:\Program Files\PostgreSQL\17\bin
```

Проверка:

```powershell
psql --version
```

Создание БД для проекта (после настройки пароля суперпользователя `postgres`):

```sql
CREATE DATABASE encoding_db;
CREATE USER encoding_user WITH PASSWORD 'your_password';
GRANT ALL PRIVILEGES ON DATABASE encoding_db TO encoding_user;
```

Строка подключения для сервера (файл `server/.env`):

```
DATABASE_URL=postgresql://encoding_user:your_password@localhost:5432/encoding_db
```

## 4. .NET SDK (Windows Forms)

Установлен .NET SDK 9.x. Проверка:

```powershell
dotnet --version
dotnet --list-sdks
```

Сборка клиента:

```powershell
cd client
dotnet build EncodingClient.sln
```

Шаблон WinForms в .NET 9 не требует отдельной workload — достаточно SDK с поддержкой `UseWindowsForms`.

## 5. Git и GitHub

```powershell
winget install Git.Git GitHub.cli
```

После установки **перезапустите терминал**, затем:

```powershell
git --version
gh --version
gh auth login
```

Создание репозитория на GitHub и первый push:

```powershell
cd <корень проекта>
git init
git add .
git commit -m "Initial commit: project structure, server and client scaffolds"
gh repo create encoding-cs-kr --public --source=. --remote=origin --push
```

Или создайте репозиторий вручную на github.com и выполните:

```powershell
git remote add origin https://github.com/<USER>/encoding-cs-kr.git
git branch -M main
git push -u origin main
```

## Проверка шага 1 (чеклист)

- [ ] `py -3.12 --version` → 3.12.x
- [ ] `dotnet build client/EncodingClient.sln` → успех
- [ ] `psql --version` → PostgreSQL 17.x
- [ ] `git --version` → 2.x
- [ ] Папки `server/` и `client/` в репозитории
- [ ] Репозиторий на GitHub с двумя подпроектами
