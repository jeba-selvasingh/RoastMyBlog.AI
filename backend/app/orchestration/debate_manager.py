from __future__ import annotations

import asyncio
import random
import re
from collections.abc import Awaitable, Callable
from typing import Any

from app.agents import AdvocateAgent, ArbiterAgent, DevilAdvocateAgent
from app.agents.base import CrewAgentRunner
from app.agents.prompts import (
    ROUND_LABELS,
    build_advocate_prompt,
    build_arbiter_prompt,
    build_devil_prompt,
)
from app.config import settings
from app.ollama_client import stream_chat
from app.orchestration.transcript import TranscriptStore

SendEventFn = Callable[[dict], Awaitable[None]]

DEMO_MODE_MESSAGE = (
    "Live AI debate is offline (CrewAI and/or Ollama are not available). "
    "You are seeing a demo transcript and sample verdict. "
    "Run Ollama with your model and install CrewAI in a supported Python environment for real turns."
)


class DebateManager:
    def __init__(self) -> None:
        self.advocate = AdvocateAgent()
        self.devil = DevilAdvocateAgent()
        self.arbiter = ArbiterAgent()

    async def run_debate(
        self,
        *,
        content: str,
        send_event: SendEventFn,
        debate_rounds: int,
        enable_fact_check: bool = False,
        strictness: str = "balanced",
        trial_meta: dict[str, Any] | None = None,
    ) -> dict:
        transcript = TranscriptStore()
        trial_used_demo = False
        demo_notice_sent = False

        meta = dict(trial_meta or {})
        await send_event({"type": "trial_meta", **meta})

        rounds = max(1, min(settings.max_debate_rounds, debate_rounds))

        for round_no in range(1, rounds + 1):
            round_label = ROUND_LABELS.get(round_no, f"Round {round_no}")

            advocate_prompt = build_advocate_prompt(
                content,
                transcript.to_list(),
                round_no,
                enable_fact_check=enable_fact_check,
                strictness=strictness,
            )
            advocate_text, used_demo = await self._produce_turn(
                agent_obj=self.advocate,
                user_prompt=advocate_prompt,
                send_event=send_event,
                ws_agent="advocate",
                round_no=round_no,
                round_label=round_label,
            )
            if used_demo or self.advocate.runner.last_used_fallback:
                trial_used_demo = True
                if not demo_notice_sent:
                    await send_event({"type": "demo_mode", "enabled": True, "message": DEMO_MODE_MESSAGE})
                    demo_notice_sent = True
            transcript.add_turn(round_no=round_no, agent="advocate", text=advocate_text, round_label=round_label)

            devil_prompt = build_devil_prompt(
                content,
                transcript.to_list(),
                round_no,
                enable_fact_check=enable_fact_check,
                strictness=strictness,
            )
            devil_text, used_demo_d = await self._produce_turn(
                agent_obj=self.devil,
                user_prompt=devil_prompt,
                send_event=send_event,
                ws_agent="devil_advocate",
                round_no=round_no,
                round_label=round_label,
            )
            if used_demo_d or self.devil.runner.last_used_fallback:
                trial_used_demo = True
                if not demo_notice_sent:
                    await send_event({"type": "demo_mode", "enabled": True, "message": DEMO_MODE_MESSAGE})
                    demo_notice_sent = True
            transcript.add_turn(round_no=round_no, agent="devil_advocate", text=devil_text, round_label=round_label)

        await send_event({"type": "status", "message": "The Grand Arbiter is deliberating..."})
        arbiter_prompt = build_arbiter_prompt(
            content,
            transcript.to_list(),
            enable_fact_check=enable_fact_check,
        )
        verdict = self.arbiter.execute(arbiter_prompt)
        if self.arbiter.runner.last_used_fallback:
            trial_used_demo = True
            if not demo_notice_sent:
                await send_event({"type": "demo_mode", "enabled": True, "message": DEMO_MODE_MESSAGE})
        verdict["transcript"] = transcript.to_list()
        verdict["demo_mode"] = trial_used_demo
        verdict["demo_message"] = DEMO_MODE_MESSAGE if trial_used_demo else ""
        verdict["trial_meta"] = meta
        verdict.pop("_raw_output", None)
        await send_event({"type": "verdict", "report": verdict})
        return verdict

    async def _produce_turn(
        self,
        *,
        agent_obj: AdvocateAgent | DevilAdvocateAgent,
        user_prompt: str,
        send_event: SendEventFn,
        ws_agent: str,
        round_no: int,
        round_label: str,
    ) -> tuple[str, bool]:
        """Returns (final_text, used_placeholder_demo)."""
        runner = agent_obj.runner
        if settings.use_ollama_stream:
            text, failed = await self._stream_ollama_turn(
                runner=runner,
                user_prompt=user_prompt,
                send_event=send_event,
                agent=ws_agent,
                round_no=round_no,
                round_label=round_label,
            )
            if not failed:
                return text, runner.last_used_fallback

        text = self._run_agent_with_retries(agent_obj, user_prompt)
        used_demo = runner.last_used_fallback
        await self._stream_turn_simulated(
            send_event=send_event,
            agent=ws_agent,
            round_no=round_no,
            round_label=round_label,
            text=text,
        )
        return text, used_demo

    @staticmethod
    def _run_agent_with_retries(agent_obj: AdvocateAgent | DevilAdvocateAgent, prompt: str) -> str:
        attempts = max(1, settings.agent_max_retries)
        last = ""
        for _ in range(attempts):
            last = agent_obj.execute(prompt)
            if not agent_obj.runner.last_used_fallback:
                return last
        return last

    async def _stream_ollama_turn(
        self,
        *,
        runner: CrewAgentRunner,
        user_prompt: str,
        send_event: SendEventFn,
        agent: str,
        round_no: int,
        round_label: str,
    ) -> tuple[str, bool]:
        await send_event({"type": "debate_turn_start", "agent": agent, "round": round_no, "round_label": round_label})
        parts: list[str] = []
        try:
            async for piece in stream_chat(system=runner.system_instructions, user=user_prompt):
                parts.append(piece)
                if piece:
                    await send_event(
                        {
                            "type": "debate_turn_chunk",
                            "agent": agent,
                            "round": round_no,
                            "round_label": round_label,
                            "chunk": piece,
                        }
                    )
            text = "".join(parts).strip()
            if not text:
                raise ValueError("empty model output")
            runner.last_used_fallback = False
            await send_event({"type": "debate_turn", "agent": agent, "round": round_no, "round_label": round_label, "text": text})
            return text, False
        except Exception:
            runner.last_used_fallback = True
            await send_event(
                {
                    "type": "status",
                    "message": "Live model stream failed; falling back to batch generation or demo.",
                }
            )
            return "", True

    async def _stream_turn_simulated(
        self,
        *,
        send_event: SendEventFn,
        agent: str,
        round_no: int,
        round_label: str,
        text: str,
    ) -> None:
        await send_event({"type": "debate_turn_start", "agent": agent, "round": round_no, "round_label": round_label})
        for chunk in self._stream_chunks(text):
            await send_event(
                {
                    "type": "debate_turn_chunk",
                    "agent": agent,
                    "round": round_no,
                    "round_label": round_label,
                    "chunk": chunk,
                }
            )
            await self._stream_pause_after(chunk)
        await send_event({"type": "debate_turn", "agent": agent, "round": round_no, "round_label": round_label, "text": text})

    @staticmethod
    def _stream_chunks(text: str) -> list[str]:
        if not text:
            return [""]
        chunks: list[str] = []
        for m in re.finditer(r"\S+\s*", text):
            token = m.group(0)
            word_m = re.match(r"^(\S+)(\s*)$", token)
            if not word_m:
                chunks.append(token)
                continue
            word, trailing = word_m.groups()
            if len(word) <= 14:
                chunks.append(token)
                continue
            i = 0
            n = len(word)
            while i < n:
                step = min(random.randint(2, 5), n - i)
                piece = word[i : i + step]
                i += step
                if i >= n:
                    piece += trailing
                chunks.append(piece)
        return chunks

    @staticmethod
    async def _stream_pause_after(chunk: str) -> None:
        tail = chunk.rstrip()
        delay = random.uniform(0.02, 0.048)
        if not tail:
            await asyncio.sleep(min(delay, 0.06))
            return
        last = tail[-1]
        if last in ".!?":
            delay += random.uniform(0.08, 0.19)
        elif last in ",;:":
            delay += random.uniform(0.025, 0.06)
        elif last in "\n\r":
            delay += random.uniform(0.045, 0.095)
        else:
            delay += random.uniform(0.0, 0.02)
        await asyncio.sleep(min(delay, 0.34))
