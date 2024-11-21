from fabric_cli import logger, state_config, constant
from fabric_cli.utils import fab_ui as ui
from fabric_cli.utils import fab_handle_context as handle_context
from fabric_cli.utils.fab_custom_exception import CustomError
from fabric_cli.labels import fab_labels_set as labels_set
from fabric_cli.labels import fab_labels_rm as labels_rm
from fabric_cli.commands import Command
from fabric_cli.utils.fab_error_parser import handle_custom_exceptions


@handle_custom_exceptions(Command.LABEL_SET.value)
def set_command(args):
    path_type, context = handle_context.get_command_context(args.path)
    exists = _read_labels_definition(args)
    if exists:
        # ui.print_warning("Requires Fabric admin role")
        labels_set.exec_command(args, path_type, context)


@handle_custom_exceptions(Command.LABEL_RM.value)
def rm_command(args):
    path_type, context = handle_context.get_command_context(args.path)
    exists = _read_labels_definition(args)
    if exists:
        # ui.print_warning("Requires Fabric admin role")
        labels_rm.exec_command(args, path_type, context)


# Utils
def _read_labels_definition(args):
    args.input = state_config.get_config(constant.FAB_DEFINITION_LABELS)
    if not args.input:
        logger.log_warning(
            "Label definitions for CLI not set", f"label {args.labels_command}"
        )
        ui.print_grey("Run '$config set fab_definition_labels <json_path>'")
        return False
    return True
