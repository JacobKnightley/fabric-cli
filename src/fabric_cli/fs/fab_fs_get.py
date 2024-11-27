import json
import os
from datetime import datetime

from fabric_cli.core.fab_hiearchy import (
    FabricElement,
    Workspace,
    Item,
    OneLakeItem,
)
from fabric_cli.core.fab_types import (
    OneLakeItemType,
    ItemType,
    ITJobMap,
)
from fabric_cli.core import fab_constant
from fabric_cli.client import fab_api_shortcuts as shortcut_api
from fabric_cli.client import fab_api_workspace as workspace_api
from fabric_cli.client import fab_api_item as item_api
from fabric_cli.client import fab_api_onelake as onelake_api
from fabric_cli.client import fab_api_jobs as jobs_api
from fabric_cli.utils import fab_ui as ui
from fabric_cli.utils import fab_util as util
from fabric_cli.utils import fab_json_query as json_query
from fabric_cli.utils import fab_json_storage as json_storage
from fabric_cli.utils import fab_mem_store as mem_store
from fabric_cli.utils import fab_items_util as item_utils
from fabric_cli.utils import fab_util as utils
from fabric_cli.utils.fab_custom_exception import CustomError


def exec_command(args, context: FabricElement):

    args.output = utils.process_nargs(args.output)
    args.query = utils.process_nargs(args.query)

    if isinstance(context, Workspace):
        _get_workspace_definition(context, args)
    elif isinstance(context, Item):
        _get_item(context, args)
    elif isinstance(context, OneLakeItem):
        if context.get_nested_type() == OneLakeItemType.SHORTCUT:
            _get_shortcut(context, args)
        else:
            _get_onelake_resource(context, args)
    else:
        raise CustomError(
            f"Not supported",
            fab_constant.ERROR_NOT_SUPPORTED,
        )


def _get_workspace_definition(workspace: Workspace, args, debug=True):

    args.ws_id = workspace.get_id()

    response = workspace_api.get_workspace(args)

    if response.status_code == 200:
        workspace_def = json.loads(response.text)

        # Add managed private endpoints
        try:
            managed_private_endpoints = workspace_api.get_managed_private_endpoints(
                args
            )
            if managed_private_endpoints.status_code == 200:
                managed_private_endpoints_def = json.loads(
                    managed_private_endpoints.text
                )
                workspace_def["managedPrivateEndpoints"] = (
                    managed_private_endpoints_def["value"]
                )
        except Exception as e:
            pass

        # Add Spark settings
        try:
            spark_settings = workspace_api.get_workspace_spark_settings(args)
            if spark_settings.status_code == 200:
                spark_settings_def = json.loads(spark_settings.text)
                workspace_def["sparkSettings"] = spark_settings_def
        except Exception as e:
            pass

        # Add role assignments
        try:
            acls = workspace_api.acl_list_from_workspace(args)
            if acls.status_code == 200:
                acls_def = json.loads(acls.text)
                workspace_def["roleAssignments"] = acls_def["value"]
        except Exception as e:
            pass

        _query_and_export(workspace_def, args, workspace.get_name(), debug)

    return workspace_def


def _get_item(item: Item, args):

    item_def = item_utils.get_item_definition(item, args)

    # Add connections
    try:
        args.ws_id = item.get_workspace_id()
        args.id = item.get_id()

        connections = item_api.get_item_connections(args)
        connections_def = json.loads(connections.text)
        item_def["connections"] = connections_def["value"]
    except Exception as e:
        pass

    # Add schedules
    try:
        args.item_id = item.get_id()
        args.jobType = item.get_job_type().value

        if args.jobType is not None:
            schedules = jobs_api.list_item_schedules(args)
            if schedules.status_code == 200:
                schedules_def = json.loads(schedules.text)
                item_def["schedules"] = schedules_def["value"]
    except Exception as e:
        pass

    # Environment
    if item.get_item_type() == ItemType.ENVIRONMENT:
        try:
            item_def = _get_environment_metadata(item_def, args)
        except Exception as e:
            pass

    # Mirrored Database
    if item.get_item_type() == ItemType.MIRRORED_DATABASE:
        try:
            item_def = _get_mirroreddb_metadata(item_def, args)
        except Exception as e:
            pass

    _query_and_export(item_def, args, item)

    return item_def


