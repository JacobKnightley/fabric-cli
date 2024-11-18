from fabric_cli import logger, constant
from fabric_cli.fs import fab_fs as fs
from fabric_cli.fs import fab_fs_mv as fs_mv
from fabric_cli.utils import fab_ui as ui
from fabric_cli.client import fab_api_onelake as onelake_api


COMMAND = f"{ui.get_os_specific_command('cp')}"


def exec_command(args, from_path_type, from_context, to_path_type, to_context):

    args.from_path, args.to_path = from_context["path"], to_context["path"]

    # Source and target paths must be the same type, i.e. Notebook = Notebook
    if from_context["type"] != to_context["type"]:
        logger.log_warning(constant.WARNING_INVALID_PATHS, COMMAND)
        return

    context_type_functions = {
        constant.CONTEXT_TYPE_WORKSPACE: lambda: fs_mv._move_workspace_if_types_match(
            from_context, to_context, args, delete_from_item=False
        ),
        constant.CONTEXT_TYPE_ITEM: lambda: fs_mv._move_item_if_types_match(
            from_context,
            to_context,
            args,
            delete_from_item=False,
            rename_supported=False,
        ),
        constant.CONTEXT_TYPE_ONELAKE: lambda: _copy_onelake(
            from_context, to_context, args
        ),
    }

    context_function = context_type_functions.get(from_context["type"])
    if context_function:
        context_function()
    else:
        logger.log_warning("Not supported", COMMAND)


def _copy_onelake(from_context, to_context, args):
    # TODO -r, maybe local must be import not cp
    from_path_id, from_path_name, to_path_id, to_path_name = (
        fs.obtain_id_names_for_onelake(from_context, to_context)
    )
    args.from_path, args.to_path = from_path_id, to_path_id

    ui.print_grey(f"Copying '{from_path_name}' → '{to_path_name}'...")

    response_get = onelake_api.get(args)
    if response_get.status_code not in (200, 201):
        logger.log_error("Source file not found", COMMAND)
        return

    content = response_get.content
    if not content:
        logger.log_warning("Invalid copy, source is empty", COMMAND)
        return

    response = onelake_api.touch_file(args)
    if response.status_code == 201:
        onelake_api.append_file(args, content, 0)
        onelake_api.flush_file(args, len(content))
        ui.print_done("Copy completed")
