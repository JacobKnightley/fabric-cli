import json

from fabric_cli import logger, constant
from fabric_cli.context import Context
from fabric_cli.utils import fab_ui as ui
from fabric_cli.utils import fab_mem_store as mem_store
from fabric_cli.client import fab_api_workspace as api_workspaces


COMMAND = f"acl {ui.get_os_specific_command('rm')}:"


def exec_command(args, path_type, context):

    if not (args.f or ui.prompt_confirm()):
        logger.log_warning(f"{COMMAND} {constant.WARNING_OPERATION_CANCELLED}")
        return

    if context["type"] == constant.CONTEXT_TYPE_WORKSPACE:
        _rm_acls_workspace(context["workspace_name"], args)
    else:
        logger.log_warning(f"{COMMAND} Not supported (only workspaces)")


def _rm_acls_workspace(workspace_name, args):
    #try:
        identity = args.identity
        args.ws_id = mem_store.get_workspace_id(
            Context().get_tenant_id(), workspace_name
        )
        response = api_workspaces.acl_list_from_workspace(args)
        
        data = json.loads(response.text)
        is_valid, matching_id = _validate_identity(identity, data)

        if is_valid:
            ui.print_grey(f"Deleting '{identity}' identity from workspace...")
            args.id = matching_id
            response = api_workspaces.acl_delete_from_workspace(args)

            if response.status_code == 200:
                ui.print_done(f"Completed")
        else:
            logger.log_warning(f"{COMMAND} '{identity}' not found")

    #except Exception as e:
    #    logger.log_error(f"{COMMAND} {e}")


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
