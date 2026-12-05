"""HyperFrames 0.10.15 composition generator, IG safe-zone validator, and MP4 renderer."""

from __future__ import annotations

import html
import json
import os
import re
import shutil
import subprocess
from pathlib import Path
from typing import Any

from pydantic import BaseModel, Field

from schemas.narration import DirectedNarration, SegmentTiming

ROOT_DIR = Path(__file__).resolve().parent.parent
DEFAULT_PLUGIN_CLI = Path("/home/sanchitnigam/.gemini/config/skills/hyperframes/scripts/plugin-cli.mjs")
DEFAULT_VECTOR_DIR = ROOT_DIR / "rendering" / "vector_horror"
DEFAULT_FONT_PATH = ROOT_DIR / "shared" / "fonts" / "NotoSans-Bold.ttf"
DEFAULT_BLACK_FONT_PATH = ROOT_DIR / "shared" / "fonts" / "NotoSans-Black.ttf"
DEFAULT_MONO_FONT_PATH = ROOT_DIR / "shared" / "fonts" / "AdwaitaMono-Bold.ttf"

DANGER_WORDS = {
    "never", "dead", "lock", "locked", "bolt", "glass", "scream", "whisper", "whispered",
    "behind", "vanished", "shadow", "dark", "darkness", "warning", "stop", "stole",
    "tap", "tapped", "breath", "alone", "nobody", "inside", "closed", "slap", "cold",
    "empty", "closer", "eighteen", "uniform", "blink", "facing",
}
RULE_AMBER_WORDS = {
    "2:07", "2:09", "2:46", "3:00", "3:12", "1:12", "1:18", "11:42", "12:40", "b3", "berth", "32",
    "14", "09", "17", "18", "seventeen", "midnight", "dawn", "tomorrow", "rule", "protocol", "phone", "note",
}


class CaptionCue(BaseModel):
    cue_id: str
    tokens: list[tuple[str, str]]  # (word, highlight_hex)
    word_offsets: list[float] = Field(default_factory=list)  # relative sec from cue start
    start_sec: float = Field(ge=0.0)
    end_sec: float = Field(gt=0.0)
    is_emphasis: bool = False


class AudioTrackCue(BaseModel):
    track_id: str
    source_path: str
    start_sec: float = Field(ge=0.0)
    duration_sec: float | None = None
    volume: float = Field(default=1.0, ge=0.0, le=3.9)
    fade_in_sec: float = Field(default=0.0, ge=0.0)
    fade_out_sec: float = Field(default=0.0, ge=0.0)
    track_index: int = 2


class VideoClipCue(BaseModel):
    clip_id: str
    source_path: str
    start_sec: float = Field(ge=0.0)
    duration_sec: float = Field(gt=0.0)
    media_start_sec: float = Field(default=0.0, ge=0.0)


def _clean_token(tok: str) -> str:
    return re.sub(r"[^a-z0-9:']", "", tok.lower())


