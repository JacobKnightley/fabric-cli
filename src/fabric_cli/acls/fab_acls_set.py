import json

from fabric_cli.core import fab_logger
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
from fabric_cli.client import fab_api_onelake as api_onelake
from fabric_cli.utils.fab_custom_exception import CustomError


def exec_command(args, context: FabricElement):

    if isinstance(context, Workspace):
        _set_acls_workspace(context, args)
    else:
        raise CustomError(
            "Only supported for workspaces", fab_constant.ERROR_NOT_SUPPORTED
        )


def _set_acls_workspace(workspace: Workspace, args):
    if not (args.force or ui.prompt_confirm()):
        fab_logger.log_warning(
            fab_constant.WARNING_OPERATION_CANCELLED, args.command_path
        )
        return

    args.ws_id = workspace.get_id()

    response = api_workspaces.acl_list_from_workspace(args)

    if response.status_code in (200, 201):
        ws_acls = response.text
        if ws_acls:
            if args.identity in ws_acls:
                fab_logger.log_warning(
                    "The provided principal already has a role assigned in the workspace",
                    args.command_path,
                )
                if args.force or ui.prompt_confirm("Do you want to update it?"):
                    args.id = args.identity
                    payload = json.dumps({"role": args.role})
                    response = api_workspaces.acl_update_to_workspace(args, payload)

                    if response.status_code in (200, 201):
                        ui.print_done("ACL updated")

                    return

    payload = json.dumps(
        {
            "principal": {"id": args.identity, "type": "User"},
            "role": args.role,
        }
    )

    ui.print_grey(f"Adding ACL to '{workspace.get_name()}'...")
    response = api_workspaces.acl_add_to_workspace(args, payload)

    if response.status_code in (200, 201):
        ui.print_done("ACL set")
