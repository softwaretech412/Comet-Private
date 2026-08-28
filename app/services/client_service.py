"""Client business logic service."""

from __future__ import annotations

from typing import Optional

from pydantic import ValidationError

from app.database.database import get_session
from app.database.models import Client, Note
from app.database.repository import ClientRepository, NoteRepository
from app.schemas import ClientCreate, ClientUpdate, NoteCreate
from app.services.image_service import ImageService


class ClientService:
    def __init__(self):
        self.image_service = ImageService()

    def list_clients(
        self,
        search: str = "",
        company: str = "",
        status: str = "",
        sort: str = "newest",
        offset: int = 0,
        limit: int = 25,
    ) -> tuple[list[Client], int]:
        with get_session() as session:
            repo = ClientRepository(session)
            clients, total = repo.get_all(search, company, status, sort, offset, limit)
            for client in clients:
                session.expunge(client)
            return clients, total

    def get_client(self, client_id: int) -> Optional[Client]:
        with get_session() as session:
            repo = ClientRepository(session)
            client = repo.get_by_id(client_id)
            if client:
                session.expunge(client)
                for note in client.notes:
                    session.expunge(note)
            return client

    def create_client(self, data: dict, photo_source: str = "") -> tuple[Optional[Client], str]:
        try:
            validated = ClientCreate(**data)
        except ValidationError as e:
            return None, str(e.errors()[0]["msg"])

        payload = validated.model_dump()

        with get_session() as session:
            repo = ClientRepository(session)
            client = repo.create(payload)
            session.flush()

            if photo_source:
                try:
                    photo_path = self.image_service.save_client_photo(photo_source, client.id)
                    client = repo.update(client.id, {"photo_path": photo_path})
                except (ValueError, FileNotFoundError) as e:
                    repo.delete(client.id)
                    return None, str(e)

            session.refresh(client)
            session.expunge(client)
            return client, ""

    def update_client(
        self, client_id: int, data: dict, photo_source: str = "", remove_photo: bool = False
    ) -> tuple[Optional[Client], str]:
        try:
            validated = ClientUpdate(**data)
        except ValidationError as e:
            return None, str(e.errors()[0]["msg"])

        payload = {k: v for k, v in validated.model_dump(exclude_unset=True).items() if v is not None}

        with get_session() as session:
            repo = ClientRepository(session)
            existing = repo.get_by_id(client_id)
            if not existing:
                return None, "Client not found."

            if remove_photo:
                self.image_service.delete_photos_for_client(client_id)
                if existing.photo_path:
                    self.image_service.delete_photo(existing.photo_path)
                payload["photo_path"] = ""

            elif photo_source:
                if existing.photo_path:
                    self.image_service.delete_photo(existing.photo_path)
                self.image_service.delete_photos_for_client(client_id)
                try:
                    photo_path = self.image_service.save_client_photo(photo_source, client_id)
                    payload["photo_path"] = photo_path
                except (ValueError, FileNotFoundError) as e:
                    return None, str(e)

            client = repo.update(client_id, payload)
            session.refresh(client)
            for note in client.notes:
                session.expunge(note)
            session.expunge(client)
            return client, ""

    def delete_client(self, client_id: int) -> tuple[bool, str]:
        with get_session() as session:
            repo = ClientRepository(session)
            client = repo.get_by_id(client_id)
            if not client:
                return False, "Client not found."
            photo_path = client.photo_path
            success = repo.delete(client_id)
            if success:
                if photo_path:
                    self.image_service.delete_photo(photo_path)
                self.image_service.delete_photos_for_client(client_id)
            return success, ""

    def update_status(self, client_id: int, status: str) -> tuple[Optional[Client], str]:
        return self.update_client(client_id, {"status": status})

    def get_companies(self) -> list[tuple[str, int]]:
        with get_session() as session:
            return ClientRepository(session).get_companies()

    def get_unique_companies(self) -> list[str]:
        with get_session() as session:
            return ClientRepository(session).get_unique_companies()

    def get_dashboard_stats(self) -> dict:
        with get_session() as session:
            repo = ClientRepository(session)
            status_counts = repo.get_status_counts()
            recent = repo.get_recent(5)
            for client in recent:
                session.expunge(client)
            return {
                "total": repo.get_total_count(),
                "active": status_counts.get("active", 0),
                "pending": status_counts.get("pending", 0),
                "in_progress": status_counts.get("in_progress", 0),
                "completed": status_counts.get("completed", 0),
                "inactive": status_counts.get("inactive", 0),
                "companies": repo.get_companies()[:5],
                "recent": recent,
            }

    def add_note(self, client_id: int, content: str, author: str = "You") -> tuple[Optional[Note], str]:
        try:
            validated = NoteCreate(content=content)
        except ValidationError as e:
            return None, str(e.errors()[0]["msg"])

        with get_session() as session:
            client = ClientRepository(session).get_by_id(client_id)
            if not client:
                return None, "Client not found."
            note = NoteRepository(session).create(client_id, validated.content, author)
            session.refresh(note)
            session.expunge(note)
            return note, ""

    def update_note(self, note_id: int, content: str) -> tuple[Optional[Note], str]:
        try:
            validated = NoteCreate(content=content)
        except ValidationError as e:
            return None, str(e.errors()[0]["msg"])

        with get_session() as session:
            note = NoteRepository(session).update(note_id, validated.content)
            if not note:
                return None, "Note not found."
            session.refresh(note)
            session.expunge(note)
            return note, ""

    def delete_note(self, note_id: int) -> bool:
        with get_session() as session:
            return NoteRepository(session).delete(note_id)

    def get_notes(self, client_id: int) -> list[Note]:
        with get_session() as session:
            notes = NoteRepository(session).get_for_client(client_id)
            for n in notes:
                session.expunge(n)
            return notes