def build_lower_third_captions(
    timings: list[SegmentTiming],
    *,
    directed_narration: DirectedNarration | None = None,
    words_per_cue: int = 3,
) -> list[CaptionCue]:
    """Build uppercased bold 2-4 word lower-third captions matching IG reference horror style."""
    emph_by_seg: dict[int, set[str]] = {}
    if directed_narration:
        for seg in directed_narration.segments:
            emph: set[str] = set()
            for r in seg.emphasis:
                for tok in r.target.split():
                    emph.add(_clean_token(tok))
            emph_by_seg[seg.segment_number] = emph

    cues: list[CaptionCue] = []
    idx = 0
    for seg in timings:
        words = [w for w in seg.text.strip().split() if w]
        if not words:
            continue
        start_s = max(0.0, seg.start_ms / 1000.0)
        end_s = max(start_s + 0.2, seg.end_ms / 1000.0)
        total_dur = end_s - start_s
        emph_set = emph_by_seg.get(seg.segment_number, set())

        chunks: list[list[str]] = [words[i : i + words_per_cue] for i in range(0, len(words), words_per_cue)]
        weights = [max(4.0, sum(len(w) for w in ch) + 2.0) for ch in chunks]
        total_wt = sum(weights) or 1.0

        cursor = start_s
        for ch, wt in zip(chunks, weights):
            dur = max(0.28, total_dur * (wt / total_wt))
            cue_end = min(end_s + 0.05, cursor + dur)
            colored: list[tuple[str, str]] = []
            word_offsets: list[float] = []
            any_emph = False
            char_total = max(1, sum(len(w) + 1 for w in ch))
            char_pos = 0
            for w in ch:
                cw = _clean_token(w)
                # @onelightleft12 signature: crisp white baseline words sweep cleanly into warm gold #F4C542
                if cw in DANGER_WORDS or cw in RULE_AMBER_WORDS or cw in emph_set:
                    any_emph = True
                col = "#F4C542"
                colored.append((w.upper(), col))
                word_offsets.append(round((cue_end - cursor) * (char_pos / char_total), 3))
                char_pos += len(w) + 1
            cues.append(
                CaptionCue(
                    cue_id=f"cap_{idx:04d}",
                    tokens=colored,
                    word_offsets=word_offsets,
                    start_sec=round(cursor, 3),
                    end_sec=round(max(cursor + 0.22, cue_end), 3),
                    is_emphasis=any_emph,
                )
            )
            idx += 1
            cursor = cue_end

    for k in range(len(cues) - 1):
        if cues[k].end_sec > cues[k + 1].start_sec:
            cues[k].end_sec = round(max(cues[k].start_sec + 0.14, cues[k + 1].start_sec - 0.005), 3)
    return cues


def _fmt_srt_time(sec: float) -> str:
    ms = int(round(max(0.0, sec) * 1000))
    h = ms // 3600000
    m = (ms % 3600000) // 60000
    s = (ms % 60000) // 1000
    rem = ms % 1000
    return f"{h:02d}:{m:02d}:{s:02d},{rem:03d}"


def export_captions_srt_and_json(cues: list[CaptionCue], srt_path: Path, json_path: Path) -> None:
    """Write standard SRT subtitles and structured word-timed caption JSON deliverables."""
    srt_lines: list[str] = []
    for idx, c in enumerate(cues, 1):
        text_line = " ".join(tok for tok, _ in c.tokens)
        srt_lines.append(f"{idx}\n{_fmt_srt_time(c.start_sec)} --> {_fmt_srt_time(c.end_sec)}\n{text_line}\n")
    srt_path.parent.mkdir(parents=True, exist_ok=True)
    srt_path.write_text("\n".join(srt_lines), encoding="utf-8")
    json_path.write_text(json.dumps([c.model_dump(mode="json") for c in cues], indent=2), encoding="utf-8")


