import json, os
from datetime import datetime

from fabric_cli import logger, constant
from fabric_cli.context import Context
from fabric_cli.utils import fab_ui as ui
from fabric_cli import logger, constant
from fabric_cli.client import fab_api_shortcuts as shortcut_api
from fabric_cli.client import fab_api_workspace as workspace_api
from fabric_cli.client import fab_api_item as item_api
from fabric_cli.utils import fab_itemtype as types
from fabric_cli.utils import fab_mem_store as mem_store
from fabric_cli.fs import fab_fs_export as fs_export


COMMAND = "get:"


format_mapping = {
    types.FabricItemType.DASHBOARD: "dashboards",
    types.FabricItemType.DATA_PIPELINE: "dataPipelines",
    types.FabricItemType.DATAMART: "datamarts",
    types.FabricItemType.ENVIRONMENT: "environments",
    types.FabricItemType.EVENTHOUSE: "eventhouses",
    types.FabricItemType.EVENTSTREAM: "eventstreams",
    types.FabricItemType.KQL_DASHBOARD: "kqlDashboards",
    types.FabricItemType.KQL_DATABASE: "kqlDatabases",
    types.FabricItemType.KQL_QUERYSET: "kqlQuerysets",
    types.FabricItemType.LAKEHOUSE: "lakehouses",
    types.FabricItemType.ML_EXPERIMENT: "mlExperiments",
    types.FabricItemType.ML_MODEL: "mlModels",
    types.FabricItemType.MIRRORED_WAREHOUSE: "mirroredWarehouses",
    types.FabricItemType.NOTEBOOK: "notebooks",
    types.FabricItemType.PAGINATED_REPORT: "paginatedReports",
    types.FabricItemType.REPORT: "reports",
    types.FabricItemType.SQL_ENDPOINT: "sqlEndpoints",
    types.FabricItemType.SEMANTIC_MODEL: "semanticModels",
    types.FabricItemType.SPARK_JOB_DEFINITION: "sparkJobDefinitions",
    types.FabricItemType.WAREHOUSE: "warehouses",
}


def exec_command(args, path_type, context):

    # If output then ask confirmation
    if args.o:
        if not (args.f or ui.prompt_confirm()):
            logger.log_warning(f"{COMMAND} {constant.WARNING_OPERATION_CANCELLED}")
            return

    if context["type"] == constant.CONTEXT_TYPE_WORKSPACE:
        _get_workspace(context["workspace_name"], args)
    elif context["type"] == constant.CONTEXT_TYPE_ITEM:
        _get_item(context["item_name"], context["workspace_name"], args)
    elif context["type"] == constant.CONTEXT_TYPE_ONELAKE:
        if context["result"] is not None \
            and context["result"]["third_part"] is not None \
            and context["result"]["third_part"].endswith(".Shortcut"):
            _get_shortcut(context["workspace_name"], context["item_name"], context["result"]["third_part"], args)
        else:
            logger.log_warning(f"{COMMAND} Not supported")



def _get_workspace(workspace_name, args, debug=True):
    """Get workspace metadata, including properties and value with jsonPath"""
    tenant_id = Context().get_tenant_id()
    workspace_id = mem_store.get_workspace_id(tenant_id, workspace_name)
    args.ws_id = workspace_id

    # Obtain workspace metadata
    # TODO obtain more metadata
    response = workspace_api.get_workspace(args)

    if response.status_code == 200:
        workspace_def = json.loads(response.text)

    json_path_response = _get_json_response(workspace_def, args.p, args.v)

    # Export in case of -o
    export_path = args.o
    if export_path:
        _get_output_local(workspace_name, json_path_response, args)
    else:
        if json_path_response:
            if debug:
                ui.print_grey(json_path_response)

    return workspace_def, workspace_id


def _get_item(item, workspace_name, args):
    item_def, item_id, workspace_id = _get_item_with_metadata(
        item, workspace_name, args
    )

    json_path_response = _get_json_response(item_def, args.p, args.v)

    # Export in case of -o
    export_path = args.o
    if export_path:
        _get_output_local(item, json_path_response, args)
    else:
        if json_path_response:
            ui.print_grey(json_path_response)


def _get_shortcut(workspace_name, item, shortcut_full_path, args, debug=True):
    tenant_id = Context().get_tenant_id()

    args.ws_id = mem_store.get_workspace_id(tenant_id, workspace_name)
    args.id = mem_store.get_item_id(tenant_id, args.ws_id, item)
    args.path, name = os.path.split(shortcut_full_path.rstrip('/'))
    
    # Get rid of the .Shortcut extension
    args.name, _ = name.split(".", 1)
    
    response = None
    try:
        # Obtain shortcut metadata
        response = shortcut_api.get_shortcut(args)
    except Exception as e:
        logger.log_error(f"{COMMAND} {e}")

    if response and response.status_code == 200:
        shortcut_def = json.loads(response.text)
    else:
        logger.log_warning(f"{COMMAND} Failed to get shortcut metadata")
        return

    json_path_response = _get_json_response(shortcut_def, args.p, args.v)

    # Export in case of -o
    export_path = args.o
    if export_path:
        _get_output_local(args.name, args.p)
    else:
        if json_path_response and debug:
            ui.print_grey(json_path_response)

    return shortcut_def

