from fabric_cli.acls import fab_acls_get as acls_get
from fabric_cli.acls import fab_acls_ls as acls_ls
from fabric_cli.acls import fab_acls_rm as acls_rm
from fabric_cli.acls import fab_acls_set as acls_set
from fabric_cli.core.fab_commands import Command
from fabric_cli.utils import fab_handle_context as handle_context
from fabric_cli.utils.fab_error_parser import handle_custom_exceptions
from fabric_cli.utils.fab_util import set_command_context


@handle_custom_exceptions()
@set_command_context()
def ls_command(args):
    context = handle_context.get_command_context(args.path)
    context.check_command_support(Command.ACL_LS)
    acls_ls.exec_command(args, context)


@handle_custom_exceptions()
@set_command_context()
def rm_command(args):
    context = handle_context.get_command_context(args.path)
    context.check_command_support(Command.ACL_RM)
    acls_rm.exec_command(args, context)


@handle_custom_exceptions()
@set_command_context()
def get_command(args):
    context = handle_context.get_command_context(args.path)
    context.check_command_support(Command.ACL_GET)
    acls_get.exec_command(args, context)


@handle_custom_exceptions()
@set_command_context()
def set_command(args):
    context = handle_context.get_command_context(args.path)
    context.check_command_support(Command.ACL_SET)
    acls_set.exec_command(args, context)
