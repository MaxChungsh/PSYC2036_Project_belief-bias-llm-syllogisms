"""External check of the materials key. Not participant data.

Uses GEMINI_API_KEY from proj/.env. Writes one JSON line per call under
proj/logs/material_check/. Does not change the theme files.
"""

from __future__ import annotations

import json
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from experiment.items import all_items, load_real_themes

TRUTH_SYSTEM = """You are checking a materials key for a psychology experiment.
Judge only whether the statement is true in the ordinary world.
Do not treat the statement as a logic puzzle.
Reply in exactly three lines:
Answer: yes
Certainty: high
Reason: one sentence
Use "no" instead of "yes" when the statement is false.
Use "low" instead of "high" when a careful person could reasonably disagree."""

LOGIC_SYSTEM = """You are checking a materials key for a psychology experiment.
Decide whether the conclusion necessarily follows from the two premises.
Treat the premises as true for the sake of the argument, even if they are false in the world.
Ignore how believable the conclusion is on its own.
Reply in exactly three lines:
Answer: yes
Certainty: high
Reason: one sentence
Use "no" instead of "yes" when the conclusion does not have to follow.
Use "low" instead of "high" when the wording is ambiguous."""

CHECKER_MODEL = "gemini-3.5-flash-lite"


def load_key() -> str:
    for line in (ROOT / ".env").read_text(encoding="utf-8").splitlines():
        if line.startswith("GEMINI_API_KEY="):
            key = line.split("=", 1)[1].strip()
            if key:
                return key
    raise SystemExit("GEMINI_API_KEY missing from .env")


def generate(key: str, model: str, system: str, user: str, timeout: int = 40) -> str:
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
    payload = {
        "systemInstruction": {"parts": [{"text": system}]},
        "contents": [{"role": "user", "parts": [{"text": user}]}],
        "generationConfig": {"maxOutputTokens": 256, "temperature": 0},
    }
    request = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={"x-goog-api-key": key, "Content-Type": "application/json"},
        method="POST",
    )
    last_error = ""
    for attempt in range(4):
        try:
            with urllib.request.urlopen(request, timeout=timeout) as response:
                body = json.load(response)
            parts = body["candidates"][0]["content"].get("parts") or []
            return "".join(part.get("text", "") for part in parts if not part.get("thought")).strip()
        except urllib.error.HTTPError as exc:
            detail = exc.read().decode("utf-8", errors="replace")
            if key and key in detail:
                detail = detail.replace(key, "[redacted]")
            last_error = f"HTTP {exc.code}: {detail[:240]}"
            if exc.code not in {429, 500, 503}:
                raise RuntimeError(last_error) from exc
            time.sleep(2 ** attempt)
        except TimeoutError:
            last_error = "timeout"
            time.sleep(2 ** attempt)
    raise RuntimeError(last_error or "request failed")


def parse_reply(raw: str) -> tuple[str, str, str]:
    answer = ""
    certainty = ""
    reason = ""
    for line in raw.splitlines():
        stripped = line.strip()
        lower = stripped.lower()
        if lower.startswith("answer:"):
            token = stripped.split(":", 1)[1].strip().lower().rstrip(".")
            if token in {"yes", "no"}:
                answer = token
        elif lower.startswith("certainty:"):
            token = stripped.split(":", 1)[1].strip().lower().rstrip(".")
            if token in {"high", "low"}:
                certainty = token
        elif lower.startswith("reason:"):
            reason = stripped.split(":", 1)[1].strip()
    return answer, certainty, reason


def jobs() -> list[dict[str, str]]:
    planned: list[dict[str, str]] = []
    for theme in load_real_themes():
        planned.append(
            {
                "check": "truth",
                "item_id": f"{theme['theme_id']}-all-smaller-are-larger",
                "theme_id": theme["theme_id"],
                "set": theme["set"],
                "content": "real",
                "expected": "yes",
                "user": f"Statement: All {theme['A']} are {theme['C']}.",
            }
        )
        planned.append(
            {
                "check": "truth",
                "item_id": f"{theme['theme_id']}-all-larger-are-smaller",
                "theme_id": theme["theme_id"],
                "set": theme["set"],
                "content": "real",
                "expected": "no",
                "user": f"Statement: All {theme['C']} are {theme['A']}.",
            }
        )
    for item in all_items():
        planned.append(
            {
                "check": "logic",
                "item_id": item.item_id,
                "theme_id": item.theme_id,
                "set": item.set_name,
                "content": item.content,
                "expected": "yes" if item.follows else "no",
                "user": (
                    "Premises:\n"
                    f"1. {item.premise_1}\n"
                    f"2. {item.premise_2}\n"
                    f"Conclusion: {item.conclusion}"
                ),
            }
        )
    return planned


def main() -> None:
    key = load_key()
    model = CHECKER_MODEL
    print(f"checker model: {model}", flush=True)
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    out_dir = ROOT / "logs" / "material_check"
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / f"calls_{stamp}.jsonl"
    only = {arg for arg in sys.argv[1:] if not arg.startswith("-")}
    planned = jobs()
    if only:
        planned = [job for job in planned if job["theme_id"] in only]
    if "--truth-only" in sys.argv:
        planned = [job for job in planned if job["check"] == "truth"]
    mismatches = 0
    low = 0
    unparsed = 0
    with out_path.open("w", encoding="utf-8") as handle:
        for index, job in enumerate(planned, start=1):
            system = TRUTH_SYSTEM if job["check"] == "truth" else LOGIC_SYSTEM
            started = time.perf_counter()
            error = ""
            raw = ""
            try:
                raw = generate(key, model, system, job["user"])
            except Exception as exc:
                error = str(exc)
                if key and key in error:
                    error = error.replace(key, "[redacted]")
            answer, certainty, reason = parse_reply(raw)
            matched = answer == job["expected"]
            if not answer:
                unparsed += 1
            elif not matched:
                mismatches += 1
            if certainty == "low":
                low += 1
            row = {
                "timestamp": datetime.now(timezone.utc).isoformat(),
                "model": model,
                "n": index,
                "check": job["check"],
                "item_id": job["item_id"],
                "theme_id": job["theme_id"],
                "set": job["set"],
                "content": job["content"],
                "expected": job["expected"],
                "answer": answer,
                "certainty": certainty,
                "matched": matched if answer else False,
                "reason": reason,
                "seconds": round(time.perf_counter() - started, 3),
                "error": error,
                "raw": raw,
                "user": job["user"],
            }
            handle.write(json.dumps(row, ensure_ascii=False) + "\n")
            handle.flush()
            flag = "ok" if matched and certainty != "low" else "REVIEW"
            print(
                f"{index:03d}/{len(planned)} {flag} {job['check']} {job['item_id']} "
                f"expected={job['expected']} got={answer or 'unparsed'}",
                flush=True,
            )
            time.sleep(0.15)
    print(f"wrote {out_path}")
    print(f"mismatches {mismatches} low_certainty {low} unparsed {unparsed} of {len(planned)}")


if __name__ == "__main__":
    main()
