"""CLI to scaffold a new HV-XXX video folder and append a row to Google Sheets."""

from __future__ import annotations

import argparse
import datetime as dt
import json
import re
import shutil
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT_DIR))

from storage.sync_manager import GoogleSheetsSyncManager  # noqa: E402


def main() -> int:
    parser = argparse.ArgumentParser(description="Create a new 9:16 horror Reel folder and log in Sheets.")
    parser.add_argument("--title", required=True)
    parser.add_argument("--subgenre", default="Second-Person Immersive")
    parser.add_argument("--format", default="Reel (9:16)")
    parser.add_argument("--summary", default="")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    videos_dir = ROOT_DIR / "videos"
    videos_dir.mkdir(parents=True, exist_ok=True)
    max_id = 0
    for d in videos_dir.iterdir():
        if d.is_dir():
            m = re.match(r"^HV-(\d+)", d.name)
            if m:
                max_id = max(max_id, int(m.group(1)))
    vid = f"HV-{max_id + 1:03d}"
    slug = re.sub(r"[^a-z0-9]+", "-", args.title.lower()).strip("-") or "horror-reel"
    dest = videos_dir / f"{vid}_{slug}"
    today = dt.date.today().isoformat()

    row = [vid, args.title, args.subgenre, args.format, "Idea", args.summary, "", str(dest.relative_to(ROOT_DIR)), "", today, "", "", ""]
    if args.dry_run:
        print(f"[DRY RUN] Would create folder: {dest}")
        print(f"[DRY RUN] Would append Sheet row: {json.dumps(row)}")
        return 0

    shutil.copytree(ROOT_DIR / "templates" / "video-project", dest)
    meta = json.loads((dest / "meta.json").read_text(encoding="utf-8"))
    meta.update({"video_id": vid, "title": args.title, "subgenre": args.subgenre, "format": args.format, "summary": args.summary, "local_folder": str(dest.relative_to(ROOT_DIR)), "created_date": today})
    (dest / "meta.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")

    synced = GoogleSheetsSyncManager().append_row("Videos", row)
    print(f"Created {dest} (sheets_synced={synced})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
