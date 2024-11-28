from fabric_cli.core.fab_hiearchy import (
    Item,
)
from fabric_cli.jobs import fab_jobs as jobs
from fabric_cli.utils import fab_ui as utils_ui

from fabric_cli.client import fab_api_jobs as jobs_api


def exec_command(args, item: Item):

    if args.schedule:
        utils_ui.print_grey(
            f"Disabling job schedule for item {item.get_path()} with id: '{args.id}'..."
        )
        args.schedule_id = args.id
        args.enable = False
        args.disable = False
        jobs.run_update_command(args)
    else:
        utils_ui.print_grey(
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
                utils_ui.print_done(f"Job instance '{args.id}' cancelled (async)")
                utils_ui.print_grey(
                    f"→ See status '$job run-status {item.get_path()} --id {args.id}'"
                )
