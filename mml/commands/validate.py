import os
import sys
import argparse
from mml.commands.base import BaseCommand
from mml.generators import validate_bundle
from mml.logger import print_success, print_error, print_info

class ValidateCommand(BaseCommand):
    name = "validate"
    help = "Validate bundle integrity, checksums, and spec schema"

    def configure_parser(self, parser: argparse.ArgumentParser):
        parser.add_argument("bundle", help="Path to exported .mml file")

    def execute(self, args: argparse.Namespace):
        bundle_path = os.path.abspath(args.bundle)
        try:
            result = validate_bundle(bundle_path)
            if result['is_valid']:
                artifacts_str = ", ".join(result['validated_artifacts'])
                print_success(
                    f"Package '[bold cyan]{os.path.basename(bundle_path)}[/bold cyan]' is valid!\n"
                    f"Spec Version: {result['spec_version']}\n"
                    f"Validated Artifacts ({len(result['validated_artifacts'])}): {artifacts_str}",
                    title="MML VALIDATE"
                )
            else:
                err_str = "\n".join(result['errors'])
                print_error(f"Package validation failed:\n{err_str}", title="MML VALIDATE FAILED")
                sys.exit(1)
        except Exception as e:
            print_error(f"Validation execution failed: {e}")
            sys.exit(1)

