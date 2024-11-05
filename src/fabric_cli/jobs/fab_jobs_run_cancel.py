import json

from fabric_cli import logger

from fabric_cli.utils import fab_ui as ui
from fabric_cli.client import fab_api_jobs as jobs_api


def exec_command(args):

    if args.schedule:
        logger.log_error("Currently, it is not uspported to cancel schedule jobs.")
        return
        # TODO: Investigate how to cancel schedule jobs
    else:
        args.instance_id = args.id
        response = jobs_api.cancel_item_job_instance(args)

        if response.status_code == 202:
            ui.print_done(
                f"Request accepted. Job instance {args.id} is being cancelled..."
            )
