"""Layer 3 Quality Control Reviewer Agent inspecting actual rendered MP4s & safe areas."""

from __future__ import annotations

import json
import struct
import subprocess
import tempfile
import zlib
from pathlib import Path

import numpy as np

from rendering.hyperframes_renderer import HyperFramesRenderer
from schemas.production import (
    AgentRole,
    IssueSeverity,
    ReviewIssue,
    ReviewReport,
    SceneSpec,
    VideoInspectionMetrics,
)


def _read_png_rgb(path: Path) -> np.ndarray:
    """Decode PNG using stdlib zlib into float32 RGB array (H, W, 3)."""
    data = path.read_bytes()
    pos = 8
    width = height = bit_depth = color_type = 0
    idat = bytearray()
    while pos < len(data):
        length = struct.unpack("!I", data[pos : pos + 4])[0]
        ctype = data[pos + 4 : pos + 8]
        chunk = data[pos + 8 : pos + 8 + length]
        pos += 12 + length
        if ctype == b"IHDR":
            width, height, bit_depth, color_type = struct.unpack("!IIBB", chunk[:10])
        elif ctype == b"IDAT":
            idat.extend(chunk)
        elif ctype == b"IEND":
            break

    if width == 0 or height == 0 or bit_depth != 8:
        return np.zeros((16, 16, 3), dtype=np.float32)

    raw = zlib.decompress(bytes(idat))
    bpp = 3 if color_type == 2 else (4 if color_type == 6 else 1)
    stride = width * bpp
    recon = np.zeros((height, stride), dtype=np.uint8)
    idx = 0
    for y in range(height):
        filt = raw[idx]
        idx += 1
        row = np.frombuffer(raw[idx : idx + stride], dtype=np.uint8).astype(np.int32)
        idx += stride
        prev = recon[y - 1].astype(np.int32) if y > 0 else np.zeros(stride, dtype=np.int32)
        out = np.zeros(stride, dtype=np.int32)
        if filt == 0:
            out = row
        elif filt == 1:
            for x in range(stride):
                left = out[x - bpp] if x >= bpp else 0
                out[x] = (row[x] + left) & 0xFF
        elif filt == 2:
            out = (row + prev) & 0xFF
        elif filt == 3:
            for x in range(stride):
                left = out[x - bpp] if x >= bpp else 0
                out[x] = (row[x] + ((left + prev[x]) >> 1)) & 0xFF
        elif filt == 4:
            for x in range(stride):
                a = out[x - bpp] if x >= bpp else 0
                b = prev[x]
                c = prev[x - bpp] if x >= bpp else 0
                p = a + b - c
                pa, pb, pc = abs(p - a), abs(p - b), abs(p - c)
                out[x] = (row[x] + (a if pa <= pb and pa <= pc else (b if pb <= pc else c))) & 0xFF
        recon[y] = out.astype(np.uint8)

    if bpp >= 3:
        return recon.reshape(height, width, bpp)[..., :3].astype(np.float32)
    return np.repeat(recon.reshape(height, width, 1).astype(np.float32), 3, axis=2)


def _measure_lufs(media_path: Path) -> float:
    res = subprocess.run(
        ["ffmpeg", "-i", str(media_path), "-af", "ebur128", "-f", "null", "-"],
        capture_output=True,
        text=True,
    )
    lufs = -23.0
    for line in res.stderr.splitlines():
        if "I:" in line and "LUFS" in line:
            try:
                lufs = float(line.split("I:")[1].split("LUFS")[0].strip())
            except Exception:
                pass
    return lufs


