"""Логирование в БД и файл server.log."""

import logging
import os
import stat
from datetime import datetime
from pathlib import Path

from sqlalchemy.ext.asyncio import AsyncSession

from bootstrap import get_base_dir
from db.models import Log


def _log_dir() -> Path:
    """Каталог логов: server/logs при разработке, <exe>/logs при запуске .exe."""
    return get_base_dir() / "logs"


def _log_file() -> Path:
    return _log_dir() / "server.log"


def _secure_log_file() -> None:
    log_dir = _log_dir()
    log_file = _log_file()
    log_dir.mkdir(parents=True, exist_ok=True)
    if not log_file.exists():
        log_file.touch()
    try:
        os.chmod(log_file, stat.S_IRUSR | stat.S_IWUSR | stat.S_IRGRP | stat.S_IROTH)
    except OSError:
        pass


def setup_logger(name: str, level: int = logging.INFO) -> logging.Logger:
    """Консольный логгер приложения."""
    logger = logging.getLogger(name)
    if logger.handlers:
        return logger

    logger.setLevel(level)
    formatter = logging.Formatter("%(asctime)s | %(levelname)s | %(name)s | %(message)s")
    stream_handler = logging.StreamHandler()
    stream_handler.setFormatter(formatter)
    logger.addHandler(stream_handler)
    return logger


def _write_file_log(user_id: int | None, action: str, status: str) -> None:
    _secure_log_file()
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    uid = user_id if user_id is not None else "-"
    line = f"[{timestamp}] [{uid}] {action} — {status}\n"
    with open(_log_file(), "a", encoding="utf-8") as log_file:
        log_file.write(line)


async def log_action(
    db: AsyncSession,
    user_id: int | None,
    action: str,
    status: str,
) -> Log:
    """Запись в таблицу logs и в файл server.log."""
    entry = Log(user_id=user_id, action=action, status=status)
    db.add(entry)
    await db.commit()
    await db.refresh(entry)

    _write_file_log(user_id, action, status)
    return entry
