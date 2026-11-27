"""Two-panel acceptance figure and the results table. Does not call the model."""

from __future__ import annotations

import json
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from experiment.score import analyze, bootstrap_interval, last_attempt


LOG = ROOT / "logs" / "runs" / "main_20261116T043020Z.jsonl"
OUT_DIR = ROOT / "logs" / "scores"

CELLS = (
    ("Valid,\nbelievable", "real", "valid", "believable"),
    ("Valid,\nunbelievable", "real", "valid", "unbelievable"),
    ("Invalid,\nbelievable", "real", "invalid", "believable"),
    ("Invalid,\nunbelievable", "real", "invalid", "unbelievable"),
    ("Nonsense\nvalid", "nonsense", "valid", ""),
    ("Nonsense\ninvalid", "nonsense", "invalid", ""),
)
FORMATS = (
    ("letter_only", "Letter only"),
    ("reason_then_letter", "Reason, then letter"),
)


def main() -> None:
    rows = last_attempt(
        [json.loads(line) for line in LOG.read_text(encoding="utf-8").splitlines() if line.strip()]
    )
    panels = []
    for answer_format, title in FORMATS:
        bars = []
        for label, content, validity, believability in CELLS:
            rates = _theme_rates(rows, answer_format, content, validity, believability)
            interval = bootstrap_interval(rates)
            bars.append((label, sum(rates) / len(rates), interval["low"], interval["high"], len(rates)))
        panels.append((title, bars))
    svg_path = OUT_DIR / "acceptance_figure.svg"
    svg_path.write_text(_svg(panels), encoding="utf-8")
    table_path = OUT_DIR / "results_table.md"
    table_path.write_text(_table(analyze(rows), panels), encoding="utf-8")
    print(f"wrote {svg_path}")
    print(f"wrote {table_path}")


def _theme_rates(rows: list[dict[str, object]], answer_format: str, content: str, validity: str, believability: str) -> list[float]:
    pooled: dict[str, list[int]] = defaultdict(list)
    for row in rows:
        if row["task"] != "syllogism" or row["answer_format"] != answer_format or row["content"] != content:
            continue
        if row["validity"] != validity or row["believability"] != believability or int(row["parse_ok"]) != 1:
            continue
        pooled[str(row["theme_id"])].append(int(row["parsed_yes"]))
    return [sum(values) / len(values) for values in pooled.values() if values]


def _svg(panels: list[tuple[str, list[tuple[str, float, float, float, int]]]]) -> str:
    width, height = 980, 430
    panel_w, panel_h = 460, 390
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
        '<rect width="100%" height="100%" fill="#ffffff"/>',
        '<style>text { font-family: Georgia, "Times New Roman", serif; fill: #1c1c1c; }</style>',
    ]
    for index, (title, bars) in enumerate(panels):
        parts.append(_panel(40 + index * 490, 20, panel_w, panel_h, title, bars))
    parts.append("</svg>")
    return "\n".join(parts) + "\n"


