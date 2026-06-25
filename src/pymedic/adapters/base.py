from __future__ import annotations

from abc import ABC, abstractmethod
from pathlib import Path

from pymedic.core_schema import Finding


class AdapterError(Exception):
    """Raised when the underlying tool can't be run at all (e.g. not installed)."""


class Adapter(ABC):
    """Common interface every tool wrapper implements."""

    #: short name shown in the report, e.g. "ruff"
    name: str

    @abstractmethod
    def run(self, target: Path) -> list[Finding]:
        """Run the underlying tool against `target` and return Findings.

        Implementations should raise AdapterError if the tool itself could
        not be executed (missing binary, etc.) so the CLI can report that
        clearly instead of crashing.
        """
        raise NotImplementedError
