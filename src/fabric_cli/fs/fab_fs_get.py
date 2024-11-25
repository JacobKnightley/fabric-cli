import json, os
from datetime import datetime

from fabric_cli import logger, constant
from fabric_cli.commands import Command
from fabric_cli.context import Context
from fabric_cli.context import ItemType
from fabric_cli.utils import fab_ui as ui
from fabric_cli import logger, constant
from fabric_cli.client import fab_api_shortcuts as shortcut_api
from fabric_cli.client import fab_api_workspace as workspace_api
from fabric_cli.client import fab_api_item as item_api
from fabric_cli.client import fab_api_onelake as onelake_api
from fabric_cli.client import fab_api_jobs as jobs_api
from fabric_cli.utils import fab_json_query as json_query
from fabric_cli.utils import fab_json_storage as json_storage
from fabric_cli.utils import fab_mem_store as mem_store
from fabric_cli.utils import fab_items_util as item_utils
from fabric_cli.utils import fab_itemtype as types
from fabric_cli.utils import fab_util as utils
from fabric_cli.utils.fab_custom_exception import CustomError




def exec_command(args, path_type, context):

    args.output = utils.process_nargs(args.output)
    args.query = utils.process_nargs(args.query)

    context_type_functions = {
        constant.CONTEXT_TYPE_WORKSPACE: lambda: _get_workspace(
            context["workspace_name"], args
        ),
        constant.CONTEXT_TYPE_ITEM: lambda: _get_item(
            context["item_name"], context["workspace_name"], args
        ),
        constant.CONTEXT_TYPE_ONELAKE: lambda: _get_onelake(context, args),
    }

    context_function = context_type_functions.get(context["type"])
    if context_function:
        context_function()
    else:
        raise CustomError("Not supported")


def _get_workspace(workspace_name, args, debug=True):

    tenant_id = Context().get_tenant_id()
    workspace_id = mem_store.get_workspace_id(tenant_id, workspace_name)
    args.ws_id = workspace_id

    response = workspace_api.get_workspace(args)

    if response.status_code == 200:
        workspace_def = json.loads(response.text)

        # Add managed private endpoints
        managed_private_endpoints = workspace_api.get_managed_private_endpoints(args)
        if managed_private_endpoints.status_code == 200:
            managed_private_endpoints_def = json.loads(managed_private_endpoints.text)
            workspace_def["managedPrivateEndpoints"] = managed_private_endpoints_def[
                "value"
            ]

        # Add Spark settings
        spark_settings = workspace_api.get_workspace_spark_settings(args)
        if spark_settings.status_code == 200:
            spark_settings_def = json.loads(spark_settings.text)
            workspace_def["sparkSettings"] = spark_settings_def

        # Add role assignments
        acls = workspace_api.acl_list_from_workspace(args)
        if acls.status_code == 200:
            acls_def = json.loads(acls.text)
            workspace_def["roleAssignments"] = acls_def["value"]

        _query_and_export(workspace_def, args, workspace_name, debug)

        return workspace_def, workspace_id


def _get_item(item, workspace_name, args):

    item_def, item_id, workspace_id = item_utils.get_item_with_metadata(
        item, workspace_name, args
    )
    item_name, item_type = item.split(".", 1)

    # Add connections
    args.ws_id = workspace_id
    args.id = item_id

    connections = item_api.get_item_connections(args)
    connections_def = json.loads(connections.text)
    item_def["connections"] = connections_def["value"]

    # Add schedules
    args.item_id = item_id
    args.jobType = _get_job_type(item_type)

    if args.jobType is not None:
        schedules = jobs_api.list_item_schedules(args)
        if schedules.status_code == 200:
            schedules_def = json.loads(schedules.text)
            item_def["schedules"] = schedules_def["value"]

    # Environment
    if types.FabricItemType.ENVIRONMENT == types.FabricItemType(item_type):
        item_def = _get_environment_metadata(item_def, args)

    # Mirrored Database
    if types.FabricItemType.MIRRORED_DATABASE == types.FabricItemType(item_type):
        item_def = _get_mirroreddb_metadata(item_def, args)

    _query_and_export(item_def, args, item)

    return item_def


def _get_onelake(context, args):

    if (
        context["result"] is not None
        and context["result"]["third_part"] is not None
        and context["result"]["third_part"].endswith(".Shortcut")
    ):
        _get_shortcut(
            context["workspace_name"],
            context["item_name"],
            context["result"]["third_part"],
            args,
        )
    else:
        _get_onelake_resource(
            context["workspace_name"],
            context["item_name"],
            context["result"]["third_part"],
            args,
        )


def _get_onelake_resource(workspace_name, item, third_part, args, debug=True):

    tenant_id = Context().get_tenant_id()
    workspace_id = mem_store.get_workspace_id(tenant_id, workspace_name)
    item_id = mem_store.get_item_id(tenant_id, workspace_id, item)

    args.directory = f"{workspace_id}/?recursive=false&resource=filesystem&directory={item_id}/{third_part}&getShortcutMetadata=true"
    response = onelake_api.list_tables_files_recursive(args)

    onelake_def = json.loads(response.text)
    _query_and_export(onelake_def, args, third_part)

    return onelake_def


def _get_shortcut(workspace_name, item, shortcut_full_path, args, debug=True):

    tenant_id = Context().get_tenant_id()

    args.ws_id = mem_store.get_workspace_id(tenant_id, workspace_name)
    args.id = mem_store.get_item_id(tenant_id, args.ws_id, item)
    args.path, name = os.path.split(shortcut_full_path.rstrip("/"))

    # Get rid of the .Shortcut extension
    args.name, _ = name.split(".", 1)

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


job_type_mapping = {
    ItemType.SPARK_JOB_DEFINITION: "sparkjob",  #  {"commandLineArguments": "--param1 TEST --param2 1234"}
    ItemType.NOTEBOOK: "RunNotebook",  # { "parameters": {"param1": {"value": "FullPipeline", "type": "string"}, "param2": { "value": 2, "type": "int" } }}
    ItemType.DATA_PIPELINE: "Pipeline",  # {"parameters": { "param1": "FullPipeline", "param2": 2 }}
    # ItemType.LAKEHOUSE: "TableMaintenance",  # {"tableName": "orders", "optimizeSettings": {"vOrder": true, "zOrderBy": ["account_id"]}, "vacuumSettings": {"retentionPeriod": "7.01:00:00"}}
}


def _get_job_type_mapping(item_type):
    if item_type in job_type_mapping:
        return job_type_mapping[item_type]
    else:
        return None


def _get_job_type(item_type):
    match item_type.lower():
        case "notebook":
            item_type = ItemType.NOTEBOOK
        case "sparkjobdefinition":
            item_type = ItemType.SPARK_JOB_DEFINITION
        case "datapipeline":
            item_type = ItemType.DATA_PIPELINE

    return _get_job_type_mapping(item_type)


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