# Utils
def _get_item_with_metadata(item, workspace_name, args, decode=True):
    """Get item metadata, including properties and value with jsonPath"""
    args.f = True
    item_name, item_type = item.split(".", 1)
    tenant_id = Context().get_tenant_id()

    workspace_id = mem_store.get_workspace_id(tenant_id, workspace_name)
    item_id = mem_store.get_item_id(tenant_id, workspace_id, item)

    args.ws_id = workspace_id
    args.id = item_id

    if fs_export._is_supported_for_import_export(item):
        # Obtain item + definition
        item_def = fs_export._export_item(
            item, workspace_name, args, do_export=False, decode=decode
        )
    else:
        # Reduce API complexity for some items, custom template
        # TODO implement Environment, Lakehouse

        # Obtain item
        args.item_uri = format_mapping.get(types.FabricItemType(item_type), "items")

        response = item_api.get_item(args, item_uri=True)
        item_def = json.loads(response.text)

    return item_def, item_id, workspace_id


def _get_json_response(definition, json_path, verbose):
    if not json_path:
        max_depth = float("inf") if verbose else 4
        paths = _get_json_paths(definition, max_depth=max_depth)
        for path in paths:
            ui.print_grey(path)
    else:
        return _get_value_by_json_path(definition, json_path)
    return None


def _get_json_paths(json_obj, current_path="", depth=0, max_depth=4):
    paths = []

    if isinstance(json_obj, dict):
        # If the current object is a dictionary, traverse its keys
        for key, value in json_obj.items():
            new_path = f"{current_path}.{key}" if current_path else key
            if depth < max_depth:
                paths.extend(_get_json_paths(value, new_path, depth + 1, max_depth))
            else:
                # If we've reached max depth, only add the path
                paths.append(new_path)

    elif isinstance(json_obj, list):
        # If the current object is a list, traverse its items
        for idx, value in enumerate(json_obj):
            new_path = f"{current_path}[{idx}]"
            if depth < max_depth:
                paths.extend(_get_json_paths(value, new_path, depth + 1, max_depth))
            else:
                # If we've reached max depth, only add the path
                paths.append(new_path)

    else:
        # If it's neither a dictionary nor a list, it's a leaf node (a scalar value)
        paths.append(current_path)

    return paths


def _get_value_by_json_path(json_obj, json_path):
    try:
        # Check if the path is just "."
        if json_path == ".":
            return json.dumps(json_obj, indent=2)  # Return the whole JSON object

        # Split the json_path into components
        keys = json_path.split(".")

        # Traverse the JSON structure following the json_path
        value = json_obj
        for key in keys:
            # Handle array indices (e.g., items[0])
            if "[" in key and "]" in key:
                key_name = key[: key.index("[")]
                index = int(key[key.index("[") + 1 : key.index("]")])
                value = value[key_name][index]
            else:
                # Perform case-insensitive lookup
                key_lower = key.lower()
                value = next(
                    (v for k, v in value.items() if k.lower() == key_lower), None
                )
                if value is None:
                    raise KeyError(f"Key '{key}' not found in JSON object.")

        # Ensure that we convert the output to a JSON string if it's not a string already
        if isinstance(value, dict) or isinstance(value, list):
            value = json.dumps(value, indent=2)  # Pretty-print JSON

        return value

    except Exception as e:
        logger.log_warning(f"{COMMAND} {e}")


def _get_output_local(resource, json_path_response, args):
    if not _is_valid_json(json_path_response):
        logger.log_warning(f"{COMMAND} Not a valid json to export")
        return

    export_path = args.o
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    file_name = f"get_{timestamp}.json"

    export_path = f"{export_path}/{resource}"
    ui.print_grey(f"Exporting result to {export_path}/{file_name}...")

    file_path = os.path.join(export_path, file_name)

    # Create the directory for the file if it doesn't exist
    file_dir = os.path.dirname(file_path)
    if not os.path.exists(file_dir):
        os.makedirs(file_dir)

    json_path_response = json.loads(json_path_response)
    with open(file_path, "w") as f:
        json.dump(json_path_response, f, indent=4)

    ui.print_done(f"{COMMAND} '{resource}' exported")


def _clean_and_format_json(json_obj):
    """
    Cleans a JSON object by converting JSON strings within it into proper JSON objects,
    and then formats the result as a well-indented JSON string.
    """

    # Use a recursive function to convert all JSON-like strings to proper JSON objects
    def recursively_clean(value):
        if isinstance(value, str):
            try:
                # Try to load the string as JSON if it is a valid JSON string
                return json.loads(value)
            except (json.JSONDecodeError, TypeError):
                # If it's not valid JSON, return the original string
                return value
        elif isinstance(value, dict):
            return {k: recursively_clean(v) for k, v in value.items()}
        elif isinstance(value, list):
            return [recursively_clean(v) for v in value]
        else:
            return value

    # Clean the JSON object
    cleaned_json = recursively_clean(json_obj)

    # Return the final formatted JSON string using json.dumps with indentation
    return json.dumps(cleaned_json, indent=2)


def _is_valid_json(json_string):
    try:
        json.loads(json_string)
        return True
    except ValueError:
        return False
