import json

from fabric_cli import logger, constant, state_config
from fabric_cli.context import Context
from fabric_cli.utils import fab_ui as ui
from fabric_cli.utils import fab_mem_store as mem_store
from fabric_cli.labels import fab_labels as labels
from fabric_cli.client import fab_api_labels as api_labels


COMMAND = "label set"


def exec_command(args, path_type, context):
    if context["type"] == constant.CONTEXT_TYPE_ITEM:
        _set_label_item(context["item_name"], context["workspace_name"], args)
    else:
        logger.log_warning(f"{COMMAND} Supported only for items")


def _set_label_item(item, workspace_name, args):
    if not (args.force or ui.prompt_confirm()):
        logger.log_warning(f"{COMMAND} {constant.WARNING_OPERATION_CANCELLED}")
        return

    tenant_id = Context().get_tenant_id()
    workspace_id = mem_store.get_workspace_id(tenant_id, workspace_name)
    item_id = mem_store.get_item_id(tenant_id, workspace_id, item)

    name, item_type = item.split(".", 1)
    label_id = _get_id_by_name(args)

    if label_id is None:
        logger.log_warning(f"Id not found for label '{args.name}'")
        ui.print_grey(
            f"Labels definition ({state_config.get_config(constant.FAB_DEFINITION_LABELS)})"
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
    labels._handle_response(response, "Label set")


# Utils
def _get_id_by_name(args):
    with open(args.json, "r") as file:
        data = json.load(file)

    for label in data.get("labels", []):
        if label.get("name") == args.name:
            return label.get("id")

    return None
