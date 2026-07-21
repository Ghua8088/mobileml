from typing import List
from mml.commands.base import BaseCommand
from mml.commands.add import AddCommand
from mml.commands.remove import RemoveCommand
from mml.commands.list import ListCommand
from mml.commands.inspect import InspectCommand
from mml.commands.validate import ValidateCommand
from mml.commands.verify import VerifyCommand
from mml.commands.list_targets import ListTargetsCommand

COMMANDS: List[BaseCommand] = [
    AddCommand(),
    RemoveCommand(),
    ListCommand(),
    InspectCommand(),
    ValidateCommand(),
    VerifyCommand(),
    ListTargetsCommand(),
]

__all__ = [
    "BaseCommand",
    "AddCommand",
    "RemoveCommand",
    "ListCommand",
    "InspectCommand",
    "ValidateCommand",
    "VerifyCommand",
    "ListTargetsCommand",
    "COMMANDS",
]

