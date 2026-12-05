"""Stages 1, 2, and 4: Horror Story Idea, 5-Hook Generator, and Scriptwriting Service."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from providers.llm_adapters import LLMProvider, get_llm_provider
from schemas.narration import AmbienceType, NarrationProfileName
from schemas.story import HookOption, StoryCategory, StoryIdea, WrittenStory

ROOT_DIR = Path(__file__).resolve().parent.parent
SCRIPTWRITING_SYSTEM_PATH = ROOT_DIR / "SCRIPTWRITING_SYSTEM.md"

BUILTIN_STORY_BLUEPRINTS: list[dict[str, Any]] = [
    {
        "category": StoryCategory.SECOND_PERSON_IMMERSIVE,
        "subgenre": "Second-Person Immersive",
        "profile": NarrationProfileName.CINEMATIC_HORROR,
        "ambience": AmbienceType.TRAIN_AMBIENCE,
        "title": "The 2:07 AM Berth 32 Stop",
        "setting": "Night sleeper express train stopped in deep forest at 2:07 AM",
        "central_mystery": "Why the express train stops in pitch forest darkness twice an hour—and why nobody in Berth 32 answers.",
        "summary": "You wake up at 2:07 AM inside a silent sleeper train coach stopped in dense woods as someone outside tries the berth latch.",
        "hooks": [
            ("direct_second_person", "You wake up at 2:07 AM on a sleeper train dead-stopped in the middle of a black forest."),
            ("mystery", "You find a folded railway slip tucked beside Berth 32 with one rule: Never open the coach latch before dawn."),
            ("danger", "Every window in your train coach shows only motionless pines, except a hooded shadow standing outside Berth 32."),
            ("rules", "The night conductor whispered one warning before vanishing: if footsteps pause by your door, slide the brass bolt shut."),
            ("unexpected_info", "Your phone clock has been frozen at 2:07 AM for forty minutes while something taps the frosted glass."),
        ],
        "setup": "Down the narrow aisle, every curtain is drawn and the overhead emergency lamp hums weak amber. Outside the barred window, nothing moves between the tall pines except mist.",
        "escalation": "At 2:09 AM, slow metal footsteps ring out along the gravel bed below your coach. Your phone screen lights your hoodie in cold blue—zero signal. You step quietly to the steel carriage door and slide the heavy brass bolt shut.",
        "climax": "Before the latch even settles, pale fingers slap the frosted door glass from the forest side, leaving breath fog where a face should be.",
        "ending": "Then the interior corridor light drops out, and something already inside Berth 32 whispers: Why did you lock me out?",
        "fear": "Realizing the locked door did not trap the threat outside—it locked you inside with it.",
        "mechanism": "Forest stop -> corridor phone light -> brass latch macro -> frosted window shock reveal.",
        "twist": "The figure knocking outside was distracting you from what sat inside Berth 32.",
    },
    {
        "category": StoryCategory.NIGHT_SHIFT_RULES,
        "subgenre": "Night Shift Rules Horror",
        "profile": NarrationProfileName.RULES_HORROR,
        "ambience": AmbienceType.MECHANICAL,
        "title": "Level B3 Night Handover",
        "setting": "Sealed underground metro concourse at 1:12 AM",
        "central_mystery": "Why the service elevator returns from an unmapped floor called Level B3 whenever the station locks down.",
        "summary": "A night-shift metro technician discovers the station elevator rising from a basement level absent from every blueprint.",
        "hooks": [
            ("rules", "You take a night shift locking a sealed metro station, and your supervisor leaves one rule about Level B3."),
            ("direct_second_person", "At 1:12 AM, the empty metro elevator begins climbing from a basement floor that isn't on the map."),
            ("mystery", "The station schematics list only two lower tunnels, yet the amber shaft indicator just lit up B3."),
            ("danger", "Every night after last train, someone presses the emergency intercom from inside the locked service shaft."),
            ("unexpected_info", "Your shift ledger confirms you are alone underground, except wet bootprints just stopped outside the glass."),
        ],
        "setup": "The laminated note beside the console reads: If the service lift stops at B3, keep the steel grille closed and never answer the buzzer.",
        "escalation": "At 1:18 AM, fluorescent lights along the wet platform buzz dim. The shaft indicator drops past B2 into pitch darkness, then chimes softly. Inside your speaker grille, polite knuckles tap twice against cold steel.",
        "climax": "You step into the corridor just as the steel grille slides open—revealing a motionless figure in your exact yellow safety jacket.",
        "ending": "Then the booth intercom crackles alive behind you, asking why you stole its shift keys.",
        "fear": "Uncanny underground doppelgänger waiting inside unmapped tunnels.",
        "mechanism": "Handover rule -> descending shaft chime -> grille slides open -> intercom betrayal.",
        "twist": "Something inside the booth took your place before the elevator even reached B3.",
    },
    {
        "category": StoryCategory.FORBIDDEN_PLACE_LEGEND,
        "subgenre": "Urban Legends & Folklore",
        "profile": NarrationProfileName.URBAN_LEGEND,
        "ambience": AmbienceType.WIND,
        "title": "Never Flash Twice at Milestone 14",
        "setting": "Mist-choked mountain highway near stone Milestone 14",
        "central_mystery": "Why hill drivers kill their cabin lights before Milestone 14—and what answers double high-beams.",
        "summary": "Drivers on an isolated fog-covered ridge road warn never to flash headlights twice if a lantern waves beside Milestone 14.",
        "hooks": [
            ("direct_second_person", "Along the ridge highway past Milestone 14, hill drivers follow one survival rule: never flash your high beams twice."),
            ("mystery", "Every midnight truck passing stone Milestone 14 kills its cabin lamp until the mist clears."),
            ("danger", "You round a blind forest bend in thick fog when someone holding an amber lantern steps beside Milestone 14."),
            ("rules", "Locals along the old ridge road never slow down if a hooded traveler waves under a dead streetlamp."),
            ("unexpected_info", "Your GPS confirms zero houses for twelve kilometers, yet pale fingers just tapped your passenger glass."),
        ],
        "setup": "Truckers say the fog along that turn carries echoes from travelers who refused to keep driving. Flash high beams twice to warn someone, and whatever stands in the mist treats light as permission.",
        "escalation": "At 12:40 AM, white mist swallows the yellow road line ahead of your hood. A tall dark shape materializes beside the weathered stone marker. Out of instinct, you flick high beams twice to warn it clear.",
        "climax": "It doesn't shield its eyes—it turns a pitch-black hood toward your windshield and runs alongside your door at sixty kilometers an hour.",
        "ending": "You glance into your clean rearview mirror—the highway behind is empty, right before cold breath fogs the inside windshield.",
        "fear": "Inviting a roadside shadow into a locked moving vehicle.",
        "mechanism": "Roadside folklore rule -> double headlight flash -> empty mirror shock.",
        "twist": "Vanishing from the mirror only meant it was already inside the back seat.",
    },
    {
        "category": StoryCategory.IMPOSSIBLE_MYSTERY,
        "subgenre": "Impossible Mystery",
        "profile": NarrationProfileName.PSYCHOLOGICAL_HORROR,
        "ambience": AmbienceType.TELEPHONE_RING,
        "title": "The Voicemail From Tomorrow Night",
        "setting": "Rain-lashed fourth-floor study apartment at 3:00 AM",
        "central_mystery": "Why your phone receives a 42-second voicemail sent from your own number dated tomorrow morning.",
        "summary": "At 3:00 AM you open a voicemail sent from your own number timestamped 3:12 AM tomorrow—warning you not to unlatch the chain.",
        "hooks": [
            ("unexpected_info", "Your phone chimes at 3:00 AM with a voicemail sent from your own number twenty-four hours in the future."),
            ("direct_second_person", "You play an encrypted message recorded inside your own silent apartment—while watching your hallway stay empty."),
            ("mystery", "A call log appears on your locked desk phone at 3:00 AM, lasting forty seconds from an extension inside your hallway."),
            ("danger", "Your own voice whispers through the speaker: Whatever knocks in ten seconds, do not touch the brass chain."),
            ("rules", "Someone slipped a polaroid under your apartment door showing you asleep five minutes ago."),
        ],
        "setup": "Rain drums steadily against the dark windowpane behind your warm banker's lamp. You lift the receiver with trembling fingers and check the call timestamp again: tomorrow, 3:12 AM.",
        "escalation": "In the recording, heavy breathing pauses directly beside a wooden bedroom doorframe—the exact oak grain behind your chair. Then you hear a slow metallic key scrape from your own hallway.",
        "climax": "You spin toward the cracked apartment door, where a shadowed figure lowers an identical smartphone under the hall bulb.",
        "ending": "Your screen flashes Call Ended—right as your hallway light clicks off for good.",
        "fear": "Hearing your own panicked recording prove the intruder has been watching from inside.",
        "mechanism": "Time-stamped voicemail -> spatial audio match -> cracked doorway silhouette.",
        "twist": "The message wasn't sent from tomorrow—it was recorded from across the hallway right now.",
    },
    {
        "category": StoryCategory.FOUND_RECORDING,
        "subgenre": "Found Recordings",
        "profile": NarrationProfileName.CINEMATIC_HORROR,
        "ambience": AmbienceType.SUB_DRONE,
        "title": "Archive Reel #09 — Watchtower B",
        "setting": "Decommissioned forestry fire watchtower in storm rain",
        "central_mystery": "Why the automated weather tape inside Watchtower B recorded two distinct radio operators during a solo storm shift.",
        "summary": "Archivists reviewing a recovered fire-lookout cassette discover a second calm voice answering radio checks inside a locked lone-man tower.",
        "hooks": [
            ("unexpected_info", "Forestry archivists stamped Tape #09 classified after hearing someone answer a solo fire-lookout operator from inside his own cabin."),
            ("mystery", "Watchtower B holds only one ladder and one brass padlock, yet Tape #09 captures boots climbing outside during a blackout."),
            ("direct_second_person", "Listen closely to the storm static at 0:04 on recovered Cassette #09—two identical voices sign off the midnight check."),
            ("rules", "Lookout rangers stationed at Ridge Tower follow one protocol during fog: never shine a flashlight downward toward the pines."),
            ("danger", "Three minutes before Ranger Hale stopped transmitting, his beam caught something standing twenty feet up the wooden ladder."),
        ],
        "setup": "Under a flickering green desk monitor, spools of magnetic tape turn silently inside the archive room. Logs confirm Ranger Hale bolted every storm shutter from inside at eleven.",
        "escalation": "At 11:42 PM, static cuts through the radio speaker as Hale sweeps his amber torch past rain-streaked glass. Something tall clings calmly beneath the catwalk railing without blinking.",
        "climax": "Hale lunges to bar the trapdoor, only for the tape mic to pick up calm floorboards creaking directly behind his chair.",
        "ending": "On the final recovered frame of the log, a calm voice signs: Watchtower B clear—one operator remaining.",
        "fear": "Recovered archival proof of quiet replacement inside a locked space.",
        "mechanism": "Evidence archive tape -> lookout flashlight sweep -> floorboards behind chair -> chilling log sign-off.",
        "twist": "The voice filing the morning clear report belonged to whatever replaced him.",
    },
]


class StoryWriterService:
    """Stages 1, 2, and 4 story & hook generator across all 5 horror formats."""

    def __init__(self, llm_provider: LLMProvider | None = None) -> None:
        self.llm = llm_provider or get_llm_provider()

    def _call_llm_json(self, instruction: str, payload: dict[str, Any]) -> dict[str, Any] | None:
        sys_prompt = SCRIPTWRITING_SYSTEM_PATH.read_text(encoding="utf-8") if SCRIPTWRITING_SYSTEM_PATH.exists() else ""
        return self.llm.generate_structured(system_prompt=sys_prompt, user_payload=payload, schema_hint=instruction)

    def _select_blueprint(
        self,
        *,
        topic: str,
        category: StoryCategory | None,
        prior_stories: list[dict[str, Any]],
    ) -> dict[str, Any]:
        used_titles = {str(s.get("title", "")).lower() for s in prior_stories}
        candidates = BUILTIN_STORY_BLUEPRINTS
        if category:
            filtered = [b for b in candidates if b["category"] == category]
            if filtered:
                candidates = filtered

        if topic.strip():
            t_low = topic.lower()
            for bp in candidates:
                hay = f"{bp['title']} {bp['setting']} {bp['subgenre']}".lower()
                if any(w in hay for w in t_low.split() if len(w) > 3):
                    return bp

        for bp in candidates:
            if bp["title"].lower() not in used_titles:
                return bp
        return candidates[len(prior_stories) % len(candidates)]

    def generate_idea(
        self,
        *,
        video_id: str,
        topic: str = "",
        title_override: str = "",
        category: StoryCategory | None = None,
        narration_profile: NarrationProfileName = NarrationProfileName.CINEMATIC_HORROR,
        prior_stories: list[dict[str, Any]] | None = None,
    ) -> StoryIdea:
        prior = prior_stories or []
        try:
            data = self._call_llm_json(
                "Return StoryIdea JSON: title, category, subgenre, setting, central_mystery, summary, ambience_hint.",
                {"video_id": video_id, "topic": topic, "category": category.value if category else "", "avoid_titles": [s.get("title") for s in prior]},
            )
            if data:
                return StoryIdea(
                    video_id=video_id,
                    title=title_override or data["title"],
                    category=StoryCategory(data.get("category", (category or StoryCategory.SECOND_PERSON_IMMERSIVE).value)),
                    subgenre=data.get("subgenre", "Dark Vector Horror"),
                    setting=data.get("setting", "Isolated night location"),
                    central_mystery=data["central_mystery"],
                    summary=data["summary"],
                    ambience_hint=AmbienceType(data.get("ambience_hint", "room_tone")),
                    narration_profile=narration_profile,
                )
        except Exception:
            pass

        bp = self._select_blueprint(topic=topic, category=category, prior_stories=prior)
        chosen_title = title_override or (topic.strip().title() if topic.strip() else bp["title"])
        summary = bp["summary"] if not topic.strip() else f"{bp['summary']} (Focus: {topic.strip()})"
        return StoryIdea(
            video_id=video_id,
            title=chosen_title,
            category=bp["category"],
            subgenre=bp["subgenre"],
            setting=bp["setting"],
            central_mystery=bp["central_mystery"],
            summary=summary,
            ambience_hint=bp["ambience"],
            narration_profile=narration_profile if narration_profile != NarrationProfileName.CINEMATIC_HORROR else bp["profile"],
        )

    def generate_hooks(self, idea: StoryIdea) -> list[HookOption]:
        try:
            data = self._call_llm_json(
                'Return JSON {"hooks": [{"hook_number": 1..5, "angle": ..., "text": ...}]}.',
                idea.model_dump(mode="json"),
            )
            if data:
                hooks = [HookOption.model_validate(h) for h in data["hooks"][:5]]
                if len(hooks) == 5:
                    return hooks
        except Exception:
            pass

        bp = self._select_blueprint(topic=idea.setting, category=idea.category, prior_stories=[])
        return [HookOption(hook_number=i + 1, angle=angle, text=text) for i, (angle, text) in enumerate(bp["hooks"])]

    def write_story(self, idea: StoryIdea, selected_hook: str) -> WrittenStory:
        try:
            data = self._call_llm_json(
                "Return WrittenStory JSON: hook, setup, escalation, climax, ending, central_mystery, main_source_of_fear, escalation_mechanism, final_twist. 90-140 words.",
                {"idea": idea.model_dump(mode="json"), "selected_hook": selected_hook},
            )
            if data:
                h = (data.get("hook") or selected_hook).strip()
                parts = [h, data["setup"].strip(), data["escalation"].strip(), data["climax"].strip(), data["ending"].strip()]
                return WrittenStory(
                    video_id=idea.video_id,
                    title=idea.title,
                    hook=parts[0],
                    setup=parts[1],
                    escalation=parts[2],
                    climax=parts[3],
                    ending=parts[4],
                    word_count=len(" ".join(parts).split()),
                    central_mystery=data.get("central_mystery", idea.central_mystery),
                    main_source_of_fear=data.get("main_source_of_fear", "Atmospheric dread"),
                    escalation_mechanism=data.get("escalation_mechanism", "Progressive rule breach"),
                    final_twist=data.get("final_twist", parts[4]),
                )
        except Exception:
            pass

        bp = self._select_blueprint(topic=idea.setting, category=idea.category, prior_stories=[])
        full_text = " ".join([selected_hook, bp["setup"], bp["escalation"], bp["climax"], bp["ending"]])
        return WrittenStory(
            video_id=idea.video_id,
            title=idea.title,
            hook=selected_hook,
            setup=bp["setup"],
            escalation=bp["escalation"],
            climax=bp["climax"],
            ending=bp["ending"],
            word_count=len(full_text.split()),
            central_mystery=idea.central_mystery,
            main_source_of_fear=bp["fear"],
            escalation_mechanism=bp["mechanism"],
            final_twist=bp["twist"],
        )


def write_script_markdown(
    dest_path: Path,
    *,
    idea: StoryIdea,
    hooks: list[HookOption],
    hook_eval: dict[str, Any],
    story: WrittenStory,
    quality: dict[str, Any],
    created_date: str,
) -> None:
    scores_by_num = {s["hook_number"]: s for s in hook_eval.get("scores", [])}
    hook_lines = []
    for h in hooks:
        sc = scores_by_num.get(h.hook_number, {}).get("overall_score", 8.0)
        hook_lines.append(f"{h.hook_number}. **[{h.angle}]:** \"{h.text}\" — Score: {sc}/10")

    md = f"""# {idea.video_id} — {idea.title}

