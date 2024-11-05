import sys

from fabric_cli.utils import fab_ui as ui
from fabric_cli import constant

from fabric_cli.jobs import fab_jobs as jobs
from fabric_cli.context import Context

commands = {
    "Commands": {
        "start": "Start an item (async).",
        "run": "Run an item (sync).",
        "run-cancel": "Cancel an item or scheduled run.",
        "run-list": "Retrieve the status of an item or sheduled job run.",
        "run-update": "Update a scheduled job.",
        "run-sch": "Schedule a job for an item (pipelines, notebooks and spark job definitions).",
        "run-status": "Get details of an item or sheduled job run.",
    },
}

# TODO: Add metavar for all arguments


def register_parser(subparsers):
    parser = subparsers.add_parser("job", help="Job Executions operations")
    parser.set_defaults(func=show_help)
    jobs_subparsers = parser.add_subparsers(dest="jobs_command")

    # Subcommand for 'start'
    run_parser = jobs_subparsers.add_parser("start", help="Start an item")
    run_parser.add_argument("path", nargs="+", help="Path to the item")
    run_parser.add_argument(
        "-t",
        "--jobType",
        help="Type of job to run",
        choices=[
            "Auto",
            "DefaultJob",
            "RunNotebook",
            "Pipeline",
            "TableMaintenance",
            "sparkjob",
        ],
        default="Auto",
    )
    run_parser.add_argument(
        "--json", nargs="+", help="Payload for run on-demand job request."
    )
    run_parser.add_argument(
        "-w",
        "--wait",
        help="Wait for the job to finish.",
        action="store_true",
        default=False,
    )
    run_parser.set_defaults(func=jobs.run_command)

    # Subcommand for 'run'
    run_parser = jobs_subparsers.add_parser("run", help="Run an item")
    run_parser.add_argument("path", nargs="+", help="Path to the item")
    run_parser.add_argument(
        "-t",
        "--jobType",
        help="Type of job to run",
        choices=[
            "Auto",
            "DefaultJob",
            "RunNotebook",
            "Pipeline",
            "TableMaintenance",
            "sparkjob",
        ],
        default="Auto",
    )
    run_parser.add_argument(
        "--json", nargs="+", help="Payload for run on-demand job request."
    )
    run_parser.add_argument(
        "-w",
        "--wait",
        help="Wait for the job to finish.",
        action="store_true",
        default=True,
    )
    run_parser.set_defaults(func=jobs.run_command)

    # Subcommand for 'run_list'
    run_list_parser = jobs_subparsers.add_parser("run-list", help="List job runs")
    run_list_parser.add_argument(
        "path",
        nargs="+",
        help="Path to the item",
    )
    run_list_parser.add_argument(
        "--jobType",
        help="Type of job to run",
        choices=[
            "Auto",
            "DefaultJob",
            "RunNotebook",
            "Pipeline",
            "TableMaintenance",
            "sparkjob",
        ],
        default="Auto",
    )
    run_list_parser.add_argument(
        "--schedule", help="Get the schedule runs", action="store_true"
    )
    run_list_parser.set_defaults(func=jobs.run_list_command)

    # Subcommand for 'run_cancel'
    run_cancel_parser = jobs_subparsers.add_parser(
        "run-cancel", help="Cancel an item or scheduled run"
    )
    run_cancel_parser.add_argument("path", nargs="+", help="Path to the item")
    run_cancel_parser.add_argument(
        "--jobType",
        help="Type of job to run",
        choices=[
            "Auto",
            "DefaultJob",
            "RunNotebook",
            "Pipeline",
            "TableMaintenance",
            "sparkjob",
        ],
        default="Auto",
    )
    run_cancel_parser.add_argument(
        "--id",
        help="Id of Job Schedule or Execution instance",
        required=True,
        dest="id",
    )
    run_cancel_parser.add_argument(
        "--schedule", help="Get the schedule runs", action="store_true"
    )
    run_cancel_parser.set_defaults(func=jobs.run_cancel_command)

    # Subcommand for 'run_sch'
    run_sch_parser = jobs_subparsers.add_parser(
        "run-sch", help="Schedule a job for an item."
    )
    run_sch_parser.add_argument("path", nargs="+", help="Path to the item")
    run_sch_parser.add_argument(
        "--jobType",
        help="Type of job to run",
        choices=[
            "Auto",
            "DefaultJob",
            "RunNotebook",
            "Pipeline",
            "TableMaintenance",
            "sparkjob",
        ],
        default="Auto",
    )
    run_sch_parser.add_argument(
        "--json",
        nargs="+",
        required=True,
        help="Schedule configuration json string or file path",
    )
    run_sch_parser.add_argument(
        "--enabled", help="Whether this schedule is enabled.", action="store_true"
    )
    run_sch_parser.set_defaults(func=jobs.run_sch_command)

    # Subcommand for 'run_update'
    run_update_parser = jobs_subparsers.add_parser(
        "run-update", help="Updated the schedule of an item job."
    )
    run_update_parser.add_argument("path", nargs="+", help="Path to the item")
    run_update_parser.add_argument(
        "--jobType",
        help="Type of job to run",
        choices=[
            "Auto",
            "DefaultJob",
            "RunNotebook",
            "Pipeline",
            "TableMaintenance",
            "sparkjob",
        ],
        default="Auto",
    )
    run_update_parser.add_argument(
        "--id",
        help="Schedule identifier for update. Can be included in the configuration.",
        required=True,
        dest="schedule_id",
    )
    run_update_parser.add_argument(
        "--json",
        nargs="+",
        required=False,
        help="Schedule configuration json string or file path",
    )
    run_update_parser.add_argument(
        "--enabled", help="Enable this schedule.", action="store_true"
    )
    run_update_parser.add_argument(
        "--disabled", help="Disable this schedule.", action="store_false"
    )
    run_update_parser.set_defaults(func=jobs.run_update_command)

    # Subcommand for 'run_status'
    run_status_parser = jobs_subparsers.add_parser("run-status", help="List job runs")
    run_status_parser.add_argument("path", nargs="+", help="Path to the item")
    run_status_parser.add_argument(
        "--jobType",
        help="Type of job to run",
        choices=[
            "Auto",
            "DefaultJob",
            "RunNotebook",
            "Pipeline",
            "TableMaintenance",
            "sparkjob",
        ],
        default="Auto",
    )
    run_status_parser.add_argument(
        "--id",
        help="Id of Job Schedule or Execution instance",
        required=True,
        dest="id",
    )
    run_status_parser.add_argument(
        "--schedule", help="Get the schedule runs", action="store_true"
    )
    run_status_parser.set_defaults(func=jobs.run_status_command)


def show_help(args):
    ui.display_help(commands, custom_header=constant.COMMAND_JOBS_DESCRIPTION)
