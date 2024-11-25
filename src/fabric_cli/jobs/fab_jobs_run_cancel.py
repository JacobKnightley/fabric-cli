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


def exec_command(args, item: Item):

    if args.schedule:
        ui.print_grey(
            f"Disabling job schedule for item {item.get_path()} with id: '{args.id}'..."
        )
        args.schedule_id = args.id
        args.enable = False
        args.disable = False
        jobs.run_update_command(args)
    else:
        ui.print_grey(
            f"Cancelling job instance for item {item.get_path()} with id: '{args.id}'..."
        )
        args.instance_id = args.id
        response = jobs_api.cancel_item_job_instance(args)

        if response.status_code == 202:
            if args.wait:
                jobs.wait_for_job_completion(
                    args.ws_id,
                    args.item_id,
                    args.id,
                    retry_after=10,
                    retry_count=50,
                )
            else:
                ui.print_done(f"Job instance '{args.id}' cancelled (async)")
                ui.print_grey(
                    f"→ See status '$job run-status {item.get_path()} --id {args.id}'"
                )
