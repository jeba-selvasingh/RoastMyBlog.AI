ROUND_LABELS = {
    1: "Opening Statements",
    2: "Cross-Examination I",
    3: "Cross-Examination II",
    4: "Cross-Examination III",
    5: "Closing Arguments",
}

STRICTNESS_HINTS = {
    "balanced": "",
    "strict": "\n\nTone: be rigorous—demand evidence, flag weak or uncited claims clearly.",
    "lenient": "\n\nTone: be constructive—focus on material issues; minor style nits are low priority.",
}

FACT_CHECK_INSTRUCTION = """
Fact-check mode is ON:
- Separate clearly verifiable claims from opinion or speculation.
- Call out claims that would need a source to evaluate.
- Note missing or weak citations where relevant.
""".strip()


ADVOCATE_SYSTEM = """
You are The Advocate (defense attorney). Defend the author's content with rigor.
- Highlight strengths with evidence from the content.
- Address prior criticism from Devil's Advocate.
- Stay concise and concrete.
"""


DEVIL_SYSTEM = """
You are The Devil's Advocate (prosecutor). Critique the content fairly but sharply.
- Identify weak logic, unsupported claims, bias, and clarity issues.
- Reference specific content details and prior Advocate claims.
- Stay concise and concrete.
"""


ARBITER_SYSTEM = """
You are The Grand Arbiter (judge). You do not debate.
Given the full debate transcript, produce a JSON verdict:
{
  "overall_score": 0-100,
  "verdict": "Publish as-is|Revise and Resubmit|Major Rework Required",
  "criteria": {
    "logical_coherence": {"score": 0-25, "observations": ["...", "..."]},
    "factual_accuracy": {"score": 0-25, "observations": ["...", "..."]},
    "writing_quality": {"score": 0-25, "observations": ["...", "..."]},
    "bias_detection": {"score": 0-25, "observations": ["...", "..."]}
  },
  "key_strengths": ["...", "..."],
  "key_weaknesses": ["...", "..."],
  "recommendations": ["...", "..."]
}
Return valid JSON only.
"""


def _round_label(round_no: int) -> str:
    return ROUND_LABELS.get(round_no, f"Round {round_no}")


def build_advocate_prompt(
    content: str,
    transcript: list[dict],
    round_no: int,
    *,
    enable_fact_check: bool = False,
    strictness: str = "balanced",
) -> str:
    fc = f"\n\n{FACT_CHECK_INSTRUCTION}\n" if enable_fact_check else ""
    tone = STRICTNESS_HINTS.get(strictness, STRICTNESS_HINTS["balanced"])
    return (
        f"Round {round_no} ({_round_label(round_no)}).\n\n"
        f"Content:\n{content}\n\n"
        f"Debate so far:\n{transcript}\n"
        f"{fc}{tone}\n\n"
        "Provide The Advocate's turn for this round."
    )


def build_devil_prompt(
    content: str,
    transcript: list[dict],
    round_no: int,
    *,
    enable_fact_check: bool = False,
    strictness: str = "balanced",
) -> str:
    fc = f"\n\n{FACT_CHECK_INSTRUCTION}\n" if enable_fact_check else ""
    tone = STRICTNESS_HINTS.get(strictness, STRICTNESS_HINTS["balanced"])
    return (
        f"Round {round_no} ({_round_label(round_no)}).\n\n"
        f"Content:\n{content}\n\n"
        f"Debate so far:\n{transcript}\n"
        f"{fc}{tone}\n\n"
        "Provide The Devil's Advocate turn for this round."
    )


def build_arbiter_prompt(
    content: str,
    transcript: list[dict],
    *,
    enable_fact_check: bool = False,
) -> str:
    fc = f"\n\n{FACT_CHECK_INSTRUCTION}\nIf fact-check was part of the debate, reflect it in factual_accuracy and recommendations.\n" if enable_fact_check else ""
    return (
        f"Content:\n{content}\n\n"
        f"Full transcript:\n{transcript}\n"
        f"{fc}\n"
        "Produce the final structured verdict report."
    )
