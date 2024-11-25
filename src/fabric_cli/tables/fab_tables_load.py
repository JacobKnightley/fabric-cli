import json

from fabric_cli.core import fab_constant
from fabric_cli.core.fab_hiearchy import (
    FabricElement,
    Tenant,
    Workspace,
    Item,
    OneLakeItem,
)
from fabric_cli.utils.fab_custom_exception import CustomError
from fabric_cli.utils import fab_ui as ui
from fabric_cli.client import fab_api_tables as tables_api
from fabric_cli.client import fab_api_onelake as onelake_api
from fabric_cli.utils import fab_handle_context as handle_context


def exec_command(args, context: OneLakeItem):

    # Using the file paramter
    # 1. Check if the file is a single file or a directory
    file_context = handle_context.get_command_context(args.file, False)

    # Check if the path is a file or a folder
    # Get the item from onelake to check if it is a file or a folder
    _args = type("", (), {})()
    _args.from_path = file_context.get_path_id().strip("/")
    response = onelake_api.get_properties(_args)

    if response.headers["x-ms-resource-type"] == "directory":
        _path_type = "Folder"
    elif response.headers["x-ms-resource-type"] == "file":
        _path_type = "File"
    else:
        raise CustomError(
            f"Invalid path. Please provide a valid file or directory",
            fab_constant.ERROR_INVALID_PATH,
        )

    # Build the payload
    _payload = {
        "pathType": _path_type,  # Values are: "File", "Folder"
        # Path inside the lakehouse
        "relativePath": file_context.get_local_path(),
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
