"""Bounded Layer-3 QC Review & Targeted Scene Regeneration Loop (max 3 rounds)."""

from __future__ import annotations

from pathlib import Path

from layers.media_execution import MediaExecutionLayer
from layers.quality_control import QualityControlLayer
from schemas.production import CreativeSpecPackage, MediaExecutionResult, ReviewReport


class BoundedReviewLoop:
    def __init__(self, max_rounds: int = 3) -> None:
        self.max_rounds = max(1, max_rounds)

    def run(
        self,
        *,
        spec: CreativeSpecPackage,
        media_layer: MediaExecutionLayer,
        qc_layer: QualityControlLayer,
        video_dir: Path,
        external_audio_path: str | Path | None = None,
    ) -> tuple[MediaExecutionResult, list[ReviewReport]]:
        scene_versions = {sc.scene_id: 1 for sc in spec.scenes}
        audio_version = 1
        target_regen: set[str] | None = None
        reports: list[ReviewReport] = []
        media: MediaExecutionResult | None = None

        for round_num in range(1, self.max_rounds + 1):
            media = media_layer.execute(
                spec,
                video_dir,
                scene_versions=scene_versions,
                target_regen_scenes=target_regen,
                audio_version=audio_version,
                external_audio_path=external_audio_path,
            )
            report = qc_layer.review(spec, media, round_number=round_num)
            reports.append(report)
            if report.approved:
                return media, reports

            target_regen = set(report.target_regeneration_scenes)
            for sid in target_regen:
                scene_versions[sid] = scene_versions.get(sid, 1) + 1
            if any(iss.category == "audio" for iss in report.issues):
                audio_version += 1

        assert media is not None
        return media, reports
