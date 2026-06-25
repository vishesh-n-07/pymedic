from __future__ import annotations

import json
import subprocess
from pathlib import Path

from pymedic.adapters.base import Adapter, AdapterError
from pymedic.core_schema import Category, Finding, Severity
from pymedic.paths import relativize

# Rule code prefixes -> rough category/severity bucket.
# This is intentionally simple for v0.1: we are not re-deriving ruff's own
# judgement, just grouping its output so the report reads cleanly.
_BUG_RISK_PREFIXES = ("F", "B")
_HIGH_SEVERITY_CODES = {"F821", "F811", "F706", "F702"}  # undefined names, etc.


class RuffAdapter(Adapter):
    name = "ruff"

    def run(self, target: Path) -> list[Finding]:
        try:
            proc = subprocess.run(
                ["ruff", "check", str(target), "--output-format=json", "--quiet"],
                capture_output=True,
                encoding="utf-8",
                errors="replace",
                timeout=120,
            )
        except FileNotFoundError as exc:
            raise AdapterError(
                "ruff is not installed or not on PATH. It should have been "
                "installed automatically with pymedic — try `pip install ruff`."
            ) from exc
        except subprocess.TimeoutExpired as exc:
            raise AdapterError("ruff timed out after 120s.") from exc

        # ruff exits non-zero when it finds issues — that's expected, not a failure.
        if not proc.stdout.strip():
            return []

        try:
            raw_findings = json.loads(proc.stdout)
        except json.JSONDecodeError as exc:
            raise AdapterError(f"Could not parse ruff's output: {exc}") from exc

        findings: list[Finding] = []
        for item in raw_findings:
            code = item.get("code") or "?"
            file_path = relativize(item.get("filename", ""), target)
            line = item.get("location", {}).get("row", 0)
            message = item.get("message", "").strip()

            category = (
                Category.BUG_RISK
                if code.startswith(_BUG_RISK_PREFIXES)
                else Category.STYLE
            )
            severity = Severity.HIGH if code in _HIGH_SEVERITY_CODES else (
                Severity.MEDIUM if category == Category.BUG_RISK else Severity.LOW
            )

            findings.append(
                Finding(
                    tool=self.name,
                    file=file_path,
                    line=line,
                    code=code,
                    message=message,
                    category=category,
                    severity=severity,
                )
            )
        return findings
