import os
import sys
import shutil
import argparse
from mml.commands.base import BaseCommand
from mml.detector import detect_project_type, ProjectType
from mml.generators import load_project_config
from mml.logger import print_info, print_success, print_warning, print_error, print_table

class DoctorCommand(BaseCommand):
    name = "doctor"
    help = "Diagnose system environment, tools, SDKs, and mobile project health"

    def configure_parser(self, parser: argparse.ArgumentParser):
        parser.add_argument("--project-dir", default=".", help="Root directory of target mobile app")

    def execute(self, args: argparse.Namespace):
        project_dir = os.path.abspath(args.project_dir)
        print_info("Running MML Environment Diagnostics & Health Doctor...\n")

        table_rows = []

        # 1. Python Environment Check
        py_ver = f"{sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}"
        table_rows.append(["Python Environment", py_ver, "[bold green]OK[/bold green]"])

        # 2. Key Python Libraries
        for lib in ["m2cgen", "sklearn", "xgboost", "lightgbm", "rich"]:
            try:
                import importlib
                m = importlib.import_module(lib)
                ver = getattr(m, "__version__", "Installed")
                table_rows.append([f"Library: {lib}", ver, "[bold green]OK[/bold green]"])
            except ImportError:
                table_rows.append([f"Library: {lib}", "Not Installed", "[dim]Optional[/dim]" if lib in ("xgboost", "lightgbm") else "[bold yellow]Missing[/bold yellow]"])

        # 3. CLI Tools Check
        for tool, name in [("git", "Git VCS"), ("adb", "Android ADB"), ("flutter", "Flutter SDK"), ("npx", "Node/NPX")]:
            tool_path = shutil.which(tool)
            if tool_path:
                table_rows.append([f"CLI Tool: {name}", "Found", "[bold green]OK[/bold green]"])
            else:
                table_rows.append([f"CLI Tool: {name}", "Not in PATH", "[dim]Optional[/dim]"])

        # 4. Project Environment & Parity Diagnostics
        proj_type = detect_project_type(project_dir)
        table_rows.append(["Detected Mobile Project", proj_type.name, "[bold green]OK[/bold green]" if proj_type != ProjectType.UNKNOWN else "[bold yellow]Unknown Root[/bold yellow]"])

        from mml.generators import list_installed_models
        config = load_project_config(project_dir)
        config_models = config.get("models", {})
        disk_models = list_installed_models(project_dir)
        disk_model_names = {m["name"] for m in disk_models}
        config_model_names = set(config_models.keys())

        table_rows.append(["Configured Models", str(len(config_model_names)), "[bold green]OK[/bold green]"])
        table_rows.append(["Discovered Disk Models", str(len(disk_models)), "[bold green]OK[/bold green]"])

        # Parity Analysis
        desynced_config = config_model_names - disk_model_names
        unregistered_disk = disk_model_names - config_model_names

        has_desync = False
        if desynced_config:
            has_desync = True
            table_rows.append(["Config/Disk Parity", f"Missing files for: {', '.join(desynced_config)}", "[bold red]DESYNC[/bold red]"])
        elif unregistered_disk:
            has_desync = True
            table_rows.append(["Config/Disk Parity", f"Unregistered files: {', '.join(unregistered_disk)}", "[bold yellow]UNREGISTERED[/bold yellow]"])
        else:
            table_rows.append(["Config/Disk Parity", "Manifest & Disk files 100% in sync", "[bold green]OK[/bold green]"])

        print_table("MML Environment & Health Doctor", ["Category / Component", "Status / Version", "Health"], table_rows)
        
        if has_desync:
            print_warning("Project configuration / filesystem desynchronization detected!")
        else:
            print_success("Diagnostics completed! All components & project configs in sync.", title="MML DOCTOR")

