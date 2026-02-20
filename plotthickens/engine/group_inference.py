from __future__ import annotations

import re
from collections import defaultdict


AXIS_SUFFIX_RE = re.compile(r"^(?P<base>.+?)[_\-\s]?(?P<axis>[xyz])$", re.IGNORECASE)


def _norm(name: str) -> str:
    return re.sub(r"[^a-z0-9]+", "_", name.lower()).strip("_")


def infer_groups(numeric_columns: list[str], min_group_size: int = 2) -> dict:
    """Generic structural grouping (schema-agnostic).

    Strategies:
    1) Axis grouping: <base>_x, <base>_y, <base>_z
    2) Prefix family grouping: prefix_* where at least min_group_size columns share first token
    """
    cols = list(numeric_columns)
    consumed: set[str] = set()
    groups: list[dict] = []

    # 1) axis groups
    axis_map: dict[str, dict[str, str]] = defaultdict(dict)
    for c in cols:
        n = _norm(c)
        m = AXIS_SUFFIX_RE.match(n)
        if not m:
            continue
        base = m.group("base")
        axis = m.group("axis").lower()
        axis_map[base][axis] = c

    for base, axes in axis_map.items():
        ordered = [axes[a] for a in ("x", "y", "z") if a in axes]
        if len(ordered) >= min_group_size:
            groups.append(
                {
                    "name": f"{base}_axes",
                    "columns": ordered,
                    "kind": "axis",
                    "confidence": 0.95 if len(ordered) == 3 else 0.8,
                }
            )
            consumed.update(ordered)

    # 2) prefix family groups (generic token before first underscore)
    fam: dict[str, list[str]] = defaultdict(list)
    for c in cols:
        if c in consumed:
            continue
        n = _norm(c)
        token = n.split("_")[0]
        if token:
            fam[token].append(c)

    for token, members in fam.items():
        if len(members) >= min_group_size:
            groups.append(
                {
                    "name": f"{token}_family",
                    "columns": sorted(members),
                    "kind": "prefix-family",
                    "confidence": 0.65,
                }
            )
            consumed.update(members)

    leftovers = [c for c in cols if c not in consumed]
    groups.sort(key=lambda g: (g["kind"], g["name"]))

    return {
        "groups": groups,
        "ungrouped_numeric": leftovers,
    }
