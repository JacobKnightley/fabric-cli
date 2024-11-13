import json

from fabric_cli import logger, constant
from fabric_cli.context import Context
from fabric_cli.utils import fab_ui as ui
from fabric_cli.utils import fab_mem_store as mem_store
from fabric_cli.client import fab_api_workspace as api_workspaces


def exec_command(args, path_type, context):

    if context["type"] == constant.CONTEXT_TYPE_WORKSPACE:
        _set_acls_workspace(context["workspace_name"], args)
    else:
        logger.log_warning("Only supported for Workspace", f"acl {args.acls_command}")


def _set_acls_workspace(workspace_name, args):
    if not (args.force or ui.prompt_confirm()):
        logger.log_warning(
            constant.WARNING_OPERATION_CANCELLED, f"acl {args.acls_command}"
        )
        return

    args.ws_id = mem_store.get_workspace_id(Context().get_tenant_id(), workspace_name)

    response = api_workspaces.acl_list_from_workspace(args)

    if response.status_code in (200, 201):
        ws_acls = response.text
        if ws_acls:
            if args.identity in ws_acls:
                logger.log_warning(
                    "The provided principal already has a role assigned in the workspace",
                    f"acl {args.acls_command}",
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

    ui.print_grey(f"Adding ACL to '{workspace_name}'...")
    response = api_workspaces.acl_add_to_workspace(args, payload)

    if response.status_code in (200, 201):
        ui.print_done("ACL set")
