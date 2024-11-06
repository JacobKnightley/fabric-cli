import sys

from fabric_cli import constant
from fabric_cli.utils import fab_ui as ui
from fabric_cli.utils import fab_error_parser as error_parser
from fabric_cli.acls import fab_acls as acls


commands = {
    "Commands": {
        ui.get_os_specific_command("ls"): "List ACLs for workspace or file.",
        ui.get_os_specific_command("rm"): "Remove an ACL from workspace or file.",
        "set": "Set access control on workspaces or files.",
        "get": "Get ACL details for workspace or file.",
    },
}


def register_parser(subparsers):
    parser = subparsers.add_parser("acl")
    parser.set_defaults(func=show_help)
    acls_subparsers = parser.add_subparsers(dest="acls_command")

    # Subcommand for 'ls'
    ls_examples = [
        "# list acl entries for a workspace",
        "$ acl ls w1.workspace\n",
        "# list acl entries for an item",
        "$ acl ls w1.workspace/lh1.lakehouse",
    ]
    ls_parser = acls_subparsers.add_parser("ls", aliases=["dir"], examples=ls_examples)
    ls_parser.add_argument("directory", nargs="+", type=str, help="Directory path")
    ls_parser.add_argument(
        "-l", required=False, action="store_true", help="Show detailed output"
    )

    ls_parser.usage = f"{error_parser.get_usage_prog(ls_parser)}"
    ls_parser.set_defaults(func=acls.ls_command)

    # Subcommand for 'rm'
    rm_examples = [
        "# remove permissions for an identity in a workspace",
        "$ acl rm w1.workspace --identity fab@microsoft.com\n",
        "# remove permissions from an item",
        "$ acl rm w1.workspace/lh1.lakehouse --identity fab@microsoft.com",
    ]

    rm_parser = acls_subparsers.add_parser(
        "rm",
        aliases=["del"],
        examples=rm_examples,
    )
    rm_parser.add_argument("directory", nargs="+", type=str, help="Directory path")
    rm_parser.add_argument(
        "--identity",
        metavar="",
        required=True,
        help="Entra identity name or objectId for SPN",
    )
    rm_parser.add_argument("-f", required=False, action="store_true", help="Force")

    rm_parser.usage = f"{error_parser.get_usage_prog(rm_parser)}"
    rm_parser.set_defaults(func=acls.rm_command)

    # Subcommand for 'get'
    get_examples = [
        "# needs refactor. TODO",
    ]
    get_parser = acls_subparsers.add_parser("get", examples=get_examples)
    get_parser.add_argument("directory", nargs="+", type=str, help="Directory path")
    get_parser.add_argument(
        "-p", metavar="", required=False, help="JSON path to filter"
    )
    get_parser.add_argument(
        "-o", metavar="", required=False, help="Output path for export"
    )

    get_parser.usage = f"{error_parser.get_usage_prog(get_parser)}"
    get_parser.set_defaults(func=acls.get_command)

    # Subcommand for 'set'
    set_examples = [
        "# needs refactor. TODO",
    ]
    # TODO refactor
    set_parser = acls_subparsers.add_parser("set", examples=set_examples)
    set_parser.add_argument("directory", nargs="+", type=str, help="Directory path")
    set_parser.add_argument("-i", metavar="", required=True, help="Input JSON path")
    set_parser.add_argument("-f", required=False, action="store_true", help="Force")

    set_parser.usage = f"{error_parser.get_usage_prog(set_parser)}"
    set_parser.set_defaults(func=acls.set_command)


def show_help(args):
    ui.display_help(commands, custom_header=constant.COMMAND_ACLS_DESCRIPTION)
