"""Normalized finding format.

Every adapter (ruff, bandit, ...) translates whatever format its underlying
tool speaks into this one shape, so the rest of pymedic never has to know
which tool produced a result.
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum


class Category(str, Enum):
    STYLE = "style"
    BUG_RISK = "bug_risk"
    SECURITY = "security"


class Severity(str, Enum):
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"


@dataclass(frozen=True)
class Finding:
    tool: str          # which underlying tool found this, e.g. "ruff", "bandit"
    file: str          # path to the file, relative to the scan root
    line: int
    code: str          # the tool's own rule code, e.g. "F401", "B105"
    message: str       # short human-readable description
    category: Category
    severity: Severity

    def location(self) -> str:
        return f"{self.file}:{self.line}"
