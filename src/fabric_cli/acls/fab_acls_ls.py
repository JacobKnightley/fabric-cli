import json

from fabric_cli import logger, constant
from fabric_cli.context import Context
from fabric_cli.utils import fab_ui as ui
from fabric_cli.utils import fab_itemtype as types
from fabric_cli.utils import fab_mem_store as mem_store
from fabric_cli.client import fab_api_workspace as api_workspaces
from fabric_cli.client import fab_api_item as api_items
from fabric_cli.client import fab_api_onelake as api_onelake


COMMAND = f"acl {ui.get_os_specific_command('ls')}:"


def exec_command(args, path_type, context):
    if context["type"] == constant.CONTEXT_TYPE_WORKSPACE:
        ui.print_warning("Requires Fabric admin role to view")
        _ls_acls_workspace(context["workspace_name"], args)
    elif context["type"] == constant.CONTEXT_TYPE_ITEM:
        ui.print_warning("Requires Fabric admin role to view")
        _ls_acls_item(context["item_name"], context["workspace_name"], args)
    elif context["type"] == constant.CONTEXT_TYPE_ONELAKE:
        _ls_acls_onelake(context, args)
    else:
        logger.log_warning(f"{COMMAND} Not supported")


def _ls_acls_workspace(workspace_name, args):
    """Display workspace access control lists."""
    try:
        show_details = bool(args.l)
        workspace_id = mem_store.get_workspace_id(
            Context().get_tenant_id(), workspace_name
        )

        args.ws_id = workspace_id
        response = api_workspaces.acl_list_from_workspace(args)

        data = json.loads(response.text)
        ws_acls = data["value"]

        if ws_acls:
            sorted_acls = []

            for acl in ws_acls:
                principal = acl["principal"]
                sorted_acls.append(
                    {
                        "name": principal["displayName"],
                        "type": principal["type"],
                        "identity": principal.get("userDetails")["userPrincipalName"]
                        or principal.get("servicePrincipalDetails")["aadAppId"]
                        or principal.get("groupDetails")["groupType"],
                        "id": acl["id"],
                        "acl": acl["role"],
                    }
                )

            sorted_acls = sorted(sorted_acls, key=lambda acl: acl["acl"])
            columns = (
                ["acl", "identity", "type", "id", "name"]
                if show_details
                else ["acl", "identity", "type"]
            )

            ui.print_entries_unix_style(sorted_acls, columns, header=True)
    except Exception as e:
        logger.log_error(f"{COMMAND} {e}")


def _ls_acls_item(item, workspace_name, args):
    """Display item access control lists."""
    try:
        show_details = bool(args.l)
        tenant_id = Context().get_tenant_id()

        workspace_id = mem_store.get_workspace_id(tenant_id, workspace_name)
        item_id = mem_store.get_item_id(tenant_id, workspace_id, item)

        args.ws_id = workspace_id
        args.id = item_id
        response = api_items.acl_list_from_item(args)

        data = json.loads(response.text)
        access_details = data["accessDetails"]

        if access_details:
            sorted_acls = []

            for acl in access_details:
                principal = acl["principal"]
                itemAccessDetails = acl["itemAccessDetails"]
                sorted_acls.append(
                    {
                        "name": principal["displayName"],
                        "type": principal["type"],
                        "identity": principal.get("userDetails")["userPrincipalName"]
                        or principal.get("servicePrincipalDetails")["aadAppId"]
                        or principal.get("groupDetails")["groupType"],
                        "id": principal["id"],
                        "acl": itemAccessDetails["permissions"],
                    }
                )

            # Sort by acl
            sorted_acls = sorted(sorted_acls, key=lambda acl: acl["acl"])
            columns = (
                ["acl", "identity", "type", "id", "name"]
                if show_details
                else ["acl", "identity", "type"]
            )

            ui.print_entries_unix_style(sorted_acls, columns, header=True)
    except Exception as e:
        logger.log_error(f"{COMMAND} {e}")


def _ls_acls_onelake(context, args):
    """Display OneLake access control lists for Lakehouse."""
    try:
        item = context["item_name"]
        item_name, item_type = item.split(".", 1)

        if types.FabricItemType(item_type) != types.FabricItemType.LAKEHOUSE:
            logger.log_warning(f"{COMMAND} Only supported within Lakehouse")
            return

        ui.print_warning("Data access roles must be enabled in the lakehouse")

        show_details = bool(args.l)
        workspace_id = context["workspace_id"]
        item_id = context["item_id"]

        args.ws_id = workspace_id
        args.id = item_id
        response = api_onelake.acl_list_data_access_roles(args)

        data = json.loads(response.text)
        access_details = data["value"]

        if access_details:
            sorted_acls = []

        for rbac in access_details:
            name = rbac["name"]
            decisionRules = rbac["decisionRules"]
            microsoft_en_a_members = [
                member["objectId"]
                for member in rbac["members"]["microsoftEntraMembers"]
            ]
            fabric_item_members = [
                member["sourcePath"] for member in rbac["members"]["fabricItemMembers"]
            ]

            for objectId in microsoft_en_a_members:
                sorted_acls.append(
                    {
                        "identity": objectId,
                        "details": decisionRules,
                        "acl": name,
                    }
                )

        # Sort by acl
        sorted_acls = sorted(sorted_acls, key=lambda acl: acl["acl"])
        columns = (
            ["acl", "identity", "details"] if show_details else ["acl", "identity"]
        )

        ui.print_entries_unix_style(sorted_acls, columns, header=True)
    except Exception as e:
        logger.log_error(f"{COMMAND} {e}")
