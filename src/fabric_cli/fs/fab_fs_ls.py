import json, re

from fabric_cli import logger, constant
from fabric_cli.fs import fab_fs as fs
from fabric_cli.utils import fab_ui as ui
from fabric_cli.utils import fab_itemtype as types
from fabric_cli.utils import fab_mem_store as mem_store
from fabric_cli.context import Context
from fabric_cli.client import fab_api_onelake as onelake_api
from fabric_cli.client import fab_api_capacity as capacity_api
from fabric_cli.client import fab_api_workspace as workspace_api
from fabric_cli.client import fab_api_tables as tables_api


COMMAND = f"{ui.get_os_specific_command('ls')}:"


def exec_command(args, path_type, context):

    context_type_functions = {
        constant.CONTEXT_TYPE_TENANT: lambda: _ls_workspaces(args),
        constant.CONTEXT_TYPE_WORKSPACE: lambda: _ls_workspace_items(
            context["workspace_name"], args
        ),
        constant.CONTEXT_TYPE_ITEM: lambda: _ls_item_folders(
            context["item_name"], context["workspace_name"], args
        ),
        constant.CONTEXT_TYPE_ONELAKE: lambda: _ls_onelake(
            context["result"], context, args
        ),
    }

    context_function = context_type_functions.get(context["type"])
    if context_function:
        context_function()


def _ls_workspaces(args):

    try:
        show_details = bool(args.l)
        workspaces = mem_store.get_workspaces(Context().get_tenant_id())

        if workspaces:
            sorted_workspaces = _get_sorted_workspaces(workspaces)

            if show_details:
                capacities, workspaces_details = _get_capacities_and_workspaces(args)
                sorted_workspaces = _enrich_workspaces_with_details(
                    sorted_workspaces, workspaces_details, capacities
                )

            columns = (
                ["name", "id", "capacityName", "capacityId", "capacityRegion"]
                if show_details
                else ["name"]
            )
            ui.print_entries_unix_style(sorted_workspaces, columns, header=show_details)
    except Exception as e:
        logger.log_error(f"{COMMAND} {e}")


def _ls_workspace_items(workspace_name, args):

    try:
        show_details = bool(args.l)
        tenant_id = Context().get_tenant_id()

        workspace_id = mem_store.get_workspace_id(tenant_id, workspace_name)
        ws_items = mem_store.get_workspace_items(tenant_id, workspace_id)

        if ws_items:
            sorted_items = sorted(
                [{"name": name, "id": item_id} for item_id, name in ws_items],
                key=lambda item: item["name"],
            )

            columns = ["name", "id"] if show_details else ["name"]
            ui.print_entries_unix_style(sorted_items, columns, header=show_details)
    except Exception as e:
        logger.log_error(f"{COMMAND} {e}")


def _ls_item_folders(item_name, workspace_name, args):

    if not _is_supported_for_onelake(item_name):
        logger.log_warning(f"{COMMAND} {constant.WARNING_INVALID_LS_ONELAKE}")
        return

    try:
        show_details = bool(args.l)
        tenant_id = Context().get_tenant_id()

        workspace_id = mem_store.get_workspace_id(tenant_id, workspace_name)
        item_id = mem_store.get_item_id(tenant_id, workspace_id, item_name)

        args.directory = f"{workspace_id}/{item_id}"
        response = onelake_api.list_tables_files(args)

        if response.status_code in (200, 201):
            response_data = json.loads(response.text)
            paths = response_data.get("paths", [])

            for entry in paths:
                entry["name"] = (
                    entry["name"].split("/")[1]
                    if "/" in entry["name"]
                    else entry["name"]
                )

            columns = (
                ["permissions", "lastModified", "name"] if show_details else ["name"]
            )
            ui.print_entries_unix_style(paths, columns, header=show_details)
    except Exception as e:
        logger.log_error(f"{COMMAND} {e}")


