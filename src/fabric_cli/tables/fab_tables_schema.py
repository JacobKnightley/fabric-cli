import json

from fabric_cli import logger
from fabric_cli.fs import fab_fs as fs
from fabric_cli.utils import fab_ui as ui
from fabric_cli.utils import fab_handle_context as handle_context
from fabric_cli.client import fab_api_onelake as onelake_api


COMMAND = "table schema:"


def exec_command(args):

    try:
        ui.print_grey("Getting table schema...")
        schema = _extract_schema_from_commit_logs(args)
        if schema:
            ui.print_done("Schema extracted successfully")
            _pretty_print_schema(schema)
        else:
            logger.log_error(f"{COMMAND} Failed to extract schema")
    except Exception as e:
        logger.log_error(f"{COMMAND} {e}")


def _pretty_print_schema(schema):
    _schema = json.loads(schema)["fields"]
    ui.print_entries_unix_style(_schema, ["name", "type"], header=True)


def _get_commit_logs(args):

    _delta_log_path = args.path
    _delta_log_path[-1] = _delta_log_path[-1] + "/_delta_log"

    path_type, context = handle_context.get_command_context(
        _delta_log_path, raise_error=True
    )
    workspace_id = context["workspace_id"]
    item_id = context["item_id"]
    third_part = context["result"]["third_part"]
    # Remove .Shortcut for shorcuts
    third_part = fs.remove_dotshortcut_from_path_for_onelake(third_part)
    #args.directory = f"{workspace_id}/{item_id}/{third_part}"
    args.directory = f"{workspace_id}/?recursive=false&resource=filesystem&directory={item_id}/{third_part}&getShortcutMetadata=true"

    response = onelake_api.list_tables_files_recursive(args)

    if response.status_code in {200, 201}:
        file_names = [f["name"] for f in response.json().get("paths", [])]
        json_files = [
            f"{workspace_id}/{item_id}/{f.split('/', 1)[1]}"
            for f in file_names
            if f.endswith(".json") and f != "_temporary"
        ]
        json_files.sort(reverse=True)
        return json_files


def _extract_schema_from_commit_logs(args):

    commit_logs = _get_commit_logs(args)

    for log in commit_logs:
        args.from_path = log
        args.wait = True
        response = onelake_api.read(args)

        if response.status_code in {200, 201}:
            json_string = response.text
            json_objects = json_string.strip().split("\n")

            for obj in json_objects:
                commit_data = json.loads(obj)
                if "metaData" in commit_data:
                    metadata = commit_data["metaData"]
                    schema = metadata["schemaString"]
                    return schema

    return None
