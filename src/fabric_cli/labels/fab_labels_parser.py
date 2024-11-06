from fabric_cli import constant
from fabric_cli.utils import fab_ui as ui
from fabric_cli.utils import fab_error_parser as error_parser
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
    set_examples = [
        "# TODO",
    ]
    set_parser = labels_subparsers.add_parser("set", examples=set_examples)
    set_parser.add_argument("directory", nargs="+", type=str, help="Directory path")
    set_parser.add_argument("--id", metavar="", required=True, help="Label ID")
    set_parser.add_argument("-f", required=False, action="store_true", help="Force")

    set_parser.usage = f"{error_parser.get_usage_prog(set_parser)}"
    set_parser.set_defaults(func=labels.set_command)

    # Subcommand for 'rm'
    rm_examples = [
        "# TODO",
    ]
    rm_parser = labels_subparsers.add_parser(
        "rm", aliases=["del"], examples=rm_examples
    )
    rm_parser.add_argument("directory", nargs="+", type=str, help="Directory path")
    rm_parser.add_argument("-f", required=False, action="store_true", help="Force")

    rm_parser.usage = f"{error_parser.get_usage_prog(rm_parser)}"
    rm_parser.set_defaults(func=labels.rm_command)


def show_help(args):
    ui.display_help(commands, custom_header=constant.COMMAND_LABELS_DESCRIPTION)