class HyperFramesRenderer:
    """Writes HyperFrames compositions with cream HUD badges & safe lower-third captions, checks & renders MP4."""

    def __init__(self, plugin_cli: Path | None = None) -> None:
        self.plugin_cli = Path(plugin_cli or os.environ.get("HYPERFRAMES_PLUGIN_CLI", DEFAULT_PLUGIN_CLI))

    def _run_cli(self, args: list[str], *, check: bool = True) -> subprocess.CompletedProcess[str]:
        if not self.plugin_cli.exists():
            raise FileNotFoundError(f"HyperFrames plugin CLI missing at {self.plugin_cli}")
        return subprocess.run(["node", str(self.plugin_cli), *args], check=check, capture_output=True, text=True)

    def write_composition_project(
        self,
        project_dir: Path,
        *,
        duration_sec: float,
        video_clips: list[VideoClipCue] | None = None,
        vector_config: dict[str, Any] | None = None,
        captions: list[CaptionCue] | None = None,
        audio_tracks: list[AudioTrackCue] | None = None,
        hud_badge: dict[str, str] | None = None,
        hud_cues: list[dict[str, Any]] | None = None,
        width: int = 1080,
        height: int = 1920,
        fps: int = 30,
        title: str = "Dark Vector Horror Reel",
    ) -> Path:
        project_dir = Path(project_dir)
        assets_dir = project_dir / "assets"
        fonts_dir = assets_dir / "fonts"
        assets_dir.mkdir(parents=True, exist_ok=True)
        fonts_dir.mkdir(parents=True, exist_ok=True)

        font_main_rel = None
        if DEFAULT_FONT_PATH.exists():
            shutil.copy2(DEFAULT_FONT_PATH, fonts_dir / DEFAULT_FONT_PATH.name)
            font_main_rel = f"assets/fonts/{DEFAULT_FONT_PATH.name}"
        font_black_rel = None
        if DEFAULT_BLACK_FONT_PATH.exists():
            shutil.copy2(DEFAULT_BLACK_FONT_PATH, fonts_dir / DEFAULT_BLACK_FONT_PATH.name)
            font_black_rel = f"assets/fonts/{DEFAULT_BLACK_FONT_PATH.name}"
        font_mono_rel = None
        if DEFAULT_MONO_FONT_PATH.exists():
            shutil.copy2(DEFAULT_MONO_FONT_PATH, fonts_dir / DEFAULT_MONO_FONT_PATH.name)
            font_mono_rel = f"assets/fonts/{DEFAULT_MONO_FONT_PATH.name}"

        vec_dst = project_dir / "vector_horror"
        if vec_dst.exists():
            shutil.rmtree(vec_dst)
        if DEFAULT_VECTOR_DIR.exists():
            shutil.copytree(DEFAULT_VECTOR_DIR, vec_dst)

        if vector_config is not None:
            (project_dir / "scene_config.json").write_text(json.dumps(vector_config, indent=2), encoding="utf-8")

        staged_videos: list[tuple[VideoClipCue, str]] = []
        for clip in video_clips or []:
            src = Path(clip.source_path)
            dst_name = f"vid_{clip.clip_id}_{src.name}"
            shutil.copy2(src, assets_dir / dst_name)
            staged_videos.append((clip, f"assets/{dst_name}"))

        staged_audios: list[tuple[AudioTrackCue, str]] = []
        for atr in audio_tracks or []:
            src = Path(atr.source_path)
            dst_name = f"aud_{atr.track_id}_{src.name}"
            shutil.copy2(src, assets_dir / dst_name)
            staged_audios.append((atr, f"assets/{dst_name}"))

        dur_str = f"{round(float(duration_sec), 3)}"
        font_faces = []
        if font_main_rel:
            font_faces.append(f"@font-face {{ font-family: 'StudioSans'; src: url('{font_main_rel}'); font-weight: 700; font-display: block; }}")
        if font_black_rel:
            font_faces.append(f"@font-face {{ font-family: 'StudioBlack'; src: url('{font_black_rel}'); font-weight: 900; font-display: block; }}")
        if font_mono_rel:
            font_faces.append(f"@font-face {{ font-family: 'StudioMono'; src: url('{font_mono_rel}'); font-weight: 700; font-display: block; }}")

        visual_tags: list[str] = []
        if vector_config is not None:
            visual_tags.append(
                f'<div id="vector-stage" class="clip visual-layer" data-start="0" data-duration="{dur_str}" '
                f'data-track-index="0" data-layout-allow-overflow></div>'
            )
        else:
            for clip, rel_path in staged_videos:
                visual_tags.append(
                    f'<video id="{html.escape(clip.clip_id)}" class="clip visual-layer" '
                    f'src="{html.escape(rel_path)}" muted playsinline preload="auto" '
                    f'data-start="{round(clip.start_sec, 3)}" data-duration="{round(clip.duration_sec, 3)}" '
                    f'data-media-start="{round(clip.media_start_sec, 3)}" '
                    f'data-track-index="0" data-layout-allow-overflow></video>'
                )

        hud_html = ""
        resolved_hud = list(hud_cues or [])
        if not resolved_hud and hud_badge:
            resolved_hud = [
                {
                    "start_sec": 0.0,
                    "duration_sec": float(duration_sec),
                    "series": hud_badge.get("label", "NIGHT EXPRESS · PART 1"),
                    "value": hud_badge.get("time", "3:17"),
                    "unit": hud_badge.get("unit", "AM"),
                    "sublabel": hud_badge.get("meter", "LOCKED INSIDE"),
                    "color": hud_badge.get("color", "#F4F5F7"),
                }
            ]
        if resolved_hud:
            hud_tags: list[str] = []
            for h_idx, hb in enumerate(resolved_hud):
                h_start = round(float(hb.get("start_sec", 0.0)), 3)
                h_dur = round(max(0.2, float(hb.get("duration_sec", duration_sec))), 3)
                h_series = html.escape(str(hb.get("series", "BERTH 32 · PART 1")).upper())
                h_val = html.escape(str(hb.get("value", "3:17")).upper())
                h_unit = html.escape(str(hb.get("unit", "")).upper())
                h_sub = html.escape(str(hb.get("sublabel", "SIGNAL 0")).upper())
                h_col = html.escape(str(hb.get("color", "#F4F5F7")))
                unit_span = f' <span class="hud-unit">{h_unit}</span>' if h_unit else ""
                hud_tags.append(
                    f'<div id="hud_{h_idx:02d}" class="clip hud-editorial" data-start="{h_start}" data-duration="{h_dur}" data-track-index="2">'
                    f'  <span class="hud-series"><span class="hud-dot"></span><span>{h_series}</span></span>'
                    f'  <span class="hud-value" style="color:{h_col};">{h_val}{unit_span}</span>'
                    f'  <span class="hud-sub" style="color:{h_col};">{h_sub}</span>'
                    f'</div>'
                )
            hud_html = "\n".join(hud_tags)

        captions_mount_html = ""
        if captions:
            caption_tags: list[str] = []
            caption_tweens: list[str] = []
            for cue in captions:
                c_dur = round(max(0.12, cue.end_sec - cue.start_sec), 3)
                c_start = round(cue.start_sec, 3)
                is_single_punch = len(cue.tokens) == 1
                spans_list: list[str] = []
                for wi, (txt, _col) in enumerate(cue.tokens):
                    wid = f"{cue.cue_id}_w{wi}"
                    init_col = "#F4C542" if is_single_punch else "#FFFFFF"
                    spans_list.append(f'<span id="{html.escape(wid)}" class="cw" style="color:{init_col};">{html.escape(txt)}</span>')
                    if not is_single_punch:
                        w_off = cue.word_offsets[wi] if wi < len(cue.word_offsets) else round((c_dur * wi) / max(1, len(cue.tokens)), 3)
                        w_at = round(c_start + w_off, 3)
                        caption_tweens.append(
                            f'capTl.to("#{wid}", {{ color: "#F4C542", duration: 0.06, ease: "none" }}, {w_at});'
                        )
                caption_tags.append(
                    f'<div id="{html.escape(cue.cue_id)}" class="clip cap-line{" cap-punch" if is_single_punch else ""}" '
                    f'data-start="{c_start}" data-duration="{c_dur}" data-track-index="1">{" ".join(spans_list)}</div>'
                )
                start_scale = "0.91" if is_single_punch else "0.94"
                end_scale = "1.06" if is_single_punch else "1.0"
                caption_tweens.append(
                    f'capTl.fromTo("#{cue.cue_id}", {{ opacity: 0.15, y: 10, scale: {start_scale} }}, {{ opacity: 1, y: 0, scale: {end_scale}, duration: 0.085, ease: "power2.out" }}, {c_start});'
                )
                fade_out_at = round(max(c_start + 0.09, c_start + c_dur - 0.06), 3)
                caption_tweens.append(
                    f'capTl.to("#{cue.cue_id}", {{ opacity: 0, y: -5, duration: 0.055, ease: "power1.in" }}, {fade_out_at});'
                )

            comp_dir = project_dir / "compositions"
            comp_dir.mkdir(parents=True, exist_ok=True)
            cap_comp_html = f"""<template>
  <style>
    {chr(10).join(font_faces)}
    #captions-root {{
      position: absolute;
      inset: 0;
      width: {width}px;
      height: {height}px;
      pointer-events: none;
    }}
    .cap-line {{
      position: absolute;
      left: 100px;
      width: {width - 200}px;
      top: 1100px;
      z-index: 30;
      text-align: center;
      font-family: 'StudioBlack', 'StudioSans', 'DejaVu Sans', sans-serif;
      font-weight: 900;
      font-size: 58px;
      line-height: 1.08;
      letter-spacing: -0.01em;
      pointer-events: none;
      -webkit-text-stroke: 8px #07080D;
      paint-order: stroke fill;
      text-shadow: 0 6px 18px rgba(0, 0, 0, 0.94), 0 2px 6px rgba(0, 0, 0, 1);
      transform-origin: center center;
    }}
    .cap-punch {{
      font-size: 66px;
    }}
    .cw {{
      display: inline-block;
    }}
  </style>
  <div id="captions-root" data-composition-id="captions" data-width="{width}" data-height="{height}">
    {chr(10).join(caption_tags)}
  </div>
  <script>
    window.__timelines = window.__timelines || {{}};
    const capTl = gsap.timeline({{ paused: true }});
    {chr(10).join(caption_tweens)}
    window.__timelines["captions"] = capTl;
  </script>
</template>
"""
            (comp_dir / "captions.html").write_text(cap_comp_html, encoding="utf-8")
            captions_mount_html = (
                f'<div id="captions" data-composition-id="captions" data-composition-src="compositions/captions.html" '
                f'data-start="0" data-duration="{dur_str}" data-track-index="1" data-track-kind="captions" '
                f'data-width="{width}" data-height="{height}"></div>'
            )

        audio_tags = [
            f'<audio id="{html.escape(atr.track_id)}" class="clip" src="{html.escape(rel_path)}" '
            f'data-start="{round(atr.start_sec, 3)}" data-duration="{round(atr.duration_sec or duration_sec, 3)}" '
            f'data-volume="{round(atr.volume, 3)}" '
            f'{"data-fade-in=" + repr(str(round(atr.fade_in_sec, 3))) if atr.fade_in_sec > 0 else ""} '
            f'{"data-fade-out=" + repr(str(round(atr.fade_out_sec, 3))) if atr.fade_out_sec > 0 else ""} '
            f'data-track-index="{atr.track_index}"></audio>'
            for atr, rel_path in staged_audios
        ]

        vector_boot = ""
        if vector_config is not None:
            vector_boot = """
  <script type="module">
    import { mountVectorHorrorScene } from "./vector_horror/scene_player_2d.mjs";
    window.__hf = window.__hf || {};
    window.__hf.buildReady = window.__hf.buildReady || {};
    window.__hf.buildReady.vectorScene = (async () => {
      const resp = await fetch("./scene_config.json");
      if (!resp.ok) throw new Error("scene_config.json load failed");
      const cfg = await resp.json();
      window.__vectorScene = mountVectorHorrorScene(document.getElementById("vector-stage"), cfg);
      return true;
    })();
  </script>"""

        html_doc = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <title>{html.escape(title)}</title>
  <style>
    {chr(10).join(font_faces)}
    * {{ box-sizing: border-box; margin: 0; padding: 0; }}
    html, body {{ width: {width}px; height: {height}px; overflow: hidden; background: #070A12; }}
    #root {{ position: relative; width: {width}px; height: {height}px; overflow: hidden; background: #070A12; }}
    .visual-layer {{ position: absolute; inset: 0; width: {width}px; height: {height}px; object-fit: cover; }}
    #vignette {{
      position: absolute;
      inset: 0;
      pointer-events: none;
      z-index: 4;
      background: radial-gradient(ellipse at 50% 48%, rgba(0,0,0,0) 54%, rgba(4,6,10,0.48) 84%, rgba(3,4,8,0.84) 100%);
    }}
    /* Floating editorial HUD matched to @onelightleft12 inside IG Reels safe zone (y >= 270) */
    .hud-editorial {{
      position: absolute;
      top: 274px;
      left: 68px;
      z-index: 20;
      display: flex;
      flex-direction: column;
      gap: 6px;
      pointer-events: none;
    }}
    .hud-series {{
      font-family: 'StudioSans', sans-serif;
      font-size: 18px;
      font-weight: 700;
      letter-spacing: 0.16em;
      color: rgba(226, 232, 240, 0.78);
      display: flex;
      align-items: center;
      gap: 10px;
      text-shadow: 0 2px 8px rgba(0, 0, 0, 0.9);
    }}
    .hud-dot {{
      width: 11px;
      height: 11px;
      border-radius: 999px;
      background: #EA384C;
      box-shadow: 0 0 10px rgba(234, 56, 76, 0.85);
      display: inline-block;
    }}
    .hud-value {{
      font-family: 'StudioBlack', 'StudioSans', sans-serif;
      font-weight: 900;
      font-size: 80px;
      line-height: 0.95;
      letter-spacing: -0.02em;
      text-shadow: 0 4px 16px rgba(0, 0, 0, 0.88);
      display: block;
    }}
    .hud-unit {{
      font-family: 'StudioBlack', 'StudioSans', sans-serif;
      font-size: 28px;
      font-weight: 900;
      letter-spacing: 0.04em;
    }}
    .hud-sub {{
      font-family: 'StudioSans', sans-serif;
      font-size: 16px;
      font-weight: 700;
      letter-spacing: 0.15em;
      opacity: 0.85;
      text-shadow: 0 2px 8px rgba(0, 0, 0, 0.9);
      display: block;
    }}
  </style>
