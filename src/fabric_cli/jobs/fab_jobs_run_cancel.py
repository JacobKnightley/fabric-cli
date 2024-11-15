import json

from fabric_cli import logger

from fabric_cli.utils import fab_ui as ui
from fabric_cli.client import fab_api_jobs as jobs_api
from fabric_cli.utils.fab_custom_exception import CustomError


def exec_command(args):

    if args.schedule:
        raise CustomError("Currently, it is not uspported to cancel schedule jobs")
        # TODO: Investigate how to cancel schedule jobs
    else:
        ui.print_grey(f"Cancelling job instance (async) '{args.id}'...")
        args.instance_id = args.id
        response = jobs_api.cancel_item_job_instance(args)

        if response.status_code == 202:
            ui.print_done(f"Job instance '{args.id}' cancelled")
            ui.print_grey(f"→ See status '$job run-status <path> --id {args.id}'")
