import json

from fabric_cli import logger, state_config, constant
from fabric_cli.utils import fab_ui as ui
from fabric_cli.utils import fab_handle_context as handle_context
from fabric_cli.utils.fab_custom_exception import CustomError
from fabric_cli.labels import fab_labels_set as labels_set
from fabric_cli.labels import fab_labels_rm as labels_rm
from fabric_cli.commands import Command


def set_command(args):
    try:
        path_type, context = handle_context.get_command_context(args.path)
        exists = _read_labels_definition(args)
        if exists:
            ui.print_warning("Requires Fabric admin role")
            labels_set.exec_command(args, path_type, context)
    except CustomError as e:
        _log_exception(e, Command.LABEL_SET.value)


def rm_command(args):
    try:
        path_type, context = handle_context.get_command_context(args.path)
        exists = _read_labels_definition(args)
        if exists:
            ui.print_warning("Requires Fabric admin role")
            labels_rm.exec_command(args, path_type, context)
    except CustomError as e:
        _log_exception(e, Command.LABEL_RM.value)


# Utils
def _handle_response(response, success_text):
    if response.status_code == 403:
        logger.log_warning(f"Not sufficient permissions to perform this operation")
    elif response.status_code == 200:
        # data = json.loads(response.text)
        # if isinstance(data, dict) and isinstance(
        #     data.get("itemsChangeLabelStatus", []), list
        # ):
        #     statuses = [
        #         item["status"]
        #         for item in data.get("itemsChangeLabelStatus", [])
        #         if isinstance(item, dict)
        #     ]

        #     if "Succeeded" in statuses:
        ui.print_done(success_text)


def _read_labels_definition(args):
    args.json = state_config.get_config(constant.FAB_DEFINITION_LABELS)
    if not args.json:
        logger.log_warning("Label definitions for CLI not set")
        ui.print_grey("Run '$config set fab_definition_labels <json_path>'")
        return False
    return True


def _log_exception(e, command):
    if isinstance(e, CustomError):
        logger.log_error(str(e), command)
    else:
        raise
