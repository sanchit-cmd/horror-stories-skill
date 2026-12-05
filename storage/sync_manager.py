"""Non-blocking Google Sheets 8-tab mirror synchronization via gsheets CLI."""

from __future__ import annotations

import datetime as dt
import json
import subprocess
import tempfile
from pathlib import Path
from typing import Any

ROOT_DIR = Path(__file__).resolve().parent.parent
CONFIG_PATH = ROOT_DIR / "config.json"


class GoogleSheetsSyncManager:
    """Mirrors local JSON production records into Google Sheets without blocking offline runs."""

    def __init__(self, config_path: Path | None = None) -> None:
        cfg_file = config_path or CONFIG_PATH
        cfg = json.loads(cfg_file.read_text(encoding="utf-8")) if cfg_file.exists() else {}
        gs = cfg.get("google_sheet", {})
        self.spreadsheet_id: str = gs.get("spreadsheet_id", "")

    def _run_batch(self, ops: list[dict[str, Any]]) -> bool:
        if not self.spreadsheet_id or not ops:
            return False
        tmp_path: Path | None = None
        try:
            with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False, encoding="utf-8") as fh:
                json.dump(ops, fh)
                tmp_path = Path(fh.name)
            subprocess.run(
                ["gsheets", "mutate", "batch", self.spreadsheet_id, "-f", str(tmp_path)],
                check=True,
                capture_output=True,
                text=True,
                timeout=20,
            )
            return True
        except Exception:
            return False
        finally:
            if tmp_path is not None:
                tmp_path.unlink(missing_ok=True)

    def write_rows(self, range_name: str, rows: list[list[Any]], *, dry_run: bool = False) -> bool:
        if dry_run or not self.spreadsheet_id:
            return False
        clean_rows = [[str(v) for v in row] for row in rows]
        return self._run_batch([{"op": "write", "range": range_name, "data": clean_rows}])

    def append_row(self, tab_name: str, values: list[Any], *, dry_run: bool = False) -> bool:
        if dry_run or not self.spreadsheet_id:
            return False
        clean_row = [str(v) for v in values]
        return self._run_batch([{"op": "append", "range": f"{tab_name}!A1", "data": [clean_row]}])

    def _find_row_index(self, tab_name: str, col_a_value: str) -> int | None:
        """Return 1-based sheet row number if col_a_value exists below header, else None."""
        try:
            proc = subprocess.run(
                ["gsheets", "readonly", "read", self.spreadsheet_id, f"{tab_name}!A:A", "--json"],
                check=True,
                capture_output=True,
                text=True,
                timeout=15,
            )
            payload = json.loads(proc.stdout)
            rows = (
                payload.get("values") or payload.get("rows") or []
                if isinstance(payload, dict)
                else (payload if isinstance(payload, list) else [])
            )
            for idx, row in enumerate(rows, start=1):
                if idx == 1:
                    continue
                val = str(row[0]).strip() if isinstance(row, list) and row else str(row).strip()
                if val == col_a_value:
                    return idx
        except Exception:
            return None
        return None

    def sync_video_tracker_row(self, video_row: dict[str, Any], *, dry_run: bool = False) -> bool:
        """Insert or update a full 13-column row in the `Videos` tracker tab (A..M)."""
        if dry_run or not self.spreadsheet_id:
            return False
        video_id = str(video_row.get("video_id", "")).strip()
        row_values = [
            video_id,
            video_row.get("title", ""),
            video_row.get("topic", "Rules Horror"),
            video_row.get("format", "Reel (9:16)"),
            video_row.get("status", "Ready for Review"),
            video_row.get("summary", ""),
            video_row.get("duration", ""),
            video_row.get("gdrive_video_link", ""),
            video_row.get("cover_photo_link", ""),
            video_row.get("created_date", dt.date.today().isoformat()),
            video_row.get("approved_date", ""),
            video_row.get("upload_date", ""),
            video_row.get("notes", ""),
        ]
        existing_row = self._find_row_index("Videos", video_id) if video_id else None
        if existing_row is not None:
            return self.write_rows(f"Videos!A{existing_row}:M{existing_row}", [row_values], dry_run=dry_run)
        return self.append_row("Videos", row_values, dry_run=dry_run)

    def sync_production_summary(self, summary_row: dict[str, Any]) -> bool:
        return self.append_row(
            "Productions",
            [
                summary_row.get("production_id", ""),
                summary_row.get("video_id", ""),
                summary_row.get("status", ""),
                summary_row.get("tts_provider_used", ""),
                summary_row.get("review_rounds", ""),
                f"QC {summary_row.get('review_score', '')}",
                summary_row.get("final_video_path", ""),
                dt.date.today().isoformat(),
            ],
        )
