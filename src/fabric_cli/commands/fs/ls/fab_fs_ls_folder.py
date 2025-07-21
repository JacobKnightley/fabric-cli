# Copyright (c) Microsoft Corporation.
# Licensed under the EULA license.

from typing import Union

from fabric_cli.commands.fs.ls.fab_fs_ls_item import get_ws_elements, sort_ws_elements
from fabric_cli.core.fab_output import create_success_output
from fabric_cli.core.hiearchy.fab_folder import Folder
from fabric_cli.core.hiearchy.fab_hiearchy import Item
from fabric_cli.utils import fab_ui as utils_ui


def exec(folder: Folder, args):
    show_details = bool(args.long)

    ws_elements: list[Union[Item, Folder]] = get_ws_elements(folder)
    sort_elements = sort_ws_elements(ws_elements, show_details)

    fab_output = create_success_output(
        args, data=sort_elements, show_headers=show_details
    )
    utils_ui.print_output_format(fab_output)
