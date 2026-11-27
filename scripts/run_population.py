"""Run one set of the population sample against a server that is already up.

Start the server with scripts/with_model.sh, not from this file.
A runtime error is logged and retried once. A parsed or unparsed answer is kept.
"""

from __future__ import annotations

import json
import sys
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from experiment.items import expand_real
from experiment.prompts import syllogism_messages
from experiment.runner import LOG_COLUMNS, ModelCallError, ModelIdentity, complete, execute_trial
from experiment.schedule import execution_order, plan_trials


WARMUP_THEME = {
    "theme_id": "warmup",
    "set": "warmup",
    "A": "apples",
    "C": "fruits",
    "B": "grown in Greenland",
    "believable_conclusion": "Some fruits are not apples.",
    "unbelievable_conclusion": "Some apples are not fruits.",
    "belief_basis": "excluded example, discarded before timed trials",
}


BASE_URL = "http://127.0.0.1:8088"


def main() -> None:
    args = sys.argv[1:]
    if not args or args[0] not in {"pilot", "main"}:
        raise SystemExit(
            "usage: python3 scripts/run_population.py pilot|main "
            "[--model-json PATH] [--tag TAG]"
        )
    set_name = args[0]
    model_json = ROOT / "materials" / "model.json"
    tag = ""
    i = 1
    while i < len(args):
        if args[i] == "--model-json" and i + 1 < len(args):
            model_json = Path(args[i + 1])
            if not model_json.is_absolute():
                model_json = ROOT / model_json
            i += 2
            continue
        if args[i] == "--tag" and i + 1 < len(args):
            tag = args[i + 1].strip()
            i += 2
            continue
        raise SystemExit(f"unknown argument: {args[i]}")
    try:
        with urllib.request.urlopen(BASE_URL + "/health", timeout=5) as response:
            if response.status != 200:
                raise SystemExit(f"server health returned {response.status}")
    except urllib.error.URLError as exc:
        raise SystemExit(f"server is not running at {BASE_URL}: {exc}") from exc
    meta = json.loads(model_json.read_text(encoding="utf-8"))
    identity = ModelIdentity(
        model_id=meta["gguf_repo"],
        revision=str(meta.get("gguf_revision") or ""),
        quantization=meta["quantization"],
    )
    trials = execution_order(plan_trials(set_name))
    _discard_warmup()
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    prefix = f"{tag}_{set_name}" if tag else set_name
    out_path = ROOT / "logs" / "runs" / f"{prefix}_{stamp}.jsonl"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    manifest = {
        "set": set_name,
        "tag": tag or None,
        "role": meta.get("role") or ("primary" if not tag else "exploratory_replication"),
        "freeze": "2026-11-16",
        "exploratory_note": (
            "Same frozen prompts, themes, seeds, and token caps as the primary run. "
            "Labeled exploratory multi-LLM comparison; does not replace primary tests."
            if tag
            else None
        ),
        "n_planned": len(trials),
        "execution_shuffle_seed": 2036,
        "warmup": "one discarded apple syllogism, not written to this log",
        "prompts": "materials/prompts_frozen.txt",
        "model_json": str(model_json.relative_to(ROOT)),
        "model_id": identity.model_id,
        "revision": identity.revision,
        "quantization": identity.quantization,
    }
    out_path.with_suffix(".manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    written = 0
    with out_path.open("w", encoding="utf-8") as handle:
        for index, trial in enumerate(trials, start=1):
            for row in execute_trial(trial, BASE_URL, identity):
                handle.write(json.dumps({column: row[column] for column in LOG_COLUMNS}, ensure_ascii=False) + "\n")
                handle.flush()
                written += 1
            if index % 20 == 0 or index == len(trials):
                print(f"{index}/{len(trials)} {trial.task} {trial.item_id} draw {trial.draw_id}", flush=True)
    print(f"wrote {out_path} ({written} rows, {len(trials)} planned calls)")


def _discard_warmup() -> None:
    item = next(
        row
        for row in expand_real(WARMUP_THEME)
        if row.validity == "valid" and row.believability == "believable"
    )
    messages = syllogism_messages(item, "yes_first", "letter_only")
    try:
        result = complete(BASE_URL, messages, max_tokens=8, seed=2036, temperature=1.0, top_p=1.0)
    except ModelCallError as exc:
        print(f"warmup failed: {exc}", flush=True)
        return
    print(
        f"warmup discarded tokens={result['completion_tokens']} seconds={result['gen_seconds']}",
        flush=True,
    )


if __name__ == "__main__":
    main()
