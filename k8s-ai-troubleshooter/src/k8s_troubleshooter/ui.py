from __future__ import annotations

import os
import sys
from pathlib import Path

import streamlit as st
from dotenv import load_dotenv

from k8s_troubleshooter.config_loader import PROJECT_ROOT, load_jsonc
from k8s_troubleshooter.main import (
    build_evidence_bundle,
    run_investigation,
    save_report,
)


def _read_uploads(uploaded_files: list) -> list[tuple[str, str]]:
    files: list[tuple[str, str]] = []
    for uploaded_file in uploaded_files:
        try:
            content = uploaded_file.getvalue().decode("utf-8")
        except UnicodeDecodeError as exc:
            raise ValueError(f"{uploaded_file.name} must be a UTF-8 text file.") from exc
        files.append((uploaded_file.name, content))
    return files


def _report_files() -> list[Path]:
    settings = load_jsonc("settings.jsonc")
    report_dir = PROJECT_ROOT / settings.get("output_directory", "reports")
    if not report_dir.exists():
        return []
    return sorted(report_dir.glob("k8s_incident_report_*.md"), reverse=True)


def render_app() -> None:
    load_dotenv(PROJECT_ROOT / ".env")
    settings = load_jsonc("settings.jsonc")
    configured_limit = int(settings.get("max_evidence_chars", 12000))

    st.set_page_config(
        page_title="Kubernetes AI Troubleshooter",
        page_icon="☸️",
        layout="wide",
    )
    st.title("☸️ Kubernetes AI Troubleshooter")
    st.caption("Analyze supplied Kubernetes evidence with the existing CrewAI specialist team.")

    with st.sidebar:
        st.header("Run settings")
        evidence_limit = st.number_input(
            "Evidence character limit",
            min_value=1,
            value=configured_limit,
            step=1000,
            help="The total amount of uploaded text sent to the model.",
        )
        model = os.getenv(settings.get("model_env", "OPENAI_MODEL"), "Not configured")
        st.text_input("Model", value=model, disabled=True)
        api_key_ready = bool(os.getenv("OPENAI_API_KEY"))
        st.status(
            "API key configured" if api_key_ready else "API key missing from .env",
            state="complete" if api_key_ready else "error",
        )
        st.divider()
        st.caption(
            "Read-only analysis: this application does not connect to a cluster or apply changes."
        )

    entry_tab, history_tab = st.tabs(["New investigation", "Report history"])
    with entry_tab:
        description = st.text_area(
            "Incident description",
            placeholder="Example: The checkout-api pod is stuck in CrashLoopBackOff...",
            height=130,
        )
        uploads = st.file_uploader(
            "Evidence files",
            accept_multiple_files=True,
            type=["txt", "log", "md", "yaml", "yml", "json"],
            help="Upload UTF-8 logs, manifests, describe output, or notes.",
        )

        if uploads:
            total_chars = sum(len(item.getvalue()) for item in uploads)
            st.caption(f"{len(uploads)} file(s) selected · approximately {total_chars:,} bytes")

        if st.button("Run investigation", type="primary", use_container_width=True):
            if not description.strip():
                st.error("Enter an incident description before running the investigation.")
            elif not api_key_ready:
                st.error("Configure OPENAI_API_KEY in .env, then restart the UI.")
            else:
                try:
                    files = _read_uploads(uploads)
                    evidence = build_evidence_bundle(files, int(evidence_limit))
                    with st.spinner("The specialist team is investigating the incident..."):
                        report = run_investigation(description.strip(), evidence)
                        report_path = save_report(report)
                    st.session_state["latest_report"] = report
                    st.session_state["latest_report_name"] = report_path.name
                    st.success(f"Investigation complete. Saved as {report_path.name}")
                except Exception as exc:
                    st.error(f"Investigation failed: {exc}")

        report = st.session_state.get("latest_report")
        if report:
            st.divider()
            st.subheader("Investigation report")
            st.markdown(report)
            st.download_button(
                "Download Markdown report",
                data=report,
                file_name=st.session_state["latest_report_name"],
                mime="text/markdown",
            )

    with history_tab:
        reports = _report_files()
        if not reports:
            st.info("No saved reports yet.")
        else:
            selected = st.selectbox(
                "Saved report",
                reports,
                format_func=lambda path: path.stem.replace("k8s_incident_report_", ""),
            )
            content = selected.read_text(encoding="utf-8")
            st.markdown(content)
            st.download_button(
                "Download selected report",
                data=content,
                file_name=selected.name,
                mime="text/markdown",
            )


def main() -> None:
    from streamlit.web import cli as streamlit_cli

    sys.argv = ["streamlit", "run", str(Path(__file__).resolve())]
    raise SystemExit(streamlit_cli.main())


if __name__ == "__main__":
    render_app()
