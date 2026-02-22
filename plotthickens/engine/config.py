from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml


def load_yaml(path: Path) -> dict[str, Any]:
    if not path.exists():
        return {}
    obj = yaml.safe_load(path.read_text(encoding="utf-8"))
    return obj or {}


def merge_dicts(base: dict[str, Any], override: dict[str, Any]) -> dict[str, Any]:
    out = dict(base)
    for k, v in override.items():
        if isinstance(v, dict) and isinstance(out.get(k), dict):
            out[k] = merge_dicts(out[k], v)
        else:
            out[k] = v
    return out


def apply_overrides(report: dict[str, Any], cfg: dict[str, Any]) -> dict[str, Any]:
    time_column = cfg.get("time_column")
    exclude = set(cfg.get("exclude_columns", []) or [])
    group_overrides: dict[str, list[str]] = cfg.get("groups", {}) or {}

    report_warnings: list[str] = []

    for r in report.get("results", []):
        schema_cols = r.get("schema", {}).get("columns", [])
        available = {c.get("name") for c in schema_cols}
        warnings: list[str] = []

        if time_column:
            if time_column in available:
                r.setdefault("time_inference", {})["selected"] = time_column
                r["time_inference"]["confidence"] = 1.0
                r["time_inference"]["override"] = True
            else:
                warnings.append(f"time_column '{time_column}' not found")

        # apply exclude filter to schema + group results
        if exclude:
            missing_excludes = sorted([c for c in exclude if c not in available])
            if missing_excludes:
                warnings.append(f"exclude_columns not found: {', '.join(missing_excludes)}")

            r["schema"]["columns"] = [c for c in schema_cols if c.get("name") not in exclude]

            gi = r.get("group_inference", {})
            groups = gi.get("groups", [])
            for g in groups:
                g["columns"] = [c for c in g.get("columns", []) if c not in exclude]
            gi["groups"] = [g for g in groups if len(g.get("columns", [])) >= 2]
            gi["ungrouped_numeric"] = [c for c in gi.get("ungrouped_numeric", []) if c not in exclude]

            # refresh available after exclude
            available = {c.get("name") for c in r.get("schema", {}).get("columns", [])}

        if group_overrides:
            new_groups = []
            for name, cols in group_overrides.items():
                if not isinstance(cols, list) or len(cols) < 2:
                    warnings.append(f"group '{name}' ignored (needs >=2 columns)")
                    continue

                missing = [c for c in cols if c not in available]
                if missing:
                    warnings.append(f"group '{name}' has unknown columns: {', '.join(missing)}")

                valid_cols = [c for c in cols if c in available]
                if len(valid_cols) >= 2:
                    new_groups.append(
                        {
                            "name": name,
                            "columns": valid_cols,
                            "kind": "user-override",
                            "confidence": 1.0,
                        }
                    )
                else:
                    warnings.append(f"group '{name}' skipped (fewer than 2 valid columns)")

            r.setdefault("group_inference", {})["groups"] = new_groups

        if warnings:
            r["override_warnings"] = warnings
            report_warnings.extend([f"{Path(r.get('file','')).name}: {w}" for w in warnings])

    report["config_applied"] = True
    if report_warnings:
        report["config_warnings"] = report_warnings
    return report
