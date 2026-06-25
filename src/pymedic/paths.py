from __future__ import annotations

from pathlib import Path


def relativize(raw_path: str, target: Path) -> str:
    """Turn an absolute path a tool reported into something readable.

    `target` is whatever the user passed to `pymedic scan` — it can be a
    directory OR a single file. relative_to() only makes sense against a
    directory, so when target is a file we relativize against its parent
    instead (and fall back to just the filename if that still fails).
    """
    base = target if target.is_dir() else target.parent
    try:
        resolved = Path(raw_path).resolve()
        return str(resolved.relative_to(base.resolve()))
    except ValueError:
        return Path(raw_path).name
