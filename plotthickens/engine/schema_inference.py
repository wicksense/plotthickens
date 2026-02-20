from __future__ import annotations

from typing import Any

import pandas as pd


def infer_column_types(df: pd.DataFrame, time_column: str | None = None) -> dict[str, Any]:
    out: dict[str, Any] = {"columns": []}

    for col in df.columns:
        s = df[col]
        missing_rate = float(s.isna().mean())

        if col == time_column:
            inferred = "time"
        else:
            as_num = pd.to_numeric(s, errors="coerce")
            num_rate = float(as_num.notna().mean())

            uniq = s.dropna().nunique()
            n = max(1, len(s.dropna()))
            uniq_rate = float(uniq / n)

            if as_num.notna().sum() >= 3 and num_rate >= 0.2:
                inferred = "numeric"
            elif uniq <= 2 and n > 0:
                inferred = "boolean-like"
            elif uniq_rate < 0.2:
                inferred = "categorical"
            else:
                inferred = "text"

        out["columns"].append(
            {
                "name": col,
                "type": inferred,
                "missing_rate": round(missing_rate, 4),
                "non_null_count": int(s.notna().sum()),
                "unique_count": int(s.dropna().nunique()),
            }
        )

    return out
