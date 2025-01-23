import json

from fabric_cli.client import fab_api_jobs as jobs_api
from fabric_cli.core.fab_hiearchy import Item
from fabric_cli.utils import fab_cmd_job_utils as utils_job
from fabric_cli.utils import fab_ui as utils_ui


def exec_command(args, item: Item):

    if getattr(args, "configuration", None) is not None:
        payload = json.dumps({"executionData": json.loads(args.configuration)})
    else:
        payload = None

    (response, job_instance_id) = jobs_api.run_on_demand_item_job(args, payload)

    if response.status_code == 202:
        if args.wait:
            utils_ui.print_grey(f"∟ Job instance '{job_instance_id}' created")
            # retry_after = int(response.headers.get("Retry-After"))
            utils_job.wait_for_job_completion(
                args.ws_id,
                args.item_id,
                job_instance_id,
            )
        else:
            utils_ui.print_done(f"Job instance '{job_instance_id}' created")
            utils_ui.print_grey(
                f"→ To see status run 'job run-status {item.get_path()} --id {job_instance_id}'"
            )
