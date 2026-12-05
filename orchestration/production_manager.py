"""Three-Layer Multi-Agent Horror Film Production Manager."""

from __future__ import annotations

import datetime as dt
import json
import re
import shutil
import uuid
from pathlib import Path

from layers.creative_intelligence import CreativeIntelligenceLayer
from layers.media_execution import MediaExecutionLayer
from layers.quality_control import QualityControlLayer
from orchestration.review_loop import BoundedReviewLoop
from schemas.narration import StoryScriptInput
from schemas.production import ProductionJobResult
from schemas.story import JobCreateRequest, JobStatus
from services.story_critic import StoryCriticService
from services.story_writer import StoryWriterService, write_script_markdown
from storage.json_repository import JsonStudioRepository
from storage.sync_manager import GoogleSheetsSyncManager

ROOT_DIR = Path(__file__).resolve().parent.parent
TEMPLATE_DIR = ROOT_DIR / "templates" / "video-project"
VIDEOS_DIR = ROOT_DIR / "videos"


def _slugify(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-") or "horror-reel"


def _next_video_id(videos_root: Path) -> str:
    max_num = 0
    if videos_root.exists():
        for entry in videos_root.iterdir():
            if entry.is_dir() and "_" in entry.name:
                m = re.match(r"^HV-(\d+)$", entry.name.split("_", 1)[0])
                if m:
                    max_num = max(max_num, int(m.group(1)))
    return f"HV-{max_num + 1:03d}"


class StudioProductionManager:
    """Coordinates Story/Hooks -> Script Approval -> Layer 1 Creative -> Layer 2 Render -> Layer 3 QC."""

    def __init__(
        self,
        *,
        repository: JsonStudioRepository | None = None,
        videos_root: Path | None = None,
        max_review_rounds: int = 3,
    ) -> None:
        self.repo = repository or JsonStudioRepository()
        self.sheets = GoogleSheetsSyncManager()
        self.videos_root = videos_root or VIDEOS_DIR
        self.writer = StoryWriterService()
        self.critic = StoryCriticService()
        self.max_review_rounds = max_review_rounds

    def produce_film(self, req: JobCreateRequest, *, preset_job_id: str | None = None) -> ProductionJobResult:
        job_id = preset_job_id or f"studio_{uuid.uuid4().hex[:10]}"
        production_id = f"prod_{uuid.uuid4().hex[:8]}"
        today = dt.date.today().isoformat()

        if req.existing_video_folder:
            video_dir = Path(req.existing_video_folder)
            if not video_dir.is_absolute():
                video_dir = ROOT_DIR / video_dir
            video_id = video_dir.name.split("_", 1)[0]
        else:
            video_id = _next_video_id(self.videos_root)
            slug = _slugify(req.title or req.topic or f"horror-{video_id.lower()}")
            video_dir = self.videos_root / f"{video_id}_{slug}"
            shutil.copytree(TEMPLATE_DIR, video_dir, dirs_exist_ok=True)

        prior_stories = self.repo.list_records("stories")
        prior_titles = [str(s.get("title", "")) for s in prior_stories]

        # Stages 1-5: Story Idea -> 5 Hooks -> Hook Score -> Complete Script -> Critic (or preserve exact user custom script)
        idea = self.writer.generate_idea(
            video_id=video_id,
            topic=req.topic or req.title or "Custom horror reel",
            title_override=req.title or req.series_label,
            category=req.category,
            narration_profile=req.narration_profile,
            prior_stories=prior_stories,
        )
        if req.custom_script_text.strip():
            raw_blocks = [b.strip() for b in re.split(r"\n\s*\n+|\n---\n", req.custom_script_text.strip()) if b.strip()]
            if len(raw_blocks) == 1:
                # Split single block cleanly by sentences into 5 structural narrative beats
                sents = [s.strip() for s in re.split(r"(?<=[.!?])\s+", raw_blocks[0]) if s.strip()]
                if len(sents) >= 5:
                    n = len(sents)
                    b_hook = sents[0]
                    b_setup = " ".join(sents[1 : max(2, n // 3)])
                    b_esc = " ".join(sents[max(2, n // 3) : max(3, (2 * n) // 3)])
                    b_cli = " ".join(sents[max(3, (2 * n) // 3) : n - 1])
                    b_end = sents[-1]
                else:
                    padded = (sents + [""] * 5)[:5]
                    b_hook, b_setup, b_esc, b_cli, b_end = padded[0], padded[1] or padded[0], padded[2] or "", padded[3] or "", padded[4] or ""
            else:
                b_hook = raw_blocks[0]
                b_setup = raw_blocks[1] if len(raw_blocks) > 1 else ""
                b_esc = " ".join(raw_blocks[2:-2]) if len(raw_blocks) > 4 else (raw_blocks[2] if len(raw_blocks) > 2 else "")
                b_cli = raw_blocks[-2] if len(raw_blocks) > 3 else ""
                b_end = raw_blocks[-1] if len(raw_blocks) > 2 else ""

            full_words = len(req.custom_script_text.split())
            hooks = self.writer.generate_hooks(idea)
            hook_eval = self.critic.evaluate_hooks(hooks)
            from schemas.story import StoryQualityReport, WrittenStory

            clean_story = WrittenStory(
                video_id=video_id,
                title=idea.title,
                hook=b_hook,
                setup=b_setup,
                escalation=b_esc,
                climax=b_cli,
                ending=b_end,
                word_count=full_words,
                central_mystery=idea.central_mystery,
                main_source_of_fear="User-authored custom horror script",
                escalation_mechanism="Beat-by-beat progression synced directly to supplied script & audio",
                final_twist=b_end,
            )
            quality = StoryQualityReport(
                hook_strength=9,
                suspense=9,
                originality=9,
                story_logic=9,
                ending=9,
                overall_reel_potential=9,
                passed=True,
                issues=[],
                revision_applied=False,
            )
        else:
            hooks = self.writer.generate_hooks(idea)
            hook_eval = self.critic.evaluate_hooks(hooks)
            draft_story = self.writer.write_story(idea, hook_eval.selected_hook_text)
            quality, clean_story = self.critic.evaluate_story(draft_story, prior_titles=prior_titles)

        script_path = video_dir / "script.md"
        write_script_markdown(
            script_path,
            idea=idea,
            hooks=hooks,
            hook_eval=hook_eval.model_dump(mode="json"),
            story=clean_story,
            quality=quality.model_dump(mode="json"),
            created_date=today,
        )
        self.repo.save_record(
            "stories",
            video_id,
            {
                "video_id": video_id,
                "idea": idea.model_dump(mode="json"),
                "hooks": [h.model_dump(mode="json") for h in hooks],
                "hook_eval": hook_eval.model_dump(mode="json"),
                "story": clean_story.model_dump(mode="json"),
                "quality": quality.model_dump(mode="json"),
            },
        )

        # Script approval gate before visual & audio execution
        if not req.auto_approve_script:
            meta_file = video_dir / "meta.json"
            meta = json.loads(meta_file.read_text(encoding="utf-8")) if meta_file.exists() else {}
            meta.update({"video_id": video_id, "title": idea.title, "subgenre": idea.subgenre, "status": "Scripting", "summary": idea.summary, "created_date": today})
            meta_file.write_text(json.dumps(meta, indent=2), encoding="utf-8")
            result = ProductionJobResult(
                job_id=job_id,
                production_id=production_id,
                video_id=video_id,
                title=idea.title,
                status=JobStatus.AWAITING_SCRIPT_APPROVAL.value,
                video_folder=str(video_dir),
                script_path=str(script_path),
                final_video_path="",
                review_rounds=0,
                approved_by_qc=False,
                review_score=0.0,
                tts_provider_used=req.tts_provider,
            )
            self.repo.save_record("jobs", job_id, result.model_dump(mode="json"))
            return result

        # Layer 1: Creative Intelligence
        script_in = StoryScriptInput(
            story_id=video_id,
            title=idea.title,
            narration_profile=idea.narration_profile,
            target_duration_sec=req.target_duration_sec,
            hook=clean_story.hook,
            setup=clean_story.setup,
            escalation=clean_story.escalation,
            climax=clean_story.climax,
            ending=clean_story.ending,
            ambience_hint=idea.ambience_hint,
        )
        spec = CreativeIntelligenceLayer().build_creative_specification(
            idea=idea,
            script_input=script_in,
            production_id=production_id,
            use_llm=False,
        )
        self.repo.save_record("productions", production_id, spec.model_dump(mode="json"))
        self.repo.save_record("agents", production_id, {"messages": [m.model_dump(mode="json") for m in spec.agent_messages], "task_ids": spec.agent_task_ids})
        self.repo.save_record("scenes", production_id, {"scenes": [s.model_dump(mode="json") for s in spec.scenes]})

        # Layer 2 + Layer 3 Bounded Review Loop
        media_layer = MediaExecutionLayer(tts_provider_name=req.tts_provider, voice_id=req.voice_id)
        qc_layer = QualityControlLayer()
        media, reviews = BoundedReviewLoop(max_rounds=self.max_review_rounds).run(
            spec=spec,
            media_layer=media_layer,
            qc_layer=qc_layer,
            video_dir=video_dir,
            external_audio_path=req.custom_audio_path,
        )

        final_review = reviews[-1]
        self.repo.save_record("assets", production_id, {"records": [r.model_dump(mode="json") for r in media.asset_records]})
        self.repo.save_record("reviews", production_id, {"reports": [r.model_dump(mode="json") for r in reviews]})

        meta_file = video_dir / "meta.json"
        meta = json.loads(meta_file.read_text(encoding="utf-8")) if meta_file.exists() else {}
        meta.update(
            {
                "video_id": video_id,
                "title": idea.title,
                "subgenre": idea.subgenre,
                "format": "Reel (9:16)",
                "status": "Ready for Review" if final_review.approved else "Editing",
                "summary": idea.summary,
                "duration_sec": media.total_duration_sec,
                "local_folder": str(video_dir.relative_to(ROOT_DIR)) if video_dir.is_relative_to(ROOT_DIR) else str(video_dir),
                "created_date": today,
            }
        )
        meta_file.write_text(json.dumps(meta, indent=2), encoding="utf-8")

        result = ProductionJobResult(
            job_id=job_id,
            production_id=production_id,
            video_id=video_id,
            title=idea.title,
            status=JobStatus.COMPLETED.value if final_review.approved else JobStatus.FAILED.value,
            video_folder=str(video_dir),
            script_path=str(script_path),
            final_video_path=media.final_video_path,
            cover_image_path=media.cover_image_path,
            review_rounds=len(reviews),
            approved_by_qc=final_review.approved,
            review_score=final_review.score,
            tts_provider_used=media.tts_provider_used,
            sheets_synced=False,
        )
        result.sheets_synced = self.sheets.sync_production_summary(result.model_dump(mode="json"))
        self.repo.save_record("jobs", job_id, result.model_dump(mode="json"))
        return result
