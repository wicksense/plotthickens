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

    for r in report.get("results", []):
        if time_column:
            r.setdefault("time_inference", {})["selected"] = time_column
            r["time_inference"]["confidence"] = 1.0
            r["time_inference"]["override"] = True

        # apply exclude filter to schema + group results
        if exclude:
            schema_cols = r.get("schema", {}).get("columns", [])
            r["schema"]["columns"] = [c for c in schema_cols if c.get("name") not in exclude]

            gi = r.get("group_inference", {})
            groups = gi.get("groups", [])
            for g in groups:
                g["columns"] = [c for c in g.get("columns", []) if c not in exclude]
            gi["groups"] = [g for g in groups if len(g.get("columns", [])) >= 2]
            gi["ungrouped_numeric"] = [c for c in gi.get("ungrouped_numeric", []) if c not in exclude]

        if group_overrides:
            new_groups = []
            for name, cols in group_overrides.items():
                if isinstance(cols, list) and len(cols) >= 2:
                    new_groups.append(
                        {
                            "name": name,
                            "columns": cols,
                            "kind": "user-override",
                            "confidence": 1.0,
                        }
                    )
            r.setdefault("group_inference", {})["groups"] = new_groups

    report["config_applied"] = True
    return report