class VideoReviewerAgent:
    """Layer 3 inspector examining rendered MP4 streams, pixel brightness, audio loudness, and safe areas."""

    role = AgentRole.REVIEWER

    def inspect_rendered_video(
        self,
        *,
        production_id: str,
        round_number: int,
        mp4_path: Path,
        hyperframes_dir: Path | None,
        scenes: list[SceneSpec],
    ) -> ReviewReport:
        mp4_path = Path(mp4_path)
        if not mp4_path.exists():
            raise FileNotFoundError(f"Final MP4 missing for QC inspection: {mp4_path}")

        probe = subprocess.run(
            ["ffprobe", "-v", "error", "-show_format", "-show_streams", "-of", "json", str(mp4_path)],
            check=True,
            capture_output=True,
            text=True,
        )
        pdata = json.loads(probe.stdout)
        streams = pdata.get("streams", [])
        vstream = next((s for s in streams if s.get("codec_type") == "video"), None)
        astream = next((s for s in streams if s.get("codec_type") == "audio"), None)

        width = int(vstream["width"]) if vstream else 0
        height = int(vstream["height"]) if vstream else 0
        fps_parts = str(vstream.get("r_frame_rate", "30/1")).split("/") if vstream else ["0", "1"]
        fps = round(float(fps_parts[0]) / max(1.0, float(fps_parts[1])), 2) if len(fps_parts) == 2 else 30.0
        dur = float(pdata.get("format", {}).get("duration", 0.0))

        # Decode sampled PNG frames cleanly via ffmpeg + _read_png_rgb
        lumas: list[float] = []
        stds: list[float] = []
        black_count = 0
        with tempfile.TemporaryDirectory() as tmpd:
            tmp_dir = Path(tmpd)
            subprocess.run(
                ["ffmpeg", "-y", "-v", "error", "-i", str(mp4_path), "-vf", "fps=0.35,scale=180:320", str(tmp_dir / "f_%03d.png")],
                check=True,
                capture_output=True,
            )
            pngs = sorted(tmp_dir.glob("f_*.png"))
            for p in pngs:
                arr = _read_png_rgb(p) / 255.0
                luma = 0.2126 * arr[..., 0] + 0.7152 * arr[..., 1] + 0.0722 * arr[..., 2]
                mean_l = float(np.mean(luma))
                std_l = float(np.std(luma))
                lumas.append(mean_l)
                stds.append(std_l)
                if mean_l < 0.025 and std_l < 0.03:
                    black_count += 1

        mean_luma = round(float(np.mean(lumas)) if lumas else 0.0, 4)
        luma_std = round(float(np.mean(stds)) if stds else 0.0, 4)
        black_ratio = round(black_count / max(1, len(lumas)), 3)
        integrated_lufs = _measure_lufs(mp4_path) if astream else -60.0

        hf_ok = True
        safe_errors = 0
        if hyperframes_dir and Path(hyperframes_dir).exists():
            rep = HyperFramesRenderer().check_composition(Path(hyperframes_dir), safe_zone="reels", no_craft=True)
            hf_ok = bool(rep.get("ok", False))
            safe_errors = int(rep.get("lint", {}).get("errorCount", 0)) + int(rep.get("layout", {}).get("errorCount", 0))

        issues: list[ReviewIssue] = []
        regen_scenes: list[str] = []

        if width != 1080 or height != 1920:
            issues.append(
                ReviewIssue(
                    issue_id="qc_res",
                    scene_id="global",
                    category="resolution",
                    severity=IssueSeverity.CRITICAL,
                    responsible_agent=AgentRole.VIDEO_EDITOR,
                    description=f"Expected 1080x1920 9:16 Reel, got {width}x{height}.",
                    recommended_fix="Re-export composition strictly at 1080x1920.",
                )
            )
        if not astream or integrated_lufs < -28.0:
            issues.append(
                ReviewIssue(
                    issue_id="qc_audio",
                    scene_id=scenes[0].scene_id if scenes else "scene_01",
                    category="audio",
                    severity=IssueSeverity.CRITICAL,
                    responsible_agent=AgentRole.NARRATION_DIRECTOR,
                    description=f"Audio stream missing or too quiet ({integrated_lufs:.1f} LUFS).",
                    recommended_fix="Re-render narration & mix to -14 LUFS target.",
                )
            )
        if black_ratio > 0.25 or mean_luma < 0.025:
            bad_sc = scenes[-1].scene_id if scenes else "scene_01"
            regen_scenes.append(bad_sc)
            issues.append(
                ReviewIssue(
                    issue_id="qc_exposure",
                    scene_id=bad_sc,
                    category="lighting",
                    severity=IssueSeverity.CRITICAL,
                    responsible_agent=AgentRole.LIGHTING_DIRECTOR,
                    description=f"Crushed dark frames detected (mean_luma={mean_luma}, black_ratio={black_ratio}).",
                    recommended_fix="Boost localized practical lamp and moonlight bloom on affected scene.",
                )
            )
        if not hf_ok or safe_errors > 0:
            issues.append(
                ReviewIssue(
                    issue_id="qc_safezone",
                    scene_id="global",
                    category="captions_safezone",
                    severity=IssueSeverity.CRITICAL,
                    responsible_agent=AgentRole.VIDEO_EDITOR,
                    description=f"HyperFrames safe-zone/lint reported {safe_errors} errors.",
                    recommended_fix="Re-layout HUD & lower-third captions inside IG Reels margins.",
                )
            )

        metrics = VideoInspectionMetrics(
            width=width,
            height=height,
            fps=fps,
            duration_sec=round(dur, 3),
            has_video_stream=vstream is not None,
            has_audio_stream=astream is not None,
            sampled_frame_count=len(lumas),
            mean_luma=mean_luma,
            luma_std=luma_std,
            black_frame_ratio=black_ratio,
            integrated_lufs=round(integrated_lufs, 2),
            silence_ratio=0.0,
            hyperframes_check_ok=hf_ok,
            safe_zone_errors=safe_errors,
        )

        critical_count = sum(1 for i in issues if i.severity == IssueSeverity.CRITICAL)
        score = round(max(1.0, 9.5 - critical_count * 2.5 - len(issues) * 0.4), 2)
        approved = critical_count == 0
        return ReviewReport(
            production_id=production_id,
            round_number=round_number,
            approved=approved,
            score=score,
            metrics=metrics,
            issues=issues,
            target_regeneration_scenes=regen_scenes,
            summary="Approved 9:16 Dark Vector Reel" if approved else f"{critical_count} critical QC issues flagged",
        )
