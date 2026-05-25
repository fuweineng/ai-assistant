"""Skill Loader - Loads and matches skills to tasks."""

from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional


@dataclass
class Skill:
    """A skill definition."""
    name: str
    description: str
    triggers: list[str]
    steps: list[str]
    tools: list[str]
    content: str


@dataclass
class SkillMatch:
    """Result of skill matching."""
    skill: Skill
    confidence: float


class SkillLoader:
    """
    Loads skills frommd files and matches to user tasks.
    Uses four-layer progressive matching.
    """

    def __init__(self, skills_dir: str | None = None):
        if skills_dir is None:
            skills_dir = str(Path(__file__).parent.parent.parent.parent / "skills")
        self.skills_dir = Path(skills_dir)
        self.skills: list[Skill] = []
        self._load_all()

    def _load_all(self):
        """Load all skill files."""
        if not self.skills_dir.exists():
            return
        for f in self.skills_dir.glob("*.md"):
            if f.name == "SKILLS.md":
                continue
            skill = self._parse_skill(f)
            if skill:
                self.skills.append(skill)

    def _parse_skill(self, path: Path) -> Optional[Skill]:
        """Parse a skill markdown file."""
        content = path.read_text(encoding="utf-8")
        name = path.stem

        description = ""
        triggers = []
        steps = []
        tools = []

        current_section = None
        for line in content.split("\n"):
            line = line.strip()
            if line.startswith("## Description"):
                current_section = "description"
            elif line.startswith("## Triggers"):
                current_section = "triggers"
            elif line.startswith("## Steps"):
                current_section = "steps"
            elif line.startswith("## Tools Required"):
                current_section = "tools"
            elif line.startswith("##"):
                current_section = None
            elif current_section == "description" and line:
                description = line
            elif current_section == "triggers" and line:
                triggers.append(line.strip("- ").strip())
            elif current_section == "steps" and line:
                steps.append(line.strip("- "))
            elif current_section == "tools" and line:
                tools.append(line.strip("- `").strip("`"))

        return Skill(
            name=name,
            description=description,
            triggers=triggers,
            steps=steps,
            tools=tools,
            content=content
        )

    def match(self, task: str) -> list[SkillMatch]:
        """Four-layer progressive matching."""
        task_lower = task.lower()
        matches = []

        for skill in self.skills:
            for trigger in skill.triggers:
                if trigger.lower() in task_lower:
                    matches.append(SkillMatch(skill, 1.0))
                    break

        if not matches:
            for skill in self.skills:
                keywords = set(skill.description.lower().split())
                task_words = set(task_lower.split())
                overlap = keywords & task_words
                if overlap:
                    confidence = len(overlap) / max(len(keywords), 1)
                    matches.append(SkillMatch(skill, confidence))

        matches.sort(key=lambda m: m.confidence, reverse=True)
        return matches[:3]

    def get_skill(self, name: str) -> Optional[Skill]:
        """Get skill by name."""
        for s in self.skills:
            if s.name == name:
                return s
        return None

    def reload(self):
        """Reload all skills from disk."""
        self.skills = []
        self._load_all()
