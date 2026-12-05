"""FastAPI backend server for Horror Videos Studio."""

from __future__ import annotations

from pathlib import Path

from fastapi import BackgroundTasks, FastAPI, HTTPException
from fastapi.responses import FileResponse

from orchestration.production_manager import StudioProductionManager
from schemas.story import JobCreateRequest
from storage.json_repository import JsonStudioRepository

app = FastAPI(title="Horror Videos Dark Vector Reels Studio", version="2.0.0")
_repo = JsonStudioRepository()
_manager = StudioProductionManager(repository=_repo)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok", "style": "dark_vector_horror_reels", "storage": "json_and_google_sheets"}


@app.post("/jobs")
def create_production_job(req: JobCreateRequest, background: BackgroundTasks, async_run: bool = False) -> dict:
    if async_run:
        import uuid

        jid = f"studio_{uuid.uuid4().hex[:10]}"
        _repo.save_record("jobs", jid, {"job_id": jid, "status": "pending", "title": req.title or req.topic})
        background.add_task(_manager.produce_film, req, preset_job_id=jid)
        return {"job_id": jid, "status": "pending"}
    res = _manager.produce_film(req)
    return res.model_dump(mode="json")


@app.get("/jobs/{job_id}")
def get_job(job_id: str) -> dict:
    rec = _repo.load_record("jobs", job_id)
    if not rec:
        raise HTTPException(status_code=404, detail="Job not found")
    return rec


@app.get("/jobs/{job_id}/video")
def download_video(job_id: str) -> FileResponse:
    rec = _repo.load_record("jobs", job_id)
    if not rec or not rec.get("final_video_path"):
        raise HTTPException(status_code=404, detail="Video not ready")
    mp4 = Path(rec["final_video_path"])
    if not mp4.exists():
        raise HTTPException(status_code=404, detail="MP4 file missing")
    return FileResponse(path=mp4, media_type="video/mp4", filename=mp4.name)


@app.get("/stories")
def list_stories() -> list[dict]:
    return _repo.list_records("stories")
