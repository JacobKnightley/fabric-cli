import json
import os

from fabric_cli.client import fab_api_capacity as capacity_api
from fabric_cli.core import fab_constant, fab_state_config
from fabric_cli.utils import fab_ui as utils_ui
from fabric_cli.utils import fab_util as utils
from fabric_cli.utils.fab_custom_exception import CustomError


def exec_command(args):
    key = args.key.lower()
    value = args.value.strip().strip("'").strip('"')

    utils_ui.print_grey(f"Updating '{key}' value...")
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


# Utils
def _can_key_contain_value(key, value):
    if key in fab_constant.CONFIG_KEYS:
        allowed_values = fab_constant.CONFIG_KEYS[key]
        if allowed_values == []:  # Empty list means it can accept any value
            return True
        return value in allowed_values
    return False


def _set_config(key, value, debug=True):

    # Check if path exists
    if key in (
        fab_constant.FAB_LOCAL_DEFINITION_LABELS,
        fab_constant.FAB_LOCAL_COMMAND_YAML,
    ):
        if value is None:
            raise CustomError("The provided path for valueis None, which is invalid")

        if not os.path.exists(value):
            raise CustomError("Invalid_path: No such file or directory")

    previous_mode = fab_state_config.get_config(key)
    fab_state_config.set_config(key, value)
    if debug:
        utils_ui.print_done(f"Configuration '{key}' set to '{value}'")

    current_mode = fab_state_config.get_config(fab_constant.FAB_MODE)

    # Check for Mode transition and exit
    if (
        key == fab_constant.FAB_MODE
        and current_mode == fab_constant.FAB_MODE_COMMANDLINE
        and previous_mode == fab_constant.FAB_MODE_INTERACTIVE
    ):
        utils_ui.print("Exiting interactive mode. Goodbye!")
        os._exit(0)


def _set_capacity(args, value):
    # Remove .Capacity from name if provided
    value = utils.remove_dot_suffix(value, ".Capacity")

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
