from fabric_cli import constant
from fabric_cli.utils import fab_ui as ui
from fabric_cli.utils import fab_error_parser as error_parser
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

    schema_parser.usage = f"{error_parser.get_usage_prog(schema_parser)}"
    schema_parser.set_defaults(func=tables.schema_command)

    # Subcommand for 'load'
    load_parser = tables_subparsers.add_parser(
        "load", help="Load data into a new or existing table"
    )
    load_parser.add_argument("path", nargs="+", help="Path to the table (Lakehouse only)")
    load_parser.add_argument(
        "--file", nargs="+", help="Path to the file or directory to load"
    )
    load_parser.add_argument(
        "--extension", metavar="", help="File extension to filter files"
    )
    load_parser.add_argument(
        "--mode",
        metavar="",
        # choices=["Append", "Overwrite"],
        default="Overwrite",
        help="Mode to load the data (Append, Overwrite)",
    )
    load_parser.add_argument(
        "--format",
        metavar="",
        help="File format (Csv, Parquet)",  # , choices=["Csv", "Parquet"]
    )
    load_parser.add_argument(
        "--json",
        metavar="",
        nargs="+",
        default=["{}"],
        help="JSON path for additional format properties",
    )
    load_parser.add_argument(
        "-w", "--wait", action="store_true", help="Wait for the job to finish"
    )

    load_parser.usage = f"{error_parser.get_usage_prog(load_parser)}"
    load_parser.set_defaults(func=tables.load_command)

    # Subcommand for 'opt'
    opt_parser = tables_subparsers.add_parser(
        "opt", help="Launch a job to optimize a table"
    )
    opt_parser.add_argument("path", nargs="+", help="Path to the table (Lakehouse only)")
    opt_parser.add_argument(
        "--json", metavar="", nargs="+", help="JSON path for optimize settings"
    )
    opt_parser.add_argument(
        "-w", "--wait", help="Wait for the job to finish", action="store_true"
    )

    opt_parser.usage = f"{error_parser.get_usage_prog(opt_parser)}"
    opt_parser.set_defaults(func=tables.opt_command)


def show_help(args):
    ui.display_help(commands, custom_header=constant.COMMAND_TABLES_DESCRIPTION)
