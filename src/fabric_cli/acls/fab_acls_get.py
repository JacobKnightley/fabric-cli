import json, re

from fabric_cli import logger, constant
from fabric_cli.context import Context
from fabric_cli.utils import fab_ui as ui
from fabric_cli.utils import fab_itemtype as types
from fabric_cli.utils import fab_mem_store as mem_store
from fabric_cli.utils import fab_json_query as json_query
from fabric_cli.utils import fab_json_storage as json_storage
from fabric_cli.client import fab_api_workspace as api_workspaces
from fabric_cli.client import fab_api_item as api_items
from fabric_cli.client import fab_api_onelake as api_onelake
from fabric_cli.utils.fab_custom_exception import CustomError


def exec_command(args, path_type, context):

    if args.query:
        args.query = " ".join(args.query).strip("\"'")

    context_type_functions = {
        constant.CONTEXT_TYPE_WORKSPACE: lambda: _get_acls_workspace(
            context["workspace_name"], args
        ),
        constant.CONTEXT_TYPE_ITEM: lambda: _get_acls_item(
            context["item_name"], context["workspace_name"], args
        ),
        constant.CONTEXT_TYPE_ONELAKE: lambda: _get_acls_onelake(context, args),
    }

    context_function = context_type_functions.get(context["type"])
    if context_function:
        context_function()
    else:
        raise CustomError("Not supported at root level", constant.ERROR_NOT_SUPPORTED)


def _get_acls_workspace(workspace_name, args):
    args.ws_id = mem_store.get_workspace_id(Context().get_tenant_id(), workspace_name)
    response = api_workspaces.acl_list_from_workspace(args)

    if response.status_code == 200:
        data = json.loads(response.text)
        json_path_response = json_query.search(data["value"], args.query)

    export_path = args.output
    if export_path:
        json_storage.write_to_storage(workspace_name, json_path_response, args)
    else:
        if json_path_response:
            ui.print_grey(json_path_response)


def _get_acls_item(item, workspace_name, args):
    tenant_id = Context().get_tenant_id()

    workspace_id = mem_store.get_workspace_id(tenant_id, workspace_name)
    item_id = mem_store.get_item_id(tenant_id, workspace_id, item)

    args.ws_id = workspace_id
    args.id = item_id
    response = api_items.acl_list_from_item(args)

    if response.status_code == 200:
        data = json.loads(response.text)
        json_path_response = json_query.search(data["accessDetails"], args.query)

    export_path = args.output
    if export_path:
        json_storage.write_to_storage(item, json_path_response, args)
    else:
        if json_path_response:
            ui.print_grey(json_path_response)


def _get_acls_onelake(context, args):
    item = context["item_name"]
    item_name, item_type = item.split(".", 1)

    if types.FabricItemType(item_type) != types.FabricItemType.LAKEHOUSE:
        raise CustomError("Supported only for Lakehouses", constant.ERROR_NOT_SUPPORTED)

    workspace_id = context["workspace_id"]
    item_id = context["item_id"]
    item_name = context["item_name"]

    args.ws_id = workspace_id
    args.id = item_id
    response = api_onelake.acl_list_data_access_roles(args)

    if response.status_code == 200:
        data = json.loads(response.text)
        json_path_response = json_query.search(data["value"], args.query)

    export_path = args.output
    if export_path:
        json_storage.write_to_storage(item_name, json_path_response, args)
    else:
        if json_path_response:
            ui.print_grey(json_path_response)
