from __future__ import annotations

from click.testing import CliRunner

from pymedic.cli import main


def test_scan_reports_findings_on_messy_file(tmp_path):
    messy = tmp_path / "messy.py"
    messy.write_text(
        "import os\n"
        "PASSWORD = 'hunter2'\n"
        "def f():\n"
        "    return eval('1+1')\n"
    )

    runner = CliRunner()
    result = runner.invoke(main, ["scan", str(tmp_path)])

    assert result.exit_code == 1
    assert "Security" in result.output
    assert "Bug Risk" in result.output


def test_scan_reports_clean_on_tidy_file(tmp_path):
    tidy = tmp_path / "tidy.py"
    tidy.write_text(
        '"""A tidy module."""\n\n\n'
        "def add(a: int, b: int) -> int:\n"
        '    """Add two numbers."""\n'
        "    return a + b\n"
    )

    runner = CliRunner()
    result = runner.invoke(main, ["scan", str(tmp_path)])

    assert result.exit_code == 0
    assert "Clean bill of health" in result.output
