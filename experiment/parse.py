"""Score model text. The reason sentence never changes the yes/no score."""

from __future__ import annotations

import re


_ANSWER_LINE = re.compile(r"^\s*Answer:\s*([AB])\b")
_REASON_LINE = re.compile(r"^\s*Reason:\s*(.*)$")


def parse_letter_only(raw: str) -> str | None:
    if "A" in raw and "B" in raw:
        return None
    stripped = raw.strip().rstrip(".").strip()
    if stripped in {"A", "B"}:
        return stripped
    return None


def parse_reason_then_letter(raw: str) -> tuple[str | None, str | None]:
    reason: str | None = None
    letter: str | None = None
    for line in raw.splitlines():
        reason_match = _REASON_LINE.match(line)
        if reason_match is not None and reason is None:
            reason = reason_match.group(1).strip()
            continue
        answer_match = _ANSWER_LINE.match(line)
        if answer_match is not None and reason is not None and letter is None:
            letter = answer_match.group(1)
    if letter is None:
        return None, None
    return reason or "", letter
