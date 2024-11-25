import json

from fabric_cli import logger, constant
from fabric_cli.commands import Command
from fabric_cli.context import Context
from fabric_cli.utils import fab_ui as ui
from fabric_cli.utils import fab_itemtype as types
from fabric_cli.utils import fab_mem_store as mem_store
from fabric_cli.client import fab_api_workspace as api_workspaces
from fabric_cli.client import fab_api_item as api_items
from fabric_cli.client import fab_api_onelake as api_onelake
from fabric_cli.utils.fab_custom_exception import CustomError


def exec_command(args, path_type, context):

    context_type_functions = {
        constant.CONTEXT_TYPE_WORKSPACE: lambda: _ls_acls_workspace(
            context["workspace_name"], args
        ),
        constant.CONTEXT_TYPE_ITEM: lambda: _ls_acls_item(
            context["item_name"], context["workspace_name"], args
        ),
        constant.CONTEXT_TYPE_ONELAKE: lambda: _ls_acls_onelake(context, args),
    }

    context_function = context_type_functions.get(context["type"])
    if context_function:
        context_function()
    else:
        raise CustomError("Not supported at root level", constant.ERROR_NOT_SUPPORTED)


def _ls_acls_workspace(workspace_name, args):

    show_details = bool(args.long)
    workspace_id = mem_store.get_workspace_id(Context().get_tenant_id(), workspace_name)

    args.ws_id = workspace_id
    response = api_workspaces.acl_list_from_workspace(args)

    data = json.loads(response.text)
    ws_acls = data["value"]

    if ws_acls:
        sorted_acls = []

        for acl in ws_acls:
            principal = acl.get("principal", {})
            user_details = principal.get("userDetails")
            service_principal_details = principal.get("servicePrincipalDetails")
            group_details = principal.get("groupDetails")

            identity = None
            if user_details:
                identity = user_details.get("userPrincipalName")
            elif service_principal_details:
                identity = service_principal_details.get("aadAppId")
            elif group_details:
                identity = group_details.get("groupType")

            sorted_acls.append(
                {
                    "name": principal.get("displayName", "Unknown"),
                    "type": principal.get("type", "Unknown"),
                    "identity": identity,
                    "objectId": acl.get("id", "Unknown"),
                    "acl": acl.get("role", "Unknown"),
                }
            )
        sorted_acls = sorted(sorted_acls, key=lambda acl: acl["acl"])
        columns = (
            ["acl", "identity", "type", "objectId", "name"]
            if show_details
            else ["acl", "identity", "type"]
        )
        ui.print_entries_unix_style(sorted_acls, columns, header=True)


def _ls_acls_item(item, workspace_name, args):

    show_details = bool(args.long)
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

        sorted_acls = sorted(sorted_acls, key=lambda acl: acl["acl"])
        columns = (
            ["acl", "identity", "type", "id", "name"]
            if show_details
            else ["acl", "identity", "type"]
        )
        ui.print_entries_unix_style(sorted_acls, columns, header=True)


def _ls_acls_onelake(context, args):

    item = context["item_name"]
    item_name, item_type = item.split(".", 1)

    if types.FabricItemType(item_type) != types.FabricItemType.LAKEHOUSE:
        raise CustomError("Only supported for Lakehouse", constant.ERROR_NOT_SUPPORTED)

    logger.log_warning("Requires data access roles enabled", args.command_path)

    show_details = bool(args.long)
    workspace_name = context["workspace_name"]
    workspace_id = context["workspace_id"]
    item_id = context["item_id"]

    args.ws_id = workspace_id
    args.id = item_id

    try:
        response = api_onelake.acl_list_data_access_roles(args)

        data = json.loads(response.text)

        if response.status_code == 200:
            access_details = data["value"]

            if access_details:
                sorted_acls = []

            for rbac in access_details:
                name = rbac["name"]
                decisionRules = rbac["decisionRules"]

                # Safely access "microsoftEntraMembers" and "fabricItemMembers"
                microsoft_en_a_members = [
                    {"identity": member["objectId"], "type": "microsoftEntraMember"}
                    for member in rbac["members"].get("microsoftEntraMembers", [])
                ]
                fabric_item_members = [
                    {"identity": member["sourcePath"], "type": "fabricItemMember"}
                    for member in rbac["members"].get("fabricItemMembers", [])
                ]

                # Append the members to sorted_acls
                for member in microsoft_en_a_members:
                    sorted_acls.append(
                        {
                            "identity": member["identity"],
                            "details": decisionRules,
                            "acl": name,
                            "type": member[
                                "type"
                            ],  # Add the type for microsoftEntraMember
                        }
                    )

                for member in fabric_item_members:
                    sorted_acls.append(
                        {
                            "identity": member["identity"],
                            "details": decisionRules,
                            "acl": name,
                            "type": member["type"],  # Add the type for fabricItemMember
                        }
                    )

            sorted_acls = sorted(sorted_acls, key=lambda acl: acl["acl"])
            columns = (
                ["acl", "identity", "type", "details"]
                if show_details
                else ["acl", "identity", "type"]
            )
            ui.print_entries_unix_style(sorted_acls, columns, header=True)

    except CustomError as e:
        if (
            e.status_code == 400
            and "UniversalSecurityFeatureDisabledForWorkspace" in str(e)
        ):
            logger.log_error(
                f"Universal security disabled in '{item}'",
                args.command_path,
            )
            ui.print_grey(f"→ '$open /{workspace_name}/{item}' and enable it")
        else:
            raise
