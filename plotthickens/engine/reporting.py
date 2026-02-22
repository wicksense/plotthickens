from __future__ import annotations

import json
from pathlib import Path


def write_summary(report: dict, output_root: Path):
    lines = [
        "# PlotThickens Summary",
        "",
        f"- Input: `{report.get('input')}`",
        f"- Files found: {report.get('files_found', 0)}",
    ]

    if report.get("config_applied"):
        lines.append("- Config applied: yes")
    if report.get("config_warnings"):
        lines.append(f"- Config warnings: {len(report.get('config_warnings', []))}")

    lines.append("")

    for r in report.get("results", []):
        t = r.get("time_inference", {})
        groups = r.get("group_inference", {}).get("groups", [])
        lines += [
            f"- File: `{Path(r.get('file','')).name}`",
            f"- Rows sampled: {r.get('rows_sampled')}",
            f"- Time column: `{t.get('selected')}` (confidence {t.get('confidence')})",
            f"- Groups inferred: {len(groups)}",
        ]

        ow = r.get("override_warnings", [])
        if ow:
            lines.append(f"- Override warnings: {len(ow)}")
            for w in ow:
                lines.append(f"  - ⚠️ {w}")
        for g in groups:
            cols = ", ".join(g.get("columns", []))
            lines.append(f"  - `{g.get('name')}`: {cols}")
        lines.append("")

    (output_root / "summary.md").write_text("\n".join(lines), encoding="utf-8")
    (output_root / "inference.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
