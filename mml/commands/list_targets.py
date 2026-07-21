import argparse
from mml.commands.base import BaseCommand
from mml.generators import list_supported_targets
from mml.logger import print_table

class ListTargetsCommand(BaseCommand):
    name = "list-targets"
    help = "List available code generation target exporters"

    def configure_parser(self, parser: argparse.ArgumentParser):
        pass

    def execute(self, args: argparse.Namespace):
        targets = list_supported_targets()
        rows = [[t] for t in targets]
        print_table("Available Code Generation Targets", ["Target Exporter"], rows)

