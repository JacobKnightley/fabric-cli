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
from fabric_cli.core.fab_types import VirtualWorkspaceItemType, ItemType
from fabric_cli.utils import fab_ui as ui
from fabric_cli.utils import fab_mem_store as mem_store
from fabric_cli.client import fab_api_capacity as capacity_api
from fabric_cli.client import fab_api_mirroring as mirroring_api


def exec_command(args, context: FabricElement):
    force_stop = bool(args.force)
    if isinstance(context, VirtualWorkspaceItem):
        _stop_virtual_ws_item(context, args, force_stop)
    elif isinstance(context, Item):
        _stop_item(context, args, force_stop)


def _stop_virtual_ws_item(virtual_ws_item: VirtualWorkspaceItem, args, force_stop):
    """stop the specified virtual workspace item."""
    if virtual_ws_item.get_item_type() == VirtualWorkspaceItemType.CAPACITY:
        args.subscription_id = state_config.get_config(
            fab_constant.FAB_AZ_SUBSCRIPTION_ID
        )
        args.resource_group_name = state_config.get_config(
            fab_constant.FAB_AZ_RESOURCE_GROUP
        )
        args.name = virtual_ws_item.get_short_name()

        if capacity_api.suspend_capacity(args, force_stop):
            ui.print_done(f"Capacity {virtual_ws_item.get_name()} is stoping")
            mem_store.delete_capacity_from_cache(virtual_ws_item)


def _stop_item(item: Item, args, force_start):
    """Start the specified item."""
    if item.get_item_type() == ItemType.MIRRORED_DATABASE:
        args.ws_id = item.get_workspace_id()
        args.id = item.get_id()
        args.name = item.get_name()
        mirroring_api.stop_mirorring(args, force_start)
