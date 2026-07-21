import os
import sys
import argparse
from mml.commands.base import BaseCommand
from mml.detector import detect_project_type, ProjectType
from mml.generators import (
    install_to_android,
    install_to_react_native,
    install_to_flutter,
)
from mml.logger import print_success, print_error, print_info, print_warning

class AddCommand(BaseCommand):
    name = "add"
    help = "Add an MML model bundle to your mobile project"

    def configure_parser(self, parser: argparse.ArgumentParser):
        parser.add_argument("bundle", help="Path to exported .mml file (e.g. iris.mml)")
        parser.add_argument("--target", choices=["android", "ios", "react-native", "flutter", "auto"], default="auto", help="Target project platform")
        parser.add_argument("--project-dir", default=".", help="Root directory of target mobile app")

    def execute(self, args: argparse.Namespace):
        bundle_path = os.path.abspath(args.bundle)
        if not os.path.isfile(bundle_path):
            print_error(f"Model bundle '{args.bundle}' not found.")
            sys.exit(1)

        project_dir = os.path.abspath(args.project_dir)
        
        if args.target == "auto":
            detected_type = detect_project_type(project_dir)
        else:
            type_map = {
                "android": ProjectType.ANDROID,
                "ios": ProjectType.IOS,
                "react-native": ProjectType.REACT_NATIVE,
                "flutter": ProjectType.FLUTTER,
            }
            detected_type = type_map.get(args.target, ProjectType.UNKNOWN)

        print_info(f"Target Mobile Project Type: [bold green]{detected_type.name}[/bold green]")

        if detected_type == ProjectType.ANDROID:
            install_to_android(bundle_path, project_dir)
        elif detected_type == ProjectType.REACT_NATIVE:
            install_to_react_native(bundle_path, project_dir)
        elif detected_type == ProjectType.FLUTTER:
            install_to_flutter(bundle_path, project_dir)
        else:
            print_warning("Project type could not be automatically detected as Android, React Native, or Flutter.")
            print_info("Installing Android Java binding files by default...")
            install_to_android(bundle_path, project_dir)

        print_success(f"Model '[bold cyan]{os.path.basename(bundle_path)}[/bold cyan]' integrated successfully into project!", title="MML ADD")

