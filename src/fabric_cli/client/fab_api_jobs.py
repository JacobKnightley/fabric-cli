import json
import time

from fabric_cli.client import fab_api_client as fabric_api
from fabric_cli.client import fab_api_utils as api_utils


def run_on_demand_item_job(args, payload=None):
    """https://learn.microsoft.com/en-us/rest/api/fabric/core/job-scheduler/run-on-demand-item-job?tabs=HTTP"""

    args.uri = f"workspaces/{args.ws_id}/items/{args.item_id}/jobs/instances?jobType={args.jobType}"
    args.method = "post"

    if payload is not None:
        response = fabric_api.do_request(args, data=payload)
    else:
        response = fabric_api.do_request(args)

    if response.status_code == 202:
        job_instance_url = response.headers.get("Location")
        # The location parameter is in the format:
        # https://api.fabric.microsoft.com/v1/workspaces/{workspaceId}/items/{itemId}/jobs/instances/{jobInstanceId}
        instance_id = job_instance_url.split("/")[-1]
    else:
        instance_id = None

    return (response, instance_id)


def get_item_job_instance(args):
    """https://learn.microsoft.com/en-us/rest/api/fabric/core/job-scheduler/get-item-job-instance?tabs=HTTP"""

    args.uri = f"workspaces/{args.ws_id}/items/{args.item_id}/jobs/instances/{args.instance_id}"
    args.method = "get"

    response = fabric_api.do_request(args)

    return response


def cancel_item_job_instance(args):
    """https://learn.microsoft.com/en-us/rest/api/fabric/core/job-scheduler/cancel-item-job-instance?tabs=HTTP"""

    args.uri = f"workspaces/{args.ws_id}/items/{args.item_id}/jobs/instances/{args.instance_id}/cancel"
    args.method = "post"

    response = fabric_api.do_request(args)

    return response


def create_item_schedule(args, payload):
    """https://learn.microsoft.com/en-us/rest/api/fabric/core/job-scheduler/create-item-schedule?tabs=HTTP"""

    args.uri = (
        f"workspaces/{args.ws_id}/items/{args.item_id}/jobs/{args.jobType}/schedules"
    )
    args.method = "post"

    args.payload = {
        "enabled": args.enabled,
        "configuration": args.configuration,
    }

    response = fabric_api.do_request(args, data=payload)

    return response


def update_item_schedule(args, payload):
    """https://learn.microsoft.com/en-us/rest/api/fabric/core/job-scheduler/update-item-schedule?tabs=HTTP"""

    args.uri = f"workspaces/{args.ws_id}/items/{args.item_id}/jobs/{args.jobType}/schedules/{args.schedule_id}"
    args.method = "patch"

    args.payload = {
        "enabled": args.enabled,
        "configuration": args.configuration,
    }

    response = fabric_api.do_request(args, data=payload)

    return response


def get_item_schedule(args):
    """https://learn.microsoft.com/en-us/rest/api/fabric/core/job-scheduler/get-item-schedule?tabs=HTTP"""

    args.uri = f"workspaces/{args.ws_id}/items/{args.item_id}/jobs/{args.jobType}/schedules/{args.schedule_id}"
    args.method = "get"

    response = fabric_api.do_request(args)

    return response


def list_item_schedules(args):
    """https://learn.microsoft.com/en-us/rest/api/fabric/core/job-scheduler/list-item-schedules?tabs=HTTP"""

    args.uri = (
        f"workspaces/{args.ws_id}/items/{args.item_id}/jobs/{args.jobType}/schedules"
    )
    args.method = "get"

    response = fabric_api.do_request(args)

    return response


def list_item_runs(args):
    """https://github.com/MicrosoftDocs/fabric-rest-apis-docs/blob/live/docs-ref-autogen/fabric/core/Job-Scheduler/List-Item-Job-Instances.yml"""

    args.uri = f"workspaces/{args.ws_id}/items/{args.item_id}/jobs/instances"
    args.method = "get"

    response = fabric_api.do_request(args)

    return response
