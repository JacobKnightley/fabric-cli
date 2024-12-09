import json
import base64
import os

from fabric_cli.core import fab_logger, fab_constant
from fabric_cli.core.fab_hiearchy import (
    Item,
)
from fabric_cli.core.fab_types import ItemType
from fabric_cli.core.fab_commands import Command
from fabric_cli.utils import fab_util as utils
from fabric_cli.utils import fab_ui as utils_ui
from fabric_cli.utils import fab_mem_store as utils_mem_store
from fabric_cli.utils import fab_storage as utils_storage
from fabric_cli.utils.fab_custom_exception import CustomError

from fabric_cli.client import fab_api_item as item_api


def exec_command(args, context):

    args.input = utils.process_nargs(args.input)

    if isinstance(context, Item):
        _import_item(context, args)


# Items


def _import_item(item: Item, args):

    if not item.check_command_support(Command.FS_IMPORT):
        raise CustomError(
            f"'{item.get_name()}' not supported for import/export",
            fab_constant.ERROR_NOT_SUPPORTED,
        )

    args.ws_id = item.get_workspace_id()

    try:
        input_path = utils_storage.get_import_path(args.input)
    except CustomError as e:
        raise e

    # TODO import from Lakehouse
    if input_path["type"] == "lakehouse":
        raise CustomError("Import from Lakehouse/Files not supported")

    if args.force or utils_ui.prompt_confirm():

        # Check first if an item exists
        item_exists = item.get_id() is not None

        # Get the payload
        payload = _get_payload_for_item_type(input_path, item)

        if item.get_item_type() == ItemType.REPORT:
            # Do the byPath to byConnection magic
            # TODO talked to Rui
            pass

        _input_path = input_path["path"]

        if item_exists:
            fab_logger.log_warning("An item with the same name exists")

            # Update
            if utils_ui.prompt_confirm("Overwrite?"):
                args.id = item.get_id()

                utils_ui.print_grey(
                    f"Importing (update) '{_input_path}' → '{item.get_path()}'..."
                )

                definition_payload = json.dumps(
                    {
                        "definition": payload["definition"],
                    }
                )

                response = item_api.update_item_definition(
                    args, payload=definition_payload
                )
                utils_ui.print_done(f"'{item.get_name()}' imported")
        else:

            _payload = json.dumps(payload)

            # Create
            utils_ui.print_grey(f"Importing '{_input_path}' → '{item.get_path()}'...")
            response = item_api.create_item(args, payload=_payload)

            if response.status_code in (200, 201):
                utils_ui.print_done(f"'{item.get_name()}' imported")
                data = json.loads(response.text)
                item._id = data["id"]

        # Add to mem_store
        utils_mem_store.upsert_item_to_cache(item)


# Utils
def _encode_file_to_base64(file_path):
    with open(file_path, "rb") as file:
        return base64.b64encode(file.read()).decode("utf-8")


def _get_payload_for_item_type(path, item: Item):
    base64_definition = _build_payload(path)
    return item.get_payload(base64_definition)


def _build_payload(input_path):
    """Recursively traverses the directory and builds the payload structure."""

    directory = input_path["path"]

    parts = []
    for root, dirs, files in os.walk(directory):
        for file in files:
            # Get full path and relative path
            full_path = os.path.join(root, file)
            relative_path = os.path.relpath(full_path, directory)

            # Encode the file content to base64
            encoded_content = _encode_file_to_base64(full_path)

            # Add file data to parts
            parts.append(
                {
                    "path": relative_path.replace(
                        "\\", "/"
                    ),  # Ensure cross-platform path formatting
                    "payload": encoded_content,
                    "payloadType": "InlineBase64",
                }
            )

    # Create the final JSON structure
    payload_structure = {"parts": parts}
    return payload_structure
