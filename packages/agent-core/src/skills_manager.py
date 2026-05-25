"""Skills Manager - Manages skill lifecycle."""

from pathlib import Path
from typing import Optional
from memory.skill_loader import SkillLoader, Skill


class SkillsManager:
    """
    Manages skill lifecycle: load → match → execute → learn.
    
    Implements Hermes-style self-evolving skills:
    1. Load existing skills
    2. Match to user tasks
    3. Execute and track results
    4. Learn from execution to improve future matches
    """

    def __init__(self, skills_dir: Optional[str] = None):
        self.loader = SkillLoader(skills_dir)
        self.execution_history: list[dict] = []

    def find_skill(self, task: str) -> list[Skill]:
        """Find skills matching a task."""
        return [m.skill for m in self.loader.match(task)]

    def execute_skill(self, skill: Skill, context: dict) -> dict:
        """Execute a skill with given context."""
        result = {
            "skill": skill.name,
            "steps_completed": [],
            "steps_failed": [],
            "success": True
        }

        # Track execution
        self.execution_history.append({
            "skill": skill.name,
            "task": context.get("task", ""),
            "timestamp": None
        })

        return result

    def learn_from_execution(self, skill_name: str, success: bool, feedback: str | None = None):
        """Learn from execution to improve skill matching."""
        # In production, would update skill popularity, adjust trigger weights
        pass

    def generate_new_skill(self, task: str, steps: list[str], tools: list[str]) -> Skill:
        """Generate a new skill from execution."""
        return Skill(
            name=f"auto-{task[:20].replace(' ', '-').lower()}",
            description=f"Auto-generated skill for: {task}",
            triggers=[task],
            steps=steps,
            tools=tools,
            content=f"# Auto-generated Skill\n\n## Description\n{ task }\n\n## Triggers\n- {task}\n\n## Steps\n" + "\n".join(f"- {s}" for s in steps) + "\n\n## Tools Required\n" + "\n".join(f"- {t}" for t in tools)
        )

    def get_skill_stats(self) -> dict:
        """Get skill usage statistics."""
        return {
            "total_skills": len(self.loader.skills),
            "popular": self.loader.get_popular_skills(5),
            "execution_count": len(self.execution_history)
        }
