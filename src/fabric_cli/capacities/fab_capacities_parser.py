from fabric_cli.core import fab_constant
from fabric_cli.utils import fab_ui as ui
from fabric_cli.utils import fab_error_parser as error_parser
from fabric_cli.fs import fab_fs as fs

commands = {
    "Commands": {
        "assign": "Assign a capacity to the workspace.",
        "get": "Get capacity details.",
        ui.get_os_specific_command("ls"): "List all capacities.",
        "mkdir": "Create a new capacity.",
        "pause": "Pause a capacity.",
        "resume": "Resume a capacity.",
        ui.get_os_specific_command("rm"): "Delete a capacity.",
        "set": "Update a capacity property.",
        "unassign": "Unassign a capacity from the workspace.",
    },
}


def register_parser(subparsers):
    parser = subparsers.add_parser(
        ".capacities", help=fab_constant.COMMAND_CAPACITIES_DESCRIPTION
    )
    parser.set_defaults(func=show_help)
    capacities_subparsers = parser.add_subparsers(dest="capacities_command")

    # resume (concreto)

    # ls??


def show_help(args):
    ui.display_help(commands, custom_header=fab_constant.COMMAND_CAPACITIES_DESCRIPTION)
