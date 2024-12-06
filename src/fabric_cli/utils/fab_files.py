import sys, json
from fabric_cli.utils import fab_ui as utils_ui
from fabric_cli.utils.fab_custom_exception import CustomError


def load_json_from_path(file_path):
    try:
        with open(file_path, "r") as file:
            data = json.load(file)
            return data

    except FileNotFoundError:
        utils_ui.print(f"The file at {file_path} was not found.")
        raise CustomError(f"The file at {file_path} was not found.")

    except json.JSONDecodeError:
        utils_ui.print(f"The file at {file_path} is not a valid JSON file.")
        raise CustomError(f"The file at {file_path} is not a valid JSON file.")
