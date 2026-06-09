"""
main.py

CLI entrypoint for the CCA-F Exam Simulator.
Run: python main.py

Phase 1: Validates environment, initializes DB if needed, and confirms the
         app can start cleanly. Full session logic implemented in Phase 4.
"""

import os
import sys
from pathlib import Path

# Load .env if present
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich import box

console = Console()


def check_environment() -> bool:
    """Validate required environment variables and dependencies."""
    errors = []

    if not os.getenv("ANTHROPIC_API_KEY"):
        errors.append("ANTHROPIC_API_KEY is not set. Add it to your .env file.")

    if errors:
        console.print(Panel("\n".join(f"[red]✗[/red] {e}" for e in errors), title="[red]Environment Error[/red]"))
        return False

    return True


def check_database() -> bool:
    """Check if the database has been initialized."""
    try:
        from data.database import get_db_path, get_connection
        db_path = get_db_path()

        if not db_path.exists():
            console.print(
                "[yellow]⚠[/yellow] Database not found. "
                "Run [cyan]python scripts/init_db.py[/cyan] first."
            )
            return False

        # Quick schema check
        with get_connection() as conn:
            tables = conn.execute(
                "SELECT name FROM sqlite_master WHERE type='table'"
            ).fetchall()
            table_names = {row["name"] for row in tables}
            required = {"sessions", "questions", "attempts", "domain_performance", "distractor_patterns"}
            missing = required - table_names

        if missing:
            console.print(f"[red]✗[/red] Database schema incomplete. Missing tables: {missing}")
            console.print("Run [cyan]python scripts/init_db.py[/cyan] to reinitialize.")
            return False

        return True

    except Exception as e:
        console.print(f"[red]✗[/red] Database check failed: {e}")
        return False


def show_performance_dashboard() -> None:
    """Display the domain performance dashboard."""
    from data.database import get_all_domain_performance

    performance = get_all_domain_performance()

    table = Table(
        title="[bold cyan]Your CCA-F Performance[/bold cyan]",
        box=box.ROUNDED,
        show_header=True,
        header_style="bold",
    )
    table.add_column("Domain", style="cyan", width=40)
    table.add_column("Weight", justify="center", width=8)
    table.add_column("Attempts", justify="center", width=10)
    table.add_column("Accuracy", justify="center", width=10)
    table.add_column("Status", justify="center", width=12)

    domain_weights = {1: "27%", 2: "20%", 3: "20%", 4: "18%", 5: "15%"}

    for p in performance:
        if p.total_attempts == 0:
            accuracy_str = "[dim]No data[/dim]"
            status = "[dim]Not started[/dim]"
        elif p.accuracy >= 0.80:
            accuracy_str = f"[green]{p.accuracy_pct}[/green]"
            status = "[green]Strong[/green]"
        elif p.accuracy >= 0.60:
            accuracy_str = f"[yellow]{p.accuracy_pct}[/yellow]"
            status = "[yellow]Review[/yellow]"
        else:
            accuracy_str = f"[red]{p.accuracy_pct}[/red]"
            status = "[red]Focus here[/red]"

        table.add_row(
            f"D{p.domain}: {p.domain_name}",
            domain_weights.get(p.domain, ""),
            str(p.total_attempts),
            accuracy_str,
            status,
        )

    console.print(table)


def show_main_menu() -> str:
    """Display session mode selection and return the user's choice."""
    console.print("\n[bold]Select a session mode:[/bold]")
    console.print("  [cyan]1[/cyan]  Adaptive       — simulator picks questions based on your gaps")
    console.print("  [cyan]2[/cyan]  Domain Focus   — drill a specific domain")
    console.print("  [cyan]3[/cyan]  Exam Sim       — 60 questions, timed, exact CCA-F weighting")
    console.print("  [cyan]q[/cyan]  Quit\n")
    return console.input("[bold]Your choice:[/bold] ").strip().lower()


def main():
    console.print(Panel(
        "[bold cyan]CCA-F Exam Simulator[/bold cyan]\n"
        "[dim]Claude Certified Architect Foundations[/dim]",
        subtitle="[dim]Multi-Agent Study System[/dim]",
    ))

    # Environment check
    if not check_environment():
        sys.exit(1)

    # Database check
    if not check_database():
        sys.exit(1)

    console.print("[green]✓[/green] Environment ready\n")

    # Show performance dashboard
    show_performance_dashboard()

    # Main menu
    while True:
        choice = show_main_menu()

        if choice == "q":
            console.print("\n[dim]See you next study session.[/dim]")
            break
        elif choice == "1":
            console.print("\n[yellow]Adaptive mode — available in Phase 4.[/yellow]")
        elif choice == "2":
            console.print("\n[yellow]Domain Focus mode — available in Phase 4.[/yellow]")
        elif choice == "3":
            console.print("\n[yellow]Exam Sim mode — available in Phase 6.[/yellow]")
        else:
            console.print("[red]Invalid choice.[/red] Enter 1, 2, 3, or q.")


if __name__ == "__main__":
    main()