</head>
<body>
  <div id="root" data-composition-id="main" data-start="0" data-duration="{dur_str}" data-width="{width}" data-height="{height}" data-fps="{fps}">
    {chr(10).join(visual_tags)}
    <div id="vignette"></div>
    {hud_html}
    {captions_mount_html}
    {chr(10).join(audio_tags)}
  </div>
  <script src="./vector_horror/vendor/gsap.min.js"></script>
  <script>
    window.__timelines = window.__timelines || {{}};
    const tl = gsap.timeline({{ paused: true }});
    tl.to({{}}, {{ duration: {dur_str} }}, 0);
    window.__timelines["main"] = tl;
  </script>{vector_boot}
</body>
</html>
"""
        index_path = project_dir / "index.html"
        index_path.write_text(html_doc, encoding="utf-8")
        return index_path

    def check_composition(self, project_dir: Path, *, safe_zone: str = "reels", no_contrast: bool = True, no_craft: bool = True) -> dict[str, Any]:
        args = ["check", str(project_dir), "--json", f"--safe-zone={safe_zone}"]
        if no_contrast:
            args.append("--no-contrast")
        if no_craft:
            args.append("--no-craft")
        proc = self._run_cli(args, check=False)
        raw = proc.stdout.strip()
        if "{" not in raw:
            raise RuntimeError(f"HyperFrames check failed:\n{proc.stdout}\n{proc.stderr}")
        return json.loads(raw[raw.index("{") :])

    def snapshot_composition(self, project_dir: Path, times_sec: list[float], output_dir: Path) -> Path:
        output_dir.mkdir(parents=True, exist_ok=True)
        at_arg = ",".join(f"{round(t, 2)}" for t in times_sec)
        self._run_cli(["snapshot", str(project_dir), "--at", at_arg, "-o", str(output_dir)])
        return output_dir

    def render_composition(self, project_dir: Path, output_mp4: Path, *, fps: int = 30, quality: str = "looks", workers: int = 8) -> Path:
        output_mp4 = Path(output_mp4)
        output_mp4.parent.mkdir(parents=True, exist_ok=True)
        self._run_cli(
            ["render", str(project_dir), "-f", str(fps), "-q", quality, "--workers", str(workers), "--no-browser-gpu", "-o", str(output_mp4)],
            check=True,
        )
        return output_mp4
