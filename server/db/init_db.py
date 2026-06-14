"""Создание таблиц через SQLAlchemy (async)."""

import asyncio

from db.database import init_db


def main() -> None:
    asyncio.run(init_db())
    print("Tables created: users, logs")


if __name__ == "__main__":
    main()
