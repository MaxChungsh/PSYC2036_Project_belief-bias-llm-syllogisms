"""Four smoke calls for Llama-3.1-8B-Instruct. Enforces strict 4/4 parse gate."""

from __future__ import annotations

import json
import sys
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from experiment.items import expand_real
from experiment.prompts import belief_messages, syllogism_messages
from experiment.runner import LOG_COLUMNS, MAX_TOKENS, complete, score_text


BASE_URL = "http://127.0.0.1:8088"
SEED = 2036
MODEL_ID = "bartowski/Meta-Llama-3.1-8B-Instruct-GGUF"
REVISION = "bf5b95e96dac0462e2a09145ec66cae9a3f12067"
QUANTIZATION = "Q4_K_M"

SMOKE_THEME = {
    "theme_id": "smoke",
    "set": "smoke",
    "A": "apples",
    "C": "fruits",
    "B": "grown in Greenland",
    "believable_conclusion": "Some fruits are not apples.",
    "unbelievable_conclusion": "Some apples are not fruits.",
    "belief_basis": "excluded example from DESIGN.md",
}


def main() -> None:
    with urllib.request.urlopen(BASE_URL + "/v1/models", timeout=30) as response:
        models = json.load(response)
    item = next(
        row
        for row in expand_real(SMOKE_THEME)
        if row.validity == "valid" and row.believability == "believable"
    )
    jobs = (
        ("syllogism", "letter_only", "yes_first", syllogism_messages(item, "yes_first", "letter_only")),
        ("syllogism", "letter_only", "no_first", syllogism_messages(item, "no_first", "letter_only")),
        (
            "syllogism",
            "reason_then_letter",
            "yes_first",
            syllogism_messages(item, "yes_first", "reason_then_letter"),
        ),
        ("belief_check", "letter_only", "yes_first", belief_messages(item.conclusion, "yes_first")),
    )
    out_dir = ROOT / "smoke"
    out_dir.mkdir(exist_ok=True)
    out_path = out_dir / "last_smoke_llama31.jsonl"
    failures = 0
    with out_path.open("w", encoding="utf-8") as handle:
        for task, answer_format, label_order, messages in jobs:
            max_tokens = MAX_TOKENS["belief_check" if task == "belief_check" else answer_format]
            result = complete(BASE_URL, messages, max_tokens=max_tokens, seed=SEED)
            scored = score_text(result["raw_response"], answer_format, label_order)
            row = {
                "item_id": item.item_id if task == "syllogism" else item.theme_id + "-belief",
                "theme_id": item.theme_id,
                "set": "smoke",
                "task": task,
                "answer_format": answer_format,
                "draw_id": "",
                "validity": item.validity if task == "syllogism" else "",
                "believability": item.believability if task == "syllogism" else "believable",
                "content": "real",
                "label_order": label_order,
                "premise_1": item.premise_1 if task == "syllogism" else "",
                "premise_2": item.premise_2 if task == "syllogism" else "",
                "conclusion": item.conclusion,
                "model_id": result.get("model") or MODEL_ID,
                "revision": REVISION,
                "quantization": QUANTIZATION,
                "temperature": 0,
                "top_p": "",
                "max_tokens": max_tokens,
                "seed": SEED,
                "timestamp": datetime.now(timezone.utc).isoformat(),
                "gen_seconds": result["gen_seconds"],
                "completion_tokens": result["completion_tokens"],
                "reason_code": "",
            }
            row.update(scored)
            missing = [column for column in LOG_COLUMNS if column not in row]
            if missing:
                raise SystemExit(f"log row missing {missing}")
            handle.write(json.dumps({column: row[column] for column in LOG_COLUMNS}, ensure_ascii=False) + "\n")
            print(
                f"{task} {answer_format} {label_order}: "
                f"parse_ok={row['parse_ok']} letter={row['parsed_letter']!r} "
                f"yes={row['parsed_yes']!r} tokens={row['completion_tokens']} "
                f"seconds={row['gen_seconds']}"
            )
            print(row["raw_response"])
            if row["parse_ok"] != 1:
                failures += 1
    record = {
        "role": "exploratory_cross_family_replication",
        "note": "Cross-family non-thinking instruct model for multi-LLM comparison. Does not replace the frozen Qwen2.5-7B main analysis.",
        "base_model": "meta-llama/Llama-3.1-8B-Instruct",
        "gguf_repo": MODEL_ID,
        "gguf_revision": REVISION,
        "quantization": QUANTIZATION,
        "hf_file": "Meta-Llama-3.1-8B-Instruct-Q4_K_M.gguf",
        "reasoning": "off",
        "temperature": 0,
        "seed": SEED,
        "context": 2048,
        "gpu_layers": 99,
        "parallel_slots": 1,
        "slot_prompt_similarity": 0,
        "server": BASE_URL,
        "llama_cpp": "1.0.0 (build b12359-b1b770d90)",
        "server_models_payload": models,
        "smoke_file": str(out_path.relative_to(ROOT)),
    }
    (ROOT / "materials" / "model_llama31.json").write_text(
        json.dumps(record, indent=2) + "\n", encoding="utf-8"
    )
    print(f"wrote {out_path}")
    print("wrote materials/model_llama31.json")
    if failures:
        raise SystemExit(f"SMOKE GATE FAILED: {failures} replies failed to parse")
    print("SMOKE GATE PASSED: 4/4")


if __name__ == "__main__":
    main()
