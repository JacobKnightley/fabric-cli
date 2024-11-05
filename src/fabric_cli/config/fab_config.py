import json

from fabric_cli import constant, logger
from fabric_cli import state_config
from fabric_cli.utils import fab_ui as ui
from fabric_cli.utils import fab_mem_store as mem_store
from fabric_cli.client import fab_api_capacity as capacity_api


COMMAND = "config:"


def set_config(args):
    key = args.key.lower()
    value = args.value

    if key not in constant.CONFIG_KEYS:
        logger.log_warning(f"{COMMAND} '{key}' is not a known configuration key")
        return

    # Check if the key can contain any value and validate if the value is valid
    if _can_key_contain_value(key, value):
        if key == constant.FAB_DEFAULT_CAPACITY:
            _set_capacity(args, value)
        else:
            _set_config(key, value)
    else:
        logger.log_warning(
            f"{COMMAND} '{value}' is not a valid value for '{key}'. Allowed values are: {constant.CONFIG_KEYS[key]}"
        )


def get_config(args):
    key = args.key.lower()
    if key not in constant.CONFIG_KEYS:
        logger.log_warning(f"{COMMAND} '{key}' is not a known configuration key")
    else:
        ui.print_grey(state_config.get_config(key))


def list_configs(args):
    configs = state_config.list_configs()
    for key, value in configs.items():
        if key in constant.CONFIG_KEYS:
            ui.print_grey(f"{key}: {value}")


def clear_cache(args):
    mem_store.clear_caches()
    ui.print_done("Cleared the cache")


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
        ui.print_done(f"{COMMAND} Configuration '{key}' set to '{value}'")


def _set_capacity(args, value):
    # Check is it's a valid Fabric capacity
    try:
        response = capacity_api.list_capacities(args)
        if response.status_code in (200, 201):
            data = json.loads(response.text)
            for item in data.get("value", []):
                if item.get("displayName", "").lower() == value.lower():
                    # Set capacity name
                    _set_config(constant.FAB_DEFAULT_CAPACITY, value)
                    # Set capacity ID
                    _set_config(constant.FAB_DEFAULT_CAPACITY_ID, item.get("id"), False)
                    return
            logger.log_warning(f"{COMMAND} '{value}' not a valid capacity")
            return
    except Exception as e:
        logger.log_error(f"{COMMAND} {e}")
        return
