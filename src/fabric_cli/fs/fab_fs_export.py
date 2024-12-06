import json, base64, os

from fabric_cli.core import fab_logger
from fabric_cli.core import fab_constant
from fabric_cli.core.fab_commands import Command
from fabric_cli.core.fab_hiearchy import FabricElement, Workspace, Item
from fabric_cli.core.fab_types import definition_format_mapping
from fabric_cli.utils import fab_ui as utils_ui
from fabric_cli.utils import fab_mem_store as utils_mem_store
from fabric_cli.utils import fab_util as utils
from fabric_cli.utils import fab_storage as utils_storage
from fabric_cli.utils.fab_custom_exception import CustomError

from fabric_cli.client import fab_api_item as item_api


def exec_command(args, context: FabricElement):

    args.output = utils.process_nargs(args.output)

    if isinstance(context, Workspace):
        _export_workspace_items(context, args)
    elif isinstance(context, Item):
        _export_item(context, args)


# Workspace Items (not workspace itself, multi-item selection)


def _export_workspace_items(workspace: Workspace, args):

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

    if not (args.force or utils_ui.prompt_confirm()):
        fab_logger.log_warning(
            fab_constant.WARNING_OPERATION_CANCELLED, args.command_path
        )
        return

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

        try:
            export_path = utils_storage.get_export_path(args.output)
        except CustomError as e:
            raise e

        original_path = export_path["path"]
        export_path["path"] = f"{original_path}/{item.get_name()}"
        _to_path = export_path["path"]

        if export_path["type"] == "local":
            os.makedirs(_to_path, exist_ok=True)
        utils_ui.print_grey(f"Exporting '{args.from_path}' → '{_to_path}'...")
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


def _export_json_parts(definition, export_path):
    """
    Export each 'payload' in the 'parts' array to a file named based on 'path' in 'parts'.
    The 'payload' content will be saved as the file's content.
    """

    original_path = export_path["path"]

    if export_path["type"] == "local":
        if not os.path.exists(original_path):
            os.makedirs(original_path)

    parts = definition.get("parts", [])
    for part in parts:
        path = part.get("path", "").lstrip(
            "/"
        )  # Strip leading slashes to make a valid file name
        payload = part.get("payload", {})
        export_path["path"] = os.path.join(original_path, path)
        utils_storage.write_to_storage(export_path, payload, export=True)
