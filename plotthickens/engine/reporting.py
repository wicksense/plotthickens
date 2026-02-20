from __future__ import annotations

import json
from pathlib import Path


def write_summary(report: dict, output_root: Path):
    lines = [
        "# PlotThickens Summary",
        "",
        f"- Input: `{report.get('input')}`",
        f"- Files found: {report.get('files_found', 0)}",
        "",
    ]

    for r in report.get("results", []):
        t = r.get("time_inference", {})
        groups = r.get("group_inference", {}).get("groups", [])
        lines += [
            f"## {Path(r.get('file','')).name}",
            f"- Rows sampled: {r.get('rows_sampled')}",
            f"- Time column: `{t.get('selected')}` (confidence {t.get('confidence')})",
            f"- Groups inferred: {len(groups)}",
        ]
        for g in groups:
            cols = ", ".join(g.get("columns", []))
            lines.append(f"  - `{g.get('name')}`: {cols}")
        lines.append("")

    (output_root / "summary.md").write_text("\n".join(lines), encoding="utf-8")
    (output_root / "inference.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
