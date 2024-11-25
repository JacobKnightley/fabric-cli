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
        response = jobs_api.list_item_schedules(args)
    else:
        response = jobs_api.list_item_runs(args)

    if response.status_code == 200:
        data = json.loads(response.text)

        if data["value"]:
            _keys = (
                data["value"][0].keys()
                if isinstance(data["value"], list)
                else data["value"].keys()
            )
            ui.print_entries_unix_style(data["value"], _keys, header=True)
        else:
            if args.schedule:
                ui.print_done("No schedules found")
            else:
                ui.print_done("No runs found")
