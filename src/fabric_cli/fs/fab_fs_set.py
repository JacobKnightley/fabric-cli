import json, base64

from fabric_cli.core import fab_constant
from fabric_cli.core.fab_hiearchy import (
    FabricElement,
    Workspace,
    Item,
    OneLakeItem,
)
from fabric_cli.core.fab_types import OneLakeItemType
from fabric_cli.core import fab_logger
from fabric_cli.core.fab_commands import Command
from fabric_cli.fs import fab_fs_get as fs_get
from fabric_cli.fs import fab_fs_rm as fs_rm
from fabric_cli.utils import fab_util as utils
from fabric_cli.utils import fab_ui as utils_ui
from fabric_cli.utils import fab_jmespath as utils_jmespath
from fabric_cli.utils import fab_mem_store as utils_mem_store
from fabric_cli.utils.fab_custom_exception import CustomError

from fabric_cli.client import fab_api_workspace as workspace_api
from fabric_cli.client import fab_api_item as item_api
from fabric_cli.client import fab_api_shortcuts as shortcut_api

JMESPATH_UPDATE_WORKSPACE = [
    "description",
    "displayName",
    "sparkSettings",
]  # TODO custom sparkSettings
JMESPATH_UPDATE_ITEM = [
    "description",
    "displayName",
    "definition",
]  # TODO Environment itemType custom Properties
JMESPATH_UPDATE_SHORTCUT = ["name"]


def exec_command(args, context: FabricElement):

    if isinstance(context, Workspace):
        _set_workspace(context, args)
    elif isinstance(context, Item):
        _set_item(context, args)
    elif isinstance(context, OneLakeItem):
        if context.get_nested_type() == OneLakeItemType.SHORTCUT:
            _set_shortcut(context, args)
        else:
            raise CustomError("Not supported")


# Workspaces


def _set_workspace(workspace: Workspace, args):

    query = utils.process_nargs(args.query)
    input = utils.process_nargs(args.input)
    force = args.force

    _validate_expression(query, JMESPATH_UPDATE_WORKSPACE)

    # Get workspace
    args.verbose = True
    args.output = None
    workspace_def = fs_get._get_workspace(workspace, args, debug=False)

    fab_logger.log_warning(
        "Modifying properties may lead to unintended consequences", args.command_path
    )

    if force or utils_ui.prompt_confirm():

        json_payload, updated_def = _update_fabric_element(
            workspace_def, query, input, decode_encode=False
        )

        # Separate definition + displayName and description item properties
        definition_base64_to_update, name_description_properties = _extract_json_schema(
            updated_def, definition=False
        )

        args.ws_id = workspace.get_id()
        update_workspace_payload = json.dumps(name_description_properties)

        utils_ui.print_grey(f"Setting new property for '{workspace.get_name()}'...")
        response = workspace_api.update_workspace(args, update_workspace_payload)

        if response.status_code == 200:
            # Update mem_store
            workspace._name = name_description_properties["displayName"]
            utils_mem_store.upsert_workspace_to_cache(workspace)

            utils_ui.print_done("Workspace updated")


# Items


def _set_item(item: Item, args):

    query = utils.process_nargs(args.query)
    input = utils.process_nargs(args.input)
    force = args.force

    _validate_expression(query, JMESPATH_UPDATE_ITEM)

    # Get item
    args.output = None
    args.verbose = True
    item_def = fs_get._get_item(item, args, debug=False, decode=False)

    fab_logger.log_warning(
        "Modifying properties may lead to unintended consequences", args.command_path
    )

    if force or utils_ui.prompt_confirm():

        # Update item
        json_payload, updated_def = _update_fabric_element(
            item_def, query, input, decode_encode=True
        )

        # Separate definition + displayName and description item properties
        definition_base64_to_update, name_description_properties = _extract_json_schema(
            updated_def
        )

        args.ws_id = item.get_workspace_id()
        args.id = item.get_id()
        update_item_definition_payload = json.dumps(definition_base64_to_update)
        update_item_payload = json.dumps(name_description_properties)

        utils_ui.print_grey(
            f"{args.command_path}: Setting new property for '{item.get_name()}'..."
        )
        item_api.update_item(args, update_item_payload)

        if item.check_command_support(Command.FS_EXPORT) and query.startswith(
            "definition"
        ):
            item_api.update_item_definition(args, update_item_definition_payload)

        # Update mem_store
        new_item_name = name_description_properties["displayName"]
        item._name = new_item_name
        utils_mem_store.upsert_item_to_cache(item)

        utils_ui.print_done("Item updated")


# Shortcut


