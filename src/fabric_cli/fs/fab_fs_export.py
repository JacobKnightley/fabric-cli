import json, base64, os

from fabric_cli.core import fab_logger
from fabric_cli.core import fab_constant, fab_state_config
from fabric_cli.core.fab_commands import Command
from fabric_cli.core.fab_hiearchy import (
    FabricElement,
    Workspace,
    Item,
)
from fabric_cli.core.fab_types import definition_format_mapping
from fabric_cli.utils import fab_ui as utils_ui
from fabric_cli.utils import fab_mem_store as utils_mem_store
from fabric_cli.utils import fab_storage as utils_storage
from fabric_cli.utils.fab_custom_exception import CustomError

from fabric_cli.client import fab_api_item as item_api


def exec_command(args, context: FabricElement):
    if isinstance(context, Workspace):
        _export_workspace_items(context, args)
    elif isinstance(context, Item):
        _export_item(context, args)


# Workspace Items (not workspace itself, multi-item selection)


def _export_workspace_items(workspace: Workspace, args):

    # Only supported in Interactive mode
    if (
        fab_state_config.get_config(fab_constant.FAB_MODE)
        == fab_constant.FAB_MODE_COMMANDLINE
    ):
        raise CustomError(
            f"Not supported in '{fab_constant.FAB_MODE_COMMANDLINE}' mode",
            fab_constant.ERROR_NOT_SUPPORTED,
        )

    ws_items = utils_mem_store.get_workspace_items(workspace)

    if not ws_items:
        fab_logger.log_warning("Your workspace is empty", args.command_path)
        return

    supported_items = []
    for item in ws_items:
        try:
            if item.check_command_support(Command.FS_EXPORT):
                supported_items.append(item)
        except Exception as e:
            pass

    if not supported_items:
        raise CustomError(
            "Export not possible. Existing items not supported for import/export",
            fab_constant.ERROR_NOT_SUPPORTED,
        )

    selected_items = utils_ui.prompt_select_items(
        "Select items you want to export:",
        [item.get_name() for item in supported_items],
    )

    if selected_items:
        utils_ui.print_grey("\n".join(selected_items))
        utils_ui.print_grey("------------------------------")
        filtered_items = [
            item for item in supported_items if item.get_name() in selected_items
        ]

        if not (args.force or utils_ui.prompt_confirm()):
            fab_logger.log_warning(
                fab_constant.WARNING_OPERATION_CANCELLED, args.command_path
            )
            return

        successful_exports = 0

        for item in filtered_items:
            args.force = True  # Already confirmed for workspace
            if _export_item(item, args):
                successful_exports = successful_exports + 1
        utils_ui.print("")
        utils_ui.print_done(f"{successful_exports} items exported successfully")


# Items


def _export_item(item: Item, args, do_export=True, decode=True):

    if not item.check_command_support(Command.FS_EXPORT):
        raise CustomError(
            f"'{item.get_name()}' not supported for import/export",
            fab_constant.ERROR_NOT_SUPPORTED,
        )
        return

    if not (args.force or utils_ui.prompt_confirm()):
        fab_logger.log_warning(
            fab_constant.WARNING_OPERATION_CANCELLED, args.command_path
        )
        return

    # Check if the path is an array, and if true join it using whitespace
    export_path = args.output
    if isinstance(export_path, list):
        export_path = " ".join(export_path).strip("\"'")

    args.from_path = item.get_path().strip("/")
    workspace_id = item.get_workspace_id()
    item_id = item.get_id()
    item_type = item.get_item_type()
    args.from_path = item.get_path().strip("/")
    args.ws_id, args.id, args.item_type = workspace_id, item_id, str(item_type)
    args.format = definition_format_mapping.get(item_type, "")

    item_def = item_api.get_item_withdefinition(args)

    if decode:
        item_def = _decode_payload(item_def)

    if do_export:
        export_path = f"{export_path}/{item.get_name()}"
        os.makedirs(export_path, exist_ok=True)
        utils_ui.print_grey(f"Exporting '{args.from_path}' → '{export_path}'...")

        _export_json_parts(item_def["definition"], export_path)
        utils_ui.print_done(f"'{item.get_full_name()}' exported")

    return item_def


# Utils
def _decode_payload(item_def):

    # Check if item_def has the required structure
    if "definition" in item_def and "parts" in item_def["definition"]:
        for part in item_def["definition"]["parts"]:

            # Check if the part has a payload that needs decoding
            if "payload" in part:
                payload_base64 = part["payload"]

                if payload_base64:
                    path = part.get("path", "")

                    decoded_payload = base64.b64decode(payload_base64).decode("utf-8")
                    if path.endswith(
                        (".json", ".ipynb", ".pbir", ".platform", ".pbism")
                    ):
                        decoded_payload = json.loads(decoded_payload)

                    part["payload"] = decoded_payload
                    part["payloadType"] = "DecodeBase64"

            # Recursively check for nested parts if applicable
            if (
                "nested_parts" in part
            ):  # Assuming 'nested_parts' is a key for potential nested structures
                _decode_payload(part)

    return item_def


def _export_json_parts(definition, export_dir):
    """
    Export each 'payload' in the 'parts' array to a file named based on 'path' in 'parts'.
    The 'payload' content will be saved as the file's content.
    """

    if not os.path.exists(export_dir):
        os.makedirs(export_dir)

    parts = definition.get("parts", [])

    for part in parts:
        path = part.get("path", "").lstrip(
            "/"
        )  # Strip leading slashes to make a valid file name
        payload = part.get("payload", {})

        file_path = os.path.join(export_dir, path)
        utils_storage.write_to_storage(file_path, payload, export=True)
