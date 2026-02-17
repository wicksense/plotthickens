import argparse
from pathlib import Path


def main():
    ap = argparse.ArgumentParser(description="PlotThickens CLI")
    ap.add_argument("--input", required=True, help="Input file or directory")
    ap.add_argument("--output", required=True, help="Output directory")
    ap.add_argument("--config", default="", help="Optional config file")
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
    print("Scaffold CLI works. Engine integration next.")
