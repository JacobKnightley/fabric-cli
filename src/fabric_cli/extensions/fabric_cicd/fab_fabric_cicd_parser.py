# Copyright (c) Microsoft Corporation.
# Licensed under the EULA license.

from argparse import Namespace, _SubParsersAction

from fabric_cli.extensions.fabric_cicd import fab_fabric_cicd as fabric_cicd
from fabric_cli.extensions.fabric_cicd import (
    fab_fabric_cicd_constants as cicd_constants,
)
from fabric_cli.utils import fab_error_parser as utils_error_parser
from fabric_cli.utils import fab_ui as utils_ui

commands = {
    "Commands": {
        "deploy": "Deploy to Fabric using configuration file.",
    },
    "Note": {
        "requirement": "This command requires the fabric-cicd extension.",
        "install": "Install with: fab extension add fabric-cicd"
    }
}


def register_parser(subparsers: _SubParsersAction) -> None:
    """Register the fabric-cicd command group parser."""
    parser = subparsers.add_parser("fabric-cicd", help=cicd_constants.COMMAND_FABRIC_CICD_DESCRIPTION)
    parser.set_defaults(func=show_help)
    fabric_cicd_subparsers = parser.add_subparsers(dest="fabric_cicd_command")

    # Subcommand for 'deploy'
    deploy_parser = fabric_cicd_subparsers.add_parser(
        "deploy",
        help=cicd_constants.COMMAND_FABRIC_CICD_DEPLOY_DESCRIPTION,
    )
    
    deploy_parser.add_argument(
        "--config",
        type=str,
        required=True,
        help="Path to the YAML configuration file for deployment"
    )
    
    deploy_parser.add_argument(
        "--environment", 
        type=str,
        required=True,
        help="Target environment name (e.g., staging, production)"
    )
    
    deploy_parser.usage = f"{utils_error_parser.get_usage_prog(deploy_parser)}"
    deploy_parser.set_defaults(func=fabric_cicd.deploy_command)


def show_help(args: Namespace) -> None:
    """Show help for the fabric-cicd command group."""
    utils_ui.display_help(commands, custom_header=cicd_constants.COMMAND_FABRIC_CICD_DESCRIPTION)
