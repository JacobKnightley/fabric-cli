import json

from fabric_cli.core import fab_logger, fab_constant as constant
from fabric_cli.core import fab_constant
from fabric_cli.core.fab_hiearchy import (
    FabricElement,
    Workspace,
)
from fabric_cli.utils import fab_ui as utils_ui
from fabric_cli.utils.fab_custom_exception import CustomError

from fabric_cli.client import fab_api_workspace as api_workspaces


def exec_command(args, context: FabricElement):

    if isinstance(context, Workspace):
        _rm_acls_workspace(context, args)
    else:
        raise CustomError("Only supported for workspaces", constant.ERROR_NOT_SUPPORTED)


# Workspaces


def _rm_acls_workspace(workspace: Workspace, args):

    if not (args.force or utils_ui.prompt_confirm()):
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
        utils_ui.print_grey(f"Deleting ACL from '{workspace.get_name()}'...")
        args.id = matching_id
        response = api_workspaces.acl_delete_from_workspace(args)

        if response.status_code == 200:
            utils_ui.print_done(f"ACL removed")
    else:
        raise CustomError(f"'{identity}' identity not found", constant.ERROR_NOT_FOUND)


# Utils
def _validate_identity(identity, data):

    for item in data["value"]:
        upn = (
            item["principal"].get("userDetails", {}).get("userPrincipalName")
        )
        spn_client_id = (
            item["principal"].get("servicePrincipalDetails", {}).get("aadAppId")
        )
        group_name = (
            item["principal"].get("displayName", {})
        )
        object_id = (
            item["principal"].get("id", {})
        )

        if upn == identity or spn_client_id == identity or object_id == identity or group_name == identity:
            return True, item["id"]
    return False, None
