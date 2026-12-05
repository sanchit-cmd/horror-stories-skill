"""CLI entrypoint to run complete Reel production."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT_DIR))

from orchestration.production_manager import StudioProductionManager  # noqa: E402
from schemas.story import JobCreateRequest, StoryCategory  # noqa: E402


def main() -> int:
    parser = argparse.ArgumentParser(description="Produce a Dark Vector 9:16 Horror Reel.")
    parser.add_argument("--topic", default="Midnight sleeper train compartment")
    parser.add_argument("--title", default="")
    parser.add_argument("--category", default="")
    parser.add_argument("--script-file", default="")
    parser.add_argument("--script-text", default="")
    parser.add_argument("--audio-file", default="")
    parser.add_argument("--series-label", default="")
    parser.add_argument("--auto-approve", action="store_true")
    args = parser.parse_args()

    script_txt = args.script_text
    if args.script_file:
        script_txt = Path(args.script_file).read_text(encoding="utf-8")

    cat = StoryCategory(args.category) if args.category else None
    req = JobCreateRequest(
        title=args.title,
        topic=args.topic,
        category=cat,
        custom_script_text=script_txt,
        custom_audio_path=args.audio_file or None,
        series_label=args.series_label,
        auto_approve_script=args.auto_approve,
    )
    res = StudioProductionManager().produce_film(req)
    print(res.model_dump_json(indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
