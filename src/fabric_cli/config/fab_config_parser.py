from fabric_cli import constant
from fabric_cli.utils import fab_ui as ui
from fabric_cli.utils import fab_error_parser as error_parser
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
    set_examples = [
        "# switch to command line mode",
        "$ config set fab_mode command_line\n",
        "# set default capacity",
        "$ config set fab_default_capacity Trial-20240216T095351Z-a7dhjdf6\n",
        "See all settings at https://aka.ms/fabric-cli",
    ]
    parser_set = config_subparsers.add_parser(
        "set",
        help="Set a configuration value",
        examples=set_examples,
    )
    parser_set.add_argument("key", help="Configuration key")
    parser_set.add_argument("value", help="Configuration value")

    parser_set.usage = f"{error_parser.get_usage_prog(parser_set)}"
    parser_set.set_defaults(func=config.set_config)

    # Subcommand for 'get'
    get_examples = [
        "# get current CLI mode",
        "$ config get fab_mode\n",
        "# get default capacity",
        "$ config get fab_default_capacity\n",
        "See all settings at https://aka.ms/fabric-cli",
    ]
    parser_get = config_subparsers.add_parser(
        "get",
        help="Get a configuration value",
        examples=get_examples,
    )
    parser_get.add_argument("key", help="Configuration key")

    parser_get.usage = f"{error_parser.get_usage_prog(parser_get)}"
    parser_get.set_defaults(func=config.get_config)

    # Subcommand for 'ls'
    ls_examples = []
    parser_ls = config_subparsers.add_parser(
        "ls",
        help="List all configuration values",
        aliases=["dir"],
        examples=ls_examples,
    )

    parser_ls.usage = f"{error_parser.get_usage_prog(parser_ls)}"
    parser_ls.set_defaults(func=config.list_configs)

    # Subcommand for 'clear-cache'
    clearcache_examples = []
    parser_clear_cache = config_subparsers.add_parser(
        "clear-cache",
        help="Clear the configuration cache",
        examples=clearcache_examples,
    )

    parser_clear_cache.usage = f"{error_parser.get_usage_prog(parser_clear_cache)}"
    parser_clear_cache.set_defaults(func=config.clear_cache)


def show_help(args):
    ui.display_help(commands, custom_header=constant.COMMAND_CONFIG_DESCRIPTION)
