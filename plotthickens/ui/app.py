from __future__ import annotations

import io
import json
import shutil
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

import streamlit as st


st.set_page_config(page_title="PlotThickens", layout="wide")

# Hide Streamlit's default top-right running status widget and use custom centered loader.
st.markdown(
    """
    <style>
    [data-testid="stStatusWidget"] { display: none !important; }
    @keyframes pt-bounce {
      0%, 80%, 100% { transform: scale(0.7); opacity: 0.45; }
      40% { transform: scale(1.0); opacity: 1; }
    }
    .pt-loader-wrap { text-align:center; padding: 30px 0; }
    .pt-loader-title { font-size: 28px; font-weight: 700; margin-top: 10px; }
    .pt-loader-sub { font-size: 14px; opacity: 0.8; margin-top: 4px; }
    .pt-dots { display:inline-flex; gap: 10px; margin-top: 10px; }
    .pt-dot {
      width: 16px; height: 16px; border-radius: 999px;
      background: var(--text-color); animation: pt-bounce 1.3s infinite ease-in-out;
    }
    .pt-dot:nth-child(2) { animation-delay: 0.15s; }
    .pt-dot:nth-child(3) { animation-delay: 0.3s; }
    </style>
    """,
    unsafe_allow_html=True,
)

st.title("PlotThickens")
st.caption("Infer, group, and visualize time-series data with minimal setup.")


def render_run_state():
    if st.session_state.last_ok is True:
        st.success("Run completed")
    elif st.session_state.last_ok is False:
        st.error("Run failed")
    elif st.session_state.last_cmd:
        st.info("Ready — previous run details are loaded below.")

    if st.session_state.last_cmd:
        with st.expander("Last command", expanded=False):
            st.code(st.session_state.last_cmd, language="bash")


def _build_plots_zip_bytes(out_dir: Path) -> bytes:
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, mode="w", compression=zipfile.ZIP_DEFLATED) as zf:
        for p in sorted(out_dir.glob("**/*.png")):
            zf.writestr(str(p.relative_to(out_dir)), p.read_bytes())
    return buf.getvalue()


def render_outputs(out_dir: Path):
    inference_file = out_dir / "inference.json"
    summary_file = out_dir / "summary.md"

    if inference_file.exists():
        obj = json.loads(inference_file.read_text(encoding="utf-8"))
        results = obj.get("results", [])
        first = results[0] if results else {}
        t = first.get("time_inference", {})
        groups = first.get("group_inference", {}).get("groups", [])

        st.subheader("PlotThickens Summary")

        m1, m2, m3 = st.columns(3)
        m1.metric("Files found", obj.get("files_found", 0))
        m2.metric("Rows sampled", first.get("rows_sampled") or 0)
        m3.metric("Groups inferred", len(groups))

        c1, c2 = st.columns(2)
        with c1:
            st.markdown(f"- Input: `{obj.get('input','')}`")
            if first.get("file"):
                st.markdown(f"- File: `{Path(first.get('file')).name}`")
            st.markdown(f"- Time column: `{t.get('selected')}` (confidence {t.get('confidence')})")
        with c2:
            st.markdown("- Group details")
            for g in groups:
                cols = ", ".join(g.get("columns", []))
                st.markdown(f"  - `{g.get('name')}`: {cols}")

    elif summary_file.exists():
        # fallback if inference.json missing
        st.subheader("PlotThickens Summary")
        st.markdown(summary_file.read_text(encoding="utf-8"))
    else:
        st.info("No summary found yet.")

    # Quick downloads
    dl1, dl2, dl3 = st.columns(3)
    with dl1:
        if summary_file.exists():
            st.download_button(
                "Download summary.md",
                data=summary_file.read_text(encoding="utf-8"),
                file_name="summary.md",
                mime="text/markdown",
            )
    with dl2:
        if inference_file.exists():
            st.download_button(
                "Download inference.json",
                data=inference_file.read_text(encoding="utf-8"),
                file_name="inference.json",
                mime="application/json",
            )

    st.subheader("Generated plot files")
    pngs = sorted(out_dir.glob("**/*.png"))
    st.write(f"Found {len(pngs)} PNG files")

    name_filter = st.text_input(
        "Filter plots by filename",
        value="",
        key="plot_name_filter",
        placeholder="e.g. acc, gyro, temp",
    )
    if name_filter.strip():
        q = name_filter.strip().lower()
        filtered = [p for p in pngs if q in p.name.lower() or q in str(p.relative_to(out_dir)).lower()]
    else:
        filtered = pngs

    st.caption(f"Showing {len(filtered)} of {len(pngs)} plots")

    show_previews = st.checkbox("Display plot previews", value=True, key="show_previews")
    max_preview = st.slider("Max previews", min_value=1, max_value=30, value=8, key="max_previews")

    # Show previews first
    if show_previews and filtered:
        st.markdown("### Plot previews")
        preview_files = filtered[:max_preview]
        cols = st.columns(2)
        for i, p in enumerate(preview_files):
            rel = p.relative_to(out_dir)
            with cols[i % 2]:
                st.image(p.read_bytes(), caption=str(rel), width="stretch")

    # Then file list
    st.markdown("### Plot file list")
    for p in filtered[:50]:
        rel = p.relative_to(out_dir)
        with st.expander(f"{rel}", expanded=False):
            st.code(str(p))

    if len(filtered) > 50:
        st.caption(f"Showing first 50 filtered files of {len(filtered)}")

    if pngs:
        zip_bytes = _build_plots_zip_bytes(out_dir)
        st.download_button(
            "Download plots.zip",
            data=zip_bytes,
            file_name="plots.zip",
            mime="application/zip",
        )


