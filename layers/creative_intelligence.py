"""Layer 1: Creative Intelligence — produces ProductionBible, Narration IR, and SceneSpecs."""

from __future__ import annotations

import uuid

from agents.specialists import (
    AnimationDirectorAgent,
    CameraDirectorAgent,
    DirectorAgent,
    LightingDirectorAgent,
    NarrationDirectorAgent,
    ReferenceStyleAgent,
    SoundDirectorAgent,
    TextureEnvironmentAgent,
    VisualDirectorAgent,
)
from schemas.narration import StoryScriptInput
from schemas.production import AgentMessage, AgentRole, CreativeSpecPackage, SceneSpec
from schemas.story import StoryIdea


class CreativeIntelligenceLayer:
    def __init__(self) -> None:
        self.director = DirectorAgent()
        self.ref_style = ReferenceStyleAgent()
        self.narration = NarrationDirectorAgent()
        self.visual = VisualDirectorAgent()
        self.camera = CameraDirectorAgent()
        self.lighting = LightingDirectorAgent()
        self.texture = TextureEnvironmentAgent()
        self.animation = AnimationDirectorAgent()
        self.sound = SoundDirectorAgent()

    def build_creative_specification(
        self,
        *,
        idea: StoryIdea,
        script_input: StoryScriptInput,
        production_id: str,
        use_llm: bool = False,
    ) -> CreativeSpecPackage:
        directed = self.narration.direct_script(script_input, use_llm=use_llm)
        bible = self.director.create_production_bible(idea, directed)
        bible, style_msgs = self.ref_style.enforce_bible_style(bible)
        raw_scenes = self.director.break_into_scenes(idea, bible, directed)

        messages: list[AgentMessage] = list(style_msgs)
        enriched: list[SceneSpec] = []
        prev_side: str | None = None
        for sc in raw_scenes:
            sc, m1 = self.visual.apply_to_scene(sc, bible)
            sc, m2 = self.camera.apply_to_scene(sc, bible)
            sc, m3 = self.lighting.apply_to_scene(sc, bible, prev_side=prev_side)
            prev_side = sc.lighting.key_light_side
            sc, m4 = self.texture.apply_to_scene(sc, bible)
            sc, m5 = self.animation.apply_to_scene(sc, bible)
            sc, m6 = self.sound.apply_to_scene(sc, bible)
            messages.extend(m1 + m2 + m3 + m4 + m5 + m6)
            enriched.append(sc)

        resolved_msgs = self.director.resolve_messages(messages)
        task_ids = {role.value: f"task_{uuid.uuid4().hex[:8]}" for role in AgentRole}

        return CreativeSpecPackage(
            story_id=idea.video_id,
            production_id=production_id,
            narration_profile=script_input.narration_profile.value,
            target_duration_sec=script_input.target_duration_sec,
            bible=bible,
            directed_narration=directed,
            scenes=enriched,
            agent_messages=resolved_msgs,
            agent_task_ids=task_ids,
            director_approved=True,
        )
