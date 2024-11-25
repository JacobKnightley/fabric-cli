from fabric_cli.core import fab_constant, fab_logger
from fabric_cli.core import fab_state_config
from fabric_cli.utils import fab_ui as ui
from fabric_cli.utils import fab_handle_context as handle_context
from fabric_cli.utils.fab_custom_exception import CustomError
from fabric_cli.labels import fab_labels_set as labels_set
from fabric_cli.labels import fab_labels_rm as labels_rm
from fabric_cli.core.fab_commands import Command
from fabric_cli.utils.fab_error_parser import handle_custom_exceptions


@handle_custom_exceptions()
def set_command(args):
    context = handle_context.get_command_context(args.path)
    context.check_command_support(Command.LABEL_SET)
    exists = _read_labels_definition(args)
    if exists:
        # ui.print_warning("Requires Fabric admin role")
        labels_set.exec_command(args, context)


@handle_custom_exceptions()
def rm_command(args):
    context = handle_context.get_command_context(args.path)
    context.check_command_support(Command.LABEL_RM)
    exists = _read_labels_definition(args)
    if exists:
        # ui.print_warning("Requires Fabric admin role")
        labels_rm.exec_command(args, context)


# Utils
def _read_labels_definition(args):
    args.input = fab_state_config.get_config(fab_constant.FAB_DEFINITION_LABELS)
    if not args.input:
        fab_logger.log_warning(
            "Label definitions for CLI not set", f"label {args.labels_command}"
        )
        ui.print_grey("Run '$config set fab_definition_labels <json_path>'")
        return False
    return True
