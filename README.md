# PlotThickens

PlotThickens is a time-series explorer: infer, group, and visualize sensor-style data with minimal setup.

## v1 goals
- Infer likely time column automatically
- Infer numeric/categorical columns
- Suggest structural groups (e.g., x/y/z families)
- Generate grouped + single plots
- Produce inference and summary reports
- Support user overrides via config

## Status
Active MVP development (inference + plotting + overrides implemented; UI shell pending).

## Current CLI output
- `inference.json` with:
  - files discovered
  - inferred time column + confidence/candidates
  - per-column inferred type and basic stats
  - generic structural group suggestions (axis/prefix family)
- `summary.md` with a readable inference summary
- optional `grouped_plots/` + `single_plots/` PNGs via `--make-plots`

## CLI quick usage

```bash
python -m plotthickens.cli --input /path/to/data --output ./out --make-plots
```

Dry-run (no files written):

```bash
python -m plotthickens.cli --input /path/to/data --output ./out --dry-run
```

Use profile + override config:

```bash
python -m plotthickens.cli \
  --input /path/to/data \
  --output ./out \
  --profile generic \
  --config examples/override.example.yaml \
  --make-plots
```

## Override file guide (`--config`)

Start from the example:

```bash
cp examples/override.example.yaml my_override.yaml
```

Supported keys in `my_override.yaml`:

```yaml
# 1) Force the time column (optional)
time_column: UnixTime

# 2) Remove noisy/unwanted columns (optional)
exclude_columns:
  - GPSError
  - DebugFlag

# 3) Force custom groups (optional)
groups:
  motion_axes:
    - AccX
    - AccY
    - AccZ
  orientation:
    - Yaw
    - Pitch
    - Roll
```

Notes:
- Group names are user-defined labels.
- Each group should contain at least 2 existing columns.
- If `groups` is provided, those override inferred groups.
- Any column listed in `exclude_columns` is removed from schema and grouping.

Validate quickly with dry-run:

```bash
python -m plotthickens.cli \
  --input /path/to/data \
  --output ./out \
  --config my_override.yaml \
  --dry-run
```

## Streamlit UI (minimal shell)

Run locally:

```bash
streamlit run plotthickens/ui/app.py
```

Current UI features:
- set input/output paths
- toggle `make-plots` / `dry-run`
- set sample rows + profile
- upload optional override YAML
- run CLI from UI and inspect `inference.json` / `summary.md`

## Planned interfaces
- CLI: `plotthickens --input <file|dir> --output <dir>`
- Web UI (Streamlit): one-click generate + guided refine
