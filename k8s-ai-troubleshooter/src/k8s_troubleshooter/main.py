from __future__ import annotations

import argparse
from datetime import datetime
from pathlib import Path

from dotenv import load_dotenv

from .config_loader import PROJECT_ROOT, load_jsonc
from .crew import build_crew


def read_evidence(paths: list[str], max_chars: int) -> str:
    sections: list[str] = []
    remaining = max_chars

    for raw_path in paths:
        path = Path(raw_path).expanduser()
        if not path.is_absolute():
            path = (Path.cwd() / path).resolve()
        if not path.is_file():
            raise FileNotFoundError(f"Evidence file not found: {path}")

        try:
            content = path.read_text(encoding="utf-8")
        except UnicodeDecodeError as exc:
            raise ValueError(f"Evidence file must be UTF-8 text: {path}") from exc

        if remaining <= 0:
            sections.append(
                f"### Evidence file: {path.name}\n"
                "[Not included: configured total evidence character limit reached.]"
            )
            continue

        if len(content) > remaining:
            content = content[:remaining]
            content += (
                "\n\n[TRUNCATED: configured total evidence character limit reached. "
                "Provide a smaller, focused evidence file or raise max_evidence_chars.]"
            )
            remaining = 0
        else:
            remaining -= len(content)

        sections.append(f"### Evidence file: {path.name}\n{content}")

    return "\n\n".join(sections) if sections else "No evidence files supplied."


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Investigate a Kubernetes incident with a hierarchical CrewAI team."
    )
    parser.add_argument("--description", required=True, help="Describe the Kubernetes incident.")
    parser.add_argument(
        "--file", action="append", default=[],
        help="Evidence file to include. Can be supplied multiple times.",
    )
    parser.add_argument(
        "--max-evidence-chars", type=int, default=None,
        help="Override the configured total evidence character limit.",
    )
    return parser.parse_args()


def main() -> None:
    load_dotenv(PROJECT_ROOT / ".env")
    args = parse_args()
    settings = load_jsonc("settings.jsonc")
    evidence_limit = args.max_evidence_chars or int(
        settings.get("max_evidence_chars", 12000)
    )
    if evidence_limit < 1:
        raise ValueError("--max-evidence-chars must be greater than zero.")

    evidence_bundle = read_evidence(args.file, evidence_limit)
    crew = build_crew()
    result = crew.kickoff(
        inputs={
            "incident_description": args.description,
            "evidence_bundle": evidence_bundle,
        }
    )

    output_dir = PROJECT_ROOT / settings.get("output_directory", "reports")
    output_dir.mkdir(parents=True, exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    report_path = output_dir / f"k8s_incident_report_{timestamp}.md"
    report_path.write_text(str(result), encoding="utf-8")

    print("\nInvestigation completed.")
    print(f"Report saved to: {report_path}")


if __name__ == "__main__":
    main()
