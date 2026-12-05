"""VideoProvider rendering & caching deterministic 2.5D Dark Vector silent scene clips via HyperFrames."""

from __future__ import annotations

import hashlib
import shutil
from pathlib import Path
from typing import Any

from rendering.hyperframes_renderer import HyperFramesRenderer
from schemas.production import SceneSpec

ROOT_DIR = Path(__file__).resolve().parent.parent
SCENE_CACHE_DIR = ROOT_DIR / "shared" / "cache" / "scenes"
VECTOR_ENGINE_DIR = ROOT_DIR / "rendering" / "vector_horror"


def _engine_fingerprint() -> str:
    h = hashlib.sha256()
    if VECTOR_ENGINE_DIR.exists():
        for p in sorted(VECTOR_ENGINE_DIR.glob("*.mjs")):
            h.update(p.name.encode("utf-8"))
            h.update(p.read_bytes())
    return h.hexdigest()[:12]


def scene_spec_to_vector_config(scene: SceneSpec, *, width: int = 1080, height: int = 1920, fps: int = 30) -> dict[str, Any]:
    """Translate a Layer-1 SceneSpec cleanly into a deterministic 2.5D vector scene timeline."""
    shots_cfg: list[dict[str, Any]] = []
    cursor = 0.0
    for idx, sh in enumerate(scene.shots or []):
        dur = max(0.8, round(float(sh.duration_sec), 3))
        shots_cfg.append(
            {
                "id": sh.shot_id,
                "preset": sh.preset,
                "start": round(cursor, 3),
                "end": round(cursor + dur, 3),
                "cameraMovement": sh.camera_movement or scene.camera.movement or "corridor_push",
                "keyLightSide": sh.key_light_side or scene.lighting.key_light_side or "left",
                "characterStyle": sh.character_style,
                "povHands": sh.pov_hands,
                "speechBubble": sh.speech_bubble,
                "pauseGuard": sh.pause_guard,
                "shadowGlance": sh.shadow_glance,
                "protagonistActing": sh.protagonist_acting,
                "protagonistExpr": sh.protagonist_expr,
                "entityAtDoor": sh.entity_at_door,
                "eyeGlowAlpha": sh.eye_glow_alpha,
                "doorPlaque": sh.door_plaque,
                "flickerHeavy": sh.flicker_heavy,
                "vfx": list(sh.vfx),
                "vfxIntensity": sh.vfx_intensity,
            }
        )
        cursor += dur

    if not shots_cfg:
        shots_cfg.append(
            {
                "id": f"{scene.scene_id}_shot_01",
                "preset": "train_corridor_berth",
                "start": 0.0,
                "end": round(float(scene.duration_sec), 3),
                "protagonistActing": "phone_hold",
                "protagonistExpr": "uneasy",
            }
        )
        cursor = float(scene.duration_sec)
    else:
        # Ensure shot timeline fills exact scene.duration_sec cleanly
        target_dur = max(0.8, round(float(scene.duration_sec), 3))
        scale = target_dur / max(0.1, cursor)
        t_cur = 0.0
        for s in shots_cfg:
            d = (s["end"] - s["start"]) * scale
            s["start"] = round(t_cur, 3)
            s["end"] = round(t_cur + d, 3)
            t_cur += d
        shots_cfg[-1]["end"] = target_dur

    total_dur = max(0.8, round(float(scene.duration_sec), 3))
    return {
        "title": f"{scene.scene_id} ({scene.stage.value})",
        "width": width,
        "height": height,
        "fps": fps,
        "duration": total_dur,
        "seed": 100 + scene.scene_number * 37,
        "environment": shots_cfg[0]["preset"],
        "shots": shots_cfg,
    }


class VectorHyperFramesVideoProvider:
    """Renders cached silent 1080x1920@30fps 2.5D Dark Vector scene clips cleanly through HyperFrames."""

    provider_name = "vector_hyperframes_2d"

    def __init__(self, cache_dir: Path | None = None) -> None:
        self.cache_dir = Path(cache_dir or SCENE_CACHE_DIR)
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        self.hf = HyperFramesRenderer()

    def render_scene_clip(
        self,
        scene: SceneSpec,
        output_clip_path: Path,
        work_root: Path,
        *,
        width: int = 1080,
        height: int = 1920,
        fps: int = 30,
        force: bool = False,
    ) -> tuple[Path, str, bool]:
        cfg = scene_spec_to_vector_config(scene, width=width, height=height, fps=fps)
        cache_key = hashlib.sha256(f"{_engine_fingerprint()}:{cfg}".encode("utf-8")).hexdigest()[:16]
        cached_mp4 = self.cache_dir / f"scene_{cache_key}.mp4"
        output_clip_path = Path(output_clip_path)
        output_clip_path.parent.mkdir(parents=True, exist_ok=True)

        if not force and cached_mp4.exists():
            shutil.copy2(cached_mp4, output_clip_path)
            return output_clip_path, cache_key, True

        proj_dir = work_root / f"hf_{scene.scene_id}"
        self.hf.write_composition_project(
            proj_dir,
            duration_sec=cfg["duration"],
            vector_config=cfg,
            width=width,
            height=height,
            fps=fps,
            title=cfg["title"],
        )
        self.hf.render_composition(proj_dir, cached_mp4, fps=fps, quality="looks", workers=8)
        shutil.copy2(cached_mp4, output_clip_path)
        return output_clip_path, cache_key, False
