import os, re

from fabric_cli.core import fab_logger
from fabric_cli.core.fab_hiearchy import (
    Workspace,
    Item,
    OneLakeItem,
)
from fabric_cli.core.fab_types import OneLakeItemType
from fabric_cli.utils import fab_util as utils
from fabric_cli.utils import fab_ui as utils_ui
from fabric_cli.utils import fab_mem_store as utils_mem_store

from fabric_cli.client import fab_api_workspace as workspace_api
from fabric_cli.client import fab_api_item as item_api
from fabric_cli.client import fab_api_onelake as onelake_api
from fabric_cli.client import fab_api_shortcuts as shortcut_api


def exec_command(args, context):
    force_delete = bool(args.force)

    if isinstance(context, Workspace):
        _rm_workspace(context, args, force_delete)
    elif isinstance(context, Item):
        _rm_item(context, args, force_delete)
    elif isinstance(context, OneLakeItem):
        _rm_onelake(context, args, force_delete)


# Workspaces


def _rm_workspace(workspace, args, force_delete):

    args.ws_id = workspace.get_id()
    args.name = workspace.get_name()

    ws_items: list[Item] = utils_mem_store.get_workspace_items(workspace)
    if force_delete:
        utils_ui.print_grey(f"This will delete {len(ws_items)} underlying items")

        if workspace_api.delete_workspace(args, force_delete):
            # Remove from mem_store
            utils_mem_store.delete_workspace_from_cache(workspace)
    else:
        if ws_items:
            sorted_items = [item for item in ws_items]
            sorted_items = sorted(sorted_items, key=lambda item: item.get_name())

            names = [item.get_name() for item in sorted_items]
            selected_items = utils_ui.prompt_select_items(
                "Select items you want to delete:", names
            )
            if selected_items:
                for item in selected_items:
                    utils_ui.print_grey(item)
                utils_ui.print_grey("------------------------------")
                filtered_items = [
                    item for item in sorted_items if item.get_name() in selected_items
                ]
                if utils_ui.prompt_confirm():
                    for item in filtered_items:
                        args.id = item.get_id()
                        args.name = item.get_name()
                        args.item_type = str(item.get_type())

                        if item_api.delete_item(
                            args, bypass_confirmation=True, debug=False
                        ):
                            utils_ui.print_done(
                                f"'{args.name}.{args.item_type}' deleted"
                            )

                            # Remove from mem_store
                            utils_mem_store.delete_item_from_cache(item)

                    utils_ui.print("\n")
                    utils_ui.print_done(
                        f"{len(selected_items)} items deleted successfully"
                    )
        else:
            fab_logger.log_warning(
                "Empty workspace. Use -f to remove it", args.command_path
            )


# Items


def _rm_item(item, args, force_delete):

    args.ws_id = item.get_workspace_id()
    args.id = item.get_id()
    args.name = item.get_name()
    args.item_type = item.get_type().value

    if item_api.delete_item(args, force_delete):
        # Remove from mem_store
        utils_mem_store.delete_item_from_cache(item)


# OneLake - Shortcut, File and Folder


def _rm_onelake(onelake: OneLakeItem, args, force_delete):

    if onelake.get_nested_type() == OneLakeItemType.SHORTCUT:
        args.ws_id = onelake.get_workspace_id()
        args.id = onelake.get_item_id()
        args.path, name = os.path.split(onelake.get_local_path().rstrip("/"))
        args.name = utils.remove_dotshortcut_from_path_for_onelake(name)

        shortcut_api.delete_shortcut(args, force_delete)
        return

    path_name = onelake.get_path().strip("/")
    path_id = onelake.get_path_id().strip("/")

    # TODO double check with table and shorcut deletion on itemTypes supported
    pattern = r"/?(Files|Tables|Shortcut|Libs|Main|Snapshots)/[^/]+|"

    if bool(re.search(pattern, path_id)):
        args.directory = path_id
        args.name = path_name

        onelake_api.delete_dir(args, force_delete)
