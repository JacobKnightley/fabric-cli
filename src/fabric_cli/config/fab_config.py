import json

from fabric_cli.core import fab_constant
from fabric_cli.core import fab_state_config
from fabric_cli.utils import fab_ui as ui
from fabric_cli.utils import fab_mem_store as mem_store
from fabric_cli.client import fab_api_capacity as capacity_api
from fabric_cli.core.fab_commands import Command
from fabric_cli.utils.fab_custom_exception import CustomError
from fabric_cli.utils.fab_error_parser import handle_custom_exceptions


@handle_custom_exceptions()
def set_config(args):
    key = args.key.lower()
    value = args.value

    ui.print_grey(f"Updating '{key}' value...")
    if key not in fab_constant.CONFIG_KEYS:
        raise CustomError(
            f"'{key}' is not a known configuration key",
            fab_constant.ERROR_INVALID_INPUT,
        )

    if _can_key_contain_value(key, value):
        if key == fab_constant.FAB_DEFAULT_CAPACITY:
            _set_capacity(args, value)
        else:
            _set_config(key, value)
    else:
        raise CustomError(
            f"'{value}' is not a valid value for '{key}'. Allowed values are: {fab_constant.CONFIG_KEYS[key]}",
            fab_constant.ERROR_INVALID_INPUT,
        )


@handle_custom_exceptions()
def get_config(args):
    key = args.key.lower()
    if key not in fab_constant.CONFIG_KEYS:
        raise CustomError(
            f"'{key}' is not a known configuration key",
            fab_constant.ERROR_INVALID_INPUT,
        )
    else:
        value = fab_state_config.get_config(key)
        if value:
            ui.print_grey(value)


@handle_custom_exceptions()
def list_configs(args):
    configs = fab_state_config.list_configs()
    matching_items = [
        {"setting": key, "value": value}
        for key, value in configs.items()
        if key in fab_constant.CONFIG_KEYS
    ]
    columns = ["setting", "value"]
    ui.print_entries_unix_style(matching_items, columns, header=True)


@handle_custom_exceptions()
def clear_cache(args):
    mem_store.clear_caches()
    ui.print_done("Cleared the cache")


# Utils
def _can_key_contain_value(key, value):
    if key in fab_constant.CONFIG_KEYS:
        allowed_values = fab_constant.CONFIG_KEYS[key]
        if allowed_values == []:  # Empty list means it can accept any value
            return True
        return value in allowed_values
    return False


def _set_config(key, value, debug=True):
    fab_state_config.set_config(key, value)
    if debug:
        ui.print_done(f"Configuration '{key}' set to '{value}'")


def _set_capacity(args, value):
    response = capacity_api.list_capacities(args)
    if response.status_code in (200, 201):
        data = json.loads(response.text)
        for item in data.get("value", []):
            if item.get("displayName", "").lower() == value.lower():
                _set_config(fab_constant.FAB_DEFAULT_CAPACITY, value)
                _set_config(fab_constant.FAB_DEFAULT_CAPACITY_ID, item.get("id"), False)
                return
        raise CustomError(
            f"'{value}' not a valid capacity", fab_constant.ERROR_INVALID_INPUT
        )
