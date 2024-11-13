from fabric_cli import constant, logger
from fabric_cli.commands import Command
from fabric_cli.utils import fab_handle_context as handle_context
from fabric_cli.acls import fab_acls_ls as acls_ls
from fabric_cli.acls import fab_acls_rm as acls_rm
from fabric_cli.acls import fab_acls_get as acls_get
from fabric_cli.acls import fab_acls_set as acls_set
from fabric_cli.utils.fab_error_parser import handle_custom_exceptions


@handle_custom_exceptions(Command.ACL_LS.value)
def ls_command(args):
    path_type, context = handle_context.get_command_context(args.path)
    # if context["type"] != constant.CONTEXT_TYPE_ONELAKE:
    #     logger.log_warning(
    #         constant.WARNING_FABRIC_ADMIN_ROLE, f"acl {args.acls_command}"
    #     )
    acls_ls.exec_command(args, path_type, context)


@handle_custom_exceptions(Command.ACL_RM.value)
def rm_command(args):
    path_type, context = handle_context.get_command_context(args.path)
    # logger.log_warning(constant.WARNING_FABRIC_ADMIN_ROLE, f"acl {args.acls_command}")
    acls_rm.exec_command(args, path_type, context)


@handle_custom_exceptions(Command.ACL_GET.value)
def get_command(args):
    path_type, context = handle_context.get_command_context(args.path)
    # logger.log_warning(constant.WARNING_FABRIC_ADMIN_ROLE, f"acl {args.acls_command}")
    acls_get.exec_command(args, path_type, context)


@handle_custom_exceptions(Command.ACL_SET.value)
def set_command(args):
    path_type, context = handle_context.get_command_context(args.path)
    # logger.log_warning(constant.WARNING_FABRIC_ADMIN_ROLE, f"acl {args.acls_command}")
    acls_set.exec_command(args, path_type, context)
