from fabric_cli import logger, constant
from fabric_cli.context import Context
from fabric_cli.utils import fab_ui as ui
from fabric_cli.utils import fab_mem_store as mem_store


COMMAND = "cd (dir):"


def exec_command(args, path_type, context):
    if context["type"] == constant.CONTEXT_TYPE_TENANT:
        _change_to_tenant()
    elif context["type"] == constant.CONTEXT_TYPE_WORKSPACE:
        _change_to_workspace(context["workspace_name"])
    elif context["type"] == constant.CONTEXT_TYPE_ITEM:
        _change_to_item(context["item_name"], context["workspace_name"])
    elif context["type"] == constant.CONTEXT_TYPE_ONELAKE:
        logger.log_warning(f"{COMMAND} Not supported")


def _change_to_tenant():
    """Change to tenant or root."""
    try:
        Context().clear_workspace()
        Context().clear_item()

        ui.print_done("Switched to root")

    except Exception as e:
        logger.log_error(f"{COMMAND} {e}")


def _change_to_workspace(workspace_name):
    """Change to workspace."""
    try:
        workspace_id = mem_store.get_workspace_id(
            tenant_id=Context().get_tenant_id(), name=workspace_name
        )

        Context().clear_item()
        Context().set_workspace(
            workspace_id=workspace_id, workspace_name=workspace_name
        )

        ui.print_done(f"Switched to: '{workspace_name}'")

    except Exception as e:
        logger.log_error(f"{COMMAND} {e}")


def _change_to_item(item, workspace_name):
    """Change to item."""
    try:
        tenant_id = Context().get_tenant_id()

        workspace_id = mem_store.get_workspace_id(
            tenant_id=tenant_id, name=workspace_name
        )

        item_id = mem_store.get_item_id(
            tenant_id=tenant_id, workspace_id=workspace_id, item_name=item
        )
        name, item_type = item.split(".", 1)

        Context().set_item(
            item_parent_id=Context().get_tenant_id(),
            item_parent_name=workspace_name,
            item_parent_type="Workspace",
            item_id=item_id,
            item_type=item_type,
            item_name=item,
            item_path=None,
            item_properties=None,
        )

        ui.print_done(f"Switched to: '{item}'")

    except Exception as e:
        logger.log_error(f"{COMMAND} {e}")
