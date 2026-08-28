"""Image processing and storage — one file per client."""

from __future__ import annotations

from pathlib import Path

from PIL import Image, UnidentifiedImageError

from app.utils.constants import PHOTO_MAX_SIZE, SUPPORTED_IMAGE_EXTENSIONS
from app.utils.helpers import get_photos_dir


class ImageService:
    def save_client_photo(self, source_path: str, client_id: int) -> str:
        """Resize and save a single photo for the client. Replaces any existing photo."""
        source = Path(source_path)
        if not source.exists():
            raise FileNotFoundError(f"Image not found: {source_path}")

        ext = source.suffix.lower()
        if ext not in SUPPORTED_IMAGE_EXTENSIONS:
            raise ValueError(f"Unsupported image format: {ext}")

        self.delete_photos_for_client(client_id)

        dest = get_photos_dir() / f"{client_id}{ext}"
        self._save_resized(source, dest)
        return str(dest)

    def _save_resized(self, source: Path, dest: Path) -> None:
        try:
            with Image.open(source) as img:
                if img.mode in ("P", "RGBA"):
                    img = img.convert("RGBA")
                else:
                    img = img.convert("RGB")
                img.thumbnail((PHOTO_MAX_SIZE, PHOTO_MAX_SIZE), Image.Resampling.LANCZOS)
                if dest.suffix.lower() in (".jpg", ".jpeg"):
                    if img.mode == "RGBA":
                        img = img.convert("RGB")
                    img.save(dest, quality=85)
                else:
                    img.save(dest, quality=85)
        except UnidentifiedImageError as exc:
            raise ValueError("Invalid or corrupted image file.") from exc

    def delete_photo(self, photo_path: str) -> None:
        """Delete a photo file by its stored path."""
        if not photo_path:
            return
        path = Path(photo_path)
        if path.exists():
            try:
                path.unlink()
            except OSError:
                pass

    def delete_photos_for_client(self, client_id: int) -> None:
        """Remove all photo files belonging to a client (any extension)."""
        photos_dir = get_photos_dir()
        for path in photos_dir.glob(f"{client_id}.*"):
            try:
                path.unlink()
            except OSError:
                pass
