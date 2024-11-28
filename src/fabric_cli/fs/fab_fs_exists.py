from fabric_cli.core import fab_constant
from fabric_cli.core.fab_hiearchy import (
    FabricElement,
    Workspace,
    Item,
    VirtualWorkspaceItem,
    OneLakeItem,
    VirtualItem,
)
from fabric_cli.utils import fab_util as utils
from fabric_cli.utils import fab_ui as utils_ui

from fabric_cli.client import fab_api_onelake as onelake_api


def exec_command(args, context: FabricElement):

    if (
        isinstance(context, Workspace)
        or isinstance(context, Item)
        or isinstance(context, VirtualWorkspaceItem)
        or isinstance(context, VirtualItem)
    ):
        _check_if_element_exists(context, args)
    elif isinstance(context, OneLakeItem):
        _check_if_onelake_file_or_directory_exists(context, args)


# Workspaces and Items


def _check_if_element_exists(element: FabricElement, args):

    try:
        if element.get_id():
            utils_ui.print_done(f"{fab_constant.INFO_EXISTS_TRUE}")
        else:
            utils_ui.print_done(f"{fab_constant.INFO_EXISTS_FALSE}")
    except Exception as e:
        utils_ui.print_done(f"{fab_constant.INFO_EXISTS_FALSE}")


# OneLake - Shortcut, File and Folder


def _check_if_onelake_file_or_directory_exists(context: OneLakeItem, args):

    workspace_id = context.get_workspace_id()
    item_id = context.get_item_id()
    local_path = utils.remove_dotshortcut_from_path_for_onelake(
        context.get_local_path()
    )

    args.directory = f"{workspace_id}/?recursive=false&resource=filesystem&directory={item_id}/{local_path}&getShortcutMetadata=true"
    try:
        response = onelake_api.list_tables_files_recursive(args)
        if response.status_code == 404:
            utils_ui.print_done(f"{fab_constant.INFO_EXISTS_FALSE}")
        else:
            utils_ui.print_done(f"{fab_constant.INFO_EXISTS_TRUE}")
    except Exception as e:
        utils_ui.print_done(f"{fab_constant.INFO_EXISTS_FALSE}")
