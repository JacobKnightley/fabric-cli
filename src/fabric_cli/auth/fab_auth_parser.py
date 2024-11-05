from fabric_cli import constant
from fabric_cli.utils import fab_ui as ui
from fabric_cli.auth import fab_auth as auth


commands = {
    "Commands": {
        "login": "Log in to a Fabric account.",
        "logout": "Log out of a Fabric account.",
    },
}


def register_parser(subparsers):
    parser = subparsers.add_parser("auth")
    parser.set_defaults(func=show_help)
    auth_subparsers = parser.add_subparsers(dest="auth_command", required=False)

    # Subcommand for 'login'
    login_parser = auth_subparsers.add_parser("login", help="Execute login command.")
    login_parser.add_argument("--u", required=False)
    login_parser.add_argument("--p", required=False)
    login_parser.add_argument("--tenant", required=False)


    login_parser.set_defaults(func=auth.init)

    # Subcommand for 'logout'
    logout_parser = auth_subparsers.add_parser("logout", help="Execute logout command.")
    logout_parser.set_defaults(func=auth.logout)


def show_help(args):
    ui.display_help(commands, custom_header=constant.COMMAND_LOGIN_DESCRIPTION)
