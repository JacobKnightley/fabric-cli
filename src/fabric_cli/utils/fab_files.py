import sys, json


def load_json_from_path(file_path):
    try:
        with open(file_path, "r") as file:
            data = json.load(file)
            return data

    except FileNotFoundError:
        print(f"The file at {file_path} was not found.")
        sys.exit(1)

    except json.JSONDecodeError:
        print(f"The file at {file_path} is not a valid JSON file.")
        sys.exit(1)
