import sys
import logging
from typing import Any, List, Dict, Optional
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.syntax import Syntax
from rich.text import Text
from rich.logging import RichHandler

# Set UTF-8 encoding output if available or fallback safely
if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except Exception:
        pass

console = Console()

def setup_logger(level: int = logging.INFO) -> logging.Logger:
    """Configures root logger with RichHandler for beautiful terminal logging."""
    logger = logging.getLogger("mml")
    logger.setLevel(level)
    logger.handlers.clear()
    handler = RichHandler(
        console=console,
        show_time=False,
        show_path=False,
        markup=True
    )
    logger.addHandler(handler)
    return logger

logger = setup_logger()

def print_banner():
    """Prints a styled ASCII / text banner for MML CLI."""
    banner_text = Text("MML - Mobile Machine Learning CLI", style="bold cyan")
    console.print(Panel(banner_text, expand=False, border_style="cyan"))

def print_success(message: str, title: str = "SUCCESS"):
    """Prints a success panel with green borders."""
    console.print(Panel(f"[bold green][+][/bold green] {message}", title=f"[bold green]{title}[/bold green]", border_style="green", expand=False))

def print_error(message: str, title: str = "ERROR"):
    """Prints an error panel with red borders."""
    console.print(Panel(f"[bold red][x][/bold red] {message}", title=f"[bold red]{title}[/bold red]", border_style="red", expand=False))

def print_info(message: str):
    """Prints an informative message."""
    console.print(f"[bold cyan][i][/bold cyan] {message}")

def print_warning(message: str):
    """Prints a warning message."""
    console.print(f"[bold yellow][!][/bold yellow] {message}")


def print_json(data: Any, title: Optional[str] = None):
    """Prints syntax-highlighted JSON data."""
    import json
    json_str = json.dumps(data, indent=2)
    syntax = Syntax(json_str, "json", theme="monokai", line_numbers=False)
    if title:
        console.print(Panel(syntax, title=f"[bold blue]{title}[/bold blue]", border_style="blue", expand=False))
    else:
        console.print(syntax)

def print_table(title: str, headers: List[str], rows: List[List[str]]):
    """Prints a formatted rich table."""
    table = Table(title=f"[bold cyan]{title}[/bold cyan]", header_style="bold magenta", border_style="dim")
    for h in headers:
        table.add_column(h)
    for r in rows:
        table.add_row(*r)
    console.print(table)
