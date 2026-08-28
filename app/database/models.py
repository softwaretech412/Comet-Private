"""SQLAlchemy ORM models."""

from __future__ import annotations

from datetime import datetime, timezone

from sqlalchemy import (
    Column,
    DateTime,
    ForeignKey,
    Index,
    Integer,
    String,
    Text,
    create_engine,
)
from sqlalchemy.orm import DeclarativeBase, relationship


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


class Base(DeclarativeBase):
    pass


class Client(Base):
    __tablename__ = "clients"

    id = Column(Integer, primary_key=True, autoincrement=True)
    full_name = Column(String(255), nullable=False, index=True)
    email = Column(String(255), default="", index=True)
    phone = Column(String(64), default="")
    address = Column(Text, default="")
    company = Column(String(255), default="", index=True)
    description = Column(Text, default="")
    photo_path = Column(String(512), default="")
    telegram = Column(String(255), default="")
    discord = Column(String(255), default="")
    website = Column(String(512), default="")
    other_contact = Column(Text, default="")
    status = Column(String(32), default="active", index=True)
    created_at = Column(DateTime, default=utcnow, index=True)
    updated_at = Column(DateTime, default=utcnow, onupdate=utcnow)

    notes = relationship(
        "Note",
        back_populates="client",
        cascade="all, delete-orphan",
        order_by="desc(Note.created_at)",
    )

    __table_args__ = (
        Index("ix_clients_search", "full_name", "email", "company"),
    )


class Note(Base):
    __tablename__ = "notes"

    id = Column(Integer, primary_key=True, autoincrement=True)
    client_id = Column(Integer, ForeignKey("clients.id", ondelete="CASCADE"), nullable=False, index=True)
    content = Column(Text, nullable=False)
    author = Column(String(255), default="You")
    created_at = Column(DateTime, default=utcnow, index=True)
    updated_at = Column(DateTime, default=utcnow, onupdate=utcnow)

    client = relationship("Client", back_populates="notes")
