"""Layer 3: Quality Control Layer delegating actual MP4/audio inspection to VideoReviewerAgent."""

from __future__ import annotations

from pathlib import Path

from agents.reviewer import VideoReviewerAgent
from schemas.production import CreativeSpecPackage, MediaExecutionResult, ReviewReport


class QualityControlLayer:
    def __init__(self) -> None:
        self.reviewer = VideoReviewerAgent()

    def review(
        self,
        spec: CreativeSpecPackage,
        media: MediaExecutionResult,
        *,
        round_number: int = 1,
    ) -> ReviewReport:
        return self.reviewer.inspect_rendered_video(
            production_id=spec.production_id,
            round_number=round_number,
            mp4_path=Path(media.final_video_path),
            hyperframes_dir=Path(media.hyperframes_project_dir),
            scenes=spec.scenes,
        )
