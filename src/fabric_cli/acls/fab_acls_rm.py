import json

from fabric_cli.core import fab_logger, fab_constant as constant
from fabric_cli.core import fab_constant
from fabric_cli.core.fab_hiearchy import (
    FabricElement,
    Tenant,
    Workspace,
    Item,
    OneLakeItem,
)
from fabric_cli.utils import fab_ui as ui
from fabric_cli.client import fab_api_workspace as api_workspaces
from fabric_cli.core.fab_commands import Command
from fabric_cli.utils.fab_custom_exception import CustomError


def exec_command(args, context: FabricElement):

    if isinstance(context, Workspace):
        _rm_acls_workspace(context, args)
    else:
        raise CustomError("Only supported for workspaces", constant.ERROR_NOT_SUPPORTED)


def _rm_acls_workspace(workspace: Workspace, args):

    if not (args.force or ui.prompt_confirm()):
        fab_logger.log_warning(
            fab_constant.WARNING_OPERATION_CANCELLED, args.command_path
        )
        return

    identity = args.identity
    args.ws_id = workspace.get_id()
    response = api_workspaces.acl_list_from_workspace(args)

    data = json.loads(response.text)
    is_valid, matching_id = _validate_identity(identity, data)

    if is_valid:
        ui.print_grey(f"Deleting ACL from '{workspace.get_name()}'...")
        args.id = matching_id
        response = api_workspaces.acl_delete_from_workspace(args)

        if response.status_code == 200:
            ui.print_done(f"ACL removed")
    else:
        raise CustomError(f"'{identity}' not found", constant.ERROR_NOT_FOUND)


# Utils
def _validate_identity(identity, data):

    for item in data["value"]:
        user_principal_name = (
            item["principal"].get("userDetails", {}).get("userPrincipalName")
        )
        aad_app_id = (
            item["principal"].get("servicePrincipalDetails", {}).get("aadAppId")
        )

        if user_principal_name == identity or aad_app_id == identity:
            return True, item["id"]
    return False
