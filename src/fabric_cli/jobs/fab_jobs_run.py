import json
import time

from fabric_cli.core import fab_logger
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


def exec_command(args, item: Item):

    if getattr(args, "configuration", None) is not None:
        payload = json.dumps({"executionData": json.loads(args.configuration)})
    else:
        payload = None

    (response, job_instance_id) = jobs_api.run_on_demand_item_job(args, payload)

    if response.status_code == 202:
        if args.wait:
            ui.print_grey(f"∟ Job instance '{job_instance_id}' created")
            # retry_after = int(response.headers.get("Retry-After"))
            jobs.wait_for_job_completion(
                args.ws_id,
                args.item_id,
                job_instance_id,
                retry_after=10,
                retry_count=50,
            )
        else:
            ui.print_done(f"Job instance '{job_instance_id}' created")
            ui.print_grey(
                f"→ See status '$job run-status {item.get_path()} --id {job_instance_id}'"
            )
