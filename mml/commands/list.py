import os
import json
import argparse
from mml.commands.base import BaseCommand
from mml.generators import list_installed_models
from mml.logger import print_table, print_json, print_info

class ListCommand(BaseCommand):
    name = "list"
    help = "List all MML models installed in a mobile project"

    def configure_parser(self, parser: argparse.ArgumentParser):
        parser.add_argument("--project-dir", default=".", help="Root directory of target mobile app")
        parser.add_argument("--json", action="store_true", help="Output results as JSON")

    def execute(self, args: argparse.Namespace):
        project_dir = os.path.abspath(args.project_dir)
        models = list_installed_models(project_dir)
        if args.json:
            print_json(models, title="Installed Models")
        else:
            if not models:
                print_info(f"No MML models currently installed in '{os.path.basename(project_dir)}'.")
                return

            headers = ["Model Name", "Platforms", "Updated At", "Artifact Path"]
            rows = []
            for m in models:
                bindings_str = ", ".join(m.get("bindings", []))
                java_path = m.get("java_path", "")
                rel_path = os.path.relpath(java_path, project_dir) if java_path else ""
                rows.append([m["name"], bindings_str, m.get("installed_at", "N/A"), rel_path])

            print_table(f"Installed MML Models in '{os.path.basename(project_dir)}' ({len(models)})", headers, rows)

