import json, base64, os

from fabric_cli import logger, constant
from fabric_cli.commands import Command
from fabric_cli.context import Context
from fabric_cli.utils import fab_ui as ui
from fabric_cli.client import fab_api_item as item_api
from fabric_cli.utils import fab_itemtype as types
from fabric_cli.utils import fab_mem_store as mem_store
from fabric_cli.utils import fab_util as utils
from fabric_cli.utils.fab_custom_exception import CustomError



# TODO [J] move to Hierarchy refactor
format_mapping = {
    types.FabricItemType.SPARK_JOB_DEFINITION: "?format=SparkJobDefinitionV1",
    types.FabricItemType.NOTEBOOK: "?format=ipynb",
}


def exec_command(args, path_type, context):

    args.output = utils.process_nargs(args.output)

    context_type_functions = {
        constant.CONTEXT_TYPE_WORKSPACE: lambda: _export_workspace(
            context["workspace_name"], args
        ),
        constant.CONTEXT_TYPE_ITEM: lambda: _export_item(
            context["item_name"], context["workspace_name"], args
        ),
    }

    context_function = context_type_functions.get(context["type"])
    if context_function:
        context_function()
    else:
        raise CustomError("Not supported")


def _export_workspace(workspace_name, args):

    tenant_id = Context().get_tenant_id()
    workspace_id = mem_store.get_workspace_id(tenant_id, workspace_name)
    ws_items = mem_store.get_workspace_items(tenant_id, workspace_id)

    if not ws_items:
        logger.log_warning("Your workspace is empty", args.command_path)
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
        raise CustomError("Export not possible. Existing items don't support definition", constant.ERROR_NOT_SUPPORTED)

    selected_items = ui.prompt_select_items(
        "Select items you want to export:",
        [item["compound_name"] for item in supported_items],
    )

    if selected_items:
        ui.print_grey("\n".join(selected_items))
        ui.print_grey("------------------------------")
        filtered_items = [
            item for item in supported_items if item["compound_name"] in selected_items
        ]

        if not (args.force or ui.prompt_confirm()):
            logger.log_warning(constant.WARNING_OPERATION_CANCELLED, args.command_path)
            return

        successful_exports = 0

        for item in filtered_items:
            item = item["compound_name"]
            args.force = True
            if _export_item(
                item,
                workspace_name,
                args,
            ):
                successful_exports = successful_exports + 1

        print("")
        ui.print_done(f"{successful_exports} item(s) exported")


def _export_item(item, workspace_name, args, do_export=True, decode=True):

    if not _is_supported_for_import_export(item):
        raise CustomError("'{item}' not supported for import/export", constant.ERROR_NOT_SUPPORTED)

    if not (args.force or ui.prompt_confirm()):
        logger.log_warning(constant.WARNING_OPERATION_CANCELLED, args.command_path)
        return

    # Check if the path is an array, and if true join it using whitespace
    export_path = args.output
    if isinstance(export_path, list):
        export_path = " ".join(export_path).strip("\"'")

    item_name, item_type = item.split(".", 1)
    tenant_id = Context().get_tenant_id
    workspace_id = mem_store.get_workspace_id(tenant_id, workspace_name)
    item_id = mem_store.get_item_id(tenant_id, workspace_id, item)

    args.from_path = f"{workspace_name}/{item}"
    args.ws_id, args.id, args.item_type = workspace_id, item_id, item_type
    args.format = format_mapping.get(types.FabricItemType(item_type), "")

    item_def = item_api.get_item_withdefinition(args)

    if decode:
        item_def = _decode_payload(item_def)

    if do_export:
        export_path = f"{export_path}/{item}"
        os.makedirs(export_path, exist_ok=True)
        ui.print_grey(f"Exporting '{args.from_path}' → '{export_path}'...")

        _export_json_parts(item_def["definition"], export_path)
        ui.print_done(f"'{item}' exported")

    return item_def


# Utils
# TODO [J] move to Hierarchy refactor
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
        types.FabricItemType.EVENTHOUSE,
        types.FabricItemType.KQL_DATABASE,
        types.FabricItemType.MIRRORED_DATABASE,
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

        file_dir = os.path.dirname(file_path)
        if not os.path.exists(file_dir):
            os.makedirs(file_dir)

        # TODO move to storage_utils
        with open(file_path, "w") as f:
            if isinstance(payload, dict):
                json.dump(payload, f, indent=4)
            else:
                f.write(payload)