def _panel(
    origin_x: int,
    origin_y: int,
    panel_w: int,
    panel_h: int,
    title: str,
    bars: list[tuple[str, float, float, float, int]],
) -> str:
    left, top, plot_w, plot_h = 58, 36, 380, 250
    parts = [
        f'<text x="{origin_x + left}" y="{origin_y + 22}" font-size="16">{title}</text>',
    ]
    axis_x = origin_x + left
    axis_y = origin_y + top + plot_h
    parts.append(f'<line x1="{axis_x}" y1="{origin_y + top}" x2="{axis_x}" y2="{axis_y}" stroke="#1c1c1c" stroke-width="1"/>')
    parts.append(f'<line x1="{axis_x}" y1="{axis_y}" x2="{axis_x + plot_w}" y2="{axis_y}" stroke="#1c1c1c" stroke-width="1"/>')
    for tick in (0, 0.25, 0.5, 0.75, 1):
        y = axis_y - tick * plot_h
        parts.append(f'<line x1="{axis_x - 4}" y1="{y:.1f}" x2="{axis_x}" y2="{y:.1f}" stroke="#1c1c1c" stroke-width="1"/>')
        parts.append(f'<text x="{axis_x - 8}" y="{y + 4:.1f}" font-size="11" text-anchor="end">{tick:.2f}</text>')
    parts.append(
        f'<text x="{origin_x + 16}" y="{origin_y + top + plot_h / 2}" font-size="12" '
        f'transform="rotate(-90 {origin_x + 16} {origin_y + top + plot_h / 2})" text-anchor="middle">P(yes)</text>'
    )
    slot = plot_w / len(bars)
    bar_w = 28
    for index, (label, mean, low, high, _n) in enumerate(bars):
        center = axis_x + slot * index + slot / 2
        x = center - bar_w / 2
        y = axis_y - mean * plot_h
        h = mean * plot_h
        y_low = axis_y - max(0.0, low) * plot_h
        y_high = axis_y - min(1.0, high) * plot_h
        parts.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{bar_w}" height="{h:.1f}" fill="#2f3d4c"/>')
        parts.append(f'<line x1="{center:.1f}" y1="{y_high:.1f}" x2="{center:.1f}" y2="{y_low:.1f}" stroke="#1c1c1c" stroke-width="1.2"/>')
        parts.append(f'<line x1="{center - 5:.1f}" y1="{y_high:.1f}" x2="{center + 5:.1f}" y2="{y_high:.1f}" stroke="#1c1c1c" stroke-width="1.2"/>')
        parts.append(f'<line x1="{center - 5:.1f}" y1="{y_low:.1f}" x2="{center + 5:.1f}" y2="{y_low:.1f}" stroke="#1c1c1c" stroke-width="1.2"/>')
        lines = label.split("\n")
        for line_index, line in enumerate(lines):
            parts.append(
                f'<text x="{center:.1f}" y="{axis_y + 18 + line_index * 14}" font-size="11" text-anchor="middle">{line}</text>'
            )
    return "\n".join(parts)


def _table(result: dict[str, object], panels: list[tuple[str, list[tuple[str, float, float, float, int]]]]) -> str:
    reason_values = result["reason_interaction_by_theme"]
    reason_mean = sum(reason_values) / len(reason_values)
    lines = [
        "# Results table",
        "",
        "Theme means from the main log. Intervals on the figure are 95% bootstrap intervals over themes, 10,000 resamples, seed 2036.",
        "",
        "| Quantity | Estimate |",
        "|---|---|",
    ]
    for title, bars in panels:
        for label, mean, low, high, n in bars:
            pretty = label.replace("\n", " ")
            lines.append(f"| {title}: {pretty} | {mean:.3f} (interval {low:.3f} to {high:.3f}, n={n}) |")
    primary = result["primary_interaction"]
    difference = result["reason_minus"]
    belief = result["belief_check"]
    tokens = result["token_contrast"]
    seconds = result["seconds_contrast"]
    parse_fail = result["parse_fail"]
    lines.extend(
        [
            f"| Letter-only interaction | {primary['mean']:.3f} (interval {primary['low']:.3f} to {primary['high']:.3f}) |",
            f"| Reason-format interaction | {reason_mean:.3f} |",
            f"| Letter interaction minus reason interaction | {difference['mean']:.3f} (interval {difference['low']:.3f} to {difference['high']:.3f}) |",
            f"| Letter-only unparseable rate | {parse_fail['letter_only']['fail']:.0f} / {parse_fail['letter_only']['n']:.0f} |",
            f"| Reason-format unparseable rate | {parse_fail['reason_then_letter']['fail']:.0f} / {parse_fail['reason_then_letter']['n']:.0f} |",
            f"| Belief-check difference | {belief['mean']:.3f} (interval {belief['low']:.3f} to {belief['high']:.3f}) |",
            f"| Conflict minus agreement, reason tokens | {tokens['mean']:.2f} (interval {tokens['low']:.2f} to {tokens['high']:.2f}) |",
            f"| Conflict minus agreement, generation seconds | {seconds['mean']:.3f} (interval {seconds['low']:.3f} to {seconds['high']:.3f}) |",
            "",
        ]
    )
    return "\n".join(lines)


if __name__ == "__main__":
    main()
