"""Generates @onelightleft12-style 9:16 JPEG Video Covers (output/cover.jpg) for every Reel."""

from __future__ import annotations

import html
import shutil
import subprocess
import tempfile
from pathlib import Path

from rendering.hyperframes_renderer import (
    DEFAULT_BLACK_FONT_PATH,
    DEFAULT_FONT_PATH,
    HyperFramesRenderer,
)


def render_reel_cover_jpg(
    *,
    hero_clip_path: Path,
    output_jpg_path: Path,
    title: str,
    series_label: str = "NIGHT EXPRESS",
    stat_value: str = "18",
    stat_unit: str = "STATUES",
    stat_sublabel: str = "THREE RULES · MORNING COUNT",
    badge_text: str = "FULL STORY",
    hook_white: str = "WOULD YOU",
    hook_gold: str = "COUNT THEM?",
    hero_seek_sec: float = 1.6,
    width: int = 1080,
    height: int = 1920,
) -> Path:
    """Extract clean frame from hero silent clip and compose @onelightleft12 cover JPG."""
    hero_clip_path = Path(hero_clip_path)
    output_jpg_path = Path(output_jpg_path)
    output_jpg_path.parent.mkdir(parents=True, exist_ok=True)

    # Split title cleanly into white top line + crimson bottom emphasis line
    words = [w for w in title.strip().split() if w]
    if len(words) >= 3:
        split_at = max(1, len(words) - 2)
        title_top = " ".join(words[:split_at]).upper()
        title_bot = " ".join(words[split_at:]).upper()
    elif len(words) == 2:
        title_top = words[0].upper()
        title_bot = words[1].upper()
    else:
        title_top = title.upper() or "HORROR"
        title_bot = "NIGHT SHIFT"

    with tempfile.TemporaryDirectory() as tmpd:
        tmp = Path(tmpd)
        proj = tmp / "cover_proj"
        assets = proj / "assets"
        fonts = assets / "fonts"
        fonts.mkdir(parents=True, exist_ok=True)

        hero_png = assets / "hero.png"
        subprocess.run(
            [
                "ffmpeg",
                "-y",
                "-v",
                "error",
                "-ss",
                f"{max(0.0, hero_seek_sec):.2f}",
                "-i",
                str(hero_clip_path),
                "-frames:v",
                "1",
                str(hero_png),
            ],
            check=True,
            capture_output=True,
        )

        font_faces: list[str] = []
        if DEFAULT_FONT_PATH.exists():
            shutil.copy2(DEFAULT_FONT_PATH, fonts / DEFAULT_FONT_PATH.name)
            font_faces.append(f"@font-face {{ font-family: 'CoverSans'; src: url('assets/fonts/{DEFAULT_FONT_PATH.name}'); font-weight: 700; font-display: block; }}")
        if DEFAULT_BLACK_FONT_PATH.exists():
            shutil.copy2(DEFAULT_BLACK_FONT_PATH, fonts / DEFAULT_BLACK_FONT_PATH.name)
            font_faces.append(f"@font-face {{ font-family: 'CoverBlack'; src: url('assets/fonts/{DEFAULT_BLACK_FONT_PATH.name}'); font-weight: 900; font-display: block; }}")

        html_doc = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <style>
    {chr(10).join(font_faces)}
    * {{ box-sizing: border-box; margin: 0; padding: 0; }}
    html, body {{ width: {width}px; height: {height}px; overflow: hidden; background: #07090F; }}
    #root {{
      position: relative;
      width: {width}px;
      height: {height}px;
      overflow: hidden;
      background: #07090F;
    }}
    .hero-img {{
      position: absolute;
      left: 0;
      top: 0;
      width: {width}px;
      height: {height}px;
      object-fit: cover;
      transform: scale(1.08) translateY(-130px);
      filter: contrast(1.08) saturate(1.05);
    }}
    .cover-scrim {{
      position: absolute;
      inset: 0;
      background: linear-gradient(
        180deg,
        rgba(6, 8, 13, 0.90) 0%,
        rgba(6, 8, 13, 0.28) 26%,
        rgba(6, 8, 13, 0.12) 44%,
        rgba(6, 8, 13, 0.78) 62%,
        rgba(6, 8, 13, 0.97) 75%,
        rgba(5, 7, 11, 1.0) 100%
      );
    }}
    .hud-top {{
      position: absolute;
      top: 235px;
      left: 68px;
      z-index: 10;
      display: flex;
      flex-direction: column;
      gap: 6px;
    }}
    .hud-series {{
      font-family: 'CoverSans', sans-serif;
      font-size: 20px;
      font-weight: 700;
      letter-spacing: 0.16em;
      color: rgba(228, 234, 244, 0.85);
      display: flex;
      align-items: center;
      gap: 10px;
    }}
    .hud-dot {{
      width: 12px;
      height: 12px;
      border-radius: 999px;
      background: #EA384C;
      box-shadow: 0 0 12px rgba(234, 56, 76, 0.9);
      display: inline-block;
    }}
    .hud-stat {{
      font-family: 'CoverBlack', 'CoverSans', sans-serif;
      font-weight: 900;
      font-size: 92px;
      line-height: 0.94;
      color: #EA384C;
      text-shadow: 0 6px 20px rgba(0, 0, 0, 0.9);
    }}
    .hud-unit {{
      font-size: 32px;
      letter-spacing: 0.05em;
    }}
    .hud-sub {{
      font-family: 'CoverSans', sans-serif;
      font-size: 18px;
      font-weight: 700;
      letter-spacing: 0.14em;
      color: #EA384C;
      opacity: 0.9;
    }}
    .cover-title-block {{
      position: absolute;
      left: 60px;
      width: {width - 120}px;
      top: 1075px;
      z-index: 20;
      display: flex;
      flex-direction: column;
      align-items: center;
      text-align: center;
    }}
    .t-line1 {{
      font-family: 'CoverBlack', 'CoverSans', sans-serif;
      font-weight: 900;
      font-size: 86px;
      line-height: 0.98;
      letter-spacing: -0.02em;
      color: #FFFFFF;
      text-shadow: 0 8px 24px rgba(0, 0, 0, 0.95);
    }}
    .t-line2 {{
      font-family: 'CoverBlack', 'CoverSans', sans-serif;
      font-weight: 900;
      font-size: 104px;
      line-height: 0.98;
      letter-spacing: -0.02em;
      color: #EA384C;
      text-shadow: 0 8px 24px rgba(0, 0, 0, 0.95);
    }}
    .pill-badge {{
      margin-top: 26px;
      background: #F4C542;
      color: #090B10;
      font-family: 'CoverBlack', 'CoverSans', sans-serif;
      font-weight: 900;
      font-size: 38px;
      letter-spacing: 0.04em;
      padding: 12px 34px;
      border-radius: 14px;
      transform: rotate(-2.5deg);
      box-shadow: 0 10px 26px rgba(0, 0, 0, 0.72);
    }}
    .hook-q {{
      margin-top: 34px;
      font-family: 'CoverBlack', 'CoverSans', sans-serif;
      font-weight: 900;
      font-size: 46px;
      letter-spacing: -0.01em;
      color: #FFFFFF;
      text-shadow: 0 5px 16px rgba(0, 0, 0, 0.95);
    }}
    .hook-gold {{
      color: #F4C542;
    }}
  </style>
