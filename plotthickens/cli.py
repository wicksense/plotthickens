import argparse
from pathlib import Path

from plotthickens.engine import run_inference
from plotthickens.engine.config import apply_overrides, load_yaml, merge_dicts
from plotthickens.engine.plotting import generate_plots_for_result
from plotthickens.engine.reporting import write_summary


def main():
    ap = argparse.ArgumentParser(description="PlotThickens CLI")
    ap.add_argument("--input", required=True, help="Input file or directory")
    ap.add_argument("--output", required=True, help="Output directory")
    ap.add_argument("--config", default="", help="Optional config file")
    ap.add_argument("--profile", default="generic", help="Profile name from configs/profiles (default: generic)")
    ap.add_argument("--sample-rows", type=int, default=20000, help="Rows to sample per file for inference")
    ap.add_argument("--make-plots", action="store_true", help="Generate grouped/single plot images")
    ap.add_argument("--dry-run", action="store_true", help="Show plan only (no files written)")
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

    # load profile + optional config overrides
    repo_root = Path(__file__).resolve().parents[2]
    profile_path = repo_root / "configs" / "profiles" / f"{args.profile}.yaml"
    profile_cfg = load_yaml(profile_path)
    user_cfg = load_yaml(Path(args.config).expanduser().resolve()) if args.config else {}
    cfg = merge_dicts(profile_cfg, user_cfg)
    if cfg:
        report = apply_overrides(report, cfg)

    print(f"files_found={report['files_found']}")

    if args.dry_run:
        for r in report.get("results", []):
            t = r.get("time_inference", {}).get("selected")
            groups = r.get("group_inference", {}).get("groups", [])
            print(f"[dry-run] file={Path(r.get('file','')).name} time={t} groups={len(groups)}")
        return

    write_summary(report, out_path)

    if args.make_plots:
        for r in report.get("results", []):
            generate_plots_for_result(r, out_path)

    print(f"wrote={out_path / 'inference.json'}")
    print(f"wrote={out_path / 'summary.md'}")
    if args.make_plots:
        print("plots=enabled")


if __name__ == "__main__":
    main()
