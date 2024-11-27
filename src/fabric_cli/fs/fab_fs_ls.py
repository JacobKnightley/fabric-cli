import json
import json

from fabric_cli.core.fab_hiearchy import (
    FabricElement,
    Tenant,
    Workspace,
    VirtualWorkspace,
    Item,
    VirtualWorkspaceItem,
    OneLakeItem,
)
from fabric_cli.core.fab_types import VirtualWorkspaceType
from fabric_cli.utils import fab_util as util
from fabric_cli.utils import fab_ui as ui
from fabric_cli.utils import fab_mem_store as mem_store
from fabric_cli.client import fab_api_onelake as onelake_api
from fabric_cli.client import fab_api_capacity as capacity_api
from fabric_cli.client import fab_api_workspace as workspace_api
from fabric_cli.core.fab_commands import Command
from fabric_cli.utils.fab_custom_exception import CustomError


def exec_command(args, context: FabricElement):

    if isinstance(context, Tenant):
        _ls_workspaces(context, args)
    elif isinstance(context, VirtualWorkspace):
        _ls_virtual_workspace(context, args)
    elif isinstance(context, Workspace):
        _ls_workspace_items(context, args)
    elif isinstance(context, Item):
        _ls_item_folders(context, args)
    elif isinstance(context, OneLakeItem):
        _ls_onelake(context, args)


def _ls_workspaces(tenant: Tenant, args):
    show_details = bool(args.long)
    show_all = bool(args.all)
    workspaces = mem_store.get_workspaces(tenant)

    if workspaces:
        sorted_workspaces = _get_sorted_workspaces(workspaces)

        if show_details:
            capacities, workspaces_details = _get_capacities_and_workspaces(args)
            sorted_workspaces = _enrich_workspaces_with_details(
                sorted_workspaces, workspaces_details, capacities
            )
            # for vws in [{"name": x.value} for x in VirtualWorkspaceType]:
            #    sorted_workspaces.append(vws)

        columns = (
            ["name", "id", "capacityName", "capacityId", "capacityRegion"]
            if show_details
            else ["name"]
        )
        ui.print_entries_unix_style(sorted_workspaces, columns, header=show_details)

    if show_all:
        ui.print_grey("------------------------------")
        sorted_vws = sorted(VirtualWorkspaceType, key=lambda vws: vws.value)
        for vws in sorted_vws:
            ui.print_grey(vws.value)


def _ls_virtual_workspace(virtual_workspace: VirtualWorkspace, args):
    show_details = bool(args.long)
    match virtual_workspace.get_vws_type():
        case VirtualWorkspaceType.CAPACITY:
            _ls_capacities(virtual_workspace, args, show_details)
        case _:
            ui.print_grey("Not Supported")


def _ls_capacities(vws: VirtualWorkspace, args, show_details):
    capacities = mem_store.get_capacities(vws.get_tenant())
    sorted_capacities = _get_sorted_vwitems(capacities)

    if show_details:
        capacities = capacity_api.list_capacities(args)
        if capacities.status_code in {200, 201}:
            capacities = json.loads(capacities.text)["value"]
            for capacity in sorted_capacities:
                capacity_details: dict[str, str] = next(
                    (c for c in capacities if c["id"] == capacity["id"]), {}
                )
                capacity["sku"] = capacity_details.get("sku", "Unknown")
                capacity["region"] = capacity_details.get("region", "Unknown")
                capacity["state"] = capacity_details.get("state", "Unknown")

    columns = ["id", "name", "sku", "region", "state"] if show_details else ["name"]
    ui.print_entries_unix_style(sorted_capacities, columns, header=show_details)


def _ls_workspace_items(workspace: Workspace, args):
    show_details = bool(args.long)

    ws_items: list[Item] = mem_store.get_workspace_items(workspace)

    if ws_items:
        sorted_items = sorted(
            [{"name": item.get_name(), "id": item.get_id()} for item in ws_items],
            key=lambda item: item["name"],
        )

        columns = ["name", "id"] if show_details else ["name"]
        ui.print_entries_unix_style(sorted_items, columns, header=show_details)


def _ls_item_folders(item: Item, args):

    show_details = bool(args.long)

    args.directory = item.get_path_id().strip("/")
    response = onelake_api.list_tables_files(args)

    if response.status_code in (200, 201):
        response_data = json.loads(response.text)
        paths = response_data.get("paths", [])

        for entry in paths:
            entry["name"] = (
                entry["name"].split("/")[1] if "/" in entry["name"] else entry["name"]
            )

        columns = ["permissions", "lastModified", "name"] if show_details else ["name"]
        ui.print_entries_unix_style(paths, columns, header=show_details)


def _ls_onelake(onelake: OneLakeItem, args):

    show_details = bool(args.long)

    local_path = util.remove_dotshortcut_from_path_for_onelake(onelake.get_local_path())
    workspace_id = onelake.get_workspace_id()
    item_id = onelake.get_item_id()

    args.directory = f"{workspace_id}/?recursive=false&resource=filesystem&directory={item_id}/{local_path}&getShortcutMetadata=true"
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
                    _update_entry_name_and_type(entry, local_path)

                columns = (
                    ["permissions", "lastModified", "name", "type"]
                    if show_details
                    else ["name"]
                )
                ui.print_entries_unix_style(paths, columns, header=show_details)
            else:
                ui.print_grey("[]")


def _get_sorted_workspaces(workspaces: list[Workspace]) -> list[dict[str, str]]:
    sorted_workspaces = [
        {"name": ws.get_name(), "id": ws.get_id()} for ws in workspaces
    ]
    return sorted(sorted_workspaces, key=lambda item: item["name"])


def _get_capacities_and_workspaces(args):
    capacities_response = capacity_api.list_capacities(args)
    capacities = {c["id"]: c for c in json.loads(capacities_response.text)["value"]}

    workspaces_response = workspace_api.list_workspaces(args)
    workspaces = {w["id"]: w for w in json.loads(workspaces_response.text)["value"]}

    return capacities, workspaces


def _enrich_workspaces_with_details(
    sorted_workspaces, workspaces_dict, capacities
) -> list[dict[str, str]]:
    for workspace in sorted_workspaces:
        workspace_details = workspaces_dict.get(workspace["id"])
        if workspace_details:
            capacity_id = workspace_details.get("capacityId")
            workspace["capacityId"] = capacity_id
            capacity_details = capacities.get(capacity_id, {})
            workspace["capacityName"] = capacity_details.get("displayName", "N/A")
            workspace["capacityRegion"] = capacity_details.get("region", "Unknown")
    return sorted_workspaces


def _update_entry_name_and_type(entry, local_path):
    original_name = entry["name"].split(f"/{local_path}")[-1]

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


def _get_sorted_vwitems(items: list[VirtualWorkspaceItem]):
    sorted_items = [{"name": cp.get_name(), "id": cp.get_id()} for cp in items]
    return sorted(sorted_items, key=lambda item: item["name"])
