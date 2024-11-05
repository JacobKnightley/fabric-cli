import json, re

from fabric_cli import logger, constant
from fabric_cli.context import Context
from fabric_cli.utils import fab_ui as ui
from fabric_cli.utils import fab_itemtype as types
from fabric_cli.utils import fab_mem_store as mem_store
from fabric_cli.fs import fab_fs_get as fs_get
from fabric_cli.client import fab_api_workspace as api_workspaces
from fabric_cli.client import fab_api_item as api_items
from fabric_cli.client import fab_api_onelake as api_onelake


COMMAND = "acl get:"


def exec_command(args, path_type, context):
    if context["type"] == constant.CONTEXT_TYPE_WORKSPACE:
        ui.print_warning("Requires Fabric admin role to view")
        _get_acls_workspace(context["workspace_name"], args)
    elif context["type"] == constant.CONTEXT_TYPE_ITEM:
        ui.print_warning("Requires Fabric admin role to view")
        _get_acls_item(context["item_name"], context["workspace_name"], args)
    elif context["type"] == constant.CONTEXT_TYPE_ONELAKE:
        _get_acls_onelake(context, args)
    else:
        logger.log_warning(f"{COMMAND} Not supported")


def _get_acls_workspace(workspace_name, args):
    try:
        args.ws_id = mem_store.get_workspace_id(
            Context().get_tenant_id(), workspace_name
        )
        response = api_workspaces.acl_list_from_workspace(args)

        if response.status_code == 200:
            data = json.loads(response.text)
            workspace_def = _transform_json_workspace(data)

        json_path_response = _get_json_response(workspace_def, args.p)

        export_path = args.o
        if export_path:
            fs_get._get_output_local(workspace_name, json_path_response, args)
        else:
            if json_path_response:
                ui.print_grey(json_path_response)

    except Exception as e:
        logger.log_error(f"{COMMAND} {e}")


def _get_acls_item(item, workspace_name, args):
    try:
        tenant_id = Context().get_tenant_id()

        workspace_id = mem_store.get_workspace_id(tenant_id, workspace_name)
        item_id = mem_store.get_item_id(tenant_id, workspace_id, item)

        args.ws_id = workspace_id
        args.id = item_id
        response = api_items.acl_list_from_item(args)

        if response.status_code == 200:
            data = json.loads(response.text)
            item_def = _transform_json_item(data)

        json_path_response = _get_json_response(item_def, args.p)

        export_path = args.o
        if export_path:
            fs_get._get_output_local(item, json_path_response, args)
        else:
            if json_path_response:
                ui.print_grey(json_path_response)

    except Exception as e:
        logger.log_error(f"{COMMAND} {e}")


def _get_acls_onelake(context, args):
    try:
        item = context["item_name"]
        item_name, item_type = item.split(".", 1)

        if types.FabricItemType(item_type) != types.FabricItemType.LAKEHOUSE:
            logger.log_warning(f"{COMMAND} Only supported within Lakehouse")
            return

        ui.print_warning("Data access roles must be enabled in the lakehouse")

        workspace_id = context["workspace_id"]
        item_id = context["item_id"]
        item_name = context["item_name"]

        args.ws_id = workspace_id
        args.id = item_id
        response = api_onelake.acl_list_data_access_roles(args)

        if response.status_code == 200:
            data = json.loads(response.text)
            onelake_def = _transform_json_onelake(data)

        json_path_response = _get_json_response(onelake_def, args.p)

        export_path = args.o
        if export_path:
            fs_get._get_output_local(item_name, json_path_response, args)
        else:
            if json_path_response:
                ui.print_grey(json_path_response)

    except Exception as e:
        logger.log_error(f"{COMMAND} {e}")


# Utils
def _transform_json_workspace(data):
    transformed = {}

    for item in data["value"]:
        principal = item["principal"]
        principal_type = principal.get("type", "")

        # Extract the identifier (userPrincipalName for Users or aadAppId for ServicePrincipals)
        if principal_type == "User":
            identifier = principal["userDetails"].get("userPrincipalName", "")
        elif principal_type == "ServicePrincipal":
            identifier = principal["servicePrincipalDetails"].get("aadAppId", "")
        else:
            identifier = principal.get("displayName", "")  # Fallback to displayName

        # Use the identifier as the key and assign the full details under it
        transformed[f"[{identifier}]"] = {
            "id": item["id"],
            "principal": principal,
            "role": item["role"],
        }

    return transformed


def _transform_json_item(data):
    transformed = {}

    for item in data["accessDetails"]:
        principal = item["principal"]
        itemAccessDetails = item["itemAccessDetails"]
        principal_type = principal.get("type", "")

        # Extract the identifier (userPrincipalName for Users or aadAppId for ServicePrincipals)
        if principal_type == "User":
            identifier = principal["userDetails"].get("userPrincipalName", "")
        elif principal_type == "ServicePrincipal":
            identifier = principal["servicePrincipalDetails"].get("aadAppId", "")
        else:
            identifier = principal.get("displayName", "")  # Fallback to displayName

        # Use the identifier as the key and assign the full details under it
        transformed[f"[{identifier}]"] = {
            "principal": principal,
            "itemAccessDetails": itemAccessDetails,
        }

    return transformed


def _transform_json_onelake(data):
    transformed = {}

    for item in data["value"]:
        name = item["name"]
        id = item["id"]
        kind = item["kind"]
        decisionRules = item["decisionRules"]
        members = item["members"]

        microsoft_en_a_members = [
            member["objectId"] for member in members["microsoftEntraMembers"]
        ]

        for objectId in microsoft_en_a_members:
            transformed[f"[{objectId}]"] = {
                "name": name,
                "id": id,
                "kind": kind,
                "decisionRules": decisionRules,
                "members": members,
            }

    return transformed


def _get_json_response(definition, json_path, verbose=False):
    if not json_path:
        max_depth = float("inf") if verbose else 4
        paths = fs_get._get_json_paths(definition, max_depth=max_depth)
        for path in paths:
            ui.print_grey(path)
    else:
        return _get_value_by_json_path(definition, json_path)
    return None


def _get_value_by_json_path(json_obj, json_path):
    # If the path is just ".", return the whole JSON object
    if json_path == ".":
        return json.dumps(json_obj, indent=2)

    # Initialize the value to traverse the JSON object
    value = json_obj

    # Split the json_path on dots for nested access
    keys = re.findall(r"\[.*?\]|[^\.\[\]]+", json_path)

    for key in keys:
        key = key.strip()  # Clean up the key

        # Check for email format in brackets
        if key.startswith("[") and key.endswith("]"):
            # Directly access the value using the email key
            email_key = key  # e.g., "[hello@acd.com]"
            if email_key in value:
                value = value[email_key]
            else:
                raise KeyError(f"Key '{email_key}' not found")
        else:
            # Access the value in a case-insensitive manner
            key_lower = key.lower()
            found_key = next((k for k in value.keys() if k.lower() == key_lower), None)
            if found_key is not None:
                value = value[found_key]
            else:
                raise KeyError(f"Key '{key}' not found")

    # Return pretty-printed JSON if the value is a dictionary or list
    return json.dumps(value, indent=2) if isinstance(value, (dict, list)) else value
