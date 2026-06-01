from app.agents.base import CrewAgentRunner
from app.agents.prompts import DEVIL_SYSTEM


class DevilAdvocateAgent:
    def __init__(self) -> None:
        self.runner = CrewAgentRunner(
            role="The Devil's Advocate",
            goal="Critique the content for weaknesses and logical issues.",
            backstory="A relentless but fair prosecutor, focused on evidence-backed critique.",
            system_instructions=DEVIL_SYSTEM,
        )

    def execute(self, prompt: str) -> str:
        return self.runner.run(prompt)
