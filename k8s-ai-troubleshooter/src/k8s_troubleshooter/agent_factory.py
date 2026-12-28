from __future__ import annotations

from typing import Any

from crewai import Agent


def create_manager(
    config: dict[str, Any],
    llm: Any,
    verbose: bool,
    max_iter: int = 3,
) -> Agent:
    manager_config = config["manager"]
    return Agent(
        role=manager_config["role"],
        goal=manager_config["goal"],
        backstory=manager_config["backstory"],
        llm=llm,
        allow_delegation=True,
        max_iter=max_iter,
        verbose=verbose,
    )


def create_specialists(
    config: dict[str, Any],
    llm: Any,
    verbose: bool,
    max_iter: int = 2,
) -> dict[str, Agent]:
    agents: dict[str, Agent] = {}
    for item in config["specialists"]:
        agents[item["key"]] = Agent(
            role=item["role"],
            goal=item["goal"],
            backstory=item["backstory"],
            llm=llm,
            allow_delegation=False,
            max_iter=max_iter,
            verbose=verbose,
        )
    return agents
