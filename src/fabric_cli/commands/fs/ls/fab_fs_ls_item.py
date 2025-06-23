# Copyright (c) Microsoft Corporation.
# Licensed under the EULA license.

from typing import Union

from fabric_cli.core import fab_constant, fab_state_config
from fabric_cli.core.fab_types import VirtualItemContainerType
from fabric_cli.core.hiearchy.fab_folder import Folder
from fabric_cli.core.hiearchy.fab_hiearchy import Item, Workspace
from fabric_cli.utils import fab_mem_store as utils_mem_store
from fabric_cli.utils import fab_ui as utils_ui
from fabric_cli.utils import fab_util as utils


def exec(workspace: Workspace, args):
    show_details = bool(args.long)
    show_all = bool(args.all)

    ws_elements: list[Union[Item, Folder]] = get_ws_elements(workspace)
    sort_and_print_ws_elements(ws_elements, show_details)

    if show_all or fab_state_config.get_config(fab_constant.FAB_SHOW_HIDDEN) == "true":
        utils_ui.print_grey("------------------------------")
        sorted_vic = sorted(VirtualItemContainerType, key=lambda vic: vic.value)
        for vic in sorted_vic:
            utils_ui.print_grey(vic.value)


def get_ws_elements(parent: Workspace | Folder) -> list[Union[Item, Folder]]:
    ws_elements: list[Union[Item, Folder]] = []
    ws = parent.workspace if isinstance(parent, Folder) else parent
    ws_items: list[Item] = utils_mem_store.get_workspace_items(ws)

    if (
        isinstance(parent, Folder)
        or fab_state_config.get_config(fab_constant.FAB_FOLDER_SUPPORT) == "true"
    ):
        ws_folders: list[Folder] = utils_mem_store.get_workspace_folders(ws)
        ws_folders = [f for f in ws_folders if f.parent == parent]
        ws_items = [i for i in ws_items if i.parent == parent]
        ws_elements.extend(ws_folders)

    ws_elements.extend(ws_items)

    return ws_elements


def sort_and_print_ws_elements(ws_elements: list[Union[Item, Folder]], show_details):
    if ws_elements:
        sorted_elements = utils.sort_ws_elems_by_config(ws_elements)
        sorted_elements_dict = [
            {"name": item.name, "id": item.id} for item in sorted_elements
        ]

        columns = ["name", "id"] if show_details else ["name"]
        utils_ui.print_entries_unix_style(
            sorted_elements_dict, columns, header=show_details
        )
