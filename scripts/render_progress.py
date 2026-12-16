#!/usr/bin/env python
"""Regenerate docs/PROGRESS.md from apps/core/progress_data.py.

Usage:  venv/bin/python scripts/render_progress.py
"""

from __future__ import annotations

import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from apps.core import progress_data as pd  # noqa: E402

STATUS_ICON = {
    "done": "[x]",
    "in_progress": "[~]",
    "pending": "[ ]",
    "deferred": "[-]",
}


def render() -> str:
    s = pd.summary()
    lines: list[str] = []
    lines.append("# QuantLab — Build Progress")
    lines.append("")
    lines.append(f"_Generated from `apps/core/progress_data.py` on {date.today().isoformat()}._")
    lines.append("")
    lines.append(f"- Target release: **{pd.RELEASE}**")
    lines.append(f"- Current day: **{s['current_day']} / {s['total_days']}**")
    lines.append(f"- Days complete: **{s['days_done']} / {s['total_days']}**")
    lines.append(f"- Gates passed: **{s['gates_passed']} / {s['gates_total']}**")
    lines.append(f"- MVP acceptance: **{s['acceptance_done']} / {s['acceptance_total']}**")
    lines.append("")

    lines.append("## Phases")
    lines.append("")
    lines.append("| Phase | Days | Gate |")
    lines.append("|---|---|---|")
    for p in pd.PHASES:
        lines.append(f"| {p['name']} | {p['days']} | {p['gate']} |")
    lines.append("")

    lines.append("## Days")
    lines.append("")
    lines.append("| Day | Phase | Task | Status |")
    lines.append("|---|---|---|---|")
    for d in pd.DAYS:
        icon = STATUS_ICON.get(d["status"], "[ ]")
        lines.append(f"| {d['day']} | {d['phase']} | {d['title']} | {icon} {d['status']} |")
    lines.append("")

    lines.append("## Gates")
    lines.append("")
    lines.append("| Gate | Day | Theme | Demonstrable result | Status |")
    lines.append("|---|---|---|---|---|")
    for g in pd.GATES:
        icon = STATUS_ICON.get(g["status"], "[ ]")
        lines.append(
            f"| {g['gate']} | {g['day']} | {g['theme']} | {g['result']} | {icon} {g['status']} |"
        )
    lines.append("")

    lines.append("## MVP acceptance criteria")
    lines.append("")
    for i, a in enumerate(pd.ACCEPTANCE, start=1):
        icon = STATUS_ICON.get(a["status"], "[ ]")
        lines.append(f"{i}. {icon} {a['item']}")
    lines.append("")
    return "\n".join(lines)


def main() -> int:
    out = ROOT / "docs" / "PROGRESS.md"
    out.write_text(render(), encoding="utf-8")
    print(f"Wrote {out.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
