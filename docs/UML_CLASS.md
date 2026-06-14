# UML-диаграмма классов АС кодирования

Клиент-серверная автоматизированная система префиксного (Хаффман, Шеннон–Фано) и блочного (Хэмминг) кодирования.

**Draw.io:** [UML_CLASS.drawio](./UML_CLASS.drawio) — четыре листа с UML-классами и типами связей (наследование, зависимость, композиция, агрегация). Открыть в [diagrams.net](https://app.diagrams.net/) или расширении Draw.io Integration в VS Code.

---

## 1. Общая архитектура

```mermaid
classDiagram
    direction LR

    class CodingApp {
        <<WinForms клиент>>
        +Main()
    }

    class FastAPIApp {
        <<Python сервер>>
        +lifespan()
        +health()
    }

    class PostgreSQL {
        <<СУБД>>
        +users
        +logs
    }

    CodingApp --> ApiService : HTTP/JSON HTTPS
    ApiService --> FastAPIApp : REST API
    FastAPIApp --> PostgreSQL : SQLAlchemy asyncpg
```

---

## 2. Клиентская часть (C# / WinForms)

```mermaid
classDiagram
    direction TB

    class Program {
        <<static>>
        +Main() void
    }

    class LoginForm {
        -_txtServer TextBox
        -_txtLogin TextBox
        -_txtPassword TextBox
        -_btnLogin Button
        +BtnLogin_Click() void
        +LnkRegister_LinkClicked() void
    }

    class RegisterForm {
        -_txtLogin TextBox
        -_txtPassword TextBox
        -_txtPasswordConfirm TextBox
        +BtnRegister_Click() void
    }

    class MainForm {
        -_api ApiService
        -_huffmanTable Dictionary
        -_shannonTable Dictionary
        -_loadedSourceText string
        +ExecuteEncodeAsync() Task
        +ExecuteDecodeAsync() Task
        +SavePrefixEncodeOutputs() void
    }

    class HammingErrorForm {
        -_numPosition NumericUpDown
        +SelectedIndex int
    }

    class ApiService {
        -_http HttpClient
        +BaseUrl string
        +RegisterAsync() Task~string~
        +LoginAsync() Task~string~
        +EncodeHuffmanAsync() Task~EncodeResult~
        +EncodeShannonFanoAsync() Task~EncodeResult~
        +EncodeHammingAsync() Task~string~
        +DecodeHuffmanAsync() Task~string~
        +DecodeShannonFanoAsync() Task~string~
        +DecodeHammingAsync() Task~HammingResult~
    }

    class UserSession {
        <<static>>
        +Token string
        +ServerUrl string
        +IsAuthenticated bool
    }

    class EncodeResult {
        +Encoded string
        +Table Dictionary~string,string~
        +Report string
        +Stats EncodingStats
    }

    class EncodingStats {
        +OriginalBits int
        +EncodedBits int
        +CompressionRatio double
    }

    class HammingResult {
        +Corrected string
        +HadError bool
        +ErrorPosition int?
    }

    Program --> LoginForm : запуск
    LoginForm --> MainForm : после входа
    LoginForm --> RegisterForm : регистрация
    LoginForm --> ApiService : использует
    RegisterForm --> ApiService : использует
    MainForm --> ApiService : использует
    MainForm --> HammingErrorForm : ввод ошибки
    MainForm --> EncodeResult : получает
    MainForm --> HammingResult : получает
    ApiService --> UserSession : читает Token, ServerUrl
    ApiService --> EncodeResult : десериализует
    ApiService --> HammingResult : десериализует
    EncodeResult *-- EncodingStats
```

---

## 3. Серверная часть — слой API и безопасность

```mermaid
classDiagram
    direction TB

    class FastAPI {
        <<application>>
        +include_router()
        +lifespan()
    }

    class APIRouter {
        <<routes.py>>
        +register() RegisterResponse
        +login() LoginResponse
        +encode_huffman() EncodeTextResponse
        +encode_shannon() EncodeTextResponse
        +encode_hamming() HammingEncodeResponse
        +decode_huffman() DecodeTextResponse
        +decode_shannon() DecodeTextResponse
        +decode_hamming() HammingDecodeResponse
    }

    class get_current_user_id {
        <<deps.py>>
        +verify Bearer JWT
    }

    class RegisterRequest {
        +login string
        +password string
    }

    class LoginRequest {
        +login string
        +password string
    }

    class EncodeTextRequest {
        +text string
    }

    class EncodeTextResponse {
        +encoded string
        +table dict
        +report string
        +stats dict
    }

    class HammingDecodeResponse {
        +corrected string
        +had_error bool
        +error_position int
    }

  class jwt_handler {
        <<module>>
        +create_token(user_id) str
        +verify_token(token) int
    }

    class password_hash {
        <<module>>
        +hash_password(password) str
        +verify_password(password, stored) bool
    }

    FastAPI --> APIRouter
    APIRouter --> get_current_user_id : /encode, /decode
    APIRouter --> RegisterRequest
    APIRouter --> LoginRequest
    APIRouter --> EncodeTextRequest
    APIRouter --> EncodeTextResponse
    APIRouter --> jwt_handler
    APIRouter --> password_hash
```

---

## 4. Серверная часть — данные и журналирование

```mermaid
classDiagram
    direction TB

    class Base {
        <<DeclarativeBase>>
    }

    class User {
        +id int
        +login string
        +password_hash string
        +role string
    }

    class Log {
        +id int
        +user_id int
        +action string
        +time datetime
        +status string
    }

    class Repository {
        <<repository.py>>
        +get_user_by_login() User
        +get_user_by_id() User
        +create_user() User
    }

    class Database {
        <<database.py>>
        +engine AsyncEngine
        +get_db() AsyncSession
        +init_db() void
    }

    class Logger {
        <<logger.py>>
        +log_action(db, user_id, action, status) Log
        +setup_logger(name) Logger
    }

    Base <|-- User
    Base <|-- Log
    User "1" --> "0..*" Log : log_entries
    Repository --> User : CRUD
    Repository --> Database : AsyncSession
    Logger --> Log : INSERT
    Logger --> Database : AsyncSession
```

---

## 5. Серверная часть — алгоритмы кодирования

```mermaid
classDiagram
    direction TB

    class common {
        <<module>>
        +normalize_encoding_text(text) str
        +validate_binary_bits(bits) str
        +char_frequencies(text) list
        +symbol_display_name(ch) str
    }

    class HuffmanNode {
        +char str
        +freq int
        +left HuffmanNode
        +right HuffmanNode
    }

    class huffman {
        <<module>>
        +build_huffman_tree(text) dict
        +encode_huffman(text) dict
        +decode_huffman(encoded, table) str
    }

    class shannon_fano {
        <<module>>
        +build_shannon_fano_table(text) dict
        +encode_shannon(text) dict
        +decode_shannon(encoded, table) str
    }

    class hamming {
        <<module>>
        +encode_hamming(bits) str
        +decode_hamming(encoded) dict
        +extract_data_bits(codeword) str
    }

    class statistics {
        <<module>>
        +build_encoding_report(method, text, table, encoded) str
    }

    huffman --> HuffmanNode : строит дерево
    huffman --> common : нормализация текста
    shannon_fano --> common : нормализация текста
    hamming --> common : validate_binary_bits
    huffman --> statistics : отчёт
    shannon_fano --> statistics : отчёт
```

---

## 6. Связи клиент — сервер (основные вызовы)

```mermaid
sequenceDiagram
    participant LF as LoginForm
    participant API as ApiService
    participant SRV as APIRouter
    participant ALG as algorithms
    participant DB as PostgreSQL

    LF->>API: LoginAsync(login, password)
    API->>SRV: POST /auth/login
    SRV->>DB: get_user_by_login
    SRV-->>API: token (JWT)
    API-->>LF: UserSession.Token

    participant MF as MainForm
    MF->>API: EncodeHuffmanAsync(text)
    API->>SRV: POST /encode/huffman + Bearer
    SRV->>ALG: encode_huffman(text)
    ALG-->>SRV: encoded, table, report
    SRV->>DB: log_action
    SRV-->>API: EncodeTextResponse
    API-->>MF: EncodeResult
```

---

## 7. Таблица соответствия классов и файлов

| Класс / модуль | Язык | Файл |
|----------------|------|------|
| `LoginForm`, `RegisterForm`, `MainForm` | C# | `client/CodingApp/Forms/` |
| `ApiService` | C# | `client/CodingApp/Services/ApiService.cs` |
| `UserSession`, `EncodeResult`, `HammingResult` | C# | `client/CodingApp/Models/` |
| `APIRouter` (маршруты) | Python | `server/api/routes.py` |
| Pydantic-схемы | Python | `server/api/schemas.py` |
| `get_current_user_id` | Python | `server/api/deps.py` |
| `User`, `Log` | Python | `server/db/models.py` |
| `Repository` | Python | `server/db/repository.py` |
| JWT, пароли | Python | `server/auth/` |
| Хаффман, Шеннон–Фано, Хэмминг | Python | `server/algorithms/` |
| `build_encoding_report` | Python | `server/algorithms/statistics.py` |
| `log_action` | Python | `server/logs/logger.py` |

---

## 8. Примечания к диаграмме

1. **Клиент** не содержит алгоритмов кодирования — вся логика на сервере; клиент передаёт данные и отображает результат.
2. **Таблицы кодов** Хаффмана и Шеннона–Фано хранятся в памяти `MainForm` для декодирования в текущем сеансе.
3. **JWT** проверяется в `get_current_user_id` для всех эндпоинтов `/encode/*` и `/decode/*`.
4. **User** и **Log** отображают ORM-модели; физическая схема БД — в [DATABASE.md](./DATABASE.md).

Диаграммы в формате Mermaid можно просмотреть в VS Code (расширение Markdown Preview Mermaid Support) или на [mermaid.live](https://mermaid.live).
