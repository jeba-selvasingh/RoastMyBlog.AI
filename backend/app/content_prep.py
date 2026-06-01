from __future__ import annotations

import re

_EMAIL_RE = re.compile(
    r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b",
)
# Loose phone pattern: avoids aggressive redaction of arbitrary number runs
_PHONE_RE = re.compile(
    r"\b(?:\+?\d{1,3}[-.\s])?(?:\(?\d{3}\)?[-.\s])\d{3}[-.\s]?\d{4}\b",
)


def redact_pii(text: str) -> tuple[str, int]:
    """Replace common email/phone patterns. Returns (redacted_text, replacement_count)."""
    total = 0
    t, n = _EMAIL_RE.subn("[REDACTED_EMAIL]", text)
    total += n
    t, n = _PHONE_RE.subn("[REDACTED_PHONE]", t)
    total += n
    return t, total


def truncate_content(text: str, max_chars: int) -> tuple[str, bool, int]:
    """Returns (possibly_truncated_text, was_truncated, original_length)."""
    original = len(text)
    if original <= max_chars:
        return text, False, original
    clipped = text[:max_chars].rstrip()
    return f"{clipped}\n\n[... content truncated for processing ...]", True, original
