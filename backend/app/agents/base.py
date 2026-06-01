from __future__ import annotations

import json
from dataclasses import dataclass, field
from typing import Optional

from app.config import settings

try:
    from crewai import Agent, Crew, LLM, Process, Task
except Exception:  # pragma: no cover
    Agent = Crew = LLM = Process = Task = None


def crewai_available() -> bool:
    return Agent is not None


@dataclass
class CrewAgentRunner:
    role: str
    goal: str
    backstory: str
    system_instructions: str
    last_used_fallback: bool = field(default=False, init=False, repr=False)

    def run(self, prompt: str) -> str:
        self.last_used_fallback = False
        if Agent is None:
            self.last_used_fallback = True
            return self._fallback(prompt)
        attempts = max(1, settings.agent_max_retries)
        last_exc: Exception | None = None
        for _ in range(attempts):
            try:
                llm = LLM(model=f"ollama/{settings.ollama_model}", base_url=settings.ollama_base_url)
                agent = Agent(
                    role=self.role,
                    goal=self.goal,
                    backstory=self.backstory,
                    llm=llm,
                    verbose=False,
                )
                task = Task(
                    description=f"{self.system_instructions}\n\n{prompt}",
                    expected_output="A concise response.",
                    agent=agent,
                )
                crew = Crew(agents=[agent], tasks=[task], process=Process.sequential, verbose=False)
                result = crew.kickoff()
                return str(result).strip()
            except Exception as exc:  # pragma: no cover - runtime / network
                last_exc = exc
                continue
        self.last_used_fallback = True
        if last_exc:
            return f"{self._fallback(prompt)}\n\n[Agent error after retries: {last_exc}]"
        return self._fallback(prompt)

    def run_json(self, prompt: str) -> dict:
        output = self.run(prompt)
        try:
            return json.loads(output)
        except json.JSONDecodeError:
            self.last_used_fallback = True
            return self._fallback_json(output)

    def _fallback(self, prompt: str) -> str:
        trimmed = prompt[:350].replace("\n", " ")
        return f"[{self.role}] Placeholder analysis because CrewAI/Ollama was unavailable. Context: {trimmed}"

    def _fallback_json(self, output: Optional[str]) -> dict:
        return {
            "overall_score": 65,
            "verdict": "Revise and Resubmit",
            "criteria": {
                "logical_coherence": {"score": 16, "observations": ["Reasoning is mixed.", "Some claims need stronger support."]},
                "factual_accuracy": {"score": 16, "observations": ["Several factual claims are unverified.", "Citations are sparse."]},
                "writing_quality": {"score": 18, "observations": ["Readable overall.", "Could tighten structure and transitions."]},
                "bias_detection": {"score": 15, "observations": ["Limited counterarguments present.", "Some one-sided framing detected."]},
            },
            "key_strengths": ["Clear central thesis", "Some concrete examples"],
            "key_weaknesses": ["Insufficient evidence", "Weak handling of opposing views"],
            "recommendations": ["Add credible citations", "Address top counterarguments directly"],
            "_raw_output": output or "",
        }
