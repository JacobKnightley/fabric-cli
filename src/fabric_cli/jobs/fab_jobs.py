import json
import time
import re

from fabric_cli.core import fab_constant, fab_logger
from fabric_cli.core.fab_commands import Command
from fabric_cli.core.fab_hiearchy import Item
from fabric_cli.core.fab_types import FabricJobType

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
    _parse_config_args(args, context)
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
    jobs_run_list.exec_command(args, context)


@handle_custom_exceptions()
def run_cancel_command(args):
    context = handle_context.get_command_context(args.path)
    context.check_command_support(Command.JOB_RUN_CANCEL)
    _add_item_props_to_args(args, context)
    jobs_run_cancel.exec_command(args, context)


@handle_custom_exceptions()
def run_sch_command(args):
    context = handle_context.get_command_context(args.path)
    context.check_command_support(Command.JOB_RUN_SCH)
    _add_item_props_to_args(args, context)
    _parse_config_args(args, context)
    jobs_run_sch.exec_command(args, context)


@handle_custom_exceptions()
def run_status_command(args):
    context = handle_context.get_command_context(args.path)
    context.check_command_support(Command.JOB_RUN_STATUS)
    _add_item_props_to_args(args, context)
    jobs_run_status.exec_command(args, context)


@handle_custom_exceptions()
def run_update_command(args):
    context = handle_context.get_command_context(args.path)
    context.check_command_support(Command.JOB_RUN_UPDATE)
    _add_item_props_to_args(args, context)
    _parse_config_args(args, context)
    jobs_run_update.exec_command(args, context)


# Utils
def parse_instance_parameters(args):
    return None


def _parse_config_args(args, item: Item):

    # If both input and params are None, skip processing
    if getattr(args, "input", None) is None and getattr(args, "params", None) is None:
        args.configuration = None
        return

    # Input and Params cannot be used at the same time because they affect the same property
    if args.input and args.params:
        raise CustomError(
            f"Cannot use both input and params arguments at the same time.",
            fab_constant.ERROR_NOT_RUNNABLE,
        )

    process_input(args)

    process_params(args, item)


def process_input(args):
    # Normalize the content array to a single string without quotes in case is an list
    if getattr(args, "input", None):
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


def _process_notebook_param(type, value):
    # Cast the value to the correct type
    # https://learn.microsoft.com/en-us/fabric/data-engineering/author-execute-notebook#reference-run-a-notebook
    # Supported types: string, int, float, bool
    match type:
        case "string":
            return {"type": type, "value": value.strip("\"'")}
        case "int":
            return {"type": type, "value": int(value)}
        case "float":
            return {"type": type, "value": float(value)}
        case "bool":
            return {"type": type, "value": value.lower() == "true"}
        case _:
            raise CustomError(
                f"Invalid parameter type: {type}. Supported types: string, int, float, bool.",
                fab_constant.ERROR_NOT_RUNNABLE,
            )


def _process_pipeline_param(type, value):
    # Cast the value to the correct type
    # https://learn.microsoft.com/en-us/fabric/data-engineering/author-execute-pipeline#reference-run-a-pipeline
    # Supported types: string, int, float, bool, array, object, secureString
    match type:
        case "string" | "secureString":
            return value.strip("\"'")
        case "int":
            return int(value)
        case "float":
            return float(value)
        case "bool":
            return value.lower() == "true"
        case "array" | "object":
            return json.loads(value)
        case _:
            raise CustomError(
                f"Invalid parameter type: {type}. Supported types: string, secureString, int, float, bool, array, object.",
                fab_constant.ERROR_NOT_RUNNABLE,
            )


def _process_spark_job_param(type, value):
    # Spark Job Definition parameters are passed as command line arguments, in the format --key value, so types are ignored
    return value


