import json

from fabric_cli.core.fab_hiearchy import (
    FabricElement,
    Tenant,
    Workspace,
    Item,
    OneLakeItem,
)
from fabric_cli.jobs import fab_jobs as jobs
from fabric_cli.utils import fab_ui as ui
from fabric_cli.client import fab_api_jobs as jobs_api
from fabric_cli.utils.fab_custom_exception import CustomError
from fabric_cli.core.fab_commands import Command


def exec_command(args, context: Item):

    if args.enable and not (args.disable):
        raise CustomError("You must specify one of --enable --disable")

    # If the configuration is not provided get the existing configuration
    if not args.configuration:
        # If no configuration is provided, either enabled or disabled should be provided
        if args.enable != args.disable:
            raise CustomError("You must specify one of --enable --disable")

        response = jobs_api.get_item_schedule(args)
        if response.status_code == 200:
            content = json.loads(response.text)
            args.configuration = json.dumps(content["configuration"])

    else:
        # If not enabled or disabled is provided, get the existing configuration
        if not args.enable and args.disable:
            response = jobs_api.get_item_schedule(args)
            if response.status_code == 200:
                content = json.loads(response.text)
                args.enable = content["enable"]

    # Build the payload
    _configuration = json.loads(args.configuration)
    # Check if the _configuration already contains the schedule and enabled keys
    if "enable" in _configuration and "configuration" in _configuration:
        payload = args.configuration
    else:
        # If the configuration only provides the schedule, add the enabled key
        payload = json.dumps({"configuration": _configuration, "enabled": args.enable})

    # Update the job schedule
    response = jobs_api.update_item_schedule(args, payload)

    if response.status_code == 200:
        content = json.loads(response.text)
        instance_id = content["id"]
        ui.print_done(f"Job schedule {instance_id} updated")
