import json, re

from fabric_cli import logger, constant
from fabric_cli.fs import fab_fs as fs
from fabric_cli.context import Context
from fabric_cli.utils import fab_ui as ui
from fabric_cli.utils import fab_itemtype as types
from fabric_cli.utils import fab_mem_store as mem_store
from fabric_cli.client import fab_api_item as item_api
from fabric_cli.client import fab_api_onelake as onelake_api
from fabric_cli.fs import fab_fs_export as fs_export
from fabric_cli.fs import fab_fs_mkdir as fs_mkdir
from fabric_cli.fs import fab_fs as fs


COMMAND = f"{ui.get_os_specific_command('mv')}:"


def exec_command(args, from_path_type, from_context, to_path_type, to_context):

    args.from_path = from_context["path"]
    args.to_path = to_context["path"]
    context_type = from_context["type"]

    if context_type == to_context["type"]:

        if bool(args.f):
            logger.log_warning(f"{COMMAND} Executing with -f force. Use with caution!")

        if context_type == constant.CONTEXT_TYPE_WORKSPACE:
            _move_workspace_if_types_match(from_context, to_context, args)
        elif context_type == constant.CONTEXT_TYPE_ITEM:
            _move_item_if_types_match(from_context, to_context, args)
        elif context_type == constant.CONTEXT_TYPE_ONELAKE:
            _move_onelake(from_context, to_context, args)
        else:
            logger.log_warning(f"{COMMAND} {constant.WARNING_INVALID_PATHS}")
    else:
        logger.log_warning(f"{COMMAND} {constant.WARNING_INVALID_PATHS}")


def _move_workspace_if_types_match(
    from_context, to_context, args, delete_from_item=True
):
    ws_from, wstype_from = from_context["workspace_name"].split(".", 1)
    ws_to, wstype_to = to_context["workspace_name"].split(".", 1)

    if wstype_from == wstype_to:
        _move_workspace(
            from_context, to_context, args, delete_from_item=delete_from_item
        )
    else:
        logger.log_warning(f"{COMMAND} {constant.WARNING_DIFFERENT_ITEM_TYPES}")


def _move_workspace(from_context, to_context, args, delete_from_item=True):
    try:
        tenant_id = Context().get_tenant_id()
        from_workspace_name = from_context["workspace_name"]

        from_workspace_id = mem_store.get_workspace_id(tenant_id, from_workspace_name)
        ws_items = mem_store.get_workspace_items(tenant_id, from_workspace_id)

        if not ws_items:
            logger.log_warning(f"{COMMAND} Your workspace is empty")
            return

        # Only filter those items supporting definition
        supported_items = [
            {"compound_name": compound_name, "id": item_id}
            for item_id, compound_name in ws_items
            if fs_export._is_supported_for_import_export(compound_name)
        ]

        supported_items = sorted(
            supported_items, key=lambda item: item["compound_name"]
        )

        if not supported_items:
            logger.log_warning(
                f"{COMMAND} Move not possible. Your workspace items don't support definition"
            )
            return

        selected_items = ui.prompt_select_items(
            "Select items you want to move:",
            [item["compound_name"] for item in supported_items],
        )

        if selected_items:
            ui.print_grey("\n".join(selected_items))
            ui.print_grey("------------------------------")
            filtered_items = [
                item
                for item in supported_items
                if item["compound_name"] in selected_items
            ]

            if ui.prompt_confirm():

                from_path = args.from_path
                to_path = args.to_path

                for item in filtered_items:
                    item = item["compound_name"]
                    from_context["item_name"] = to_context["item_name"] = item

                    args.f = True
                    args.from_path = f"{from_path}/{item}"
                    args.to_path = f"{to_path}/{item}"

                    # TODO in the target workspace item naming conflicts
                    _move_item(
                        from_context,
                        to_context,
                        args,
                        delete_from_item=delete_from_item,
                    )

                ui.print(f"\n⚡ done! {len(filtered_items)} items moved successfully")

    except Exception as e:
        logger.log_error(f"{COMMAND} {e}")


def _move_item_if_types_match(
    from_context, to_context, args, delete_from_item=True, rename_supported=True
):
    item_from, itemtype_from = from_context["item_name"].split(".", 1)
    item_to, itemtype_to = to_context["item_name"].split(".", 1)

    if itemtype_from == itemtype_to:
        _move_item(
            from_context,
            to_context,
            args,
            delete_from_item=delete_from_item,
            rename_supported=rename_supported,
        )
    else:
        logger.log_warning(f"{COMMAND} {constant.WARNING_DIFFERENT_ITEM_TYPES}")


