import json

from fabric_cli import logger
from fabric_cli.utils import fab_ui as ui
from fabric_cli.client import fab_api_client as fabric_api


COMMAND = "api:"


def exec_command(args):

    try:
        args.raw_response = True
        if args.json is not None:
            response = fabric_api.do_request(args, json=args.json)
        else:
            response = fabric_api.do_request(args)
        ui.print_api_response(response, headers=args.show_headers)
    except Exception as e:
        logger.log_error(f"{COMMAND} {e}")
