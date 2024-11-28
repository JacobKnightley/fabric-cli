import json, time

from fabric_cli.core import fab_constant, fab_logger
from fabric_cli.core.fab_commands import Command
from fabric_cli.core.fab_hiearchy import Item

from fabric_cli.jobs import fab_jobs_run as jobs_run
from fabric_cli.jobs import fab_jobs_run_list as jobs_run_list
from fabric_cli.jobs import fab_jobs_run_cancel as jobs_run_cancel
from fabric_cli.jobs import fab_jobs_run_sch as jobs_run_sch
from fabric_cli.jobs import fab_jobs_run_status as jobs_run_status
from fabric_cli.jobs import fab_jobs_run_update as jobs_run_update

from fabric_cli.utils import fab_ui as utils_ui
from fabric_cli.utils import fab_handle_context as handle_context
from fabric_cli.utils.fab_error_parser import handle_custom_exceptions
from fabric_cli.utils.fab_custom_exception import CustomError

from fabric_cli.client import fab_api_jobs as jobs_api


@handle_custom_exceptions()
def run_command(args):
    context = handle_context.get_command_context(args.path)
    context.check_command_support(Command.JOB_RUN)
    _add_item_props_to_args(args, context)
    args.jobType = context.get_job_type()
    _parse_config_args(args)
    if args.jobs_command == "start":
        utils_ui.print_grey(f"Starting job (async) for '{args.item}'...")
        args.wait = False
    if args.jobs_command == "run":
        utils_ui.print_grey(f"Running job (sync) for '{args.item}'...")
        args.wait = True
    jobs_run.exec_command(args, context)


@handle_custom_exceptions()
def run_list_command(args):
    context = handle_context.get_command_context(args.path)
    context.check_command_support(Command.JOB_RUN_LIST)
    _add_item_props_to_args(args, context)
    args.jobType = context.get_job_type()
    jobs_run_list.exec_command(args, context)


@handle_custom_exceptions()
def run_cancel_command(args):
    context = handle_context.get_command_context(args.path)
    context.check_command_support(Command.JOB_RUN_CANCEL)
    _add_item_props_to_args(args, context)
    args.jobType = context.get_job_type()
    jobs_run_cancel.exec_command(args, context)


@handle_custom_exceptions()
def run_sch_command(args):
    context = handle_context.get_command_context(args.path)
    context.check_command_support(Command.JOB_RUN_SCH)
    _add_item_props_to_args(args, context)
    args.jobType = context.get_job_type()
    _parse_config_args(args)
    jobs_run_sch.exec_command(args, context)


@handle_custom_exceptions()
def run_status_command(args):
    context = handle_context.get_command_context(args.path)
    context.check_command_support(Command.JOB_RUN_STATUS)
    _add_item_props_to_args(args, context)
    args.jobType = context.get_job_type()
    jobs_run_status.exec_command(args, context)


@handle_custom_exceptions()
def run_update_command(args):
    context = handle_context.get_command_context(args.path)
    context.check_command_support(Command.JOB_RUN_UPDATE)
    _add_item_props_to_args(args, context)
    args.jobType = context.get_job_type()
    _parse_config_args(args)
    jobs_run_update.exec_command(args, context)


# Utils
def parse_instance_parameters(args):
    return None


def _parse_config_args(args):
    # Helper function to parse the execution data into a correct json format
    if getattr(args, "input", None) is None:
        args.configuration = None
        return

    # Normalize the content array to a single string without quotes in case is an list
    if isinstance(args.input, list):
        normalized_content = " ".join(args.input).strip("\"'")
    elif isinstance(args.input, str):
        normalized_content = args.input.strip("\"'")
    else:
        raise CustomError(
            f"Invalid JSON content: {args.input}.",
            fab_constant.ERROR_NOT_RUNNABLE,
        )

    if normalized_content.startswith("{") and normalized_content.endswith("}"):
        # Override ' for " to make it a valid JSON
        configuration = json.loads(normalized_content.replace("'", '"'))
    else:
        # Validate that the content is a valid file path
        try:
            with open(normalized_content, "r") as file:
                configuration = json.load(file)
        except Exception as e:
            raise CustomError(
                f"Invalid JSON content: {normalized_content}. Error: {str(e)}",
                fab_constant.ERROR_NOT_RUNNABLE,
            )

    args.configuration = json.dumps(configuration)
    args.input = None


def _add_item_props_to_args(args, context: Item):
    # Add the item properties to the args
    args.ws_id = context.get_workspace_id()
    args.item_id = context.get_id()
    args.item_type = context.get_type()
    args.item = context.get_name()


def wait_for_job_completion(ws_id, item_id, job_ins_id, retry_after, retry_count):

    args = type("", (), {})()
    args.ws_id = ws_id
    args.item_id = item_id
    args.instance_id = job_ins_id
    retry_number = 0

    while retry_number < retry_count:
        # utils_ui.print_grey(f"Waiting {retry_after} sec. for job instance to finish...")
        time.sleep(retry_after)
        response = jobs_api.get_item_job_instance(args)

        if response.status_code == 200:
            content = json.loads(response.text)
            status = content["status"]

            # Available statuses are: NotStarted, InProgress, Completed, Deduped, Failed, Cancelled
            if status in ["Completed", "Cancelled", "Deduped"]:
                utils_ui.print_done(f"Job instance finished with status: {status}")
                # utils_ui.print_entries_unix_style([content], content.keys(), header=True)
                return
            elif status == "Failed":
                fab_logger.log_error(f"Job instance finished with status: {status}")
                utils_ui.print_entries_unix_style(
                    [content], content.keys(), header=True
                )
                return
            elif status in ["NotStarted", "InProgress"]:
                utils_ui.print_grey(f"∟ Job instance status: {status}")
            else:
                fab_logger.log_warning(f"Unknown Job instance status: {status}")
                utils_ui.print_entries_unix_style(
                    [content], content.keys(), header=True
                )
                return
        retry_number += 1

    total_wait_time = retry_number * retry_after
    fab_logger.log_warning(
        f"Job {job_ins_id} timed out with status {status} after {total_wait_time} seconds"
    )
    utils_ui.print_entries_unix_style([content], content.keys(), header=True)
