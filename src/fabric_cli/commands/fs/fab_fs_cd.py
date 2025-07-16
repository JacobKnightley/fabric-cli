# Copyright (c) Microsoft Corporation.
# Licensed under the EULA license.

from argparse import Namespace

from fabric_cli.core.fab_context import Context
from fabric_cli.core.fab_output import FabricCLIOutput
from fabric_cli.core.hiearchy.fab_hiearchy import FabricElement, Tenant
from fabric_cli.utils import fab_ui as utils_ui


def exec_command(args: Namespace, context: FabricElement) -> None:
    _change_context(context, args)

def _change_context(context: FabricElement, args: Namespace) -> None:
    Context().context = context
    text_message = "Switched to root" if isinstance(context, Tenant) else f"Switched to '{context.name}'"

    fab_output = FabricCLIOutput(
        command=getattr(args, "command", None),
        output_format_type=getattr(args, "output_format", None),
        message=text_message
    )
    
    utils_ui.print_output_format(fab_output)
