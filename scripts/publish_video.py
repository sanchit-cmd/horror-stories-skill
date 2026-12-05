"""Approval-gated Google Drive video & cover uploader and Google Sheet updater."""

from __future__ import annotations

import argparse
import datetime as dt
import json
import subprocess
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT_DIR))

from storage.sync_manager import GoogleSheetsSyncManager  # noqa: E402


def _ls_json(folder_id: str) -> list[dict[str, object]]:
    ls_proc = subprocess.run(
        ["gdrive", "readonly", "ls", folder_id, "--json"],
        check=True,
        capture_output=True,
        text=True,
    )
    items = json.loads(ls_proc.stdout)
    if isinstance(items, dict):
        items = items.get("files", []) or items.get("items", [])
    return items if isinstance(items, list) else []


def _ensure_drive_subfolder(parent_id: str, folder_name: str) -> str:
    """Return existing subfolder ID by exact name under parent_id, or create one."""
    for item in _ls_json(parent_id):
        if item.get("name") == folder_name and "folder" in str(item.get("mimeType", "")):
            return str(item["id"])
    created = subprocess.run(
        ["gdrive", "mutate", "mkdir", folder_name, "--parent", parent_id, "--json"],
        check=True,
        capture_output=True,
        text=True,
    )
    try:
        data = json.loads(created.stdout)
        if isinstance(data, dict) and data.get("id"):
            return str(data["id"])
    except json.JSONDecodeError:
        pass
    for item in _ls_json(parent_id):
        if item.get("name") == folder_name and "folder" in str(item.get("mimeType", "")):
            return str(item["id"])
    raise RuntimeError(f"Folder {folder_name!r} was created under {parent_id} but ID could not be resolved.")


def _upload_or_update_file(local_path: Path, parent_id: str, mime_type: str | None = None) -> tuple[str, str]:
    """Upload file to Drive subfolder (or update in-place if same name exists); returns (file_id, webViewLink)."""
    existing_id = ""
    for item in _ls_json(parent_id):
        if item.get("name") == local_path.name:
            existing_id = str(item.get("id", ""))
            break

    if existing_id:
        cmd = ["gdrive", "mutate", "update", existing_id, str(local_path), "--json"]
    else:
        cmd = ["gdrive", "mutate", "upload", str(local_path), "--parent", parent_id, "--json"]

    up_proc = subprocess.run(cmd, check=True, capture_output=True, text=True)
    fid, link = existing_id, ""
    try:
        info = json.loads(up_proc.stdout)
        if isinstance(info, dict):
            fid = str(info.get("id", fid))
            link = str(info.get("webViewLink", "")).strip()
    except json.JSONDecodeError:
        pass
    if not fid:
        for item in _ls_json(parent_id):
            if item.get("name") == local_path.name:
                fid = str(item.get("id", ""))
                break
    if not link and fid:
        url_proc = subprocess.run(["gdrive", "readonly", "url", fid], check=True, capture_output=True, text=True)
        raw_url = url_proc.stdout.strip()
        for tok in raw_url.split():
            if tok.startswith("http"):
                link = tok
                break
    return fid, link


def main() -> int:
    parser = argparse.ArgumentParser(description="Upload an APPROVED final Reel MP4 & cover JPG to Google Drive and sync Sheet.")
    parser.add_argument("video_folder")
    args = parser.parse_args()

    vdir = Path(args.video_folder)
    if not vdir.is_absolute():
        vdir = ROOT_DIR / vdir
    meta_path = vdir / "meta.json"
    meta = json.loads(meta_path.read_text(encoding="utf-8"))
    if meta.get("status") not in ("Approved", "Uploaded"):
        print(f"Blocked upload: {vdir.name} status is {meta.get('status')!r}, must be 'Approved'.", file=sys.stderr)
        return 1

    final_mp4 = vdir / "output" / "final.mp4"
    if not final_mp4.exists():
        print(f"Missing final MP4 at {final_mp4}", file=sys.stderr)
        return 1
    cover_jpg = vdir / "output" / "cover.jpg"

    cfg = json.loads((ROOT_DIR / "config.json").read_text(encoding="utf-8"))
    videos_root_id = cfg["google_drive"]["videos_folder_id"]
    subfolder_id = _ensure_drive_subfolder(videos_root_id, vdir.name)

    video_fid, video_link = _upload_or_update_file(final_mp4, subfolder_id, mime_type="video/mp4")
    cover_fid, cover_link = ("", "")
    if cover_jpg.exists():
        cover_fid, cover_link = _upload_or_update_file(cover_jpg, subfolder_id, mime_type="image/jpeg")

    today = dt.date.today().isoformat()
    meta["status"] = "Uploaded"
    meta.setdefault("created_date", today)
    meta.setdefault("approved_date", today)
    meta["upload_date"] = today
    meta["gdrive_folder_id"] = subfolder_id
    meta["gdrive_video_id"] = video_fid
    meta["gdrive_video_link"] = video_link
    if cover_link:
        meta["gdrive_cover_id"] = cover_fid
        meta["cover_photo_link"] = cover_link
    meta_path.write_text(json.dumps(meta, indent=2), encoding="utf-8")

    dur_sec = float(meta.get("duration_sec", 0.0) or 0.0)
    dur_fmt = f"{int(dur_sec // 60):02d}:{int(round(dur_sec % 60)):02d}" if dur_sec > 0 else ""

    synced = GoogleSheetsSyncManager().sync_video_tracker_row(
        {
            "video_id": meta.get("video_id", ""),
            "title": meta.get("title", ""),
            "topic": meta.get("topic", "Rules Horror"),
            "format": meta.get("format", "Reel (9:16)"),
            "status": meta["status"],
            "summary": meta.get("summary", ""),
            "duration": dur_fmt,
            "gdrive_video_link": video_link,
            "cover_photo_link": cover_link,
            "created_date": meta.get("created_date", today),
            "approved_date": meta.get("approved_date", today),
            "upload_date": today,
            "notes": meta.get("notes", ""),
        }
    )
    meta["sheets_synced"] = synced
    meta_path.write_text(json.dumps(meta, indent=2), encoding="utf-8")

    print(json.dumps({
        "video_id": meta.get("video_id", ""),
        "status": meta["status"],
        "gdrive_folder_id": subfolder_id,
        "gdrive_video_link": video_link,
        "cover_photo_link": cover_link,
        "sheets_synced": synced,
    }, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
