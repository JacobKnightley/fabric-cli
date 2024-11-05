from fabric_cli import constant, logger
from fabric_cli.fs import fab_fs as fs
from fabric_cli.context import Context
from fabric_cli.utils import fab_ui as ui
from fabric_cli.utils import fab_mem_store as mem_store
from fabric_cli.client import fab_api_onelake as onelake_api


COMMAND = "exists:"


def exec_command(args, path_type, context):
    if context["type"] == constant.CONTEXT_TYPE_WORKSPACE:
        _check_if_workspace_exists(context["workspace_name"], args)
    elif context["type"] == constant.CONTEXT_TYPE_ITEM:
        _check_if_item_exists(context["item_name"], context["workspace_name"], args)
    elif context["type"] == constant.CONTEXT_TYPE_ONELAKE:
        _check_if_onelake_file_directory_exists(context, args)


def _check_if_workspace_exists(workspace_name, args):
    """Check if a specified workspace exists."""
    try:
        workspace_id = mem_store.get_workspace_id(
            Context().get_tenant_id(), workspace_name
        )
        if workspace_id:
            ui.print_done(f"{COMMAND} {constant.INFO_EXISTS_TRUE}")
    except Exception as e:
        logger.log_warning(f"{COMMAND} {constant.INFO_EXISTS_FALSE}")


def _check_if_item_exists(item_name, workspace_name, args):
    """Check if a specified item exists in the given workspace."""
    try:
        tenant_id = Context().get_tenant_id()
        workspace_id = mem_store.get_workspace_id(tenant_id, workspace_name)

        if workspace_id:
            item_id = mem_store.get_item_id(tenant_id, workspace_id, item_name)

            if item_id:
                ui.print_done(f"{COMMAND} {constant.INFO_EXISTS_TRUE}")
                return

            # If ws_items is empty or workspace_id is valid but not found
            logger.log_warning(f"{COMMAND} {constant.INFO_EXISTS_FALSE}")

    except Exception as e:
        logger.log_warning(f"{COMMAND} {constant.INFO_EXISTS_FALSE}")


def _check_if_onelake_file_directory_exists(context, args):
    """Check if a specified file or directory exists in Onelake."""
    try:

        workspace_id = context["workspace_id"]
        item_id = context["item_id"]
        third_part = fs.remove_dotshortcut_from_path_for_onelake(
            context["result"]["third_part"]
        )
        #args.directory = f"{workspace_id}/{item_id}/{third_part}"
        args.directory = f"{workspace_id}/?recursive=false&resource=filesystem&directory={item_id}/{third_part}&getShortcutMetadata=true"

        response = onelake_api.list_tables_files_recursive(args)

        if response.status_code == 404:
            logger.log_warning(f"{COMMAND} {constant.INFO_EXISTS_FALSE}")
        else:
            ui.print_done(f"{COMMAND} {constant.INFO_EXISTS_TRUE}")
    except Exception as e:
        logger.log_warning(f"{COMMAND} {constant.INFO_EXISTS_FALSE}")
