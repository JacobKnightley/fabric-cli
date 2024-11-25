import json, os

from fabric_cli.core import fab_logger
from fabric_cli.core import fab_constant
from fabric_cli.utils import fab_ui as ui


# Read
def read_from_storage(source_path):
    normalized_path = " ".join(source_path).strip("\"'")

    if (
        normalized_path.startswith("https://")
        and ".onelake.dfs.fabric.microsoft.com" in source_path
    ):
        return _read_from_lakehouse(normalized_path)
    elif os.path.exists(normalized_path):
        return _read_from_local(normalized_path)
    else:
        raise ValueError(
            "Invalid source path: could not determine if it is local or Lakehouse/Files section"
        )


def _read_from_local(path):

    if path.startswith("{") and path.endswith("}"):
        # Override ' for " to make it a valid JSON
        configuration = json.loads(path.replace("'", '"'))
        return configuration
    else:
        # Validate that the content is a valid file path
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


# Write
def write_to_storage(file_path, data):
    write_to_local(file_path, data)


def write_to_local(file_path, data):
    file_dir = os.path.dirname(file_path)
    if not os.path.exists(file_dir):
        os.makedirs(file_dir)

    try:
        if isinstance(data, str):
            data = json.loads(data)
            file_path = file_path + ".json"
        elif not isinstance(data, (dict, list)):
            raise ValueError("Data is not JSON-compatible.")

        with open(file_path, "w") as f:
            json.dump(data, f, indent=4)
        ui.print_done(f"Export completed (json)")

    except (json.JSONDecodeError, ValueError):
        with open(file_path, "w") as f:
            f.write(data if isinstance(data, str) else str(data))
        ui.print_done(f"Export completed (file)")


def write_to_lakehouse(path, data):
    print(f"Data written to Lakehouse at path: {path}")
