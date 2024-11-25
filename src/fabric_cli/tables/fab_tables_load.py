import json

from fabric_cli import constant
from fabric_cli.utils.fab_custom_exception import CustomError
from fabric_cli.utils import fab_ui as ui
from fabric_cli.client import fab_api_tables as tables_api
from fabric_cli.client import fab_api_onelake as onelake_api
from fabric_cli.utils import fab_handle_context as handle_context


def exec_command(args):

    # Using the file paramter
    # 1. Check if the file is a single file or a directory
    path_type, context = handle_context.get_command_context(args.file, False)

    # Check if the path is a file or a folder
    # Get the item from onelake to check if it is a file or a folder
    _args = type("", (), {})()
    workspace_id = context["workspace_id"]
    item_id = context["item_id"]
    third_part = context["result"]["third_part"]
    _args.from_path = f"{workspace_id}/{item_id}/{third_part}"
    response = onelake_api.get_properties(_args)

    if response.headers["x-ms-resource-type"] == "directory":
        _path_type = "Folder"
    elif response.headers["x-ms-resource-type"] == "file":
        _path_type = "File"
    else:
        raise CustomError(
            f"Invalid path. Please provide a valid file or directory",
            constant.ERROR_INVALID_PATH,
        )

    # Build the payload
    _payload = {
        "pathType": _path_type,  # Values are: "File", "Folder"
        "relativePath": context["result"]["third_part"],  # Path inside the lakehouse
        "mode": args.mode.capitalize(),
    }

    # Set the formatOptions based on the format
    _payload["formatOptions"] = json.loads(args.configuration)
    args.configuration = None
    _payload["formatOptions"]["format"] = args.format.capitalize()

    # Add the file extension if it is defined
    if args.extension:
        _payload["extension"] = args.extension
    if _payload["pathType"] == "Folder":
        _payload["recursive"] = True

    response = tables_api.load_table(args, payload=json.dumps(_payload))

    if response.status_code == 202:
        ui.print_done(f"Load table operation started")
    elif response.status_code in [200, 201]:
        ui.print_done(f"Table '{args.table_name}' loaded successfully")
