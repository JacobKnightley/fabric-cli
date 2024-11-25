import json, os, base64

from fabric_cli.core.fab_commands import Command
from fabric_cli.core import fab_constant
from fabric_cli.core.fab_hiearchy import (
    FabricElement,
    Tenant,
    Workspace,
    Item,
    OneLakeItem,
)
from fabric_cli.core.fab_types import OneLakeItemType
from fabric_cli.core import fab_logger
from fabric_cli.fs import fab_fs_get as fs_get
from fabric_cli.fs import fab_fs_rm as fs_rm
from fabric_cli.client import fab_api_workspace as workspace_api
from fabric_cli.client import fab_api_item as item_api
from fabric_cli.client import fab_api_shortcuts as shortcut_api
from fabric_cli.utils import fab_mem_store as mem_store
from fabric_cli.utils import fab_ui as ui
from fabric_cli.utils.fab_custom_exception import CustomError
from fabric_cli.utils import fab_util as utils


def exec_command(args, context: FabricElement):

    if not (args.force or ui.prompt_confirm()):
        fab_logger.log_warning(fab_constant.WARNING_OPERATION_CANCELLED)
        return

    if bool(args.force):
        fab_logger.log_warning("Executing with -f force. Use with caution!")

    if isinstance(context, Workspace):
        _set_workspace(context, args)
    elif isinstance(context, Item):
        _set_item(context, args)
    elif isinstance(context, OneLakeItem):
        if context.get_nested_type() == OneLakeItemType.SHORTCUT:
            _set_shortcut(context, args)
        else:
            raise CustomError("Not supported")


def _set_workspace(workspace: Workspace, args):
    """Set workspace property"""

    if not _is_json_path_valid(args.query):
        raise CustomError(
            "Property not supported. Supported properties are 'displayName' and 'description'",
            fab_constant.ERROR_NOT_SUPPORTED,
        )

    # Get workspace, verbose and no output
    args.verbose = True
    args.output = None
    workspace_def = fs_get._get_workspace_definition(workspace, args, debug=False)

    json_payload, updated_def = _confirm_and_update_resource(
        workspace_def, args, decode_encode=False
    )

    # Separate definition + displayName and description item properties
    definition_base64_to_update, item_properties_to_update = _extract_json_schema(
        updated_def, definition=False
    )

    args.ws_id = workspace.get_id()
    json_workspace = json.dumps(item_properties_to_update)

    ui.print_grey(f"Setting the property for '{workspace.get_name()}'...")
    response = workspace_api.update_workspace(args, json_workspace)

    if response.status_code == 200:
        # Update mem_store
        workspace._name = item_properties_to_update["displayName"]
        mem_store.upsert_workspace_to_cache(workspace)

        ui.print_done("Completed")


def _set_item(item: Item, args):
    """Set item property"""

    args.output = None

    if not _is_json_path_valid(args.p):
        raise CustomError(
            "Property not supported. Supported properties are 'displayName', 'description' and 'definition'",
            fab_constant.ERROR_NOT_SUPPORTED,
        )

    # Get item
    item_def = fs_get._get_item(item, args)

    # Update item
    json_payload, updated_def = _confirm_and_update_resource(
        item_def, args, decode_encode=True
    )

    # Separate definition + displayName and description item properties
    definition_base64_to_update, item_properties_to_update = _extract_json_schema(
        updated_def
    )

    args.ws_id = item.get_workspace_id()
    args.id = item.get_id()
    json_payload = json.dumps(definition_base64_to_update)
    json_item = json.dumps(item_properties_to_update)

    ui.print_grey(
        f"{args.command_path}: Setting the property for '{item.get_name()}'..."
    )
    item_api.update_item(args, json_item)

    # Only update definition for those supported TODO with --input check
    # if fs_export._is_supported_for_import_export(item):
    #    if json_payload: # check if it's not empty
    #        item_api.update_item_definition(args, json_payload)

    # Update mem_store
    new_item_name = item_properties_to_update["displayName"]
    item._name = new_item_name
    mem_store.upsert_item_to_cache(item)

    ui.print_done("Completed")


