import json

from fabric_cli.core import fab_constant
from fabric_cli.core.fab_commands import Command
from fabric_cli.core.fab_hiearchy import OneLakeItem
from fabric_cli.core.fab_types import OneLakeItemType
from fabric_cli.tables import fab_tables_schema as tables_schema
from fabric_cli.tables import fab_tables_load as tables_load
from fabric_cli.tables import fab_tables_opt as tables_opt
from fabric_cli.utils import fab_ui as utils_ui
from fabric_cli.utils import fab_storage as utils_storage
from fabric_cli.utils import fab_handle_context as handle_context
from fabric_cli.utils.fab_custom_exception import CustomError
from fabric_cli.utils.fab_error_parser import handle_custom_exceptions


@handle_custom_exceptions()
def schema_command(args):
    context = handle_context.get_command_context(args.path)
    context.check_command_support(Command.TABLE_SCHEMA)
    _add_table_props_to_args(args, context)
    utils_ui.print_grey(f"Getting schema for '{args.table_name}' table...")
    tables_schema.exec_command(args)


@handle_custom_exceptions()
def load_command(args):
    context = handle_context.get_command_context(args.path)
    context.check_command_support(Command.TABLE_LOAD)
    args.wait = True
    _add_table_props_to_args(args, context)
    # TODO: Make it work with both local and remote files
    if args.input != ["{}"]:
        configuration = utils_storage.read_from_storage(args.input)
        args.configuration = json.dumps(configuration)
    else:
        args.configuration = "{}"
    args.input = None
    utils_ui.print_grey(
        f"Loading the '{args.table_name}' table. It may take some time..."
    )
    tables_load.exec_command(args, context)


@handle_custom_exceptions()
def vacuum_command(args):
    context = handle_context.get_command_context(args.path)
    context.check_command_support(Command.TABLE_VACUUM)
    args.wait = True
    _add_table_props_to_args(args, context)
    retention_period = _convert_hours_to_dhhmmss(args.retain_n_hours)
    vacuum_config = {
        "vacuumSettings": {"retentionPeriod": retention_period},
    }
    args.configuration = json.dumps(vacuum_config)
    utils_ui.print_grey(
        f"Vacuuming the '{args.table_name}' table. It may take some time..."
    )
    tables_opt.exec_command(args)


@handle_custom_exceptions()
def optimize_command(args):
    context = handle_context.get_command_context(args.path)
    context.check_command_support(Command.TABLE_OPTIMIZE)
    args.wait = True
    _add_table_props_to_args(args, context)
    optimize_config = {"optimizeSettings": {}}

    if args.vorder:
        optimize_config["optimizeSettings"]["vOrder"] = args.vorder

    if args.zorder:
        zorder_list = [item.strip() for item in args.zorder.split(",")]
        optimize_config["optimizeSettings"]["zOrderBy"] = zorder_list

    args.configuration = json.dumps(optimize_config)
    utils_ui.print_grey(
        f"Optimizing the '{args.table_name}' table. It may take some time..."
    )
    tables_opt.exec_command(args)


# Utils
def _add_table_props_to_args(args, context):

    if not isinstance(context, OneLakeItem):
        raise CustomError(
            "Invalid path. Please provide a valid table path",
            fab_constant.ERROR_INVALID_PATH,
        )
    args.ws_id = context.get_workspace_id()
    args.lakehouse_id = context.get_item_id()
    args.item_type = str(context.get_item_type())
    args.lakehouse_path = context.get_parent().get_path()

    table_path = context.get_local_path().split("/")
    # Check if the path starts with "Tables" and has exactly 2 (Tables/table) or 3 components (Tables/schema/table)
    if context.get_nested_type() != OneLakeItemType.TABLE:
        raise CustomError(
            f"Invalid path. Please provide a valid table path",
            fab_constant.ERROR_INVALID_PATH,
        )
    args.table_name = table_path[-1]
    args.schema = table_path[-2] if len(table_path) == 3 else None


def _convert_hours_to_dhhmmss(hours):
    hours = int(hours)

    days = hours // 24
    hours_left = hours % 24
    minutes = 0
    seconds = 0
    return f"{days}:{hours_left:02}:{minutes:02}:{seconds:02}"
