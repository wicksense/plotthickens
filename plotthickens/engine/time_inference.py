from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import pandas as pd

TIME_NAME_HINTS = (
    "time",
    "timestamp",
    "datetime",
    "date",
    "unix",
    "epoch",
    "ts",
    "gpstime",
)


@dataclass
class TimeCandidate:
    column: str
    score: float
    parse_rate: float
    monotonic_rate: float
    uniqueness_rate: float
    reasons: list[str]


def _name_hint_score(name: str) -> float:
    low = name.lower()
    for hint in TIME_NAME_HINTS:
        if hint in low:
            return 0.35
    return 0.0


def _parse_series(s: pd.Series) -> tuple[pd.Series, float, str]:
    # Try numeric unix first
    n = pd.to_numeric(s, errors="coerce")
    n_valid = n.notna().mean()
    if n_valid > 0.6:
        med = n.dropna().median() if n.notna().any() else 0
        if med > 1e12:
            t = pd.to_datetime(n, unit="ms", errors="coerce", utc=True)
            return t, t.notna().mean(), "unix-ms"
        if med > 1e9:
            t = pd.to_datetime(n, unit="s", errors="coerce", utc=True)
            return t, t.notna().mean(), "unix-s"
        # Numeric but not epoch-like: don't treat as datetime
        empty = pd.to_datetime(pd.Series([None] * len(s)), errors="coerce", utc=True)
        return empty, 0.0, "not-time-numeric"

    # Fallback datetime parser for string-like columns
    if s.dtype == object:
        # Use strict ISO parser for generic pass to avoid per-element fallback warnings.
        t_iso = pd.to_datetime(s, errors="coerce", utc=True, format="ISO8601")
        iso_rate = t_iso.notna().mean()
        if iso_rate >= 0.6:
            return t_iso, iso_rate, "datetime-iso"

        return t_iso, iso_rate, "not-time-text"

    empty = pd.to_datetime(pd.Series([None] * len(s)), errors="coerce", utc=True)
    return empty, 0.0, "not-time"


def infer_time_column(df: pd.DataFrame) -> dict[str, Any]:
    candidates: list[TimeCandidate] = []

    for col in df.columns:
        s = df[col]
        parsed, parse_rate, mode = _parse_series(s)
        if parse_rate < 0.2:
            continue

        non_na = parsed.dropna()
        if len(non_na) < 3:
            continue

        monotonic = non_na.sort_index().diff().dt.total_seconds()
        monotonic_rate = (monotonic.fillna(0) >= 0).mean()
        uniqueness_rate = non_na.nunique() / max(1, len(non_na))

        score = 0.0
        reasons: list[str] = []

        nh = _name_hint_score(col)
        score += nh
        if nh > 0:
            reasons.append("name_hint")

        score += 0.35 * parse_rate
        if parse_rate > 0.9:
            reasons.append(f"high_parse_rate:{parse_rate:.2f}")

        score += 0.2 * monotonic_rate
        if monotonic_rate > 0.9:
            reasons.append(f"mostly_monotonic:{monotonic_rate:.2f}")

        score += 0.1 * min(1.0, uniqueness_rate)
        if uniqueness_rate > 0.8:
            reasons.append(f"high_uniqueness:{uniqueness_rate:.2f}")

        reasons.append(f"parse_mode:{mode}")
        candidates.append(
            TimeCandidate(
                column=col,
                score=round(float(score), 4),
                parse_rate=round(float(parse_rate), 4),
                monotonic_rate=round(float(monotonic_rate), 4),
                uniqueness_rate=round(float(uniqueness_rate), 4),
                reasons=reasons,
            )
        )

    candidates.sort(key=lambda c: c.score, reverse=True)
    selected = candidates[0].column if candidates else None

    return {
        "selected": selected,
        "confidence": round(float(candidates[0].score), 4) if candidates else 0.0,
        "candidates": [c.__dict__ for c in candidates[:8]],
    }
