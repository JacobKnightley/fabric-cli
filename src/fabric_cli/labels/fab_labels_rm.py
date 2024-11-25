import json

from fabric_cli.core import fab_logger
from fabric_cli.core import fab_constant
from fabric_cli.core.fab_hiearchy import (
    FabricElement,
    Tenant,
    Workspace,
    Item,
    OneLakeItem,
)
from fabric_cli.utils import fab_ui as ui
from fabric_cli.client import fab_api_labels as api_labels
from fabric_cli.core.fab_commands import Command
from fabric_cli.utils.fab_custom_exception import CustomError


def exec_command(args, context):
    if isinstance(context, Item):
        _rm_label_item(context, args)
    else:
        raise CustomError("Only supported for Item", fab_constant.ERROR_NOT_SUPPORTED)


def _rm_label_item(item: Item, args):
    if not (args.force or ui.prompt_confirm()):
        fab_logger.log_warning(
            fab_constant.WARNING_OPERATION_CANCELLED, f"label {args.labels_command}"
        )
        return

    item_id = item.get_id()
    item_type = item.get_item_type()

    payload = json.dumps({"items": [{"id": item_id, "type": item_type}]})

    ui.print_grey("Removing label...")
    response = api_labels.remove_sensi_labels(args, payload)

    if response.status_code == 403:
        fab_logger.log_warning(
            f"Not sufficient permissions to perform this operation",
            f"label {args.labels_command}",
        )
    elif response.status_code == 200:
        ui.print_done("Label removed")
