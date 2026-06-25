# pymedic

A quick health checkup for your Python project.

`pymedic` runs trusted, battle-tested tools and gives you **one clean report**
instead of several separate ones. It does not reimplement analysis logic —
it orchestrates tools that already do that job well.

## What's in v0.1

- `pymedic scan` runs [ruff](https://docs.astral.sh/ruff/) (style + obvious bug
  risks) and [bandit](https://bandit.readthedocs.io/) (security issues) over
  a file or directory and merges their output into one readable report.
- That's it. No score, no AI explanations, no auto-fix yet — those are
  planned for later versions, but v0.1 is deliberately small so the core
  experience is solid before anything else is added.

## Install

```bash
pip install -e .
```

(Not yet published to PyPI — this installs from source for now.)

## Usage

```bash
pymedic scan path/to/project
```

If you don't give a path, it scans the current directory.

### Example

```bash
pymedic scan examples/messy_app.py
```

```
╭───────────────────────────────────────────────────────────╮
│ pymedic — checkup for examples/messy_app.py                │
╰───────────────────────────────────────────────────────────╯
Security (2)
  LOW    messy_app.py:4  B105  Possible hardcoded password: 'supersecret123'
  MEDIUM messy_app.py:8  B307  Use of possibly insecure function - eval()

Bug Risk (3)
  MEDIUM messy_app.py:1  F401  `os` imported but unused
  MEDIUM messy_app.py:2  F401  `json` imported but unused
  HIGH   messy_app.py:13 F821  Undefined name `undefined_variable`

Total: 5  (1 high, 3 medium, 1 low)
```

`pymedic scan` exits with a non-zero status code when issues are found, so
it can be dropped into CI later.

## Why not just run ruff and bandit separately?

You can! `pymedic` doesn't do anything ruff and bandit can't do on their
own. What it adds is convenience: one command, one normalized report, one
place that's meant to grow into something more — a single prioritized
explanation of what matters most, not just a longer list of warnings.

## Roadmap

- [x] v0.1 — scan: ruff + bandit, unified terminal report
- [ ] v0.2 — add dependency vulnerability scanning, dead code detection, test coverage
- [ ] v0.3 — `pymedic explain` — plain-English explanation of a specific finding
- [ ] v0.4 — `pymedic heal` — safe, previewable auto-fixes only
- [ ] v0.5 — GitHub Action, HTML report

## License

MIT
