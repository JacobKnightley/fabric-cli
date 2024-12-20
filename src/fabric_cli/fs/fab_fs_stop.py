import json

from fabric_cli.core import fab_constant
from fabric_cli.core import fab_state_config as state_config
from fabric_cli.core.fab_hiearchy import (
    FabricElement,
    Item,
    VirtualWorkspaceItem,
)
from fabric_cli.core.fab_types import VirtualWorkspaceItemType, ItemType
from fabric_cli.utils import fab_mem_store as utils_mem_store
from fabric_cli.utils.fab_custom_exception import CustomError
from fabric_cli.fs import fab_fs as fs

from fabric_cli.client import fab_api_capacity as capacity_api
from fabric_cli.client import fab_api_mirroring as mirroring_api


def exec_command(args, context: FabricElement):
    force_stop = bool(args.force)
    if isinstance(context, VirtualWorkspaceItem):
        _stop_virtual_ws_item(context, args, force_stop)
    elif isinstance(context, Item):
        _stop_item(context, args, force_stop)


# Virtual Workspace Items - Capacity


def _stop_capacity(virtual_ws_item: VirtualWorkspaceItem, args, force_stop):
    fs._fill_capacity_args(virtual_ws_item, args)

    # Only stop if the capacity is in an acceptable state
    response = capacity_api.get_capacity(args)
    if response.status_code == 200:
        state = json.loads(response.text)["properties"]["state"]
        if state not in ("Active"):
            raise CustomError(
                f"Capacity {args.name} is not in a valid state to stop. State: {state}",
                fab_constant.ERROR_NOT_RUNNING,
            )

    if capacity_api.suspend_capacity(args, force_stop):
        utils_mem_store.delete_capacity_from_cache(virtual_ws_item)


def _stop_virtual_ws_item(virtual_ws_item: VirtualWorkspaceItem, args, force_stop):

    if virtual_ws_item.get_item_type() == VirtualWorkspaceItemType.CAPACITY:
        _stop_capacity(virtual_ws_item, args, force_stop)


# Items - Mirrored DB


def _stop_item(item: Item, args, force_start):

    if item.get_item_type() == ItemType.MIRRORED_DATABASE:
        args.ws_id = item.get_workspace_id()
        args.id = item.get_id()
        args.name = item.get_name()
        mirroring_api.stop_mirorring(args, force_start)
