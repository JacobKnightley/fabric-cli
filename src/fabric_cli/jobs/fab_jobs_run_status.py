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
from fabric_cli.core.fab_commands import Command


def exec_command(args, context: Item):

    if args.schedule:
        args.schedule_id = args.id
        response = jobs_api.get_item_schedule(args)
    else:
        args.instance_id = args.id
        response = jobs_api.get_item_job_instance(args)

    if response.status_code == 200:
        content = json.loads(response.text)
        # instance_id = content["id"]
        # ui.print_done(f"Job instance {instance_id} status:")
        ui.print_entries_unix_style(content, content.keys(), header=True)
