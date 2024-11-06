from fabric_cli import logger
from fabric_cli import constant
from fabric_cli.context import Context
from fabric_cli.utils import fab_handle_context as handle_context
from fabric_cli.utils.fab_custom_exception import CustomError
from fabric_cli.utils import fab_mem_store as mem_store


from fabric_cli.fs import fab_fs_ls as fs_ls
from fabric_cli.fs import fab_fs_mkdir as fs_mkdir
from fabric_cli.fs import fab_fs_rm as fs_rm
from fabric_cli.fs import fab_fs_mv as fs_mv
from fabric_cli.fs import fab_fs_cp as fs_cp
from fabric_cli.fs import fab_fs_exists as fs_exists
from fabric_cli.fs import fab_fs_open as fs_open
from fabric_cli.fs import fab_fs_import as fs_import
from fabric_cli.fs import fab_fs_export as fs_export
from fabric_cli.fs import fab_fs_set as fs_set
from fabric_cli.fs import fab_fs_get as fs_get
from fabric_cli.fs import fab_fs_ln as fs_ln
from fabric_cli.fs import fab_fs_cd as fs_cd


def ls_command(args):
    try:
        path_type, context = handle_context.get_command_context(args.path)
        fs_ls.exec_command(args, path_type, context)
    except CustomError as e:
        logger.log_error(str(e), e.status_code)


def cd_command(args):
    try:
        path_type, context = handle_context.get_command_context(args.path)
        fs_cd.exec_command(args, path_type, context)
    except CustomError as e:
        logger.log_error(str(e), e.status_code)


def mkdir_command(args):
    try:
        path_type, context = handle_context.get_command_context(args.path, False)
        fs_mkdir.exec_command(args, path_type, context)
    except CustomError as e:
        logger.log_error(str(e), e.status_code)


def rm_command(args):
    try:
        path_type, context = handle_context.get_command_context(args.path)
        fs_rm.exec_command(args, path_type, context)
    except CustomError as e:
        logger.log_error(str(e), e.status_code)


def mv_command(args):
    try:
        from_path_type, from_context, to_path_type, to_context = extract_from_to_paths(
            args
        )
        fs_mv.exec_command(args, from_path_type, from_context, to_path_type, to_context)
    except CustomError as e:
        logger.log_error(str(e), e.status_code)


def cp_command(args):
    try:
        from_path_type, from_context, to_path_type, to_context = extract_from_to_paths(
            args
        )
        fs_cp.exec_command(args, from_path_type, from_context, to_path_type, to_context)
    except CustomError as e:
        logger.log_error(str(e), e.status_code)


def exists_command(args):
    try:
        path_type, context = handle_context.get_command_context(args.path, False)
        fs_exists.exec_command(args, path_type, context)
    except CustomError as e:
        logger.log_error(str(e), e.status_code)


def open_command(args):
    try:
        path_type, context = handle_context.get_command_context(args.path)
        fs_open.exec_command(args, path_type, context)
    except CustomError as e:
        logger.log_error(str(e), e.status_code)


def pwd_command(args):
    handle_context.print_context()


def export_command(args):
    try:
        path_type, context = handle_context.get_command_context(args.path)
        fs_export.exec_command(args, path_type, context)
    except CustomError as e:
        logger.log_error(str(e), e.status_code)


def get_command(args):
    try:
        path_type, context = handle_context.get_command_context(args.path)
        fs_get.exec_command(args, path_type, context)
    except CustomError as e:
        logger.log_error(str(e), e.status_code)


def import_command(args):
    try:
        path_type, context = handle_context.get_command_context(args.path)
        fs_import.exec_command(args, path_type, context)
    except CustomError as e:
        logger.log_error(str(e), e.status_code)


def set_command(args):
    try:
        path_type, context = handle_context.get_command_context(args.path)
        fs_set.exec_command(args, path_type, context)
    except CustomError as e:
        logger.log_error(str(e), e.status_code)


def ln_command(args):
    try:
        path_type, context = handle_context.get_command_context(args.path, False)
        fs_ln.exec_command(args, path_type, context)
    except CustomError as e:
        logger.log_error(str(e), e.status_code)


# Utils

# def remove_dotworkspace_from_path_for_onelake(path):
#     return path.replace(".Workspace", "")


def remove_dotshortcut_from_path_for_onelake(path):
    return path.replace(".Shortcut", "")


def extract_paths(context):
    """Helper function to extract workspace and item paths from context."""
    workspace_id = context["workspace_id"]
    workspace_name = context["workspace_name"]
    item_id = context["item_id"]
    item_name = context["item_name"]
    third_part = context["result"]["third_part"]

    path_id = f"{workspace_id}/{item_id}/{third_part}"
    path_name = f"{workspace_name}/{item_name}/{third_part}"

    return path_id, path_name


def obtain_id_names_for_onelake(from_context, to_context):
    """Obtain path IDs and names for both 'from' and 'to' contexts."""
    from_path_id, from_path_name = extract_paths(from_context)
    to_path_id, to_path_name = extract_paths(to_context)

    return from_path_id, from_path_name, to_path_id, to_path_name


def extract_from_to_paths(args):
    if len(args.from_path) == len(args.to_path) == 1:
        args.path = args.from_path
        from_path_type, from_context = handle_context.get_command_context(args.path)
        args.path = args.to_path
        to_path_type, to_context = handle_context.get_command_context(args.path)
        return from_path_type, from_context, to_path_type, to_context
    else:
        combined_paths = args.from_path + args.to_path
        # Iterate until finding the first correct path as from_path and assume the rest is the valid to_path
        for i in range(1, len(combined_paths)):
            args.path = combined_paths[:i]
            try:
                from_path_type, from_context = handle_context.get_command_context(
                    args.path
                )
                args.path = combined_paths[i:]
                to_path_type, to_context = handle_context.get_command_context(
                    args.path, raise_error=False
                )
                return from_path_type, from_context, to_path_type, to_context
            except CustomError:
                continue
        # If no valid path is found, raise an error
        raise CustomError("Invalid path", constant.ERROR_INVALID_PATH)


def check_if_workspace_exists(workspace_name):
    tenant_id = Context().get_tenant_id()
    workspaces = mem_store.get_workspaces(tenant_id)

    exists = any(compound_name == workspace_name for _, compound_name in workspaces)
    return exists


def check_if_item_exists(workspace_name, item):
    tenant_id = Context().get_tenant_id()
    workspace_id = mem_store.get_workspace_id(tenant_id=tenant_id, name=workspace_name)

    # Check first if an item exists with same name
    ws_items = mem_store.get_workspace_items(tenant_id, workspace_id)
    exists = any(compound_name == item for _, compound_name in ws_items)
    return exists
