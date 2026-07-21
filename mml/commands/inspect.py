import os
import sys
import argparse
from mml.commands.base import BaseCommand
from mml.generators import inspect_bundle
from mml.logger import print_json, print_error, print_inspect_summary

class InspectCommand(BaseCommand):
    name = "inspect"
    help = "Inspect contents and metadata of an .mml package"

    def configure_parser(self, parser: argparse.ArgumentParser):
        parser.add_argument("bundle", help="Path to exported .mml file")
        parser.add_argument("--json", action="store_true", help="Output raw metadata as JSON")

    def execute(self, args: argparse.Namespace):
        bundle_path = os.path.abspath(args.bundle)
        try:
            info = inspect_bundle(bundle_path)
            if args.json:
                print_json(info, title=f"MML Package Metadata ({os.path.basename(bundle_path)})")
            else:
                print_inspect_summary(info)
        except Exception as e:
            print_error(f"Failed to inspect package: {e}")
            sys.exit(1)