def _get_onelake_resource(context: OneLakeItem, args, debug=True):

    third_part = context.get_local_path()
    workspace_id = context.get_workspace_id()
    item_id = context.get_item_id()

    args.directory = f"{workspace_id}/?recursive=false&resource=filesystem&directory={item_id}/{third_part}&getShortcutMetadata=true"
    response = onelake_api.list_tables_files_recursive(args)

    onelake_def = json.loads(response.text)
    _query_and_export(onelake_def, args, third_part)

    return onelake_def


def _get_shortcut(shortcut: OneLakeItem, args, debug=True):

    args.ws_id = shortcut.get_workspace_id()
    args.id = shortcut.get_item_id()
    args.path, name = os.path.split(shortcut.get_local_path().rstrip("/"))

    # Get rid of the .Shortcut extension
    args.name = util.remove_dotshortcut_from_path_for_onelake(name)

    # Obtain shortcut metadata
    response = shortcut_api.get_shortcut(args)

    shortcut_def = json.loads(response.text)
    _query_and_export(shortcut_def, args, args.name)

    return shortcut_def


# Utils
def _create_get_export_file_name(path):
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    file_name = f"get_{timestamp}"
    return os.path.join(path, file_name)


def _query_and_export(data, args, file_name, debug=True):
    json_path_response = json_query.search(data, args.query, args.verbose)

    export_path = args.output
    if export_path:
        export_path = f"{export_path}/{file_name}"
        file_path = _create_get_export_file_name(export_path)
        ui.print_grey(f"Exporting result to '{file_path}'...")
        json_storage.write_to_storage(file_path, json_path_response)
    else:
        if json_path_response and debug:
            ui.print_grey(json_path_response)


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


def _get_environment_metadata(item_def, args):
    # Fetch libraries for published
    args.ext_uri = "/libraries"
    try:
        env_libraries = item_api.get_item(args, item_uri=True, ext_uri=True)
        if env_libraries.status_code == 200:
            env_libraries_def = json.loads(env_libraries.text)
            item_def.setdefault("published", {})["libraries"] = env_libraries_def
    except Exception as e:
        item_def.setdefault("published", {})["libraries"] = []

    # Fetch libraries for staging
    args.ext_uri = "/staging/libraries"
    try:
        env_libraries_staging = item_api.get_item(args, item_uri=True, ext_uri=True)
        if env_libraries_staging.status_code == 200:
            env_libraries_staging_def = json.loads(env_libraries_staging.text)
            item_def.setdefault("staging", {})["libraries"] = env_libraries_staging_def
    except Exception as e:
        item_def.setdefault("staging", {})["libraries"] = []

    # Fetch sparkComputeSettings for published
    args.ext_uri = "/sparkcompute"
    try:
        env_spark_compute = item_api.get_item(args, item_uri=True, ext_uri=True)
        if env_spark_compute.status_code == 200:
            env_spark_compute_def = json.loads(env_spark_compute.text)
            item_def.setdefault("published", {})[
                "sparkComputeSettings"
            ] = env_spark_compute_def
    except Exception as e:
        item_def.setdefault("published", {})["sparkComputeSettings"] = []

    # Fetch sparkComputeSettings for staging
    args.ext_uri = "/staging/sparkcompute"
    try:
        env_spark_compute_staging = item_api.get_item(args, item_uri=True, ext_uri=True)
        if env_spark_compute_staging.status_code == 200:
            env_spark_compute_staging_def = json.loads(env_spark_compute_staging.text)
            item_def.setdefault("staging", {})[
                "sparkComputeSettings"
            ] = env_spark_compute_staging_def
    except Exception as e:
        item_def.setdefault("staging", {})["sparkComputeSettings"] = []

    return item_def


def _get_mirroreddb_metadata(item_def, args):

    # Fetch status
    args.ext_uri = "/getMirroringStatus"
    try:
        status = item_api.get_item(args, item_uri=True, ext_uri=True)
        if status.status_code == 200:
            status_def = json.loads(status.text)
            item_def["status"] = status_def
    except Exception as e:
        item_def["status"] = []

    # Fetch tablesStatus
    args.ext_uri = "/getTablesMirroringStatus"
    try:
        tables_status = item_api.get_item(args, item_uri=True, ext_uri=True)
        if tables_status.status_code == 200:
            tables_status_def = json.loads(tables_status.text)
            item_def["tablesStatus"] = tables_status_def
    except Exception as e:
        item_def["tablesStatus"] = []

    return item_def
