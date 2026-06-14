"""Пути и загрузка .env для исходников и собранного .exe."""

from __future__ import annotations

import os
import sys
from pathlib import Path


def get_base_dir() -> Path:
    if getattr(sys, "frozen", False):
        return Path(sys.executable).resolve().parent
    return Path(__file__).resolve().parent


def bootstrap() -> Path:
    """Загрузить .env из каталога exe/проекта и установить рабочую директорию."""
    base = get_base_dir()
    os.chdir(base)

    env_path = base / ".env"
    try:
        from dotenv import load_dotenv

        if env_path.exists():
            load_dotenv(env_path)
        else:
            example = base / ".env.example"
            if example.exists():
                load_dotenv(example)
    except ImportError:
        pass

    return base
