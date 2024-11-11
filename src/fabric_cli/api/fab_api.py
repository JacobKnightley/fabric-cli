import json

from fabric_cli import logger, constant
from fabric_cli.commands import Command
from fabric_cli.api import fab_api_request as api_request

from fabric_cli.utils.fab_custom_exception import CustomError, CustomWarning


def request_command(args):
    try:
        parse_config_args(args)
        build_query_parameters(args)
        build_headers(args)
        api_request.exec_command(args)
    except Exception as e:
        _log_exception(e, Command.API.value)


# Utility functions


def build_query_parameters(args):
    # Helper function to build the query parameters
    query_parameters = {}
    if args.param:
        for param in args.param:
            key, value = param.split("=")
            query_parameters[key] = value

    args.request_params = query_parameters


def build_headers(args):
    # Helper function to build the headers
    headers = {}
    if args.header:
        for header in args.header:
            key, value = header.split("=")
            headers[key] = value

    args.request_headers = headers


def parse_config_args(args):
    # Helper function to parse the execution data into a correct json format
    if not args.json:
        return

    # Normalize the content array to a single string without quotes
    normalized_content = " ".join(args.json).strip("\"'")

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
    args.json = configuration


def _log_exception(e, command):
    if isinstance(e, CustomError):
        logger.log_error(str(e), command)
    else:
        raise