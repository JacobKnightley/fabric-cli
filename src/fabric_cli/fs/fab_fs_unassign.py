from fabric_cli.core import fab_constant
from fabric_cli.core import fab_state_config as state_config
from fabric_cli.core.fab_hiearchy import (
    FabricElement,
    Tenant,
    Workspace,
    VirtualWorkspace,
    Item,
    VirtualWorkspaceItem,
    OneLakeItem,
    VirtualItemContainer,
    _BaseItem,
)
from fabric_cli.core.fab_types import VirtualWorkspaceItemType
from fabric_cli.utils import fab_ui as ui
from fabric_cli.client import fab_api_workspace as workspace_api
from fabric_cli.utils.fab_custom_exception import CustomError


def exec_command(args, from_context: FabricElement, to_context: FabricElement):
    force_unassign = bool(args.force)
    if isinstance(from_context, VirtualWorkspaceItem):
        _unassign_virtual_ws_item(from_context, to_context, args, force_unassign)


def _unassign_virtual_ws_item(
    virtual_ws_item: VirtualWorkspaceItem, ws: FabricElement, args, force_unassign
):
    """Start the specified virtual workspace item."""
    if virtual_ws_item.get_item_type() == VirtualWorkspaceItemType.CAPACITY:
        if isinstance(ws, Workspace):
            # TODO: Validate if the capacity is assigned to the workspace
            args.ws_id = ws.get_id()
            args.name = virtual_ws_item.get_name()
            if workspace_api.unassign_from_capacity(args, force_unassign):
                ui.print_done(
                    f"Capacity {virtual_ws_item.get_name()} is assigned to {ws.get_name()}"
                )
        else:
            raise CustomError(
                "Cannot unassign capacity in an element different than a workspace"
            )
