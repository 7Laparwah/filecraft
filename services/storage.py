from __future__ import annotations

import os
import shutil
import time
import uuid
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any


BASE_TEMP_DIR = Path(__file__).resolve().parent.parent / "temp_outputs"
BASE_TEMP_DIR.mkdir(parents=True, exist_ok=True)

TTL_SECONDS = 3600  # 1 hour retention for generated files


@dataclass
class StoredFile:
    file_id: str
    path: Path
    filename: str
    media_type: str
    created_at: float = field(default_factory=time.time)


class OutputStore:
    """In-memory index of generated output files with automatic TTL cleanup."""

    def __init__(self, root: Path = BASE_TEMP_DIR) -> None:
        self.root = root
        self.root.mkdir(parents=True, exist_ok=True)
        self._items: dict[str, StoredFile] = {}

    def cleanup_expired(self) -> None:
        now = time.time()
        expired_ids = [
            fid for fid, item in self._items.items()
            if now - item.created_at > TTL_SECONDS
        ]
        for fid in expired_ids:
            item = self._items.pop(fid, None)
            if item and item.path.exists():
                try:
                    if item.path.parent != self.root and item.path.parent.exists():
                        shutil.rmtree(item.path.parent, ignore_errors=True)
                    else:
                        item.path.unlink(missing_ok=True)
                except OSError:
                    pass

    def register_bytes(
        self,
        data: bytes,
        filename: str,
        media_type: str,
    ) -> StoredFile:
        self.cleanup_expired()
        file_id = uuid.uuid4().hex
        safe_name = os.path.basename(filename) or f"output_{file_id}"
        job_dir = self.root / file_id
        job_dir.mkdir(parents=True, exist_ok=True)
        out_path = job_dir / safe_name
        out_path.write_bytes(data)
        record = StoredFile(
            file_id=file_id,
            path=out_path,
            filename=safe_name,
            media_type=media_type,
        )
        self._items[file_id] = record
        return record

    def get(self, file_id: str) -> StoredFile | None:
        self.cleanup_expired()
        return self._items.get(file_id)


store = OutputStore()


def human_size(num_bytes: int) -> str:
    size = float(num_bytes)
    for unit in ("B", "KB", "MB", "GB"):
        if size < 1024 or unit == "GB":
            return f"{size:.1f} {unit}" if unit != "B" else f"{int(size)} B"
        size /= 1024
    return f"{num_bytes} B"


def build_result_payload(
    record: StoredFile,
    original_bytes: int,
    stats: dict[str, Any] | None = None,
    previews: list[dict[str, str]] | None = None,
) -> dict[str, Any]:
    out_bytes = record.path.stat().st_size if record.path.exists() else 0
    saved_pct = 0.0
    if original_bytes > 0 and out_bytes < original_bytes:
        saved_pct = round(((original_bytes - out_bytes) / original_bytes) * 100, 1)

    return {
        "file_id": record.file_id,
        "filename": record.filename,
        "download_url": f"/api/download/{record.file_id}",
        "original_size": original_bytes,
        "original_size_human": human_size(original_bytes),
        "output_size": out_bytes,
        "output_size_human": human_size(out_bytes),
        "saved_percent": saved_pct,
        "stats": stats or {},
        "previews": previews or [],
    }
