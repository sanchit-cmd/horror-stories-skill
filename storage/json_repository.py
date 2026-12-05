"""Local-first JSON storage repository for stories, productions, scenes, reviews, and jobs."""

from __future__ import annotations

import json
import os
import tempfile
from pathlib import Path
from typing import Any

ROOT_DIR = Path(__file__).resolve().parent.parent
DEFAULT_DATA_DIR = ROOT_DIR / "storage" / "data"


def _atomic_write_json(path: Path, payload: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile("w", dir=path.parent, suffix=".tmp", delete=False, encoding="utf-8") as tmp:
        json.dump(payload, tmp, indent=2, default=str)
        tmp_path = Path(tmp.name)
    os.replace(tmp_path, path)


class JsonStudioRepository:
    """Thread/crash-safe local JSON persistence across all studio collections."""

    COLLECTIONS = ("stories", "productions", "agents", "scenes", "assets", "reviews", "revisions", "jobs")

    def __init__(self, data_dir: Path | None = None) -> None:
        self.data_dir = Path(data_dir or DEFAULT_DATA_DIR)
        for col in self.COLLECTIONS:
            (self.data_dir / col).mkdir(parents=True, exist_ok=True)

    def save_record(self, collection: str, record_id: str, data: dict[str, Any]) -> Path:
        if collection not in self.COLLECTIONS:
            raise ValueError(f"Unknown collection: {collection}")
        dest = self.data_dir / collection / f"{record_id}.json"
        _atomic_write_json(dest, data)
        return dest

    def load_record(self, collection: str, record_id: str) -> dict[str, Any] | None:
        dest = self.data_dir / collection / f"{record_id}.json"
        if not dest.exists():
            return None
        return json.loads(dest.read_text(encoding="utf-8"))

    def list_records(self, collection: str) -> list[dict[str, Any]]:
        folder = self.data_dir / collection
        if not folder.exists():
            return []
        rows: list[dict[str, Any]] = []
        for p in sorted(folder.glob("*.json")):
            try:
                rows.append(json.loads(p.read_text(encoding="utf-8")))
            except Exception:
                continue
        return rows
