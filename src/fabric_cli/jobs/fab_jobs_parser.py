from fabric_cli import constant
from fabric_cli.utils import fab_ui as ui
from fabric_cli.utils import fab_error_parser as error_parser
from fabric_cli.jobs import fab_jobs as jobs

commands = {
    "Commands": {
        "start": "Start an item (async).",
        "run": "Run an item (sync).",
        "run-cancel": "Cancel an item or scheduled run.",
        "run-list": "Retrieve the status of an item or scheduled job run.",
        "run-update": "Update a scheduled job.",
        "run-sch": "Schedule a job for an item (pipelines, notebooks, and Spark job definitions).",
        "run-status": "Get details of an item or scheduled job run.",
    },
}


def register_parser(subparsers):
    parser = subparsers.add_parser("job", help="Job Executions operations")
    parser.set_defaults(func=show_help)
    jobs_subparsers = parser.add_subparsers(dest="jobs_command")

    # Subcommand for 'start'
    start_examples = [
        "# TODO",
    ]
    start_parser = jobs_subparsers.add_parser(
        "start", help="Start an item", examples=start_examples
    )
    start_parser.add_argument("path", nargs="+", help="Path to the item")
    start_parser.add_argument(
        "-t",
        "--jobType",
        metavar="",
        # choices=[
        #     "Auto",
        #     "DefaultJob",
        #     "RunNotebook",
        #     "Pipeline",
        #     "TableMaintenance",
        #     "sparkjob",
        # ],
        default="Auto",
        help="Type of job to run (Auto, DefaultJob, RunNotebook, Pipeline, TableMaintenance, sparkjob)",
    )
    start_parser.add_argument(
        "--json", nargs="+", help="Payload for run on-demand job request"
    )
    start_parser.add_argument(
        "-w",
        "--wait",
        action="store_true",
        default=False,
        help="Async. Wait for the job to finish, disabled by default",
    )

    start_parser.usage = f"{error_parser.get_usage_prog(start_parser)}"
    start_parser.set_defaults(func=jobs.run_command)

    # Subcommand for 'run'
    run_examples = [
        "# TODO",
    ]
    run_parser = jobs_subparsers.add_parser(
        "run", help="Run an item", examples=run_examples
    )
    run_parser.add_argument("path", nargs="+", help="Path to the item")
    run_parser.add_argument(
        "-t",
        "--jobType",
        metavar="",
        # choices=[
        #     "Auto",
        #     "DefaultJob",
        #     "RunNotebook",
        #     "Pipeline",
        #     "TableMaintenance",
        #     "sparkjob",
        # ],
        default="Auto",
        help="Type of job to run (Auto, DefaultJob, RunNotebook, Pipeline, TableMaintenance, sparkjob)",
    )
    run_parser.add_argument(
        "--json", nargs="+", help="Payload for run on-demand job request"
    )
    run_parser.add_argument(
        "-w",
        "--wait",
        action="store_true",
        default=True,
        help="Sync. Wait for the job to finish, enabled by default",
    )

    run_parser.usage = f"{error_parser.get_usage_prog(run_parser)}"
    run_parser.set_defaults(func=jobs.run_command)

    # Subcommand for 'run_list'
    list_examples = [
        "# TODO",
    ]
    run_list_parser = jobs_subparsers.add_parser(
        "run-list", help="List job runs", examples=list_examples
    )
    run_list_parser.add_argument(
        "path",
        nargs="+",
        help="Path to the item",
    )
    run_list_parser.add_argument(
        "-t",
        "--jobType",
        metavar="",
        # choices=[
        #     "Auto",
        #     "DefaultJob",
        #     "RunNotebook",
        #     "Pipeline",
        #     "TableMaintenance",
        #     "sparkjob",
        # ],
        default="Auto",
        help="Type of job to run (Auto, DefaultJob, RunNotebook, Pipeline, TableMaintenance, sparkjob)",
    )
    run_list_parser.add_argument(
        "--schedule", help="Get the schedule runs", action="store_true"
    )

    run_list_parser.usage = f"{error_parser.get_usage_prog(run_list_parser)}"
    run_list_parser.set_defaults(func=jobs.run_list_command)

    # Subcommand for 'run_cancel'
    cancel_examples = [
        "# TODO",
    ]
    run_cancel_parser = jobs_subparsers.add_parser(
        "run-cancel", help="Cancel an item or scheduled run", examples=cancel_examples
    )
    run_cancel_parser.add_argument("path", nargs="+", help="Path to the item")
    run_cancel_parser.add_argument(
        "-t",
        "--jobType",
        metavar="",
        # choices=[
        #     "Auto",
        #     "DefaultJob",
        #     "RunNotebook",
        #     "Pipeline",
        #     "TableMaintenance",
        #     "sparkjob",
        # ],
        default="Auto",
        help="Type of job to run (Auto, DefaultJob, RunNotebook, Pipeline, TableMaintenance, sparkjob)",
    )
    run_cancel_parser.add_argument(
        "--id",
        required=True,
        metavar="",
        dest="id",
        help="Id of Job Schedule or Execution instance",
    )
    run_cancel_parser.add_argument(
        "--schedule", action="store_true", help="Get the schedule runs"
    )

    run_cancel_parser.usage = f"{error_parser.get_usage_prog(run_cancel_parser)}"
    run_cancel_parser.set_defaults(func=jobs.run_cancel_command)

    # Subcommand for 'run_sch'
    sch_examples = [
        "# TODO",
    ]
    run_sch_parser = jobs_subparsers.add_parser(
        "run-sch", help="Schedule a job for an item.", examples=sch_examples
    )
    run_sch_parser.add_argument("path", nargs="+", help="Path to the item")
    run_sch_parser.add_argument(
        "-t",
        "--jobType",
        metavar="",
        # choices=[
        #     "Auto",
        #     "DefaultJob",
        #     "RunNotebook",
        #     "Pipeline",
        #     "TableMaintenance",
        #     "sparkjob",
        # ],
        default="Auto",
        help="Type of job to run (Auto, DefaultJob, RunNotebook, Pipeline, TableMaintenance, sparkjob)",
    )
    run_sch_parser.add_argument(
        "--json",
        nargs="+",
        required=True,
        help="Schedule configuration json string or file path",
    )
    run_sch_parser.add_argument(
        "--enabled", action="store_true", help="Whether this schedule is enabled"
    )

    run_sch_parser.usage = f"{error_parser.get_usage_prog(run_sch_parser)}"
    run_sch_parser.set_defaults(func=jobs.run_sch_command)

    # Subcommand for 'run_update'
    update_examples = [
        "# TODO",
    ]
    run_update_parser = jobs_subparsers.add_parser(
        "run-update",
        help="Updated the schedule of an item job.",
        examples=update_examples,
    )
    run_update_parser.add_argument("path", nargs="+", help="Path to the item")
    run_update_parser.add_argument(
        "-t",
        "--jobType",
        metavar="",
        # choices=[
        #     "Auto",
        #     "DefaultJob",
        #     "RunNotebook",
        #     "Pipeline",
        #     "TableMaintenance",
        #     "sparkjob",
        # ],
        default="Auto",
        help="Type of job to run (Auto, DefaultJob, RunNotebook, Pipeline, TableMaintenance, sparkjob)",
    )
    run_update_parser.add_argument(
        "--id",
        required=True,
        metavar="",
        dest="schedule_id",
        help="Schedule identifier for update. Can be included in the configuration",
    )
    run_update_parser.add_argument(
        "--json",
        nargs="+",
        required=False,
        help="Schedule configuration json string or file path",
    )
    run_update_parser.add_argument(
        "--enabled", action="store_true", help="Enable this schedule"
    )
    run_update_parser.add_argument(
        "--disabled", action="store_false", help="Disable this schedule"
    )
    run_update_parser.set_defaults(func=jobs.run_update_command)

    # Subcommand for 'run_status'
    status_examples = [
        "# TODO",
    ]
    run_status_parser = jobs_subparsers.add_parser(
        "run-status", help="List job runs", examples=status_examples
    )
    run_status_parser.add_argument("path", nargs="+", help="Path to the item")
    run_status_parser.add_argument(
        "-t",
        "--jobType",
        metavar="",
        # choices=[
        #     "Auto",
        #     "DefaultJob",
        #     "RunNotebook",
        #     "Pipeline",
        #     "TableMaintenance",
        #     "sparkjob",
        # ],
        default="Auto",
        help="Type of job to run (Auto, DefaultJob, RunNotebook, Pipeline, TableMaintenance, sparkjob)",
    )
    run_status_parser.add_argument(
        "--id",
        required=True,
        metavar="",
        dest="id",
        help="Id of Job Schedule or Execution instance",
    )
    run_status_parser.add_argument(
        "--schedule", action="store_true", help="Get the schedule runs"
    )
    run_status_parser.usage = f"{error_parser.get_usage_prog(run_status_parser)}"
    run_status_parser.set_defaults(func=jobs.run_status_command)


def show_help(args):
    ui.display_help(commands, custom_header=constant.COMMAND_JOBS_DESCRIPTION)
