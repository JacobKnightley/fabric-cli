import json, base64, os

from fabric_cli import logger, constant
from fabric_cli.context import Context
from fabric_cli.utils import fab_ui as ui
from fabric_cli.client import fab_api_item as item_api
from fabric_cli.utils import fab_itemtype as types
from fabric_cli.utils import fab_mem_store as mem_store
from fabric_cli.fs import fab_fs_export as fs_export


COMMAND = "import:"


def exec_command(args, path_type, context):
    if bool(args.f):
        logger.log_warning(f"{COMMAND} Executing with -f force. Use with caution!")

    if context["type"] == constant.CONTEXT_TYPE_WORKSPACE:
        # TODO import -r > read a directory and import all the underlying items to a workspace.
        logger.log_warning(f"{COMMAND} Not supported")
    elif context["type"] == constant.CONTEXT_TYPE_ITEM:
        _import_item(context["item_name"], context["workspace_name"], args)
    elif context["type"] == constant.CONTEXT_TYPE_ONELAKE:
        logger.log_warning(f"{COMMAND} Not supported")


def _import_item(item, workspace_name, args):
    """Imports the specified item into the workspace (only those supported by export)."""
    try:
        if not fs_export._is_supported_for_import_export(item):
            logger.log_warning(f"{COMMAND} '{item}' Not supported")
            return

        # Check if the path is an array, and if true join it using whitespace
        path = args.i
        if isinstance(path, list):
            path = " ".join(path).strip("\"'")

        item_name, item_type = item.split(".", 1)
        tenant_id = Context().get_tenant_id()

        workspace_id = mem_store.get_workspace_id(
            tenant_id=tenant_id, name=workspace_name
        )
        args.ws_id = workspace_id

        if os.path.exists(path):

            if args.f or ui.prompt_confirm():

                # Check first if an item exists with same name
                ws_items = mem_store.get_workspace_items(tenant_id, workspace_id)
                item_exists = any(
                    compound_name == item for _, compound_name in ws_items
                )

                # Get the payload
                payload = _get_payload_for_item_type(path, item_name, item_type)

                if item_exists:
                    logger.log_warning(f"{COMMAND} An item with the same name exists")

                    # Update
                    if ui.prompt_confirm("Do you want to update it?"):
                        item_id = mem_store.get_item_id(tenant_id, workspace_id, item)
                        args.id = item_id
                        ui.print_grey(
                            f"Importing (update) '{path}' → '{workspace_name}/{item}'..."
                        )

                        response = item_api.update_item_definition(
                            args, payload=payload
                        )
                        ui.print_done(f"{COMMAND} '{item}' imported")
                else:
                    # Create
                    ui.print_grey(f"Importing '{path}' → '{workspace_name}/{item}'...")
                    response = item_api.create_item(args, payload=payload)

                    if response.status_code in (200, 201):
                        ui.print_done(f"{COMMAND} '{item}' imported")
                        data = json.loads(response.text)
                        item_id = data["id"]

                # Add to mem_store
                mem_store.upsert_item_to_cache(
                    tenant_id=tenant_id,
                    workspace_id=workspace_id,
                    item_name=item,
                    item_id=item_id,
                )

    except Exception as e:
        logger.log_error(f"{COMMAND} {e}")


# Utils
def _encode_file_to_base64(file_path):
    """Reads a file and returns its base64 encoded content."""
    with open(file_path, "rb") as file:
        return base64.b64encode(file.read()).decode("utf-8")


def _get_payload_for_item_type(path, item_name, item_type):
    payload_func = item_type_to_payload_func.get(types.FabricItemType(item_type))

    if not payload_func:
        raise ValueError(f"Unsupported item type: {item_type}")

    return payload_func(path, item_name, item_type)


def _build_common_payload(path, item_name, item_type):
    base64_str = _build_payload(path)
    return json.dumps(
        {
            "type": item_type,
            "description": "Imported from fab",
            "displayName": item_name,
            "definition": base64_str,
        }
    )


def _build_notebook_payload(
    path,
    item_name,
    item_type,
):
    base64_str = _build_payload(path)
    return json.dumps(
        {
            "type": item_type,
            "description": "Imported from fab",
            "displayName": item_name,
            "definition": {"format": "ipynb", "parts": base64_str["parts"]},
        }
    )


def _build_sjd_payload(
    path,
    item_name,
    item_type,
):
    base64_str = _build_payload(path)
    return json.dumps(
        {
            "type": item_type,
            "description": "Imported from fab",
            "displayName": item_name,
            "definition": {
                "format": "SparkJobDefinitionV1",
                "parts": base64_str["parts"],
            },
        }
    )


item_type_to_payload_func = {
    types.FabricItemType.REPORT: _build_common_payload,
    types.FabricItemType.SPARK_JOB_DEFINITION: _build_sjd_payload,
    types.FabricItemType.SEMANTIC_MODEL: _build_common_payload,
    types.FabricItemType.NOTEBOOK: _build_notebook_payload,
    types.FabricItemType.KQL_DASHBOARD: _build_common_payload,
    types.FabricItemType.DATA_PIPELINE: _build_common_payload,
    types.FabricItemType.KQL_QUERYSET: _build_common_payload,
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
