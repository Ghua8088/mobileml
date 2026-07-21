import sys
import argparse
from mml.commands import COMMANDS
from mml.logger import setup_logger, print_error, print_banner

setup_logger()

def main():
    parser = argparse.ArgumentParser(prog="mml", description="Mobile ML CLI tool to integrate models into mobile apps.")
    subparsers = parser.add_subparsers(dest="command", help="Available subcommands")

    cmd_map = {}
    for cmd in COMMANDS:
        sub_parser = subparsers.add_parser(cmd.name, help=cmd.help)
        cmd.configure_parser(sub_parser)
        cmd_map[cmd.name] = cmd

    args = parser.parse_args()

    if args.command in cmd_map:
        try:
            cmd_map[args.command].execute(args)
        except Exception as e:
            print_error(str(e))
            sys.exit(1)
    else:
        print_banner()
        parser.print_help()

if __name__ == "__main__":
    main()

