from fabric_cli.core import fab_constant
from fabric_cli.utils import fab_ui as utils_ui
from fabric_cli.utils import fab_error_parser as utils_error_parser
from fabric_cli.tables import fab_tables as tables

commands = {
    "Commands": {
        "load": "Load data into a table in the lakehouse.",
        "optimize": "Optimize a Delta table.",
        "schema": "Display the schema of a Delta table.",
        "vacuum": "Vacuum a Delta table by removing old files.",
    },
}


def register_parser(subparsers):
    parser = subparsers.add_parser(
        "table", help=fab_constant.COMMAND_TABLES_DESCRIPTION
    )
    parser.set_defaults(func=show_help)
    tables_subparsers = parser.add_subparsers(dest="tables_command")

    # Subcommand for 'schema'
    schema_examples = [
        "# show Delta Lake table schema in a lakehouse",
        "$ table schema lh1.lakehouse/Tables/tdelta\n",
        "# show Delta Lakehouse table schema in a warehouse",
        "$ table schema wh1.warehouse/Tables/dbo/tdelta",
    ]
    schema_parser = tables_subparsers.add_parser(
        "schema",
        help="Shows the schema of a Delta Lake table",
        examples=schema_examples,
    )
    schema_parser.add_argument("path", nargs="+", help="Path to the Delta Lake table")

    schema_parser.usage = f"{utils_error_parser.get_usage_prog(schema_parser)}"
    schema_parser.set_defaults(func=tables.schema_command)

    # Subcommand for 'load'
    load_examples = [
        "# load table recursively",
        "$ table load Tables/tdeltacsv --file Files/dir1 --format csv --mode overwrite\n",
        "# load parquet, append mode",
        "$ table load Tables/tdeltaparquet --file Files/parquet --format parquet --mode append\n",
    ]
    load_parser = tables_subparsers.add_parser(
        "load", help="Load data into a new or existing table", examples=load_examples
    )
    load_parser.add_argument(
        "path", nargs="+", help="Path to the Delta Lake table (Lakehouse only)"
    )
    load_parser.add_argument(
        "--file", nargs="+", required=True, help="Path to the file or directory to load"
    )
    load_parser.add_argument(
        "--extension", metavar="", help="File extension to filter files. Optional"
    )
    load_parser.add_argument(
        "--mode",
        metavar="",
        choices=["append", "overwrite"],
        required=True,
        help="Mode to load the data (append, overwrite)",
    )
    load_parser.add_argument(
        "--format",
        metavar="",
        required=True,
        help="File format (csv, parquet)",
        choices=["csv", "parquet"],
    )
    load_parser.add_argument(
        "-i",
        "--input",
        metavar="",
        nargs="+",
        default=["{}"],
        help="JSON path for additional format properties. Optional",
    )
    # load_parser.add_argument(
    #     "-w", "--wait", action="store_true", help="Wait for the job to finish. Optional"
    # )

    load_parser.usage = f"{utils_error_parser.get_usage_prog(load_parser)}"
    load_parser.set_defaults(func=tables.load_command)

    # Subcommand for 'vacuum'
    vacuum_examples = [
        "# vacuum a table (defaul 7 days)",
        "$ table vacuum Tables/tdelta\n",
        "# vacuum a table, custom retention period in hours",
        "$ table vacuum Tables/tdelta --retain_n_hours 182\n",
    ]
    vacuum_parser = tables_subparsers.add_parser(
        "vacuum", help="Vacuum a Delta Lake table", examples=vacuum_examples
    )
    vacuum_parser.add_argument(
        "path", nargs="+", help="Path to the Delta Lake table (Lakehouse only)"
    )
    vacuum_parser.add_argument(
        "--retain_n_hours",
        metavar="",
        default="168",
        help="Retention period in hours. Optional, default: 168 (7 days)",
    )
    # vacuum_parser.add_argument(
    #     "-w", "--wait", help="Wait for the job to finish. Optional", action="store_true"
    # )

    vacuum_parser.usage = f"{utils_error_parser.get_usage_prog(vacuum_parser)}"
    vacuum_parser.set_defaults(func=tables.vacuum_command)

    # Subcommand for 'optimize'
    optimize_examples = [
        "# run table optimize compaction",
        "$ table optimize Tables/tdelta\n",
        "# run table optimize with vorder and zorder",
        "$ table optimize Tables/tdelta --vorder --zorder col1,col2\n",
    ]
    optimize_parser = tables_subparsers.add_parser(
        "optimize", help="Optimize a Delta Lake table", examples=optimize_examples
    )
    optimize_parser.add_argument(
        "path", nargs="+", help="Path to the Delta Lake table (Lakehouse only)"
    )
    optimize_parser.add_argument(
        "--vorder",
        action="store_true",
        help="Enable V-Order. Optional",
    )
    optimize_parser.add_argument(
        "--zorder",
        metavar="",
        help="List of columns to Z-Order by, separated by commas. Optional",
    )
    # optimize_parser.add_argument(
    #     "-w", "--wait", help="Wait for the job to finish. Optional", action="store_true"
    # )

    optimize_parser.usage = f"{utils_error_parser.get_usage_prog(optimize_parser)}"
    optimize_parser.set_defaults(func=tables.optimize_command)


def show_help(args):
    utils_ui.display_help(
        commands, custom_header=fab_constant.COMMAND_TABLES_DESCRIPTION
    )
