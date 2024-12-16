import json

from fabric_cli.core import fab_constant, fab_logger
from fabric_cli.core.fab_hiearchy import (
    FabricElement,
    Workspace,
    VirtualWorkspaceItem,
)
from fabric_cli.core.fab_types import VirtualWorkspaceItemType
from fabric_cli.utils import fab_ui as utils_ui
from fabric_cli.client import fab_api_workspace as workspace_api
from fabric_cli.client import fab_api_domain as domain_api
from fabric_cli.utils.fab_custom_exception import CustomError


def exec_command(args, from_context: FabricElement, to_context: FabricElement):
    force_unassign = bool(args.force)
    if isinstance(from_context, VirtualWorkspaceItem):
        _unassign_virtual_ws_item(from_context, to_context, args, force_unassign)


# Virtual Workspace Items


def _unassign_virtual_ws_item(virtual_ws_item: VirtualWorkspaceItem, ws: FabricElement, args, force_unassign):
    if virtual_ws_item.get_item_type() == VirtualWorkspaceItemType.CAPACITY:
        _unassign_capacity(virtual_ws_item, ws, args, force_unassign)
    if virtual_ws_item.get_item_type() == VirtualWorkspaceItemType.DOMAIN:
        _unassign_domain(virtual_ws_item, ws, args, force_unassign)


# Virtual Workspace Items - Capacity


def _unassign_capacity(virtual_ws_item: VirtualWorkspaceItem, ws: FabricElement, args, force_unassign):
    if isinstance(ws, Workspace):
                # TODO: Validate if the capacity is assigned to the workspace
                args.ws_id = ws.get_id()
                args.name = virtual_ws_item.get_name()
                if workspace_api.unassign_from_capacity(args, force_unassign):
                    utils_ui.print_done(
                        f"Capacity {virtual_ws_item.get_name()} is unassigned from {ws.get_name()}"
                    )
    else:
        raise CustomError(
            "Cannot unassign capacity in an element different than a workspace",
            fab_constant.ERROR_NOT_SUPPORTED,
        )


# Virtual Workspace Items - Domain


def _unassign_domain(virtual_ws_item: VirtualWorkspaceItem, ws: FabricElement, args, force_unassign):
    fab_logger.log_warning("Requires Fabric admin role to unassign")
    if isinstance(ws, Workspace):
        args.id = virtual_ws_item.get_id()
        args.name = virtual_ws_item.get_name()
        ws_id = ws.get_id()

        # Validate that the WS is assigned to the Domain
        response = domain_api.list_domain_workspaces(args)
        _assigned_workspaces: list = json.loads(response.text)["value"]
        if not ws_id in [ws["id"] for ws in _assigned_workspaces]:
             raise CustomError(
                f"Cannot unassign domain from Workspace {ws_id} because workspace is not assigned to this domain.",
                fab_constant.ERROR_INVALID_INPUT,
        )
        
        payload = json.dumps(
            {
                "workspacesIds": [f"{ws_id}"],
            }
        )
        if domain_api.unassign_from_workspaces(args, payload, force_unassign):
            utils_ui.print_done(
                f"Domain {virtual_ws_item.get_name()} is unassigned from {ws.get_name()}"
            )
    else:
        raise CustomError(
            "Cannot unassign domain in an element different than a workspace",
            fab_constant.ERROR_NOT_SUPPORTED,
        )