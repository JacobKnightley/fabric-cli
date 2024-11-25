import json

from fabric_cli import logger, constant, state_config
from fabric_cli.commands import Command
from fabric_cli.context import Context
from fabric_cli.utils import fab_ui as ui
from fabric_cli.utils import fab_mem_store as mem_store
from fabric_cli.client import fab_api_labels as api_labels
from fabric_cli.utils.fab_custom_exception import CustomError




def exec_command(args, path_type, context):
    if context["type"] == constant.CONTEXT_TYPE_ITEM:
        _set_label_item(context["item_name"], context["workspace_name"], args)
    else:
        raise CustomError("Only supported for Item", constant.ERROR_NOT_SUPPORTED)


def _set_label_item(item, workspace_name, args):
    if not (args.force or ui.prompt_confirm()):
        logger.log_warning(constant.WARNING_OPERATION_CANCELLED, args.command_path)
        return

    tenant_id = Context().get_tenant_id()
    workspace_id = mem_store.get_workspace_id(tenant_id, workspace_name)
    item_id = mem_store.get_item_id(tenant_id, workspace_id, item)

    name, item_type = item.split(".", 1)
    label_id = _get_id_by_name(args)

    if label_id is None:
        logger.log_warning(f"Id not found for label '{args.name}'", args.command_path)
        ui.print_grey(
            f"Label definitions ({state_config.get_config(constant.FAB_DEFINITION_LABELS)})"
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
        logger.log_warning(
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
