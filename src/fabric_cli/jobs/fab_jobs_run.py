import json
import time
import argparse

from fabric_cli import logger, constant
from fabric_cli.jobs import fab_jobs as jobs
from fabric_cli.utils import fab_ui as ui
from fabric_cli.client import fab_api_jobs as jobs_api

from fabric_cli.context import ItemType


def exec_command(args):

    # Check if configuration is provided
    if getattr(args, "configuration", None) is not None:
        payload = json.dumps({"executionData": json.loads(args.configuration)})
    else:
        payload = None

    # Run the job
    (response, job_instance_id) = jobs_api.run_on_demand_item_job(args, payload)

    if response.status_code == 202:
        if args.wait:
            ui.print_info(
                f"Job execution with instance id {job_instance_id} in progress..."
            )
            retry_after = int(response.headers.get("Retry-After"))
            wait_for_job_completion(
                args.ws_id, args.item_id, job_instance_id, retry_after, retry_count=5
            )
        else:
            ui.print_done(
                f"Job execution with instance id {job_instance_id} in progress..."
            )


def wait_for_job_completion(ws_id, item_id, job_ins_id, retry_after, retry_count):
    """Wait for the job to complete"""
    args = type("", (), {})()
    args.ws_id = ws_id
    args.item_id = item_id
    args.instance_id = job_ins_id
    retry_number = 0
    while retry_number < retry_count:
        ui.print_grey(f"Waiting {retry_after} sec. for job instance to finish...")
        time.sleep(retry_after)
        response = jobs_api.get_item_job_instance(args)
        if response.status_code == 200:
            content = json.loads(response.text)
            status = content["status"]
            # Available statuses are: NotStarted, InProgress, Completed, Deduped, Failed, Cancelled
            if status in ["Completed", "Failed", "Cancelled", "Deduped"]:
                ui.print_done(f"Job instance finished with status: {status}")
                ui.print_entries_unix_style([content], content.keys(), header=True)
                return
            elif status in ["NotStarted", "InProgress"]:
                ui.print(f"Job instance status: {status}")
            else:
                logger.log_warning(f"Unknown Job instance status: {status}")
                ui.print_entries_unix_style([content], content.keys(), header=True)
                return
        retry_number += 1

    total_wait_time = retry_number * retry_after
    logger.log_warning(
        f"Job instance with id {job_ins_id} and status: {status} did not finish in {total_wait_time} seconds. Stop waiting."
    )
    ui.print_entries_unix_style([content], content.keys(), header=True)
