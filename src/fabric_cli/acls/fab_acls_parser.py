import sys

from fabric_cli import constant
from fabric_cli.utils import fab_ui as ui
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
    ls_parser = acls_subparsers.add_parser("ls")
    ls_parser.add_argument("directory", nargs="+", type=str)
    ls_parser.add_argument("-l", required=False, action="store_true")
    ls_parser.set_defaults(func=acls.ls_command)

    # Subcommand for 'rm'
    rm_parser = acls_subparsers.add_parser("rm", aliases=["del"])
    rm_parser.add_argument("directory", nargs="+", type=str)
    rm_parser.add_argument("--identity", required=True)
    rm_parser.add_argument("-f", required=False, action="store_true")
    rm_parser.set_defaults(func=acls.rm_command)

    # Subcommand for 'get'
    get_parser = acls_subparsers.add_parser("get")
    get_parser.add_argument("directory", nargs="+", type=str)
    get_parser.add_argument("-p", required=False)
    get_parser.add_argument("-o", required=False)
    get_parser.set_defaults(func=acls.get_command)

    # Subcommand for 'set'
    set_parser = acls_subparsers.add_parser("set")
    set_parser.add_argument("directory", nargs="+", type=str)
    set_parser.add_argument("-i", required=True)
    set_parser.add_argument("-f", required=False, action="store_true")
    set_parser.set_defaults(func=acls.set_command)


def show_help(args):
    ui.display_help(commands, custom_header=constant.COMMAND_ACLS_DESCRIPTION)
