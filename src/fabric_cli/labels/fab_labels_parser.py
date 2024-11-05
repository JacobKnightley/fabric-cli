from fabric_cli import constant
from fabric_cli.utils import fab_ui as ui
from fabric_cli.labels import fab_labels as labels


commands = {
    "Commands": {
        "set": "Set a sensitivity label to an item.",
        ui.get_os_specific_command("rm"): "Remove a sensitivity label from an item.",
    },
}


def register_parser(subparsers):
    parser = subparsers.add_parser("label")
    parser.set_defaults(func=show_help)
    labels_subparsers = parser.add_subparsers(dest="labels_command")

    # Subcommand for 'set'
    set_parser = labels_subparsers.add_parser("set")
    set_parser.add_argument("directory", nargs="+", type=str)
    set_parser.add_argument("--id", required=True)
    set_parser.add_argument("-f", required=False, action="store_true")
    set_parser.set_defaults(func=labels.set_command)

    # Subcommand for 'rm'
    rm_parser = labels_subparsers.add_parser("rm", aliases=["del"])
    rm_parser.add_argument("directory", nargs="+", type=str)
    rm_parser.add_argument("-f", required=False, action="store_true")
    rm_parser.set_defaults(func=labels.rm_command)


def show_help(args):
    ui.display_help(commands, custom_header=constant.COMMAND_LABELS_DESCRIPTION)
