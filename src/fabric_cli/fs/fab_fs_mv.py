import json, re

from fabric_cli.core import fab_logger, fab_constant, fab_state_config
from fabric_cli.core.fab_hiearchy import (
    FabricElement,
    Workspace,
    Item,
    OneLakeItem,
)
from fabric_cli.core.fab_types import format_mapping
from fabric_cli.core.fab_commands import Command
from fabric_cli.utils import fab_util as utils
from fabric_cli.utils import fab_ui as utils_ui
from fabric_cli.utils import fab_mem_store as utils_mem_store
from fabric_cli.utils.fab_custom_exception import CustomError

from fabric_cli.client import fab_api_item as item_api
from fabric_cli.client import fab_api_onelake as onelake_api


def exec_command(args, from_context: FabricElement, to_context: FabricElement):

    args.from_path = from_context.get_path()
    args.to_path = to_context.get_path()

    if from_context.get_type() == to_context.get_type():

        if isinstance(from_context, Workspace) and isinstance(to_context, Workspace):
            _move_workspace_items_if_types_match(from_context, to_context, args)
        elif isinstance(from_context, Item) and isinstance(to_context, Item):
            _move_item_if_types_match(from_context, to_context, args)
        elif isinstance(from_context, OneLakeItem) and isinstance(
            to_context, OneLakeItem
        ):
            _move_onelake(from_context, to_context, args)
        else:
            raise CustomError(fab_constant.WARNING_INVALID_PATHS)
    else:
        raise CustomError(fab_constant.WARNING_INVALID_PATHS)


# Workspace Items (not workspace itself, multi-item selection)


def _move_workspace_items_if_types_match(
    from_context: Workspace, to_context: Workspace, args, delete_from_item=True
):
    wstype_from = from_context.get_ws_type()
    wstype_to = to_context.get_ws_type()

    if wstype_from == wstype_to:
        _move_workspace_items(
            from_context, to_context, args, delete_from_item=delete_from_item
        )
    else:
        raise CustomError(
            fab_constant.WARNING_DIFFERENT_ITEM_TYPES, fab_constant.ERROR_INVALID_INPUT
        )


def _move_workspace_items(
    from_context: Workspace, to_context: Workspace, args, delete_from_item=True
):
    # Only supported in Interactive mode
    if (
        fab_state_config.get_config(fab_constant.FAB_MODE)
        == fab_constant.FAB_MODE_COMMANDLINE
    ):
        raise CustomError(
            f"Not supported in '{fab_constant.FAB_MODE_COMMANDLINE}' mode",
            fab_constant.ERROR_NOT_SUPPORTED,
        )

    ws_items: list[Item] = utils_mem_store.get_workspace_items(from_context)
    if not ws_items:
        fab_logger.log_warning("Your workspace is empty", args.command_path)
        return

    # Only filter those items supporting definition
    supported_items = []
    for item in ws_items:
        try:
            if item.check_command_support(Command.FS_EXPORT):
                supported_items.append(item)
        except Exception:
            False

    supported_items = sorted(supported_items, key=lambda item: item.get_full_name())
    if not supported_items:
        raise CustomError(
            "Move not possible. Your workspace items don't support definition",
            fab_constant.ERROR_NOT_SUPPORTED,
        )

    selected_items = utils_ui.prompt_select_items(
        "Select items you want to move:",
        [item.get_name() for item in supported_items],
    )

    if selected_items:
        utils_ui.print_grey("\n".join(selected_items))
        utils_ui.print_grey("------------------------------")
        filtered_items = [
            item for item in supported_items if item.get_name() in selected_items
        ]

        if utils_ui.prompt_confirm():

            successful_moves = 0
            from_workspace_path = args.from_path
            to_workspace_path = args.to_path

            for item in filtered_items:

                name = item.get_name().split(".")[0]
                new_item = Item(name, None, to_context, str(item.get_item_type()))
                args.force = True
                args.from_path = f"{from_workspace_path}/{item.get_name()}"
                args.to_path = f"{to_workspace_path}/{item.get_name()}"

                if _move_item(
                    item,
                    new_item,
                    args,
                    delete_from_item=delete_from_item,
                    rename_supported=False,
                ):
                    successful_moves = successful_moves + 1

            utils_ui.print("")
            utils_ui.print_done(
                f"{successful_moves} items {'moved' if delete_from_item else 'copied'} successfully"
            )


# Items


def _move_item_if_types_match(
    from_context: Item,
    to_context: Item,
    args,
    delete_from_item=True,
    rename_supported=True,
):

    if from_context.get_item_type() == to_context.get_item_type():
        _move_item(
            from_context,
            to_context,
            args,
            delete_from_item=delete_from_item,
            rename_supported=rename_supported,
        )
    else:
        raise CustomError(
            fab_constant.WARNING_DIFFERENT_ITEM_TYPES, fab_constant.ERROR_INVALID_INPUT
        )


