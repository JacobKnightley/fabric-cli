from fabric_cli.core import fab_constant
from fabric_cli.utils import fab_ui as ui
from fabric_cli.utils import fab_error_parser as error_parser
from fabric_cli.acls import fab_acls as acls


commands = {
    "Commands": {
        ui.get_os_specific_command(
            "ls"
        ): "List ACLs for a workspace, item, or OneLake.",
        ui.get_os_specific_command("rm"): "Remove an ACL from a workspace.",
        "set": "Set access controls on a workspace.",
        "get": "Get ACL details for a workspace, item or OneLake.",
    },
}


def register_parser(subparsers):
    parser = subparsers.add_parser("acl", help=fab_constant.COMMAND_ACLS_DESCRIPTION)
    parser.set_defaults(func=show_help)
    acls_subparsers = parser.add_subparsers(dest="acls_command")

    # Subcommand for 'ls'
    ls_examples = [
        "# list acl entries for a workspace",
        f"$ acl ls ws1.workspace\n",
        "# list acl entries for an item",
        "$ acl ls ws1.workspace/lh1.lakehouse -l",
    ]
    ls_parser = acls_subparsers.add_parser("ls", aliases=["dir"], examples=ls_examples)
    ls_parser.add_argument("path", nargs="+", type=str, help="Directory path")
    ls_parser.add_argument(
        "-l",
        "--long",
        required=False,
        action="store_true",
        help="Show detailed output. Optional",
    )

    ls_parser.usage = f"{error_parser.get_usage_prog(ls_parser)}"
    ls_parser.set_defaults(func=acls.ls_command)

    # Subcommand for 'rm'
    rm_examples = [
        "# remove permissions for an identity in a workspace",
        "$ acl rm ws1.workspace -I <upn | clientId>\n",
    ]

    rm_parser = acls_subparsers.add_parser(
        "rm",
        aliases=["del"],
        examples=rm_examples,
    )
    rm_parser.add_argument("path", nargs="+", type=str, help="Directory path")
    rm_parser.add_argument(
        "-I",
        "--identity",
        metavar="",
        required=True,
        help="Entra identity for user (name) or service principal (clientId)",
    )
    rm_parser.add_argument("-f", "--force", action="store_true", help="Force. Optional")

    rm_parser.usage = f"{error_parser.get_usage_prog(rm_parser)}"
    rm_parser.set_defaults(func=acls.rm_command)

    # Subcommand for 'get'
    get_examples = [
        "# get workspace acl details",
        f"$ acl get ws1.workspace\n",
        "# run JMESPath query",
        "$ acl get ws1.workspace --query [*].principal",
    ]
    get_parser = acls_subparsers.add_parser("get", examples=get_examples)
    get_parser.add_argument("path", nargs="+", type=str, help="Directory path")
    get_parser.add_argument(
        "-q",
        "--query",
        metavar="",
        nargs="+",
        required=False,
        help="JMESPath query to filter. Optional",
    )
    get_parser.add_argument(
        "-o",
        "--output",
        metavar="",
        required=False,
        help="Output path for export. Optional",
    )

    get_parser.usage = f"{error_parser.get_usage_prog(get_parser)}"
    get_parser.set_defaults(func=acls.get_command)

    # Subcommand for 'set'
    set_examples = [
        "# add or update a workspace role assignment",
        "$ acl set ws1.workspace -I <objectId> -R member\n",
    ]
    set_parser = acls_subparsers.add_parser("set", examples=set_examples)
    set_parser.add_argument("path", nargs="+", type=str, help="Directory path")
    set_parser.add_argument(
        "-I",
        "--identity",
        metavar="",
        required=True,
        help="Entra identity for user (objectId) or service principal (objectId)",
    )
    set_parser.add_argument(
        "-R",
        "--role",
        metavar="",
        required=True,
        help="Role (admin, member, contributor, viewer)",
        choices=["admin", "member", "contributor", "viewer"],
    )
    # set_parser.add_argument(
    #     "--type",
    #     metavar="",
    #     default="user",
    #     choices=["user", "serviceprincipal"],
    #     help="Type of the princial (user, serviceprincipal). Optional, default: user",
    # )
    set_parser.add_argument(
        "-f", "--force", action="store_true", help="Force. Optional"
    )

    set_parser.usage = f"{error_parser.get_usage_prog(set_parser)}"
    set_parser.set_defaults(func=acls.set_command)


def show_help(args):
    ui.display_help(commands, custom_header=fab_constant.COMMAND_ACLS_DESCRIPTION)
