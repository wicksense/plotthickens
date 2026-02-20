import argparse
from pathlib import Path

from plotthickens.engine import run_inference
from plotthickens.engine.plotting import generate_plots_for_result
from plotthickens.engine.reporting import write_summary


def main():
    ap = argparse.ArgumentParser(description="PlotThickens CLI")
    ap.add_argument("--input", required=True, help="Input file or directory")
    ap.add_argument("--output", required=True, help="Output directory")
    ap.add_argument("--config", default="", help="Optional config file")
    ap.add_argument("--sample-rows", type=int, default=20000, help="Rows to sample per file for inference")
    ap.add_argument("--make-plots", action="store_true", help="Generate grouped/single plot images")
    ap.add_argument("--dry-run", action="store_true", help="Show plan only")
    args = ap.parse_args()

    in_path = Path(args.input).expanduser().resolve()
    out_path = Path(args.output).expanduser().resolve()

    print("PlotThickens v0.1.0")
    print(f"input={in_path}")
    print(f"output={out_path}")
    print(f"config={args.config or '(none)'}")
    print(f"dry_run={args.dry_run}")

    if not in_path.exists():
        raise SystemExit(f"Input not found: {in_path}")

    out_path.mkdir(parents=True, exist_ok=True)

    report = run_inference(in_path, sample_rows=args.sample_rows)
    write_summary(report, out_path)

    if args.make_plots and not args.dry_run:
        for r in report.get("results", []):
            generate_plots_for_result(r, out_path)

    print(f"files_found={report['files_found']}")
    print(f"wrote={out_path / 'inference.json'}")
    print(f"wrote={out_path / 'summary.md'}")
    if args.make_plots:
        print("plots=enabled")


if __name__ == "__main__":
    main()