def _set_shortcut(onelake: OneLakeItem, args):
    """Set shortcut property"""

    # Check if the provided JSON path is valid.
    if not _is_json_path_valid_shortcut(args.p):
        raise CustomError(
            "Property not supported. Supported properties are 'name'",
            fab_constant.ERROR_NOT_SUPPORTED,
        )

    # Get shortcut
    args.output = None
    args.verbose = True
    shortcut_def = fs_get._get_shortcut(onelake, args, debug=False)
    current_name = shortcut_def.get("name", "")

    # Read new values from the user and retireve updated shortcut definition with the new values.
    _, updated_def = _confirm_and_update_resource(
        shortcut_def, args, decode_encode=False
    )

    # Check if the new name matches the existing name
    new_name = updated_def.get("name", "")
    if new_name == current_name:
        fab_logger.log_warning(
            "The new name matches the existing name. No changes will be made.",
            args.command_path,
        )
        return

    # Remove the key-value pair where the key is "target.type"
    if "target" in updated_def and "type" in updated_def["target"]:
        del updated_def["target"]["type"]
    json_payload = updated_def

    # Create a new shortcut with the updated values
    args.shortcutConflictPolicy = "Abort"
    create_response = shortcut_api.create_shortcut(args, json_payload)
    ui.print_done(f"new shortcut created. \n{create_response.text}")

    # Delete the old shortcut
    fs_rm._rm_onelake(onelake, args, force_delete=bool(args.force))


def _replace_value(json_obj, json_path, replacement):
    # Split the JSON path into parts, accounting for array indexing
    keys = []
    for part in json_path.split("."):
        if "[" in part and "]" in part:
            # Extract the array index and base key
            base_key = part[: part.index("[")]
            index = int(part[part.index("[") + 1 : part.index("]")])
            keys.append((base_key, index))
        else:
            keys.append((part, None))  # No index means it's a direct key

    current = json_obj
    for key, index in keys[:-1]:
        if key not in current or current[key] is None:
            raise KeyError(
                f"Key '{key}' not found in the current path or value is None."
            )

        if index is not None:
            # If the current key is an array and index exists
            if not isinstance(current[key], list):
                raise TypeError(
                    f"Expected a list at '{key}', but got {type(current[key]).__name__}."
                )
            if len(current[key]) <= index:
                raise IndexError(f"Index {index} is out of range for '{key}'.")
            current = current[key][index]
        else:
            current = current[key]

    # Replace the value at the last key
    last_key, last_index = keys[-1]
    if last_key not in current or current[last_key] is None:
        raise KeyError(
            f"Key '{last_key}' not found in the final path or value is None."
        )

    if last_index is not None:
        # Handle array case for the last key
        if not isinstance(current[last_key], list):
            raise TypeError(
                f"Expected a list at '{last_key}', but got {type(current[last_key]).__name__}."
            )
        if len(current[last_key]) <= last_index:
            raise IndexError(f"Index {last_index} is out of range for '{last_key}'.")

        # Ensure replacement is a properly escaped JSON string
        if isinstance(replacement, dict):
            replacement = json.dumps(replacement)  # Convert dict to JSON string
        elif isinstance(replacement, str):
            # If replacement is a JSON string, validate it
            try:
                json.loads(replacement)  # Validate if it is valid JSON
            except json.JSONDecodeError:
                # Not valid JSON, no need to escape
                pass

        # Directly replace the value
        current[last_key][last_index] = replacement
    else:
        # For direct key replacement
        if isinstance(replacement, dict):
            replacement = json.dumps(replacement)  # Convert dict to JSON string
        elif isinstance(replacement, str):
            # Validate if the replacement string is valid JSON
            try:
                json.loads(replacement)  # Validate if it is a valid JSON
            except json.JSONDecodeError:
                pass  # Keep it as is if it's not valid JSON

        current[last_key] = replacement  # Replace with the new JSON object

    return json_obj


def _confirm_and_update_resource(resource_def, args, decode_encode=False):
    json_path = args.query
    input = args.input

    # Read the local file
    if input.endswith(".json"):
        input = _read_json_from_file(input)

    # Decode > replace > encode
    if decode_encode:
        decoded_item_def = _decode_payload(resource_def)
        updated_item_def = _replace_value(decoded_item_def, json_path, input)
        updated_def = _encode_payload(updated_item_def)
        json_payload = json.dumps(updated_def)
    else:
        updated_def = _replace_value(resource_def, json_path, input)
        json_payload = json.dumps(updated_def)

    fab_logger.log_warning(
        "Modifying properties may lead to unintended consequences", args.command_path
    )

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
    item_properties = {
        "displayName": schema.get("displayName", ""),
        "description": schema.get("description", ""),
    }

    definition_properties = None

    if definition:
        definition_properties = {"definition": schema.get("definition", {})}

    return definition_properties, item_properties


def _is_json_path_valid(json_path):
    json_path_lower = json_path.lower()
    return json_path_lower in (
        "displayname",
        "description",
    ) or json_path_lower.startswith("definition")


def _is_json_path_valid_shortcut(json_path):
    json_path_lower = json_path.lower()
    return json_path_lower == "name"
