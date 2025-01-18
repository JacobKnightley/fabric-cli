import json
import os

from fabric_cli.core.fab_hiearchy import (
    FabricElement,
    Workspace,
    Item,
    OneLakeItem,
    VirtualItem,
    VirtualWorkspaceItem,
)
from fabric_cli.core.fab_types import (
    OneLakeItemType,
    ItemType,
    VirtualItemType,
    VirtualWorkspaceItemType,
)
from fabric_cli.core import fab_constant, fab_logger
from fabric_cli.utils import fab_util as utils
from fabric_cli.utils import fab_ui as utils_ui
from fabric_cli.utils import fab_jmespath as utils_jmespath
from fabric_cli.utils import fab_storage as utils_storage
from fabric_cli.utils import fab_mem_store as utils_mem_store
from fabric_cli.utils.fab_custom_exception import CustomError

from fabric_cli.fs import fab_fs as fs

from fabric_cli.client import fab_api_shortcuts as shortcut_api
from fabric_cli.client import fab_api_workspace as workspace_api
from fabric_cli.client import fab_api_item as item_api
from fabric_cli.client import fab_api_onelake as onelake_api
from fabric_cli.client import fab_api_jobs as jobs_api
from fabric_cli.client import fab_api_sparkpool as sparkpool_api
from fabric_cli.client import (
    fab_api_managedPrivateEndpoint as managed_private_endpoint_api,
)
from fabric_cli.client import fab_api_capacity as capacity_api
from fabric_cli.client import fab_api_domain as domain_api
from fabric_cli.client import fab_api_connection as connection_api
from fabric_cli.client import fab_api_gateway as gateway_api


def exec_command(args, context: FabricElement):

    args.output = utils.process_nargs(args.output)
    args.query = utils.process_nargs(args.query)

    if isinstance(context, Workspace):
        _get_workspace(context, args)
    elif isinstance(context, VirtualWorkspaceItem):
        _get_virtual_ws_item(context, args)
    elif isinstance(context, Item):
        _get_item(context, args)
    elif isinstance(context, VirtualItem):
        _get_virtual_item(context, args)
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


# Workspaces


