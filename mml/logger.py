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

def print_inspect_summary(info: Dict[str, Any]):
    """Prints a clean, highly structured summary view of an MML model bundle."""
    manifest = info.get("manifest", {})
    metadata = info.get("metadata", {})
    stats = metadata.get("stats", {})

    model_name = metadata.get("model_name") or manifest.get("model_name", "Unknown")
    model_type = metadata.get("model_type") or manifest.get("algorithm", "Unknown")
    framework = manifest.get("framework", "scikit-learn")
    training_lib = manifest.get("training_library", framework)
    py_ver = manifest.get("python_version")

    bundle_id = manifest.get("bundle_id", "N/A")
    bundle_id_short = f"{bundle_id[:8]}..." if len(bundle_id) > 8 else bundle_id
    spec_ver = manifest.get("spec_version", "0.1")
    generator = f"{manifest.get('generator', 'MML')} {manifest.get('generator_version', '0.1.0')}"
    
    targets = manifest.get("targets", [])
    raw_artifacts = manifest.get("artifacts", {})
    if isinstance(raw_artifacts, dict):
        artifacts = list(raw_artifacts.values())
    elif isinstance(raw_artifacts, list):
        artifacts = raw_artifacts
    else:
        artifacts = []

    preproc = metadata.get("preprocessing_steps", [])
    feature_names = metadata.get("feature_names", [])
    n_features = stats.get("n_features") or len(feature_names)
    class_names = metadata.get("class_names", [])

    console.print(f"\n[bold underline cyan]Bundle[/bold underline cyan]")
    console.print(f"Name:             [bold white]{model_name}[/bold white]")
    console.print(f"Framework:        [bold green]{framework}[/bold green]")
    console.print(f"Algorithm:        [bold yellow]{model_type}[/bold yellow]")
    if training_lib:
        console.print(f"Training Library: {training_lib}")
    if py_ver:
        console.print(f"Python Version:   {py_ver}")
    console.print(f"Bundle ID:        [dim]{bundle_id_short}[/dim]")
    console.print(f"Spec Version:     {spec_ver}")
    console.print(f"Generator:        {generator}")

    console.print(f"\n[bold underline cyan]Targets[/bold underline cyan]")
    for t in targets:
        console.print(f"[bold green]+[/bold green] {t.capitalize()}")

    console.print(f"\n[bold underline cyan]Artifacts[/bold underline cyan]")
    if artifacts:
        for a in artifacts:
            if isinstance(a, dict):
                t_name = a.get("target", "unknown").capitalize()
                size_kb = a.get("size_bytes", 0) / 1024.0
                console.print(f"{t_name:<8} [dim]{size_kb:.1f} KB[/dim]")
    else:
        sizes = stats.get("generated_sizes", {})
        for t_name, s_bytes in sizes.items():
            size_kb = s_bytes / 1024.0
            console.print(f"{t_name.capitalize():<8} [dim]{size_kb:.1f} KB[/dim]")

    if preproc:
        console.print(f"\n[bold underline cyan]Preprocessing[/bold underline cyan]")
        for p in preproc:
            console.print(f"[bold green]+[/bold green] {p}")

    console.print(f"\n[bold underline cyan]Features[/bold underline cyan]")
    if feature_names:
        console.print(f"[bold white]{len(feature_names)} inputs[/bold white] ({', '.join(feature_names)})")
    else:
        console.print(f"[bold white]{n_features} inputs[/bold white]")

    if class_names:
        console.print(f"\n[bold underline cyan]Classes[/bold underline cyan]")
        for c in class_names:
            console.print(f" - [magenta]{c}[/magenta]")
    console.print("")