</head>
<body>
  <div id="root" data-composition-id="main" data-start="0" data-duration="0.1" data-width="{width}" data-height="{height}" data-fps="30">
    <img class="hero-img" src="assets/hero.png" />
    <div class="cover-scrim"></div>
    <div class="hud-top">
      <span class="hud-series"><span class="hud-dot"></span><span>{html.escape(series_label.upper())}</span></span>
      <span class="hud-stat">{html.escape(stat_value.upper())} <span class="hud-unit">{html.escape(stat_unit.upper())}</span></span>
      <span class="hud-sub">{html.escape(stat_sublabel.upper())}</span>
    </div>
    <div class="cover-title-block">
      <span class="t-line1">{html.escape(title_top)}</span>
      <span class="t-line2">{html.escape(title_bot)}</span>
      <span class="pill-badge">{html.escape(badge_text.upper())}</span>
      <span class="hook-q">{html.escape(hook_white.upper())} <span class="hook-gold">{html.escape(hook_gold.upper())}</span></span>
    </div>
  </div>
</body>
</html>
"""
        (proj / "index.html").write_text(html_doc, encoding="utf-8")

        tmp_mp4 = tmp / "cover.mp4"
        HyperFramesRenderer().render_composition(proj, tmp_mp4, fps=30, quality="looks", workers=2)
        subprocess.run(
            ["ffmpeg", "-y", "-v", "error", "-i", str(tmp_mp4), "-frames:v", "1", "-q:v", "2", str(output_jpg_path)],
            check=True,
            capture_output=True,
        )
    return output_jpg_path
