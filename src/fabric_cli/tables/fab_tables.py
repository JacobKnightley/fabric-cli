import json

from fabric_cli import logger, constant
from fabric_cli.tables import fab_tables_schema as tables_schema
from fabric_cli.tables import fab_tables_load as tables_load
from fabric_cli.tables import fab_tables_opt as tables_opt
from fabric_cli.utils import fab_itemtype as types
from fabric_cli.utils import fab_handle_context as handle_context
from fabric_cli.utils.fab_custom_exception import CustomError


def schema_command(args):
    try:
        add_table_props_to_args(args, "schema")
        tables_schema.exec_command(args)
    except CustomError as e:
        logger.log_error(str(e), e.status_code)


def load_command(args):
    try:
        add_table_props_to_args(args, "load")
        parse_config_args(args)
        tables_load.exec_command(args)
    except CustomError as e:
        logger.log_error(str(e), e.status_code)


def opt_command(args):
    try:
        add_table_props_to_args(args, "opt")
        parse_config_args(args)
        tables_opt.exec_command(args)
    except CustomError as e:
        logger.log_error(str(e), e.status_code)


# Utility functions for the table commands


def parse_config_args(args):
    # Helper function to parse the execution data into a correct json format
    if not args.json:
        return

    # Normalize the content array to a single string without quotes
    normalized_content = " ".join(args.json).strip("\"'")

    if normalized_content.startswith("{") and normalized_content.endswith("}"):
        # Override ' for " to make it a valid JSON
        configuration = json.loads(normalized_content.replace("'", '"'))
    else:
        # Validate that the content is a valid file path
        try:
            with open(normalized_content, "r") as file:
                configuration = json.load(file)
        except Exception as e:
            logger.error(
                f"Invalid JSON content: {normalized_content}. Error: {str(e)}",
                constant.ERROR_NOT_RUNNABLE,
            )

    args.configuration = json.dumps(configuration)
    args.json = None


def add_table_props_to_args(args, command):

    path_type, context = handle_context.get_command_context(args.path, raise_error=True)
    if context["type"] != "onelake":
        raise CustomError(
            "Invalid path. Please provide a valid table path.",
            constant.ERROR_INVALID_PATH,
        )
    args.ws_id = context["workspace_id"]
    args.lakehouse_id = context["item_id"]
    args.item_type = context["item_name"].split(".")[1]
    if command != "schema" and args.item_type != "Lakehouse":
        raise CustomError(
            f"Table operations are only supported in Lakehouses currently.",
            constant.ERROR_INVALID_PATH,
        )
    if command == "schema" and not _is_supported_for_schema(context["item_name"]):
        raise CustomError(
            f"Table operations are only supported in the folloging item types currently: {_get_supported_schema_types()}",
            constant.ERROR_INVALID_PATH,
        )
    args.lakehouse_path = context["item_path"]

    table_path = context["result"]["third_part"].split("/")
    # if len(table_path) != 2 or table_path[0] != "Tables":
    # Check if the path starts with "Tables" and has exactly 2 (Tables/table) or 3 components (Tables/schema/table)
    if len(table_path) < 2 or table_path[0] != "Tables":
        raise CustomError(
            f"Invalid path. Please provide a valid table path.",
            constant.ERROR_INVALID_PATH,
        )
    # args.table_name = table_path[1]
    args.table_name = table_path[-1]


def _is_supported_for_schema(item):
    item_name, item_type = item.split(".", 1)

    return types.FabricItemType(item_type) in _get_supported_schema_types()


def _get_supported_schema_types():
    return [
        types.FabricItemType.SEMANTIC_MODEL,
        types.FabricItemType.LAKEHOUSE,
        types.FabricItemType.WAREHOUSE,
        # types.FabricItemType.MIRRORED_WAREHOUSE, > tested with Snowflake and Azure SQL mirroring, not working
        types.FabricItemType.KQL_DATABASE,
    ]
