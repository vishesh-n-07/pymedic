from __future__ import annotations

from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.text import Text

from pymedic.core_schema import Category, Finding, Severity

_CATEGORY_ORDER = [Category.SECURITY, Category.BUG_RISK, Category.STYLE]
_CATEGORY_LABELS = {
    Category.SECURITY: "Security",
    Category.BUG_RISK: "Bug Risk",
    Category.STYLE: "Style",
}
_SEVERITY_STYLE = {
    Severity.HIGH: "bold red",
    Severity.MEDIUM: "yellow",
    Severity.LOW: "dim",
}


def render(
    findings: list[Finding],
    target_label: str,
    tool_errors: dict[str, str],
    console: Console | None = None,
) -> None:
    console = console or Console()

    console.print()
    console.print(Panel.fit(f"[bold]pymedic[/bold] — checkup for [cyan]{target_label}[/cyan]"))

    if tool_errors:
        for tool, message in tool_errors.items():
            console.print(f"[bold yellow]⚠ {tool} could not run:[/bold yellow] {message}")
        console.print()

    if not findings:
        if tool_errors:
            console.print("[yellow]No findings from the tools that did run.[/yellow]")
        else:
            console.print(Panel.fit("[bold green]✓ Clean bill of health — no issues found.[/bold green]"))
        console.print()
        return

    by_category: dict[Category, list[Finding]] = {c: [] for c in _CATEGORY_ORDER}
    for f in findings:
        by_category[f.category].append(f)

    for category in _CATEGORY_ORDER:
        items = sorted(by_category[category], key=lambda f: (f.file, f.line))
        if not items:
            continue

        table = Table(
            title=f"{_CATEGORY_LABELS[category]} ({len(items)})",
            title_justify="left",
            show_lines=False,
            expand=True,
        )
        table.add_column("Severity", width=8)
        table.add_column("Location", style="cyan", no_wrap=True)
        table.add_column("Code", width=8)
        table.add_column("Message")
        table.add_column("Tool", style="dim", width=8)

        for f in items:
            sev_style = _SEVERITY_STYLE[f.severity]
            table.add_row(
                Text(f.severity.value.upper(), style=sev_style),
                f.location(),
                f.code,
                f.message,
                f.tool,
            )
        console.print(table)
        console.print()

    total = len(findings)
    high = sum(1 for f in findings if f.severity == Severity.HIGH)
    medium = sum(1 for f in findings if f.severity == Severity.MEDIUM)
    low = sum(1 for f in findings if f.severity == Severity.LOW)
    console.print(
        f"[bold]Total:[/bold] {total}  "
        f"([bold red]{high} high[/bold red], [yellow]{medium} medium[/yellow], [dim]{low} low[/dim])"
    )
    console.print()
