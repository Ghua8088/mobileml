from abc import ABC, abstractmethod
import argparse

class BaseCommand(ABC):
    """Abstract base class for all MML CLI subcommands."""

    @property
    @abstractmethod
    def name(self) -> str:
        """Name of the subcommand (e.g. 'add', 'remove', 'list')."""
        pass

    @property
    @abstractmethod
    def help(self) -> str:
        """Help description for the subcommand."""
        pass

    @abstractmethod
    def configure_parser(self, parser: argparse.ArgumentParser):
        """Configures subcommand arguments on ArgumentParser."""
        pass

    @abstractmethod
    def execute(self, args: argparse.Namespace):
        """Executes the command logic."""
        pass