def _get_workspace(workspace: Workspace, args, debug=True):

    args.ws_id = workspace.get_id()
    response = workspace_api.get_workspace(args)

    if response.status_code == 200:
        workspace_def = json.loads(response.text)

        # Add managed private endpoints
        try:
            managed_private_endpoints = (
                workspace_api.ls_workspace_managed_private_endpoints(args)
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

        _query_and_export(workspace_def, args, workspace.get_full_name(), debug)

        return workspace_def


# Virtual Workspace Items


def _get_virtual_ws_item(virtual_ws_item: VirtualWorkspaceItem, args):
    match virtual_ws_item.get_item_type():
        case VirtualWorkspaceItemType.CAPACITY:
            _get_capacity(virtual_ws_item, args)
        case VirtualWorkspaceItemType.DOMAIN:
            _get_domain(virtual_ws_item, args)
        case VirtualWorkspaceItemType.CONNECTION:
            _get_connection(virtual_ws_item, args)
        case VirtualWorkspaceItemType.GATEWAY:
            _get_gateway(virtual_ws_item, args)
        case _:
            raise CustomError("Not supported")


# Virtual Workspace Items - Capacity


def _get_capacity(virtual_ws_item: VirtualWorkspaceItem, args, debug=True):

    fs._check_fabric_capacity(virtual_ws_item)

    fs._fill_capacity_args(virtual_ws_item, args)
    response = capacity_api.get_capacity(args)

    if response.status_code == 200:
        virtual_ws_item_def = json.loads(response.text)
        virtual_ws_item_def["fabricId"] = virtual_ws_item.get_id()
        _query_and_export(virtual_ws_item_def, args, virtual_ws_item.get_name(), debug)

        return virtual_ws_item_def


def _get_connection(virtual_ws_item: VirtualWorkspaceItem, args, debug=True):
    args.id = virtual_ws_item.get_id()
    response = connection_api.get_connection(args)

    if response.status_code == 200:
        virtual_ws_item_def = json.loads(response.text)
        _query_and_export(virtual_ws_item_def, args, virtual_ws_item.get_name(), debug)

        return virtual_ws_item_def


# Virtual Workspace Items - Domain


def _get_domain(virtual_ws_item: VirtualWorkspaceItem, args, debug=True):
    fab_logger.log_warning("Requires Fabric admin role to view")
    args.name = virtual_ws_item.get_short_name()
    args.id = virtual_ws_item.get_id()
    response = domain_api.get_domain(args)
    if response.status_code == 200:
        virtual_ws_item_def = json.loads(response.text)

        # Add workspaces
        try:
            response = domain_api.list_domain_workspaces(args)
            if response.status_code == 200:
                _assigned_workspaces: list = json.loads(response.text)["value"]
                virtual_ws_item_def["domainWorkspaces"] = _assigned_workspaces
        except Exception as e:
            pass

        _query_and_export(virtual_ws_item_def, args, virtual_ws_item.get_name(), debug)

        return virtual_ws_item_def


def _get_gateway(virtual_ws_item: VirtualWorkspaceItem, args, debug=True):
    args.id = virtual_ws_item.get_id()
    response = gateway_api.get_gateway(args)

    if response.status_code == 200:
        virtual_ws_item_def = json.loads(response.text)
        _query_and_export(virtual_ws_item_def, args, virtual_ws_item.get_name(), debug)

        return virtual_ws_item_def


# Items


def _get_item(item: Item, args, debug=True, decode=True):

    item_def = utils.get_item_with_definition(item, args, decode)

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

    _query_and_export(item_def, args, item.get_full_name(), debug)

    return item_def


# Virtual Items


def _get_virtual_item(virtual_item: VirtualItem, args):

    match virtual_item.get_item_type():
        case VirtualItemType.SPARK_POOL:
            _get_spark_pool(virtual_item, args)
        case VirtualItemType.MANAGED_PRIVATE_ENDPOINT:
            _get_managed_private_endpoint(virtual_item, args)
        case VirtualItemType.EXTERNAL_DATA_SHARE:
            _get_external_data_share(virtual_item, args)
        case _:
            raise CustomError("Not supported")


def _get_spark_pool(virtual_item: VirtualItem, args, debug=True):
    args.ws_id = virtual_item.get_workspace_id()
    args.id = virtual_item.get_id()

    response = sparkpool_api.get_spark_pool(args)
    if response.status_code == 200:
        virtual_item_def = json.loads(response.text)
        _query_and_export(virtual_item_def, args, virtual_item.get_name(), debug)

        return virtual_item_def


def _get_managed_private_endpoint(virtual_item: VirtualItem, args, debug=True):
    args.ws_id = virtual_item.get_workspace_id()
    args.id = virtual_item.get_id()

    response = managed_private_endpoint_api.get_managed_private_endpoint(args)
    if response.status_code == 200:
        virtual_item_def = json.loads(response.text)
        _query_and_export(virtual_item_def, args, virtual_item.get_name(), debug)

        return virtual_item_def


def _get_external_data_share(virtual_item: VirtualItem, args, debug=True):
    ws_items = utils_mem_store.get_workspace_items(virtual_item.get_workspace())
    for item in ws_items:
        if item.get_item_type() in utils.item_types_supporting_external_data_shares():
            _item_external_data_shares = (
                utils_mem_store.get_external_data_shares_for_item(
                    virtual_item.get_workspace(), item
                )
            )
            for _item_external_data_share in _item_external_data_shares:
                if _item_external_data_share.get_id() == virtual_item.get_id():
                    args.item_id = item.get_id()
                    break

    args.ws_id = virtual_item.get_workspace_id()
    args.id = virtual_item.get_id()

    response = item_api.get_item_external_data_share(args)
    if response.status_code == 200:
        virtual_item_def = json.loads(response.text)
        _query_and_export(virtual_item_def, args, virtual_item.get_name(), debug)

        return virtual_item_def


# OneLake - Shortcut, File and Folder


def _get_onelake_resource(context: OneLakeItem, args, debug=True):

    third_part = context.get_local_path()
    workspace_id = context.get_workspace_id()
    item_id = context.get_item_id()

    args.directory = f"{workspace_id}/?recursive=false&resource=filesystem&directory={item_id}/{third_part}&getShortcutMetadata=true"
    response = onelake_api.list_tables_files_recursive(args)

    onelake_def = json.loads(response.text)
    onelake_def.pop("ContinuationToken", None)
    _query_and_export(onelake_def, args, third_part, debug)

    return onelake_def


def _get_shortcut(shortcut: OneLakeItem, args, debug=True):

    args.ws_id = shortcut.get_workspace_id()
    args.id = shortcut.get_item_id()
    args.path, name = os.path.split(shortcut.get_local_path().rstrip("/"))

    # Get rid of the .Shortcut extension
    args.name = utils.remove_dot_suffix(name)

    # Obtain shortcut metadata
    response = shortcut_api.get_shortcut(args)

    shortcut_def = json.loads(response.text)
    _query_and_export(shortcut_def, args, shortcut.get_full_name(), debug)

    return shortcut_def


# Utils
def _query_and_export(data, args, file_name, debug=True):

    json_path_response = utils_jmespath.search(data, args.query, args.verbose)

    if args.output:
        utils_storage.do_output(data=json_path_response, file_name=file_name, args=args)
    elif json_path_response and debug:
        utils_ui.print_grey(json_path_response)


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
