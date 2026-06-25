"""Adapters wrap an external tool and translate its output into Findings.

Each adapter is responsible for ONLY: running the tool as a subprocess and
parsing its output. No analysis logic lives here — that's the underlying
tool's job. pymedic orchestrates, it doesn't reinvent.
"""
