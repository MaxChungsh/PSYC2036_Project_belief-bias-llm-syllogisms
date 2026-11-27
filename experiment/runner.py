"""One fresh completion against the local llama-server.

A bad answer is not retried. A runtime or timeout error is logged and retried once.
"""

from __future__ import annotations

import json
import time
import urllib.error
import urllib.request
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Any, Callable

from experiment.parse import parse_letter_only, parse_reason_then_letter
from experiment.prompts import letter_means_yes
from experiment.schedule import MAX_TOKENS, Trial


LOG_COLUMNS = (
    "item_id",
    "theme_id",
    "set",
    "task",
    "answer_format",
    "draw_id",
    "validity",
    "believability",
    "content",
    "label_order",
    "premise_1",
    "premise_2",
    "conclusion",
    "model_id",
    "revision",
    "quantization",
    "temperature",
    "top_p",
    "max_tokens",
    "seed",
    "timestamp",
    "gen_seconds",
    "completion_tokens",
    "raw_response",
    "reason_text",
    "reason_code",
    "parsed_letter",
    "parsed_yes",
    "parse_ok",
)


class ModelCallError(RuntimeError):
    pass


def complete(
    base_url: str,
    messages: list[dict[str, str]],
    max_tokens: int,
    seed: int = 2036,
    temperature: float = 0.0,
    top_p: float | None = None,
) -> dict[str, Any]:
    payload: dict[str, Any] = {
        "messages": messages,
        "temperature": temperature,
        "max_tokens": max_tokens,
        "seed": seed,
        "stream": False,
    }
    if top_p is not None:
        payload["top_p"] = top_p
    request = urllib.request.Request(
        base_url.rstrip("/") + "/v1/chat/completions",
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    started = time.perf_counter()
    try:
        with urllib.request.urlopen(request, timeout=180) as response:
            body = json.load(response)
    except urllib.error.URLError as exc:
        raise ModelCallError(str(exc)) from exc
    elapsed = time.perf_counter() - started
    choice = body["choices"][0]["message"]
    content = choice.get("content") or ""
    reasoning = choice.get("reasoning_content") or ""
    if reasoning:
        content = f"{content}\n<hidden_reasoning>\n{reasoning}"
    usage = body.get("usage") or {}
    return {
        "raw_response": content,
        "completion_tokens": usage.get("completion_tokens"),
        "prompt_tokens": usage.get("prompt_tokens"),
        "gen_seconds": round(elapsed, 4),
        "response_id": body.get("id"),
        "model": body.get("model"),
    }


def score_text(raw: str, answer_format: str, label_order: str) -> dict[str, Any]:
    if answer_format == "letter_only":
        letter = parse_letter_only(raw)
        reason = ""
    elif answer_format == "reason_then_letter":
        reason, letter = parse_reason_then_letter(raw)
    else:
        raise ValueError(f"unknown answer format: {answer_format}")
    parsed_yes = "" if letter is None else letter_means_yes(letter, label_order)
    return {
        "raw_response": raw,
        "reason_text": "" if reason is None else reason,
        "reason_code": "",
        "parsed_letter": "" if letter is None else letter,
        "parsed_yes": parsed_yes,
        "parse_ok": int(letter is not None),
    }


@dataclass(frozen=True)
class ModelIdentity:
    model_id: str
    revision: str
    quantization: str


CompleteFn = Callable[..., dict[str, Any]]


def execute_trial(
    trial: Trial,
    base_url: str,
    identity: ModelIdentity,
    complete_fn: CompleteFn = complete,
) -> list[dict[str, Any]]:
    """Return one log row, or two when the first call fails at runtime and is retried."""
    rows: list[dict[str, Any]] = []
    for _attempt in (1, 2):
        try:
            result = complete_fn(
                base_url,
                trial.messages(),
                max_tokens=trial.max_tokens,
                seed=trial.seed,
                temperature=trial.temperature,
                top_p=trial.top_p,
            )
        except ModelCallError as exc:
            rows.append(_trial_row(trial, identity, raw_response=f"runtime_error: {exc}", scored=None))
            continue
        rows.append(
            _trial_row(
                trial,
                identity,
                raw_response=result["raw_response"],
                scored=score_text(result["raw_response"], trial.answer_format, trial.label_order),
                gen_seconds=result["gen_seconds"],
                completion_tokens=result["completion_tokens"],
            )
        )
        return rows
    return rows


def _trial_row(
    trial: Trial,
    identity: ModelIdentity,
    raw_response: str,
    scored: dict[str, Any] | None,
    gen_seconds: float | str = "",
    completion_tokens: int | str | None = "",
) -> dict[str, Any]:
    if scored is None:
        scored = {
            "raw_response": raw_response,
            "reason_text": "",
            "reason_code": "",
            "parsed_letter": "",
            "parsed_yes": "",
            "parse_ok": 0,
        }
    row = {
        "item_id": trial.item_id,
        "theme_id": trial.theme_id,
        "set": trial.set_name,
        "task": trial.task,
        "answer_format": trial.answer_format,
        "draw_id": trial.draw_id,
        "validity": trial.validity,
        "believability": trial.believability,
        "content": trial.content,
        "label_order": trial.label_order,
        "premise_1": trial.premise_1,
        "premise_2": trial.premise_2,
        "conclusion": trial.conclusion,
        "model_id": identity.model_id,
        "revision": identity.revision,
        "quantization": identity.quantization,
        "temperature": trial.temperature,
        "top_p": trial.top_p,
        "max_tokens": trial.max_tokens,
        "seed": trial.seed,
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "gen_seconds": gen_seconds,
        "completion_tokens": "" if completion_tokens is None else completion_tokens,
        "reason_code": "",
    }
    row.update(scored)
    missing = [column for column in LOG_COLUMNS if column not in row]
    if missing:
        raise ValueError(f"log row missing {missing}")
    return {column: row[column] for column in LOG_COLUMNS}
