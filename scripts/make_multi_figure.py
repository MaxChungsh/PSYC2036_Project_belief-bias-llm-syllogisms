"""Generate two-panel multi-model Figure 4 (Qwen2.5-7B primary vs. Llama-3.1-8B exploratory)."""

from __future__ import annotations

import json
import subprocess
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from experiment.score import bootstrap_interval, last_attempt

QWEN_LOG = ROOT / "logs" / "runs" / "main_20261116T043020Z.jsonl"
LLAMA_LOG = ROOT / "logs" / "runs" / "exploratory_llama31_main_20261127T052132Z.jsonl"
OUT_SVG = ROOT / "logs" / "scores" / "acceptance_figure_multi.svg"
OUT_PNG = ROOT / "logs" / "scores" / "acceptance_figure_multi.png"

CELLS = (
    ("Valid\nbelievable", "real", "valid", "believable"),
    ("Valid\nunbelievable", "real", "valid", "unbelievable"),
    ("Invalid\nbelievable", "real", "invalid", "believable"),
    ("Invalid\nunbelievable", "real", "invalid", "unbelievable"),
    ("Nonsense\nvalid", "nonsense", "valid", ""),
    ("Nonsense\ninvalid", "nonsense", "invalid", ""),
)

FORMATS = (
    ("letter_only", "A. Letter only"),
    ("reason_then_letter", "B. Reason, then letter"),
)


def _theme_rates(rows, answer_format, content, validity, believability):
    pooled = defaultdict(list)
    for row in rows:
        if row["task"] != "syllogism" or row["answer_format"] != answer_format or row["content"] != content:
            continue
        if row["validity"] != validity or row["believability"] != believability or int(row["parse_ok"]) != 1:
            continue
        pooled[str(row["theme_id"])].append(int(row["parsed_yes"]))
    return [sum(v) / len(v) for v in pooled.values() if v]


def _load(path: Path):
    return last_attempt([json.loads(l) for l in path.read_text(encoding="utf-8").splitlines() if l.strip()])


def _stats(rows, answer_format):
    out = []
    for label, content, val, bel in CELLS:
        rates = _theme_rates(rows, answer_format, content, val, bel)
        mean = sum(rates) / len(rates)
        ci = bootstrap_interval(rates)
        out.append((label, mean, ci["low"], ci["high"]))
    return out


