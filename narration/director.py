"""Stage 6: Narration Director transforming horror scripts into Canonical Narration IR."""

from __future__ import annotations

import re
from pathlib import Path

from narration.profiles import get_profile
from schemas.narration import (
    AmbienceType,
    DeliverySpec,
    DirectedNarration,
    EmphasisRule,
    NarrationSegment,
    PauseCategory,
    StoryScriptInput,
    StoryStage,
)

TRIGGER_WORDS = (
    "never", "nobody", "midnight", "3:17", "2:07", "3:00", "b3", "14", "09",
    "locked", "bolt", "glass", "whisper", "whispered", "behind", "empty",
    "vanished", "shadow", "tap", "tapped", "dark", "frost", "window", "closet",
)


def _split_sentences(text: str) -> list[str]:
    clean = re.sub(r"\s+", " ", text.strip())
    if not clean:
        return []
    return [s.strip() for s in re.split(r"(?<=[.!?])\s+", clean) if s.strip()]


def parse_script_markdown(path: Path) -> StoryScriptInput:
    """Parse complete script section blocks from a project's script.md."""
    raw = path.read_text(encoding="utf-8")
    sections: dict[str, str] = {}
    current = ""
    buf: list[str] = []
    for line in raw.splitlines():
        m = re.match(r"^###\s+(HOOK|SETUP|ESCALATION|CLIMAX|ENDING)", line.strip(), re.I)
        if m:
            if current and buf:
                sections[current] = " ".join(buf).strip()
            current = m.group(1).lower()
            buf = []
        elif line.strip().startswith("## ") or line.strip() == "---":
            if current and buf:
                sections[current] = " ".join(buf).strip()
            current = ""
            buf = []
        elif current and line.strip():
            buf.append(line.strip())
    if current and buf:
        sections[current] = " ".join(buf).strip()

    vid = path.parent.name.split("_", 1)[0]
    return StoryScriptInput(
        story_id=vid or "story_001",
        title=path.parent.name,
        hook=sections.get("hook", ""),
        setup=sections.get("setup", ""),
        escalation=sections.get("escalation", ""),
        climax=sections.get("climax", ""),
        ending=sections.get("ending", ""),
        raw_text=raw,
    )


class NarrationDirector:
    """Builds provider-independent Canonical Narration IR (DirectedNarration)."""

    def direct(self, story_input: StoryScriptInput, *, use_llm: bool = False) -> DirectedNarration:
        profile = get_profile(story_input.narration_profile)
        amb = story_input.ambience_hint or profile.default_ambience

        stage_pairs: list[tuple[StoryStage, str]] = []
        for st, txt in (
            (StoryStage.HOOK, story_input.hook),
            (StoryStage.SETUP, story_input.setup),
            (StoryStage.ESCALATION, story_input.escalation),
            (StoryStage.REVELATION, story_input.climax),
            (StoryStage.ENDING, story_input.ending),
        ):
            for sent in _split_sentences(txt):
                stage_pairs.append((st, sent))

        if not stage_pairs and story_input.raw_text.strip():
            sents = _split_sentences(story_input.raw_text)
            n = len(sents)
            for idx, s in enumerate(sents):
                frac = idx / max(1, n - 1)
                st = (
                    StoryStage.HOOK if idx == 0 else
                    StoryStage.ENDING if idx == n - 1 else
                    StoryStage.REVELATION if frac >= 0.72 else
                    StoryStage.ESCALATION if frac >= 0.35 else
                    StoryStage.SETUP
                )
                stage_pairs.append((st, s))

        segments: list[NarrationSegment] = []
        total_est = 0.0
        for idx, (stage, sent) in enumerate(stage_pairs, start=1):
            sd = profile.stages[stage]
            pause_ms = sd.default_pause_ms
            pause_cat = PauseCategory.MICRO
            if stage == StoryStage.REVELATION:
                pause_cat = PauseCategory.PRE_REVEAL
            elif stage == StoryStage.ENDING:
                pause_cat = PauseCategory.ENDING_HOLD
            elif idx < len(stage_pairs) and stage_pairs[idx][0] in (StoryStage.REVELATION, StoryStage.ENDING):
                pause_ms = max(pause_ms, 520)
                pause_cat = PauseCategory.DRAMATIC

            emph = [
                EmphasisRule(target=w, intensity="strong" if stage in (StoryStage.REVELATION, StoryStage.ENDING) else "moderate")
                for w in TRIGGER_WORDS
                if re.search(rf"\b{re.escape(w)}\b", sent, re.IGNORECASE)
            ]
            words = max(1, len(sent.split()))
            speech_sec = words / (sd.target_wpm / 60.0)
            est_sec = round(speech_sec + pause_ms / 1000.0, 3)
            total_est += est_sec

            low = sent.lower()
            sfx = "sub bass boom reveal" if stage in (StoryStage.REVELATION, StoryStage.ENDING) else (
                "metallic door latch click" if "latch" in low or "bolt" in low or "lock" in low else
                "frosted window tap" if "tap" in low or "knock" in low or "glass" in low else
                "distant night ambience"
            )

            segments.append(
                NarrationSegment(
                    segment_number=idx,
                    stage=stage,
                    text=sent,
                    delivery=DeliverySpec(
                        style=sd.style,
                        pace=sd.pace,
                        target_wpm=sd.target_wpm,
                        volume=sd.volume,
                        pitch_direction=sd.pitch_direction,
                        emotion=sd.emotion,
                    ),
                    pause_after_ms=pause_ms,
                    pause_category=pause_cat,
                    emphasis=emph,
                    pronunciation=list(story_input.pronunciation_glossary),
                    ambience=amb,
                    sfx_hint=sfx,
                    estimated_duration_sec=est_sec,
                )
            )

        return DirectedNarration(
            story_id=story_input.story_id,
            title=story_input.title,
            narration_profile=story_input.narration_profile,
            target_duration_sec=story_input.target_duration_sec,
            total_estimated_duration_sec=round(total_est, 3),
            segments=segments,
        )
