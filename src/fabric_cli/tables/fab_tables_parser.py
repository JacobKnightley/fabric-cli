import sys

from fabric_cli.utils import fab_ui as ui
from fabric_cli import constant

from fabric_cli.tables import fab_tables as tables

commands = {
    "Commands": {
        "load": "Load data into a new or existing table.",
        "opt": "Launch a job to optimize a table.",
        "schema": "Show the schema of a table.",
    },
}


def register_parser(subparsers):
    parser = subparsers.add_parser("table", help="Table operations")
    parser.set_defaults(func=show_help)
    tables_subparsers = parser.add_subparsers(dest="tables_command")

    # Subcommand for 'schema'
    schema_parser = tables_subparsers.add_parser(
        "schema", help="Shows the schema of a table"
    )
    schema_parser.add_argument("path", nargs="+", help="Path to the table")
    schema_parser.set_defaults(func=tables.schema_command)

    # Subcommand for 'load'
    load_parser = tables_subparsers.add_parser(
        "load", help="Load data into a new or existing table"
    )
    load_parser.add_argument("path", nargs="+", help="Path to the table")
    load_parser.add_argument(
        "--file", nargs="+", help="Path to the file or directory to load"
    )
    load_parser.add_argument("--extension", help="File extension to filter files")
    load_parser.add_argument(
        "--mode",
        help="Mode to load the data",
        choices=["Append", "Overwrite"],
        default="Overwrite",
    )
    load_parser.add_argument("--format", help="File format", choices=["Csv", "Parquet"])
    load_parser.add_argument(
        "--json", nargs="+", help="Additional format properties", default=["{}"]
    )
    load_parser.add_argument(
        "-w", "--wait", help="Wait for the job to finish", action="store_true"
    )
    load_parser.set_defaults(func=tables.load_command)

    # Subcommand for 'opt'
    opt_parser = tables_subparsers.add_parser(
        "opt", help="Launch a job to optimize a table"
    )
    opt_parser.add_argument("path", nargs="+", help="Path to the table")
    opt_parser.add_argument(
        "--json", nargs="+", help="Optimize Settings", required=True
    )
    opt_parser.add_argument(
        "-w", "--wait", help="Wait for the job to finish", action="store_true"
    )
    opt_parser.set_defaults(func=tables.opt_command)


def show_help(args):
    ui.display_help(commands, custom_header=constant.COMMAND_TABLES_DESCRIPTION)
