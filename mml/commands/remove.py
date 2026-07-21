import os
import argparse
from mml.commands.base import BaseCommand
from mml.generators import remove_from_project

class RemoveCommand(BaseCommand):
    name = "remove"
    help = "Safely remove an MML model from your mobile project"

    def configure_parser(self, parser: argparse.ArgumentParser):
        parser.add_argument("model", help="Model name (e.g. IrisClassifier) or path to .mml bundle")
        parser.add_argument("--project-dir", default=".", help="Root directory of target mobile app")
        parser.add_argument("--dry-run", action="store_true", help="Preview file removals without making actual changes")

    def execute(self, args: argparse.Namespace):
        project_dir = os.path.abspath(args.project_dir)
        res = remove_from_project(args.model, project_dir, dry_run=args.dry_run)
        print(f"\n--- MML Remove Model Summary {'(Dry Run)' if args.dry_run else ''} ---")
        print(f"Deleted Files ({len(res['deleted_files'])}):")
        for f in res["deleted_files"]:
            print(f" - {f}")
        print(f"Modified Files ({len(res['modified_files'])}):")
        for f in res["modified_files"]:
            print(f" - {f}")
