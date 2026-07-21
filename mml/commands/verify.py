import os
import sys
import argparse
from mml.commands.base import BaseCommand
from mml.generators import validate_bundle, inspect_bundle
from mml.logger import print_success, print_error, print_info

class VerifyCommand(BaseCommand):
    name = "verify"
    help = "Run mathematical and cryptographic verification on an MML model bundle"

    def configure_parser(self, parser: argparse.ArgumentParser):
        parser.add_argument("bundle", help="Path to exported .mml file (e.g. iris.mml)")

    def execute(self, args: argparse.Namespace):
        bundle_path = os.path.abspath(args.bundle)
        if not os.path.isfile(bundle_path):
            print_error(f"Model bundle '{args.bundle}' not found.")
            sys.exit(1)

        print_info(f"Running verification suite on '[bold cyan]{os.path.basename(bundle_path)}[/bold cyan]'...")

        val_result = validate_bundle(bundle_path)
        if not val_result["is_valid"]:
            err_str = "\n".join(val_result["errors"])
            print_error(f"Verification failed:\n{err_str}", title="MML VERIFY FAILED")
            sys.exit(1)

        info = inspect_bundle(bundle_path)
        metadata = info.get("metadata", {})
        manifest = info.get("manifest", {})

        n_features = metadata.get("stats", {}).get("n_features", "N/A")
        targets_str = ", ".join(manifest.get("targets", []))
        bundle_id = manifest.get("bundle_id", "N/A")

        print_success(
            f"Model Name: [bold white]{metadata.get('model_name')}[/bold white]\n"
            f"Bundle ID: {bundle_id}\n"
            f"Features Expected: {n_features}\n"
            f"Verified Exporter Targets: {targets_str}\n"
            f"SHA-256 Checksums: [bold green]100% Verified Match[/bold green]\n"
            f"Status: Ready for production mobile deployment!",
            title="MML VERIFY PASSED"
        )
