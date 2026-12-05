"""Stages 3 & 5: Hook Evaluation & Horror Story Critic Service."""

from __future__ import annotations

import re

from schemas.story import HookEvaluationResult, HookOption, HookScore, StoryQualityReport, WrittenStory

BANNED_OPENERS = (
    "have you ever wondered",
    "imagine if",
    "this is the scariest story",
    "once upon a time",
    "let me tell you something",
)

CLICHE_WORDS = ("terrifying", "creepy", "sinister", "bone-chilling", "spine-tingling")


class StoryCriticService:
    """Evaluates 5 candidate hooks (Stage 3) and completed horror scripts (Stage 5)."""

    def evaluate_hooks(self, hooks: list[HookOption]) -> HookEvaluationResult:
        scores: list[HookScore] = []
        for h in hooks:
            low = h.text.lower()
            words = h.text.split()

            curiosity = 8
            impact = 8
            originality = 8
            clarity = 9 if 8 <= len(words) <= 24 else 7
            tension = 8
            retention = 8

            if low.startswith(("you ", "every ", "at ", "along ", "your ", "forestry ")):
                impact += 1
                retention += 1
            if re.search(r"\b\d{1,2}:\d{2}\b|\b(b3|14|32|09)\b", low):
                clarity = min(10, clarity + 1)
                curiosity = min(10, curiosity + 1)
            if any(k in low for k in ("never", "nobody", "rule", "except", "locked", "vanished")):
                tension = min(10, tension + 1)
            if any(bad in low for bad in BANNED_OPENERS):
                impact, originality, retention = 3, 3, 4

            overall = round((curiosity + impact + originality + clarity + tension + retention) / 6.0, 2)
            scores.append(
                HookScore(
                    hook_number=h.hook_number,
                    curiosity=min(10, curiosity),
                    immediate_impact=min(10, impact),
                    originality=min(10, originality),
                    clarity=min(10, clarity),
                    emotional_tension=min(10, tension),
                    retention_potential=min(10, retention),
                    overall_score=overall,
                )
            )

        best_score = max(scores, key=lambda s: s.overall_score)
        best_hook = next(h for h in hooks if h.hook_number == best_score.hook_number)
        return HookEvaluationResult(
            scores=scores,
            selected_hook_number=best_hook.hook_number,
            selected_hook_text=best_hook.text,
            selection_reason=(
                f"Selected hook #{best_hook.hook_number} ({best_hook.angle}) scoring {best_score.overall_score}/10 "
                "for immediate Frame-0 tension and atmospheric specificity."
            ),
        )

    def evaluate_story(
        self,
        story: WrittenStory,
        *,
        prior_titles: list[str] | None = None,
    ) -> tuple[StoryQualityReport, WrittenStory]:
        issues: list[str] = []
        revised = story.model_copy()
        revision_applied = False
        full_text = " ".join([revised.hook, revised.setup, revised.escalation, revised.climax, revised.ending])
        low = full_text.lower()

        hook_strength = 9 if not any(b in revised.hook.lower() for b in BANNED_OPENERS) else 4
        suspense = 8
        originality = 9
        story_logic = 8
        ending_score = 9 if 5 <= len(revised.ending.split()) <= 26 else 7

        for cliché in CLICHE_WORDS:
            if cliché in low:
                issues.append(f"Removed cliché adjective {cliché!r} for restrained documentary tone.")
                for field in ("setup", "escalation", "climax", "ending"):
                    cleaned = re.sub(rf"\b{re.escape(cliché)}\b", "unsettling", getattr(revised, field), flags=re.IGNORECASE)
                    setattr(revised, field, cleaned)
                revision_applied = True
                suspense = max(6, suspense - 1)

        if prior_titles and revised.title.lower() in {t.lower() for t in prior_titles}:
            issues.append("Title matches a previous episode; consider distinguishing.")
            originality = max(6, originality - 2)

        wc = len(" ".join([revised.hook, revised.setup, revised.escalation, revised.climax, revised.ending]).split())
        revised.word_count = wc
        if wc < 55:
            issues.append(f"Script short ({wc}w); expanding tension lines recommended.")
            story_logic = max(6, story_logic - 1)

        overall = int(round((hook_strength + suspense + originality + story_logic + ending_score) / 5.0))
        report = StoryQualityReport(
            hook_strength=hook_strength,
            suspense=suspense,
            originality=originality,
            story_logic=story_logic,
            ending=ending_score,
            overall_reel_potential=overall,
            passed=overall >= 7 and hook_strength >= 7,
            issues=issues,
            revision_applied=revision_applied,
        )
        return report, revised
