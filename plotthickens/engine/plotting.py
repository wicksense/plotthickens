from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import matplotlib.dates as mdates
import pandas as pd


def _load_df(file_path: Path) -> pd.DataFrame:
    return pd.read_csv(file_path)


def _resolve_time_axis(df: pd.DataFrame, time_column: str | None) -> pd.Series:
    if not time_column or time_column not in df.columns:
        return pd.to_datetime(pd.RangeIndex(0, len(df)), unit="s", utc=True)

    raw = pd.to_numeric(df[time_column], errors="coerce")
    if raw.notna().mean() > 0.6:
        med = raw.dropna().median() if raw.notna().any() else 0
        if med > 1e12:
            return pd.to_datetime(raw, unit="ms", errors="coerce", utc=True)
        if med > 1e9:
            return pd.to_datetime(raw, unit="s", errors="coerce", utc=True)

    return pd.to_datetime(df[time_column], errors="coerce", utc=True)


def _plot_lines(x: pd.Series, ys: dict[str, pd.Series], title: str, out_path: Path):
    fig, ax = plt.subplots(figsize=(10, 4.2))
    for name, y in ys.items():
        mask = x.notna() & y.notna()
        if mask.sum() < 2:
            continue
        ax.plot(x[mask], y[mask], linewidth=1.5, label=name)

    ax.set_title(title, fontsize=14)
    ax.set_xlabel("time", fontsize=11)
    ax.set_ylabel("value", fontsize=11)
    ax.tick_params(axis="both", labelsize=10)
    ax.grid(True, alpha=0.25)
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%H:%M:%S"))
    ax.legend(loc="center left", bbox_to_anchor=(1, 0.5), fontsize=9)
    plt.tight_layout()
    fig.savefig(out_path, dpi=170, bbox_inches="tight")
    plt.close(fig)


def generate_plots_for_result(result: dict, output_root: Path):
    file_path = Path(result["file"])
    df = _load_df(file_path)

    time_col = result.get("time_inference", {}).get("selected")
    x = _resolve_time_axis(df, time_col)

    base = output_root / file_path.stem
    grouped_dir = base / "grouped_plots"
    single_dir = base / "single_plots"
    grouped_dir.mkdir(parents=True, exist_ok=True)
    single_dir.mkdir(parents=True, exist_ok=True)

    groups = result.get("group_inference", {}).get("groups", [])
    grouped_cols = set()

    for g in groups:
        cols = [c for c in g.get("columns", []) if c in df.columns]
        ys = {c: pd.to_numeric(df[c], errors="coerce") for c in cols}
        _plot_lines(x, ys, g.get("name", "group"), grouped_dir / f"{g.get('name','group')}.png")
        grouped_cols.update(cols)

    # single plots for numeric leftovers
    schema_cols = result.get("schema", {}).get("columns", [])
    numeric_cols = [c["name"] for c in schema_cols if c.get("type") == "numeric"]
    leftovers = [c for c in numeric_cols if c not in grouped_cols and c in df.columns]

    for c in leftovers:
        y = pd.to_numeric(df[c], errors="coerce")
        _plot_lines(x, {c: y}, c, single_dir / f"{c}.png")
