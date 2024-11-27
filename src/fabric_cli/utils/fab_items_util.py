import json

from fabric_cli.core.fab_hiearchy import Item
from fabric_cli.core.fab_types import format_mapping
from fabric_cli.client import fab_api_item as item_api
from fabric_cli.fs import fab_fs_export as fs_export
from fabric_cli.core.fab_commands import Command
from fabric_cli.utils.fab_custom_exception import CustomError


def get_item_definition(item: Item, args, decode=True):

    args.force = True
    args.ws_id = item.get_workspace_id()
    args.id = item.get_id()

    try:
        # Obtain item + definition
        item.check_command_support(Command.FS_EXPORT)
        item_def = fs_export._export_item(item, args, do_export=False, decode=decode)
    except CustomError as e:
        # Obtain item
        args.item_uri = format_mapping.get(item.get_item_type(), "items")

        response = item_api.get_item(args, item_uri=True)
        item_def = json.loads(response.text)

    return item_def


def _get_json_paths(json_obj, current_path="", depth=0, max_depth=4):
    paths = []

    if isinstance(json_obj, dict):
        # If the current object is a dictionary, traverse its keys
        for key, value in json_obj.items():
            new_path = f"{current_path}.{key}" if current_path else key
            if depth < max_depth:
                paths.extend(_get_json_paths(value, new_path, depth + 1, max_depth))
            else:
                # If we've reached max depth, only add the path
                paths.append(new_path)

    elif isinstance(json_obj, list):
        # If the current object is a list, traverse its items
        for idx, value in enumerate(json_obj):
            new_path = f"{current_path}[{idx}]"
            if depth < max_depth:
                paths.extend(_get_json_paths(value, new_path, depth + 1, max_depth))
            else:
                # If we've reached max depth, only add the path
                paths.append(new_path)

    else:
        # If it's neither a dictionary nor a list, it's a leaf node (a scalar value)
        paths.append(current_path)

    return paths
