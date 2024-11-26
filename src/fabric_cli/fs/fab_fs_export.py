import json
import base64
import os

from fabric_cli.core import fab_logger
from fabric_cli.core import fab_constant
from fabric_cli.core.fab_commands import Command
from fabric_cli.core.fab_hiearchy import (
    FabricElement,
    Tenant,
    Workspace,
    Item,
    OneLakeItem,
)
from fabric_cli.core.fab_types import ItemType
from fabric_cli.utils import fab_ui as ui
from fabric_cli.client import fab_api_item as item_api
from fabric_cli.utils import fab_mem_store as mem_store
from fabric_cli.core.fab_commands import Command
from fabric_cli.utils import fab_util as utils
from fabric_cli.utils import fab_json_storage as json_storage
from fabric_cli.utils.fab_custom_exception import CustomError


# TODO [J] move to Hierarchy refactor
format_mapping = {
    ItemType.SPARK_JOB_DEFINITION: "?format=SparkJobDefinitionV1",
    ItemType.NOTEBOOK: "?format=ipynb",
}


def exec_command(args, context: FabricElement):
    if isinstance(context, Workspace):
        _export_workspace(context, args)
    elif isinstance(context, Item):
        _export_item(context, args)


def _export_workspace(workspace: Workspace, args):
    """Exports the specified workspace's items (only those supporting item definition)."""
    ws_items = mem_store.get_workspace_items(workspace)

    if not ws_items:
        fab_logger.log_warning("Your workspace is empty", args.command_path)
        return

    # Only filter those items supporting definition
    supported_items = sorted(
        [item for item in ws_items if item.check_command_support(Command.FS_MV)],
        key=lambda item: item.get_name(),
    )

    if not supported_items:
        raise CustomError(
            "Export not possible. Existing items don't support definition",
            fab_constant.ERROR_NOT_SUPPORTED,
        )

    selected_items = ui.prompt_select_items(
        "Select items you want to export:",
        [item.get_name() for item in supported_items],
    )

    if selected_items:
        ui.print_grey("\n".join(selected_items))
        ui.print_grey("------------------------------")
        filtered_items = [
            item for item in supported_items if item.get_name() in selected_items
        ]

        if not (args.force or ui.prompt_confirm()):
            fab_logger.log_warning(
                fab_constant.WARNING_OPERATION_CANCELLED, args.command_path
            )
            return

        successful_exports = 0

        for item in filtered_items:
            args.force = True  # Already confirmed for workspace
            if _export_item(item, args):
                successful_exports = successful_exports + 1
        ui.print_done(f"\n{successful_exports} items exported")


def _export_item(item: Item, args, do_export=True, decode=True):
    """Exports the specified item from the workspace, with options to decode and control export behavior."""
    if not item.check_command_support(Command.FS_MV):
        raise CustomError(
            f"'{item.get_name()}' not supported for import/export",
            fab_constant.ERROR_NOT_SUPPORTED,
        )
        return

    if not (args.force or ui.prompt_confirm()):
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
    args.format = format_mapping.get(item_type, "")

    item_def = item_api.get_item_withdefinition(args)

    if decode:
        item_def = _decode_payload(item_def)

    if do_export:
        # TODO export  lakehouse + environment
        export_path = f"{export_path}/{item.get_name()}"
        os.makedirs(export_path, exist_ok=True)
        ui.print_grey(f"Exporting '{args.from_path}' → '{export_path}'...")

        _export_json_parts(item_def["definition"], export_path)
        ui.print_done(f"'{item}' exported")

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
        json_storage.write_to_storage(file_path, payload, export=True)

        # file_dir = os.path.dirname(file_path)
        # if not os.path.exists(file_dir):
        #     os.makedirs(file_dir)

        # # TODO move to storage_utils
        # with open(file_path, "w") as f:
        #     if isinstance(payload, dict):
        #         json.dump(payload, f, indent=4)
        #     else:
        #         f.write(payload)
