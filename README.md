# PlotThickens

PlotThickens is a local-first, generic time-series plotting tool for messy real-world datasets.

## v1 goals
- Infer likely time column automatically
- Infer numeric/categorical columns
- Suggest structural groups (e.g., x/y/z families)
- Generate grouped + single plots
- Produce inference and summary reports
- Support user overrides via config

## Status
Day 2 inference wiring in progress.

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

## Planned interfaces
- CLI: `plotthickens --input <file|dir> --output <dir>`
- Web UI (Streamlit): one-click generate + guided refine
