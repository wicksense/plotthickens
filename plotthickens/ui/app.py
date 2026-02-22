from __future__ import annotations

import json
import subprocess
import sys
import tempfile
from pathlib import Path

import streamlit as st


st.set_page_config(page_title="PlotThickens", layout="wide")
st.title("PlotThickens")
st.caption("Infer, group, and visualize time-series data with minimal setup.")

with st.sidebar:
    st.header("Run settings")
    input_path = st.text_input("Input file/folder", value="/home/r/Nextcloud/Work/Data")
    output_path = st.text_input("Output folder", value=str(Path.cwd() / "ui_out"))
    sample_rows = st.number_input("Sample rows", min_value=100, max_value=1_000_000, value=20000, step=100)
    make_plots = st.checkbox("Generate plots", value=True)
    dry_run = st.checkbox("Dry run", value=False)
    profile = st.text_input("Profile", value="generic")

    st.markdown("---")
    uploaded_cfg = st.file_uploader("Override config YAML (optional)", type=["yaml", "yml"])

run = st.button("Run PlotThickens", type="primary")

if run:
    cmd = [
        sys.executable,
        "-m",
        "plotthickens.cli",
        "--input",
        input_path,
        "--output",
        output_path,
        "--sample-rows",
        str(int(sample_rows)),
        "--profile",
        profile,
    ]

    if make_plots:
        cmd.append("--make-plots")
    if dry_run:
        cmd.append("--dry-run")

    tmp_cfg_path = None
    if uploaded_cfg is not None:
        cfg_text = uploaded_cfg.getvalue().decode("utf-8")
        tmp = tempfile.NamedTemporaryFile(mode="w", suffix=".yaml", delete=False)
        tmp.write(cfg_text)
        tmp.flush()
        tmp.close()
        tmp_cfg_path = tmp.name
        cmd.extend(["--config", tmp_cfg_path])

    st.code(" ".join(cmd), language="bash")

    proc = subprocess.run(cmd, capture_output=True, text=True)
    if proc.returncode == 0:
        st.success("Run completed")
    else:
        st.error(f"Run failed (exit {proc.returncode})")

    if proc.stdout:
        st.subheader("CLI output")
        st.code(proc.stdout)
    if proc.stderr:
        st.subheader("CLI warnings/errors")
        st.code(proc.stderr)

    out_dir = Path(output_path)
    inference_file = out_dir / "inference.json"
    summary_file = out_dir / "summary.md"

    col1, col2 = st.columns(2)
    with col1:
        if inference_file.exists():
            st.subheader("inference.json")
            obj = json.loads(inference_file.read_text(encoding="utf-8"))
            st.json(obj)
    with col2:
        if summary_file.exists():
            st.subheader("summary.md")
            st.markdown(summary_file.read_text(encoding="utf-8"))

    if out_dir.exists():
        st.subheader("Generated plot files")
        pngs = sorted(out_dir.glob("**/*.png"))
        st.write(f"Found {len(pngs)} PNG files")
        for p in pngs[:30]:
            st.write(f"- `{p.relative_to(out_dir)}`")
        if len(pngs) > 30:
            st.caption(f"Showing first 30 of {len(pngs)}")
