# Copyright (c) Microsoft Corporation.
# Licensed under the EULA license.

from argparse import Namespace

from fabric_cli.core.fab_decorators import handle_exceptions
from fabric_cli.extensions.fabric_cicd import (
    fab_fabric_cicd_deploy as fabric_cicd_deploy,
)


@handle_exceptions()
def deploy_command(args: Namespace) -> None:
    """Execute the fabric-cicd deploy command."""
    fabric_cicd_deploy.exec_command(args)
