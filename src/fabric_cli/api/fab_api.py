import json

from fabric_cli.core import fab_logger
from fabric_cli.core import fab_constant
from fabric_cli.api import fab_api_request as api_request
from fabric_cli.utils import fab_util as utils
from fabric_cli.utils.fab_custom_exception import CustomError
from fabric_cli.utils.fab_error_parser import handle_custom_exceptions


@handle_custom_exceptions()
def request_command(args):
    args.headers = utils.process_nargs(args.headers)
    args.params = utils.process_nargs(args.params)
    args.endpoint = utils.process_nargs(args.endpoint)

    _parse_config_args(args)
    _build_query_parameters(args)
    _build_headers(args)
    api_request.exec_command(args)


# Utils
def _build_query_parameters(args):
    # Helper function to build the query parameters
    query_parameters = {}
    if args.params:
        param_pairs = args.params.split(",")
        for param in param_pairs:
            key, value = param.split(
                "=", 1
            )  # Use 1 to avoid splitting on "=" in values
            query_parameters[key] = value.strip()

    args.request_params = query_parameters


def _build_headers(args):
    # Helper function to build the headers
    headers = {}
    if args.headers:
        header_pairs = args.headers.split(",")
        for header in header_pairs:
            key, value = header.split("=", 1)
            headers[key.strip()] = value.strip()  # Trim extra spaces

    args.headers = headers  # Assign the resulting dictionary back to args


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
            raise CustomError(
                f"Invalid JSON content: {normalized_content}. Error: {str(e)}",
                fab_constant.ERROR_INVALID_JSON,
            )
    args.input = configuration