if "last_output_path" not in st.session_state:
    st.session_state.last_output_path = None
if "last_stdout" not in st.session_state:
    st.session_state.last_stdout = ""
if "last_stderr" not in st.session_state:
    st.session_state.last_stderr = ""
if "last_ok" not in st.session_state:
    st.session_state.last_ok = None
if "last_cmd" not in st.session_state:
    st.session_state.last_cmd = ""

# Persist commonly edited run controls across reruns
st.session_state.setdefault("input_path", "/home/r/Nextcloud/Work/Data")
st.session_state.setdefault("output_path", str(Path.cwd() / "ui_out"))
st.session_state.setdefault("sample_rows", 20000)
st.session_state.setdefault("make_plots", True)
st.session_state.setdefault("dry_run", False)
st.session_state.setdefault("clear_output", True)
st.session_state.setdefault("profile", "generic")

with st.sidebar:
    st.header("Run settings")
    input_path = st.text_input("Input file/folder", key="input_path")
    output_path = st.text_input("Output folder", key="output_path")
    sample_rows = st.number_input("Sample rows", min_value=100, max_value=1_000_000, step=100, key="sample_rows")
    make_plots = st.checkbox("Generate plots", key="make_plots")
    dry_run = st.checkbox("Dry run", key="dry_run")
    clear_output = st.checkbox("Clear output folder before run", key="clear_output")
    profile = st.text_input("Profile", key="profile")

    st.markdown("---")
    uploaded_cfg = st.file_uploader("Override config YAML (optional)", type=["yaml", "yml"])

run = st.button("Run PlotThickens", type="primary")

if run:
    in_path = Path(input_path).expanduser()
    if not in_path.exists():
        st.session_state.last_ok = False
        st.session_state.last_stderr = f"Input path does not exist: {in_path}"
        st.session_state.last_stdout = ""
        st.session_state.last_cmd = ""
        st.session_state.last_output_path = output_path
        st.stop()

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

    if uploaded_cfg is not None:
        cfg_text = uploaded_cfg.getvalue().decode("utf-8")
        tmp = tempfile.NamedTemporaryFile(mode="w", suffix=".yaml", delete=False)
        tmp.write(cfg_text)
        tmp.flush()
        tmp.close()
        cmd.extend(["--config", tmp.name])

    st.session_state.last_cmd = " ".join(cmd)

    out_dir = Path(output_path)
    if clear_output and out_dir.exists() and not dry_run:
        shutil.rmtree(out_dir, ignore_errors=True)

    loading_box = st.empty()
    loading_box.markdown(
        """
        <div class='pt-loader-wrap'>
          <div style='font-size: 56px;'>⏳</div>
          <div class='pt-loader-title'>PlotThickens is running...</div>
          <div class='pt-loader-sub'>Inferring schema, grouping signals, and generating plots</div>
          <div class='pt-dots'>
            <div class='pt-dot'></div>
            <div class='pt-dot'></div>
            <div class='pt-dot'></div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    proc = subprocess.run(cmd, capture_output=True, text=True)

    loading_box.empty()

    st.session_state.last_ok = proc.returncode == 0
    st.session_state.last_stdout = proc.stdout or ""
    st.session_state.last_stderr = proc.stderr or ""
    st.session_state.last_output_path = output_path

# Always render latest run state (survives widget reruns)
render_run_state()

inference_obj = None
if st.session_state.last_output_path:
    out_dir = Path(st.session_state.last_output_path)
    if out_dir.exists():
        render_outputs(out_dir)
        inf = out_dir / "inference.json"
        if inf.exists():
            inference_obj = json.loads(inf.read_text(encoding="utf-8"))

if st.session_state.last_stdout:
    st.subheader("CLI output")
    st.code(st.session_state.last_stdout)
if st.session_state.last_stderr:
    st.subheader("CLI warnings/errors")
    st.code(st.session_state.last_stderr)

with st.expander("inference.json", expanded=False):
    if inference_obj is not None:
        st.json(inference_obj)
    else:
        st.info("No inference.json found yet.")
