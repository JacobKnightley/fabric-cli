import json

from fabric_cli import logger, constant
from fabric_cli.context import Context
from fabric_cli.utils import fab_ui as ui
from fabric_cli.utils import fab_itemtype as types
from fabric_cli.utils import fab_mem_store as mem_store
from fabric_cli.client import fab_api_workspace as api_workspaces
from fabric_cli.client import fab_api_onelake as api_onelake


COMMAND = "acl set:"


def exec_command(args, path_type, context):

    if not (args.f or ui.prompt_confirm()):
        logger.log_warning(f"{COMMAND} {constant.WARNING_OPERATION_CANCELLED}")
        return

    if context["type"] == constant.CONTEXT_TYPE_WORKSPACE:
        _set_acls_workspace(context["workspace_name"], args)
    # elif context["type"] == constant.CONTEXT_TYPE_ITEM:
    #     _set_acls_item(context["item_name"], context["workspace_name"], args)
    # elif context["type"] == constant.CONTEXT_TYPE_ONELAKE:
    #     _set_acls_onelake(context, args)
    else:
        logger.log_warning(f"{COMMAND} Not supported (only workspaces)")


def _set_acls_workspace(workspace_name, args):
    try:

        # role = args.role

        # if not _valid_workspace_role(role):
        #     logger.log_warning(f"{COMMAND} Not a valid workspace role '{role}'")
        #     return

        payload = _read_json_from_file(args.i)
        args.ws_id = mem_store.get_workspace_id(
            Context().get_tenant_id(), workspace_name
        )
        # TODO move to identity
        payload = json.dumps(payload)

        ui.print_grey(f"Adding ACL to '{workspace_name}'...")
        response = api_workspaces.acl_add_to_workspace(args, payload)

        if response.status_code in (200, 201):
            ui.print_done("Completed")
    except Exception as e:
        # Check for 409-specific error in the exception message or error code
        if "Error 409" in str(
            e
        ) or "PrincipalAlreadyHasWorkspaceRolePermissions" in str(e):
            # TODO impl update
            logger.log_warning("Update TODO")
        else:
            logger.log_error(f"{COMMAND} {e}")


def _set_acls_onelake(context, args):
    try:
        item = context["item_name"]
        item_name, item_type = item.split(".", 1)

        if types.FabricItemType(item_type) != types.FabricItemType.LAKEHOUSE:
            logger.log_warning(f"{COMMAND} Only supported within Lakehouse")
            return

        workspace_id = context["workspace_id"]
        item_id = context["item_id"]
        item_name = context["item_name"]

        payload = _read_json_from_file(args.i)
        payload = json.dumps(payload)
        args.ws_id = workspace_id
        args.id = item_id

        ui.print_grey(f"Adding ACL to '{item_name}'...")
        response = api_onelake.acl_add_data_access_role(args, payload)

        if response.status_code in (200, 201):
            ui.print_done("Completed")
    except Exception as e:
        logger.log_error(f"{COMMAND} {e}")


# Utils
# TODO move to utils
def _read_json_from_file(file_path):
    """Read and return JSON data from a file."""
    with open(file_path, "r") as file:
        return json.load(file)


def _valid_workspace_role(role):
    valid_roles = {"Member", "Contributor", "Admin", "Viewer"}
    return role in valid_roles