def _ls_onelake(result, context, args):

    item = context["item_name"]
    if not _is_supported_for_onelake(item):
        logger.log_warning(f"{COMMAND} {constant.WARNING_INVALID_LS_ONELAKE}")
        return

    try:
        show_details = bool(args.l)
        tenant_id = Context().get_tenant_id()
        workspace_name = context["workspace_name"]
        third_part = result["third_part"]

        third_part = fs.remove_dotshortcut_from_path_for_onelake(third_part)
        workspace_id = mem_store.get_workspace_id(tenant_id, workspace_name)
        item_id = mem_store.get_item_id(tenant_id, workspace_id, item)

        args.directory = f"{workspace_id}/?recursive=false&resource=filesystem&directory={item_id}/{third_part}&getShortcutMetadata=true"
        response = onelake_api.list_tables_files_recursive(args)

        # TODO for Lakehouse call the list Tables and double check and add "format e.g. Delta + table_type Managed or External"
        # item_name, item_type = item.split(".", 1)
        # if types.FabricItemType.LAKEHOUSE == types.FabricItemType(
        #     item_type
        # ) and re.search(r"Tables/?$", third_part):
        #     args.ws_id = workspace_id
        #     args.lakehouse_id = item_id
        #     response_tables = tables_api.list_tables(args)

        if response.status_code in {200, 201}:
            if response.text:
                response_data = json.loads(response.text)
                paths = response_data.get("paths", [])

                if paths:
                    for entry in paths:
                        _update_entry_name_and_type(entry, third_part)

                    columns = (
                        ["permissions", "lastModified", "name", "type"]
                        if show_details
                        else ["name"]
                    )
                    ui.print_entries_unix_style(paths, columns, header=show_details)
                else:
                    ui.print_grey("[]")

    except Exception as e:
        logger.log_error(f"{COMMAND} {e}")


# Utils
# TODO [J] move to Hierarchy refactor
def _is_supported_for_onelake(item):
    item_name, item_type = item.split(".", 1)

    supported_types = {
        types.FabricItemType.LAKEHOUSE,
        types.FabricItemType.SPARK_JOB_DEFINITION,
        types.FabricItemType.WAREHOUSE,
        types.FabricItemType.KQL_DATABASE,
        types.FabricItemType.MIRRORED_WAREHOUSE,
        types.FabricItemType.SEMANTIC_MODEL,
    }

    return types.FabricItemType(item_type) in supported_types


def _get_sorted_workspaces(workspaces):
    sorted_workspaces = [{"name": name, "id": id_} for id_, name in workspaces]
    return sorted(sorted_workspaces, key=lambda item: item["name"])


def _get_capacities_and_workspaces(args):
    capacities_response = capacity_api.list_capacities(args)
    capacities = {c["id"]: c for c in json.loads(capacities_response.text)["value"]}

    workspaces_response = workspace_api.list_workspaces(args)
    workspaces = {w["id"]: w for w in json.loads(workspaces_response.text)["value"]}

    return capacities, workspaces


def _enrich_workspaces_with_details(sorted_workspaces, workspaces_dict, capacities):
    for workspace in sorted_workspaces:
        workspace_details = workspaces_dict.get(workspace["id"])
        if workspace_details:
            capacity_id = workspace_details.get("capacityId")
            workspace["capacityId"] = capacity_id
            capacity_details = capacities.get(capacity_id, {})
            workspace["capacityName"] = capacity_details.get("displayName", "N/A")
            workspace["capacityRegion"] = capacity_details.get("region", "Unknown")
    return sorted_workspaces


def _update_entry_name_and_type(entry, third_part):
    original_name = entry["name"].split(f"/{third_part}")[-1]

    if entry.get("isShortcut"):
        entry["name"] = f"{original_name}.Shortcut"
        entry["type"] = "Shortcut"
    elif "Tables" in entry["name"]:
        entry["name"] = original_name
        entry["type"] = "Table"
    elif entry.get("isDirectory"):
        entry["name"] = original_name
        entry["type"] = "Directory"
    else:
        entry["name"] = original_name
        entry["type"] = "File"
