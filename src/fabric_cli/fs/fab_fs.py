import json

from fabric_cli.core.fab_hiearchy import (
    Workspace,
    Item,
    OneLakeItem,
)
from fabric_cli.core import fab_constant
from fabric_cli.core.fab_commands import Command
from fabric_cli.core.fab_context import Context
from fabric_cli.utils import fab_handle_context as handle_context
from fabric_cli.utils import fab_ui as utils_ui
from fabric_cli.utils.fab_custom_exception import CustomError
from fabric_cli.utils.fab_error_parser import handle_custom_exceptions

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
from fabric_cli.fs import fab_fs_start as fs_start
from fabric_cli.fs import fab_fs_stop as fs_stop
from fabric_cli.fs import fab_fs_assign as fs_assign
from fabric_cli.fs import fab_fs_unassign as fs_unassign


COMMAND_GROUP = "fs"


@handle_custom_exceptions()
def ls_command(args):
    context = handle_context.get_command_context(args.path)
    context.check_command_support(Command.FS_LS)
    fs_ls.exec_command(args, context)


@handle_custom_exceptions()
def cd_command(args):
    context = handle_context.get_command_context(args.path)
    context.check_command_support(Command.FS_CD)
    fs_cd.exec_command(args, context)


@handle_custom_exceptions()
def mkdir_command(args):
    context = handle_context.get_command_context(args.path, False)
    context.check_command_support(Command.FS_MKDIR)
    fs_mkdir.exec_command(args, context)


@handle_custom_exceptions()
def rm_command(args):
    context = handle_context.get_command_context(args.path)
    _check_command_line_support(args.fab_mode, context, args.force)
    context.check_command_support(Command.FS_RM)
    fs_rm.exec_command(args, context)


@handle_custom_exceptions()
def mv_command(args):
    from_context, to_context = _extract_from_to_paths(args)
    _check_command_line_support(args.fab_mode, from_context, False)
    from_context.check_command_support(Command.FS_MV)
    fs_mv.exec_command(args, from_context, to_context)


@handle_custom_exceptions()
def cp_command(args):
    from_context, to_context = _extract_from_to_paths(args)
    _check_command_line_support(args.fab_mode, from_context, False)
    from_context.check_command_support(Command.FS_CP)
    fs_cp.exec_command(args, from_context, to_context)


@handle_custom_exceptions()
def exists_command(args):
    context = handle_context.get_command_context(args.path, False)
    context.check_command_support(Command.FS_EXISTS)
    fs_exists.exec_command(args, context)


@handle_custom_exceptions()
def open_command(args):
    context = handle_context.get_command_context(args.path)
    context.check_command_support(Command.FS_OPEN)
    fs_open.exec_command(args, context)


@handle_custom_exceptions()
def pwd_command(args):
    _print_context()


@handle_custom_exceptions()
def export_command(args):
    context = handle_context.get_command_context(args.path)
    _check_command_line_support(args.fab_mode, context, False)
    context.check_command_support(Command.FS_EXPORT)
    fs_export.exec_command(args, context)


@handle_custom_exceptions()
def get_command(args):
    context = handle_context.get_command_context(args.path)
    context.check_command_support(Command.FS_GET)
    fs_get.exec_command(args, context)


@handle_custom_exceptions()
def import_command(args):
    context = handle_context.get_command_context(args.path, raise_error=False)
    context.check_command_support(Command.FS_IMPORT)
    fs_import.exec_command(args, context)


@handle_custom_exceptions()
def set_command(args):
    context = handle_context.get_command_context(args.path)
    context.check_command_support(Command.FS_SET)
    fs_set.exec_command(args, context)


@handle_custom_exceptions()
def ln_command(args):
    context = handle_context.get_command_context(args.path, False)
    context.check_command_support(Command.FS_LN)
    fs_ln.exec_command(args, context)


@handle_custom_exceptions()
def start_command(args):
    context = handle_context.get_command_context(args.path)
    context.check_command_support(Command.FS_START)
    fs_start.exec_command(args, context)


@handle_custom_exceptions()
def stop_command(args):
    context = handle_context.get_command_context(args.path)
    context.check_command_support(Command.FS_STOP)
    fs_stop.exec_command(args, context)


@handle_custom_exceptions()
def assign_command(args):
    from_context = handle_context.get_command_context(args.path)
    from_context.check_command_support(Command.FS_ASSIGN)
    to_context = handle_context.get_command_context(args.workspace)
    fs_assign.exec_command(args, from_context, to_context)


@handle_custom_exceptions()
def unassign_command(args):
    from_context = handle_context.get_command_context(args.path)
    from_context.check_command_support(Command.FS_UNASSIGN)
    to_context = handle_context.get_command_context(args.workspace)
    fs_unassign.exec_command(args, from_context, to_context)


# Utils
def _extract_from_to_paths(args):
    if len(args.from_path) == len(args.to_path) == 1:
        args.path = args.from_path
        from_context = handle_context.get_command_context(args.path)
        args.path = args.to_path
        to_context = handle_context.get_command_context(args.path, raise_error=False)
        return from_context, to_context
    else:
        combined_paths = args.from_path + args.to_path
        # Iterate until finding the first correct path as from_path and assume the rest is the valid to_path
        for i in range(1, len(combined_paths)):
            args.path = combined_paths[:i]
            try:
                from_context = handle_context.get_command_context(args.path)
                args.path = combined_paths[i:]
                to_context = handle_context.get_command_context(
                    args.path, raise_error=False
                )
                # Check that all paths are of type OneLakeItem
                if all(
                    isinstance(context, OneLakeItem) or isinstance(context, Item)
                    for context in (from_context, to_context)
                ):
                    return from_context, to_context
            except CustomError:
                continue
        # If no valid path is found, raise an error
        raise CustomError("Invalid path", fab_constant.ERROR_INVALID_PATH)


def _print_context():
    context = Context().get_context()

    full_name = context.get_name()
    name = full_name.split(".")[0]
    type_ = "." + full_name.split(".")[1] if "." in full_name else ""
    id_ = context.get_id() if context.get_id() else ""

    data = {"name": name, "type": type_, "id": id_}

    utils_ui.print_grey(json.dumps(data, indent=4))


def _check_command_line_support(mode, context, force):
    # Only supported in Interactive mode
    if (
        (mode == fab_constant.FAB_MODE_COMMANDLINE)
        and isinstance(context, Workspace)
        and not force
    ):
        raise CustomError(
            f"Not supported in '{mode}' mode",
            fab_constant.ERROR_NOT_SUPPORTED,
        )
