from fabric_cli import constant
from fabric_cli.utils import fab_ui as ui
from fabric_cli.config import fab_config as config


commands = {
    "Commands": {
        "clear-cache": "Clear the cli cache.",
        "get": "Print the value of a given configuration key.",
        ui.get_os_specific_command(
            "ls"
        ): "Print a list of configuration keys and values.",
        "set": "Update configuration with a value for the given key.",
    }
}


def register_parser(subparsers):
    parser = subparsers.add_parser("config", help="Manage configuration settings")
    parser.set_defaults(func=show_help)
    config_subparsers = parser.add_subparsers(dest="config_subcommand")

    # Subcommand for 'set'
    parser_set = config_subparsers.add_parser("set", help="Set a configuration value")
    parser_set.add_argument("key", help="Configuration key")
    parser_set.add_argument("value", help="Configuration value")
    parser_set.set_defaults(func=config.set_config)

    # Subcommand for 'get'
    parser_get = config_subparsers.add_parser("get", help="Get a configuration value")
    parser_get.add_argument("key", help="Configuration key")
    parser_get.set_defaults(func=config.get_config)

    # Subcommand for 'ls'
    parser_ls = config_subparsers.add_parser(
        "ls", help="List all configuration values", aliases=["dir"]
    )
    parser_ls.set_defaults(func=config.list_configs)

    # Subcommand for 'clear-cache'
    parser_clear_cache = config_subparsers.add_parser(
        "clear-cache", help="Clear the configuration cache"
    )
    parser_clear_cache.set_defaults(func=config.clear_cache)


def show_help(args):
    ui.display_help(commands, custom_header=constant.COMMAND_CONFIG_DESCRIPTION)
