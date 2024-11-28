import json, base64, os

from fabric_cli.core import fab_logger, fab_constant
from fabric_cli.core.fab_hiearchy import (
    Item,
)
from fabric_cli.core.fab_types import ItemType
from fabric_cli.core.fab_commands import Command
from fabric_cli.utils import fab_util as utils
from fabric_cli.utils import fab_ui as utils_ui
from fabric_cli.utils import fab_mem_store as utils_mem_store
from fabric_cli.utils.fab_custom_exception import CustomError

from fabric_cli.client import fab_api_item as item_api


def exec_command(args, context):
    if isinstance(context, Item):
        _import_item(context, args)


# Items


def _import_item(item: Item, args):

    if not item.check_command_support(Command.FS_IMPORT):
        raise CustomError(f"'{item}' Not supported", fab_constant.ERROR_NOT_SUPPORTED)

    input_path = args.input
    force = args.force

    input_path = utils.process_nargs(input_path)
    args.ws_id = item.get_workspace_id()

    if os.path.exists(input_path):

        if force or utils_ui.prompt_confirm():

            # Check first if an item exists
            item_exists = item.get_id() is not None

            # Get the payload
            payload = _get_payload_for_item_type(input_path, item)

            if item_exists:
                fab_logger.log_warning(
                    "An item with the same name exists", args.command_path
                )

                # Update
                if utils_ui.prompt_confirm("Do you want to update it?"):
                    args.id = item.get_id()
                    utils_ui.print_grey(
                        f"Importing (update) '{input_path}' → '{item.get_path()}'..."
                    )

                    response = item_api.update_item_definition(args, payload=payload)
                    utils_ui.print_done(f"'{item.get_name()}' imported")
            else:
                # Create
                utils_ui.print_grey(
                    f"Importing '{input_path}' → '{item.get_path()}'..."
                )
                response = item_api.create_item(args, payload=payload)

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
    payload_func = item_type_to_payload_func.get(item.get_item_type())

    if not payload_func:
        raise ValueError(f"Unsupported item type: {item.get_item_type()}")

    return payload_func(path, item)


def _build_common_payload(path, item: Item):
    base64_str = _build_payload(path)
    return json.dumps(
        {
            "type": str(item.get_item_type()),
            "description": "Imported from fab",
            "displayName": item.get_short_name(),
            "definition": base64_str,
        }
    )


def _build_notebook_payload(path, item: Item):
    base64_str = _build_payload(path)
    return json.dumps(
        {
            "type": str(item.get_item_type()),
            "description": "Imported from fab",
            "displayName": item.get_short_name(),
            "definition": {"format": "ipynb", "parts": base64_str["parts"]},
        }
    )


def _build_sjd_payload(path, item: Item):
    base64_str = _build_payload(path)
    return json.dumps(
        {
            "type": str(item.get_item_type()),
            "description": "Imported from fab",
            "displayName": item.get_short_name(),
            "definition": {
                "format": "SparkJobDefinitionV1",
                "parts": base64_str["parts"],
            },
        }
    )


# TODO [J] move to Hierarchy refactor
item_type_to_payload_func = {
    ItemType.REPORT: _build_common_payload,
    ItemType.SPARK_JOB_DEFINITION: _build_sjd_payload,
    ItemType.SEMANTIC_MODEL: _build_common_payload,
    ItemType.NOTEBOOK: _build_notebook_payload,
    ItemType.KQL_DASHBOARD: _build_common_payload,
    ItemType.DATA_PIPELINE: _build_common_payload,
    ItemType.KQL_QUERYSET: _build_common_payload,
    ItemType.EVENTHOUSE: _build_common_payload,
    ItemType.KQL_DATABASE: _build_common_payload,
    ItemType.MIRRORED_DATABASE: _build_common_payload,
    # Add more types as needed
}


def _build_payload(directory):
    """Recursively traverses the directory and builds the payload structure."""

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
