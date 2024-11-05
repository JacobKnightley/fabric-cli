import json

from fabric_cli import logger, constant
from fabric_cli.client import fab_api_jobs as jobs_api
from fabric_cli.context import ItemType
from fabric_cli.jobs import fab_jobs as jobs
from fabric_cli.utils import fab_ui as ui

"""
This function is used to execute the command for creating or updating a job schedule.

Examples of configuration:
{
  "startDateTime": "2024-04-28T00:00:00",
  "endDateTime": "2024-04-30T23:59:00",
  "localTimeZoneId": "Central Standard Time",
  "type": "Cron",
  "interval": 10
}
"""


def exec_command(args):

    # Build the payload
    _configuration = json.loads(args.configuration)
    # Check if the _configuration already contains the schedule and enabled keys
    if "enabled" in _configuration and "configuration" in _configuration:
        payload = args.configuration
    else:
        # If the configuration only provides the schedule, add the enabled key
        payload = json.dumps({"configuration": _configuration, "enabled": args.enabled})

    response = jobs_api.create_item_schedule(args, payload)

    if response.status_code == 201:
        content = json.loads(response.text)
        instance_id = content["id"]

        ui.print_done(f"Job schedule {instance_id} created")
