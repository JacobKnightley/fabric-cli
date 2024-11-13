import json

from fabric_cli import constant, logger, state_config
from fabric_cli.utils import fab_ui as ui
from fabric_cli.utils import fab_mem_store as mem_store
from fabric_cli.client import fab_api_capacity as capacity_api
from fabric_cli.commands import Command
from fabric_cli.utils.fab_custom_exception import CustomError


def set_config(args):
    try:
        key = args.key.lower()
        value = args.value

        ui.print_grey(f"Updating '{key}' value...")
        if key not in constant.CONFIG_KEYS:
            logger.log_warning(
                f"{key}' is not a known configuration key",
                f"config {args.config_subcommand}",
            )
            return

        if _can_key_contain_value(key, value):
            if key == constant.FAB_DEFAULT_CAPACITY:
                _set_capacity(args, value)
            else:
                _set_config(key, value)
        else:
            logger.log_warning(
                f"'{value}' is not a valid value for '{key}'. Allowed values are: {constant.CONFIG_KEYS[key]}",
                f"config {args.config_subcommand}",
            )
    except Exception as e:
        _log_exception(e, Command.CONFIG_SET.value)


def get_config(args):
    try:
        key = args.key.lower()
        if key not in constant.CONFIG_KEYS:
            logger.log_warning(
                f"'{key}' is not a known configuration key",
                f"config {args.config_subcommand}",
            )
        else:
            value = state_config.get_config(key)
            if value:
                ui.print_grey(value)
    except Exception as e:
        _log_exception(e, Command.CONFIG_GET.value)


def list_configs(args):
    try:
        configs = state_config.list_configs()
        matching_items = [
            {"setting": key, "value": value}
            for key, value in configs.items()
            if key in constant.CONFIG_KEYS
        ]
        columns = ["setting", "value"]
        ui.print_entries_unix_style(matching_items, columns, header=True)
    except Exception as e:
        _log_exception(e, Command.CONFIG_LS.value)


def clear_cache(args):
    try:
        mem_store.clear_caches()
        ui.print_done("Cleared the cache")
    except Exception as e:
        _log_exception(e, Command.CONFIG_CLEAR_CACHE.value)


# Utils
def _can_key_contain_value(key, value):
    if key in constant.CONFIG_KEYS:
        allowed_values = constant.CONFIG_KEYS[key]
        if allowed_values == []:  # Empty list means it can accept any value
            return True
        return value in allowed_values
    return False


def _set_config(key, value, debug=True):
    state_config.set_config(key, value)
    if debug:
        ui.print_done(f"Configuration '{key}' set to '{value}'")


def _set_capacity(args, value):
    response = capacity_api.list_capacities(args)
    if response.status_code in (200, 201):
        data = json.loads(response.text)
        for item in data.get("value", []):
            if item.get("displayName", "").lower() == value.lower():
                _set_config(constant.FAB_DEFAULT_CAPACITY, value)
                _set_config(constant.FAB_DEFAULT_CAPACITY_ID, item.get("id"), False)
                return
        logger.log_warning(
            f"'{value}' not a valid capacity", f"config {args.config_subcommand}"
        )
        return


def _log_exception(e, command):
    if isinstance(e, CustomError):
        logger.log_error(str(e), command)
    else:
        raise
