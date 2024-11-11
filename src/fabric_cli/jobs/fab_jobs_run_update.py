import json

from fabric_cli import logger, constant
from fabric_cli.client import fab_api_jobs as jobs_api
from fabric_cli.context import ItemType
from fabric_cli.jobs import fab_jobs as jobs
from fabric_cli.utils import fab_ui as ui
from fabric_cli.utils.fab_custom_exception import CustomError


def exec_command(args):

    if args.enabled and not (args.disabled):
        raise CustomError("You must specify one of --enabled --disabled.")

    # If the configuration is not provided get the existing configuration
    if not args.configuration:
        # If no configuration is provided, either enabled or disabled should be provided
        if args.enabled != args.disabled:
            raise CustomError("You must specify one of --enabled --disabled.")

        response = jobs_api.get_item_schedule(args)
        if response.status_code == 200:
            content = json.loads(response.text)
            args.configuration = json.dumps(content["configuration"])

    else:
        # If not enabled or disabled is provided, get the existing configuration
        if not args.enabled and args.disabled:
            response = jobs_api.get_item_schedule(args)
            if response.status_code == 200:
                content = json.loads(response.text)
                args.enabled = content["enabled"]

    # Build the payload
    _configuration = json.loads(args.configuration)
    # Check if the _configuration already contains the schedule and enabled keys
    if "enabled" in _configuration and "configuration" in _configuration:
        payload = args.configuration
    else:
        # If the configuration only provides the schedule, add the enabled key
        payload = json.dumps({"configuration": _configuration, "enabled": args.enabled})

    # Update the job schedule
    response = jobs_api.update_item_schedule(args, payload)

    if response.status_code == 200:
        content = json.loads(response.text)
        instance_id = content["id"]
        ui.print_done(f"Job schedule {instance_id} updated")
