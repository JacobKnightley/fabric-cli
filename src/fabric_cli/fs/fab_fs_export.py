import json, base64, os

from fabric_cli import logger, constant
from fabric_cli.context import Context
from fabric_cli.utils import fab_ui as ui
from fabric_cli.client import fab_api_item as item_api
from fabric_cli.utils import fab_itemtype as types
from fabric_cli.utils import fab_mem_store as mem_store


COMMAND = "export:"

format_mapping = {
    types.FabricItemType.SPARK_JOB_DEFINITION: "?format=SparkJobDefinitionV1",
    types.FabricItemType.NOTEBOOK: "?format=ipynb",
}


def exec_command(args, path_type, context):
    if context["type"] == constant.CONTEXT_TYPE_WORKSPACE:
        _export_workspace(context["workspace_name"], args)
    elif context["type"] == constant.CONTEXT_TYPE_ITEM:
        _export_item(context["item_name"], context["workspace_name"], args)
    elif context["type"] == constant.CONTEXT_TYPE_ONELAKE:
        logger.log_warning(f"{COMMAND} Not supported")


def _export_workspace(workspace_name, args):
    """Exports the specified workspace's items (only those supporting item definition)."""
    try:
        tenant_id = Context().get_tenant_id()
        workspace_id = mem_store.get_workspace_id(tenant_id, workspace_name)
        ws_items = mem_store.get_workspace_items(tenant_id, workspace_id)

        if not ws_items:
            logger.log_warning(f"{COMMAND} Your workspace is empty")
            return

        # Only filter those items supporting definition
        supported_items = sorted(
            [
                {"compound_name": c_name, "id": item_id}
                for item_id, c_name in ws_items
                if _is_supported_for_import_export(c_name)
            ],
            key=lambda item: item["compound_name"],
        )

        if not supported_items:
            logger.log_warning(
                f"{COMMAND} Export not possible. Workspace items don't support definition"
            )
            return

        selected_items = ui.prompt_select_items(
            "Select items you want to export:",
            [item["compound_name"] for item in supported_items],
        )

        if selected_items:
            ui.print_grey("\n".join(selected_items))
            ui.print_grey("------------------------------")
            filtered_items = [
                item
                for item in supported_items
                if item["compound_name"] in selected_items
            ]

            if ui.prompt_confirm():

                successful_exports = 0

                for item in filtered_items:
                    item = item["compound_name"]
                    args.f = True

                    if _export_item(
                        item,
                        workspace_name,
                        args,
                    ):
                        successful_exports = successful_exports + 1

                ui.print(f"\n⚡ done! {successful_exports} items exported")

    except Exception as e:
        logger.log_error(f"{COMMAND} {e}")


def _export_item(item, workspace_name, args, do_export=True, decode=True):
    """Exports the specified item from the workspace, with options to decode and control export behavior."""
    try:

        if not _is_supported_for_import_export(item):
            logger.log_warning(f"{COMMAND} '{item}' Not supported")
            return

        if not (args.f or ui.prompt_confirm()):
            logger.log_warning(f"{COMMAND} {constant.WARNING_OPERATION_CANCELLED}")
            return

        # Check if the path is an array, and if true join it using whitespace
        export_path = args.o
        if isinstance(export_path, list):
            export_path = " ".join(export_path).strip("\"'")

        args.from_path = f"{workspace_name}/{item}"
        item_name, item_type = item.split(".", 1)
        tenant_id = Context().get_tenant_id
        workspace_id = mem_store.get_workspace_id(tenant_id, workspace_name)
        item_id = mem_store.get_item_id(tenant_id, workspace_id, item)
        args.ws_id, args.id, args.item_type = workspace_id, item_id, item_type
        args.format = format_mapping.get(types.FabricItemType(item_type), "")

        item_def = item_api.get_item_withdefinition(args)

        if decode:
            item_def = _decode_payload(item_def)

        if do_export:
            # TODO export  lakehouse + environment
            export_path = f"{export_path}/{item}"
            os.makedirs(export_path, exist_ok=True)
            ui.print_grey(f"Exporting '{args.from_path}' → '{export_path}'...")

            # Clean notebook cells for notebook
            # if types.FabricItemType(item_type) == types.FabricItemType.NOTEBOOK:
            #     notebook_json = item_def["definition"]["parts"][0]["payload"]
            #     if def_payload:
            #         tags_to_clean = ["outputs"]
            #         item_def = _clean_notebook_cells(notebook_json, tags_to_clean)

            _export_json_parts(item_def["definition"], export_path)
            ui.print_done(f"{COMMAND} '{item}' exported")

        return item_def

    except Exception as e:
        logger.log_error(f"{COMMAND} {e}")


# Utils
def _is_supported_for_import_export(item):
    item_name, item_type = item.split(".", 1)

    supported_types = {
        types.FabricItemType.REPORT,
        types.FabricItemType.SPARK_JOB_DEFINITION,
        types.FabricItemType.SEMANTIC_MODEL,
        types.FabricItemType.NOTEBOOK,
        types.FabricItemType.KQL_DASHBOARD,
        types.FabricItemType.DATA_PIPELINE,
        types.FabricItemType.KQL_QUERYSET,
        # types.FabricItemType.ENVIRONMENT #TODO ask Shu for an example
    }

    return types.FabricItemType(item_type) in supported_types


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


def _clean_notebook_cells(ntbk_json, tags_to_clean):
    for cell in ntbk_json["cells"]:
        for tag in tags_to_clean:
            if tag in cell:
                cell[tag] = []

    return ntbk_json


def _export_json_parts(definition, export_dir):
    """
    Export each 'payload' in the 'parts' array to a file named based on 'path' in 'parts'.
    The 'payload' content will be saved as the file's content.
    """
    if not os.path.exists(export_dir):
        os.makedirs(export_dir)  # Ensure directory exists

    parts = definition.get("parts", [])

    for part in parts:
        path = part.get("path", "").lstrip(
            "/"
        )  # Strip leading slashes to make a valid file name
        payload = part.get("payload", {})

        # Create the full file path using the given export_dir and path from the part
        file_path = os.path.join(export_dir, path)

        # Create the directory for the file if it doesn't exist
        file_dir = os.path.dirname(file_path)
        if not os.path.exists(file_dir):
            os.makedirs(file_dir)

        # Write the payload content to the file
        with open(file_path, "w") as f:
            if isinstance(payload, dict):
                # If the payload is a dictionary, treat it as JSON
                json.dump(payload, f, indent=4)
            else:
                # Otherwise, write the payload as plain text (TDML or other formats)
                f.write(payload)
