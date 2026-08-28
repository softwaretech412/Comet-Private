"""Data access layer for clients and notes."""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Optional

from sqlalchemy import asc, desc, func, or_, select
from sqlalchemy.orm import Session, joinedload

from app.database.models import Client, Note


class ClientRepository:
    def __init__(self, session: Session):
        self.session = session

    def get_by_id(self, client_id: int) -> Optional[Client]:
        stmt = (
            select(Client)
            .options(joinedload(Client.notes))
            .where(Client.id == client_id)
        )
        return self.session.scalars(stmt).unique().first()

    def get_all(
        self,
        search: str = "",
        company: str = "",
        status: str = "",
        sort: str = "newest",
        offset: int = 0,
        limit: int = 25,
    ) -> tuple[list[Client], int]:
        stmt = select(Client)
        count_stmt = select(func.count(Client.id))

        if search:
            term = f"%{search.strip()}%"
            condition = or_(
                Client.full_name.ilike(term),
                Client.email.ilike(term),
                Client.phone.ilike(term),
                Client.company.ilike(term),
                Client.telegram.ilike(term),
                Client.discord.ilike(term),
                Client.description.ilike(term),
            )
            stmt = stmt.where(condition)
            count_stmt = count_stmt.where(condition)

        if company and company != "all":
            stmt = stmt.where(Client.company == company)
            count_stmt = count_stmt.where(Client.company == company)

        if status and status != "all":
            stmt = stmt.where(Client.status == status)
            count_stmt = count_stmt.where(Client.status == status)

        sort_map = {
            "newest": desc(Client.created_at),
            "oldest": asc(Client.created_at),
            "name_asc": asc(Client.full_name),
            "name_desc": desc(Client.full_name),
            "company_asc": asc(Client.company),
        }
        stmt = stmt.order_by(sort_map.get(sort, desc(Client.created_at)))
        stmt = stmt.offset(offset).limit(limit)

        clients = list(self.session.scalars(stmt).all())
        total = self.session.scalar(count_stmt) or 0
        return clients, total

    def create(self, data: dict) -> Client:
        client = Client(**data)
        self.session.add(client)
        self.session.flush()
        return client

    def update(self, client_id: int, data: dict) -> Optional[Client]:
        client = self.get_by_id(client_id)
        if not client:
            return None
        for key, value in data.items():
            if hasattr(client, key):
                setattr(client, key, value)
        client.updated_at = datetime.now(timezone.utc)
        self.session.flush()
        return client

    def delete(self, client_id: int) -> bool:
        client = self.get_by_id(client_id)
        if not client:
            return False
        self.session.delete(client)
        return True

    def get_companies(self) -> list[tuple[str, int]]:
        stmt = (
            select(Client.company, func.count(Client.id))
            .where(Client.company != "")
            .group_by(Client.company)
            .order_by(desc(func.count(Client.id)))
        )
        return [(row[0], row[1]) for row in self.session.execute(stmt).all()]

    def get_status_counts(self) -> dict[str, int]:
        stmt = select(Client.status, func.count(Client.id)).group_by(Client.status)
        return {row[0]: row[1] for row in self.session.execute(stmt).all()}

    def get_total_count(self) -> int:
        return self.session.scalar(select(func.count(Client.id))) or 0

    def get_recent(self, limit: int = 5) -> list[Client]:
        stmt = select(Client).order_by(desc(Client.created_at)).limit(limit)
        return list(self.session.scalars(stmt).all())

    def get_unique_companies(self) -> list[str]:
        stmt = (
            select(Client.company)
            .where(Client.company != "")
            .distinct()
            .order_by(Client.company)
        )
        return [row[0] for row in self.session.execute(stmt).all()]


class NoteRepository:
    def __init__(self, session: Session):
        self.session = session

    def get_by_id(self, note_id: int) -> Optional[Note]:
        return self.session.get(Note, note_id)

    def get_for_client(self, client_id: int) -> list[Note]:
        stmt = (
            select(Note)
            .where(Note.client_id == client_id)
            .order_by(desc(Note.created_at))
        )
        return list(self.session.scalars(stmt).all())

    def create(self, client_id: int, content: str, author: str = "You") -> Note:
        note = Note(client_id=client_id, content=content, author=author)
        self.session.add(note)
        self.session.flush()
        return note

    def update(self, note_id: int, content: str) -> Optional[Note]:
        note = self.get_by_id(note_id)
        if not note:
            return None
        note.content = content
        note.updated_at = datetime.now(timezone.utc)
        self.session.flush()
        return note

    def delete(self, note_id: int) -> bool:
        note = self.get_by_id(note_id)
        if not note:
            return False
        self.session.delete(note)
        return True