def _move_item(
    from_context: Item,
    to_context: Item,
    args,
    delete_from_item=True,
    rename_supported=True,
):
    # Check supported for mv
    if not from_context.check_command_support(Command.FS_MV):
        raise CustomError(
            fab_constant.WARNING_NOT_SUPPORTED_ITEM, fab_constant.ERROR_NOT_SUPPORTED
        )

    args.ws_id_from, args.ws_id_to = (
        from_context.get_workspace_id(),
        to_context.get_workspace_id(),
    )

    ws_items_target: list[Item] = utils_mem_store.get_workspace_items(
        to_context.get_parent()
    )

    # Move with definition (across workspaces supported)
    try:
        if from_context.check_command_support(Command.FS_EXPORT):
            if _confirm_move(args.force):
                utils_ui.print_grey(
                    f"{'Moving' if delete_from_item else 'Copying'} '{args.from_path}' → '{args.to_path}'..."
                )
                if any(
                    target_item.get_name() == to_context.get_name()
                    for target_item in ws_items_target
                ):
                    fab_logger.log_error(
                        f"Item already exists: '{to_context.get_name()}'",
                        fab_constant.ERROR_ALREADY_EXISTS,
                    )
                    return False

                # Move including definition, cross ws
                _move_item_with_definition(
                    args, from_context, to_context, delete_from_item
                )
    except CustomError as e:
        utils_ui.print(e)
        if rename_supported:
            # Rename only within the same workspace
            if from_context.get_workspace_id() == to_context.get_workspace_id():
                if _confirm_move(args.force):
                    utils_ui.print_grey(
                        f"Renaming '{args.from_path}' → '{args.to_path}'..."
                    )
                    _move_item_with_definition(
                        args,
                        from_context,
                        to_context,
                        delete_from_item,
                        definition=False,
                    )
            else:
                raise CustomError(
                    "Rename not supported across workspaces. Use the same workspace",
                    fab_constant.ERROR_NOT_SUPPORTED,
                )

    return True


# Onelake - File


def _move_onelake(from_context: OneLakeItem, to_context: OneLakeItem, args):

    # Extract IDs
    from_path_id, from_path_name, to_path_id, to_path_name = (
        utils.obtain_id_names_for_onelake(from_context, to_context)
    )

    args.from_path = from_path_id
    args.to_path = to_path_id

    # Validate paths
    from_match, to_match = _validate_paths(
        from_context.get_local_path(),
        to_context.get_local_path(),
    )

    if from_match and to_match:
        from_prefix = from_match.group(1)
        to_prefix = to_match.group(1)

        if from_prefix == to_prefix:
            if _confirm_move(args.force):
                utils_ui.print_grey(f"Moving '{from_path_name}' → '{to_path_name}'...")
                response = onelake_api.move_rename(args)

                if response.status_code in (200, 201):
                    utils_ui.print_done("Renamed")
        else:
            raise CustomError(
                "Both paths start with the same category but different prefixes.",
                fab_constant.ERROR_INVALID_INPUT,
            )
    else:
        raise CustomError(
            "Both paths must start with 'Files', 'Tables', 'Shortcut', 'Libs', 'Main', or 'Snapshots'.",
            fab_constant.ERROR_INVALID_INPUT,
        )


# Utils
def _validate_paths(from_path, to_path):
    pattern = r"^/?(Files|Tables|Shortcut|Libs|Main|Snapshots)/"
    from_match = re.match(pattern, from_path)
    to_match = re.match(pattern, to_path)
    return from_match, to_match


def _confirm_move(bypass_confirmation):
    if not bool(bypass_confirmation):
        return utils_ui.prompt_confirm()
    return True


def _move_item_with_definition(
    args, from_item, to_item, delete_from_item, definition=True
):

    # Obtain the source
    args.id = from_item.get_id()
    args.ws_id = from_item.get_workspace_id()
    if definition:
        args.format = ""
        item = item_api.get_item_withdefinition(args)
        payload = json.dumps(
            {
                "type": str(from_item.get_item_type()),
                "description": item["description"],
                "displayName": to_item.get_short_name(),
                "definition": item["definition"],
            }
        )
    else:
        # Obtain get the description, no definition (simple rename)
        response = item_api.get_item(args)
        item = json.loads(response.text)
        payload = json.dumps(
            {
                "type": str(to_item.get_item_type()),
                "description": item["description"],
                "displayName": to_item.get_short_name(),
            }
        )

    # Create in target
    args.method = "post"
    args.ws_id = to_item.get_workspace_id()
    args.item_type = str(to_item.get_type())
    response = item_api.create_item(args, payload=payload)

    if response.status_code in (200, 201, 202):
        args.ws_id = from_item.get_workspace_id()

        if delete_from_item:
            item_api.delete_item(args, bypass_confirmation=True, debug=False)
            # Remove from mem_store
            utils_mem_store.delete_item_from_cache(from_item)

        data = json.loads(response.text)
        to_item._id = data["id"]

        # Add new one to mem_store
        utils_mem_store.upsert_item_to_cache(to_item)

        if definition:
            utils_ui.print_done(f"{'Move' if delete_from_item else 'Copy'} completed")
        else:
            utils_ui.print_done("Rename completed")
