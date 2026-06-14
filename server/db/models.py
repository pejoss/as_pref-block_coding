"""ORM-модели PostgreSQL (users, logs)."""

from sqlalchemy import DateTime, ForeignKey, Integer, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from db.database import Base


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    login: Mapped[str] = mapped_column(String(100), unique=True, nullable=False, index=True)
    password_hash: Mapped[str] = mapped_column(String(256), nullable=False)
    role: Mapped[str] = mapped_column(String(20), nullable=False, server_default="user")

    log_entries: Mapped[list["Log"]] = relationship(back_populates="user")


class Log(Base):
    __tablename__ = "logs"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int | None] = mapped_column(
        Integer,
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    action: Mapped[str] = mapped_column(Text, nullable=False)
    time: Mapped[object] = mapped_column(
        DateTime(timezone=False),
        server_default=func.now(),
        index=True,
    )
    status: Mapped[str | None] = mapped_column(String(50), nullable=True)

    user: Mapped[User | None] = relationship(back_populates="log_entries")


# Совместимость со старым именем
ActionLog = Log
