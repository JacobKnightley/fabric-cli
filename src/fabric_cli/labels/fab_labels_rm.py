import json

from fabric_cli import logger, constant
from fabric_cli.context import Context
from fabric_cli.utils import fab_ui as ui
from fabric_cli.utils import fab_mem_store as mem_store
from fabric_cli.labels import fab_labels as labels
from fabric_cli.client import fab_api_labels as api_labels


COMMAND = f"label {ui.get_os_specific_command('rm')}:"


def exec_command(args, path_type, context):
    if not (args.f or ui.prompt_confirm()):
        logger.log_warning(f"{COMMAND} {constant.WARNING_OPERATION_CANCELLED}")
        return

    if context["type"] == constant.CONTEXT_TYPE_ITEM:
        _rm_label_item(context["item_name"], context["workspace_name"], args)
    else:
        logger.log_warning(f"{COMMAND} Not supported (only items)")


def _rm_label_item(item, workspace_name, args):
    try:
        tenant_id = Context().get_tenant_id()
        workspace_id = mem_store.get_workspace_id(tenant_id, workspace_name)
        item_id = mem_store.get_item_id(tenant_id, workspace_id, item)

        name, item_type = item.split(".", 1)
        payload = json.dumps({"items": [{"id": item_id, "type": item_type}]})

        ui.print_grey("Removing label..")
        response = api_labels.remove_sensi_labels(args, payload)

        labels._handle_response(response, COMMAND, item)
    except Exception as e:
        logger.log_error(f"{COMMAND} {e}")
