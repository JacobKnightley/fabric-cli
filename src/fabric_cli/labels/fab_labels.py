from fabric_cli import logger
from fabric_cli.utils import fab_ui as ui
from fabric_cli.utils import fab_handle_context as handle_context
from fabric_cli.utils.fab_custom_exception import CustomError
from fabric_cli.labels import fab_labels_set as labels_set
from fabric_cli.labels import fab_labels_rm as labels_rm


def set_command(args):
    try:
        path_type, context = handle_context.get_command_context(args.directory)
        labels_set.exec_command(args, path_type, context)
    except CustomError as e:
        logger.log_error(str(e), e.status_code)


def rm_command(args):
    try:
        path_type, context = handle_context.get_command_context(args.directory)
        labels_rm.exec_command(args, path_type, context)
    except CustomError as e:
        logger.log_error(str(e), e.status_code)


# Utils
def _handle_response(response, COMMAND, item):
    if response.status_code == 403:
        logger.log_warning(f"{COMMAND} Not sufficient scopes to perform this operation")
    elif response.status_code in (200):
        data = response.text
        statuses = [item["status"] for item in data.get("itemsChangeLabelStatus", [])]
        ui.print_done(f"{COMMAND} label to '{item}' '{statuses}'")
