from __future__ import annotations

import sys
from pathlib import Path

import click

from pymedic.adapters.bandit_adapter import BanditAdapter
from pymedic.adapters.base import AdapterError
from pymedic.adapters.ruff_adapter import RuffAdapter
from pymedic.report import terminal


@click.group()
@click.version_option(package_name="pymedic")
def main() -> None:
    """pymedic — a quick health checkup for your Python project.

    Runs trusted analysis tools (ruff, bandit) and gives you one clean,
    readable report instead of several separate ones.
    """


@main.command()
@click.argument(
    "path",
    default=".",
    type=click.Path(exists=True, file_okay=True, dir_okay=True),
)
def scan(path: str) -> None:
    """Run a checkup on PATH (defaults to the current directory)."""
    target = Path(path).resolve()

    adapters = [RuffAdapter(), BanditAdapter()]
    findings = []
    tool_errors: dict[str, str] = {}

    for adapter in adapters:
        try:
            findings.extend(adapter.run(target))
        except AdapterError as exc:
            tool_errors[adapter.name] = str(exc)

    terminal.render(findings, target_label=str(target), tool_errors=tool_errors)

    if findings:
        sys.exit(1)
    elif tool_errors:
        sys.exit(2)
    else:
        sys.exit(0)


if __name__ == "__main__":
    main()
