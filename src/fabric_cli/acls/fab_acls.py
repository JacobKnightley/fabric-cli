from fabric_cli import logger
from fabric_cli.utils import fab_ui as ui
from fabric_cli.utils import fab_handle_context as handle_context
from fabric_cli.utils.fab_custom_exception import CustomError
from fabric_cli.acls import fab_acls_ls as acls_ls
from fabric_cli.acls import fab_acls_rm as acls_rm
from fabric_cli.acls import fab_acls_get as acls_get
from fabric_cli.acls import fab_acls_set as acls_set


def ls_command(args):
    try:
        path_type, context = handle_context.get_command_context(args.directory)
        acls_ls.exec_command(args, path_type, context)
    except CustomError as e:
        logger.log_error(str(e), e.status_code)


def rm_command(args):
    try:
        path_type, context = handle_context.get_command_context(args.directory)
        acls_rm.exec_command(args, path_type, context)
    except CustomError as e:
        logger.log_error(str(e), e.status_code)


def get_command(args):
    try:
        path_type, context = handle_context.get_command_context(args.directory)
        acls_get.exec_command(args, path_type, context)
    except CustomError as e:
        logger.log_error(str(e), e.status_code)


def set_command(args):
    try:
        path_type, context = handle_context.get_command_context(args.directory)
        acls_set.exec_command(args, path_type, context)
    except CustomError as e:
        logger.log_error(str(e), e.status_code)