def _set_shortcut(onelake: OneLakeItem, args):

    query = utils.process_nargs(args.query)
    input = utils.process_nargs(args.input)
    force = args.force

    _validate_expression(query, JMESPATH_UPDATE_SHORTCUT)

    # Get shortcut
    args.output = None
    args.verbose = True
    shortcut_def = fs_get._get_shortcut(onelake, args, debug=False)
    current_name = shortcut_def.get("name", "")

    fab_logger.log_warning(
        "Modifying properties may lead to unintended consequences", args.command_path
    )

    if force or utils_ui.prompt_confirm():

        # Read new values from the user and retrieve updated shortcut definition with the new values.
        _, updated_def = _update_fabric_element(
            shortcut_def, query, input, decode_encode=False
        )

        # Check if the new name matches the existing name
        new_name = updated_def.get("name", "")
        if new_name == current_name:
            fab_logger.log_warning(
                "The new name matches the existing name. No changes will be made",
                args.command_path,
            )
            return

        # Remove the key-value pair where the key is "target.type"
        if "target" in updated_def and "type" in updated_def["target"]:
            del updated_def["target"]["type"]
        json_payload = updated_def

        # Create a new shortcut with the updated values
        args.shortcutConflictPolicy = "Abort"
        shortcut_api.create_shortcut(args, json_payload)

        # Delete the old shortcut
        fs_rm._rm_onelake(onelake, args, force_delete=bool(args.force))

        utils_ui.print_done("Shortcut updated")


# Utils
def _validate_expression(expression, allowed_keys):
    if not any(
        expression == key or expression.startswith(f"{key}.") for key in allowed_keys
    ):
        allowed_expressions = ", ".join(f"'{key}'" for key in allowed_keys)
        raise CustomError(
            f"Invalid expression: '{expression}'. Permitted expressions are {allowed_expressions}",
            fab_constant.ERROR_NOT_SUPPORTED,
        )


def _update_fabric_element(resource_def, query, input, decode_encode=False):

    # Read the local file
    if input.endswith(".json"):
        input = _read_json_from_file(input)

    # Decode > replace > encode
    if decode_encode:
        decoded_item_def = _decode_payload(resource_def)
        updated_item_def = utils_jmespath.replace(decoded_item_def, query, input)
        updated_def = _encode_payload(updated_item_def)
        json_payload = json.dumps(updated_def)
    else:
        updated_def = utils_jmespath.replace(resource_def, query, input)
        json_payload = json.dumps(updated_def)

    return json_payload, updated_def


def _read_json_from_file(file_path):
    """Read and return JSON data from a file."""
    with open(file_path, "r") as file:
        return json.load(file)


def _encode_payload(item_def):
    # Check if item_def has the required structure
    if "definition" in item_def and "parts" in item_def["definition"]:
        for part in item_def["definition"]["parts"]:
            # Check if the part has a payload that needs encoding
            if "payload" in part:
                payload = part["payload"]
                path = part.get("path", "")

                # Only encode if the path ends with .json or .ipynb
                # if path.endswith(".json") or path.endswith(".ipynb") or path.endswith(".pbir"):
                # Check if the payload is a dictionary and needs to be encoded
                if isinstance(payload, dict):
                    # Convert the payload to a JSON string
                    payload_json = json.dumps(payload)
                    # Encode the JSON string into Base64
                    encoded_payload = base64.b64encode(
                        payload_json.encode("utf-8")
                    ).decode("utf-8")
                    part["payload"] = encoded_payload
                    part["payloadType"] = "InlineBase64"

                elif isinstance(payload, str):
                    # If payload is a string, encode it directly to Base64
                    encoded_payload = base64.b64encode(payload.encode("utf-8")).decode(
                        "utf-8"
                    )
                    part["payload"] = encoded_payload
                    part["payloadType"] = "InlineBase64"

            # Recursively check for nested parts if applicable
            if "nested_parts" in part:
                _encode_payload(part["nested_parts"])

    return item_def


def _decode_payload(item_def):
    # Check if item_def has the required structure
    if "definition" in item_def and "parts" in item_def["definition"]:
        for part in item_def["definition"]["parts"]:
            # Check if the part has a payload that needs decoding
            if "payload" in part:
                payload_base64 = part["payload"]

                if payload_base64:
                    path = part.get("path", "")

                    # if path.endswith(".json") or path.endswith(".ipynb") or path.endswith(".pbir"):
                    decoded_payload = base64.b64decode(payload_base64).decode("utf-8")
                    decoded_payload = json.loads(decoded_payload)
                    # Store the decoded payload
                    part["payload"] = decoded_payload
                    part["payloadType"] = "DecodeBase64"

            # Recursively check for nested parts if applicable
            if (
                "nested_parts" in part
            ):  # Assuming 'nested_parts' is a key for potential nested structures
                _decode_payload(part)

    return item_def


def _extract_json_schema(schema, definition=True):
    name_description_properties = {
        "displayName": schema.get("displayName", ""),
        "description": schema.get("description", ""),
    }

    definition_properties = None

    if definition:
        definition_properties = {"definition": schema.get("definition", {})}

    return definition_properties, name_description_properties
