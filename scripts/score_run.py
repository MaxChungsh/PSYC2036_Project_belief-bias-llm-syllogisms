"""Score any run log with the frozen tests and write figure + table. Does not call the model."""

from __future__ import annotations

import argparse
import importlib.util
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from experiment.score import analyze, bootstrap_interval, last_attempt


def _load_make_figure():
    path = ROOT / "scripts" / "make_figure.py"
    spec = importlib.util.spec_from_file_location("make_figure_mod", path)
    if spec is None or spec.loader is None:
        raise SystemExit(f"cannot load {path}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("log", type=Path, help="path to a .jsonl run log")
    parser.add_argument(
        "--out-dir",
        type=Path,
        default=None,
        help="directory for scores (default: logs/scores/<log stem>)",
    )
    args = parser.parse_args()
    log_path = args.log if args.log.is_absolute() else ROOT / args.log
    if not log_path.exists():
        raise SystemExit(f"missing log: {log_path}")
    out_dir = args.out_dir
    if out_dir is None:
        out_dir = ROOT / "logs" / "scores" / log_path.stem
    elif not out_dir.is_absolute():
        out_dir = ROOT / out_dir
    out_dir.mkdir(parents=True, exist_ok=True)

    fig = _load_make_figure()
    rows = last_attempt(
        [json.loads(line) for line in log_path.read_text(encoding="utf-8").splitlines() if line.strip()]
    )
    summary = analyze(rows)
    (out_dir / f"{log_path.stem}.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")

    panels = []
    for answer_format, title in fig.FORMATS:
        bars = []
        for label, content, validity, believability in fig.CELLS:
            rates = fig._theme_rates(rows, answer_format, content, validity, believability)
            interval = bootstrap_interval(rates)
            bars.append((label, sum(rates) / len(rates), interval["low"], interval["high"], len(rates)))
        panels.append((title, bars))
    svg_path = out_dir / "acceptance_figure.svg"
    svg_path.write_text(fig._svg(panels), encoding="utf-8")
    table_path = out_dir / "results_table.md"
    table_body = fig._table(summary, panels)
    # Keep table wording honest for exploratory logs.
    if "exploratory" in log_path.stem:
        table_body = table_body.replace(
            "Theme means from the main log.",
            "Theme means from the exploratory multi-LLM replication log.",
        )
    table_path.write_text(table_body, encoding="utf-8")

    primary = summary["primary_interaction"]
    print(f"rows={len(rows)}")
    print(
        f"primary_interaction mean={primary['mean']:.3f} "
        f"CI=[{primary['low']:.3f}, {primary['high']:.3f}] p={primary['p']:.3f}"
    )
    parse = summary["parse_fail"]
    print(
        f"parse_fail letter={parse['letter_only']['fail']:.0f}/{parse['letter_only']['n']:.0f} "
        f"reason={parse['reason_then_letter']['fail']:.0f}/{parse['reason_then_letter']['n']:.0f}"
    )
    print(f"wrote {out_dir / (log_path.stem + '.json')}")
    print(f"wrote {svg_path}")
    print(f"wrote {table_path}")


if __name__ == "__main__":
    main()
