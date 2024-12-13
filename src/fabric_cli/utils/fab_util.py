import json

from fabric_cli.core import fab_constant
from fabric_cli.core import fab_state_config
from fabric_cli.core.fab_hiearchy import FabricElement, OneLakeItem
from fabric_cli.core.fab_hiearchy import Item
from fabric_cli.core.fab_types import format_mapping
from fabric_cli.core.fab_commands import Command
from fabric_cli.fs import fab_fs_export as fs_export
from fabric_cli.utils.fab_custom_exception import CustomError

from fabric_cli.client import fab_api_item as item_api


# General utils


def process_nargs(arg):
    if isinstance(arg, list):
        return " ".join(arg).strip("\"'")
    return arg


def remove_dotshortcut_from_path_for_onelake(path, dot_string_to_rm=".Shortcut"):
    return path.replace(dot_string_to_rm, "")


def obtain_id_names_for_onelake(from_context: OneLakeItem, to_context: OneLakeItem):
    from_path_id, from_path_name = extract_paths(from_context)
    to_path_id, to_path_name = extract_paths(to_context)

    return from_path_id, from_path_name, to_path_id, to_path_name


def extract_paths(context: FabricElement):

    path_id = context.get_path_id().lstrip("/")
    path_name = context.get_path().lstrip("/")

    return path_id, path_name


def get_dict_from_params(params, max_depth=2):
    """
    Convert args to dict with a specified max nested level.
    Example:
    args.params = "key1.key2=value2,key1.key3=value3,key4=value4" -> {"key1": {"key2": "value2", "key3": "value3"}, "key4": "value4"}
    """

    params_dict = {}
    if isinstance(params, list):
        _params = " ".join(params).split(",")
    else:
        _params = params.split(",")

    _params = [param.strip() for param in _params if param.strip() != ""]

    params_dict = {}
    for param in _params:
        key, value = param.split("=", 1)
        params_dict = merge_dicts(
            params_dict, get_dict_from_parameter(key, value, max_depth)
        )

    return params_dict


def get_dict_from_parameter(param, value, max_depth=2, current_depth=1):
    """
    Convert args to dict with a specified max nested level.
    Example:
    param = key1.key2 and max_depth=2 -> {"key1": {"key2": value}}
    param = key1.key2 and max_depth=1 -> {"key1.key2": value}
    param = key1.key2.key3 and max_depth=2 -> {"key1": {"key2.key3": value}}
    """
    if max_depth != -1 and current_depth >= max_depth:
        return {param: value}

    if "." in param:
        key, rest = param.split(".", 1)
        return {key: get_dict_from_parameter(rest, value, max_depth, current_depth + 1)}
    else:
        return {param: value}


def merge_dicts(dict1, dict2):
    """
    Merge two dictionaries.
    """
    if not dict1:
        return dict2
    if not dict2:
        return dict1

    for key, value in dict2.items():
        if key in dict1 and isinstance(value, dict):
            dict1[key] = merge_dicts(dict1[key], value)
        else:
            dict1[key] = value

    return dict1


def remove_keys_from_dict(_dict, keys):
    for key in keys:
        if key in _dict:
            del _dict[key]
    return _dict


# Item utils


def get_item_with_definition(item: Item, args, decode=True):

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


def get_capacity_settings():
    az_subscription_id = fab_state_config.get_config(
        fab_constant.FAB_AZ_SUBSCRIPTION_ID
    )
    az_resource_group = fab_state_config.get_config(fab_constant.FAB_AZ_RESOURCE_GROUP)
    az_default_location = fab_state_config.get_config(
        fab_constant.FAB_AZ_DEFAULT_LOCATION
    )
    az_default_admin = fab_state_config.get_config(fab_constant.FAB_AZ_DEFAULT_ADMIN)
    if not az_subscription_id:
        raise CustomError(
            "Azure subscription ID is not set. Set it with 'config set fab_az_subscription_id <subscription_id>'",
            fab_constant.ERROR_INVALID_INPUT,
        )
    if not az_resource_group:
        raise CustomError(
            "Azure resource group is not set. Set it with 'config set fab_az_resource_group <resource_group>'",
            fab_constant.ERROR_INVALID_INPUT,
        )
    if not az_default_location:
        raise CustomError(
            "Azure default location is not set. Set it with 'config set fab_az_default_location <location>'",
            fab_constant.ERROR_INVALID_INPUT,
        )
    if not az_default_admin:
        raise CustomError(
            "Azure default admin is not set. Set it with 'config set fab_az_default_admin <admin>'",
            fab_constant.ERROR_INVALID_INPUT,
        )

    return az_default_admin, az_default_location, az_subscription_id, az_resource_group
