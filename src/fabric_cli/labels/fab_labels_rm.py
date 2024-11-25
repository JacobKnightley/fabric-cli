import json

from fabric_cli import logger, constant
from fabric_cli.commands import Command
from fabric_cli.context import Context
from fabric_cli.utils import fab_ui as ui
from fabric_cli.utils import fab_mem_store as mem_store
from fabric_cli.client import fab_api_labels as api_labels
from fabric_cli.utils.fab_custom_exception import CustomError




def exec_command(args, path_type, context):
    if context["type"] == constant.CONTEXT_TYPE_ITEM:
        _rm_label_item(context["item_name"], context["workspace_name"], args)
    else:
        raise CustomError("Only supported for Item", constant.ERROR_NOT_SUPPORTED)


def _rm_label_item(item, workspace_name, args):
    if not (args.force or ui.prompt_confirm()):
        logger.log_warning(
            constant.WARNING_OPERATION_CANCELLED, f"label {args.labels_command}"
        )
        return

    tenant_id = Context().get_tenant_id()
    workspace_id = mem_store.get_workspace_id(tenant_id, workspace_name)
    item_id = mem_store.get_item_id(tenant_id, workspace_id, item)

    name, item_type = item.split(".", 1)
    payload = json.dumps({"items": [{"id": item_id, "type": item_type}]})

    ui.print_grey("Removing label...")
    response = api_labels.remove_sensi_labels(args, payload)

    if response.status_code == 403:
        logger.log_warning(
            f"Not sufficient permissions to perform this operation",
            f"label {args.labels_command}",
        )
    elif response.status_code == 200:
        ui.print_done("Label removed")
