import json, os, base64

from fabric_cli.context import Context
from fabric_cli import logger, constant
from fabric_cli.fs import fab_fs_get as fs_get
from fabric_cli.fs import fab_fs_rm as fs_rm
from fabric_cli.client import fab_api_workspace as workspace_api
from fabric_cli.client import fab_api_item as item_api
from fabric_cli.client import fab_api_shortcuts as shortcut_api
from fabric_cli.utils import fab_mem_store as mem_store
from fabric_cli.utils import fab_ui as ui


COMMAND = "set:"


def exec_command(args, path_type, context):

    if not (args.f or ui.prompt_confirm()):
        logger.log_warning(f"{COMMAND} {constant.WARNING_OPERATION_CANCELLED}")
        return

    if bool(args.f):
        logger.log_warning(f"{COMMAND} Executing with -f force. Use with caution!")

    if context["type"] == constant.CONTEXT_TYPE_WORKSPACE:
        _set_workspace(context["workspace_name"], args)
    elif context["type"] == constant.CONTEXT_TYPE_ITEM:
        _set_item(context["item_name"], context["workspace_name"], args)
    elif context["type"] == constant.CONTEXT_TYPE_ONELAKE:
        if _is_shortcut(context):
            _set_shortcut(context, args)
        else:
            logger.log_warning(f"{COMMAND} Not supported")


def _set_workspace(workspace_name, args):
    """Set workspace property"""

    if not _is_json_path_valid(args.p):
        logger.log_warning(
            f"{COMMAND} property not supported (set displayName, description)"
        )
        return

    try:
        # Get workspace, verbose and no output
        args.v = True
        args.o = None
        workspace_def, workspace_id = fs_get._get_workspace(
            workspace_name, args, debug=False
        )

        json_payload, updated_def = _confirm_and_update_resource(
            workspace_def, args, decode_encode=False
        )

        # Separate definition + displayName and description item properties
        definition_base64_to_update, item_properties_to_update = _extract_json_schema(
            updated_def, definition=False
        )

        args.ws_id = workspace_id
        json_workspace = json.dumps(item_properties_to_update)

        ui.print_grey(f"{COMMAND} Setting the property for '{workspace_name}'...")
        response = workspace_api.update_workspace(args, json_workspace)

        if response.status_code == 200:
            # Update mem_store
            new_ws_name = item_properties_to_update["displayName"]
            mem_store.upsert_workspace_to_cache(
                Context().get_tenant_id(), f"{new_ws_name}.Workspace", workspace_id
            )

            ui.print_done("Completed")

    except Exception as e:
        logger.log_error(f"{COMMAND} {e}")


def _set_item(item, workspace_name, args):
    """Set item property"""

    args.o = None

    if not _is_json_path_valid(args.p):
        logger.log_warning(
            f"{COMMAND} property not supported (set displayName, description, definition)"
        )
        return

    try:
        # Get item
        item_def, item_id, workspace_id = fs_get._get_item_with_metadata(
            item, workspace_name, args, decode=False
        )

        # Update item
        json_payload, updated_def = _confirm_and_update_resource(
            item_def, args, decode_encode=True
        )

        # Separate definition + displayName and description item properties
        definition_base64_to_update, item_properties_to_update = _extract_json_schema(
            updated_def
        )

        args.ws_id = workspace_id
        args.id = item_id
        json_payload = json.dumps(definition_base64_to_update)
        json_item = json.dumps(item_properties_to_update)
        item_name, item_type = item.split(".", 1)

        ui.print_grey(f"{COMMAND} Setting the property for '{item}'...")
        item_api.update_item(args, json_item)

        # Only update definition for those supported TODO with --json check
        # if fs_export._is_supported_for_import_export(item):
        #    if json_payload: # check if it's not empty
        #        item_api.update_item_definition(args, json_payload)

        # Update mem_store
        new_item_name = item_properties_to_update["displayName"]
        mem_store.upsert_item_to_cache(
            Context().get_tenant_id(),
            workspace_id,
            f"{new_item_name}.{item_type}",
            item_id,
        )

        ui.print_done("Completed")

    except Exception as e:
        logger.log_error(f"{COMMAND} {e}")

def _set_shortcut(context, args):
    """Set shortcut property"""

    workspace_name = context["workspace_name"]
    item = context["item_name"]
    shortcut_full_path = context["result"]["third_part"]

    # Check if the provided JSON path is valid.
    if not _is_json_path_valid_shortcut(args.p):
        logger.log_warning(
            f"{COMMAND} property not supported (set name)"
        )
        return

    try:
        # Get shortcut
        args.o = None
        args.v = True
        shortcut_def = shortcut_api._get_shortcut(
            workspace_name, item, shortcut_full_path, args, debug=False
        )
        current_name = shortcut_def.get("name", "")

        # Read new values from the user and retireve updated shortcut definition with the new values. 
        _, updated_def = _confirm_and_update_resource(
            shortcut_def, args, decode_encode=False
        )

        # Check if the new name matches the existing name
        new_name = updated_def.get("name", "")
        if new_name == current_name:
            logger.log_warning(f"{COMMAND} The new name matches the existing name. No changes will be made.")
            return

        # Remove the key-value pair where the key is "target.type"
        if "target" in updated_def and "type" in updated_def["target"]:
            del updated_def["target"]["type"]
        json_payload = updated_def

        # Create a new shortcut with the updated values
        args.shortcutConflictPolicy = "Abort"
        create_response = shortcut_api.create_shortcut(args, json_payload)
        ui.print_done(f"{COMMAND} new shortcut created. \n{create_response.text}")

        # Delete the old shortcut
        fs_rm._rm_onelake(context, args, recursive=False, force_delete=bool(args.f))

    except Exception as e:
        logger.log_error(f"{COMMAND} {e}")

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
    json_path = args.p
    replacement = args.i

    if isinstance(replacement, list):
        replacement = " ".join(replacement).strip("\"'")

    # Read the local file
    if replacement.endswith(".json"):
        replacement = _read_json_from_file(replacement)

    # Decode > replace > encode
    if decode_encode:
        decoded_item_def = _decode_payload(resource_def)
        updated_item_def = _replace_value(decoded_item_def, json_path, replacement)
        updated_def = _encode_payload(updated_item_def)
        json_payload = json.dumps(updated_def)
    else:
        updated_def = _replace_value(resource_def, json_path, replacement)
        json_payload = json.dumps(updated_def)

    logger.log_warning(
        f"{COMMAND} Modifying properties may lead to unintended consequences"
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
    return (
        json_path_lower in ("displayname", "description")
        or json_path_lower.startswith("definition")
    )

def _is_json_path_valid_shortcut(json_path):
    json_path_lower = json_path.lower()
    return json_path_lower == "name"

def _is_shortcut(context):
    return context["result"] is not None \
            and context["result"]["third_part"] is not None \
            and context["result"]["third_part"].endswith(".Shortcut")