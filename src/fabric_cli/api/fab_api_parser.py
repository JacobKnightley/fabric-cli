from fabric_cli import constant
from fabric_cli.utils import fab_ui as ui
from fabric_cli.utils import fab_error_parser as error_parser
from fabric_cli.api import fab_api as api

commands = {
    "Commands": {
        "get": "Perform a GET request.",
        "post": "Perform a POST request.",
        "put": "Perform a PUT request.",
        "patch": "Perform a PATCH request.",
        "delete": "Perform a DELETE request.",
    },
}


def register_parser(subparsers):
    api_examples = ["# TODO"]
    api_parser = subparsers.add_parser(
        "api", help=constant.COMMAND_API_DESCRIPTION, examples=api_examples
    )
    api_parser.add_argument("endpoint", metavar="<endpoint>", help="API endpoint URI")
    api_parser.add_argument(
        "-X",
        "--method",
        required=False,
        default="get",
        metavar="",
        choices=["get", "post", "delete", "put", "patch"],
        help="HTTP method (get, post, post, delete, put, patch). Optional, default: get",
    )
    api_parser.add_argument(
        "-i", "--input", nargs="+", default=None, help="Request body (if applicable)"
    )
    api_parser.add_argument(
        "--audience",
        required=False,
        default=None,
        metavar="",
        choices=["fabric", "storage"],
        help="Audience for token (fabric, storage). Optional, default: fabric",
    )
    api_parser.add_argument(
        "--param", metavar="", action="append", help="Query parameters. Optional"
    )
    api_parser.add_argument(
        "-H", "--header", metavar="", action="append", help="Additional headers. Optional"
    )
    api_parser.add_argument(
        "--show_headers", action="store_true", help="Include headers in output. Optional"
    )

    api_parser.usage = f"{error_parser.get_usage_prog(api_parser)}"
    api_parser.set_defaults(func=api.request_command)

    # parser.set_defaults(func=show_help)
    # subparsers_api = parser.add_subparsers(dest="api_command")

    # add_api_subparser(subparsers_api, "get", method="get")
    # add_api_subparser(subparsers_api, "post", method="post")
    # add_api_subparser(subparsers_api, "put", method="put")
    # add_api_subparser(subparsers_api, "patch", method="patch")
    # add_api_subparser(subparsers_api, "delete", method="delete")


def add_api_subparser(subparsers, command, method="get"):
    sp_api = subparsers.add_parser(
        command, help=f"Invoke Fabric API with {method.upper()} method"
    )
    sp_api.add_argument("uri", metavar="<uri>", help="API endpoint URI")
    sp_api.add_argument(
        "-X",
        "--method",
        required=False,
        default=method,
        metavar="",
        choices=["get", "post", "delete", "put", "patch"],
        help="HTTP method (get, post, post, delete, put, patch). Default: get",
    )
    sp_api.add_argument(
        "--json", nargs="+", default=None, help="Request body (if applicable)"
    )
    sp_api.add_argument(
        "--audience",
        required=False,
        default=None,
        metavar="",
        choices=["fabric", "storage"],
        help="Audience for token (fabric, storage)",
    )
    sp_api.add_argument("--param", metavar="", action="append", help="Query parameters")
    sp_api.add_argument(
        "-H", "--header", metavar="", action="append", help="Additional headers"
    )
    sp_api.add_argument(
        "--show_headers", action="store_true", help="Include headers in output"
    )

    sp_api.usage = f"{error_parser.get_usage_prog(sp_api)}"
    sp_api.set_defaults(func=api.request_command)


def show_help(args):
    ui.display_help(commands, custom_header=constant.COMMAND_API_DESCRIPTION)
