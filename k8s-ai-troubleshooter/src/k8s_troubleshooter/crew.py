from __future__ import annotations

import os
from typing import Any

from crewai import Crew, LLM, Process, Task

from .agent_factory import create_manager, create_specialists
from .config_loader import load_jsonc


def build_crew() -> Crew:
    settings = load_jsonc("settings.jsonc")
    agent_config = load_jsonc("agents.jsonc")
    task_config = load_jsonc("tasks.jsonc")

    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        raise RuntimeError(
            "OPENAI_API_KEY is missing. Copy .env.example to .env and add your API key."
        )

    model = os.getenv(
        settings.get("model_env", "OPENAI_MODEL"),
        settings.get("default_model", ""),
    ).strip()
    if not model:
        raise RuntimeError("No model configured. Set OPENAI_MODEL in .env.")

    temperature_value = os.getenv(
        settings.get("temperature_env", "OPENAI_TEMPERATURE")
    )
    if temperature_value is None:
        temperature_value = settings.get("default_temperature")

    reasoning_effort = os.getenv(
        settings.get("reasoning_effort_env", "OPENAI_REASONING_EFFORT")
    )
    if reasoning_effort is None:
        reasoning_effort = settings.get("default_reasoning_effort")

    # Newer OpenAI chat models require max_completion_tokens instead of the
    # legacy max_tokens request parameter. This caps each generated response,
    # not total project spend, because delegation can make multiple calls.
    llm_options: dict[str, Any] = {
        "model": model,
        "api_key": api_key,
        "max_completion_tokens": int(settings.get("max_output_tokens", 1200)),
    }
    # Some OpenAI models accept only their default temperature. Omitting the
    # field is more broadly compatible; users can still opt in through the env.
    if temperature_value not in (None, ""):
        llm_options["temperature"] = float(temperature_value)
    if reasoning_effort not in (None, ""):
        llm_options["reasoning_effort"] = reasoning_effort

    llm = LLM(**llm_options)

    verbose = bool(settings.get("verbose", False))
    manager = create_manager(
        agent_config,
        llm,
        verbose,
        max_iter=int(settings.get("manager_max_iter", 3)),
    )
    specialists = create_specialists(
        agent_config,
        llm,
        verbose,
        max_iter=int(settings.get("specialist_max_iter", 2)),
    )

    investigation = Task(
        description=task_config["investigation"]["description"],
        expected_output=task_config["investigation"]["expected_output"],
    )

    return Crew(
        agents=list(specialists.values()),
        tasks=[investigation],
        process=Process.hierarchical,
        manager_agent=manager,
        planning=bool(settings.get("planning", False)),
        verbose=verbose,
        max_rpm=int(settings.get("max_rpm", 5)),
    )
