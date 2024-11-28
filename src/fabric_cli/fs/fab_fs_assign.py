import json

from fabric_cli.core import fab_constant
from fabric_cli.core.fab_hiearchy import (
    FabricElement,
    Workspace,
    VirtualWorkspaceItem,
)
from fabric_cli.core.fab_types import VirtualWorkspaceItemType
from fabric_cli.utils import fab_ui as utils_ui
from fabric_cli.utils.fab_custom_exception import CustomError

from fabric_cli.client import fab_api_workspace as workspace_api


def exec_command(args, from_context: FabricElement, to_context: FabricElement):
    force_assign = bool(args.force)
    if isinstance(from_context, VirtualWorkspaceItem):
        _assign_virtual_ws_item(from_context, to_context, args, force_assign)


# Virtual Workspace Item - Capacity


def _assign_virtual_ws_item(
    virtual_ws_item: VirtualWorkspaceItem, ws: FabricElement, args, force_assign
):
    if virtual_ws_item.get_item_type() == VirtualWorkspaceItemType.CAPACITY:
        if isinstance(ws, Workspace):
            payload = json.dumps(
                {
                    "capacityId": f"{virtual_ws_item.get_id()}",
                }
            )

            args.ws_id = ws.get_id()
            args.name = virtual_ws_item.get_name()

            workspace_api.assign_to_capacity(args, payload, force_assign)

            # if workspace_api.assign_to_capacity(args, payload, force_assign):
            #     utils_ui.print_done(
            #         f"Capacity {virtual_ws_item.get_name()} is being assigned to {ws.get_name()}"
            #     )
        else:
            raise CustomError(
                "Cannot assign capacity in an element different than a workspace",
                fab_constant.ERROR_NOT_SUPPORTED,
            )
