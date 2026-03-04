# PlotThickens Project Memory

## Snapshot (2026-03-03)

### What is done
- Repo created and made public: `wicksense/plotthickens`.
- Core CLI pipeline implemented:
  - time-column inference with confidence/candidates
  - schema/column typing
  - generic structural grouping inference (axis + family patterns)
  - report generation (`inference.json`, `summary.md`)
  - optional plot generation (`--make-plots`) via matplotlib
- Override/config support:
  - `time_column`
  - `exclude_columns`
  - `groups`
  - config warnings surfaced in report/summary
- Streamlit UI implemented with:
  - run controls (input/output/profile/sample rows)
  - optional config upload
  - summary panel + group details
  - plot previews and file list
  - plot filename filter textbox
  - collapsible inference JSON
  - custom centered run loader
- Smoke test added:
  - `tests/test_smoke.py` (dry-run + report artifact checks)
- README improved:
  - project motivation
  - install/run instructions
  - override guide
  - Streamlit launch details
  - UI screenshots

### In-flight / near-term pipeline
1. Export convenience (download buttons for summary/report, optional zip)
2. Release hygiene (README final pass, changelog, limitations, version tag)
3. Optional: lightweight CPU LLM assist for ambiguous grouping/time inference

### Recent progress highlights
- Day 7: filename filter textbox added for plot preview/list views.
- Day 8: smoke test added (`tests/test_smoke.py`).
- Day 9: UI summary/run-state readability improvements.
- Day 10: project memory checkpoint + UI download/export ergonomics in progress.

### Working agreements
- Keep daily progress in small coherent commits.
- Prefer deterministic inference first; domain-specific behavior through config/overrides.
- Keep user-facing defaults simple for non-CS users.
