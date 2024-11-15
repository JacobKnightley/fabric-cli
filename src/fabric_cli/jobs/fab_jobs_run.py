import json
import time

from fabric_cli import logger
from fabric_cli.utils import fab_ui as ui
from fabric_cli.client import fab_api_jobs as jobs_api


def exec_command(args):

    if getattr(args, "configuration", None) is not None:
        payload = json.dumps({"executionData": json.loads(args.configuration)})
    else:
        payload = None

    (response, job_instance_id) = jobs_api.run_on_demand_item_job(args, payload)

    if response.status_code == 202:
        if args.wait:
            ui.print_grey(f"∟ Job instance '{job_instance_id}' created")
            # retry_after = int(response.headers.get("Retry-After"))
            wait_for_job_completion(
                args.ws_id,
                args.item_id,
                job_instance_id,
                retry_after=10,
                retry_count=50,
            )
        else:
            ui.print_done(f"Job instance '{job_instance_id}' created")
            ui.print_grey(
                f"→ See status '$job run-status <path> --id {job_instance_id}'"
            )


def wait_for_job_completion(ws_id, item_id, job_ins_id, retry_after, retry_count):

    args = type("", (), {})()
    args.ws_id = ws_id
    args.item_id = item_id
    args.instance_id = job_ins_id
    retry_number = 0

    while retry_number < retry_count:
        # ui.print_grey(f"Waiting {retry_after} sec. for job instance to finish...")
        time.sleep(retry_after)
        response = jobs_api.get_item_job_instance(args)

        if response.status_code == 200:
            content = json.loads(response.text)
            status = content["status"]

            # Available statuses are: NotStarted, InProgress, Completed, Deduped, Failed, Cancelled
            if status in ["Completed", "Cancelled", "Deduped"]:
                ui.print_done(f"Job instance finished with status: {status}")
                # ui.print_entries_unix_style([content], content.keys(), header=True)
                return
            elif status == "Failed":
                logger.log_error(f"Job instance finished with status: {status}")
                ui.print_entries_unix_style([content], content.keys(), header=True)
                return
            elif status in ["NotStarted", "InProgress"]:
                ui.print_grey(f"∟ Job instance status: {status}")
            else:
                logger.log_warning(f"Unknown Job instance status: {status}")
                ui.print_entries_unix_style([content], content.keys(), header=True)
                return
        retry_number += 1

    total_wait_time = retry_number * retry_after
    logger.log_warning(
        f"Job {job_ins_id} timed out with status {status} after {total_wait_time} seconds"
    )
    ui.print_entries_unix_style([content], content.keys(), header=True)
