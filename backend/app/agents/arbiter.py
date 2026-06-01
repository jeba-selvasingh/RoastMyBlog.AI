from app.agents.base import CrewAgentRunner
from app.agents.prompts import ARBITER_SYSTEM


class ArbiterAgent:
    def __init__(self) -> None:
        self.runner = CrewAgentRunner(
            role="The Grand Arbiter",
            goal="Deliver a fair and actionable verdict report.",
            backstory="A composed judge who synthesizes debate evidence into a clear ruling.",
            system_instructions=ARBITER_SYSTEM,
        )

    def execute(self, prompt: str) -> dict:
        return self.runner.run_json(prompt)