- **Subgenre:** {idea.subgenre}
- **Format:** Reel (9:16)
- **Created:** {created_date}
- **Summary:** {idea.summary}

---

## 1. STORY CONCEPT
{idea.central_mystery} (Setting: {idea.setting})

---

## 2. HOOK OPTIONS
{chr(10).join(hook_lines)}

**Recommended Hook & Why:** #{hook_eval.get('selected_hook_number', 1)} — {hook_eval.get('selection_reason', '')}

---

## 3. COMPLETE SCRIPT

### HOOK (0:00 – 0:05)
{story.hook}

### SETUP (0:05 – 0:15)
{story.setup}

### ESCALATION (0:15 – 0:34)
{story.escalation}

### CLIMAX (0:34 – 0:42)
{story.climax}

### ENDING (Final seconds)
{story.ending}

---

## 4. STORY BREAKDOWN
- **Central mystery:** {story.central_mystery}
- **Main source of fear:** {story.main_source_of_fear}
- **Escalation mechanism:** {story.escalation_mechanism}
- **Final twist or payoff:** {story.final_twist}

---

## 5. QUALITY CHECK
- **Hook strength:** {quality.get('hook_strength', 8)}/10
- **Suspense:** {quality.get('suspense', 8)}/10
- **Originality:** {quality.get('originality', 8)}/10
- **Story logic:** {quality.get('story_logic', 8)}/10
- **Ending:** {quality.get('ending', 8)}/10
- **Overall Reel potential:** {quality.get('overall_reel_potential', 8)}/10
"""
    dest_path.write_text(md, encoding="utf-8")
