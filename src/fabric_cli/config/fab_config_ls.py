from fabric_cli.core import fab_constant
from fabric_cli.core import fab_state_config
from fabric_cli.utils import fab_ui as utils_ui


def exec_command(args):
    configs = fab_state_config.list_configs()

    all_configs = [
        {"setting": key, "value": configs.get(key, "")}
        for key in fab_constant.CONFIG_KEYS
    ]

    columns = ["setting", "value"]
    utils_ui.print_entries_unix_style(all_configs, columns, header=True)
