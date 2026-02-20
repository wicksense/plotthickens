from __future__ import annotations

from pathlib import Path
from typing import Any

import pandas as pd

from .group_inference import infer_groups
from .schema_inference import infer_column_types
from .time_inference import infer_time_column


def _collect_inputs(input_path: Path) -> list[Path]:
    if input_path.is_file() and input_path.suffix.lower() == ".csv":
        return [input_path]
    if input_path.is_dir():
        return sorted(input_path.glob("*.csv"))
    return []


def run_inference(input_path: Path, sample_rows: int | None = 20000) -> dict[str, Any]:
    files = _collect_inputs(input_path)
    results: list[dict[str, Any]] = []

    for f in files:
        df = pd.read_csv(f, nrows=sample_rows)
        time_info = infer_time_column(df)
        schema = infer_column_types(df, time_column=time_info.get("selected"))
        numeric_cols = [c["name"] for c in schema["columns"] if c["type"] == "numeric"]
        grouping = infer_groups(numeric_cols)

        results.append(
            {
                "file": str(f),
                "rows_sampled": int(len(df)),
                "time_inference": time_info,
                "schema": schema,
                "group_inference": grouping,
            }
        )

    return {
        "input": str(input_path),
        "files_found": len(files),
        "results": results,
    }