def _panel(origin_y: int, title: str, qstats, lstats, show_legend: bool) -> str:
    axis_x = 68
    plot_w = 520
    top = origin_y + 42
    plot_h = 260
    axis_y = top + plot_h
    parts = [
        f'<text x="{axis_x}" y="{origin_y + 20}" font-size="14" font-weight="bold">{title}</text>',
        f'<text x="14" y="{top - 10}" font-size="11.5">P(yes)</text>',
        f'<line x1="{axis_x}" y1="{top}" x2="{axis_x}" y2="{axis_y}" stroke="#1c1c1c" stroke-width="1.2"/>',
        f'<line x1="{axis_x}" y1="{axis_y}" x2="{axis_x + plot_w}" y2="{axis_y}" stroke="#1c1c1c" stroke-width="1.2"/>',
    ]
    for tick in (0.0, 0.25, 0.50, 0.75, 1.0):
        y = axis_y - tick * plot_h
        if tick > 0:
            parts.append(
                f'<line x1="{axis_x}" y1="{y:.1f}" x2="{axis_x + plot_w}" y2="{y:.1f}" '
                f'stroke="#e0e0e0" stroke-width="0.8"/>'
            )
        parts.append(f'<line x1="{axis_x - 4}" y1="{y:.1f}" x2="{axis_x}" y2="{y:.1f}" stroke="#1c1c1c" stroke-width="1"/>')
        parts.append(f'<text x="{axis_x - 8}" y="{y + 3.5:.1f}" font-size="10.5" text-anchor="end">{tick:.2f}</text>')

    slot = plot_w / len(CELLS)
    bar_w = 29
    gap = 3
    for i in range(len(CELLS)):
        center = axis_x + slot * i + slot / 2
        label = CELLS[i][0]
        # Qwen bar (left)
        _, qm, qlo, qhi = qstats[i]
        qx = center - gap / 2 - bar_w
        qy = axis_y - qm * plot_h
        qh = qm * plot_h
        qcx = qx + bar_w / 2
        qylo = axis_y - max(0.0, qlo) * plot_h
        qyhi = axis_y - min(1.0, qhi) * plot_h
        parts.append(f'<rect x="{qx:.1f}" y="{qy:.1f}" width="{bar_w}" height="{qh:.1f}" fill="#2c3a4b" stroke="#1c1c1c" stroke-width="0.6"/>')
        parts.append(f'<line x1="{qcx:.1f}" y1="{qyhi:.1f}" x2="{qcx:.1f}" y2="{qylo:.1f}" stroke="#1c1c1c" stroke-width="1.2"/>')
        parts.append(f'<line x1="{qcx - 4:.1f}" y1="{qyhi:.1f}" x2="{qcx + 4:.1f}" y2="{qyhi:.1f}" stroke="#1c1c1c" stroke-width="1.2"/>')
        parts.append(f'<line x1="{qcx - 4:.1f}" y1="{qylo:.1f}" x2="{qcx + 4:.1f}" y2="{qylo:.1f}" stroke="#1c1c1c" stroke-width="1.2"/>')

        # Llama bar (right)
        _, lm, llo, lhi = lstats[i]
        lx = center + gap / 2
        ly = axis_y - lm * plot_h
        lh = lm * plot_h
        lcx = lx + bar_w / 2
        lylo = axis_y - max(0.0, llo) * plot_h
        lyhi = axis_y - min(1.0, lhi) * plot_h
        parts.append(f'<rect x="{lx:.1f}" y="{ly:.1f}" width="{bar_w}" height="{lh:.1f}" fill="#9ab3c9" stroke="#2c3a4b" stroke-width="0.8"/>')
        parts.append(f'<line x1="{lcx:.1f}" y1="{lyhi:.1f}" x2="{lcx:.1f}" y2="{lylo:.1f}" stroke="#1c1c1c" stroke-width="1.2"/>')
        parts.append(f'<line x1="{lcx - 4:.1f}" y1="{lyhi:.1f}" x2="{lcx + 4:.1f}" y2="{lyhi:.1f}" stroke="#1c1c1c" stroke-width="1.2"/>')
        parts.append(f'<line x1="{lcx - 4:.1f}" y1="{lylo:.1f}" x2="{lcx + 4:.1f}" y2="{lylo:.1f}" stroke="#1c1c1c" stroke-width="1.2"/>')

        for li, line in enumerate(label.split("\n")):
            parts.append(
                f'<text x="{center:.1f}" y="{axis_y + 16 + li * 13}" font-size="10.5" text-anchor="middle">{line}</text>'
            )

    if show_legend:
        lx0 = axis_x + plot_w - 308
        ly0 = origin_y + 6
        parts.extend([
            f'<rect x="{lx0}" y="{ly0}" width="12" height="12" fill="#2c3a4b" stroke="#1c1c1c" stroke-width="0.6"/>',
            f'<text x="{lx0 + 17}" y="{ly0 + 10}" font-size="10.5">Qwen2.5-7B (primary)</text>',
            f'<rect x="{lx0 + 150}" y="{ly0}" width="12" height="12" fill="#9ab3c9" stroke="#2c3a4b" stroke-width="0.8"/>',
            f'<text x="{lx0 + 167}" y="{ly0 + 10}" font-size="10.5">Llama-3.1-8B (exploratory)</text>',
        ])
    return "\n".join(parts)


def main() -> None:
    qwen_rows = _load(QWEN_LOG)
    llama_rows = _load(LLAMA_LOG)
    width, height = 610, 745
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
        '<rect width="100%" height="100%" fill="#ffffff"/>',
        '<style>text { font-family: Georgia, "Times New Roman", serif; fill: #1c1c1c; }</style>',
        _panel(14, "A. Letter only", _stats(qwen_rows, "letter_only"), _stats(llama_rows, "letter_only"), True),
        _panel(384, "B. Reason, then letter", _stats(qwen_rows, "reason_then_letter"), _stats(llama_rows, "reason_then_letter"), False),
        "</svg>",
    ]
    OUT_SVG.write_text("\n".join(parts) + "\n", encoding="utf-8")
    subprocess.run(
        ["rsvg-convert", "-w", "1830", "-h", "2235", str(OUT_SVG), "-o", str(OUT_PNG)],
        check=True,
    )
    print(f"wrote {OUT_SVG}")
    print(f"wrote {OUT_PNG}")


if __name__ == "__main__":
    main()
