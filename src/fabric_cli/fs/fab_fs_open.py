import webbrowser

from fabric_cli.core import fab_logger
from fabric_cli.core import fab_constant
from fabric_cli.core.fab_commands import Command
from fabric_cli.core.fab_hiearchy import (
    FabricElement,
    Tenant,
    Workspace,
    Item,
    OneLakeItem,
)
from fabric_cli.core.fab_types import ItemType, uri_mapping
from fabric_cli.utils import fab_ui as ui
from fabric_cli.utils.fab_auth import FabAuth
from fabric_cli.utils import fab_mem_store as mem_store
from fabric_cli.utils.fab_custom_exception import CustomError


COMMAND = "open"


def exec_command(args, context: FabricElement):

    if FabAuth()._get_auth_property(fab_constant.FAB_AUTH_MODE) != "user":
        fab_logger.log_error("Only supported with user authentication", COMMAND)
        return

    if isinstance(context, Workspace):
        _open_workspace(context)
    elif isinstance(context, Item):
        _open_item(context)
    else:
        raise CustomError(
            "Only supported for Workspace and Item", fab_constant.ERROR_NOT_SUPPORTED
        )


def _open_workspace(workspace: Workspace):
    workspace_id = workspace.get_id()
    workspace_name = workspace.get_name()

    if workspace_id:
        url = f"{fab_constant.WEB_URI}/{workspace_id}/list?experience={fab_constant.FAB_DEFAULT_EXPERIENCE}"
        _open_in_browser(url, workspace_name)


def _open_item(item: Item):
    """Open the specified item in the browser."""
    workspace_id = item.get_workspace_id()
    item_id = item.get_id()

    if workspace_id and item_id:
        url = f"{fab_constant.WEB_URI}/{workspace_id}/{uri_mapping.get(item.get_item_type(), '')}/{item_id}/?experience={fab_constant.FAB_DEFAULT_EXPERIENCE}"
        _open_in_browser(url, item)


# Utils
def _open_in_browser(url, name):
    ui.print_grey(f"Opening '{name}' in the web browser...")
    webbrowser.open_new(url)
