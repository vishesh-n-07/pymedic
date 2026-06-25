from __future__ import annotations

import json
import subprocess
from pathlib import Path

from pymedic.adapters.base import Adapter, AdapterError
from pymedic.core_schema import Category, Finding, Severity
from pymedic.paths import relativize

_SEVERITY_MAP = {
    "LOW": Severity.LOW,
    "MEDIUM": Severity.MEDIUM,
    "HIGH": Severity.HIGH,
}

# Directories that are never the user's own code — scanning into these
# produces slow runs and a report full of third-party/noise findings.
_DEFAULT_EXCLUDES = ",".join(
    [
        ".venv",
        "venv",
        "env",
        "node_modules",
        ".git",
        "__pycache__",
        "build",
        "dist",
        "*.egg-info",
    ]
)


class BanditAdapter(Adapter):
    name = "bandit"

    def run(self, target: Path) -> list[Finding]:
        try:
            proc = subprocess.run(
                ["bandit", "-r", str(target), "-f", "json", "-q", "-x", _DEFAULT_EXCLUDES],
                capture_output=True,
                encoding="utf-8",
                errors="replace",
                timeout=120,
            )
        except FileNotFoundError as exc:
            raise AdapterError(
                "bandit is not installed or not on PATH. It should have been "
                "installed automatically with pymedic — try `pip install bandit`."
            ) from exc
        except subprocess.TimeoutExpired as exc:
            raise AdapterError("bandit timed out after 120s.") from exc

        if not proc.stdout.strip():
            return []

        try:
            payload = json.loads(proc.stdout)
        except json.JSONDecodeError as exc:
            raise AdapterError(f"Could not parse bandit's output: {exc}") from exc

        findings: list[Finding] = []
        for item in payload.get("results", []):
            file_path = relativize(item.get("filename", ""), target)
            severity = _SEVERITY_MAP.get(item.get("issue_severity", "LOW"), Severity.LOW)

            findings.append(
                Finding(
                    tool=self.name,
                    file=file_path,
                    line=item.get("line_number", 0),
                    code=item.get("test_id", "?"),
                    message=item.get("issue_text", "").strip(),
                    category=Category.SECURITY,
                    severity=severity,
                )
            )
        return findings
