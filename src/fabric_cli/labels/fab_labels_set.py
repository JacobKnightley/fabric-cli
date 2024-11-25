import json

from fabric_cli.core import fab_constant, fab_logger
from fabric_cli.core.fab_hiearchy import (
    FabricElement,
    Tenant,
    Workspace,
    Item,
    OneLakeItem,
)
from fabric_cli.core import fab_state_config
from fabric_cli.utils import fab_ui as ui
from fabric_cli.client import fab_api_labels as api_labels
from fabric_cli.core.fab_commands import Command
from fabric_cli.utils.fab_custom_exception import CustomError


def exec_command(args, context):
    if isinstance(context, Item):
        _set_label_item(context, args)
    else:
        raise CustomError("Only supported for Item", fab_constant.ERROR_NOT_SUPPORTED)


def _set_label_item(item: Item, args):
    if not (args.force or ui.prompt_confirm()):
        fab_logger.log_warning(
            fab_constant.WARNING_OPERATION_CANCELLED, args.command_path
        )
        return

    item_id = item.get_id()
    item_type = item.get_item_type()
    label_id = _get_id_by_name(args)

    if label_id is None:
        fab_logger.log_warning(
            f"Id not found for label '{args.name}'", args.command_path
        )
        ui.print_grey(
            f"Label definitions ({fab_state_config.get_config(fab_constant.FAB_DEFINITION_LABELS)})"
        )
        return

    payload = json.dumps(
        {
            "items": [{"id": item_id, "type": item_type}],
            "labelId": label_id,
            "assignmentMethod": "Standard",
        }
    )

    ui.print_grey(f"Setting '{args.name}' label...")
    response = api_labels.set_sensi_labels(args, payload)

    if response.status_code == 403:
        fab_logger.log_warning(
            f"Not sufficient permissions to perform this operation",
            f"label {args.labels_command}",
        )
    elif response.status_code == 200:
        ui.print_done("Label sety")


# Utils
def _get_id_by_name(args):
    with open(args.input, "r") as file:
        data = json.load(file)

    for label in data.get("labels", []):
        if label.get("name") == args.name:
            return label.get("id")

    return None
