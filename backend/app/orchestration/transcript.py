from dataclasses import dataclass, field


@dataclass
class TranscriptStore:
    turns: list[dict] = field(default_factory=list)

    def add_turn(self, *, round_no: int, agent: str, text: str, round_label: str) -> None:
        self.turns.append(
            {
                "round": round_no,
                "agent": agent,
                "round_label": round_label,
                "text": text,
            }
        )

    def to_list(self) -> list[dict]:
        return list(self.turns)
