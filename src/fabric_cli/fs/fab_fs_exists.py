from fabric_cli import constant, logger
from fabric_cli.commands import Command
from fabric_cli.fs import fab_fs as fs
from fabric_cli.context import Context
from fabric_cli.utils import fab_ui as ui
from fabric_cli.utils import fab_mem_store as mem_store
from fabric_cli.client import fab_api_onelake as onelake_api
from fabric_cli.utils.fab_custom_exception import CustomError



def exec_command(args, path_type, context):

    context_type_functions = {
        constant.CONTEXT_TYPE_WORKSPACE: lambda: _check_if_workspace_exists(
            context["workspace_name"]
        ),
        constant.CONTEXT_TYPE_ITEM: lambda: _check_if_item_exists(
            context["item_name"], context["workspace_name"]
        ),
        constant.CONTEXT_TYPE_ONELAKE: lambda: _check_if_onelake_file_directory_exists(
            context, args
        ),
    }

    context_function = context_type_functions.get(context["type"])
    if context_function:
        context_function()
    else:
        raise CustomError("Not supported")


def _check_if_workspace_exists(workspace_name):
    try:
        workspace_id = mem_store.get_workspace_id(
            Context().get_tenant_id(), workspace_name
        )
        if workspace_id:
            ui.print_done(f"{constant.INFO_EXISTS_TRUE}")
    except Exception as e:
        ui.print_done(f"{constant.INFO_EXISTS_FALSE}")


def _check_if_item_exists(item_name, workspace_name):
    try:
        tenant_id = Context().get_tenant_id()
        workspace_id = mem_store.get_workspace_id(tenant_id, workspace_name)

        if workspace_id:
            item_id = mem_store.get_item_id(tenant_id, workspace_id, item_name)

            if item_id:
                ui.print_done(f"{constant.INFO_EXISTS_TRUE}")
                return

        # If ws_items is empty or workspace_id is valid but not found
        ui.print_done(f"{constant.INFO_EXISTS_FALSE}")

    except Exception as e:
        ui.print_done(f"{constant.INFO_EXISTS_FALSE}")


def _check_if_onelake_file_directory_exists(context, args):
    try:
        workspace_id = context["workspace_id"]
        item_id = context["item_id"]
        third_part = fs.remove_dotshortcut_from_path_for_onelake(
            context["result"]["third_part"]
        )

        args.directory = f"{workspace_id}/?recursive=false&resource=filesystem&directory={item_id}/{third_part}&getShortcutMetadata=true"
        response = onelake_api.list_tables_files_recursive(args)

        if response.status_code == 404:
            ui.print_done(f"{constant.INFO_EXISTS_FALSE}")
        else:
            ui.print_done(f"{constant.INFO_EXISTS_TRUE}")
    except Exception as e:
        ui.print_done(f"{constant.INFO_EXISTS_FALSE}")
