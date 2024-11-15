import json

from fabric_cli import logger, constant
from fabric_cli.commands import Command
from fabric_cli.api import fab_api_request as api_request

from fabric_cli.utils.fab_error_parser import handle_custom_exceptions

@handle_custom_exceptions(Command.API.value)
def request_command(args):
    _parse_config_args(args)
    _build_query_parameters(args)
    _build_headers(args)
    api_request.exec_command(args)


# Utils
def _build_query_parameters(args):
    # Helper function to build the query parameters
    query_parameters = {}
    if args.param:
        for param in args.param:
            key, value = param.split("=")
            query_parameters[key] = value

    args.request_params = query_parameters


def _build_headers(args):
    # Helper function to build the headers
    headers = {}
    if args.header:
        for header in args.header:
            key, value = header.split("=")
            headers[key] = value

    args.request_headers = headers


def _parse_config_args(args):
    # Helper function to parse the execution data into a correct json format
    if not args.input:
        return

    # Normalize the content array to a single string without quotes
    normalized_content = " ".join(args.input).strip("\"'")

    if normalized_content.startswith("{") and normalized_content.endswith("}"):
        configuration = json.loads(normalized_content)
    else:
        # Validate that the content is a valid file path
        try:
            with open(normalized_content, "r") as file:
                configuration = json.load(file)
        except Exception as e:
            logger.error(
                f"Invalid JSON content: {normalized_content}. Error: {str(e)}",
                constant.ERROR_INVALID_JSON,
            )
    args.input = configuration
