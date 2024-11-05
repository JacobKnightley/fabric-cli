import json

from fabric_cli import logger, constant
from fabric_cli.fs import fab_fs as fs
from fabric_cli.utils import fab_ui as ui
from fabric_cli.utils import fab_itemtype as types
from fabric_cli.utils import fab_mem_store as mem_store
from fabric_cli.context import Context
from fabric_cli.client import fab_api_onelake as onelake_api


COMMAND = f"{ui.get_os_specific_command('ls')}:"


def exec_command(args, path_type, context):
    if context["type"] == constant.CONTEXT_TYPE_TENANT:
        _ls_workspaces(args)
    elif context["type"] == constant.CONTEXT_TYPE_WORKSPACE:
        _ls_workspace_items(context["workspace_name"], args)
    elif context["type"] == constant.CONTEXT_TYPE_ITEM:
        _ls_item_folders(context["item_name"], context["workspace_name"], args)
    elif context["type"] == constant.CONTEXT_TYPE_ONELAKE:
        _ls_onelake(context["result"], context, args)


def _ls_workspaces(args):
    """Fetch and display a sorted list of workspaces for the current tenant, optionally showing details."""
    try:
        workspaces = mem_store.get_workspaces(Context().get_tenant_id())
        show_details = bool(args.l)

        if workspaces:
            sorted_workspaces = []
            for (
                workspace_id,
                compound_name,
            ) in workspaces:
                sorted_workspaces.append(
                    {"compound_name": compound_name, "id": workspace_id}
                )

            sorted_workspaces = sorted(
                sorted_workspaces, key=lambda item: item["compound_name"]
            )
            columns = ["compound_name", "id"] if show_details else ["compound_name"]

            ui.print_entries_unix_style(sorted_workspaces, columns)
    except Exception as e:
        logger.log_error(f"{COMMAND} {e}")


def _ls_workspace_items(workspace_name, args):
    """Fetch and display sorted items in a specified workspace, optionally showing details."""
    try:
        show_details = bool(args.l)
        tenant_id = Context().get_tenant_id()

        workspace_id = mem_store.get_workspace_id(tenant_id, workspace_name)
        ws_items = mem_store.get_workspace_items(tenant_id, workspace_id)

        if ws_items:
            sorted_items = []
            for (
                item_id,
                compound_name,
            ) in ws_items:
                sorted_items.append({"compound_name": compound_name, "id": item_id})

            sorted_items = sorted(sorted_items, key=lambda item: item["compound_name"])
            columns = ["compound_name", "id"] if show_details else ["compound_name"]

            ui.print_entries_unix_style(sorted_items, columns)
    except Exception as e:
        logger.log_error(f"{COMMAND} '{workspace_name}' {constant.ERROR_NOT_FOUND}")


def _ls_item_folders(item_name, workspace_name, args):
    """Fetch and display folders for a specified item in Onelake, optionally showing details."""

    if not _is_supported_for_onelake(item_name):
        logger.log_warning(f"{COMMAND} {constant.WARNING_INVALID_LS_ONELAKE}")
        return

    show_details = bool(args.l)
    tenant_id = Context().get_tenant_id()

    # Moved to GUIDs since there is a bug with friendly names (sent email)
    workspace_id = mem_store.get_workspace_id(tenant_id, workspace_name)
    item_id = mem_store.get_item_id(tenant_id, workspace_id, item_name)

    args.directory = f"{workspace_id}/{item_id}"

    try:

        response = onelake_api.list_tables_files(args)

        if response.status_code in (200, 201):
            response_data = json.loads(response.text)
            paths = response_data.get("paths", [])

            for entry in paths:
                entry["simple_name"] = (
                    entry["name"].split("/")[1]
                    if "/" in entry["name"]
                    else entry["name"]
                )

            # Select columns based on the 'show_details' flag
            columns = (
                ["permissions", "lastModified", "simple_name"]
                if show_details
                else ["simple_name"]
            )
            ui.print_entries_unix_style(paths, columns)

    except Exception as e:
        ui.print_error(f"{COMMAND} {e}")


# TODO implement -l with show_details below
def _ls_onelake(result, context, args):
    """Lists files, folders, tables, shortcuts in OneLake."""

    item = context["item_name"]

    if not _is_supported_for_onelake(item):
        logger.log_warning(f"{COMMAND} {constant.WARNING_INVALID_LS_ONELAKE}")
        return

    tenant_id = Context().get_tenant_id()
    workspace_name = context["workspace_name"]
    third_part = result["third_part"]
    # show_details = bool(args.l)

    third_part = fs.remove_dotshortcut_from_path_for_onelake(third_part)
    workspace_id = mem_store.get_workspace_id(tenant_id, workspace_name)
    item_id = mem_store.get_item_id(tenant_id, workspace_id, item)

    args.directory = f"{workspace_id}/?recursive=false&resource=filesystem&directory={item_id}/{third_part}&getShortcutMetadata=true"

    try:
        response = onelake_api.list_tables_files_recursive(args)

        if response.status_code in {200, 201}:

            for path in response.json().get("paths", []):
                part = path["name"].split(f"/{third_part}")[-1]

                # if third_part.startswith(("Tables", "Shortcut")):
                #     # Only print if it's a shortcut or table-related path
                #     if path.get("isShortcut") and "_delta_log" not in path["name"]:
                #         ui.print_grey(f"{part}.Shortcut")
                #     elif path.get("isDirectory") and "_delta_log" not in path["name"]:
                #         ui.print_grey(part)
                # else:
                if path.get("isShortcut"):
                    ui.print_grey(f"{part}.Shortcut")
                elif path.get("isDirectory"):
                    ui.print_grey(part)
                else:
                    ui.print(part)
    except Exception as e:
        ui.print_error(f"{COMMAND} {constant.ERROR_INVALID_PATH}")


# Utils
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
