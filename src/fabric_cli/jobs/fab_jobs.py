import json

from fabric_cli import logger, constant
from fabric_cli.context import ItemType
from fabric_cli.commands import Command
from fabric_cli.jobs import fab_jobs_run as jobs_run
from fabric_cli.jobs import fab_jobs_run_list as jobs_run_list
from fabric_cli.jobs import fab_jobs_run_cancel as jobs_run_cancel
from fabric_cli.jobs import fab_jobs_run_sch as jobs_run_sch
from fabric_cli.jobs import fab_jobs_run_status as jobs_run_status
from fabric_cli.jobs import fab_jobs_run_update as jobs_run_update
from fabric_cli.utils import fab_ui as ui
from fabric_cli.utils import fab_handle_context as handle_context
from fabric_cli.utils.fab_custom_exception import CustomError
from fabric_cli.utils.fab_error_parser import handle_custom_exceptions


def run_command(args):
    try:
        args.wait = None
        _add_item_props_to_args(args)
        _validate_item_type(args)
        _parse_config_args(args)
        if args.jobs_command == "start":
            ui.print_grey(f"Starting job (async) for '{args.item}'...")
        if args.jobs_command == "run":
            ui.print_grey(f"Running job (sync) for '{args.item}'...")
            args.wait = True
        jobs_run.exec_command(args)
    except CustomError as e:
        # Both job run and job start commands are using the same function, hence, using jobs_command to log the correct command
        logger.log_error(e, "job " + args.jobs_command)


@handle_custom_exceptions(Command.JOB_RUN_LIST.value)
def run_list_command(args):
    _add_item_props_to_args(args)
    _validate_item_type(args)
    jobs_run_list.exec_command(args)


@handle_custom_exceptions(Command.JOB_RUN_CANCEL.value)
def run_cancel_command(args):
    _add_item_props_to_args(args)
    _validate_item_type(args)
    jobs_run_cancel.exec_command(args)


@handle_custom_exceptions(Command.JOB_RUN_SCH.value)
def run_sch_command(args):
    _add_item_props_to_args(args)
    _validate_item_type(args)
    _parse_config_args(args)
    jobs_run_sch.exec_command(args)


@handle_custom_exceptions(Command.JOB_RUN_STATUS.value)
def run_status_command(args):
    _add_item_props_to_args(args)
    _validate_item_type(args)
    jobs_run_status.exec_command(args)


@handle_custom_exceptions(Command.JOB_RUN_UPDATE.value)
def run_update_command(args):
    _add_item_props_to_args(args)
    _validate_item_type(args)
    _parse_config_args(args)
    jobs_run_update.exec_command(args)


# Utils
def parse_instance_parameters(args):
    return None


def _parse_config_args(args):
    # Helper function to parse the execution data into a correct json format
    if getattr(args, "json", None) is None:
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
            constant.ERROR_NOT_RUNNABLE,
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
                constant.ERROR_NOT_RUNNABLE,
            )

    args.configuration = json.dumps(configuration)
    args.input = None


def _add_item_props_to_args(args):

    path_type, context = handle_context.get_command_context(args.path)
    if context["type"] != "item":
        raise CustomError(
            "Invalid path. Please provide a valid item path.",
            constant.ERROR_NOT_RUNNABLE,
        )
    args.ws_id = context["workspace_id"]
    args.item_id = context["item_id"]
    args.item_type = context["item_name"].split(".")[1]
    args.item = context["item_name"]


job_type_mapping = {
    ItemType.SPARK_JOB_DEFINITION: "sparkjob",  #  {"commandLineArguments": "--param1 TEST --param2 1234"}
    ItemType.NOTEBOOK: "RunNotebook",  # { "parameters": {"param1": {"value": "FullPipeline", "type": "string"}, "param2": { "value": 2, "type": "int" } }}
    ItemType.DATA_PIPELINE: "Pipeline",  # {"parameters": { "param1": "FullPipeline", "param2": 2 }}
    ItemType.LAKEHOUSE: "TableMaintenance",  # {"tableName": "orders", "optimizeSettings": {"vOrder": true, "zOrderBy": ["account_id"]}, "vacuumSettings": {"retentionPeriod": "7.01:00:00"}}
}


def _get_job_type(item_type):
    if item_type in job_type_mapping:
        return job_type_mapping[item_type]
    else:
        logger.log_error(
            f"Unsupported item type: {item_type}.", constant.ERROR_NOT_RUNNABLE
        )
        return None


def _validate_item_type(args):
    match args.item_type.lower():
        case "notebook":
            item_type = ItemType.NOTEBOOK
        case "lakehouse":
            item_type = ItemType.LAKEHOUSE
        case "sparkjobdefinition":
            item_type = ItemType.SPARK_JOB_DEFINITION
        case "datapipeline":
            item_type = ItemType.DATA_PIPELINE
        case _:
            logger.log_error(
                f"Unsupported item type: {args.item_type}.", constant.ERROR_NOT_RUNNABLE
            )

    args.jobType = _get_job_type(item_type)

    # If jobType is provided and is Auto, get the job type based on the item type
    # if not args.jobType:
    #     return
    # if args.jobType == "Auto":
    #     args.jobType = _get_job_type(item_type)