def process_params(args, item: Item):
    if getattr(args, "params", None):
        if isinstance(args.params, list):
            norm_params = " ".join(args.params)
        else:
            norm_params = args.params
        job_type = item.get_job_type()
        # Parameters in name:type=value format, separated by commas
        # Example: -P param1:str=hello,param2:int=123,param3:object={"key":{"key":2},"key":"value"}},param4:int=2
        # Build a regular expression to validate the format and extract the parameters
        pattern = r"((?:\w+:\w+=.+?)(?=(?:,\w+:\w+)|$))"
        matches = re.findall(pattern, norm_params)
        if not matches:
            raise CustomError(
                f"Invalid parameter format: {norm_params}.",
                fab_constant.ERROR_NOT_RUNNABLE,
            )
        params = {}
        for param in matches:
            key, value = param.split("=", 1)
            name, _type = key.split(":", 1)
            match job_type:
                case FabricJobType.RUN_NOTEBOOK:
                    params[name] = _process_notebook_param(_type, value)
                case FabricJobType.PIPELINE:
                    params[name] = _process_pipeline_param(_type, value)
                # case FabricJobType.SPARK_JOB:
                # Unsupported, see https://github.com/microsoft/fabric-cli/issues/42#issuecomment-2522849959
                # params[name] = _process_spark_job_param(_type, value)
                case _:
                    raise CustomError(
                        f"Parameters not supported for job type: {job_type.value}. Please use the input argument instead.",
                        fab_constant.ERROR_NOT_RUNNABLE,
                    )

        match job_type:
            case FabricJobType.RUN_NOTEBOOK | FabricJobType.PIPELINE:
                args.configuration = json.dumps({"parameters": params})
            case FabricJobType.SPARK_JOB:
                _cmdLineArgs = " ".join([f"--{k} {v}" for k, v in params.items()])
                args.configuration = json.dumps({"commandLineArguments": _cmdLineArgs})

        args.params = None


def _add_item_props_to_args(args, context: Item):
    # Add the item properties to the args
    args.ws_id = context.get_workspace_id()
    args.item_id = context.get_id()
    args.item_type = context.get_type()
    args.item = context.get_name()
    args.jobType = context.get_job_type().value


def wait_for_job_completion(ws_id, item_id, job_ins_id, max_attempts=10):

    args = type("", (), {})()
    args.ws_id = ws_id
    args.item_id = item_id
    args.instance_id = job_ins_id
    attempts = 0
    total_wait_time = 0

    # Wait for 1 second before the first attempt to internal bug in the API
    time.sleep(1)

    while attempts < max_attempts:
        interval = (2**attempts - 1) / 2 if attempts > 0 else 0
        total_wait_time += interval
        time.sleep(interval)
        response = jobs_api.get_item_job_instance(args)

        if response.status_code == 200:
            content = json.loads(response.text)
            status = content["status"]

            # Available statuses are: NotStarted, InProgress, Completed, Deduped, Failed, Cancelled
            if status in ["Completed", "Cancelled", "Deduped"]:
                utils_ui.print_progress(f"Job instance status: {status}")
                if status == "Completed":
                    utils_ui.print_done(f"Job instance '{job_ins_id}' Completed")
                else:
                    fab_logger.log_warning(
                        f"Job instance {job_ins_id} finished with status: {status}"
                    )
                # utils_ui.print_entries_unix_style([content], content.keys(), header=True)
                return
            elif status == "Failed":
                fab_logger.log_error(f"Job instance '{job_ins_id}' Failed")
                utils_ui.print_entries_unix_style(
                    [content], content.keys(), header=True
                )
                return
            elif status in ["NotStarted", "InProgress"]:
                utils_ui.print_progress(f"Job instance status: {status}")

            else:
                fab_logger.log_warning(
                    f"Job instance '{job_ins_id}' unknown status: {status}"
                )
                utils_ui.print_entries_unix_style(
                    [content], content.keys(), header=True
                )
                return
        attempts += 1

    fab_logger.log_warning(
        f"Job {job_ins_id} timed out with status {status} after {total_wait_time} seconds"
    )
    utils_ui.print_entries_unix_style([content], content.keys(), header=True)
