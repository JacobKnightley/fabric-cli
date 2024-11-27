import json, os, re
from argparse import Namespace

from fabric_cli.core import fab_logger
from fabric_cli.core import fab_constant
from fabric_cli.utils import fab_ui as ui
from fabric_cli.utils.fab_custom_exception import CustomError
from fabric_cli.utils import fab_mem_store as mem_store
from fabric_cli.client import fab_api_onelake as onelake_api


# Read from local, Lakehouse/Files


def read_from_storage(source_path):
    path_type = _get_path_type(source_path)

    if path_type == "lakehouse":
        _read_from_lakehouse(source_path)
    elif path_type == "local":
        _read_from_local(source_path)


def _read_from_local(path):

    if path.startswith("{") and path.endswith("}"):
        configuration = json.loads(path.replace("'", '"'))
        return configuration
    else:
        try:
            with open(path, "r") as file:
                configuration = json.load(file)
                return configuration
        except Exception as e:
            fab_logger.error(
                f"Invalid JSON content: {path}. Error: {str(e)}",
                fab_constant.ERROR_NOT_RUNNABLE,
            )


def _read_from_lakehouse(path):
    print(f"Data read from Lakehouse at path: {path}")
    return {}


# Write to local, Lakehouse/Files


def write_to_storage(file_path, data, export=False):
    path_type = _get_path_type(file_path)

    if path_type == "lakehouse":
        _write_to_lakehouse(file_path, data, export)
    elif path_type == "local":
        _write_to_local(file_path, data, export)


def _write_to_local(file_path, data, export):

    if re.match(
        r"^[a-zA-Z]+://", file_path
    ):  # This matches valid URL-like paths (http://, https://, etc.)
        raise CustomError(f"Cannot access '{file_path}'. No such file or directory")

    file_path = os.path.normpath(
        file_path
    )  # Convert to a standard path format (Unix/Windows)

    file_dir = os.path.dirname(file_path)

    if not os.path.exists(file_dir):
        # parent_dir = os.path.dirname(file_dir)
        # if not os.path.exists(parent_dir):
        #     raise CustomError(
        #         f"Cannot access '{parent_dir}'. No such file or directory"
        #     )
        os.makedirs(file_dir, exist_ok=False)

    processed_data, is_json = _validate_json(data)
    try:
        if is_json:
            if not export:
                file_path += ".json"
            with open(file_path, "w") as f:
                json.dump(processed_data, f, indent=4)
            if not export:
                ui.print_done("Export completed (JSON)")
        else:
            with open(file_path, "w") as f:
                f.write(
                    processed_data
                    if isinstance(processed_data, str)
                    else str(processed_data)
                )
            if not export:
                ui.print_done("Export completed (file)")
    except Exception as e:
        raise IOError(f"Failed to write to local file: {e}")


def _write_to_lakehouse(file_path, data, export):

    processed_data, is_json = _validate_json(data)
    if is_json:
        data = json.dumps(processed_data)
        if not export:
            file_path += ".json"

    result = _extract_lakehouse_guids_and_path(file_path)
    workspace_id = result["workspace_guid"]
    lakehouse_id = result["item_guid"]
    relative_path = result["path"]

    if not relative_path.startswith("Files"):
        raise CustomError(f"Write is supported to Lakehouse/Files. Use /Files")

    args = Namespace()
    args.to_path = f"{workspace_id}/{lakehouse_id}/{relative_path}"

    try:
        response = onelake_api.touch_file(args)
        if response.status_code == 201:
            onelake_api.append_file(args, data, 0)
            onelake_api.flush_file(args, len(data))
            if not export:
                ui.print_done("Export completed")
    except Exception as e:
        raise CustomError(f"Cannot access '{file_path}'. No such file or directory")


# Utils
def _get_path_type(path):
    if (
        path.startswith("https://") or path.startswith("abfss://")
    ) and "onelake.dfs.fabric.microsoft.com" in path:
        return "lakehouse"
    else:
        return "local"


def _extract_lakehouse_guids_and_path(url):
    if url.startswith("https://"):
        parts = url.split("/")
        return {
            "workspace_guid": parts[3],
            "item_guid": parts[4],
            "path": "/".join(parts[5:]),
        }
    elif url.startswith("abfss://"):
        parts = url.split("/")
        if len(parts) < 4:
            raise ValueError(f"Incomplete ABFSS URL: {url}")

        workspace_identifier = parts[2].split("@")[
            0
        ]  # Extract the workspace GUID or name
        item_identifier = parts[3]  # Extract the lakehouse GUID or name

        return {
            "workspace_guid": workspace_identifier,
            "item_guid": item_identifier,
            "path": "/".join(parts[4:]),
        }
    else:
        raise ValueError("Invalid URL format")


def _validate_json(data):
    try:
        if isinstance(data, str):
            return json.loads(data), True
        elif isinstance(data, (dict, list)):
            return data, True
        else:
            raise ValueError("Data is not JSON-compatible.")
    except json.JSONDecodeError:
        return data, False
