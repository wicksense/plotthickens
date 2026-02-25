# PlotThickens

PlotThickens is a time-series explorer: infer, group, and visualize sensor-style data with minimal setup.

## Why we created this

Most time-series tools assume you already know your schema and your plotting intent.
In real projects, you often start with messy CSVs, unclear timestamp columns, mixed naming conventions, and no quick way to see meaningful grouped plots.

PlotThickens was created for the moment when you want to do quick visualizations of time-series data, but don’t want to spend the first hour cleaning and wiring plots.

The goal is to make the **first 5–10 minutes of exploration fast**:
- detect likely time columns,
- infer numeric fields,
- suggest structural groups (like axis triplets),
- generate readable plots and summaries,
- allow simple overrides when inference needs help.

## Current status (MVP)

Implemented:
- Time-column inference with confidence + candidates
- Column typing (time/numeric/categorical/etc.)
- Generic structural grouping inference (axis + family patterns)
- Matplotlib grouped and single plot generation
- `inference.json` + `summary.md` reports
- Override config support (`time_column`, `exclude_columns`, `groups`)
- Streamlit UI shell for non-CLI workflow

In progress / next:
- UI polish
- richer grouping heuristics
- packaging/release hardening

---

## Installation

### Option A: local dev (recommended for now)

```bash
git clone <REPO_URL>
cd plotthickens
python3 -m venv .venv
source .venv/bin/activate
pip install -U pip
pip install -e .
```

### Option B: run with direct deps

```bash
pip install pandas matplotlib pyyaml streamlit
```

---

## Streamlit UI

Run locally:

```bash
source .venv/bin/activate
python -m streamlit run plotthickens/ui/app.py
```

After launching, Streamlit usually opens automatically in your default browser.
If it doesn't, open the local URL shown in terminal (typically `http://localhost:8501`).

UI supports:
- input/output selection
- sample row control
- make-plots and dry-run toggles
- profile + override YAML upload
- in-page summary, plot previews, CLI output, and collapsible inference JSON

## UI screenshots

### Summary + grouped details

![PlotThickens UI summary](docs/screenshots/ui-summary.png)

---

## CLI usage

### Quick run

```bash
python -m plotthickens.cli \
  --input /path/to/data \
  --output ./out \
  --make-plots
```

### Dry run (no files written)

```bash
python -m plotthickens.cli \
  --input /path/to/data \
  --output ./out \
  --dry-run
```

### Run with overrides

```bash
python -m plotthickens.cli \
  --input /path/to/data \
  --output ./out \
  --profile generic \
  --config examples/override.example.yaml \
  --make-plots
```

### CLI outputs

- `out/inference.json`
- `out/summary.md`
- `out/<file_stem>/grouped_plots/*.png`
- `out/<file_stem>/single_plots/*.png`

### Quick smoke test

```bash
python -m unittest tests/test_smoke.py
```

---

## Override config guide (`--config`)

Start from the example:

```bash
cp examples/override.example.yaml my_override.yaml
```

Supported keys:

```yaml
time_column: UnixTime

exclude_columns:
  - GPSError
  - DebugFlag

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
- Each group should include at least 2 valid columns.
- If `groups` is provided, it overrides inferred groups.
- Invalid override entries are surfaced as warnings in summary/report.

---

## Project layout

```text
plotthickens/
  engine/
    time_inference.py
    schema_inference.py
    group_inference.py
    plotting.py
    config.py
    reporting.py
  ui/
    app.py
configs/profiles/
examples/
```
