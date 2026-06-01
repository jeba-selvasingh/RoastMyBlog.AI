from app.agents.base import CrewAgentRunner
from app.agents.prompts import ADVOCATE_SYSTEM


class AdvocateAgent:
    def __init__(self) -> None:
        self.runner = CrewAgentRunner(
            role="The Advocate",
            goal="Defend the author's content with evidence and logic.",
            backstory="An articulate defense attorney focused on balanced, evidence-grounded strengths.",
            system_instructions=ADVOCATE_SYSTEM,
        )

    def execute(self, prompt: str) -> str:
        return self.runner.run(prompt)
