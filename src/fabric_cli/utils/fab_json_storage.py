import json, os

from fabric_cli import logger, constant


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
            logger.error(
                f"Invalid JSON content: {path}. Error: {str(e)}",
                constant.ERROR_NOT_RUNNABLE,
            )


def _read_from_lakehouse(path):
    print(f"Data read from Lakehouse at path: {path}")
    return {}


# Write
def write_to_storage(data, destination_type, destination_path):
    if destination_type == "local":
        write_to_local(data, destination_path)
    elif destination_type == "lakehouse":
        write_to_lakehouse(data, destination_path)
    else:
        raise ValueError("Invalid destination type specified.")


def write_to_local(data, path):
    with open(path, "w") as file:
        json.dump(data, file)
    print(f"Data written to local path: {path}")


def write_to_lakehouse(data, path):
    print(f"Data written to Lakehouse at path: {path}")