def _move_item(
    from_context, to_context, args, delete_from_item=True, rename_supported=True
):
    from_item, to_item = from_context["item_name"], to_context["item_name"]
    tenant_id = Context().get_tenant_id()

    # Check if the source item is support to move (supports mkdir, except lakehouse)
    if not _is_supported_for_move(from_item):
        logger.log_warning(f"{COMMAND} {constant.WARNING_NOT_SUPPORTED_ITEM}")
        return

    if not fs_mkdir._is_supported_with_special_characters(to_item):
        logger.log_warning(f"{COMMAND} {constant.WARNING_INVALID_SPECIAL_CHARACTERS}")
        return

    def __get_workspace_id(workspace_name):
        try:
            return mem_store.get_workspace_id(tenant_id, workspace_name)
        except Exception:
            logger.log_error(f"'{workspace_name}' {constant.ERROR_NOT_FOUND}")
            return None

    from_workspace_id = __get_workspace_id(from_context["workspace_name"])
    to_workspace_id = __get_workspace_id(to_context["workspace_name"])

    if from_workspace_id is None or to_workspace_id is None:
        logger.log_error(f"{COMMAND} workspace {constant.ERROR_NOT_FOUND}")
        return

    args.ws_id_from, args.ws_id_to = from_workspace_id, to_workspace_id

    try:
        # Obtain the source item id
        args.id = mem_store._get_item_id(tenant_id, from_workspace_id, from_item)
    except Exception as e:
        logger.log_error(f"'{from_item}' {constant.ERROR_NOT_FOUND}")
        return

    # Obtain the source workspace id
    if fs_export._is_supported_for_import_export(from_item):
        if _confirm_move(args.f):
            ui.print_grey(f"Moving '{args.from_path}' → '{args.to_path}'...")
            # Move including definition, cross ws
            _move_item_with_definition(args, to_item, delete_from_item)
    elif rename_supported:
        # Rename only within the same workspace
        if from_workspace_id == to_workspace_id:
            if _confirm_move(args.f):
                ui.print_grey(f"Renaming '{args.from_path}' → '{args.to_path}'...")
                _move_item_with_definition(
                    args, to_item, delete_from_item, definition=False
                )
        else:
            logger.log_warning(
                f"{COMMAND} rename not supported across workspaces. Use the same workspace"
            )


def _move_item_with_definition(args, to_item, delete_from_item, definition=True):

    try:
        item_to, itemtype_to = to_item.split(".", 1)
        tenant_id = Context().get_tenant_id()

        # Obtain the source
        if definition:
            args.ws_id = args.ws_id_from
            args.format = ""
            item = item_api.get_item_withdefinition(args)
            payload = json.dumps(
                {
                    "type": itemtype_to,
                    "description": item["description"],
                    "displayName": item_to,
                    "definition": item["definition"],
                }
            )
        else:
            # Obtain get the description, no definition (simple rename)
            args.ws_id = args.ws_id_from
            response = item_api.get_item(args)
            item = json.loads(response.text)
            payload = json.dumps(
                {
                    "type": itemtype_to,
                    "description": item["description"],
                    "displayName": item_to,
                }
            )

        # Create in target
        args.method = "post"
        args.ws_id = args.ws_id_to
        args.item_type = itemtype_to
        response = item_api.create_item(args, payload=payload)

        if response.status_code in (200, 201, 202):
            args.ws_id = args.ws_id_from

            if delete_from_item:
                item_api.delete_item(args, bypass_confirmation=True, debug=False)
                # Remove from mem_store
                mem_store.delete_item_from_cache(
                    tenant_id,
                    args.ws_id_from,
                    args.id,
                )

            data = json.loads(response.text)
            new_item_id = data["id"]

            # Add new one to mem_store
            mem_store.upsert_item_to_cache(
                tenant_id,
                args.ws_id_to,
                to_item,
                new_item_id,
            )

            ui.print_done("Completed")
    except Exception as e:
        logger.log_error(f"{COMMAND} {e}")


def _move_onelake(from_context, to_context, args):
    """Move an item from one location to another in OneLake."""

    # TODO add validation same workspace and item

    # Extract IDs
    from_path_id, from_path_name, to_path_id, to_path_name = (
        fs.obtain_id_names_for_onelake(from_context, to_context)
    )

    args.from_path = from_path_id
    args.to_path = to_path_id

    # Validate paths
    from_match, to_match = _validate_paths(
        from_context["result"]["third_part"],
        to_context["result"]["third_part"],
    )

    if from_match and to_match:
        from_prefix = from_match.group(1)
        to_prefix = to_match.group(1)

        if from_prefix == to_prefix:
            if _confirm_move(args.f):
                try:
                    ui.print_grey(f"Moving '{from_path_name}' → '{to_path_name}'...")
                    response = onelake_api.move_rename(args)

                    if response.status_code in (200, 201):
                        ui.print_done(constant.INFO_MV_COMPLETED)
                except Exception as e:
                    logger.log_error(f"{COMMAND} {e}")
        else:
            logger.log_warning(
                f"{COMMAND} Both paths start with the same category but different prefixes."
            )
    else:
        logger.log_warning(
            f"{COMMAND} Both paths must start with 'Files', 'Tables', 'Shortcut', 'Libs', 'Main', or 'Snapshots'."
        )


# Utils
def _is_supported_for_move(item):
    item_name, item_type = item.split(".", 1)

    # Same as mkdir + comments below
    unsupported_types = {
        types.FabricItemType.DASHBOARD,
        types.FabricItemType.PAGINATED_REPORT,
        types.FabricItemType.SQL_ENDPOINT,
        types.FabricItemType.MIRRORED_WAREHOUSE,
        types.FabricItemType.DATAMART,
        # types.FabricItemType.SEMANTIC_MODEL, # Commented since you can create with defintion
        # types.FabricItemType.REPORT, # Commented since you can create with definition
    }

    return types.FabricItemType(item_type) not in unsupported_types


def _validate_paths(from_path, to_path):
    """Check if both paths start with valid prefixes."""
    pattern = r"^/?(Files|Tables|Shortcut|Libs|Main|Snapshots)/"
    from_match = re.match(pattern, from_path)
    to_match = re.match(pattern, to_path)
    return from_match, to_match


def _confirm_move(bypass_confirmation):
    """Prompt the user for confirmation unless bypass is requested."""
    if not bool(bypass_confirmation):
        return ui.prompt_confirm()
    return True
