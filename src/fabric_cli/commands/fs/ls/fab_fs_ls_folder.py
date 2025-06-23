# Copyright (c) Microsoft Corporation.
# Licensed under the EULA license.

from typing import Union

from fabric_cli.commands.fs.ls.fab_fs_ls_item import (
    get_ws_elements,
    sort_and_print_ws_elements,
)
from fabric_cli.core import fab_constant, fab_state_config
from fabric_cli.core.fab_types import VirtualItemContainerType
from fabric_cli.core.hiearchy.fab_folder import Folder
from fabric_cli.core.hiearchy.fab_hiearchy import Item, Workspace
from fabric_cli.utils import fab_mem_store as utils_mem_store
from fabric_cli.utils import fab_ui as utils_ui
from fabric_cli.utils import fab_util as utils


def exec(folder: Folder, args):
    show_details = bool(args.long)

    ws_elements: list[Union[Item, Folder]] = get_ws_elements(folder)
    sort_and_print_ws_elements(ws_elements, show_details)
