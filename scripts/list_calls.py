"""Write the dry call listing. Does not start the model or open a network connection."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from experiment.schedule import DESIGN_COUNTS, count_trials, plan_trials, write_listing


def main() -> None:
    out_dir = ROOT / "logs" / "call_plan"
    mismatched = False
    for set_name in ("pilot", "main"):
        trials = plan_trials(set_name)
        write_listing(out_dir / f"{set_name}.csv", trials)
        counts = count_trials(trials)
        print(set_name)
        for key in sorted(counts):
            expected = DESIGN_COUNTS[key]
            mark = "ok" if counts[key] == expected else "MISMATCH"
            if mark != "ok":
                mismatched = True
            print(f"  {mark} {key[1]} {key[2]} {counts[key]} (design {expected})")
        print(f"  wrote {out_dir / f'{set_name}.csv'} ({len(trials)} rows)")
    if mismatched:
        raise SystemExit("call plan does not match DESIGN.md")


if __name__ == "__main__":
    main()
