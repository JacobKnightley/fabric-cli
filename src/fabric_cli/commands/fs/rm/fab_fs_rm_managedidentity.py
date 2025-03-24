# Copyright (c) Microsoft Corporation.
# Licensed under the EULA license.

from argparse import Namespace

from fabric_cli.client import fab_api_managedidentity as managed_identity_api
from fabric_cli.core import fab_logger
from fabric_cli.core.fab_hiearchy import VirtualItem
from fabric_cli.utils import fab_mem_store as utils_mem_store


def exec(virtual_item: VirtualItem, args: Namespace, force_delete: bool) -> None:
    if virtual_item.get_short_name() != virtual_item.get_workspace().get_short_name():
        fab_logger.log_warning(
            "A valid ManagedIdentity matching the Workspace name must be provided"
        )
        return

    args.ws_id = virtual_item.get_workspace_id()
    args.id = virtual_item.get_id()
    args.name = virtual_item.get_name()

    if managed_identity_api.deprovision_managed_identity(args, force_delete):
        utils_mem_store.delete_managed_identity_from_cache(virtual_item)
