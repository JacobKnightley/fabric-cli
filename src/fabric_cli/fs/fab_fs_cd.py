from fabric_cli import logger, constant
from fabric_cli.commands import Command
from fabric_cli.context import Context
from fabric_cli.utils import fab_ui as ui
from fabric_cli.utils import fab_mem_store as mem_store
from fabric_cli.utils.fab_custom_exception import CustomError




def exec_command(args, path_type, context):

    context_type_functions = {
        constant.CONTEXT_TYPE_TENANT: lambda: _change_to_tenant(),
        constant.CONTEXT_TYPE_WORKSPACE: lambda: _change_to_workspace(
            context["workspace_name"]
        ),
        constant.CONTEXT_TYPE_ITEM: lambda: _change_to_item(
            context["item_name"], context["workspace_name"]
        ),
    }

    context_function = context_type_functions.get(context["type"])
    if context_function:
        context_function()
    else:
        raise CustomError("Not supported")


def _change_to_tenant():
    Context().clear_workspace()
    Context().clear_item()

    ui.print_done("Switched to root")


def _change_to_workspace(workspace_name):
    workspace_id = mem_store.get_workspace_id(
        tenant_id=Context().get_tenant_id(), name=workspace_name
    )

    Context().clear_item()
    Context().set_workspace(workspace_id=workspace_id, workspace_name=workspace_name)

    ui.print_done(f"Switched to: '{workspace_name}'")


def _change_to_item(item, workspace_name):
    tenant_id = Context().get_tenant_id()
    workspace_id = mem_store.get_workspace_id(tenant_id=tenant_id, name=workspace_name)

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
