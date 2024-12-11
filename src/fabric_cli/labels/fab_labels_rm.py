import json

from fabric_cli.core import fab_logger, fab_constant
from fabric_cli.core.fab_hiearchy import (
    Item,
)
from fabric_cli.utils import fab_ui as utils_ui
from fabric_cli.utils.fab_custom_exception import CustomError

from fabric_cli.client import fab_api_labels as api_labels


def exec_command(args, context):
    if isinstance(context, Item):
        _rm_label_item(context, args)
    else:
        raise CustomError("Only supported for Item", fab_constant.ERROR_NOT_SUPPORTED)


# Items


def _rm_label_item(item: Item, args):
    if not (args.force or utils_ui.prompt_confirm()):
        fab_logger.log_warning(
            fab_constant.WARNING_OPERATION_CANCELLED, f"label {args.labels_command}"
        )
        return

    item_id = item.get_id()
    item_type = item.get_item_type().value

    payload = json.dumps({"items": [{"id": item_id, "type": item_type}]})

    utils_ui.print_grey("Removing label...")
    response = api_labels.remove_sensi_labels(args, payload)

    if response.status_code == 403:
        fab_logger.log_warning(
            f"Not sufficient permissions to perform this operation",
            f"label {args.labels_command}",
        )
    elif response.status_code == 200:
        utils_ui.print_done("Label removed")
